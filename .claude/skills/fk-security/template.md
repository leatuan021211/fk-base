---
id: SEC-001
type: security-audit
title: Security audit <scope>
status: draft
version: 1
updated: YYYY-MM-DD
lang: en
links: [REQ-001, TS-001, TM-001]
---

# SEC-001 Security audit <scope>

## Scope
- Target: <feature / diff BASE..HEAD / release vX / whole repo>; commit or version <sha>
- Components: <backend paths, frontend paths, infra>
- Assets: <personal data, credentials, money, admin functions>
- Standard: OWASP Top 10:2025; ASVS 5.0 level <L1/L2>; chapters in scope <V1, V2, V4, V6, V7, V8, ...>
- Environment: <local / staging URL>; accounts used: <role A, role B>
- Out of scope: <what and why>

## Threats
TM-001 v<n>, or a short STRIDE table for this scope:

| ID | STRIDE | Element | Threat | Control | Checked by |
|---|---|---|---|---|---|
| T-01 | E | PATCH /products/{id} | user edits another user's product | owner check in service | F-?? / authz matrix |

## Method and evidence
| Step | Tool / technique | Result |
|---|---|---|
| Secrets + Python AST + deps | `secscan.py scan --uvx` | <n open (critical a, high b)> |
| Frontend boundary | `nextguard.py` | <n findings> |
| Manual review | fk-security/review: entry points, source → sink | <n candidates, m confirmed> |
| Headers, CORS, cookies, errors | `headercheck.py <urls>` | <summary> |
| Authorisation matrix | tests/api/security/... (role × endpoint × owner) | <pass/fail> |

## Findings
| ID | Severity | Title | Location | CWE | OWASP | ASVS | Status | Owner |
|---|---|---|---|---|---|---|---|---|
| F-01 | high | Product update lacks owner check (BOLA) | `backend/src/app/features/product/service.py:42` | CWE-639 | A01 | V8.2.2 | open | backend-engineer |

### F-01 Product update lacks owner check (BOLA)
- **Description:** <what is wrong, in one paragraph>
- **Exploit scenario:** <who does what to whom; the request or steps; the effect>
- **Evidence:** <code path source → sink, request/response (secrets redacted), test name>
- **Confidence:** <0.8-1.0>
- **Fix:** <concrete change, with the safe pattern>
- **Regression test:** <test that fails before the fix, passes after>

## Accepted risks and false positives
| ID | Decision | Reason | By | Until |
|---|---|---|---|---|

## Retest
| ID | Fixed in | Retest evidence | Result |
|---|---|---|---|

## Verdict
<pass / conditional / fail>: <one-sentence reason>; open: critical <n>, high <n>, medium <n>.
