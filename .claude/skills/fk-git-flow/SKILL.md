---
name: fk-git-flow
description: Branch, commit and release conventions with hooks that enforce them, and the commands that carry a branch through GitHub - feature/TASK-012_slug or bugfix/TASK-012_slug from develop, [TASK-012] commit subjects, push with a pull request, wait for CI (also when GitHub is out of credit), merge, and releases as a version tag plus a pull request to main. Use when starting work on a task or bug, naming a branch or commit, pushing, opening or merging a pull request, checking CI, when the user says "release", or setting up hooks in a new clone.
---

# fk-git-flow

Sub-agents never run these: they propose the branch name and the commit
message, and the main session runs git. A request to deliver (`fk-deliver`) covers the commits, the push,
the pull request and the merge into `develop`; outside it, ask first. Only the user merges into `main`.

```bash
GF="${CLAUDE_SKILL_DIR}/scripts/gitflow.py"    # set it again in each Bash call
python3 "$GF" init                         # once per clone: develop from main + hooks
python3 "$GF" install-hooks                # hooks only (make hooks)
python3 "$GF" start TASK-012               # feature/TASK-012_<slug of the TASK title> from the newest develop
python3 "$GF" start TASK-013 "Fix total rounding" --bug   # bugfix/TASK-013_fix-total-rounding
python3 "$GF" verify                       # before a push: branch name, commits, nothing left uncommitted
python3 "$GF" check-range "$HEAD_REF" "$BASE..$HEAD"   # CI: PR branch name + every commit in it
```

```bash
SHIP="${CLAUDE_SKILL_DIR}/scripts/ship.py"     # needs gh, logged in
python3 "$SHIP" push                       # verify, push, open the pull request from the TASK doc
python3 "$SHIP" ci                         # wait; run it in the background, it can take 40 minutes
python3 "$SHIP" merge                      # into develop, only when CI passed for this commit
python3 "$SHIP" merge --without-ci "make check: exit 0"   # accepted only after `ci` exits 3
```

`ci` exits 0 passed · 1 failed, with the jobs · 3 could not run: GitHub is out of credit, or started
nothing · 4 still running. After 3, run the gates here first.

| Branch | From | Into | Name |
|---|---|---|---|
| `develop` | `main` (once) | — | integration; no direct commits |
| feature | `develop` | `develop` by PR | `feature/TASK-012_short-slug` |
| bugfix | `develop` | `develop` by PR | `bugfix/TASK-012_short-slug` |
| release | `main` | tag `v1.2.0`, then `main` by PR | `release/v1.2.0` |

- One task = one branch = one pull request. `start` refuses a task whose doc is missing or not
  `approved`. Projects without `specs/tasks/` pass a title. A bug gets a TASK doc first.
- Slug: lower-case ASCII kebab-case, at most 40 characters ("Sửa lỗi" → `sua-loi`).

## Release

```bash
GF="${CLAUDE_SKILL_DIR}/scripts/gitflow.py"; SHIP="${CLAUDE_SKILL_DIR}/scripts/ship.py"
python3 "$GF" release                      # what develop has and main lacks, and the next version
python3 "$GF" release --all                # release/v1.2.0 with everything in develop
python3 "$GF" release 1.2.0 a1b2c3d e4f5a6b   # or only these commits, cherry-picked
python3 "$SHIP" push                       # tag v1.2.0, push both, pull request to main
```

1. "release" alone means everything in `develop`, with the proposed version: minor when a feature is
   in it, patch when it holds only fixes. A major version is the user's call.
2. On the release branch, commit the version bump and notes as `[RELEASE 1.2.0] …`, then pass
   `make check` and `make smoke`. Tag last: a pushed tag never moves, and a fix after it is 1.2.1.
3. `--all` takes `develop` as it is, so a `[RELEASE …]` commit of an earlier release that must last
   (a changelog, a version) belongs in `develop` too; the command lists those it leaves out.
4. `push`, then `ci`. Give the user the pull request: merging it (as a merge commit, not a squash) is
   the release, and theirs to do.

## Commits and pull requests

- Subject: `[TASK-012] Imperative summary`, at most 100 characters; on a task branch the id matches
  the branch. The body says why, names the ACs it satisfies, and wraps at 72. Git's own `Merge`,
  `Revert` and `fixup!` subjects pass unchanged.
- `ship.py push` titles the pull request `[TASK-012] <task title>` and fills it with the TASK's summary,
  checklist and evidence, so write those first; `--body-file` replaces the text.

## Hooks

`init` and `install-hooks` write `.githooks/` and set `core.hooksPath`. Commit `.githooks/`; every
clone runs `install-hooks` once. pre-commit refuses direct commits on `main` and `develop` and branch
names off the convention; commit-msg checks the subject. CI runs `check-range`, so a clone without
hooks still cannot merge a bad name: make that job a required status check.
