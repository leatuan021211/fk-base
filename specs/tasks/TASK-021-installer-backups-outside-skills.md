---
id: TASK-021
type: task
title: "Installer backups stay out of skills/ and agents/"
status: approved
version: 1
updated: 2026-12-23
lang: en
links: [SYS-001, DOD-001]
state: done
owner: refactorer
estimate: S
depends_on: []
parallel: true
---

# TASK-021 Installer backups stay out of skills/ and agents/

## Summary
`install.sh` renames an agent or skill it replaces in place, so a second install leaves folders such as `skills/fk-verify.bak-20261223161500/`. Claude Code loads every folder under `skills/` that holds a `SKILL.md`, so each old skill shows up again next to the new one. Backups move to `<dest>/fk-backup/<timestamp>/`, outside the folders Claude Code loads, for `--user` and project installs.

## Analysis
| Item of the request | Now | After |
|---|---|---|
| Backup place | `install.sh:20` runs `mv "$2" "$2.bak-$STAMP"`. v0.2.0 then v0.3.0 with `--user` in a stand-in home → 98 `SKILL.md` folders, 48 of them backups | `<dest>/fk-backup/<timestamp>/skills/<name>` and `…/agents/<name>`; the same two installs leave no backup under `skills/` or `agents/` |
| `--user` and project installs | both go through `copy()` | the same |
| Header comment | "backed up as *.bak-<timestamp>" | names the backup folder |
| `README.md`, `README.vi.md` | do not mention backups | one sentence in *Install* says where they go |
| Files that are not part of the kit | not touched | not touched, with a test |
| Test | none for `install.sh` | `tests/kit/test_install.py` |

Not changed: `*.bak-<timestamp>` copies that an earlier installer already left stay where they are. The request does not cover them, and deleting or moving them is the user's call.

## Files
- Modify: `install.sh` — `copy()` takes the kind (`agents` or `skills`) and moves what it replaces into the backup folder
- Modify: `README.md`, `README.vi.md` — where backups go
- Test: `tests/kit/test_install.py`; `tests/kit/test_structure.py` — `fk-backup` joins the names in the docs that are not skills

## Steps
- [x] Write the failing test: two installs, with a user's own skill, agent and `settings.json` in place beforehand
- [x] Run `uv run pytest tests/kit/test_install.py` → fails on `*.bak-<timestamp>` names in `skills/`
- [x] Change `copy()` and the header comment
- [x] Run it again → passes
- [x] README in both languages

## Definition of done
- [x] DOD-001 (all lines that apply)
- [x] The new test fails on the old installer and passes on the new one
- [x] v0.2.0 then this tree with `--user`: no `SKILL.md` folder in `skills/` is a backup
- [x] `make lint-kit`, `make test-kit` and `check.py specs` pass

## Evidence
- User approval: 2026-12-23, the request itself ("Change `install.sh` so backups go outside `skills/` and `agents/`")

- Old installer: `uv run pytest tests/kit/test_install.py` → 4 failed, 4 passed: `skills/` held `fk-verify.bak-…` and there was no backup folder, in user and project installs. New installer: 8 passed
- Upgrade in a stand-in home, v0.2.0 then this tree with `--user` → 50 folders in `skills/`, the kit's 50; 48 skills and 10 agents in `fk-backup/<timestamp>/`, equal to v0.2.0 (`diff -r`)
- Gates: `make lint-kit` → exit 0; `make test-kit`, run as four parallel shards → exit 0 (831 passed, 2 skipped); `make scan-secrets` → PASS, 6 low; `check.py specs` → 0 errors
- Not run here: `make lint-shell` as such (`shellcheck` run directly on `install.sh` → exit 0); backend, frontend and compose gates (nothing there changed)
- UI of the app: no change

## Risk / rollback
- Risk: someone looks for a backup under the old name · the installer prints each backup path · Rollback: revert the pull request
