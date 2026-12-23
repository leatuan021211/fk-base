---
name: fk-codebase-design
description: Design how a codebase is organised, covering architecture style, folder layout (by feature or by layer), dependency direction rules and how to enforce them, cross-cutting conventions, test strategy and quality gates, recorded in a SYS doc, ADRs and AGENTS.md. Use when starting a new project, restructuring an existing one, or when conventions or layering are unclear or inconsistent.
---

# fk-codebase-design

Choose the **simplest structure that keeps change local**, with rules a tool can check. For an
existing codebase start from the `fk-codebase-map` doc and copy its patterns.

1. **Drivers:** the REQs, NFRs and constraints (team size, deploy targets, growth) that shape the
   structure, most important first.
2. **Style**, as an ADR (`fk-adr`). Take the smallest that meets the drivers:

   | Option | Fits when |
   |---|---|
   | Modular monolith (default) | one deployable, several domains |
   | Layered (`ui → app → domain ← infra`) | CRUD-heavy, one domain |
   | Hexagonal | several external systems, high testability need |
   | Services | independent scaling, deploys or teams are *proven* needs |

3. **Layout:** by feature first, then by layer inside the feature. Shared code needs two users. Give
   the tree with one line per folder; when restructuring, a migration path rather than a big bang.
4. **Dependency rules:** a table of allowed import directions, for example "`feature A` imports only
   the public `index` of `feature B`". Pick the tool from
   [references/enforcement.md](references/enforcement.md) and write its config: unenforced rules
   decay.
5. **Module boundaries:** the public interface of each and what it hides (`fk-module-design` when it is
   not trivial).
6. **Conventions,** one decision and one canonical example each: errors, logging, configuration and
   secrets, validation, naming, concurrency, dates and money.
7. **Tests:** what is proved at which level, fixtures, and a time budget per level.
8. **Gates:** formatter, linter, types, dependency rules, tests, coverage floor: exact commands, and
   where each runs. Put them in DOD-001.
9. **`AGENTS.md`:** the layout rule, the dependency rule, the example files and the commands. Coding
   agents follow what is written there.

Record it in a SYS doc section *Codebase structure* (`fk-workspace`), with a layer `flowchart` of the
allowed arrows (`fk-diagram`).

**Done when** every folder has a purpose, every rule has an enforcement mechanism or "manual,
because …", every convention has an example, and the gates have exact commands.
