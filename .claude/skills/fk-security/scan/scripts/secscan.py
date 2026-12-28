#!/usr/bin/env python3
"""One security scan for a repo: built-in engines plus whichever external scanners exist,
normalised into one finding list with severity, CWE, OWASP Top 10:2025 category and a stable
fingerprint. Accepted risks live in a baseline file with reason, decider and expiry.

usage:
  secscan.py scan [ROOT] [--engines secrets,python,deps,semgrep,bandit,gitleaks,trufflehog,osv,trivy]
                  [--uvx] [--include-tests] [--fail-on high] [--json] [--md FILE]
  secscan.py accept FINGERPRINT --reason R --by WHO [--expires YYYY-MM-DD] [ROOT]

Built-in (always available, stdlib only):
  secrets  hard-coded credentials (provider token formats, private keys, URL passwords,
           high-entropy values assigned to secret-like names); values are redacted
  python   AST rules SPY001-SPY012 (command/SQL injection, eval, unsafe deserialisation,
           TLS off, weak hash/random for secrets, wildcard CORS with credentials, JWT
           verification off, mktemp, XXE parsers, secrets in logs)
External (used when on PATH; --uvx runs the Python ones through `uvx` without installing):
  deps (npm audit, pip-audit), semgrep (p/default), bandit, gitleaks, trufflehog, osv-scanner, trivy
Exit 1 when an unaccepted finding is at or above --fail-on (critical|high|medium|low|info).
"""

import argparse
import ast
import datetime
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import asdict, dataclass, field
from pathlib import Path

SEVERITIES = ("critical", "high", "medium", "low", "info")
RANK = {s: i for i, s in enumerate(SEVERITIES)}
BASELINE = ".secscan-baseline.json"
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", ".next", "dist", "build", "coverage",
             ".mypy_cache", ".ruff_cache", ".pytest_cache", "test-results", "playwright-report", ".turbo"}
SKIP_FILES = {"package-lock.json", "uv.lock", "poetry.lock", "yarn.lock", "pnpm-lock.yaml", BASELINE}
BINARY_EXT = {".png", ".jpg", ".jpeg", ".gif", ".ico", ".webp", ".pdf", ".zip", ".gz", ".woff", ".woff2",
              ".ttf", ".otf", ".mp4", ".mp3", ".pyc", ".so", ".dylib", ".exe", ".bin", ".sqlite"}
MAX_BYTES = 1_000_000
TEST_PARTS = {"tests", "test", "__tests__", "e2e", "fixtures"}
PLACEHOLDERS = {"app", "password", "passwd", "secret", "changeme", "change-me", "example", "postgres", "test",
                "dev", "local", "admin", "root", "user", "xxx", "your-secret", "placeholder", "dummy", "redacted"}
TIMEOUT_SECONDS = 600
ENTROPY_MIN = 3.5
OWASP = {
    "A01": "A01:2025 Broken Access Control", "A02": "A02:2025 Security Misconfiguration",
    "A03": "A03:2025 Software Supply Chain Failures", "A04": "A04:2025 Cryptographic Failures",
    "A05": "A05:2025 Injection", "A07": "A07:2025 Authentication Failures",
    "A08": "A08:2025 Software or Data Integrity Failures", "A09": "A09:2025 Security Logging & Alerting Failures",
    "A10": "A10:2025 Mishandling of Exceptional Conditions",
}

