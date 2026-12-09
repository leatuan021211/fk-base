---
id: REQ-001
type: requirement
title: <short title>
status: draft
version: 1
updated: YYYY-MM-DD
lang: en
links: []
priority: must        # must | should | could | wont (MoSCoW, for the whole REQ)
source: <who/where it came from>
---

# REQ-001 <title>

## Raw request
> <verbatim text, source, date — never edited>

## Summary
<1-3 lines: who needs what, and why>

## Problem
<the pain today; evidence if any>

## Goals
- G-1 <outcome, measurable if possible>

## Non-goals
- <explicitly out of scope>

## Users & roles
| Role | Can | Cannot |
|---|---|---|

## User stories
- US-1 As a <role>, I want <capability>, so that <benefit>.

## Functional requirements
| ID | The system shall… | Priority | Story |
|---|---|---|---|
| FR-1 | | must | US-1 |

## Non-functional requirements
| ID | Category | Requirement (quantified) | Measured by |
|---|---|---|---|
| NFR-1 | performance | p95 < 300 ms at 50 rps | load test, EVAL-xxx |

## Business rules
- BR-1 <invariant / formula / limit>

## Acceptance criteria
- **AC-1** (FR-1) Given <context>, when <action>, then <observable result>.
- **AC-2** (FR-1, error path) Given …, when …, then …

## Constraints
- <tech, legal, budget, deadline, platform>

## Assumptions
- <believed true, not yet verified>

## Dependencies
- <other REQs, systems, teams>

## Risks
| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|

## Notes for design
- <implementation ideas raised; not requirements>

## Open questions
1. TBD(<question>) — ➡️ recommended: <answer>
