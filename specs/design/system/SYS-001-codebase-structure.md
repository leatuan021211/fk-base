---
id: SYS-001
type: system
title: Runtime and codebase structure (backend, frontend, Docker)
status: approved
version: 7
updated: 2026-12-28
lang: en
links: [ADR-0001, ADR-0002, ADR-0003, ADR-0004, ADR-0006]
---

# SYS-001 Runtime and codebase structure (backend, frontend, Docker)

## Summary
One repository holds:
- **FastAPI backend**: a modular monolith, organised feature-first with layers inside each feature;
- **Next.js frontend**: a BFF, so the browser talks only to Next.js;
- **PostgreSQL**;
- one **Docker Compose** stack that runs on a single server behind **Nginx**.

The drivers are:
- a small team;
- one deploy target, a single VM with Docker Compose (decided by the user on 2026-12-09);
- the API contract changing together with the UI in one pull request;
- rules that tools enforce, not only conventions.

The main trade-off: one deployable per tier keeps operations simple. Services can be split out later along the existing feature boundaries (ADR-0002, flip condition).

No REQ exists yet. These drivers are constraints, not requirements. NFRs that a REQ adds later, such as scale or availability, will be mapped in §Quality attributes.

## As-is (2026-12-09, baseline commit a232981)
| Area | State | Evidence |
|---|---|---|
| Backend | FastAPI app factory, router → service → repository, error hierarchy (problem+json), i18n EN/VI, request id and security header middleware; **no features yet** | `backend/src/app/main.py`, `backend/src/app/features/__init__.py` |
| Backend gates | ruff, mypy strict, pyguard (layers, magic values, test names), pytest with coverage ≥ 90% (104 tests, 95%) | `backend/pyproject.toml` |
| Frontend | **none in the repo**. The `fk-frontend/scaffold` template exists and was verified end to end in a scratch project | `.claude/skills/fk-frontend/scaffold/template/` |
| Docker | `backend/docker-compose.yml` runs PostgreSQL only; no Dockerfiles; no proxy | `backend/docker-compose.yml` |
| Logging | plain text, `%(asctime)s %(levelname)s %(name)s %(message)s`; the trace id is **not** in log lines | `backend/src/app/core/logging.py:9` |
| CI | none (no git remote) | — |

## Context
```mermaid
flowchart LR
  user([User browser]) -->|HTTPS 443| sys["FKSkills app"]
  ops([Operator]) -->|SSH, docker compose| sys
  sys -->|ACME HTTP-01| le["Let's Encrypt"]
```

## Containers
```mermaid
flowchart LR
  user([Browser]) -->|HTTPS| nginx
  subgraph host["Docker host (compose project fkskills)"]
    subgraph edge["network: edge"]
      nginx["nginx<br/>TLS, HTTP→HTTPS"]
      certbot["certbot<br/>renew loop"]
    end
    subgraph app["network: app (internal)"]
      web["web<br/>Next.js standalone :3000"]
      api["api<br/>FastAPI uvicorn :8000"]
    end
    subgraph data["network: data (internal)"]
      db[("db<br/>PostgreSQL 17")]
      migrate["migrate<br/>alembic upgrade head (one-shot)"]
    end
  end
  nginx -->|HTTP| web
  web -->|"HTTP JSON + Bearer (BFF)"| api
  api -->|SQL| db
  migrate -->|DDL| db
```

| Container | Technology | Responsibility | Owns data | Networks | Published port (prod) |
|---|---|---|---|---|---|
| nginx | nginx:1.29-alpine | TLS termination, HTTP→HTTPS redirect, gzip, request size and timeout limits, proxy to web | certificates (volume, read-only) | edge | 80, 443 |
| certbot | certbot/certbot | issue and renew certificates (webroot) | certificates (volume) | edge | — |
| web | Node 24 + Next.js 16 standalone | pages, Server Actions, BFF session cookie, CSP | none | edge, app | — |
| api | Python 3.12 + FastAPI + uvicorn | business rules, validation, persistence | all business data | app, data | — |
| migrate | the api image | `alembic upgrade head`, then exit 0 | schema | data | — |
| db | postgres:17 | storage | volume `db-data` | data | — |

**The API is not reachable from the internet.** Only `web` calls it, as the BFF (ADR-0003). `/docs` and `/openapi.json` are off in production (`Settings.docs_enabled`).

