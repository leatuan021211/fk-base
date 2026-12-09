---
name: fk-sec-dast
description: Test the security of a running web app or API you are authorised to test. It checks security headers, CSP quality, cookies, CORS, information leaks, error handling, HTTP methods and exposed files or docs (headercheck.py). It tests authorisation with a role × endpoint × owner matrix (BOLA, BFLA, mass assignment), injection and XSS probes in every input, auth flows (enumeration, brute force, session rotation, logout, reset tokens), open redirects, and schema fuzzing with Schemathesis. It can also run an OWASP ZAP baseline scan. Use when a feature runs locally or in staging and needs security evidence, for the dynamic step of a security audit, or to retest a fix.
---

# fk-sec-dast

**Only test targets the user owns and authorised.** localhost needs no flag. Anything else needs the user's explicit permission, then `--authorized`. Never test production with data-changing probes. Use test accounts and seeded data.

## 1. Headers, cookies, CORS, leaks (2 minutes)

```bash
for b in .claude/skills ../.claude/skills "$HOME/.claude/skills"; do [ -d "$b/fk-sec-dast" ] && SK="$b" && break; done
python3 "$SK/fk-sec-dast/scripts/headercheck.py" http://localhost:3000/ http://localhost:3000/products
python3 "$SK/fk-sec-dast/scripts/headercheck.py" http://localhost:8000/api/v1/products --api
python3 "$SK/fk-sec-dast/scripts/headercheck.py" https://staging.example.com/ --prod --authorized --cookie "session=…"
```

| Rule | Checks |
|---|---|
| HC001 | HTTPS + HSTS ≥ 180 days (plain HTTP on a non-local host is high) |
| HC002-003 | CSP present; no `unsafe-inline` without nonce/hash, no `unsafe-eval` (prod), no wildcard script hosts; object-src, base-uri, frame-ancestors |
| HC004 | nosniff, framing protection (frame-ancestors / X-Frame-Options), Referrer-Policy, Permissions-Policy |
| HC005 | stack/version disclosure (`Server` with a version, `X-Powered-By`) |
| HC006 | session cookies: HttpOnly, Secure, SameSite |
| HC007 | CORS: reflected Origin, `*` + credentials, `null`, preflight allowing writes from any origin |
| HC009-010 | 404 and malformed JSON: no stack traces, SQL or paths; errors are 4xx, not 5xx; API errors are JSON |
| HC011 | authenticated API responses cacheable |
| HC012 | TRACE enabled |
| HC013 | `/docs`, `/openapi.json`, `/graphql` public (info in dev, medium with `--prod`) |
| HC014 | `/.env`, `/.git/HEAD`, `/server-status`, … served |
| HC015-016 | password form over HTTP; source maps referenced |

## 2. Authorisation matrix (the most important test)

This is the most common real-world vulnerability class, OWASP A01. The test pattern (two users with the same role, `client_for`, assertions that nothing changed) is in **`fk-test-api`** (AUTH and SEC categories, OWASP API table). Do not write a second style. What the audit adds is **completeness**:

- Build the matrix from OpenAPI: `paths × methods`, mark which ones take an object id, and list every role plus anonymous. Every cell needs a test; compare against the existing tests and the TC doc.
- Cells to cover: A's object used by A, by B (same role), by a lower role, and by anonymous. Expect 2xx, 404 (or 403), 403 and 401 respectively, and **no side effect** in the DB. Lists and searches must not contain B's rows.
- **Mass assignment:** `owner_id`, `role`, `is_admin`, `id` and `created_at` on every create and update schema.
- **Next.js:** call each Server Action directly with a POST and no session; it must be refused, because page checks do not protect actions (fk-next-security).
- Missing cells go back to qa-engineer as TC additions. Write them yourself (`tests/api/security/`) only when asked.

## 3. Input probes (every text field, query and path parameter)

| Probe | Payloads | Expect |
|---|---|---|
| XSS | `<script>alert(1)</script>`, `"><img src=x onerror=alert(1)>`, `javascript:alert(1)` in URLs | rendered as text; CSP blocks inline; no `javascript:` links |
| SQL | `' OR '1'='1`, `1;--`, `%27` | 4xx validation or a literal match, never 500 or extra rows |
| Path | `../../etc/passwd`, `%2e%2e%2f` in file names and ids | 4xx |
| Redirect | `next=//evil.example`, `next=https://evil.example`, `next=/\evil.example` | stays same-site |
| SSRF | URLs that point to `http://169.254.169.254/`, `http://localhost:5432` | refused |
| Size | 1 MB body, page_size=10⁶, 10k-element arrays | 413 / 422, bounded time |

## 4. Auth flows (when login exists)

- The same message and similar timing for an unknown user and a wrong password.
- Lockout or rate limit after N failures (check the REQ for N).
- Session id changes at login; the old cookie is dead after logout and after a password change.
- Reset and OTP tokens are single use and expire; reusing one fails.
- JWT: tampering with the payload fails; `alg: none` fails; an expired token fails.

## 5. Fuzz and scan (optional, heavier)

- **Schema fuzzing:** run the Schemathesis command from `fk-test-api` (Fuzz). Any 5xx is a finding.
- **ZAP baseline** (passive: it spiders the site and checks headers and cookies):

```bash
docker run --rm -t ghcr.io/zaproxy/zaproxy:stable zap-baseline.py -t http://host.docker.internal:3000 -I
```

Run active ZAP scans only on disposable environments, with the user's go-ahead.

## Evidence

- For each finding: the request and response (redact tokens and personal data), the test name, and the account roles used.
- Put it in the SEC doc §Findings / §Retest.
- Each fixed finding gets a regression test in the suite.
