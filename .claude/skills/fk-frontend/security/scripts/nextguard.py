#!/usr/bin/env python3
"""Security and boundary checks for Next.js App Router projects that ESLint and tsc miss.

usage: nextguard.py [ROOT] [--json] [--only RULE,...] [--skip RULE,...]

Rules:
  NG001  secret-looking NEXT_PUBLIC_ variable (it is shipped to every browser)
  NG002  client component imports a server-only module (DAL, API client, session, env, next/headers)
  NG003  client component reads a non-public process.env value
  NG004  client component calls fetch() directly (go through a Server Action or the DAL)
  NG005  server-only module without `import "server-only"` (dal.ts, lib/api/client, lib/auth, lib/env)
  NG006  dangerouslySetInnerHTML
  NG007  token/session written to localStorage/sessionStorage
  NG008  eval() / new Function()
  NG009  Server Action without an authorisation guard (when package.json "nextguard.actionGuards" is set)
  NG010  risky next.config: browser source maps, images.domains, wildcard remote hosts, local IP images
  NG011  middleware.ts present (Next.js 16 uses proxy.ts; never the only auth check)
  NG012  redirect() to a value taken from the request (open redirect)
  NG013  session/token cookie set without httpOnly
  NG014  target="_blank" without rel="noopener noreferrer"
  NG015  NEXT_PUBLIC_ API base URL: the browser would call the backend directly (BFF bypass)

Silence one line with `// nextguard: ignore[NG006] <reason>`. Exit 1 when anything is found, 2 when there was nothing to check.
Stdlib only.
"""

import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

SOURCE_GLOBS = ("src/**/*.ts", "src/**/*.tsx", "app/**/*.ts", "app/**/*.tsx")
SKIP_PARTS = {"node_modules", ".next", "coverage", "tests", "test-results", "playwright-report"}
DIRECTIVE_RE = re.compile(r"^\s*(?:/\*.*?\*/\s*|//[^\n]*\n\s*)*[\"']use (client|server)[\"']", re.S)
IMPORT_RE = re.compile(r"^\s*import\s+(?:type\s+)?(?:[^;]*?\sfrom\s+)?[\"']([^\"']+)[\"']", re.M)
SERVER_ONLY_IMPORTS = re.compile(r"^(server-only|next/headers|next-intl/server|@/lib/api/client|@/lib/auth/.*|@/lib/env|.*/dal)$")
PUBLIC_SECRET_RE = re.compile(r"NEXT_PUBLIC_\w*(SECRET|TOKEN|PASSWORD|PASSWD|PRIVATE|CREDENTIAL|API_KEY|_KEY)\b")
PUBLIC_API_URL_RE = re.compile(r"NEXT_PUBLIC_\w*(API|BACKEND)\w*(URL|HOST|BASE)\w*")
ENV_READ_RE = re.compile(r"process\.env\.([A-Z0-9_]+)")
FETCH_RE = re.compile(r"(?<![\w.])fetch\s*\(")
STORAGE_RE = re.compile(r"(localStorage|sessionStorage)\.setItem\(\s*[^,]*?(token|jwt|auth|session|password)", re.I)
EVAL_RE = re.compile(r"(?<![\w.])eval\s*\(|new\s+Function\s*\(")
REDIRECT_RE = re.compile(r"\bredirect\s*\(\s*(?:[^)]*?(searchParams|params\.|\.get\(|formData|request\.|req\.))")
COOKIE_SET_RE = re.compile(r"\.set\(\s*([^,]+),[^;]*?\)", re.S)
SESSIONISH_RE = re.compile(r"session|token|auth|jwt", re.I)
BLANK_RE = re.compile(r"target=[\"{']+_blank")
EXPORTED_FN_RE = re.compile(r"export\s+(?:async\s+)?function\s+(\w+)\s*\([^)]*\)[^{]*\{", re.S)
IGNORE_RE = re.compile(r"nextguard:\s*ignore\[([A-Z0-9, ]+)\]")
PUBLIC_ENV_OK = {"NODE_ENV"}


