"""fk-security/scan secscan.py and fk-frontend/security nextguard.py: each rule fires on a bad snippet and
stays quiet on the safe pattern."""

import json
from pathlib import Path

import pytest

from conftest import Runner

# (rule, bad code, safe twin). Lines run inside `def f(name, data, session, logger, password):`.
PY_RULES = [
    ("SPY001", 'subprocess.run(f"ls {name}", shell=True)', 'subprocess.run(["ls", name])'),
    ("SPY001", 'os.system("rm " + name)', "os.remove(name)"),
    ("SPY002", "eval(data)", "ast.literal_eval(data)"),
    ("SPY003", "pickle.loads(data)", "json.loads(data)"),
    ("SPY003", "yaml.load(data)", "yaml.safe_load(data)"),
    (
        "SPY004",
        "session.execute(text(f\"SELECT * FROM t WHERE n = '{name}'\"))",
        'session.execute(text("SELECT * FROM t WHERE n = :n"), {"n": name})',
    ),
    ("SPY005", 'requests.get("https://x", verify=False)', 'requests.get("https://x")'),
    ("SPY006", "hashlib.md5(data)", "hashlib.sha256(data)"),
    ("SPY007", "reset_token = random.randint(0, 999999)", "reset_token = secrets.randbelow(1000000)"),
    (
        "SPY009",
        'jwt.decode(data, "k", options={"verify_signature": False})',
        'jwt.decode(data, "k", algorithms=["HS256"])',
    ),
    ("SPY010", "tempfile.mktemp()", "tempfile.mkstemp()"),
    ("SPY011", "ElementTree.fromstring(data)", "defusedxml.ElementTree.fromstring(data)"),
    ("SPY012", 'logger.info("login %s", password)', 'logger.info("login %s", name)'),
]
PY_HEADER = (
    "import ast, json, os, subprocess, pickle, yaml, hashlib, random, secrets, tempfile, jwt, requests\n"
    "from xml.etree import ElementTree\nimport defusedxml\nfrom sqlalchemy import text\n\n"
    "def f(name, data, session, logger, password):\n"
)
FAKE_AWS_KEY = "AKIA" + "ABCDEFGHIJKLMNOP"  # assembled so this file itself does not trip scanners
FAKE_SECRET = "Zx9fQ2LmP8rT4vW7" + "yB1nK6"


def secscan(run: Runner, root: Path, *args: str) -> tuple[int, dict]:
    result = run("fk-security/scan", "secscan.py", "scan", str(root), "--engines", "secrets,python", "--json", *args)
    return result.returncode, json.loads(result.stdout)


def rules(report: dict) -> list[str]:
    return [f["rule"] for f in report["findings"]]


class TestSecscanPython:
    @pytest.mark.parametrize(("rule", "bad", "safe"), PY_RULES, ids=[f"{r[0]}-{i}" for i, r in enumerate(PY_RULES)])
    def test_should_flag_only_the_unsafe_call_when_both_variants_exist(
        self, run: Runner, tmp_path: Path, rule: str, bad: str, safe: str
    ) -> None:
        (tmp_path / "bad.py").write_text(PY_HEADER + f"    {bad}\n", encoding="utf-8")
        (tmp_path / "safe.py").write_text(PY_HEADER + f"    {safe}\n", encoding="utf-8")
        _, report = secscan(run, tmp_path, "--fail-on", "critical")
        hits = [(f["file"], f["rule"]) for f in report["findings"]]
        assert ("bad.py", rule) in hits
        assert not [h for h in hits if h[0] == "safe.py"], hits

    def test_should_flag_wildcard_cors_when_credentials_are_allowed(self, run: Runner, tmp_path: Path) -> None:
        (tmp_path / "app.py").write_text(
            "from fastapi import FastAPI\nfrom fastapi.middleware.cors import CORSMiddleware\napp = FastAPI()\n"
            'app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True)\n'
            'app.add_middleware(CORSMiddleware, allow_origins=["https://a.example"], allow_credentials=True)\n',
            encoding="utf-8",
        )
        _, report = secscan(run, tmp_path)
        assert [(f["rule"], f["line"]) for f in report["findings"]] == [("SPY008", 4)]

    def test_should_ignore_http_fetch_when_string_is_not_sql(self, run: Runner, tmp_path: Path) -> None:
        (tmp_path / "net.py").write_text(
            'def g(fetch, api):\n    return fetch(f"{api}/collections")\n', encoding="utf-8"
        )
        _, report = secscan(run, tmp_path)
        assert rules(report) == []

    def test_should_skip_line_when_it_carries_an_ignore_comment(self, run: Runner, tmp_path: Path) -> None:
        (tmp_path / "x.py").write_text("def g(d):\n    eval(d)  # secscan: ignore trusted constant\n", encoding="utf-8")
        _, report = secscan(run, tmp_path)
        assert rules(report) == []


