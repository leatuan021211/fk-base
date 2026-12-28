---
name: fk-deliver
description: "Take a request end to end: analyse, design, code, test, push, CI, merge. Use for a whole feature, fix or TASK, \"làm trọn gói\", \"làm từ đầu đến cuối\"."
argument-hint: "[request | TASK-012]"
---

# fk-deliver

Runs in the main session: only it can talk to the user and run git. Do small steps yourself with the
skills named here. Give a step to an agent only when its context can be cut off from yours: work that
runs in parallel, output you do not need to keep, or a check that must not trust the author. Whoever
builds a slice also writes its unit tests. What the prompt must hold is in `fk-agent-protocol`.

| # | Step | How | Done when |
|---|---|---|---|
| 1 | **Analyse** the request, its specs and the app as it is now | `fk-find`; `fk-codebase/map` in an unknown repo; `fk-requirements` when there are rules, roles or several behaviours | a TASK doc has the summary, now → after, and a checklist that covers every item of the request |
| 2 | **Design** what changes, screens as HTML | the table below, then `fk-task-breakdown` | each TASK says how: files, interfaces, steps, and the check that proves it |
| 3 | **Implement** with unit tests | `gitflow.py start TASK-012`, then the failing test before the code: `fk-backend/feature`, `fk-frontend/screen`, `fk-refactor` | every step of the TASK is ticked |
| 4 | **Verify** clean code, branch and commits | `fk-code-guard` on the diff, commit, `gitflow.py verify` | no finding is left and `verify` prints ok |
| 5 | **Test**, then an independent check | every gate in DOD-001 (`make check`), then *Independent check* below | all green in this session, each result under *Evidence*; the verifier says PASS, or *Evidence* says why it was skipped |
| 6 | **Look at the UI** in a browser | `fk-test/ui`, *Look at the running app* | each changed screen was seen and matches its HTML design, or *Evidence* says "no UI change" |
| 7 | **Push** the task branch | `ship.py push` | the pull request is open |
| 8 | **CI** | `ship.py ci` | exit 0, or exit 3 and the local gates are green |
| 9 | **Merge** | `ship.py merge` | the pull request is in `develop` |
| 10 | **Release**, only when the user says "release" | `fk-git-flow`, *Release* | the tag and the pull request to `main` exist; the user merges it |

`gitflow.py` and `ship.py` are in `fk-git-flow`.

## Step 2: what to design

| The change has | Design |
|---|---|
| a screen | `fk-ui-design`: the doc **and** its HTML design. First `fk-ui-design/wireframe` when the layout is open, `fk-visual-design` when no style is chosen |
| an endpoint, contract or error | `fk-architecture/tech-spec` |
| stored data | `fk-architecture/database`, with the migration and its reverse |
| steps across screens, services or states | `fk-architecture/flow`, diagrams with `fk-diagram` |
| auth, personal data, money, uploads | `fk-security/threat-model` |
| a choice that is hard to reverse | `fk-adr` |

With none of these, the TASK doc is the design. The architect and the ux-designer can work at the same
time.

## When to stop for the user

The request approves the work it describes. Stop **once**, after step 2, when one of these holds; show
the summary, the HTML design to open, and numbered questions with your recommendation:
- the answer to an open question changes what gets built;
- an approved doc has to change (`fk-workspace/change-request`), or a choice is hard to reverse;
- a screen is new or redesigned;
- the work needs more than one TASK.

Otherwise set the TASK to `approved`, write `User approval: <date>, the request` under *Evidence*, and
go on through step 9 without asking.

## Independent check

The author of a diff is a poor judge of it. After the gates are green, dispatch `verifier` once per
TASK with the TASK path, the base branch and the original request, but not your own conclusions. It
returns two verdicts from one reading: requirements and code quality.

Skip it only for a TASK of size S that touches no auth, personal data, money, migration or public
contract. Fix what it finds, then send the same verifier the new commit.

## When a step is red

- Steps 4, 5 (gates or verifier), 6 and 8 send you back to step 3, then through 4-8 again. Use `fk-diagnose` when the cause
  is unclear. After three rounds on the same failure stop, and report what you tried.
- Never weaken a test, skip a hook, force-push, or merge on red.
- `ship.py ci` exits 3 when GitHub is out of credit or starts nothing. Run `make check`, and `make e2e`
  when Docker is available, then `ship.py merge --without-ci "make check: exit 0"`. Tell the user that
  CI did not run, and why.

## Records

- Tick a box with its evidence, and set `state: done` in the last commit **before** the push: it
  reaches `develop` only if the merge happens.
- To resume, read the TASK's boxes, `git status` and the open pull request, and start at the first step
  that is not done.
- With several TASKs, run steps 3-9 for each, in dependency order.
- Finish with what changed, the pull request, the evidence, and anything you did not check.
