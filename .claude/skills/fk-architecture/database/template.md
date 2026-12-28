---
id: DB-001
type: database
title: <domain> data model
status: draft
version: 1
updated: YYYY-MM-DD
lang: en
links: [REQ-001, SYS-001]
---

# DB-001 <domain> data model

## Summary
<engine, scope, key modelling choices>

## Access patterns
| ID | Query (plain words) | R/W | Freq | Budget | Served by | FR |
|---|---|---|---|---|---|---|
| AP-1 | find user by email | R | high | < 10 ms | `users_email_uq` | FR-1 |

## Entities
```mermaid
erDiagram
  USER ||--o{ ORDER : places
  ORDER ||--|{ ORDER_ITEM : contains
  USER {
    uuid id PK
    text email UK
  }
```

| Relationship | Cardinality | On delete | Why |
|---|---|---|---|

## Tables
Naming: snake_case, plural tables, `<table>_id` FKs, `created_at`/`updated_at` on all.

### `users`
| Column | Type | Null | Default | Constraint | PII | Meaning |
|---|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK | | |
| email | citext | no | | UNIQUE | yes | login id (BR-2) |

## Indexes
| Name | Table(columns) | Type | Serves | Note |
|---|---|---|---|---|

## Integrity rules
- BR-1 → `CHECK (quantity > 0)` on `order_items`

## Denormalisation
- <what, why, how kept consistent> (or "none")

## Scale & concurrency
- Rows now / in 1 yr: <…> · Hot spots: <…> · Isolation: <…>

## Migrations
| Step | Change | Reversible by | Zero-downtime? |
|---|---|---|---|
| 1 | add column nullable | drop column | yes |

## Data governance
- PII: <columns> · Encryption: <…> · Retention: <…> · Deletion: <…> · Backup: <…>

## Open questions
1. TBD(<question>)
