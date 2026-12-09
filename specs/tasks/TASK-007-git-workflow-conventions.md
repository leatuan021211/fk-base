---
id: TASK-007
type: task
title: "Branch, commit and release conventions with enforcing hooks"
status: approved
version: 1
updated: 2026-12-09
lang: en
links: [ADR-0005]
state: done
owner: planner
estimate: M
depends_on: []
parallel: false
---

# TASK-007 Branch, commit and release conventions with enforcing hooks

## Summary
ADR-0005 is written down and enforced: skill `fk-git-flow` (gitflow.py: init, start, release, finish-release, checks, hooks), AGENTS.MD *Git workflow*, `make hooks`, kit tests.

## Files
- Create: `.claude/skills/fk-git-flow/SKILL.md`, `.claude/skills/fk-git-flow/scripts/gitflow.py`, `.githooks/*`
- Create: `specs/decisions/ADR-0005-branch-commit-release-conventions.md` (+ VI)
- Modify: `AGENTS.MD`, `Makefile`, `README.md`, `README.vi.md`, planner/backend/frontend agents, fk-workspace router
- Test: `tests/kit/test_git_flow.py`

## Definition of done
- [x] `uv run pytest tests/kit/test_git_flow.py` → 44 passed (5 runs in a row)
- [x] `uv run pytest -m "not slow"` green; `check.py specs` 0 errors
- [x] The user approves ADR-0005

## Evidence (2026-12-09)
- `uv run pytest tests/kit/test_git_flow.py` → 44 passed, 5 runs in a row; quick kit suite green; `check.py specs` → 0 errors
- `.githooks/commit-msg` on the message "bad" → exit 1 with the expected form
- User approval of ADR-0005 and the task: 2026-12-09
