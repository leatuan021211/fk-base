---
id: DOD-001
type: dod
title: Project-wide definition of done
status: approved
version: 2
updated: 2026-12-23
lang: en
links: [SYS-001]
---

# DOD-001 Project-wide definition of done

Applies to every TASK unless the task's own *Definition of done* overrides a line (and says why).

## Definition of done

- [ ] Every acceptance criterion of the linked REQ(s) verified with evidence (command output, screenshot, test name)
- [ ] Automated tests added or updated in the same change; full suites green (gates from SYS-001 §Quality gates):
  - backend: `cd backend && uv run pytest` (line + branch coverage ≥ 90%)
  - frontend: `cd frontend && npm run check` (eslint 0 warnings, tsc, vitest coverage ≥ 90%)
  - e2e for changed journeys: `make e2e` (Playwright + axe, Chromium)
- [ ] Static gates clean:
  - backend: `uv run ruff format --check . && uv run ruff check . && uv run mypy`, `pyguard.py .` 0 findings, `uv run lint-imports`
  - frontend: `npx depcruise src`, `nextguard.py .` 0 findings
  - repo: `secscan.py scan . --fail-on high`, `make check-compose`
- [ ] Builds succeed: `cd frontend && npm run build`; images and stack healthy: `make smoke` (when Dockerfiles, compose or infra changed)
- [ ] Kit changed (`.claude/`): `uv run pytest -m "not slow"` at the repo root (full `uv run pytest` when templates or generators changed)
- [ ] One command for all of the above except e2e and smoke: `make check`
- [ ] No new TODO/FIXME without a linked TASK
- [ ] Affected specs updated (TS/DB/FLOW/UI) and `check.py` = 0 errors
- [ ] CHANGELOG line added if an approved doc changed
- [ ] Changed screens seen in a browser and matching their HTML design (`fk-test-ui`)
- [ ] Covered by the user's request or approval, and merged into `develop` on green CI (ADR-0006); only the user merges into `main`

## Open questions

- Commands that depend on migration plan steps 1-4 (`make`, `lint-imports`, `depcruise`, `frontend/`) apply once those tasks are done; until then, run the backend gates directly.