SECRET_PATTERNS = [
    ("private-key", "critical", re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP |ENCRYPTED )?PRIVATE KEY-----")),
    ("aws-access-key", "critical", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("github-token", "critical", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{50,})\b")),
    ("gitlab-token", "critical", re.compile(r"\bglpat-[A-Za-z0-9_\-]{20,}\b")),
    ("slack-token", "high", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b")),
    ("stripe-live-key", "critical", re.compile(r"\b(?:sk|rk)_live_[0-9A-Za-z]{20,}\b")),
    ("google-api-key", "high", re.compile(r"\bAIza[0-9A-Za-z\-_]{35}\b")),
    ("anthropic-key", "critical", re.compile(r"\bsk-ant-[A-Za-z0-9_\-]{20,}\b")),
    ("openai-key", "critical", re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9]{20,}T3BlbkFJ[A-Za-z0-9]{20,}\b|\bsk-proj-[A-Za-z0-9_\-]{40,}\b")),
    ("jwt", "medium", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b")),
]
URL_PASSWORD = re.compile(r"\b[a-z][a-z0-9+.-]*://[^\s:/@'\"]+:([^\s@/'\"]{2,})@")
ASSIGNED_SECRET = re.compile(
    r"(?i)\b([A-Z0-9_]*(?:secret|token|api[_-]?key|passwd|password|private[_-]?key|client[_-]?secret)[A-Z0-9_]*)"
    r"[\"']?\s*[:=]\s*[\"']?([^\"'\s,;#}]{8,})")


@dataclass
class Finding:
    engine: str
    rule: str
    severity: str
    file: str
    line: int
    message: str
    cwe: str = ""
    owasp: str = ""
    fingerprint: str = ""
    evidence: str = ""
    accepted: dict = field(default_factory=dict)


def fingerprint(f: Finding, text_line: str) -> str:
    raw = f"{f.engine}|{f.rule}|{f.file}|{' '.join(text_line.split())}"
    return hashlib.sha256(raw.encode()).hexdigest()[:16]


def redact(value: str) -> str:
    return value[:4] + "…" + f"({len(value)} chars)" if len(value) > 4 else "…"


def entropy(value: str) -> float:
    counts = {c: value.count(c) for c in set(value)}
    return -sum(n / len(value) * math.log2(n / len(value)) for n in counts.values())


def iter_files(root: Path, include_tests: bool):
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if not path.is_file() or SKIP_DIRS & set(rel.parts) or path.name in SKIP_FILES:
            continue
        if path.suffix.lower() in BINARY_EXT or path.stat().st_size > MAX_BYTES:
            continue
        if not include_tests and TEST_PARTS & set(rel.parts[:-1]):
            continue
        yield path, rel.as_posix()


def is_dev_context(rel: str) -> bool:
    name = rel.lower()
    return any(k in name for k in (".example", ".sample", "docker-compose", "compose.y", "readme", ".md",
                                    "/tests/", "tests/", "conftest", ".env.test"))


# --- built-in: secrets ------------------------------------------------------------------
def scan_secrets(root: Path, include_tests: bool) -> list[tuple[Finding, str]]:
    out = []
    for path, rel in iter_files(root, include_tests):
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except UnicodeDecodeError:
            continue
        for number, line in enumerate(lines, 1):
            if "secscan: ignore" in line:
                continue
            for rule, severity, pattern in SECRET_PATTERNS:
                for match in pattern.finditer(line):
                    out.append((Finding("secrets", rule, severity, rel, number,
                                        f"{rule} in source: rotate it, then move it to a secret store / env",
                                        "CWE-798", OWASP["A04"], evidence=redact(match.group(0))), line))
            for match in URL_PASSWORD.finditer(line):
                value = match.group(1)
                if value.startswith(("$", "{", "<", "%")):
                    continue
                dev = value.lower() in PLACEHOLDERS or is_dev_context(rel)
                out.append((Finding("secrets", "url-password", "low" if dev else "high", rel, number,
                                    "password inside a connection URL" + (" (dev default: never reuse in prod)" if dev else ""),
                                    "CWE-798", OWASP["A04"], evidence=redact(value)), line))
            for match in ASSIGNED_SECRET.finditer(line):
                name, value = match.group(1), match.group(2)
                if (value.lower() in PLACEHOLDERS or value.startswith(("$", "{", "<", "process.env", "os.environ",
                                                                         "settings.", "env(", "getenv"))
                        or "://" in value or entropy(value) < ENTROPY_MIN or re.fullmatch(r"[A-Z_][A-Z0-9_.]*", value)
                        or re.fullmatch(r"[a-z_][a-zA-Z0-9_.()\[\]]*", value)):
                    continue
                dev = is_dev_context(rel)
                out.append((Finding("secrets", "assigned-secret", "low" if dev else "high", rel, number,
                                    f"high-entropy value assigned to {name}", "CWE-798", OWASP["A04"],
                                    evidence=redact(value)), line))
    return out


# --- built-in: python AST ---------------------------------------------------------------
SQL_SINKS = {"text", "execute", "exec_driver_sql", "executemany", "raw", "fetch", "fetchrow", "fetchval"}
SQL_WORDS = re.compile(r"(?i)\b(select|insert|update|delete|from|where|join|order by|values)\b")
SECRET_NAME = re.compile(r"(?i)token|secret|password|passwd|otp|nonce|salt|api_?key|reset|verification")
REQUEST_FNS = {"get", "post", "put", "patch", "delete", "request", "head", "options", "Client", "AsyncClient",
               "stream", "urlopen"}


def call_name(node: ast.Call) -> str:
    func = node.func
    parts = []
    while isinstance(func, ast.Attribute):
        parts.append(func.attr)
        func = func.value
    if isinstance(func, ast.Name):
        parts.append(func.id)
    return ".".join(reversed(parts))


def kw(node: ast.Call, name: str):
    return next((k.value for k in node.keywords if k.arg == name), None)


def is_true(value) -> bool:
    return isinstance(value, ast.Constant) and value.value is True


def is_dynamic_string(node) -> bool:
    if isinstance(node, ast.JoinedStr):
        return any(isinstance(v, ast.FormattedValue) for v in node.values)
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Mod)):
        return isinstance(node.left, (ast.Constant, ast.JoinedStr, ast.BinOp)) or isinstance(node.right, ast.Constant)
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "format":
        return True
    return False


class PyVisitor(ast.NodeVisitor):
    def __init__(self, rel: str, lines: list[str]):
        self.rel, self.lines, self.found = rel, lines, []
        self.assign_target = ""

    def add(self, node, rule, severity, message, cwe, owasp):
        line = getattr(node, "lineno", 1)
        text = self.lines[line - 1] if 0 < line <= len(self.lines) else ""
        if "secscan: ignore" in text or "nosec" in text:
            return
        self.found.append((Finding("python", rule, severity, self.rel, line, message, cwe, OWASP[owasp]), text))

    def visit_Assign(self, node):
        names = [t.id for t in node.targets if isinstance(t, ast.Name)] + \
                [t.attr for t in node.targets if isinstance(t, ast.Attribute)]
        self.assign_target = " ".join(names)
        self.generic_visit(node)
        self.assign_target = ""

    def visit_Call(self, node):
        name = call_name(node)
        last = name.rsplit(".", 1)[-1]
        if name in {"os.system", "os.popen", "commands.getoutput"} or (
                name.startswith("subprocess.") and is_true(kw(node, "shell"))):
            self.add(node, "SPY001", "high", f"{name} with a shell: command injection if any part is user input; "
                     "pass an argument list without shell=True", "CWE-78", "A05")
        if name in {"eval", "exec"} or name.endswith(".eval") and name.startswith("builtins"):
            self.add(node, "SPY002", "high", f"{name}(): code injection; parse data with json/ast.literal_eval",
                     "CWE-95", "A05")
        if name in {"pickle.loads", "pickle.load", "marshal.loads", "shelve.open", "dill.loads", "jsonpickle.decode"}:
            self.add(node, "SPY003", "high", f"{name}: deserialising untrusted data runs code; use JSON + schema",
                     "CWE-502", "A08")
        if name == "yaml.load" and not any(
                "Safe" in ast.unparse(v) for v in [kw(node, "Loader"), *node.args[1:]] if v is not None):
            self.add(node, "SPY003", "high", "yaml.load without SafeLoader: use yaml.safe_load", "CWE-502", "A08")
        if last in SQL_SINKS and node.args and is_dynamic_string(node.args[0]) and SQL_WORDS.search(ast.unparse(node.args[0])):
            self.add(node, "SPY004", "high", f"SQL built from a formatted string passed to {last}(): use bound "
                     "parameters (text(':x'), ORM expressions)", "CWE-89", "A05")
        verify = kw(node, "verify")
        if last in REQUEST_FNS and isinstance(verify, ast.Constant) and verify.value is False:
            self.add(node, "SPY005", "high", f"{name}(verify=False): TLS certificate checking disabled", "CWE-295", "A04")
        if name in {"ssl._create_unverified_context"}:
            self.add(node, "SPY005", "high", "unverified SSL context", "CWE-295", "A04")
        if name in {"hashlib.md5", "hashlib.sha1"} and not isinstance(kw(node, "usedforsecurity"), ast.Constant):
            self.add(node, "SPY006", "medium", f"{name}: broken for security; passwords need argon2/bcrypt/scrypt, "
                     "integrity needs sha256+ (or pass usedforsecurity=False)", "CWE-327", "A04")
        if name.startswith("random.") and SECRET_NAME.search(self.assign_target):
            self.add(node, "SPY007", "high", f"{name} for '{self.assign_target}': predictable; use secrets module",
                     "CWE-338", "A04")
        if last in {"FastAPI", "Flask", "run"} and is_true(kw(node, "debug")):
            self.add(node, "SPY008", "medium", "debug=True: stack traces and internals exposed", "CWE-489", "A02")
        if last == "add_middleware" and node.args and "CORS" in ast.unparse(node.args[0]):
            origins = kw(node, "allow_origins")
            regex = kw(node, "allow_origin_regex")
            wildcard = (origins is not None and "'*'" in ast.unparse(origins)) or (
                regex is not None and ast.unparse(regex) in {"'.*'", "'.+'"})
            if wildcard and is_true(kw(node, "allow_credentials")):
                self.add(node, "SPY008", "high", "CORS allows any origin with credentials: any site can act as "
                         "the user", "CWE-942", "A02")
        if last == "decode" and name.startswith(("jwt.", "jose.")):
            options = kw(node, "options")
            algorithms = kw(node, "algorithms")
            if options is not None and re.search(r"verify_\w+['\"]?\s*:\s*False", ast.unparse(options)):
                self.add(node, "SPY009", "critical", "JWT decoded without verification", "CWE-347", "A07")
            if algorithms is None or "none" in ast.unparse(algorithms).lower():
                self.add(node, "SPY009", "high", "jwt.decode without an explicit algorithms allow-list (or 'none')",
                         "CWE-347", "A07")
        if name == "tempfile.mktemp":
            self.add(node, "SPY010", "medium", "tempfile.mktemp race: use mkstemp/NamedTemporaryFile", "CWE-377", "A02")
        if re.search(r"(^|\.)(etree|ElementTree|cElementTree|minidom|sax|pulldom)\.", name + ".") and "defused" not in name and last in {
                "parse", "fromstring", "parseString", "XML", "iterparse"}:
            self.add(node, "SPY011", "medium", f"{name}: XML parser open to XXE/entity bombs: use defusedxml",
                     "CWE-611", "A05")
        if (last in {"debug", "info", "warning", "error", "exception", "critical", "log"} and
                ("logger" in name or "logging" in name or name.startswith("log.")) and
                any(SECRET_NAME.search(ast.unparse(a)) for a in [*node.args, *(k.value for k in node.keywords)]
                    if not isinstance(a, ast.Constant))):
            self.add(node, "SPY012", "medium", "secret-like value passed to a log call", "CWE-532", "A09")
        self.generic_visit(node)


def scan_python(root: Path, include_tests: bool) -> list[tuple[Finding, str]]:
    out = []
    for path, rel in iter_files(root, include_tests):
        if path.suffix != ".py":
            continue
        text = path.read_text(encoding="utf-8")
        try:
            tree = ast.parse(text)
        except SyntaxError:
            continue
        visitor = PyVisitor(rel, text.splitlines())
        visitor.visit(tree)
        out += visitor.found
    return out


# --- external tools ---------------------------------------------------------------------
def tool(name: str, use_uvx: bool, package: str | None = None) -> list[str] | None:
    if shutil.which(name):
        return [name]
    if use_uvx and package and shutil.which("uvx"):
        return ["uvx", "--from", package, name]
    return None


def run(cmd: list[str], cwd: Path) -> tuple[int, str, str]:
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=TIMEOUT_SECONDS, check=False)
    return proc.returncode, proc.stdout, proc.stderr


