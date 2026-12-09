---
name: fk-py-scaffold
description: Create a Python backend project with FastAPI, Pydantic v2, async SQLAlchemy 2 on PostgreSQL, and Alembic, laid out as router → service → repository with dependency injection, a transaction protocol, an error hierarchy where every failure has its own code and EN/VI message (RFC 9457 problem+json), constants instead of magic values, strict ruff and mypy, and pytest with PostgreSQL fixtures and 90% branch coverage. Use when starting a new Python API or backend service, or when asked how the Python backend is structured.
---

# fk-py-scaffold

```bash
for b in .claude/skills ../.claude/skills "$HOME/.claude/skills"; do [ -d "$b/fk-py-scaffold" ] && PYK="$b" && break; done
python3 "$PYK/fk-py-scaffold/scripts/scaffold.py" <dir> [--name my-service] [--force]
cd <dir> && uv sync && cp .env.example .env && docker compose up -d db
uv run pytest            # all tests; starts PostgreSQL in Docker when TEST_DATABASE_URL is unset
uv run uvicorn app.main:create_app --factory --reload
```

Then add features with `fk-py-feature`.

## Layout

```
src/app/
  main.py            create_app(settings): lifespan engine, middleware, handlers, routers
  core/              config (Settings), constants, i18n, middleware (trace id), pagination, logging
  db/                base (Entity, naming convention), session, errors (SQLSTATE → AppError,
                     constraint registry), transaction (Protocol + SQLAlchemy), repository (generic)
  errors/            base (AppError + categories + translations), common (shared errors),
                     validation (one code per Pydantic error type), handlers, responses, schemas
  api/               router (feature markers), dependencies (SessionDep), pagination, health
  features/<name>/   constants, models, schemas, errors, repository, service, dependencies, router
migrations/          Alembic, async env, ruff hooks on new revisions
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

- **Router:** parses the request, calls one service method, shapes the reply. It never
  touches SQLAlchemy.
- **Service:** holds the use cases and business rules. It depends on Protocols, raises
  AppErrors and commits through `Transaction`. It never imports FastAPI or SQLAlchemy.
- **Repository:** handles queries. Driver errors are translated into AppErrors at the
  repository and transaction boundary.

`fk-py-quality/scripts/pyguard.py` enforces these rules.

## Error contract

Every response for a failure is `application/problem+json`:

```json
{"type": "https://errors.<project>.local/product-not-found", "title": "Not Found",
 "status": 404, "detail": "Product 3f… was not found.", "code": "PRODUCT_NOT_FOUND",
 "instance": "/api/v1/products/3f…", "trace_id": "9c…",
 "errors": [{"field": "body.name", "code": "TEXT_TOO_LONG", "message": "…"}]}
```

- The language comes from `Accept-Language` (en, vi); `Content-Language` echoes it.
- `X-Request-ID` is reused when it is safe, otherwise generated.
- What is covered out of the box:
  - unknown route and wrong method;
  - malformed JSON;
  - each Pydantic error type, plus custom `not_nullable`;
  - 401, 403 and other framework statuses;
  - unique, foreign-key, not-null, check, too-long and out-of-range database errors;
  - serialization and deadlock conflicts, statement timeout, pool exhaustion and
    connection loss;
  - any unhandled exception, answered as 500 without leaking internals.

See `fk-py-errors` for how to add errors.

## Settings

Settings are read from `APP_*` environment variables or `.env`:
- `APP_DATABASE_URL` (asyncpg only);
- pool size and timeouts, and statement timeout;
- default language;
- error type base URL;
- environment (docs are off in production).

Never read `os.environ` elsewhere; inject `Settings`.
