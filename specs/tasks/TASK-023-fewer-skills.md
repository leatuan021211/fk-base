---
id: TASK-023
type: task
title: "Fewer skills: 50 become 22"
status: review
version: 1
updated: 2026-12-28
lang: en
links: [RES-001, SYS-001, DOD-001]
state: review
owner: refactorer
estimate: M
depends_on: [TASK-022]
parallel: false
---

# TASK-023 Fewer skills: 50 become 22

## Summary
The user asked for fewer skills (CR-006). Skills on one subject become one skill with topic guides, `<skill>/<topic>/guide.md`, read only when needed. No rule, script or template is dropped.

## What went where
| Skill now | Merged from | As guide |
|---|---|---|
| `fk-workspace` | `fk-changelog`, `fk-change-request` | `changelog`, `change-request` |
| `fk-requirements` | `fk-dod-eval` | `eval` |
| `fk-ui-design` | `fk-wireframe` | `wireframe` |
| `fk-visual-design` | `fk-design-direction`, `fk-design-tokens`, `fk-assets`, `fk-anti-slop` | main page, `tokens`, `assets`, `anti-slop` |
| `fk-architecture` | `fk-system-design`, `fk-tech-spec`, `fk-db-design`, `fk-flow-design` | `system`, `tech-spec`, `database`, `flow` |
| `fk-codebase` | `fk-codebase-map`, `fk-codebase-design`, `fk-module-design`, `fk-improve-audit` | `map`, `structure`, `module`, `audit` |
| `fk-backend` | `fk-py-quality`, `fk-py-scaffold`, `fk-py-feature`, `fk-py-errors`, `fk-py-testing` | main page, `scaffold`, `feature`, `errors`, `testing` |
| `fk-frontend` | `fk-next-scaffold`, `fk-next-screen`, `fk-next-api`, `fk-next-ux`, `fk-next-security` | `scaffold`, `screen`, `api`, `ux`, `security` |
| `fk-test` | `fk-test-design`, `fk-test-api`, `fk-test-ui`, `fk-test-db` | main page, `api`, `ui`, `database` |
| `fk-security` | `fk-sec-audit`, `fk-sec-threat-model`, `fk-sec-scan`, `fk-sec-review`, `fk-sec-dast` | main page, `threat-model`, `scan`, `review`, `dast` |

Unchanged: `fk-deliver`, `fk-agent-protocol`, `fk-git-flow`, `fk-adr`, `fk-research`, `fk-task-breakdown`, `fk-refactor`, `fk-code-guard`, `fk-diagnose`, `fk-verify`, `fk-diagram`, `fk-find`.

## Files
- Move: 33 skill folders, with `git mv`; every reference in the kit, app, `Makefile`, tests and live specs
- Modify: `install.sh` moves installed copies of merged skills to `fk-backup/`
- Test: `test_structure.py` (guides), `test_install.py` (upgrade), `trigger/prompts.json`

## Definition of done
- [x] 22 skills; each guide is listed by its skill, and each path and variable in it works (test)
- [x] The generators write the same code as before, except the kit names in comments
- [x] An upgrade leaves no merged skill behind, and touches no skill of the user (test)
- [x] Markers in existing projects, such as `[fk-py-feature]`, still work
- [ ] The slow generator tests and CI pass
- [ ] The user approves

## Evidence (2026-12-28)
- Names and descriptions: 6,699 → 4,073 characters
- Routing, one blind Sonnet run: 154/158, against 157/158 with 50 skills. Three misses are on the border of two skills (frontend security, backend coverage); `fk-security` and `fk-test` now point to the right guide
- `scaffold.py`, `new_feature.py`, `new_screen.py`, old and new kit → `diff -r` shows five comments
- `uv run pytest -m "not slow"` → exit 0; ruff clean; `check.py specs` → 0 errors
- Not run: slow generator tests, CI, a full delivery

## Risk / rollback
- Risk: someone types an old skill name; the table above maps it · Rollback: revert the commit
- ADR-0002 and ADR-0003 keep the old names: an accepted ADR is not rewritten
