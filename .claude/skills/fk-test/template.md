---
id: TC-001
type: test-cases
title: Test cases for REQ-001 <title>
status: draft
version: 1
updated: YYYY-MM-DD
lang: en
links: [REQ-001, EVAL-001, TS-001]
---

# TC-001 Test cases for REQ-001 <title>

## Scope
- In: <endpoints, screens, tables, rules covered>
- Out: <what is not tested here and why (covered elsewhere, accepted risk)>
- Test basis: REQ-001 v<n>, TS-001 v<n>, DB-001 v<n>, UI-001 v<n>

## Test conditions
| Cond | Source | Condition | Technique |
|---|---|---|---|
| C-1 | AC-1 | name is 1-120 chars after trim | EP + BVA |
| C-2 | TS-001 errors | duplicate name → 409 PRODUCT_NAME_TAKEN | error guessing, CONC |

## Cases
| ID | AC | Technique | Level | Preconditions / data | Input / steps | Expected | Pri | Automated in |
|---|---|---|---|---|---|---|---|---|
| HP-01 | AC-1 | use case | api | none | POST /products `{"name":"Tea"}` | 201; body.name "Tea"; 1 row | P1 | tests/api/features/test_products_api.py::TestCreateProductApi::test_should_return_created_entity_when_payload_is_valid |
| BV-01 | AC-1 | BVA | api | none | name = 121 × "x" | 422; errors[0] {field: body.name, code: TEXT_TOO_LONG} | P2 | … |
| CONC-01 | AC-1 | error guessing | db | row "Race" exists | insert "Race" via repository | PRODUCT_NAME_TAKEN; still 1 row | P1 | … |

## Manual cases
### MAN-01 <name> (AC-x)
1. <step>
2. <step>
Expected: <result>

## Coverage
<paste tccheck.py summary: AC × category matrix, gaps, automated share>

## Results
| Run | Date | Command | Passed | Failed | Skipped | Notes |
|---|---|---|---|---|---|---|

## Risks not covered
- <risk> — <why accepted, who accepted>

## Open questions
1. TBD(<ambiguous expected result>)
