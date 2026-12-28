# Test design techniques, with worked examples

These are the ISTQB specification-based (black-box) techniques, plus experience-based
ones. Name the technique in each case so that a reviewer can see why the case exists.

## Equivalence partitioning (EP)

Split each input into classes the system treats the same way. Test **one representative
per class**, valid and invalid.

Example: `code` is 6-10 alphanumeric characters.

| Class | Representative | Expected |
|---|---|---|
| valid: 6-10 alnum | `AB12CD` | accepted |
| invalid: too short | `AB1` | TEXT_TOO_SHORT |
| invalid: too long | `AB12CD34EF5` | TEXT_TOO_LONG |
| invalid: non-alnum | `AB-12C` | TEXT_PATTERN |
| invalid: empty | `""` | TEXT_TOO_SHORT / FIELD_REQUIRED |

Combine valid classes in one case. Test invalid classes **one at a time**, so one error
cannot hide another.

## Boundary value analysis (BVA)

For ordered partitions (numbers, lengths, dates, counts, pages):
- **2-value:** test each boundary and its outside neighbour. For 1..100 that is
  `0, 1, 100, 101`.
- **3-value:** test each boundary and both neighbours. For 1..100 that is
  `0, 1, 2, 99, 100, 101`. Use it for P1 inputs: money, quantity, permissions.

Also apply it to:
- **lengths in characters**, not bytes, and check how multi-byte text such as `ệ` is
  counted;
- **decimals** at their precision (`0.00`, `0.01`; `9999.99`, `10000.00`);
- **dates** (first and last day, midnight, end of month, leap day, DST change);
- **collections** (0, 1, max, max+1 items);
- **pagination** (page 0, 1, last, last+1; size 0, 1, max, max+1).

`scripts/boundaries.py` generates EP and BVA rows from compact field specs.

## Decision table

When several conditions decide an outcome, make one column per rule. Collapse a column
when one condition alone decides it (`-` = any value). An empty or ambiguous cell is a
**requirement bug**: raise it.

Example: discount.

| Conditions / rule | R1 | R2 | R3 | R4 |
|---|---|---|---|---|
| member | Y | Y | N | N |
| order ≥ 1,000,000₫ | Y | N | Y | N |
| **Discount** | 10% | 5% | 3% | 0% |

That gives 4 cases (`RULE-01`..`RULE-04`), plus BV around 1,000,000₫.

## State transition

Draw the states and events from the FLOW doc.
- **0-switch coverage:** every valid transition once.
- **1-switch coverage:** every pair of consecutive transitions. Use it for P1 lifecycles.
- **Invalid transitions**: the matrix of state × event where the cell is "not allowed".
  These are the high-yield cases; each one expects a specific error code and no change.

| state \ event | pay | cancel | ship |
|---|---|---|---|
| draft | → paid | → cancelled | ✗ ORDER_NOT_PAID |
| paid | ✗ ORDER_ALREADY_PAID | → cancelled (refund) | → shipped |
| cancelled | ✗ ORDER_CANCELLED | ✗ ORDER_CANCELLED | ✗ ORDER_CANCELLED |

## Pairwise (combinatorial)

When there are many independent factors (role × locale × browser × plan), cover every
**pair** of values instead of every combination. 72 combinations shrink to about 12-15
cases. Tools: PICT, `allpairspy`. Use it for COMPAT and configuration matrices, not for
business rules.

## Use case and scenario

Take one case per path of the FLOW: the main path (HP) and each alternative (ALT) and
error (ERR) branch. Most E2E tests come from here.

## Experience-based techniques

- **Error guessing:** use this list.
  - null or missing; empty string; whitespace only;
  - very long input; Unicode or emoji; RTL text;
  - leading zeros; negative zero; NaN or Infinity in JSON;
  - duplicates, including case-only differences;
  - two requests at the same time; a retry after a timeout; a back button or refresh;
  - a stale tab;
  - a clock change or timezone; a slow network;
  - a dependency returns 500 or malformed data;
  - an injection payload.
- **Exploratory charter:** "Explore <area> with <resources> to discover <risk>." Use a
  timebox of 30-60 minutes. Write the notes up as new cases or bugs.

## Property-based and fuzz testing

For parsers, money maths and APIs with an OpenAPI schema, state **properties** instead of
examples:
- a round-trip: `parse(format(x)) == x`;
- an invariant: total = sum of lines;
- "never 500".

Tools:
- Hypothesis (Python), fast-check (TS).
- Schemathesis generates requests from OpenAPI and checks for 5xx responses and schema
  violations. Its stateful mode chains calls through OpenAPI links.

## Choosing quickly

| Input or logic | Start with | Add |
|---|---|---|
| a ranged field | EP | BVA (3-value when P1) |
| a format or enum field | EP | error guessing |
| several interacting conditions | decision table | BVA on numeric conditions |
| a lifecycle or workflow | state transition | invalid-transition matrix |
| a configuration or platform matrix | pairwise | — |
| a whole journey | use case | exploratory charter |
| a parser, maths or schema'd API | property-based | fuzz (Schemathesis) |