## Codebase structure

### Repository tree
```
FKSkills/
  AGENTS.md                 which skill or agent takes a request, Conventions (commands, rules)
  Makefile                  canonical commands: up, down, check, check-backend, check-frontend, types
  compose.yaml              base stack: db, migrate, api, web (images, networks, healthchecks; no host ports)
  compose.override.yaml     dev (auto-merged): host ports on 127.0.0.1, bind mounts, reload
  compose.prod.yaml         prod: nginx + certbot, restart policies, limits, env files
  infra/
    nginx/                  nginx.conf, conf.d/app.conf (TLS, proxy, limits), snippets/
    env/                    *.env.example per service and environment; real *.env git-ignored
  backend/                  FastAPI service (ADR-0002); Dockerfile, .dockerignore, .importlinter
  frontend/                 Next.js app (ADR-0003); Dockerfile, .dockerignore, .dependency-cruiser.cjs
  specs/                    REQ, ADR, SYS, TASK… (fk-workspace)
  tests/kit/                tests of the agent kit's own scripts
  .claude/                  agents and skills (the kit)
```

### Backend (`backend/`)
```
src/app/
  main.py                   composition root: create_app(settings) wires middleware, handlers, routers
  core/                     framework-light platform: config, constants, i18n, logging, middleware, pagination
  db/                       engine/session, Base + timestamps, Transaction, base repository, constraint → error map
  errors/                   AppError hierarchy, problem+json schemas, exception handlers, OpenAPI responses
  api/                      api_router (includes each feature router), shared dependencies, health, paging params
  features/<feature>/       one business capability (generated by fk-backend/feature):
    __init__.py             public interface for other features: names exported on purpose (usually the service and read schemas)
    constants.py            limits, names, constraint names
    models.py               SQLAlchemy tables
    schemas.py              Pydantic Create/Update/Read
    errors.py               one AppError subclass per failure (code, status, EN/VI message)
    repository.py           Protocol + SQLAlchemy implementation
    service.py              use cases (class); raises AppErrors; commits through Transaction
    dependencies.py         wiring: the only place naming concrete classes
    router.py               HTTP: path, status, response_model, responses=
tests/
  unit/                     no I/O; services with AsyncMock repositories built from Protocols
  api/                      httpx against the app with a real PostgreSQL (Testcontainers)
  conftest.py               fixtures: database, app, client, session, cleanup
migrations/                 Alembic; one revision per schema change, reviewed
```

### Frontend (`frontend/`, from fk-frontend/scaffold)
```
src/
  proxy.ts                  per-request CSP nonce, x-request-id, optimistic redirect only
  app/                      routes only: page/layout/loading/error/not-found; no business logic
  features/<feature>/       constants, dal.ts (server-only), actions.ts ("use server"), components/
  components/ui/            accessible primitives (no data access, no feature imports)
  lib/                      api client (server-only), errors, form state, session, env, csp, pagination, navigation
  i18n/, messages/          next-intl config; en.json and vi.json with typed keys
tests/unit, tests/e2e       Vitest + Testing Library; Playwright + axe
```

### Allowed dependencies
```mermaid
flowchart TD
  subgraph BE["backend: app"]
    main --> api_pkg["api"]
    api_pkg --> router
    router --> deps["dependencies"]
    deps --> service
    deps --> repo["repository"]
    service --> repo
    repo --> models
    router --> schemas
    service --> schemas
    service --> ferrors["feature errors"]
    plat["core · db · errors (platform)"]
  end
  router -.-> plat
  service -.-> plat
  repo -.-> plat
  subgraph FE["frontend: src"]
    approutes["app (routes)"] --> feat["features/x"]
    approutes --> ui["components/ui"]
    feat --> ui
    feat --> lib
    approutes --> lib
  end
```
Solid arrows mean "may import". A dotted arrow means "may import the platform". Anything without an arrow is forbidden.

