---
name: fk-adr
description: Make and record decisions in specs/decisions/ADR-*.md by framing criteria, comparing 2-3 grounded options, recommending one with a flip condition, running a pre-mortem, and superseding instead of editing. Use when choosing between approaches, technologies, data models or scopes, when a choice is hard to reverse, or when someone asks why something was done a certain way.
---

# fk-adr

## Decide

1. State the decision in one sentence, with its criteria from the REQ, NFRs and constraints, each a
   must-have or a nice-to-have.
2. List real options, including "do nothing" or the smallest change. Drop those that break a
   must-have; keep 2-3.
3. Ground each one in evidence: what the project already uses, `RES-xxx` notes, benchmarks, cost.
4. Compare fit, effort, risk, reversibility and operating cost in a table.
5. **Recommend one**, with the deciding reason in one line and the **flip condition** ("choose B
   instead if …").
6. **Pre-mortem:** it failed in six months. Name the likeliest cause and the mitigation.

If the answer depends on the user's priorities (taste, budget, deadline), show the table and your
recommendation and let them choose.

## Record

Write an ADR only when the decision is **hard to reverse**, would **surprise** a reader without the
context, and came from a **real trade-off**. Otherwise note it in the TS, DB or UI doc.

- Copy the [template](template.md) with the next number. It can be one paragraph; add *Considered
  options* and *Consequences* only when they are not obvious. IDs, VI twin and `check.py`:
  `fk-workspace`.
- `status: review` until the user decides.
- **Never rewrite an accepted ADR.** Write a new one, set the old one to `status: superseded` with
  `superseded_by: ADR-NNNN`, and add a CHANGELOG line.
- Link the ADR from the design docs it affects.
