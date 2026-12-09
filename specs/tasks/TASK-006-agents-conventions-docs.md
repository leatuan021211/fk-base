---
id: TASK-006
type: task
title: "AGENTS.MD conventions and docs match the new layout"
status: approved
version: 1
updated: 2026-12-09
lang: en
links: [SYS-001, ADR-0001, ADR-0002, ADR-0003, ADR-0004]
state: review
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
- [ ] Baseline: `make check` (or the backend gates before TASK-001) green
- [ ] Implement in small steps; keep the gates green after each
- [ ] Verify the task checks below with fresh output
- [ ] Update SYS-001 if the result diverges (change request if it changes a decision)

## Definition of done
- [ ] DOD-001 (all lines that apply)
- [ ] `check.py specs` → 0 errors
- [ ] kit structure tests green

## Risk / rollback
- Rollback: revert this task's files; earlier tasks keep working.
