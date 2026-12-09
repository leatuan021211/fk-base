---
id: TASK-006
type: task
title: "AGENTS.MD conventions and docs match the new layout"
status: approved
version: 1
updated: 2026-12-09
lang: en
links: [SYS-001, ADR-0001, ADR-0002, ADR-0003, ADR-0004]
state: done
owner: planner
estimate: S
depends_on: [TASK-005]
parallel: false
---

# TASK-006 AGENTS.MD conventions and docs match the new layout

## Summary
AGENTS.MD gets the *Conventions* section from SYS-001; README EN/VI describe the stack commands; `check.py specs` 0 errors.

## Files
- Modify: `AGENTS.MD`, `README.md`, `README.vi.md`

## Steps
- [x] Baseline: `make check` (or the backend gates before TASK-001) green
- [x] Implement in small steps; keep the gates green after each
- [x] Verify the task checks below with fresh output
- [x] Update SYS-001 if the result diverges (change request if it changes a decision)

## Definition of done
- [x] DOD-001 (all lines that apply)
- [x] `check.py specs` → 0 errors
- [x] kit structure tests green

## Risk / rollback
- Rollback: revert this task's files; earlier tasks keep working.

## Evidence (2026-12-09)
- AGENTS.MD has *Conventions* and *Git workflow*; README EN/VI have *Running the app*; `check.py specs` → 0 errors; kit structure tests green.
