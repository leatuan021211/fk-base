---
id: TASK-016
type: task
title: "CI shows lint, style, unit, integration and e2e as separate steps"
status: approved
version: 1
updated: 2026-12-09
lang: en
links: [SYS-001, DOD-001]
state: done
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
- [x] DOD-001 (all lines that apply)
- [x] Each new target fails on a planted fault (lint error, unformatted file, type error, failing unit test, failing integration test, shellcheck and hadolint finding) and passes once it is removed
- [x] Unit and integration run separately and the combined branch coverage is still ≥ 90%
- [x] `make check` → exit 0 and runs every new target
- [x] A pull request shows one named step per gate, all green; the job summary shows test counts and coverage
- [x] `uv run pytest` (full kit suite, generators included) green
- [x] CR-004 decided by the user; SYS-001 updated only if accepted

## Evidence (2026-12-09)
- Planted one fault per target, ran it, restored the file: lint-backend, format-backend, typecheck-backend, rules-backend, test-backend-unit, test-backend-integration, lint-frontend, format-frontend, typecheck-frontend, test-frontend-unit, lint-kit, lint-shell, lint-docker, test-kit → each exit 2 with the fault, exit 0 restored. coverage-backend was not given a planted fault; its threshold is the one already enforced before (90%)
- Backend split: unit 112 tests (195 cases with subtests), integration 1 test (the tests that use the database; the marker is set by conftest); combined branch coverage 95% (`coverage report --fail-under=90` → exit 0)
- `make check` → exit 0 and runs every new target; `make e2e` → 6 passed with the JUnit reporter; full kit suite `uv run pytest` → 499 passed, 2 skipped
- `tests/kit/test_ci_workflow.py` → 11 passed (new rules fail on a missing leaf gate, an aggregate target in CI, an unnamed make step); `tests/kit/test_ci_summary.py` → 4 passed (before the script existed → 4 failed); the generator Prettier test fails without the new_screen.py change and passes with it
- shellcheck found 2 real warnings (install.sh parsed ls); fixed, output of install.sh identical before and after (10 agents, 48 skills). hadolint: 0 findings on 4 Dockerfiles
- CR-004 accepted by the user and implemented: SYS-001 v5
- User approval of the task, Prettier and Docker-run linters before work started: 2026-12-09
- GitHub Actions run 48292106417 (pull request #3, 7a2e26e) → success: backend 7 named gate steps, frontend 6, kit 3, shell/Dockerfile 2, compose, types, conventions and e2e all success; smoke skipped as designed; the Job summary steps succeeded (their rendered content was not inspected through the API). The earlier run 48291979754 (98bec99) was cancelled by the concurrency rule when 7a2e26e was pushed
