---
name: fk-backend
description: "Python FastAPI backend: new project, endpoints, resources and migrations, a code and message per error, pytest tests and coverage, code rules and gates. Use to create, change, test or check Python backend code."
---

# fk-backend

The gates and rules below hold for every backend change.

## Guides

Read only the guide you need. In a guide, `<fk-backend>` stands for this folder: `${CLAUDE_SKILL_DIR}`.

| Work | Guide |
|---|---|
| New project, or how it is structured | [scaffold/guide.md](scaffold/guide.md) |
| New resource, endpoint or table; migrations | [feature/guide.md](feature/guide.md) |
| A code, status and message for each failure | [errors/guide.md](errors/guide.md) |
| pytest: cases, fixtures, mocks, coverage | [testing/guide.md](testing/guide.md) |

## Gates (all clean before DONE)

```bash
uv run ruff check --fix . && uv run ruff format . && uv run mypy
python3 "${CLAUDE_SKILL_DIR}/scripts/pyguard.py" .
python3 "${CLAUDE_SKILL_DIR}/scripts/pyguard.py" . --changed origin/develop --only SYNC   # source changed without its tests
uv run lint-imports
uv run pytest                                                           # ≥ 90% branch coverage
```

`pyguard.py --help` lists the rule groups (LAYER, MAGIC, ERR, OOP, CLEAN, TEST, SYNC). Limits are in
`[tool.pyguard]`. Silence one line only with a reason:
`# pyguard: ignore[MAGIC001] ISO week has 7 days`.

## What the tools cannot check

- **One reason to change per class:** router = HTTP, service = use cases, repository = queries,
  schemas = contracts, errors = failure vocabulary, constants = values.
- **Extend without editing a switch:** a new error is a subclass, a new constraint mapping is a
  registry call, a new route is an include at the marker.
- **Protocols stay small:** a repository Protocol lists only what its service uses. Only
  `dependencies.py` names concrete classes, so tests can inject mocks.
- **Business logic lives in a `<Name>Service` method.** Pure helpers go in `core/`.
- An error subclass keeps the meaning of its category (`fk-backend/errors`).
- No `Any` leaks from a public function; no blocking I/O in async code.
- SQL parameters are always bound; no secrets or internals in logs or responses.

In a review, report `file:line`, the rule, why it matters here, and the fix.
