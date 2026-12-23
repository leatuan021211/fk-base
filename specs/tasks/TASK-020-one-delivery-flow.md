---
id: TASK-020
type: task
title: "One delivery flow from request to merge"
status: approved
version: 1
updated: 2026-12-23
lang: en
links: [SYS-001, DOD-001, ADR-0006]
state: done
owner: refactorer
estimate: L
depends_on: [TASK-019]
parallel: false
---

# TASK-020 One delivery flow from request to merge

## Summary
The user asked to upgrade, refactor and simplify the skills and sub-agents around ten steps: analyse, design (screens as HTML), implement with unit tests, verify conventions and clean code, run unit tests, check the UI in a browser, push, run CI unless GitHub is out of credit, merge, and release on request. The kit covered steps 1-5 without an entry point for them, had nothing for steps 7-9, and released by a local merge into `main`. The 11 agents repeated the same rules in 11 files.

## Analysis
| Step | Before | After |
|---|---|---|
| 1-3 analyse, design, implement | the pipeline was written twice (`AGENTS.MD`, `fk-workspace`) | one skill, `fk-deliver` |
| 2 screens | a UI doc, and grey wireframes | also `UI-xxx-<slug>.html`: every screen and state with the real tokens, opened in a browser; `check.py` warns when one is missing |
| 4 verify branch, commits, clean code | only hooks and CI | `gitflow.py verify`, then `fk-code-guard` |
| 5 unit tests | gates listed per agent and per skill | DOD-001 names them once |
| 6 UI in a browser | scripted Playwright tests only | `look.mjs` screenshots the running app; `fk-test-ui` says when to use browser or computer use |
| 7 push, 8 CI, 9 merge | nothing | `ship.py push`, `ci`, `merge` |
| 10 release | local merge into `main` | tag and pull request into `main` |
| Sub-agents | 878 lines, shared rules repeated | 439 lines; shared rules once, in `fk-agent-protocol` |
| `AGENTS.MD` | not loaded on Linux: Claude Code reads `AGENTS.md` | renamed, 10.0 KB → 6.0 KB |

Not changed: the skills outside this flow. TASK-019 cut their bodies by 40%, TASK-017 measured no routing confusion, and the count of ten-word runs repeated across skills, agents and `AGENTS.md` fell from 87 to 12 with this change, so another cut has nothing to remove.

## Files
- Create: `.claude/skills/fk-deliver/SKILL.md` — the ten steps, approval rule, loop-back rule
- Create: `.claude/skills/fk-git-flow/scripts/ship.py` — the GitHub side, through the REST API only
- Create: `.claude/skills/fk-ui-design/template.html`, `.claude/skills/fk-test-ui/scripts/look.mjs`
- Modify: `gitflow.py` — `verify`, `release --all`, next version; start from the fresh remote base; `finish-release` goes away
- Modify: `check.py` — HTML design present, shows each screen, both languages
- Modify: `fk-git-flow`, `fk-ui-design`, `fk-test-ui`, `fk-agent-protocol`, `fk-workspace`, `fk-task-breakdown`, `fk-next-screen`, `fk-wireframe` skills
- Modify: the 11 agents; `AGENTS.MD` → `AGENTS.md`; `README.md`/`.vi.md`; `install.sh`
- Test: `tests/kit/` — `test_ship.py`, `test_look.py`, `test_git_flow.py`, `test_workspace.py`, `test_structure.py`, `trigger/prompts.json`

## Steps
- [x] Failing tests for `verify`, `release --all`, the next version and each `ship.py` command, with a fake `gh`
- [x] `gitflow.py` and `ship.py` until the tests pass
- [x] `fk-deliver`; the HTML design in `fk-ui-design`; the browser check in `fk-test-ui`
- [x] Shared agent rules into `fk-agent-protocol`; each agent keeps its role, skills, own rules and reply sections
- [x] `AGENTS.md`: roles, one flow, repo conventions; nothing a skill already says
- [x] ADR-0006, SYS-001 v6, DOD-001 v2, changelog

## Definition of done
- [x] Each of the ten steps has one owner skill or command, and `fk-deliver` names it (test)
- [x] Every screen of a UI doc is designed in an HTML file that opens in a browser, checked by `check.py` (test)
- [x] CI that never started for lack of credit is told apart from CI that failed (test)
- [x] `merge` refuses red, pending or missing CI, and `main` (test)
- [x] `release --all` on this repository's real history merges into `main` without a conflict
- [x] The agents are at least a third shorter, and each rule removed is stated in a skill the agent loads
- [x] `make check-kit` and `check.py specs` pass
- [x] `gitflow.py verify` passes, and only `ship.py merge` on green CI takes this branch into `develop`

## Evidence
- User approval: 2026-12-23, the request itself ("Upgrade, refactor, simplify all skills, sub-agents", with the ten steps; then "add to step 2: create design ui using HTML")
- Ten owners: `test_structure.py` → `TestDeliveryFlow` passes
- HTML design: `test_workspace.py` → `TestHtmlDesign` passes; the template opened by `look.mjs` at 360, 768 and 1440 px, EN and VI in light, VI in dark → 9 screenshots, no problem reported; two were viewed after a clipped right edge was fixed
- CI and merge rules: `test_ship.py` passes against a fake `gh`. On real commits, `ship.py ci` → "CI passed" (c2407fd) and "CI failed: Branch and commit conventions" (c30f904). Out of credit was only simulated: this repository has credit
- Release: on a throwaway clone, `release --all` → `release/v0.3.0`, tree equal to `develop`, merges into `main` without a conflict. Nothing was released
- Agents: 40,938 → 21,775 bytes, 878 → 439 lines. The old and new files were compared rule by rule; one lost rule (ask before an active scan of a shared environment) went back into `fk-sec-audit`
- Gates: `make check-kit` → exit 0 (823 passed, 2 skipped; ruff clean; secscan PASS, 6 low); `check.py specs` → 0 errors
- Not run here: `lint-shell` (needs Docker; `shellcheck` run directly → exit 0) and the slow generator tests (no template of a generator changed)
- UI of the app: no change

## Risk / rollback
- Risk: an agent loses a rule in the cut · Rollback: revert the pull request; projects keep their copy until `sync_kit.py` runs
