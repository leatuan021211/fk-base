---
name: fk-sec-review
description: Review code by hand for exploitable vulnerabilities. The review researches the codebase's own security patterns, compares new code against them, and traces every untrusted input (source) to dangerous operations (sinks) across trust boundaries. It checks authorisation per object and function (BOLA, BFLA), injection, authentication and sessions, secrets and crypto, data exposure, deserialisation, SSRF, file handling, business logic and error handling against OWASP Top 10:2025 and ASVS 5.0. It reports only findings with confidence ≥ 0.8, using fixed hard exclusions to cut false positives. Use for a security review of a diff, PR, feature or module, or after scanners have run, to find what they cannot.
---

# fk-sec-review

Scanners find patterns. This review finds **logic**: who may do what to which object, and where untrusted data ends up. The method follows Anthropic's security-review prompt (context research, then comparison, then assessment) and adds a stack-specific checklist.

## Phase 1: Context (before reading the change)

- **Entry points:** list every route, Server Action, Route Handler, job, webhook and CLI command (`grep -rn "@router\.\|APIRouter\|\"use server\"\|export async function (GET|POST|PUT|PATCH|DELETE)"`).
- **Security model:** find how auth works (dependency, guard, `requireUser`), where ownership and tenant are checked, how errors are mapped, how input is validated (Pydantic, zod), and how SQL is built (ORM, bound parameters).
- Note **existing safe patterns**. Code that departs from them is the first suspect.

## Phase 2: Trace (source → sink)

| Sources (untrusted) | Sinks (dangerous) |
|---|---|
| path, query, body, headers, cookies, form data, uploaded files and names, webhook payloads, third-party responses, DB values written by users, URL `next=` | SQL/ORM text, shell, `eval`, templates, HTML (`dangerouslySetInnerHTML`), redirects, outbound HTTP (SSRF), file paths, deserialisers, log lines, response bodies (data exposure), auth decisions |

For each source, follow it through service and repository into every sink. Ask three questions:
1. Is it validated against an allow-list for **this** sink?
2. Is the caller authorised for **this object** (owner, tenant) and **this function** (role)?
3. Does the response include fields the caller may not see?

## Phase 3: Checklist (OWASP Top 10:2025 → this stack)

See `references/checklist.md` for the full list with ASVS mapping. The most frequent real findings:
- **A01 Broken Access Control** (incl. SSRF):
  - an object fetched by id without an owner or tenant filter (BOLA);
  - an admin route without a role check (BFLA);
  - update schemas that accept `owner_id`, `role` or `is_admin` (mass assignment);
  - listing endpoints that return other users' rows;
  - server-side fetch of a user-supplied URL;
  - a Next.js page-level check that does not cover its Server Actions.
- **A02 Misconfiguration:** debug on; CORS `*` with credentials; docs public in production; missing security headers; default credentials; verbose errors.
- **A03 Supply chain:** unpinned or abandoned dependencies; `postinstall` scripts; known CVEs (`secscan` deps); a CI token with write scope used on PRs.
- **A04 Crypto:** secrets in code or env examples; passwords not hashed with argon2id or bcrypt; `random` used for tokens; JWT with `none` or an unverified alg; TLS verification off.
- **A05 Injection:** f-string SQL; `text()` with interpolation; shell=True; template injection; header or CRLF injection; NoSQL operator injection; XSS through raw HTML or a `javascript:` href.
- **A06 Insecure design:** no rate limit or lockout on login, OTP or reset; enumeration through different messages or timing; price or quantity trusted from the client; state transitions not enforced (pay twice, cancel after ship); race conditions on balances (no lock or unique key).
- **A07 Authentication failures:**
  - session not rotated on login, or not revoked on logout or password change;
  - tokens in localStorage;
  - reset tokens that are long-lived or reusable;
  - missing MFA where the REQ asks for it.
- **A08 Integrity:** unsafe deserialisation; unsigned webhooks; client-side checks only; auto-update without signature.
- **A09 Logging:** no audit log for admin and money actions; secrets or personal data in logs; no alert on repeated authorisation failures.
- **A10 Exceptional conditions:**
  - fail-open: `except Exception: return True`, or a default-allow on an error path;
  - an error path that skips the transaction rollback;
  - partial writes;
  - a timeout treated as success.

## Phase 4: Report (precision over volume)

- **Confidence:**
  - Report only confidence ≥ 0.8: 0.9 to 1.0 is a certain path, tested if possible; 0.8 to 0.9 is a clear pattern with known exploitation.
  - Below 0.8, either prove it (fk-sec-dast or a test) or drop it.
- **Hard exclusions.** Do not report these unless you have a concrete exploit in this app:
  - generic DoS, rate limiting or resource exhaustion, **except** auth and OTP brute force;
  - findings in docs or Markdown, test fixtures or dev-only config (note them as low or info if risky);
  - memory safety in memory-safe languages;
  - missing validation on fields that reach no sink;
  - theoretical issues that need an already-compromised server or admin;
  - outdated versions without a reachable vulnerable path (secscan deps covers them).
- **Per finding:**
  - file:line, severity (fk-sec-audit scale), category, CWE, OWASP, ASVS;
  - **exploit scenario** (who, request, effect);
  - evidence (the code path), fix (the safe pattern from Phase 1), and a regression test.
- **Diff review:** report only issues the change **introduces**. List pre-existing issues separately and briefly.

Then run `fk-verify` on each finding: reproduce it, or show the full path; check that framework protection really does not apply (ORM escaping, React escaping, Pydantic types). Record the confirmed findings in the SEC doc.
