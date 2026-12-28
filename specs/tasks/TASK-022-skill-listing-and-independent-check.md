---
id: TASK-022
type: task
title: "Short skill listing, independent check, plugin built from the repo"
status: review
version: 1
updated: 2026-12-28
lang: en
links: [RES-001, SYS-001, DOD-001, ADR-0006]
state: review
owner: refactorer
estimate: M
depends_on: [TASK-020]
parallel: false
---

# TASK-022 Short skill listing, independent check, plugin built from the repo

## Summary
RES-001 found five faults in the kit: descriptions over Claude Code's listing budget, no independent check in `fk-deliver`, answers sent to a new agent, a script locator that fails in a plugin install, and an uploaded plugin behind the repo. This task fixes them. It also adds a hook for branch names, which the user reported as always forgotten. It merges no skill and removes no agent.

## Files
- Modify: `description` of all 50 `.claude/skills/*/SKILL.md`
- Modify: `fk-deliver`, `fk-agent-protocol`, `fk-workspace` skills; `verifier` agent; `spec_scope.py`
- Create: `branch_guard.py` and its test; `spec_scope.py --install` adds both hooks
- Rename: the dynamic route folder in the `fk-next-screen` template; `new_screen.py` maps it back
- Create: `build_plugin.py`, `tests/kit/test_build_plugin.py`
- Test: `test_structure.py`, `test_spec_scope.py`

## Definition of done
- [x] Names and descriptions together are at most 8,000 characters (test)
- [x] Routing on the 158 prompts is not worse than before
- [x] `fk-deliver` calls `verifier`, which gives two verdicts and cannot edit (test)
- [x] The built plugin finds `check.py`, and its hook blocks spec-only agents (test)
- [x] `new_screen.py` writes the same files as before
- [x] A badly named branch, and code edits or commits on `develop`, are refused in a fresh clone (test)
- [ ] The slow generator tests and CI pass
- [ ] The plugin loads in Claude after an upload
- [ ] The user approves

## Evidence (2026-12-28)
- Routing: one blind Sonnet run per listing → 157/158 with the old and with the new descriptions
- `uv run pytest -m "not slow"` → exit 0; `ruff check` and `ruff format --check` clean; `check.py specs` → 0 errors
- `new_screen.py order_item`, old and new kit on copies of `frontend/` → `diff -r` empty
- Not run: slow generator tests, CI, `make lint-shell`, a delivery with the new verifier step
- Branch names: a fresh clone has no `core.hooksPath`, so nothing checked them; `test_branch_guard.py` → 26 passed, on a clone without git hooks
- UI of the app: no change

## Risk / rollback
- Risk: the verifier adds one Opus run per TASK; small safe tasks skip it · Rollback: revert the commit
