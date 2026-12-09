#!/usr/bin/env python3
"""Passive-plus-light-active checks against a RUNNING web app or API you are authorised to test:
security headers, CSP quality, cookies, CORS, information leaks, error handling, HTTP methods.
No payloads that change data; at most a handful of requests per URL.

usage: headercheck.py URL [URL ...] [--api] [--prod] [--json] [--cookie NAME=VALUE] [--authorized]

  --api         target is a JSON API (frame/CSP rules relaxed, CORS and error checks emphasised)
  --prod        production expectations (HSTS, no API docs, no dev CSP) raise severities
  --authorized  required for any host that is not localhost/127.0.0.1/::1/*.localhost
Rules: HC001-HC016 (see SKILL.md). Exit 1 when a high or medium finding exists. Stdlib only.
"""

import argparse
import json
import re
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid
from dataclasses import asdict, dataclass

TIMEOUT_SECONDS = 15
LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1", "0.0.0.0"}
EVIL_ORIGIN = "https://evil.example"
SESSIONISH = re.compile(r"sess|token|auth|jwt|sid|remember", re.I)
VERSION_LEAK = re.compile(r"\d+\.\d+")
STACK_MARKERS = re.compile(r"Traceback \(most recent call last\)|File \"/|at [\w$.<>]+ \(.*:\d+:\d+\)|"
                           r"sqlalchemy\.exc|psycopg|asyncpg\.exceptions|node_modules/|SQLSTATE|"
                           r"ORA-\d{5}|pg_catalog|DEBUG = True|Werkzeug Debugger")
DOC_PATHS = ("/docs", "/redoc", "/openapi.json", "/swagger.json", "/swagger-ui.html", "/graphql")
SENSITIVE_PATHS = ("/.env", "/.git/HEAD", "/server-status", "/actuator/env", "/debug", "/.DS_Store")
MIN_HSTS_SECONDS = 15_552_000  # 180 days
HTTP_OK = 200
HTTP_SERVER_ERROR = 500


@dataclass
class Finding:
    url: str
    rule: str
    severity: str
    message: str
    evidence: str = ""


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


OPENER = urllib.request.build_opener(NoRedirect, urllib.request.HTTPSHandler(context=ssl.create_default_context()))


def fetch(url: str, method: str = "GET", headers: dict | None = None, body: bytes | None = None):
    request = urllib.request.Request(url, data=body, method=method, headers={"User-Agent": "fk-headercheck/1",
                                                                              **(headers or {})})
    try:
        with OPENER.open(request, timeout=TIMEOUT_SECONDS) as response:
            return response.status, response.headers, response.read(200_000).decode("utf-8", "replace")
    except urllib.error.HTTPError as error:
        return error.code, error.headers, error.read(200_000).decode("utf-8", "replace")


def is_local(url: str) -> bool:
    host = urllib.parse.urlsplit(url).hostname or ""
    return host in LOCAL_HOSTS or host.endswith(".localhost")


def check_csp(url, csp: str, api: bool, prod: bool, add):
    if not csp:
        if not api:
            add("HC002", "medium", "no Content-Security-Policy: XSS has no second line of defence")
        return
    directives = {d.split()[0].lower(): d.split()[1:] for d in csp.split(";") if d.strip()}
    script = directives.get("script-src", directives.get("default-src", []))
    if "'unsafe-inline'" in script and not any(s.startswith(("'nonce-", "'sha")) for s in script):
        add("HC003", "medium", "CSP script-src allows 'unsafe-inline' without nonce/hash", csp[:160])
    if "'unsafe-eval'" in script:
        add("HC003", "medium" if prod else "low", "CSP allows 'unsafe-eval'" + ("" if prod else " (ok in dev only)"))
    if any(s in {"*", "http:", "https:", "data:"} for s in script):
        add("HC003", "medium", "CSP script-src allows any host/scheme", " ".join(script))
    for needed, why in (("object-src", "plugins"), ("base-uri", "<base> hijack"), ("frame-ancestors", "clickjacking")):
        if needed not in directives and not (needed == "object-src" and directives.get("default-src") == ["'none'"]):
            add("HC003", "low", f"CSP missing {needed} ({why})")


