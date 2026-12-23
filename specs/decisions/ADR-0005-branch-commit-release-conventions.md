---
id: ADR-0005
type: decision
title: Branch, commit and release conventions
status: superseded
superseded_by: ADR-0006
version: 2
updated: 2026-12-23
lang: en
links: [ADR-0001]
---

# ADR-0005 Branch, commit and release conventions

## Decision
The user set this workflow on 2026-12-09. `fk-git-flow` (`gitflow.py` and its hooks)
enforces it.

- **Branches.**
  - `main` holds released code only.
  - `develop` is the integration branch.
  - Each task gets its own branch from `develop`:
    - `feature/TASK-xxx_slug` for a feature;
    - `bugfix/TASK-xxx_slug` for a bug.
  - The task branch returns to `develop` through a pull request.
  - No direct commits on `main` or `develop`.
- **Release.**
  1. When a release is agreed, cut `release/vx.y.z` from `main`.
  2. Cherry-pick the agreed commits from `develop` into it, with `-x` so each one records
     its source.
  3. Merge the release branch into `main` and tag it `vx.y.z`.
- **Commits.** The subject is `[TASK-xxx] Imperative summary`, at most 100 characters. On a
  task branch the id must match the branch. Release-only commits (version bump, notes) use
  `[RELEASE x.y.z] …`. Git's own `Merge`, `Revert` and `fixup!` messages pass unchanged.
- **Enforcement.**
  - A pre-commit hook rejects commits on `main` and `develop` and branch names off the
    convention.
  - A commit-msg hook checks the subject.
  - Hooks live in `.githooks/`; each clone runs `make hooks` once.

## Considered options
| Option | Must-haves | Effort | Risk | Reversibility | Notes |
|---|---|---|---|---|---|
| A develop + task branches + cherry-pick release from main (chosen by the user) | ✅ task traceability, selective release | S | med: a cherry-picked commit can depend on one that was left out | easy | the release branch is tested before the merge |
| B Classic git-flow (release branched from develop) | ⚠️ releases everything merged so far | S | low | easy | no selective release |
| C Trunk-based with feature flags | ⚠️ needs a flag system | M | low | medium | fits continuous deploy |

Flip condition: choose C when deploys become continuous and the team can hide unfinished
work behind flags.

## Consequences
- Every branch, commit and PR traces to a TASK doc, so the board and git history agree.
- **`develop` and `main` diverge by design.** Cherry-picks create new hashes, so release
  candidates are listed with `git log --cherry-pick` (`gitflow.py release x.y.z`). This
  skips commits that are already released.
- A release branch must pass `make check` and `make smoke` before it is merged.
- Agents never commit. They propose the branch name and the `[TASK-xxx]` message, and the
  main session runs git with the user's approval.
- **Pre-mortem: "a release ships a commit without the one it depends on".**
  - Mitigation: pick commits in the oldest-first order that `release` lists them.
  - Run the full gates on the release branch.
  - Keep one task per branch so dependencies stay visible.