| # | Rule | Why | Enforced by |
|---|---|---|---|
| B1 | Inside a feature: router → dependencies → service → repository → models. Schemas are used by router and service. No upward imports | layering keeps HTTP and SQL out of business rules | `pyguard` LAYER + import-linter `layers` over `app.features.*` |
| B2 | `service.py` imports neither `fastapi` nor `sqlalchemy`; `router.py` does not import `sqlalchemy` | services stay testable with plain mocks | `pyguard` LAYER (exists) + import-linter `forbidden` (new) |
| B3 | Platform (`app.core`, `app.db`, `app.errors`) never imports `app.features` or `app.api`. One exception: `app.db.models` (the Alembic model registry) imports each feature's `models` (CR-001) | the platform is reusable and has no cycles | import-linter `forbidden` |
| B4 | A feature imports another feature only through its package root (`from app.features.orders import OrderService`), never its internals | a feature can change its inside freely | import-linter `independence` over `app.features.*`, with each allowed cross-feature import listed in `ignore_imports` together with its ADR. Wildcards verified on 2026-12-09: all four contracts fail on planted violations |
| B5 | Only `dependencies.py` and `main.py` name concrete repository classes | dependency injection, swappable for tests | `pyguard` OOP (exists) |
| F1 | `app/` may import `features`, `components`, `lib`, `i18n`; nothing imports `app/` | routes stay thin | dependency-cruiser `no-import-of-routes` |
| F2 | `components/ui` imports neither `features/` nor `lib/api`, `lib/auth`, `lib/env` | primitives stay presentational | dependency-cruiser `ui-is-presentational` |
| F3 | `features/A` never imports `features/B` | features stay independent; share through `components/` or `lib/` once two features need it | dependency-cruiser `features-independent` |
| F4 | `"use client"` files never import server-only modules (DAL, API client, session, env, `next/headers`) | secrets and tokens stay on the server | `nextguard` NG002 (exists) |
| F5 | No import cycles | — | dependency-cruiser `no-circular` |
| D1 | Only nginx publishes ports in production; `db` and `api` sit on internal networks | the API and the DB are not exposed (BFF) | compose review + a check in `make check-compose` (`docker compose -f compose.yaml -f compose.prod.yaml config` must show `ports` only under nginx) |

Enforcement config:

`backend/.importlinter`:
```ini
# Dependency rules B1-B4 of SYS-001 (run: uv run lint-imports).
# A cross-feature import is allowed only through the other feature's package root,
# listed under ignore_imports of features-independent with the ADR that allows it.
[importlinter]
root_package = app
include_external_packages = True

[importlinter:contract:platform]
name = Platform does not depend on features or the HTTP layer
type = forbidden
source_modules =
    app.core
    app.db
    app.errors
forbidden_modules =
    app.features
    app.api
# app.db.models is the model registry Alembic autogenerate reads; fk-backend/feature adds
# one import per feature there. It imports models only (CR-001).
ignore_imports =
    app.db.models -> app.features.*.models
# No feature yet means nothing to match; that is fine.
unmatched_ignore_imports_alerting = none

[importlinter:contract:service-purity]
name = Services do not import web or ORM frameworks
type = forbidden
source_modules =
    app.features.*.service
forbidden_modules =
    fastapi
    sqlalchemy
allow_indirect_imports = True

[importlinter:contract:feature-layers]
name = Layers inside each feature (router > dependencies > service > repository > models)
type = layers
containers =
    app.features.*
layers =
    (router)
    (dependencies)
    (service)
    (repository)
    (models)

[importlinter:contract:features-independent]
name = Features are independent (allowed cross-feature imports listed with their ADR)
type = independence
modules =
    app.features.*
ignore_imports =
```

`frontend/.dependency-cruiser.cjs` (the core rules):
```js
module.exports = {
  forbidden: [
    { name: "no-circular", severity: "error", from: {}, to: { circular: true } },
    { name: "no-import-of-routes", severity: "error", from: { pathNot: "^src/app/" }, to: { path: "^src/app/" } },
    { name: "ui-is-presentational", severity: "error", from: { path: "^src/components/ui/" },
      to: { path: ["^src/features/", "^src/lib/(api|auth|env)"] } },
    { name: "features-independent", severity: "error", from: { path: "^src/features/([^/]+)/" },
      to: { path: "^src/features/", pathNot: "^src/features/$1/" } },
  ],
  options: { tsConfig: { fileName: "tsconfig.json" }, doNotFollow: { path: "node_modules" } },
};
```

Rollout follows the enforcement guide: each new rule starts report-only, the existing violations are fixed, and then the rule becomes blocking. Today the backend has no features and the frontend does not exist yet, so all rules can block from day one.

