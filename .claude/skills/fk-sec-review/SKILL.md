---
name: fk-sec-review
description: Review code by hand for exploitable vulnerabilities by tracing untrusted input to dangerous sinks, checking authorisation per object, injection, auth, secrets, data exposure, SSRF and logic flaws against OWASP Top 10:2025 and ASVS 5.0; reports only findings with confidence 0.8 or more. Use for a security review of a diff, PR or module, or as the manual step of fk-sec-audit after scanners ran.
---

# fk-sec-review

Scanners find patterns. This review finds **logic**: who may do what to which object, and where
untrusted data ends up.

1. **Context.** List the entry points
   (`grep -rnE "@router\.|APIRouter|\"use server\"|export async function (GET|POST|PUT|PATCH|DELETE)"`),
   jobs and webhooks. Find how auth, ownership, validation, error mapping and SQL are done here. Code
   that departs from the project's safe pattern is the first suspect.
2. **Trace** each source (path, query, body, headers, cookies, files and their names, webhooks,
   third-party replies, stored user text, `next=`) into every sink (SQL, shell, templates, raw HTML,
   redirects, outbound HTTP, file paths, deserialisers, logs, responses, auth decisions). Ask:
   - Is it validated against an allow-list for **this** sink?
   - Is the caller authorised for **this object** and **this function**?
   - Does the response include fields the caller may not see?
3. **Walk [references/checklist.md](references/checklist.md)** (backend B1-B17, frontend F1-F8, CI
   I1-I5, with OWASP and ASVS). Beyond it, look for:
   - state transitions that are not enforced (pay twice, cancel after ship); price or quantity trusted
     from the client;
   - **fail-open** paths: `except Exception: return True`, a timeout treated as success, an error path
     that skips the rollback;
   - sessions that survive logout or a password change; unsigned webhooks; a CI token with write scope
     on PRs.

## Report: precision over volume

- Confidence ≥ 0.8 only. Below that, prove it (`fk-sec-dast` or a test) or drop it. Then run
  `fk-verify`: does framework protection (ORM binding, React escaping, Pydantic types) really not
  apply?
- **Leave out, unless you have a concrete exploit in this app:** generic DoS or rate limiting (except
  auth and OTP brute force), docs, fixtures and dev-only config, missing validation on fields that
  reach no sink, issues that need an already compromised server or admin, outdated versions without a
  reachable path.
- **Each finding:** `file:line`, severity (`fk-sec-audit` scale), CWE, OWASP, ASVS, exploit scenario
  (who, request, effect), the code path, the fix (the project's safe pattern) and a regression test.
- **Diff review:** only what the change introduces; list older issues separately and briefly.
