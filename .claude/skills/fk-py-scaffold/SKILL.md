---
name: fk-py-scaffold
description: Create a Python backend with FastAPI, Pydantic v2, async SQLAlchemy 2 on PostgreSQL and Alembic, laid out as router → service → repository, with one code and EN/VI message per error (RFC 9457), strict ruff and mypy, and pytest at 90% branch coverage. Use when starting a new Python API or backend service, or when asked how the Python backend is structured.
---

# fk-py-scaffold

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/scaffold.py" <dir> [--name my-service] [--force]
cd <dir> && uv sync && cp .env.example .env && docker compose up -d db
uv run pytest            # starts PostgreSQL in Docker when TEST_DATABASE_URL is unset
uv run uvicorn app.main:create_app --factory --reload
docker build -t <name>-api .
```

Then add features with `fk-py-feature`.

## Layout

```
src/app/
  main.py            create_app(settings): lifespan engine, middleware, handlers, routers
  core/              config (Settings), constants, i18n, middleware (trace id, security headers), logging
  db/                base (Entity, naming convention), session, errors (SQLSTATE → AppError,
                     constraint registry), transaction (Protocol + SQLAlchemy), repository (generic)
  errors/            base (AppError, categories, translations), common, validation, handlers, responses
  api/               router (feature markers), dependencies (SessionDep), pagination, openapi, health
  features/<name>/   constants, models, schemas, errors, repository, service, dependencies, router
migrations/          Alembic, async env
tests/               conftest (DB fixtures), unit/ (no DB), api/ (HTTP + PostgreSQL)
```

## Dependency direction

```
router ──► service ──► repository (Protocol) ◄── SqlAlchemyRepository
   │          │                                      │
schemas    models, errors, Transaction (Protocol)    db.errors (translate)
   ▲
dependencies.py  = composition root: the only module that names concrete classes
```

- The router never touches SQLAlchemy; the service never imports FastAPI or SQLAlchemy and commits
  through `Transaction`; driver errors become AppErrors at the repository and transaction boundary.
- `core`, `db` and `errors` never import `features` or `api`. Features are independent: a
  cross-feature import goes through the other feature's package root and is listed under
  `ignore_imports` with the ADR that allows it.

`pyguard.py` (`fk-py-quality`) and `lint-imports` (`.importlinter`) enforce this.

## What you get without writing it

- **Errors:** every failure is `application/problem+json`, in the `Accept-Language` language, also
  for unknown routes, malformed JSON, database constraints, deadlocks, timeouts, lost connections
  and unhandled exceptions:

  ```json
  {"type": "https://errors.<project>.local/product-not-found", "title": "Not Found",
   "status": 404, "detail": "Product 3f… was not found.", "code": "PRODUCT_NOT_FOUND",
   "instance": "/api/v1/products/3f…", "trace_id": "9c…",
   "errors": [{"field": "body.name", "code": "TEXT_TOO_LONG", "message": "…"}]}
  ```
- **Tracing:** each log line carries `trace_id` (the request's `X-Request-ID`). Production writes
  JSON lines.
- **Security headers** on every response, HSTS in production. A route that sets one keeps its own
  value, for example a cacheable public endpoint.
- **Container:** multi-stage, non-root, healthcheck on `/health/ready`. Run `alembic upgrade head`
  with the same image as a one-shot service before the api starts.
- **Settings** come from `APP_*` variables or `.env`; inject `Settings`, never read `os.environ`.
  API docs are off when `APP_ENVIRONMENT=production`.