### Cross-cutting conventions
| Concern | Decision | Canonical example |
|---|---|---|
| Errors (backend) | one `AppError` subclass per failure (code, HTTP status, EN/VI message); raised by services; mapped to RFC 9457 problem+json by one handler; DB constraints are mapped by name | `backend/src/app/errors/common.py`, `backend/src/app/db/errors.py` |
| Errors (frontend) | `callApi` turns non-2xx into `ApiError`; actions return `toErrorState(...)`; unexpected errors reach `error.tsx` | `frontend/src/lib/api/call.ts`, `frontend/src/lib/actions/form-state.ts` |
| Logging and tracing | stdout only (Docker collects it); one line per event; `X-Request-ID` created by the web proxy, forwarded to the API, and echoed back. **Change:** add `trace_id` to every backend log line (contextvar set by `RequestContextMiddleware`) and switch to JSON lines in production | `backend/src/app/core/middleware.py` |
| Configuration and secrets | backend: `pydantic-settings` with prefix `APP_`; frontend: `lib/env.ts` (zod, server-only); compose: `env_file: infra/env/<service>.<env>.env` (git-ignored, mode 600); `NEXT_PUBLIC_*` only for public values | `backend/src/app/core/config.py`, `infra/env/api.prod.env.example` |
| Validation at trust boundaries | the backend is the source of truth (Pydantic schemas plus service rules); the frontend uses `noValidate` and shows the backend's field codes; nginx limits body size (`client_max_body_size 2m`) | `backend/src/app/features/<x>/schemas.py` |
| Naming | Python: modules `snake_case`, classes `PascalCase`, tests `test_should_<expectation>_when_<conditions>` in `Test*`; TS: files `kebab-case.ts(x)`, components `PascalCase`, tests `it("should … when …")`; feature folder = singular snake_case entity in both tiers; routes = plural kebab-case | `fk-backend/feature`, `fk-frontend/screen` generators |
| Async and concurrency | backend: async end to end (asyncpg, `AsyncSession` per request, `Transaction` commits once per use case); no blocking I/O in handlers (`asyncio.to_thread` if unavoidable); uniqueness is enforced by DB constraints, not by checks; frontend: Server Components fetch in parallel (`Promise.all`), mutations through Server Actions | `backend/src/app/db/transaction.py` |
| Date, time and money | DB `timestamptz` (UTC); API ISO 8601 with offset; display in `Asia/Ho_Chi_Minh` via next-intl; money as `Decimal` in Python, `NUMERIC(p,s)` in the DB, a **string** in JSON, with the currency code next to it; VND has 0 decimals | `backend/src/app/db/base.py` (timestamps) |
| API contract | FastAPI OpenAPI is the contract; `npm run api:types` regenerates `frontend/src/lib/api/schema.d.ts`; `make types` builds the OpenAPI offline from `create_app` (no running api) and regenerates it; `make check-types` fails when the types drift (CR-002) | `frontend/src/lib/api/client.ts` |

### Testing strategy
| Level | What | Where | Budget |
|---|---|---|---|
| Unit (backend) | services, schemas, mappers, middleware; repositories mocked from Protocols | `backend/tests/unit` | < 5 s total |
| API / integration (backend) | routes with a real PostgreSQL (Testcontainers): contract, errors, constraints, migrations up and down | `backend/tests/api` | < 60 s |
| Unit and component (frontend) | lib, DAL and actions (mocked client), components with Testing Library | `frontend/tests/unit` | < 20 s |
| E2E (full stack) | critical journeys plus axe, against `docker compose up` (web + api + db) | `frontend/tests/e2e` (`E2E_BACKEND=1`) | < 3 min, Chromium in pre-merge; all browsers nightly |
| Container smoke | images build; healthchecks go green; `headercheck --prod` against nginx with a self-signed certificate | `make smoke` | < 3 min |

Test data is synthetic and owned by fixtures and factories. Each test cleans up after itself. Production data is never used.

