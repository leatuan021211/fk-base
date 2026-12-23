---
name: fk-git-flow
description: Branch, commit and release conventions with hooks that enforce them - feature/TASK-012_slug or bugfix/TASK-012_slug from develop, [TASK-012] commit subjects, and release/vx.y.z branches cut from main with cherry-picked commits and a tag. Use when starting work on a task or bug, naming a branch or commit, opening a pull request, cutting or finishing a release, or setting up hooks in a new clone.
---

# fk-git-flow

Conventions from ADR-0005. Agents never commit: they propose the branch name and commit message, and
the main session runs git with the user's approval.

```bash
GF="${CLAUDE_SKILL_DIR}/scripts/gitflow.py"    # set it again in each Bash call
python3 "$GF" init                         # once per clone: develop from main + hooks
python3 "$GF" install-hooks                # hooks only (make hooks)
python3 "$GF" start TASK-012               # feature/TASK-012_<slug of the TASK title> from develop
python3 "$GF" start TASK-013 "Fix total rounding" --bug   # bugfix/TASK-013_fix-total-rounding
python3 "$GF" release 1.2.0                # list commits in develop not yet in main
python3 "$GF" release 1.2.0 a1b2c3d e4f5a6b   # release/v1.2.0 from main + cherry-pick -x
python3 "$GF" finish-release 1.2.0         # merge --no-ff into main, tag v1.2.0
python3 "$GF" check-branch
python3 "$GF" check-range "$HEAD_REF" "$BASE..$HEAD"   # CI: PR branch name + every commit in it
```

| Branch | From | Into | Name |
|---|---|---|---|
| `develop` | `main` (once) | — | integration; no direct commits |
| feature | `develop` | `develop` by PR | `feature/TASK-012_short-slug` |
| bugfix | `develop` | `develop` by PR | `bugfix/TASK-012_short-slug` |
| release | `main` | `main` by merge or PR, then tag `vX.Y.Z` | `release/v1.2.0` |

- One task = one branch = one pull request. `start` refuses a task whose doc is missing or not
  `approved`. Projects without `specs/tasks/` pass a title. A bug gets a TASK doc first.
- Slug: lower-case ASCII kebab-case, at most 40 characters ("Sửa lỗi" → `sua-loi`).
- A release branch holds only the commits chosen for it. Its own commits (version bump, release
  notes) use `[RELEASE 1.2.0] …`.

## Commits and pull requests

- Subject: `[TASK-012] Imperative summary`, at most 100 characters; on a task branch the id matches
  the branch. The body says why, names the ACs it satisfies, and wraps at 72. Git's own `Merge`,
  `Revert` and `fixup!` subjects pass unchanged.
- PR title: `[TASK-012] <task title>`; base `develop` for task branches, `main` for a release. The
  body has what changed, the AC evidence (gate output) and the linked docs.
- Merge when the DOD-001 gates pass.

## Hooks

`init` and `install-hooks` write `.githooks/` and set `core.hooksPath`. Commit `.githooks/`; every
clone runs `install-hooks` once. pre-commit refuses direct commits on `main` and `develop` and branch
names off the convention; commit-msg checks the subject. CI runs `check-range`, so a clone without
hooks still cannot merge a bad name: make that job a required status check.