def norm_sev(value: str) -> str:
    value = (value or "").lower()
    mapping = {"error": "high", "warning": "medium", "moderate": "medium", "note": "low", "unknown": "medium",
               "negligible": "info", "informational": "info"}
    value = mapping.get(value, value)
    return value if value in RANK else "medium"


def rel_to(root: Path, file: str) -> str:
    try:
        return Path(file).resolve().relative_to(root).as_posix()
    except ValueError:
        return file


def ext_semgrep(root, cmd, notes):
    _, out, err = run([*cmd, "scan", "--config", "p/default", "--json", "--quiet", "--metrics=off", "."], root)
    data = json.loads(out or "{}")
    found = []
    for r in data.get("results", []):
        meta = r.get("extra", {}).get("metadata", {})
        cwe = meta.get("cwe", [""])
        found.append(Finding("semgrep", r.get("check_id", "?").rsplit(".", 1)[-1],
                             norm_sev(r.get("extra", {}).get("severity")), r.get("path", "?"),
                             r.get("start", {}).get("line", 0), r.get("extra", {}).get("message", "")[:240],
                             (cwe[0] if isinstance(cwe, list) and cwe else str(cwe)).split(":")[0],
                             str(meta.get("owasp", [""])[0] if isinstance(meta.get("owasp"), list) else "")))
    return found


