---
id: ADR-0002
type: decision
title: "Backend: feature-first modular monolith, layered inside each feature"
status: approved
version: 1
updated: 2026-12-09
lang: en
links: []
---

# ADR-0002 Backend: feature-first modular monolith, layered inside each feature

## Decision
The FastAPI backend stays one deployable. Code is grouped by **feature** (`app/features/<x>/`),
with the existing layers inside each feature: router → dependencies → service → repository →
models. A shared platform (`core`, `db`, `errors`) depends on no feature. Features talk to each
other only through a feature's package root, and every such dependency is listed and justified.
Tools enforce the rules: `pyguard` LAYER/OOP (exists) and `import-linter` (rules B1-B5 in SYS-001).
This keeps a change inside one folder, matches the `fk-py-feature` generator, and leaves a clean
seam if a feature ever has to become a service.

## Considered options
| Option | Must-haves | Effort | Risk | Reversibility | Notes |
|---|---|---|---|---|---|
| A Feature-first modular monolith (chosen) | ✅ local change, one deploy, enforceable | S (already the scaffold's shape) | low | easy | |
| B Layer-first (`routers/`, `services/`, `repositories/`) | ⚠️ a feature change touches 5 folders | S | low | easy | common in tutorials; scales badly |
| C Hexagonal with a separate `domain` package | ✅ | M | med | medium | worth it with several external systems; today there are none |
| D Microservices | ❌ ops cost on one VM, no proven need | L | high | hard | |

Flip condition: choose C for a feature that integrates several external systems (payments,
messaging). Split a feature into a service (D) only when its scaling or deploy cadence is
*measured* to differ.

## Consequences
- A cross-feature read, such as orders needing product names, goes through the other feature's
  service exported from its `__init__.py`, never its repository or models. Each one becomes a
  line in `.importlinter` `ignore_imports` that cites the ADR allowing it.
- Shared code moves to the platform only when two features need it.
- Pre-mortem: "the wildcard contract does not work, so rule B4 is silently unenforced".
  Mitigation: the spike in migration step 2 proves the rule fails on a planted violation; if it
  does not fail, add pyguard FEAT001.
