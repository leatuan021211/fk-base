---
name: fk-task-breakdown
description: Create and split tasks in specs/tasks/TASK-*.md from approved requirements and designs, producing vertical slices with owner, estimate, dependencies, parallel-safety, risk-first order and a per-task definition of done, then regenerate board.md. Use when approved REQ and design docs need to become executable work, when re-planning after a change, or when asked to plan, split or sequence work.
---

# fk-task-breakdown

Write tasks for an executor who has never seen this conversation. The task must tell
them what *we* decided: the files, interfaces, values, and the check that proves it
done. Follow the `fk-workspace` conventions.

## Steps

1. **Inputs.** Read the approved REQs and their TS, DB, FLOW, UI and WF docs, EVAL and
   DOD-001. If a needed design doc is missing or still `draft`, stop and report which
   one. Do not plan on top of guesses.
2. **Scope check.** If the work spans independent subsystems, plan them as separate
   groups (milestones) and propose an order.
3. **File map.** List the files to be created or modified and the responsibility of
   each. Follow the existing patterns in the codebase.
4. **Slice vertically.** Each task delivers an observable behaviour end to end, for
   example "user can log in with a password: API, DB migration, form, test". Avoid
   "build all the backend". Each task must be:
   - **INVEST**: independent, negotiable, valuable, estimable, small, testable.
   - **Size**: 1 day of work at most (`estimate: S ≤ 2h | M ≤ 4h | L ≤ 1d`). Split
     anything larger.
   - **Reviewable alone**: a reviewer could reject it while approving its neighbour.
     Fold setup, configuration and docs into the task that needs them.
5. **Order.** Put risky tasks, unknowns and hard-to-reverse work first (spikes, schema
   migrations, third-party integrations). Set `depends_on`. Mark `parallel: true` when
   a task touches no files or state shared with a sibling.
6. **Write each task** from the [template](template.md):
   - `links` to the REQ and the design docs it implements.
   - *Definition of done* = DOD-001 (inherited) + the AC IDs this task satisfies +
     task-specific checks, each with a command and its expected output.
   - Steps are 2-5 min actions: write the failing test, run it, implement, run it. The
     last step hands over the `[TASK-xxx]` commit message; agents never commit.
   - Fill in the risk and rollback.
7. **Coverage.** Every FR and AC of each linked REQ is satisfied by at least one task.
   Run `check.py --matrix` to confirm.
8. **Board.** Run `python3 "$FKW/scripts/check.py" specs --board` (`$FKW` as fk-workspace sets it) to regenerate
   `tasks/board.md` and its VI twin from the task frontmatter.

Cut every task that serves no FR (YAGNI).

## Task state

Two fields, two owners:

| Field | Tracks | Values | Who changes it |
|---|---|---|---|
| `status` | the task doc: scope and DoD | draft → review → approved | the user approves |
| `state` | the work | todo → doing → review → done | the agent, with evidence |

- **Approve before work.** Work starts (`doing`) only on an `approved` task.
  `gitflow.py start` refuses anything else, and `check.py` warns about `doing` or `review`
  on an unapproved task.
- **Tick with evidence.** Tick a DoD box only after you have checked it, and write
  that check under `## Evidence` (command → result, or a test name, or the user's
  approval with its date). Never tick boxes in bulk.
- **Done = approved + ticked + evidenced.** `check.py` reports an error for a `done` task
  that is not approved, still has an unticked box, or has no Evidence line. Verify with
  `fk-verify` before setting `done`.

## Completion criterion

- Every FR and AC maps to at least one task.
- Every task has its links, owner, estimate, dependencies and a done check with a
  command.
- There are no dependency cycles.
- The board is regenerated, the VI twins are in sync, and `check.py` reports 0 errors.