class TestSecscanSecrets:
    def test_should_redact_value_when_a_provider_key_is_found(self, run: Runner, tmp_path: Path) -> None:
        (tmp_path / "config.py").write_text(f'AWS = "{FAKE_AWS_KEY}"\n', encoding="utf-8")
        code, report = secscan(run, tmp_path)
        finding = report["findings"][0]
        assert (code, finding["rule"], finding["severity"]) == (1, "aws-access-key", "critical")
        assert FAKE_AWS_KEY not in json.dumps(report)

    def test_should_rate_low_when_secret_sits_in_an_example_env_file(self, run: Runner, tmp_path: Path) -> None:
        (tmp_path / ".env.example").write_text(f"API_KEY={FAKE_SECRET}\n", encoding="utf-8")
        (tmp_path / "settings.py").write_text(f'API_KEY = "{FAKE_SECRET}"\n', encoding="utf-8")
        _, report = secscan(run, tmp_path)
        severities = {f["file"]: f["severity"] for f in report["findings"]}
        assert severities == {".env.example": "low", "settings.py": "high"}

    @pytest.mark.parametrize("value", ["changeme", "${API_KEY}", "settings.api_key", "short"])
    def test_should_ignore_placeholder_when_value_is_not_a_secret(
        self, run: Runner, tmp_path: Path, value: str
    ) -> None:
        (tmp_path / "c.py").write_text(f'API_KEY = "{value}"\n', encoding="utf-8")
        _, report = secscan(run, tmp_path)
        assert rules(report) == []


class TestSecscanBaseline:
    def test_should_hide_finding_when_user_accepted_it_until_a_future_date(self, run: Runner, tmp_path: Path) -> None:
        (tmp_path / "x.py").write_text("def g(d):\n    eval(d)\n", encoding="utf-8")
        code, report = secscan(run, tmp_path)
        assert code == 1
        fingerprint = report["findings"][0]["fingerprint"]
        run(
            "fk-security/scan",
            "secscan.py",
            "accept",
            fingerprint,
            str(tmp_path),
            "--reason",
            "constant input",
            "--by",
            "user",
            "--expires",
            "2999-01-01",
            expect=0,
        )
        code, report = secscan(run, tmp_path)
        assert code == 0
        assert report["findings"][0]["accepted"]["by"] == "user"

    def test_should_reopen_finding_when_acceptance_expired(self, run: Runner, tmp_path: Path) -> None:
        (tmp_path / "x.py").write_text("def g(d):\n    eval(d)\n", encoding="utf-8")
        fingerprint = secscan(run, tmp_path)[1]["findings"][0]["fingerprint"]
        run(
            "fk-security/scan",
            "secscan.py",
            "accept",
            fingerprint,
            str(tmp_path),
            "--reason",
            "r",
            "--by",
            "user",
            "--expires",
            "2000-01-01",
            expect=0,
        )
        code, report = secscan(run, tmp_path)
        assert code == 1 and not report["findings"][0]["accepted"]

    def test_should_keep_fingerprint_when_code_moves_to_another_line(self, run: Runner, tmp_path: Path) -> None:
        target = tmp_path / "x.py"
        target.write_text("def g(d):\n    eval(d)\n", encoding="utf-8")
        before = secscan(run, tmp_path)[1]["findings"][0]["fingerprint"]
        target.write_text("\n\n# moved\ndef g(d):\n    eval(d)\n", encoding="utf-8")
        assert secscan(run, tmp_path)[1]["findings"][0]["fingerprint"] == before

    @pytest.mark.parametrize(("fail_on", "code"), [("high", 0), ("medium", 1)])
    def test_should_exit_by_threshold_when_only_medium_findings_exist(
        self, run: Runner, tmp_path: Path, fail_on: str, code: int
    ) -> None:
        (tmp_path / "x.py").write_text("import hashlib\nhashlib.md5(b'x')\n", encoding="utf-8")
        assert secscan(run, tmp_path, "--fail-on", fail_on)[0] == code


