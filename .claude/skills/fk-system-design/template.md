---
id: SYS-001
type: system
title: <system name> architecture
status: draft
version: 1
updated: YYYY-MM-DD
lang: en
links: [REQ-001, ADR-0001]
---

# SYS-001 <system> architecture

## Summary
<style (e.g. modular monolith + worker), key drivers (NFR-x), main trade-off>

## Context
```mermaid
flowchart LR
  user([User]) -->|HTTPS| sys["System name"]
  sys -->|REST| ext["External: Payment API"]
```

## Containers
```mermaid
flowchart LR
  subgraph sys["System name"]
    web[Web app<br/>Next.js] -->|REST/JSON| api[API<br/>Node/Fastify]
    api --> db[(PostgreSQL)]
    api -->|enqueue| q[[Queue]] --> worker[Worker]
  end
```

| Container | Technology | Responsibility | Owns data |
|---|---|---|---|

## Components
### <container>
| Component | Responsibility | Called by | Calls |
|---|---|---|---|

## Interfaces
| From → To | Protocol | Contract (TS doc) | Sync/async | Auth |
|---|---|---|---|---|

## Quality attributes
| NFR | Tactic | Verified by |
|---|---|---|
| NFR-1 p95 < 300 ms | cache hot reads (Redis), DB index on … | EVAL-001 E-2 |

## Cross-cutting concerns
- **AuthN/AuthZ:**
- **Config & secrets:**
- **Observability:** logs / metrics / traces
- **Errors, retries, idempotency:**
- **Privacy / PII:**

## Deployment
<environments, hosting, scaling, CI/CD, backup/DR>

## Decisions
- ADR-0001 <title>

## Risks
| Risk | Impact | Mitigation |
|---|---|---|

## Open questions
1. TBD(<question>)