def ext_bandit(root, cmd, notes):
    _, out, _ = run([*cmd, "-r", ".", "-f", "json", "-q", "-x", ",".join(f"./{d}" for d in SKIP_DIRS | {"tests"})], root)
    data = json.loads(out or "{}")
    return [Finding("bandit", r["test_id"], norm_sev(r["issue_severity"]), rel_to(root, r["filename"]), r["line_number"],
                    r["issue_text"], f"CWE-{r.get('issue_cwe', {}).get('id', '')}") for r in data.get("results", [])]


def ext_gitleaks(root, cmd, notes):
    with tempfile.TemporaryDirectory() as tmp:
        report = Path(tmp) / "gl.json"
        run([*cmd, "dir", ".", "--report-format", "json", "--report-path", str(report), "--no-banner", "--redact"], root)
        data = json.loads(report.read_text()) if report.exists() and report.stat().st_size else []
    return [Finding("gitleaks", r.get("RuleID", "?"), "high", r.get("File", "?"), r.get("StartLine", 0),
                    r.get("Description", "secret"), "CWE-798", OWASP["A04"], evidence="(redacted)") for r in data]


def ext_trufflehog(root, cmd, notes):
    _, out, _ = run([*cmd, "filesystem", ".", "--json", "--no-update", "--results=verified,unknown"], root)
    found = []
    for line in out.splitlines():
        try:
            r = json.loads(line)
        except json.JSONDecodeError:
            continue
        meta = r.get("SourceMetadata", {}).get("Data", {}).get("Filesystem", {})
        file = meta.get("file", "?")
        if SKIP_DIRS & set(Path(file).parts):
            continue
        found.append(Finding("trufflehog", r.get("DetectorName", "?"), "critical" if r.get("Verified") else "medium",
                             rel_to(root, file), meta.get("line", 0),
                             ("VERIFIED live credential" if r.get("Verified") else "possible credential"),
                             "CWE-798", OWASP["A04"], evidence=redact(r.get("Raw", ""))))
    return found


