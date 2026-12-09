---
name: fk-git-flow
description: Branch, commit and release conventions with hooks that enforce them. Tasks branch from develop as feature/TASK-012_slug or bugfix/TASK-012_slug and return to develop by pull request; a release branch release/version-x.y.z is cut from main, receives the chosen commits by cherry-pick and is merged into main with a tag. Commit subjects start with [TASK-012]. gitflow.py creates branches, lists release candidates, cherry-picks, finishes releases and installs pre-commit and commit-msg hooks. Use when starting work on a task or bug, naming a branch or commit, opening a pull request, cutting or finishing a release, or setting up hooks in a new clone.
---

# fk-git-flow

Conventions from ADR-0005. Agents never commit: they propose the branch name and the
commit message, and the main session runs git with the user's approval.

```bash
for b in .claude/skills ../.claude/skills "$HOME/.claude/skills"; do [ -d "$b/fk-git-flow" ] && GF="$b/fk-git-flow/scripts/gitflow.py" && break; done
python3 "$GF" init                         # once per clone: develop from main + hooks
python3 "$GF" start TASK-012               # feature/TASK-012_<slug of the TASK title> from develop
python3 "$GF" start TASK-013 "Fix total rounding" --bug   # bugfix/TASK-013_fix-total-rounding
python3 "$GF" release 1.2.0                # list commits in develop not yet in main
python3 "$GF" release 1.2.0 a1b2c3d e4f5a6b   # release/version-1.2.0 from main + cherry-pick -x
python3 "$GF" finish-release 1.2.0         # merge --no-ff into main, tag v1.2.0
python3 "$GF" check-branch                 # validate the current branch name
python3 "$GF" check-range "$HEAD_REF" "$BASE..$HEAD"   # CI: PR branch name + every commit in it
```

## Branches

| Branch | From | Into | Name |
|---|---|---|---|
| `main` | — | — | released code only |
| `develop` | `main` (once) | — | integration; no direct commits |
| feature | `develop` | `develop` by PR | `feature/TASK-012_short-slug` |
| bugfix | `develop` | `develop` by PR | `bugfix/TASK-012_short-slug` |
| release | `main` | `main` by merge or PR, then tag `vX.Y.Z` | `release/version-1.2.0` |

- One task = one branch = one pull request. The TASK id in the branch is the TASK doc in
  `specs/tasks/`. `start` refuses a task whose doc is missing or not `approved`: the user
  approves the task before work starts. Projects without `specs/tasks/` pass a title. A bug gets a TASK doc first (planner), then a `bugfix/` branch.
- Slug: lower-case ASCII kebab-case from the task title, at most 40 characters
  (Vietnamese marks are stripped: "Sửa lỗi" → `sua-loi`).
- A release branch holds only the commits chosen for that release, cherry-picked with `-x`
  so each one records its source. Commits for the release itself (version bump, release
  notes) use `[RELEASE 1.2.0] …`.

## Commits

```
[TASK-012] Add order total to the checkout summary

Why and what, wrapped at 72. Mention AC ids when the commit satisfies one.

Co-Authored-By: …
```

- Subject `[TASK-xxx] Imperative summary`, at most 100 characters. On a feature or bugfix
  branch the id must match the branch.
- Git's own messages (`Merge …`, `Revert "…"`, `fixup! …`) are accepted unchanged.

## Pull requests

- Title = `[TASK-012] <task title>`. Base: `develop` for task branches, `main` for a release.
- Body: what changed, the AC evidence (gate output), linked docs (TASK, REQ, TS…).
- CI runs `check-range` on every pull request, so a clone without hooks still cannot merge
  a branch or commit that breaks the conventions (make the job a required status check).
- Merge when the gates in DOD-001 pass. With `gh`: `gh pr create --base develop --title "[TASK-012] …"`.

## Hooks

`init` or `install-hooks` writes `.githooks/pre-commit` and `.githooks/commit-msg` and sets
`core.hooksPath`. Commit `.githooks/`; every clone runs `install-hooks` once (`make hooks`).
- pre-commit: refuses direct commits on `main` and `develop` and branch names off the
  convention. Merges, cherry-picks, reverts and rebases are let through.
- commit-msg: checks the subject as above.
