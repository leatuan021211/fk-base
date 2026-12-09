---
id: TASK-005
type: task
title: "Kit templates ship the Docker and rule files"
status: approved
version: 1
updated: 2026-12-09
lang: en
links: [SYS-001, ADR-0001, ADR-0002, ADR-0003, ADR-0004]
state: review
owner: refactorer
estimate: M
depends_on: [TASK-004]
parallel: false
---

# TASK-005 Kit templates ship the Docker and rule files

## Summary
`fk-py-scaffold` ships Dockerfile, .dockerignore, .importlinter and the trace-id logging; `fk-next-scaffold` ships Dockerfile, .dockerignore, .dependency-cruiser.cjs and standalone output; kit tests check the generated projects contain them and pass their rule checks.

## Files
- Modify: `.claude/skills/fk-py-scaffold/template/**`, `.claude/skills/fk-next-scaffold/template/**`, both SKILL.md
- Test: `tests/kit/test_generators.py`

## Steps
- [ ] Baseline: `make check` (or the backend gates before TASK-001) green
- [ ] Implement in small steps; keep the gates green after each
- [ ] Verify the task checks below with fresh output
- [ ] Update SYS-001 if the result diverges (change request if it changes a decision)

## Definition of done
- [ ] DOD-001 (all lines that apply)
- [ ] `uv run pytest` (kit, incl. slow) green
- [ ] generated backend: `lint-imports` passes

## Risk / rollback
- Rollback: revert this task's files; earlier tasks keep working.