def ext_osv(root, cmd, notes):
    _, out, _ = run([*cmd, "scan", "source", "-r", ".", "--format", "json"], root)
    data = json.loads(out or "{}")
    found = []
    for result in data.get("results", []):
        source = rel_to(root, result.get("source", {}).get("path", "?"))
        for pkg in result.get("packages", []):
            name = f"{pkg['package']['name']}@{pkg['package'].get('version', '?')}"
            for vuln in pkg.get("vulnerabilities", []):
                found.append(Finding("osv", vuln.get("id", "?"), norm_sev(
                    (vuln.get("database_specific") or {}).get("severity", "medium")), source, 0,
                    f"{name}: {vuln.get('summary', '')[:160]}", "CWE-1395", OWASP["A03"]))
    return found


def ext_trivy(root, cmd, notes):
    _, out, _ = run([*cmd, "fs", "--scanners", "vuln,misconfig,secret", "--format", "json", "-q", "."], root)
    data = json.loads(out or "{}")
    found = []
    for result in data.get("Results", []):
        target = result.get("Target", "?")
        for v in result.get("Vulnerabilities") or []:
            found.append(Finding("trivy", v["VulnerabilityID"], norm_sev(v.get("Severity")), target, 0,
                                 f"{v.get('PkgName')}@{v.get('InstalledVersion')} fixed in {v.get('FixedVersion', '-')}",
                                 "CWE-1395", OWASP["A03"]))
        for m in result.get("Misconfigurations") or []:
            found.append(Finding("trivy", m.get("ID", "?"), norm_sev(m.get("Severity")), target,
                                 (m.get("CauseMetadata") or {}).get("StartLine", 0), m.get("Title", ""), "", OWASP["A02"]))
        for s in result.get("Secrets") or []:
            found.append(Finding("trivy", s.get("RuleID", "?"), norm_sev(s.get("Severity")), target, s.get("StartLine", 0),
                                 s.get("Title", "secret"), "CWE-798", OWASP["A04"], evidence="(redacted)"))
    return found


