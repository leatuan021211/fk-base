---
name: fk-sec-threat-model
description: Threat-model a system, feature or change with STRIDE per element. It draws a Mermaid data-flow diagram with trust boundaries, lists the elements, derives the threats each element type is exposed to, writes abuse cases, rates likelihood and impact, maps each threat to a control (ASVS 5.0) and to the test that proves it, and records the decision on each residual risk (mitigate, accept, transfer). The result goes in a TM doc in specs/design/security/. Use at design time for a new system, feature, integration or auth flow, before a security audit, or when asked what could go wrong or how something could be attacked.
---

# fk-sec-threat-model

Answer four questions (Shostack): **What are we working on? What can go wrong? What are we going to do about it? Did we do a good job?**

## 1. Model the system

- Use the SYS, TS, DB and FLOW docs as input. If they are missing, read the code: entry points, routes, actions, jobs and integrations.
- Draw a **data-flow diagram** in Mermaid. Each trust boundary is a `subgraph`: internet, browser, Next.js server, API, DB, third party. Label each flow with its data and protocol.

```mermaid
flowchart LR
  subgraph Internet
    U[User browser]
  end
  subgraph Web[Next.js server]
    P[proxy.ts]
    A[Server Actions / DAL]
  end
  subgraph Api[FastAPI]
    R[Routers] --> S[Services] --> Repo[Repositories]
  end
  DB[(PostgreSQL)]
  U -- "HTTPS form post, session cookie" --> P --> A
  A -- "HTTP + Bearer token" --> R
  Repo -- "SQL (bound params)" --> DB
```

- List the **elements**: external entities, processes, data stores and data flows. For each, give the data it handles and its classification (public, internal, personal, secret).

## 2. Find threats: STRIDE per element

| Element type | Check |
|---|---|
| External entity (user, third party) | **S**poofing, **R**epudiation |
| Process (API, action, job) | **S T R I D E**: all six |
| Data store (DB, cache, files, cookies) | **T**ampering, **I**nformation disclosure, **D**enial of service; **R** if it holds logs |
| Data flow (crossing a boundary) | **T**, **I**, **D** |

| STRIDE | Property broken | Typical web threats | Typical controls (ASVS) |
|---|---|---|---|
| Spoofing | authentication | credential stuffing, session fixation, forged JWT | V6, V7, V9 |
| Tampering | integrity | mass assignment, IDOR edit, SQL/command injection, CSRF | V1, V2, V3, V4 |
| Repudiation | non-repudiation | no audit trail for admin and money actions | V16 |
| Information disclosure | confidentiality | BOLA read, verbose errors, secrets in code or logs, CORS | V8, V13, V14, V16 |
| Denial of service | availability | unbounded page size or upload, regex, expensive queries | V2, V4, V5 |
| Elevation of privilege | authorisation | BFLA (user calls an admin route), role in the token not checked | V8 |

Also write **abuse cases** from the REQ: "As an attacker I … so that I …". Cover each money, identity, admin and data-export flow.

## 3. Rate and decide

- Likelihood (L/M/H): reachable by whom, and how much skill it needs.
- Impact (L/M/H): the asset and how many users.
- Risk = the higher of the two, raised one level when both are H. It maps to severity in fk-sec-audit.
- Each threat gets a **response**:
  - `mitigate`: the control, and where it lives in the code or design;
  - `accept`: user decision, with a reason and expiry;
  - `transfer`: provider or insurer;
  - `avoid`: drop the feature.
- Each mitigated threat names its **proof**: a TC case (`SEC-`/`AUTH-` category), a test name, or a scanner rule. A threat with no proof is not mitigated.
- New controls are requirements. Give them to the analyst (NFR or AC on the REQ) and the architect (TS). If the docs are approved, raise a change request.

## 4. Review

- Re-run the threat model when a trust boundary, auth flow, data classification or integration changes.
- After an audit, link the findings back to their threats. A finding that matches no threat means the model missed something: add it.

Write the TM doc from `template.md` (EN and VI twins) in `specs/design/security/`. Run `check.py specs`.