def check_cookies(url, headers, add):
    https = url.startswith("https://")
    for raw in headers.get_all("Set-Cookie") or []:
        name = raw.split("=", 1)[0].strip()
        attrs = {a.strip().split("=")[0].lower() for a in raw.split(";")[1:]}
        sensitive = bool(SESSIONISH.search(name))
        if sensitive and "httponly" not in attrs:
            add("HC006", "high", f"cookie {name} readable by JavaScript (no HttpOnly)")
        if "secure" not in attrs and (https or sensitive):
            add("HC006", "medium" if https else "low", f"cookie {name} without Secure" + ("" if https else
                                                                                          " (http in dev; set it in prod)"))
        if "samesite" not in attrs:
            add("HC006", "low", f"cookie {name} without SameSite (browser default Lax)")
        if re.search(r"samesite=none", raw, re.I) and "secure" not in attrs:
            add("HC006", "medium", f"cookie {name} SameSite=None without Secure is rejected / unsafe")


def check_cors(url, add):
    status, headers, _ = fetch(url, headers={"Origin": EVIL_ORIGIN})
    allow = headers.get("Access-Control-Allow-Origin", "")
    credentials = headers.get("Access-Control-Allow-Credentials", "").lower() == "true"
    if allow == EVIL_ORIGIN:
        add("HC007", "high" if credentials else "medium",
            "CORS reflects any Origin" + (" with credentials: any site can read the user's data" if credentials else ""),
            f"ACAO={allow} ACAC={credentials}")
    elif allow == "*" and credentials:
        add("HC007", "high", "CORS * with credentials")
    elif allow == "null":
        add("HC007", "medium", "CORS allows Origin null (sandboxed iframes, file://)")
    status, headers, _ = fetch(url, "OPTIONS", {"Origin": EVIL_ORIGIN, "Access-Control-Request-Method": "DELETE"})
    if headers.get("Access-Control-Allow-Origin") in {EVIL_ORIGIN, "*"} and "DELETE" in headers.get(
            "Access-Control-Allow-Methods", ""):
        add("HC007", "medium", "CORS preflight allows DELETE from any origin")


def check_errors(url, api: bool, add):
    base = url.rstrip("/")
    probes = [(f"{base}/__fk_probe_{uuid.uuid4().hex[:8]}", "GET", None, {})]
    if api:
        probes.append((base, "POST", b"{not json", {"Content-Type": "application/json"}))
    for target, method, body, headers in probes:
        status, response_headers, text = fetch(target, method, headers, body)
        if STACK_MARKERS.search(text):
            add("HC009", "high", f"{method} {target} leaks stack trace / internals", STACK_MARKERS.search(text).group(0))
        if status >= HTTP_SERVER_ERROR:
            add("HC010", "medium", f"{method} {target} → {status}: malformed input should be a 4xx, not a crash")
        if api and status >= 400 and "json" not in response_headers.get("Content-Type", ""):
            add("HC010", "low", f"{method} {target} error is not JSON ({response_headers.get('Content-Type')})")