def ext_deps(root, use_uvx, notes):
    found = []
    for lock in sorted(root.rglob("package-lock.json")):
        if SKIP_DIRS & set(lock.relative_to(root).parts):
            continue
        if not shutil.which("npm"):
            notes.append("deps: npm not found, skipped " + lock.relative_to(root).as_posix())
            continue
        _, out, err = run(["npm", "audit", "--json", "--omit=dev"], lock.parent)
        try:
            data = json.loads(out or "{}")
        except json.JSONDecodeError:
            notes.append(f"deps: npm audit failed in {lock.parent.name}: {err.strip()[:120]}")
            continue
        for name, v in (data.get("vulnerabilities") or {}).items():
            via = [x for x in v.get("via", []) if isinstance(x, dict)]
            title = via[0].get("title", "") if via else "via " + ", ".join(map(str, v.get("via", [])))
            found.append(Finding("npm-audit", name, norm_sev(v.get("severity")), lock.relative_to(root).as_posix(), 0,
                                 f"{name} {v.get('range', '')}: {title} (fix: {bool(v.get('fixAvailable'))})",
                                 "CWE-1395", OWASP["A03"]))
    for lock in sorted(root.rglob("uv.lock")):
        if SKIP_DIRS & set(lock.relative_to(root).parts):
            continue
        cmd = tool("pip-audit", use_uvx, "pip-audit")
        if not cmd or not shutil.which("uv"):
            notes.append("deps: pip-audit not found (install it, or pass --uvx), skipped "
                         + lock.relative_to(root).as_posix())
            continue
        with tempfile.TemporaryDirectory() as tmp:
            req = Path(tmp) / "requirements.txt"
            code, out, err = run(["uv", "export", "--frozen", "--no-dev", "--no-hashes", "--no-emit-project",
                                  "--format", "requirements-txt", "-o", str(req)], lock.parent)
            if code:
                notes.append(f"deps: uv export failed: {err.strip()[:120]}")
                continue
            _, out, err = run([*cmd, "-r", str(req), "-f", "json", "--progress-spinner", "off"], lock.parent)
        try:
            data = json.loads(out or "{}")
        except json.JSONDecodeError:
            notes.append(f"deps: pip-audit failed: {err.strip()[:120]}")
            continue
        for dep in data.get("dependencies", []):
            for v in dep.get("vulns", []):
                found.append(Finding("pip-audit", v.get("id", "?"), "high", lock.relative_to(root).as_posix(), 0,
                                     f"{dep['name']}@{dep['version']} fixed in {', '.join(v.get('fix_versions', [])) or '-'}",
                                     "CWE-1395", OWASP["A03"]))
    return found


EXTERNAL = {
    "semgrep": ("semgrep", "semgrep", ext_semgrep),
    "bandit": ("bandit", "bandit", ext_bandit),
    "gitleaks": ("gitleaks", None, ext_gitleaks),
    "trufflehog": ("trufflehog", None, ext_trufflehog),
    "osv": ("osv-scanner", None, ext_osv),
    "trivy": ("trivy", None, ext_trivy),
}


# --- baseline ---------------------------------------------------------------------------
def load_baseline(root: Path) -> dict[str, dict]:
    path = root / BASELINE
    if not path.exists():
        return {}
    return {e["fingerprint"]: e for e in json.loads(path.read_text(encoding="utf-8"))}