# (rule, file, content) for nextguard
NEXT_RULES = [
    ("NG001", "src/lib/k.ts", "export const k = process.env.NEXT_PUBLIC_STRIPE_SECRET_KEY;\n"),
    (
        "NG002",
        "src/app/c.tsx",
        '"use client";\nimport { getX } from "@/features/x/dal";\nexport const C = () => null;\n',
    ),
    ("NG003", "src/app/c.tsx", '"use client";\nexport const C = () => process.env.API_BASE_URL;\n'),
    ("NG004", "src/app/c.tsx", '"use client";\nexport async function C() { await fetch("/x"); }\n'),
    ("NG005", "src/features/x/dal.ts", "export async function getX() { return 1; }\n"),
    (
        "NG006",
        "src/app/p.tsx",
        "export const P = ({ h }: { h: string }) => <div dangerouslySetInnerHTML={{ __html: h }} />;\n",
    ),
    ("NG007", "src/app/c.tsx", '"use client";\nexport const C = () => localStorage.setItem("authToken", "t");\n'),
    ("NG008", "src/lib/e.ts", 'export const e = () => eval("1");\n'),
    (
        "NG012",
        "src/app/a.ts",
        '"use server";\nimport { redirect } from "next/navigation";\n'
        'export async function go(formData: FormData) { redirect(formData.get("next") as string); }\n',
    ),
    ("NG014", "src/app/l.tsx", 'export const L = () => <a href="https://x" target="_blank">x</a>;\n'),
]


class TestNextguard:
    @pytest.mark.parametrize(("rule", "rel", "content"), NEXT_RULES, ids=[r[0] for r in NEXT_RULES])
    def test_should_report_rule_when_file_breaks_it(
        self, run: Runner, tmp_path: Path, rule: str, rel: str, content: str
    ) -> None:
        path = tmp_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        result = run("fk-frontend/security", "nextguard.py", str(tmp_path), "--json", expect=1)
        assert rule in {f["rule"] for f in json.loads(result.stdout)}

    def test_should_pass_when_code_follows_the_safe_patterns(self, run: Runner, tmp_path: Path) -> None:
        (tmp_path / "src/features/x").mkdir(parents=True)
        (tmp_path / "src/features/x/dal.ts").write_text(
            'import "server-only";\nexport const g = () => 1;\n', encoding="utf-8"
        )
        (tmp_path / "src/app").mkdir(parents=True)
        (tmp_path / "src/app/l.tsx").write_text(
            'export const L = () => <a href="https://x" target="_blank" rel="noopener noreferrer">x</a>;\n',
            encoding="utf-8",
        )
        run("fk-frontend/security", "nextguard.py", str(tmp_path), expect=0)

    def test_should_require_guard_when_action_guards_are_configured(self, run: Runner, tmp_path: Path) -> None:
        (tmp_path / "package.json").write_text('{"nextguard": {"actionGuards": ["requireUser"]}}', encoding="utf-8")
        (tmp_path / "src/app").mkdir(parents=True)
        (tmp_path / "src/app/actions.ts").write_text(
            '"use server";\nexport async function open() { return 1; }\n'
            "export async function guarded() { await requireUser(); return 1; }\n",
            encoding="utf-8",
        )
        result = run("fk-frontend/security", "nextguard.py", str(tmp_path), "--json", expect=1)
        assert [f["message"].split()[2] for f in json.loads(result.stdout) if f["rule"] == "NG009"] == ["open"]

    def test_should_report_config_risks_when_next_config_is_unsafe(self, run: Runner, tmp_path: Path) -> None:
        (tmp_path / "next.config.ts").write_text(
            'export default { productionBrowserSourceMaps: true, images: { remotePatterns: [{ hostname: "**" }] } };\n',
            encoding="utf-8",
        )
        (tmp_path / "middleware.ts").write_text("export {};\n", encoding="utf-8")
        result = run("fk-frontend/security", "nextguard.py", str(tmp_path), "--json", expect=1)
        found = [f["rule"] for f in json.loads(result.stdout)]
        assert found.count("NG010") == 2 and "NG011" in found

    def test_should_skip_line_when_it_carries_an_ignore_comment(self, run: Runner, tmp_path: Path) -> None:
        (tmp_path / "src/app").mkdir(parents=True)
        (tmp_path / "src/app/p.tsx").write_text(
            "// nextguard: ignore[NG006] sanitised with DOMPurify on the server\n"
            "export const P = ({ h }: { h: string }) => <div dangerouslySetInnerHTML={{ __html: h }} />;\n",
            encoding="utf-8",
        )
        run("fk-frontend/security", "nextguard.py", str(tmp_path), expect=0)