### Quality gates
| Gate | Make target | Command | Where |
|---|---|---|---|
| Backend lint | `lint-backend` | `ruff check .` | pre-commit, CI |
| Backend code style | `format-backend` | `ruff format --check .` | pre-commit, CI |
| Backend types | `typecheck-backend` | `mypy` (strict) | CI |
| Backend rules | `rules-backend` | `pyguard.py .` + `lint-imports` | CI |
| Backend unit tests | `test-backend-unit` | `pytest -m "not integration"` | CI |
| Backend integration tests | `test-backend-integration` | `pytest -m integration --cov-append` (PostgreSQL via testcontainers) | CI |
| Backend coverage ≥ 90% (branch, unit + integration) | `coverage-backend` | `coverage report --fail-under=90` | CI |
| Frontend lint | `lint-frontend` | `eslint --max-warnings=0` | pre-commit, CI |
| Frontend code style | `format-frontend` | `prettier --check .` | CI |
| Frontend types | `typecheck-frontend` | `tsc --noEmit` | CI |
| Frontend unit tests and coverage ≥ 90% | `test-frontend-unit` | `vitest run --coverage` | CI |
| Frontend rules | `rules-frontend` | `depcruise` + `nextguard.py` | CI |
| Frontend build | `build-frontend` | `next build` | CI |
| API types match the backend | `check-types` | `infra/scripts/api_types.sh check` | CI |
| Compose validity and port rule (D1) | `check-compose` | `docker compose config` + `check_compose_ports.py` | CI |
| Shell scripts | `lint-shell` | shellcheck (warnings and errors), pinned image | CI |
| Dockerfiles | `lint-docker` | hadolint, pinned image | CI |
| Kit and infra Python: lint and style | `lint-kit` | `ruff check .` + `ruff format --check .` | CI |
| Kit tests | `test-kit` | `pytest -m "not slow"` | CI |
| Secret and security scan | `scan-secrets` | `secscan.py scan . --fail-on high` | CI |
| Branch and commit conventions | — | `gitflow.py check-range <branch> <base>..<head>` | hooks and `gitflow.py verify` before a push, CI (pull requests) |
| E2E (Playwright + axe) | `e2e` | dev stack + `playwright test` | CI (every pull request and push) |
| Images and smoke | `smoke` | `infra/scripts/smoke.sh` | CI (pull requests into main or `release/**`, push to main, `v*` tags), before deploy |
| Everything above except conventions, e2e and smoke | `check` (via `check-backend`, `check-frontend`, `check-kit`, `check-infra`) | | locally before pushing |

CI is GitHub Actions (`.github/workflows/ci.yml`, CR-003). One job per area and **one named step per gate**, each calling the Makefile target above, so a red check names what failed and CI and a developer machine run the same commands (CR-004). Each job writes its test counts and coverage to the GitHub job summary (`infra/scripts/ci_summary.py`) and uploads its JUnit reports when it fails. Actions and linter images are pinned to digests; the workflow token is read-only; no secrets are used. `tests/kit/test_ci_workflow.py` fails when a `make check` gate has no step of its own. The jobs are required status checks in the branch protection of `develop` and `main`. When GitHub cannot start them (out of credit), `make check` and `make e2e` run locally in their place, and the merge commit records it (ADR-0006).

### Agent conventions (copied to AGENTS.md after approval)
- Layout: backend features in `backend/src/app/features/<feature>/` (generate them with `fk-backend/feature`); frontend features in `frontend/src/features/<feature>/` plus routes in `frontend/src/app/<route>/` (`fk-frontend/screen`).
- Dependency rules B1-B5, F1-F5, D1 (SYS-001). Never add an `ignore_imports` entry or a dependency-cruiser exception without an ADR.
- Canonical examples: the files in §Cross-cutting conventions.
- Commands: `make up`, `make check`, `make types`, `make e2e`.

## Interfaces
| From → To | Protocol | Contract | Sync/async | Auth |
|---|---|---|---|---|
| Browser → nginx → web | HTTPS (HTTP/2) | pages, Server Actions (POST) | sync | httpOnly session cookie (BFF) |
| web → api | HTTP/1.1 JSON on the internal network | FastAPI OpenAPI → `schema.d.ts` | sync | `Authorization: Bearer` (from the session), `Accept-Language`, `X-Request-ID` |
| api → db | PostgreSQL wire protocol | Alembic migrations | sync | app DB user (least privilege, not superuser) |

## Quality attributes
| Driver | Tactic | Verified by |
|---|---|---|
| Change stays local | feature-first folders in both tiers; generators produce whole slices | rules B1-B5, F1-F5 in CI |
| Security | BFF; only nginx exposed; nonce CSP; security headers in both tiers; non-root containers; secrets in git-ignored env files | `nextguard`, `secscan`, `headercheck --prod`, D1 check |
| Operability on one VM | healthchecks; `restart: unless-stopped`; one-shot migrations before api; stdout logs with trace id | `make smoke` |
| Fast feedback | unit tests without I/O; Testcontainers only at the API level; budgets per level | CI timings |

