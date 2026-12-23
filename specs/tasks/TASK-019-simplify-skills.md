---
id: TASK-019
type: task
title: "Simplify the 49 skills to what Claude would not do unprompted"
status: review
version: 1
updated: 2026-12-23
lang: en
links: [SYS-001, DOD-001]
state: review
owner: refactorer
estimate: M
depends_on: [TASK-018]
parallel: false
---

# TASK-019 Simplify the 49 skills to what Claude would not do unprompted

## Summary
Cut every `SKILL.md` to its own commands, decisions, tables and done-criteria. Remove generic advice, text repeated across skills, and rules that a template, a linter or `--help` already states. Call scripts through `${CLAUDE_SKILL_DIR}`. Stop four checkers from passing when they checked nothing.

## Files
- Modify: all 49 `.claude/skills/*/SKILL.md`; `AGENTS.MD` (how to write a skill)
- Modify: `pyguard.py`, `nextguard.py`, `slopscan.py`, `secscan.py`
- Test: `tests/kit/test_structure.py`, `tests/kit/test_quality_tools.py`

## Definition of done
- [x] The bodies are at least a third shorter, and every "Use when" sentence is unchanged
- [x] Each command block works on its own in a new shell (test)
- [x] Each script path in a skill exists (test)
- [x] A checker that found no file to check exits 2 (test)
- [ ] Routing measured again by a model that sees only names and descriptions

## Evidence (2026-12-23)
- Size: bodies 189,863 → 113,724 characters (-40%); descriptions 21,716 → 18,734 (-14%)
- Before, 8 skills had a command block that used a path variable set in another block. Each Bash call is a new shell without that variable, so those commands failed. 20 skills carried the same search loop. The new test fails on the old text of `fk-py-feature`, `fk-sec-scan` and `fk-test-design`
- `${CLAUDE_SKILL_DIR}` was seen replaced by the real folder in a loaded skill
- 35 documented commands run as written; the failures were a missing `src/` or `app.css` in the test folder, a search with no hit, and a branch name off the convention
- Before, `slopscan.py nope/`, `pyguard.py`, `nextguard.py` and `secscan.py scan nope` reported 0 findings and exit 0
- Routing: only a word-overlap ranking was compared, and it is about level. No model-based run was made
