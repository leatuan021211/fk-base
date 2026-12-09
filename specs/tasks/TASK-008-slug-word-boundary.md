---
id: TASK-008
type: task
title: "Branch slugs are cut at a word boundary"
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

# TASK-008 Branch slugs are cut at a word boundary

## Summary
gitflow.py slugify cuts long titles after the last whole word within 40 characters instead of mid-word (seen: feature/TASK-004_…-tls-and-smok).

## Files
- Modify: `.claude/skills/fk-git-flow/scripts/gitflow.py`
- Test: `tests/kit/test_git_flow.py`

## Definition of done
- [x] DOD-001 (all lines that apply)
- [x] A 60-character title gives a slug ending in a whole word
- [x] `uv run pytest tests/kit/test_git_flow.py` green

## Evidence (2026-12-09)
- New word-boundary test before the fix → `assert 'feature/TASK...-tls-and-smok' == 'feature/TASK...nginx-tls-and'` failed; after → passed
- `uv run pytest -m "not slow"` → 456 passed, 2 skipped
- User approval (after the work, see TASK-014): 2026-12-09
