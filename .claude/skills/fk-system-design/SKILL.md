---
name: fk-system-design
description: Design services, components and how they connect, for scale and availability. Use for a new system, service or integration.
---

# fk-system-design

Aim for the **smallest architecture that meets the approved REQs and NFRs**. Copy the
[template](template.md). IDs, frontmatter, VI twin and `check.py`: `fk-workspace`.

1. Read the REQs (NFRs and constraints first), the ADRs and the code. In an existing system describe
   what *is* before what *should be* (`fk-codebase-map`).
2. **Context, then containers:** each deployable unit has a technology, one responsibility and the
   protocol to its neighbours. Go to component level only where it is non-trivial.
3. **Quality attributes:** map each NFR to the tactic that satisfies it and the `EVAL-xxx` check that
   proves it. A tactic that serves no NFR is cut.
4. **Cross-cutting:** auth, configuration and secrets, observability, errors, retries and idempotency,
   privacy: one decision each.
5. **Deployment:** environments, scaling unit, backup and disaster recovery.
6. **Risks:** single points of failure, scaling limits, lock-in, unknown load.
7. Every hard-to-reverse choice (engine, sync or async, monolith or services, vendor) goes through
   `fk-adr`, and the SYS doc links it.

Draw C4 as a Mermaid `flowchart` with subgraphs and lint it with `mmdlint.py` (`fk-diagram`).

**Done when** every NFR has a tactic and an EVAL, every container has a responsibility and a
technology, and every hard choice has an ADR.