## Cross-cutting concerns
- **AuthN/AuthZ:** the web session cookie (httpOnly) carries the backend token server-side. The backend authorises every request. proxy.ts is optimistic only. There is no login yet; add it with a REQ.
- **Config and secrets:** see §Cross-cutting conventions. Production env files live only on the server (mode 600), with a git-ignored `.example` next to each.
- **Observability:** stdout logs (`docker compose logs`) with the trace id end to end, plus healthchecks. Metrics and tracing (OpenTelemetry) can come later through a REQ.
- **Errors, retries, idempotency:** problem+json with a code and trace id. web → api has no automatic retries for mutations. Uniqueness comes from DB constraints.
- **Privacy / PII:** no PII is stored yet. Logs never contain tokens or passwords (secscan SPY012).

## Deployment
- **Environments:**
  - *dev*: `compose.yaml` + `compose.override.yaml`, auto-merged by `docker compose up` (`make up`). Dev runs the production web image; hot reload for the frontend is `npm run dev` on the host. The `app` and `data` networks are internal only in `compose.prod.yaml`, because dev publishes ports on 127.0.0.1 (CR-001);
  - *prod*: `docker compose -f compose.yaml -f compose.prod.yaml up -d --build` on one VM.
- **Images** (ADR-0004):
  - multi-stage, non-root, pinned base images;
  - backend: uv `--frozen --no-dev` with bytecode;
  - frontend: Next.js `output: "standalone"`, started with `node server.js`.
- **Order:** db healthy → migrate exits 0 → api healthy → web healthy → nginx.
- **TLS:** certbot (webroot) renews certificates every 12 h; nginx reloads every 6 h. The first certificate is issued once with `make cert-init` (ADR-0004).
- **Backup and DR:** daily `pg_dump` to off-host storage, plus a restore test every month (TASK; not designed here).

## Decisions
- ADR-0001 Monorepo with one compose stack
- ADR-0002 Backend: feature-first modular monolith, layered inside each feature
- ADR-0003 Frontend: Next.js BFF with feature folders
- ADR-0004 Containers: multi-stage images, compose base/override/prod, Nginx TLS
- ADR-0006 Task branches merge into develop through CI, releases go to main by tag and pull request

## Migration plan (becomes TASKs after approval; each one is a small, green step)
1. **Root stack:** move `backend/docker-compose.yml` to the root as `compose.yaml` + `compose.override.yaml`; add `infra/env/*.example`, the `Makefile`, and the `.gitignore` entries.
2. **Backend image and rules:** `backend/Dockerfile`, `.dockerignore`; `import-linter` dev dependency + `.importlinter` (wildcard spike for B4); trace id in logs.
3. **Frontend:** scaffold `frontend/` with fk-frontend/scaffold; set `output: "standalone"`; add `Dockerfile`, `.dockerignore`, `.dependency-cruiser.cjs`; `make types`.
4. **Prod stack:** `compose.prod.yaml`, `infra/nginx/`, certbot, D1 check, `make smoke` (self-signed TLS locally).
5. **Kit:** put the Dockerfiles and rule configs into `fk-backend/scaffold`, `fk-frontend/scaffold` and a compose template, so new projects get them; add kit tests.
6. **Docs:** write AGENTS.md *Conventions*; update the DOD-001 gates (done in draft); run `check.py`.

## Risks
| Risk | Impact | Mitigation |
|---|---|---|
| A new platform module starts importing features | cycles, a platform tied to features | the B3 exception is limited to `app.db.models -> app.features.*.models`; anything else fails `lint-imports` |
| One VM is a single point of failure | downtime during host failure | backups and a restore runbook; revisit if an availability NFR appears (flip in ADR-0004) |
| Certificate renewal fails silently | site down after 90 days | certbot renews every 12 h; a smoke check of the expiry date; alert TBD |
| The Next.js standalone image misses `public/` or `.next/static` | broken assets in prod | explicit COPY steps + `make smoke` loads a static asset |

## Open questions
1. TBD(domain name and email for Let's Encrypt; needed only at the first deploy)
2. Resolved by CR-003: GitHub Actions.
