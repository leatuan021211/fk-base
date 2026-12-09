---
id: TASK-016
type: task
title: "CI shows lint, style, unit, integration and e2e as separate steps"
status: approved
version: 1
updated: 2026-12-09
lang: en
links: [SYS-001, DOD-001]
state: doing
owner: backend-engineer
estimate: M
depends_on: [TASK-015]
parallel: false
---

# TASK-016 CI shows lint, style, unit, integration and e2e as separate steps

## Summary
Split every gate into named Makefile targets and call each as its own CI step, so a red check names what failed. Backend: lint-backend (ruff check), format-backend (ruff format --check), typecheck-backend (mypy), rules-backend (pyguard, lint-imports), test-backend-unit (tests/unit), test-backend-integration (tests/api, PostgreSQL via testcontainers); coverage of both parts is combined and gated at 90% branch in one step. Frontend: lint-frontend (eslint), format-frontend (Prettier --check, new), typecheck-frontend (tsc), test-frontend-unit (vitest + coverage 90%), rules-frontend (depcruise, nextguard), build-frontend. Kit: lint-kit (ruff check + format --check on tests/kit, new). Infra: lint-infra (shellcheck on infra/scripts and .githooks, hadolint on both Dockerfiles, new; both run from pinned Docker images so nothing is installed locally). e2e unchanged. The existing check-* targets and make check become aggregates of these, so local and CI stay one set of commands. Test reports: JUnit XML from pytest and vitest and the coverage summary go to the job summary and, on failure, an artifact. The scaffold templates (fk-py-scaffold, fk-next-scaffold) get the same targets and Prettier config. SYS-001 gates table updated through CR-004.

## Files
- Modify: `Makefile`, `.github/workflows/ci.yml`, `backend/pyproject.toml` (coverage combine)
- Create: `frontend/.prettierrc.json`, `frontend/.prettierignore`; reformat `frontend/` once (one formatting-only commit)
- Modify: `frontend/package.json` (prettier, format scripts), `.claude/skills/fk-py-scaffold/template/`, `.claude/skills/fk-next-scaffold/template/`
- Modify: `specs/design/system/SYS-001-*` (after CR-004), `AGENTS.MD`, `README*.md`
- Test: `tests/kit/test_ci_workflow.py` (every gate target has a CI step), `tests/kit/test_generators.py` (scaffolds pass the new targets)

## Definition of done
- [ ] DOD-001 (all lines that apply)
- [ ] Each new target fails on a planted fault (lint error, unformatted file, type error, failing unit test, failing integration test, shellcheck and hadolint finding) and passes once it is removed
- [ ] Unit and integration run separately and the combined branch coverage is still ≥ 90%
- [ ] `make check` → exit 0 and runs every new target
- [ ] A pull request shows one named step per gate, all green; the job summary shows test counts and coverage
- [ ] `uv run pytest` (full kit suite, generators included) green
- [ ] CR-004 decided by the user; SYS-001 updated only if accepted
