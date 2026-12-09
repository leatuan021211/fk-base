---
id: TM-001
type: threat-model
title: Threat model <system or feature>
status: draft
version: 1
updated: YYYY-MM-DD
lang: en
links: [SYS-001, REQ-001, TS-001]
---

# TM-001 Threat model <system or feature>

## Scope and assets
- In: <components, flows>; Out: <what and why>
- Assets: <asset — classification (public / internal / personal / secret) — why it matters>
- Actors: <anonymous, user, admin, third-party service, operator>
- Assumptions: <e.g. TLS terminates at the load balancer; DB not reachable from the internet>

## Data flow
```mermaid
flowchart LR
  subgraph Internet
    U[User browser]
  end
  subgraph App[Server]
    W[Web] --> API[API]
  end
  DB[(Database)]
  U -- "HTTPS" --> W
  API -- "SQL" --> DB
```

| Element | Type | Data | Classification | Boundary crossed |
|---|---|---|---|---|
| E1 User browser | external entity | credentials, form input | personal | internet → web |

## Threats
| ID | Element | STRIDE | Threat / abuse case | L | I | Risk | Response | Control (ASVS) | Proof | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| T-01 | API PATCH /x/{id} | E/I | user edits another user's record by changing the id | H | H | critical | mitigate | owner check in service (V8.2.2) | TC-001 AUTH-03 | planned |

Status: planned / implemented / verified / accepted / transferred.

## Residual risks
| ID | Why accepted | Decided by | Until |
|---|---|---|---|

## New requirements
- <control> → REQ-001 NFR-? / TS-001 §Security (raise a change request if the doc is approved)
