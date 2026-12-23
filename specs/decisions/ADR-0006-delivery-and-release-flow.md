---
id: ADR-0006
type: decision
title: Task branches merge into develop through CI, releases go to main by tag and pull request
status: approved
version: 1
updated: 2026-12-23
lang: en
links: [ADR-0001, ADR-0005]
---

# ADR-0006 Task branches merge into develop through CI, releases go to main by tag and pull request

## Decision
The user set this flow on 2026-12-23 (CR-005). It replaces ADR-0005: the branch names and commit subjects stay, the way
work reaches `develop` and `main` changes. `fk-git-flow` (`gitflow.py`, `ship.py` and the hooks) enforces it, and
`fk-deliver` runs it from the request to the merge.

- **Branches.** `main` holds released code only; `develop` is the integration branch. Each task gets its own branch from
  the newest `develop`: `feature/TASK-xxx_slug`, or `bugfix/TASK-xxx_slug` for a bug. Nobody commits on `main` or
  `develop` directly.
- **Commits.** The subject is `[TASK-xxx] Imperative summary`, at most 100 characters, and its id matches the branch.
  Commits made only for a release use `[RELEASE x.y.z] …`. Git's own `Merge`, `Revert` and `fixup!` subjects pass.
- **To `develop`.** Push the task branch, open a pull request, wait for CI, merge.
  - A merge needs green CI for the exact commit. Red, pending or missing CI stops it.
  - When GitHub cannot start CI (out of credit), the gates run locally (`make check`), and the merge commit says so.
- **Release, on the user's word "release".**
  1. Cut `release/vx.y.z` from `main`: with everything in `develop` by default, or with named commits, cherry-picked
     with `-x`.
  2. Pass the gates, tag `vx.y.z`, push both, and open a pull request to `main`.
- **Approval.** A request to deliver covers the commits, the push, the pull request and the merge into `develop`. Only
  the user merges into `main`.
- **Hooks** live in `.githooks/`; each clone runs `make hooks` once. CI repeats the name checks on every pull request.

## Considered options
| Option | Must-haves | Effort | Risk | Reversibility | Notes |
|---|---|---|---|---|---|
| A Merge into `develop` on green CI; release by tag and pull request (chosen by the user) | ✅ traceable, no waiting between steps, `main` stays with the user | S | med: work reaches `develop` before a person reads it | easy: revert the pull request | the user reviews at the release |
| B ADR-0005 as it was: every git step waits for approval, releases merged locally | ⚠️ a person has to be there at each step | none | low | easy | no pull request shows what a release holds |
| C Pull requests that wait for a review before `develop` | ⚠️ the user is the only reviewer | S | low | easy | |

Flip condition: choose C when a second person works on the repository, or when a merge into `develop` deploys something.

A full release carries the exact tree of `develop`, in a merge commit whose parents are `main` and `develop`. A plain
merge conflicts in more than 60 files, because earlier releases were cherry-picked and both branches hold the same content
under different commits. A cherry-pick of all open commits stops on a conflict too.

## Consequences
- After the first full release, `develop` is an ancestor of `main`'s history, so later releases have no such conflicts.
- A release-only commit (`[RELEASE x.y.z]`) that must last belongs in `develop` too: the next full release takes
  `develop` as it is, and lists what it leaves out.
- A release refuses to run when `main` holds a change that `develop` lacks, such as a hotfix.
- A pushed tag never moves. A fix after it is the next patch version.
- **Pre-mortem: "a bad change reached `develop` unseen".** The gates, the look at the UI and CI run before each merge;
  one task per pull request keeps the revert small.
- **Pre-mortem: "a partial release ships a commit without the one it depends on".** `release` lists the commits oldest
  first, and the full gates run on the release branch.