@dataclass(frozen=True)
class Finding:
    file: str
    line: int
    rule: str
    message: str


def line_of(text: str, index: int) -> int:
    return text.count("\n", 0, index) + 1


def function_body(text: str, start: int) -> str:
    depth, index = 0, start
    while index < len(text):
        if text[index] == "{":
            depth += 1
        elif text[index] == "}":
            depth -= 1
            if depth == 0:
                return text[start:index]
        index += 1
    return text[start:]


def is_server_only_path(rel: str) -> bool:
    return (rel.endswith("/dal.ts") or "/lib/auth/" in rel or rel.endswith("lib/env.ts")
            or rel.endswith("lib/api/client.ts"))


def check_source(path: Path, rel: str, guards: list[str]) -> list[Finding]:
    text = path.read_text(encoding="utf-8")
    found: list[Finding] = []

    def add(index: int, rule: str, message: str) -> None:
        found.append(Finding(rel, line_of(text, index), rule, message))

    directive = DIRECTIVE_RE.match(text)
    kind = directive.group(1) if directive else None
    if kind == "client":
        for match in IMPORT_RE.finditer(text):
            if SERVER_ONLY_IMPORTS.match(match.group(1)):
                add(match.start(), "NG002", f"client component imports server-only '{match.group(1)}'")
        for match in ENV_READ_RE.finditer(text):
            name = match.group(1)
            if not name.startswith("NEXT_PUBLIC_") and name not in PUBLIC_ENV_OK:
                add(match.start(), "NG003", f"client component reads server env {name} (undefined in the browser)")
        for match in FETCH_RE.finditer(text):
            add(match.start(), "NG004", "client-side fetch(): call a Server Action or render from the DAL instead")
    if is_server_only_path(rel) and not re.search(r"^import\s+[\"']server-only[\"'];?\s*$", text, re.M):
        add(0, "NG005", 'server-only module must start with import "server-only"')
    if kind == "server" and guards:
        for match in EXPORTED_FN_RE.finditer(text):
            body = function_body(text, match.end() - 1)
            if not any(re.search(rf"\b{re.escape(g)}\s*\(", body) for g in guards):
                add(match.start(), "NG009", f"Server Action {match.group(1)} calls none of {guards}: it is a public POST endpoint")
    for match in re.finditer(r"dangerouslySetInnerHTML", text):
        add(match.start(), "NG006", "dangerouslySetInnerHTML: render text, or sanitise (DOMPurify) and justify")
    for match in STORAGE_RE.finditer(text):
        add(match.start(), "NG007", "token in web storage is readable by any XSS: keep it in an httpOnly cookie (BFF)")
    for match in EVAL_RE.finditer(text):
        add(match.start(), "NG008", "eval/new Function: code injection risk and blocked by the CSP")
    for match in REDIRECT_RE.finditer(text):
        add(match.start(), "NG012", "redirect() to request data: allow only same-site relative paths (open redirect)")
    for match in COOKIE_SET_RE.finditer(text):
        call = match.group(0)
        if "cookies" in text and SESSIONISH_RE.search(match.group(1)) and "httpOnly: true" not in call:
            add(match.start(), "NG013", "session/token cookie without httpOnly: true")
    for match in BLANK_RE.finditer(text):
        tag_end = text.find(">", match.end())
        if "noopener" not in text[match.start():tag_end]:
            add(match.start(), "NG014", 'target="_blank" needs rel="noopener noreferrer"')
    for match in PUBLIC_SECRET_RE.finditer(text):
        add(match.start(), "NG001", f"{match.group(0)} is bundled into client JS: keep secrets server-only")
    for match in PUBLIC_API_URL_RE.finditer(text):
        add(match.start(), "NG015", f"{match.group(0)}: the browser should not call the backend directly (use the DAL)")
    return found


