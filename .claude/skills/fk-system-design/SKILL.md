---
name: fk-system-design
description: Analyse and design system architecture in specs/design/system/SYS-*.md, covering C4 context and container diagrams in Mermaid, components and responsibilities, interfaces, quality attributes mapped to NFRs, deployment, cross-cutting concerns and risks. Use when starting a new system or major subsystem, adding a service or integration, or when NFRs such as scale, availability or security drive structure.
---

# fk-system-design

The goal is the **smallest architecture that meets the approved REQs and NFRs**, with
every structural choice traceable to a requirement or an ADR. Follow the `fk-workspace`
conventions.

## Steps

1. **Inputs.** Read the approved REQs (especially the NFRs and constraints), the
   existing ADRs, and the current code structure. In an existing system, describe what
   *is* before proposing what *should be*.
2. **Context (C4 level 1).** Show the system as one box, with its users and external
   systems and what flows between them.
3. **Containers (C4 level 2).** Show the deployable units (web app, API, worker,
   database, queue, cache, third-party), each with its tech choice and responsibility,
   and the protocols between them.
4. **Components.** For each container that is new or changing: its modules, the one
   responsibility of each, and who calls whom. Draw the component level (C4 level 3)
   only where it is non-trivial.
5. **Quality attributes.** Make a table mapping each NFR to the architectural tactic
   that satisfies it (caching, replication, queueing, rate limiting, encryption) and to
   how it is verified (`EVAL-xxx`).
6. **Cross-cutting concerns.** Cover authentication and authorisation, configuration
   and secrets, logging, metrics and tracing, error handling, idempotency and retries,
   and data privacy.
7. **Deployment.** Cover environments, hosting, scaling unit, CI/CD, backup and
   disaster recovery. Add a Mermaid deployment diagram if there is more than one node.
8. **Decisions.** Every hard-to-reverse choice (database engine, sync or async, monolith
   or services, cloud vendor) goes through `fk-adr`. The SYS doc links each ADR.
9. **Risks and open questions.** Cover single points of failure, scaling limits, vendor
   lock-in, and unknown load.

Use the [template](template.md). Use Mermaid `flowchart` with subgraphs for C4, since it
renders everywhere.

## Diagrams

Write them with `fk-diagram`, then run `mmdlint.py` on the doc; it must report 0 errors.

## Completion criterion

- Every NFR maps to a tactic and an EVAL.
- Every container has a responsibility and a technology.
- Every hard choice has an ADR.
- The diagrams render, the VI twin is in sync, and `check.py` reports 0 errors.
