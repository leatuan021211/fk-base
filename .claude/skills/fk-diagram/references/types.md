# Minimal working snippets (copy, then edit)

## flowchart: steps, branching, architecture
```mermaid
flowchart LR
  user([User]) -->|submit| api["API (Fastify)"]
  api --> valid{Valid?}
  valid -- yes --> db[(Postgres)]
  valid -- no --> err["400 VALIDATION_FAILED"]
  subgraph worker["Async worker"]
    q[[Queue]] --> job[Send email]
  end
  db --> q
  classDef bad fill:#fde8e8,stroke:#d33,color:#611
  class err bad
```
Shapes: `[rect]` `(round)` `([stadium])` `[(cylinder)]` `[[subroutine]]` `((circle))`
`{decision}` `{{hexagon}}` `>flag]`. Edges: `-->` `---` `-.->` `==>` `--text-->`
`-->|text|`.

## sequenceDiagram: interactions over time
```mermaid
sequenceDiagram
  autonumber
  actor U as User
  participant W as Web
  participant A as API
  U->>W: click Pay
  W->>+A: POST /orders
  alt card ok
    A-->>W: 201 {id}
  else declined
    A-->>W: 402 PAYMENT_DECLINED
  end
  deactivate A
  Note over W,A: idempotency key = order draft id
```

## stateDiagram-v2: entity lifecycle
```mermaid
stateDiagram-v2
  [*] --> Draft
  Draft --> Submitted: submit [valid]
  Submitted --> Approved: approve
  Submitted --> Rejected: reject
  Rejected --> Draft: edit
  Approved --> [*]
```

## erDiagram: data schema
```mermaid
erDiagram
  USER ||--o{ ORDER : places
  ORDER ||--|{ ORDER_ITEM : contains
  ORDER {
    uuid id PK
    uuid user_id FK
    decimal total
    timestamptz created_at
  }
```
Cardinality: `||` exactly one, `o|` zero or one, `}o` zero or more, `}|` one or more.

## classDiagram: code structure
```mermaid
classDiagram
  class OrderService {
    +create(dto) Order
    -repo OrderRepo
  }
  OrderService --> OrderRepo : uses
  Order "1" *-- "many" OrderItem : contains
```

## C4-style architecture (flowchart + subgraphs; renders everywhere)
```mermaid
flowchart TB
  user([Customer])
  subgraph sys["Shop system"]
    web["Web app<br/>Next.js"] --> api["API<br/>Node"]
    api --> db[("Postgres")]
  end
  pay["Payment provider"]
  user --> web
  api -->|REST| pay
```

## mindmap: hierarchy
```mermaid
mindmap
  root((Product))
    Users
      Roles
      Auth
    Orders
      Checkout
      Refunds
```

## timeline: history
```mermaid
timeline
  title Releases
  2026-Q1 : MVP
  2026-Q2 : Payments : Refunds
  2026-Q3 : Mobile app
```

## gantt: schedule (e.g. from TASK docs)
```mermaid
gantt
  dateFormat YYYY-MM-DD
  title Sprint 1
  section Backend
  TASK-001 Login API :t1, 2026-12-09, 2d
  TASK-002 Migration :t2, after t1, 1d
  section Frontend
  TASK-003 Login form :2026-12-10, 2d
```
