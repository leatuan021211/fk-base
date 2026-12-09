---
id: TASK-014
type: task
title: "A task is done only when approved and evidenced"
status: approved
version: 1
updated: 2026-12-09
lang: en
links: [SYS-001, DOD-001]
state: done
owner: planner
estimate: M
depends_on: []
parallel: false
---

# TASK-014 A task is done only when approved and evidenced

## Summary
check.py errors when a task has state done but its doc is not approved, still has an unticked DoD box, or has no Evidence section with at least one line; it warns when work started (doing/review) on a task that is not approved. gitflow.py start refuses a task whose doc is missing or not approved (when the project has specs/tasks). The planner, fk-task-breakdown and the TASK template say: tick a DoD box only with its evidence, recorded under Evidence. TASK-007..014 get their Evidence sections.

## Files
- Modify: `.claude/skills/fk-workspace/scripts/check.py`, `.claude/skills/fk-git-flow/scripts/gitflow.py`, `.claude/skills/fk-git-flow/SKILL.md`, `.claude/skills/fk-task-breakdown/SKILL.md`, `.claude/skills/fk-task-breakdown/template.md`, `.claude/agents/planner.md`
- Modify: `specs/tasks/TASK-007..014` (Evidence)
- Test: `tests/kit/test_workspace.py`, `tests/kit/test_git_flow.py`

## Definition of done
- [x] DOD-001 (all lines that apply)
- [x] New check.py tests fail before the change and pass after
- [x] New gitflow start tests fail before and pass after
- [x] `check.py specs` → 0 errors with the backfilled evidence
- [x] `make check` → exit 0

## Evidence (2026-12-09)
- New check.py tests (TestTaskCompletion) before the change → 6 failed, 2 passed; after → `test_workspace.py` 21 passed
- New gitflow start tests before → 2 failed; after → `test_git_flow.py` 50 passed
- `check.py specs` with the new rule → 7 errors (TASK-007..013 had no Evidence); after the backfill → 0 errors
- `make check` → exit 0 (backend 113, frontend 95, types in sync, secscan 0 high); `uv run pytest -m "not slow"` → 468 passed, 2 skipped
- User approval of the task before work started: 2026-12-09