def check_config(root: Path) -> list[Finding]:
    found: list[Finding] = []
    for config in sorted(root.glob("next.config.*")):
        text = config.read_text(encoding="utf-8")
        rel = config.name
        checks = [
            (r"productionBrowserSourceMaps:\s*true", "browser source maps expose source code in production"),
            (r"\bdomains\s*:", "images.domains is deprecated and broad: use images.remotePatterns"),
            (r"hostname:\s*[\"']\*{1,2}[\"']", "wildcard image host lets anyone use your optimiser (cost, SSRF)"),
            (r"dangerouslyAllowLocalIP:\s*true", "local-IP images allow SSRF to internal services"),
            (r"allowedOrigins:\s*\[[^\]]*[\"']\*[\"']", "Server Action allowedOrigins '*' disables CSRF protection"),
        ]
        for pattern, message in checks:
            for match in re.finditer(pattern, text):
                found.append(Finding(rel, line_of(text, match.start()), "NG010", message))
    for middleware in [*root.glob("middleware.ts"), *root.glob("src/middleware.ts")]:
        found.append(Finding(middleware.relative_to(root).as_posix(), 1, "NG011",
                             "middleware.ts: rename to proxy.ts (Next 16); never rely on it alone for auth"))
    for env_file in sorted(root.glob(".env*")):
        text = env_file.read_text(encoding="utf-8")
        for match in PUBLIC_SECRET_RE.finditer(text):
            found.append(Finding(env_file.name, line_of(text, match.start()), "NG001",
                                 f"{match.group(0)} is bundled into client JS"))
        for match in PUBLIC_API_URL_RE.finditer(text):
            found.append(Finding(env_file.name, line_of(text, match.start()), "NG015",
                                 f"{match.group(0)}: keep the backend URL server-only (API_BASE_URL)"))
    return found


def load_guards(root: Path) -> list[str]:
    package = root / "package.json"
    if not package.exists():
        return []
    data = json.loads(package.read_text(encoding="utf-8"))
    return list(data.get("nextguard", {}).get("actionGuards", []))


def main(argv: list[str]) -> int:
    if "-h" in argv or "--help" in argv:
        print(__doc__.strip())
        return 0
    def option(name: str) -> set[str]:
        if name not in argv:
            return set()
        index = argv.index(name)
        value = argv[index + 1]
        del argv[index:index + 2]
        return {v.strip() for v in value.split(",") if v.strip()}

    only, skip = option("--only"), option("--skip")
    as_json = "--json" in argv
    root = Path(next((a for a in argv if not a.startswith("--")), ".")).resolve()
    guards = load_guards(root)

    findings = check_config(root)
    seen: set[Path] = set()
    for pattern in SOURCE_GLOBS:
        for path in sorted(root.glob(pattern)):
            if path in seen or SKIP_PARTS & set(path.relative_to(root).parts) or path.name.endswith(".d.ts"):
                continue
            seen.add(path)
            findings += check_source(path, path.relative_to(root).as_posix(), guards)
    if not seen and not findings:
        print(f"nextguard: no source files under {root}; nothing was checked. Pass the frontend folder.", file=sys.stderr)
        return 2

    kept = []
    for finding in findings:
        if (only and finding.rule not in only) or finding.rule in skip:
            continue
        source = root / finding.file
        lines = source.read_text(encoding="utf-8").splitlines() if source.is_file() else []
        nearby = " ".join(lines[max(finding.line - 2, 0):finding.line]) if lines else ""
        ignored = IGNORE_RE.search(nearby)
        if ignored and finding.rule in {r.strip() for r in ignored.group(1).split(",")}:
            continue
        kept.append(finding)

    if as_json:
        print(json.dumps([asdict(f) for f in kept], indent=2))
    else:
        for f in kept:
            print(f"{f.file}:{f.line}: {f.rule} {f.message}")
        print(f"\nnextguard: {len(kept)} finding(s), {len(seen)} files"
              + ("" if guards else " (NG009 off: set package.json nextguard.actionGuards)"))
    return 1 if kept else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
