---
name: fk-py-quality
description: Quality rules and gates for the Python FastAPI backend, covering SOLID, OOP service and repository classes, clean code limits, no magic numbers or strings, layered imports, and error-handling hygiene. It runs pyguard.py (an AST checker for layers, magic values, HTTPException, blind excepts, test naming, and source changed without tests) together with strict ruff and mypy. Use after writing or changing backend code, before reporting a backend task as done, or when asked to review Python code quality.
---

# fk-py-quality

## Gates (all must be clean)

```bash
for b in .claude/skills ../.claude/skills "$HOME/.claude/skills"; do [ -d "$b/fk-py-quality" ] && PYK="$b" && break; done
uv run ruff check . && uv run ruff format --check . && uv run mypy      # strict
python3 "$PYK/fk-py-quality/scripts/pyguard.py" .                       # project rules
python3 "$PYK/fk-py-quality/scripts/pyguard.py" . --changed origin/main --only SYNC
uv run pytest                                                           # ≥ 90% branch coverage
```

Silence a single pyguard line only with a reason:
`# pyguard: ignore[MAGIC001] ISO week has 7 days`.

## Rules

**SOLID**
- **S:** one reason to change per class.
  - Router: HTTP.
  - Service: use cases.
  - Repository: queries.
  - Schemas: contracts.
  - Errors: failure vocabulary.
  - Constants: values.
- **O:**
  - A new error means a new subclass.
  - A new constraint mapping is a registry call.
  - A new route is an include at the marker.
  - None of these edit a central switch.
- **L:** repository implementations honour their Protocol; error subclasses keep their
  category's meaning.
- **I:** a feature's repository Protocol lists only what its service uses. `Transaction`
  has only commit and rollback.
- **D:** services receive Protocols. Only `dependencies.py` names concrete classes, so
  tests inject mocks.

**OOP**
- Use cases are methods on a `<Name>Service` class with injected collaborators. There
  are no module-level business functions.
- Pure helpers go in `core/`.

**Clean code**
- Intent-revealing names.
- A function is ≤ 40 lines, has ≤ 5 parameters and nests ≤ 3 levels.
- Return early.
- No `print`, no `global`, no mutable defaults, no commented-out code, no dead code.
- Full type hints; mypy strict, with no `Any` leaking from public functions.
- Async all the way: no blocking I/O in async code; `selectinload` instead of lazy loads.

**No magic values**
- Numbers other than 0, 1 and -1 live in `constants.py`, `Settings` or an Enum.
- Use `http.HTTPStatus`, never a bare int.
- Strings compared against or shown to users live in an Enum, a constant or an error
  class.
- Docstrings, log formats, dict keys and OpenAPI `description=` are allowed.

**Errors:** see `fk-py-errors`.
- Never `HTTPException`, never a bare `except`.
- `except Exception` only to re-raise.
- No builtin exceptions raised in features.

**Security**
- Validate at the boundary with Pydantic.
- Parameters are always bound, never built with f-string SQL.
- No secrets in code or logs; no internals in responses.

## pyguard rule groups

| Group | Catches |
|---|---|
| LAYER | router→repository/models/sqlalchemy, service→fastapi/sqlalchemy, repository→service/schemas, schemas→models, core→features/api/db, cross-feature reach into models or repository |
| MAGIC | magic numbers (hints `HTTPStatus` for 100-599), string-literal comparisons, literal `detail=`/`message=` |
| ERR | HTTPException, bare except, blind except without re-raise, `except: pass`, builtin raises in features |
| OOP | service.py without a `*Service` class or with module functions; repository.py without a Protocol |
| CLEAN | function length, parameters, nesting, print, mutable default, global |
| TEST | test names not `test_should_<expectation>_when_<conditions>`, tests outside a `Test*` class |
| SYNC | source module changed with no changed test importing it (`--changed <base>`) |
