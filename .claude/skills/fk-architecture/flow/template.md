---
id: FLOW-001
type: flow
title: <goal> flow
status: draft
version: 1
updated: YYYY-MM-DD
lang: en
links: [REQ-001, TS-001]
---

# FLOW-001 <title>

## Summary
- **Goal:** <what the actor achieves>
- **Actors:** <user role, system parts, externals>
- **Trigger:** <event>
- **Preconditions:** <…>
- **Postconditions:** success: <…> · failure: <…>
- **Realises:** FR-1, FR-2

## Main flow
1. User opens <screen UI-001>.
2. User submits <form>.
3. System validates (BR-1). **D1:** valid?
4. System <does X> and shows <result>.

```mermaid
flowchart TD
  A[Open UI-001] --> B[Submit form]
  B --> D1{Valid?}
  D1 -- yes --> C[Do X] --> E([Success])
  D1 -- no --> F[Show errors] --> B
```

## Alternative flows
- **3a.** <condition> → <steps> → rejoins at 4 / ends with <…>

## Error handling
| At step | Failure | System response | User sees | Ends / rejoins |
|---|---|---|---|---|

## Sequence
```mermaid
sequenceDiagram
  actor U as User
  participant W as Web
  participant A as API
  participant D as DB
  U->>W: submit
  W->>A: POST /api/v1/… (TS-001)
  A->>D: insert
  D-->>A: ok
  A-->>W: 201
  W-->>U: success
```

## States
```mermaid
stateDiagram-v2
  [*] --> Draft
  Draft --> Submitted: submit [valid]
  Submitted --> Approved: approve / notify
  Submitted --> Rejected: reject
  Approved --> [*]
  Rejected --> Draft: edit
```

## Open questions
1. TBD(<question>)
