# Security review checklist (OWASP Top 10:2025 × ASVS 5.0 × this stack)

The ASVS 5.0 chapters are:
- V1 Encoding and Sanitization
- V2 Validation and Business Logic
- V3 Web Frontend Security
- V4 API and Web Service
- V5 File Handling
- V6 Authentication
- V7 Session Management
- V8 Authorization
- V9 Self-contained Tokens
- V10 OAuth and OIDC
- V11 Cryptography
- V12 Secure Communication
- V13 Configuration
- V14 Data Protection
- V15 Secure Coding and Architecture
- V16 Security Logging and Error Handling
- V17 WebRTC

Levels are cumulative: L1 → L2 → L3. Use L1 as the default; use L2 for apps with login, personal data or payments.

## FastAPI / SQLAlchemy / Pydantic backend

| # | Check | OWASP | ASVS | How to look |
|---|---|---|---|---|
| B1 | Every read, update or delete by id filters by owner or tenant in the **repository query**, not after the fetch | A01 | V8 | `get_by_id(` callers; compare with `current_user` |
| B2 | Role-restricted routes have a dependency that enforces the role; no route is forgotten | A01 | V8 | list `APIRouter` routes against the role matrix |
| B3 | Create/Update schemas exclude server-owned fields (`id`, `owner_id`, `role`, `created_at`); `model_config = {"extra": "forbid"}` | A01 | V2, V15 | schemas.py |
| B4 | Response schemas exclude secrets, hashes and other users' personal data (`response_model` set on every route) | A01 | V14 | routers |
| B5 | No SQL built by string formatting; `text()` only with bound `:params` | A05 | V1 | secscan SPY004 + grep `text(` |
| B6 | No shell, `eval`, pickle or `yaml.load` on input | A05, A08 | V1, V15 | SPY001-003 |
| B7 | Outbound HTTP with a user-supplied URL: allow-list of hosts, block private IPs and redirects, timeout | A01 | V12, V15 | grep `httpx.` / `requests.` |
| B8 | File upload: size limit, type by content, random server-side name, stored outside web root, no path join with the user's filename | A01, A05 | V5 | `UploadFile` |
| B9 | Passwords hashed with argon2id or bcrypt; secrets from `secrets`; JWT has an `algorithms=[...]` allow-list, `exp`, audience and issuer checked | A04, A07 | V6, V9, V11 | SPY006/7/9 |
| B10 | Login, reset and OTP: rate limit or lockout, the same message for an unknown user and a wrong password, single-use short-TTL tokens | A06, A07 | V6 | auth routes |
| B11 | Error handler: problem+json without stack trace, SQL or paths; `debug` off; 5xx logged with trace_id | A02, A10 | V16 | exception handlers |
| B12 | Fail closed: exceptions in auth or permission code deny access; transactions roll back on every error path | A10 | V15, V16 | `except` blocks near auth and payments |
| B13 | Pagination and filter limits (max page size, query timeouts) | A06 | V4 | list endpoints |
| B14 | CORS: exact origins only; credentials only with exact origins | A02 | V3, V4 | `CORSMiddleware` |
| B15 | Audit log for admin and money actions: who, what, when, from where; no secrets in logs | A09 | V16 | services |
| B16 | Concurrency: unique constraints or row locks for balances, stock and one-time actions | A06 | V2 | services, DB constraints |
| B17 | Config: secrets come only from env or a secret store; `.env*` git-ignored; prod refuses to start with default secrets | A02, A04 | V13 | settings |

## Next.js frontend (details in fk-frontend/security)

| # | Check | OWASP | ASVS |
|---|---|---|---|
| F1 | Each Server Action and Route Handler authenticates and authorises inside itself (nextguard NG009) | A01 | V8 |
| F2 | DAL is server-only, returns DTOs, and no token reaches the client (NG002, NG005, NG007) | A01, A04 | V14 |
| F3 | No `dangerouslySetInnerHTML` on user data; `href` and `src` limited to an allow-list of schemes (NG006) | A05 | V1, V3 |
| F4 | Nonce CSP, frame-ancestors, HSTS; headercheck clean | A02 | V3 |
| F5 | `redirect()` only to same-site relative paths (NG012) | A01 | V3 |
| F6 | No secrets in `NEXT_PUBLIC_*` (NG001); no source maps in production (NG010) | A04, A02 | V13 |
| F7 | Session cookie is httpOnly, Secure and SameSite, rotated on login (NG013) | A07 | V7 |
| F8 | Per-user data is not cached in shared caches | A01 | V14 |

## Infra and CI

| # | Check | OWASP |
|---|---|---|
| I1 | Containers run as non-root, have minimal images and pinned digests | A02, A03 |
| I2 | DB not exposed publicly; least-privilege DB user (no superuser for the app) | A02 |
| I3 | CI: secrets not exposed to fork PRs; `permissions:` minimal; third-party actions pinned to a SHA | A03 |
| I4 | Lockfiles committed; `npm ci` / `uv sync --frozen`; dependency audit in CI | A03 |
| I5 | Backups encrypted, restores tested | A04, A09 |