def scan(args) -> int:
    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"secscan: {root} is not a directory; nothing was checked", file=sys.stderr)
        return 2
    engines = args.engines.split(",")
    notes: list[str] = []
    pairs: list[tuple[Finding, str]] = []
    if "secrets" in engines:
        pairs += scan_secrets(root, args.include_tests)
    if "python" in engines:
        pairs += scan_python(root, args.include_tests)
    for f, text in pairs:
        f.fingerprint = fingerprint(f, text)
    findings = [f for f, _ in pairs]
    if "deps" in engines:
        findings += ext_deps(root, args.uvx, notes)
    for name in engines:
        if name not in EXTERNAL:
            continue
        binary, package, parser = EXTERNAL[name]
        cmd = tool(binary, args.uvx, package)
        if not cmd:
            notes.append(f"{name}: not installed" + (" (or pass --uvx)" if package else "") + ", skipped")
            continue
        try:
            findings += parser(root, cmd, notes)
        except (json.JSONDecodeError, subprocess.TimeoutExpired, KeyError) as error:
            notes.append(f"{name}: failed ({type(error).__name__}: {str(error)[:100]})")
    for f in findings:
        if not f.fingerprint:
            f.fingerprint = fingerprint(f, f.message)

    # one finding per (file, line, CWE): built-in and external engines often agree
    unique: dict[tuple, Finding] = {}
    for f in sorted(findings, key=lambda x: RANK[x.severity]):
        key = (f.file, f.line, f.cwe or f.rule) if f.line else (f.engine, f.rule, f.file, f.message)
        unique.setdefault(key, f)
    findings = sorted(unique.values(), key=lambda x: (RANK[x.severity], x.file, x.line))

    today = datetime.date.today().isoformat()
    baseline = load_baseline(root)
    for f in findings:
        entry = baseline.get(f.fingerprint)
        if entry and entry.get("expires", "9999-12-31") >= today:
            f.accepted = entry
    open_findings = [f for f in findings if not f.accepted]
    failing = [f for f in open_findings if RANK[f.severity] <= RANK[args.fail_on]]

    if args.json:
        print(json.dumps({"findings": [asdict(f) for f in findings], "notes": notes}, indent=2, ensure_ascii=False))
    else:
        for f in findings:
            tag = " [accepted]" if f.accepted else ""
            ev = f" ({f.evidence})" if f.evidence else ""
            print(f"{f.severity.upper():<8} {f.file}:{f.line} {f.engine}/{f.rule} {f.cwe} — {f.message}{ev} "
                  f"#{f.fingerprint}{tag}")
        for note in notes:
            print(f"NOTE     {note}")
        counts = {s: sum(f.severity == s for f in open_findings) for s in SEVERITIES}
        print(f"\nsecscan: {len(open_findings)} open ({', '.join(f'{k} {v}' for k, v in counts.items() if v) or 'none'}), "
              f"{len(findings) - len(open_findings)} accepted; fail-on {args.fail_on}: {'FAIL' if failing else 'PASS'}")
    if args.md:
        rows = ["| # | Severity | Location | Engine/rule | CWE | OWASP | Finding | Fingerprint | Status |",
                "|---|---|---|---|---|---|---|---|---|"]
        for i, f in enumerate(findings, 1):
            status = f"accepted ({f.accepted.get('by')}, until {f.accepted.get('expires', '-')})" if f.accepted else "open"
            rows.append(f"| S-{i:02d} | {f.severity} | `{f.file}:{f.line}` | {f.engine}/{f.rule} | {f.cwe} | "
                        f"{f.owasp.split(' ', 1)[0]} | {f.message.replace('|', '/')} | {f.fingerprint} | {status} |")
        Path(args.md).write_text("\n".join(rows) + "\n\nNotes: " + ("; ".join(notes) or "none") + "\n", encoding="utf-8")
    return 1 if failing else 0


def accept(args) -> int:
    if not args.reason.strip():
        sys.exit("--reason is required: say why the risk is acceptable")
    root = Path(args.root).resolve()
    entries = load_baseline(root)
    entries[args.fingerprint] = {"fingerprint": args.fingerprint, "reason": args.reason, "by": args.by,
                                 "date": datetime.date.today().isoformat(), "expires": args.expires}
    (root / BASELINE).write_text(json.dumps(list(entries.values()), indent=2, ensure_ascii=False) + "\n",
                                 encoding="utf-8")
    print(f"accepted {args.fingerprint} until {args.expires} ({args.by})")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    s = sub.add_parser("scan")
    s.add_argument("root", nargs="?", default=".")
    s.add_argument("--engines", default="secrets,python,deps,semgrep,bandit,gitleaks,trufflehog,osv,trivy")
    s.add_argument("--uvx", action="store_true", help="run semgrep/bandit/pip-audit through uvx if not installed")
    s.add_argument("--include-tests", action="store_true")
    s.add_argument("--fail-on", default="high", choices=SEVERITIES)
    s.add_argument("--json", action="store_true")
    s.add_argument("--md", help="also write a Markdown findings table (for the SEC doc)")
    a = sub.add_parser("accept")
    a.add_argument("fingerprint")
    a.add_argument("root", nargs="?", default=".")
    a.add_argument("--reason", required=True)
    a.add_argument("--by", required=True)
    default_expiry = (datetime.date.today() + datetime.timedelta(days=90)).isoformat()
    a.add_argument("--expires", default=default_expiry)
    args = parser.parse_args()
    return scan(args) if args.command == "scan" else accept(args)


if __name__ == "__main__":
    sys.exit(main())
