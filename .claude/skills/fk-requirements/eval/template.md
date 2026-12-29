---
id: EVAL-001
type: evaluation
title: Evaluation plan for REQ-001 <title>
status: draft
version: 1
updated: YYYY-MM-DD
lang: en
links: [REQ-001]
---

# EVAL-001 Evaluation plan for REQ-001

## Summary
<what is being evaluated, and the overall pass rule, e.g. "all must-ACs pass + NFR-1 met">

## Evaluation method
| Check | Covers | Method | Level | Data / fixture | Pass threshold | Owner | When |
|---|---|---|---|---|---|---|---|
| E-1 | AC-1 | e2e (Playwright) | CI | valid user fixture | redirected to /home, session cookie set | dev | every PR |
| E-2 | NFR-1 | load (k6) | staging | 50 rps, 10 min | p95 < 300 ms, error < 0.1% | dev | pre-release |

## Manual checks
### M-1 <name> (covers AC-x)
1. <step>
2. <step>
Expected: <result>

## Success metrics (post-release)
| Metric | Baseline | Target | Window | Source |
|---|---|---|---|---|

## Regression scope
- <existing behaviour that must still pass>

## Open questions
1. TBD(<question>)
