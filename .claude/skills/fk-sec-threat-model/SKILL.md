---
name: fk-sec-threat-model
description: "Threat-model a system, feature or change with STRIDE per element: Mermaid data-flow diagram with trust boundaries, threats, abuse cases, ratings, controls mapped to ASVS 5.0 and tests, recorded in a TM doc in specs/design/security/. Use at design time for a new system, integration or auth flow, before a security audit, or when asked how something could be attacked."
---

# fk-sec-threat-model

Copy [template.md](template.md) to `specs/design/security/TM-xxx-<slug>.md`. IDs, frontmatter, VI twin
and `check.py`: `fk-workspace`.

1. **Model.** From the SYS, TS, DB and FLOW docs (or the code) draw the data-flow diagram. Each trust
   boundary is a `subgraph` (internet, browser, Next.js server, API, DB, third party), each flow is
   labelled with its data and protocol, and each element has a data classification (public, internal,
   personal, secret).
2. **Find threats,** STRIDE per element:

   | Element | Check |
   |---|---|
   | external entity | S, R |
   | process (API, action, job) | all six |
   | data store (DB, cache, files, cookies) | T, I, D; R if it holds logs |
   | data flow across a boundary | T, I, D |

   | STRIDE | Typical web threats | Controls (ASVS) |
   |---|---|---|
   | Spoofing | credential stuffing, session fixation, forged JWT | V6, V7, V9 |
   | Tampering | mass assignment, IDOR edit, injection, CSRF | V1, V2, V3, V4 |
   | Repudiation | no audit trail for admin and money actions | V16 |
   | Information disclosure | BOLA read, verbose errors, secrets in logs, CORS | V8, V13, V14, V16 |
   | Denial of service | unbounded page size or upload, regex, expensive queries | V2, V4, V5 |
   | Elevation of privilege | BFLA, role in the token not checked | V8 |

   Add an **abuse case** ("As an attacker I … so that I …") for each money, identity, admin and
   data-export flow.
3. **Rate:** likelihood and impact L/M/H. Risk is the higher of the two, one level up when both are H;
   it maps to the `fk-sec-audit` severity.
4. **Respond:** `mitigate` (which control, where in the design), `accept` (the user's decision, with
   reason and expiry), `transfer` or `avoid`. Each mitigated threat names its **proof**: a TC case, a
   test name or a scanner rule. Without a proof it is not mitigated.
5. **New controls are requirements:** give them to the analyst and the architect, through a change
   request if the docs are approved.

Repeat it when a trust boundary, auth flow, data classification or integration changes. An audit
finding that matches no threat means the model missed something: add it.