def check_url(url: str, api: bool, prod: bool, cookie: str | None) -> list[Finding]:
    found: list[Finding] = []

    def add(rule, severity, message, evidence=""):
        found.append(Finding(url, rule, severity, message, evidence))

    extra = {"Cookie": cookie} if cookie else {}
    status, headers, body = fetch(url, headers=extra)
    h = {k.lower(): v for k, v in headers.items()}
    https = url.startswith("https://")

    if https:
        hsts = h.get("strict-transport-security", "")
        max_age = int(re.search(r"max-age=(\d+)", hsts).group(1)) if "max-age=" in hsts else 0
        if max_age < MIN_HSTS_SECONDS:
            add("HC001", "medium", f"HSTS missing or short (max-age={max_age}, want ≥ {MIN_HSTS_SECONDS})")
    elif not is_local(url):
        add("HC001", "high", "served over plain HTTP")
    check_csp(url, h.get("content-security-policy", ""), api, prod, add)
    if h.get("x-content-type-options", "").lower() != "nosniff":
        add("HC004", "low", "X-Content-Type-Options: nosniff missing")
    if not api and "frame-ancestors" not in h.get("content-security-policy", "") and \
            h.get("x-frame-options", "").upper() not in {"DENY", "SAMEORIGIN"}:
        add("HC004", "medium", "page can be framed (no frame-ancestors / X-Frame-Options): clickjacking")
    if not h.get("referrer-policy"):
        add("HC004", "low", "Referrer-Policy missing (URLs with ids/tokens leak to other sites)")
    if not api and not h.get("permissions-policy"):
        add("HC004", "info", "Permissions-Policy missing")
    for name in ("server", "x-powered-by", "x-aspnet-version", "x-generator"):
        if name in h and (name != "server" or VERSION_LEAK.search(h[name])):
            add("HC005", "low", f"{name} header reveals the stack", f"{name}: {h[name]}")
    if api and status == HTTP_OK and "cache-control" in h and "no-store" not in h["cache-control"] and cookie:
        add("HC011", "low", "authenticated response cacheable (Cache-Control lacks no-store)", h["cache-control"])
    check_cookies(url, headers, add)
    check_cors(url, add)
    check_errors(url, api, add)

    status, _, _ = fetch(url, "TRACE")
    if status == HTTP_OK:
        add("HC012", "low", "TRACE method enabled")
    origin = "{0.scheme}://{0.netloc}".format(urllib.parse.urlsplit(url))
    for path in DOC_PATHS:
        status, _, _ = fetch(origin + path)
        if status == HTTP_OK:
            add("HC013", "medium" if prod else "info", f"API docs/schema public at {path}" +
                ("" if prod else " (fine in dev; disable or protect in prod)"))
    for path in SENSITIVE_PATHS:
        status, _, text = fetch(origin + path)
        if status == HTTP_OK and text.strip() and "<html" not in text[:200].lower():
            add("HC014", "high", f"sensitive file served at {path}", text[:60].replace("\n", " "))
    if re.search(r"<input[^>]+type=[\"']?password", body, re.I) and not https and not is_local(url):
        add("HC015", "high", "password form over HTTP")
    if not api and re.search(r"sourceMappingURL=", body):
        add("HC016", "low", "inline source map reference in HTML")
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("urls", nargs="+")
    parser.add_argument("--api", action="store_true")
    parser.add_argument("--prod", action="store_true")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--cookie")
    parser.add_argument("--authorized", action="store_true")
    args = parser.parse_args()
    for url in args.urls:
        if not is_local(url) and not args.authorized:
            sys.exit(f"{url} is not local: test only systems you are authorised to test, then pass --authorized")
    findings: list[Finding] = []
    for url in args.urls:
        try:
            findings += check_url(url, args.api, args.prod, args.cookie)
        except (urllib.error.URLError, TimeoutError, ConnectionError) as error:
            findings.append(Finding(url, "HC000", "high", f"unreachable: {error}"))
    order = ("high", "medium", "low", "info")
    findings.sort(key=lambda f: (order.index(f.severity), f.url, f.rule))
    if args.json:
        print(json.dumps([asdict(f) for f in findings], indent=2))
    else:
        for f in findings:
            print(f"{f.severity.upper():<7} {f.rule} {f.url} — {f.message}" + (f"  [{f.evidence}]" if f.evidence else ""))
        print(f"\nheadercheck: {len(findings)} finding(s) on {len(args.urls)} URL(s)")
    return 1 if any(f.severity in {"high", "medium"} for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
