---
id: TASK-001
type: task
title: <verb + observable outcome>
status: draft
version: 1
updated: YYYY-MM-DD
lang: en
links: [REQ-001, TS-001]
state: todo           # todo | doing | blocked | review | done
owner: TBD
estimate: M           # S ≤ 2h | M ≤ 4h | L ≤ 1d
depends_on: []
parallel: false
---

# TASK-001 <title>

## Summary
<what behaviour exists after this task; which ACs it satisfies>

## Analysis
| Item of the request | Now | After |
|---|---|---|
| <…> | <what the app does today, `file:line`> | <…> |

## Files
- Create: `path/to/new.ts` — <responsibility>
- Modify: `path/to/existing.ts` — <what changes>
- Test: `path/to/new.test.ts`

## Steps
- [ ] Write failing test for AC-1 (`<test name>`)
- [ ] Run `<cmd>` → fails with <expected>
- [ ] Implement <minimal change>
- [ ] Run `<cmd>` → passes
- [ ] Update TS/DB/UI doc if behaviour diverged; changelog if approved
- [ ] Look at each changed screen next to `UI-001-<slug>.html` (or: no UI change)

## Definition of done
- [ ] DOD-001 (all lines)
- [ ] AC-1, AC-2 of REQ-001 verified — `<cmd>` → <expected>
- [ ] <task-specific check>

## Evidence
<!-- One line per ticked DoD box, added when it is checked: `<cmd>` → <result>, test name,
     or "User approval: YYYY-MM-DD". A done task needs at least one line. -->

## Risk / rollback
- Risk: <…> · Rollback: <…>
