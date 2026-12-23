---
name: fk-sec-dast
description: "Test the security of a running web app or API you are authorised to test: headers, CSP, cookies, CORS, leaks, authorisation matrix (BOLA, BFLA), injection and XSS probes, auth flows, schema fuzzing, optional ZAP baseline. Use when a feature runs locally or in staging and needs security evidence, as the dynamic step of fk-sec-audit, or to retest a fix."
---

# fk-sec-dast

**Only test targets the user owns and authorised.** localhost needs no flag; anything else needs their
explicit permission, then `--authorized`. Never send data-changing probes to production. Use test
accounts and seeded data.

## 1. Headers, cookies, CORS, leaks

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/headercheck.py" http://localhost:3000/ http://localhost:3000/products
python3 "${CLAUDE_SKILL_DIR}/scripts/headercheck.py" http://localhost:8000/api/v1/products --api
python3 "${CLAUDE_SKILL_DIR}/scripts/headercheck.py" https://staging.example.com/ --prod --authorized --cookie "session=…"
```

| Rule | Checks |
|---|---|
| HC001 | HTTPS + HSTS ≥ 180 days |
| HC002-003 | CSP present and strict: no unsafe-inline without nonce, no unsafe-eval, no wildcard scripts |
| HC004-005 | nosniff, framing, Referrer-Policy, Permissions-Policy; version disclosure |
| HC006-007 | session cookie flags; CORS reflection, `*` with credentials, open preflight |
| HC009-010 | 404 and malformed JSON leak nothing and are 4xx |
| HC011-012 | cacheable authenticated responses; TRACE |
| HC013-014 | public API docs; `/.env`, `/.git/HEAD` and similar served |
| HC015-016 | password form over HTTP; source maps |

## 2. Authorisation matrix (the most important test)

The test pattern is in `fk-test-api`; the audit adds **completeness**:
- Build `paths × methods × roles` (plus anonymous) from OpenAPI. Every cell needs a test; compare with
  the existing tests and the TC doc.
- A's object used by A, by B with the same role, by a lower role, and by anonymous: 2xx, 404 or 403,
  403, 401, and **no side effect**. Lists and searches never contain B's rows.
- `owner_id`, `role`, `is_admin`, `id` and `created_at` sent to every create and update.
- Each Next.js Server Action called directly without a session is refused.

Missing cells go back to qa-engineer as TC additions; write them in `tests/api/security/` only when
asked.

## 3. Input probes (every text field, query and path parameter)

| Probe | Payloads | Expect |
|---|---|---|
| XSS | `<script>alert(1)</script>`, `"><img src=x onerror=alert(1)>`, `javascript:alert(1)` in URLs | rendered as text, no `javascript:` link |
| SQL | `' OR '1'='1`, `1;--`, `%27` | 4xx or a literal match, never 500 or extra rows |
| Path | `../../etc/passwd`, `%2e%2e%2f` | 4xx |
| Redirect | `next=//evil.example`, `next=https://evil.example`, `next=/\evil.example` | stays same-site |
| SSRF | `http://169.254.169.254/`, `http://localhost:5432` | refused |
| Size | 1 MB body, page_size=10⁶, 10k-element arrays | 413 or 422, in bounded time |

## 4. Auth flows (when login exists)

- An unknown user and a wrong password give the same message and similar timing; lockout after N
  failures (N is in the REQ).
- The session id changes at login; the old cookie is dead after logout and after a password change.
- Reset and OTP tokens are single use and expire. A tampered, `alg: none` or expired JWT fails.

## 5. Heavier, optional

Schema fuzzing: the Schemathesis command in `fk-test-api`; any 5xx is a finding. ZAP baseline is
passive:

```bash
docker run --rm -t ghcr.io/zaproxy/zaproxy:stable zap-baseline.py -t http://host.docker.internal:3000 -I
```

Run active ZAP scans only on disposable environments, with the user's go-ahead.

**Evidence:** request and response (tokens and personal data redacted), test name and roles, in the
SEC doc. Each fixed finding gets a regression test.
