---
id: TS-001
type: tech-spec
title: <feature/component> technical spec
status: draft
version: 1
updated: YYYY-MM-DD
lang: en
links: [REQ-001, SYS-001]
---

# TS-001 <title>

## Summary
<what this builds, in which container, covering FR-x..y, NFR-z>

## Scope
- In: FR-1, FR-2, NFR-1
- Out: <explicit>

## Current state
- `<file:line>` <what exists>

## Interfaces
### `POST /api/v1/<resource>`
| Field | Type | Required | Rules | Example |
|---|---|---|---|---|

Response `201`:
```json
{ "id": "…" }
```
| Status | Code | When | Client action |
|---|---|---|---|
| 400 | VALIDATION_FAILED | | |
| 409 | CONFLICT | duplicate | |

Auth: <role/scope> · Idempotency: <key header?> · Rate limit: <n/min>

## Data
- Reads/writes: <entities> — schema in DB-001
- Cache: `<key pattern>` TTL <n>s, invalidated on <event>

## Logic
1. <step> (enforces BR-1)
2. <step>

## Error handling
| Failure | Detected by | Response | User sees | Retry |
|---|---|---|---|---|

## Security
- <validation, authz per action, PII, abuse cases>

## Performance
- Load: <rps / volume> · Budget: <NFR-x> · Hot path: <…> · Indexes: <…>

## Observability
- Logs: <events> · Metrics: <names> · Alerts: <condition → who>

## Test plan
- <unit / integration / e2e key cases> — see EVAL-001

## Rollout
- Flag: <name> · Migration order: <…> · Backward compat: <…> · Rollback: <steps>

## Alternatives
- <option> — rejected because <reason> (ADR-xxxx if hard to reverse)

## Open questions
1. TBD(<question>)
