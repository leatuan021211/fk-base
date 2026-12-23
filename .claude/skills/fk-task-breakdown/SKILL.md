---
name: fk-task-breakdown
description: Create and split tasks in specs/tasks/TASK-*.md from approved requirements and designs, producing vertical slices with owner, estimate, dependencies, parallel-safety, risk-first order and a per-task definition of done, then regenerate board.md. Use when approved REQ and design docs need to become executable work, when re-planning after a change, or when asked to plan, split or sequence work.
---

# fk-task-breakdown

Write for an executor who has never seen this conversation: the files, interfaces, values and the
check that proves it done. IDs, frontmatter, VI twin and `check.py`: `fk-workspace`.

1. **Inputs:** the approved REQs with their design docs, EVAL and DOD-001. If a needed design doc is
   missing or still `draft`, stop and name it. A change small enough for no REQ gets its analysis (now →
   after) and a checklist that covers each item of the request in the TASK itself.
2. **File map:** the files to create or change, each with its responsibility.
3. **Slice vertically.** A task delivers one observable behaviour end to end ("user can log in with a
   password: API, migration, form, test"), never "build all the backend". It takes a day at most
   (`S ≤ 2h | M ≤ 4h | L ≤ 1d`) and can be rejected on its own. Setup and docs go into the task that
   needs them.
4. **Order by risk:** unknowns, schema migrations and third-party integrations first. Set
   `depends_on`, and `parallel: true` when a task shares no files or state with a sibling.
5. **Write** each from the [template](template.md). Its *Definition of done* is DOD-001, the AC IDs it
   satisfies, and task checks with a command and expected output. For a screen, name its HTML design.
6. **Coverage:** `check.py specs --matrix` shows every FR and AC served by a task. Cut a task that
   serves no FR and no item of the request.
7. **Board:** `check.py specs --board` regenerates `tasks/board.md` and its VI twin.

## Task state

| Field | Tracks | Values | Who changes it |
|---|---|---|---|
| `status` | the doc: scope and DoD | draft → review → approved | the user approves |
| `state` | the work | todo → doing → review → done | the agent, with evidence |

- Work starts only on an `approved` task: `gitflow.py start` refuses anything else.
- Tick a DoD box only after you have checked it, and write the check under `## Evidence` (command →
  result, a test name, or the user's approval with its date). Never tick in bulk.
- `check.py` reports an error for a `done` task that is not approved, has an open box or has no
  Evidence line. Run `fk-verify` before setting `done`.
