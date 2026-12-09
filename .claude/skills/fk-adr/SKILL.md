---
name: fk-adr
description: Make and record decisions in specs/decisions/ADR-*.md by framing criteria, comparing 2-3 grounded options, recommending one with a flip condition, running a pre-mortem, and supersede instead of edit. Use when choosing between approaches, technologies, data models or scopes, when a choice is hard to reverse, or when someone asks why something was done a certain way.
---

# fk-adr

## Decide

1. **Frame** the decision in one sentence. List the criteria from the REQ, NFRs and
   constraints, marking each as a must-have or a nice-to-have.
2. **Generate** several real options, including "do nothing" or "the smallest change".
   Drop those that break a must-have or that the codebase rules out. Keep 2-3.
3. **Ground** each option in evidence: what the project already uses, research notes
   (`RES-xxx`), benchmarks, docs and cost.
4. **Compare** them in a table: fit to the must-haves, effort, risk, reversibility,
   operating cost.
5. **Recommend** one, with the deciding reason in one line and the **flip condition**
   ("choose B instead if …").
6. **Pre-mortem.** Assume the choice failed in six months. State the most likely cause
   and the mitigation.

If the decision depends on the user's priorities (taste, budget, deadline), present the
table and your recommendation, and let the user choose. Set `status: review` until they
do.

## Record? Write an ADR only when all three hold

- the decision is **hard to reverse**,
- it would **surprise** a reader who lacks the context, and
- it came from a **real trade-off**.

Otherwise, mention the choice in the relevant TS/DB/UI doc and skip the ADR.

## Write

- Use the [template](template.md), with the next number after the highest existing
  ADR. Set `links` to the REQ or RES that raised the decision.
- An ADR can be a single paragraph. Add *Considered options* and *Consequences* only
  when they are non-obvious.
- **Never rewrite an accepted ADR.** To reverse it, write a new ADR, set the old one to
  `status: superseded` with `superseded_by: ADR-NNNN`, and add a CHANGELOG line.
- Update the design docs affected by the decision so they link to the ADR.

## Completion criterion

- The decision has a recommendation with its deciding reason and flip condition, and
  it is either recorded as an ADR with its VI twin or noted in a design doc.
- `check.py` reports 0 errors.
