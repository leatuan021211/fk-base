---
id: TASK-013
type: task
title: "Release candidates in parent-first order"
status: approved
version: 1
updated: 2026-12-09
lang: en
links: [SYS-001, DOD-001]
state: done
owner: refactorer
estimate: S
depends_on: []
parallel: false
---

# TASK-013 Release candidates in parent-first order

## Summary
gitflow.py release lists candidates with --topo-order, so a commit never comes before the one it builds on, even when commit dates are skewed; picking in the listed order is safe.

## Files
- Modify: `.claude/skills/fk-git-flow/scripts/gitflow.py`
- Test: `tests/kit/test_git_flow.py`

## Definition of done
- [x] DOD-001 (all lines that apply)
- [x] The skewed-date test fails before the fix and passes after
- [x] `uv run pytest tests/kit/test_git_flow.py` green

## Evidence (2026-12-09)
- Skewed-date test before the fix → `assert 95 < 61` failed; after → `test_git_flow.py` 47 passed; `make check` → exit 0
- Used for release 0.1.0: 23 candidates listed parent-first, all cherry-picked without conflict
- User approval (after the work, see TASK-014): 2026-12-09
