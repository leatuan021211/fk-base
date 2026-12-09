---
name: fk-codebase-design
description: Design how a codebase is organised, covering architecture style, folder layout (by feature or by layer), dependency direction rules and how to enforce them, cross-cutting conventions (errors, logging, config, naming), test strategy and quality gates, recorded in a SYS doc, ADRs and AGENTS.md. Use when starting a new project, restructuring an existing one, or when conventions or layering are unclear or inconsistent.
---

# fk-codebase-design

Choose the **simplest structure that keeps change local**. A feature change should
touch one place, and the dependency rules should be checkable by a tool, not merely
written down. Follow the `fk-workspace` conventions. For an existing codebase, start
from the `fk-codebase-map` as-is doc.

## Steps

1. **Drivers.** List the approved REQs and NFRs and the constraints (team size, deploy
   targets, expected growth) that shape the structure. Say which matter most.
2. **Style.** Make it an ADR via `fk-adr`. Prefer the smallest style that meets the
   drivers:

   | Option | Fits when |
   |---|---|
   | Modular monolith (default) | one deployable, several domains, small or medium team |
   | Layered (`ui → app → domain ← infra`) | CRUD-heavy, one domain |
   | Hexagonal (ports & adapters) | several external systems or drivers, high testability need |
   | Services | independent scaling, deploys or teams are *proven* needs |

3. **Layout.** Group code **by feature or domain first, then by layer inside the
   feature**. Shared code earns its place only when two or more features use it. Give
   the tree with a one-line purpose per folder. Copy existing patterns when
   restructuring; propose a migration path rather than a big bang.
4. **Dependency rules.** State the allowed import directions as a table. For example:
   - `domain` imports nothing outward;
   - `feature A` never imports `feature B` internals, only its public `index`;
   - `infra` implements ports defined in `domain`.

   Pick the enforcement tool from
   [references/enforcement.md](references/enforcement.md) and write the rule config
   into the plan. Unenforced rules decay.
5. **Module boundaries.** For each module, state the public interface and what it
   hides. Use `fk-module-design` for any module whose interface is non-trivial.
6. **Cross-cutting conventions**, one decision each with one canonical example:
   - error model (typed errors or results; where they are caught; user-facing
     mapping),
   - logging and tracing,
   - configuration and secrets,
   - validation at trust boundaries,
   - naming (files, types, functions),
   - async and concurrency patterns,
   - date, time and money handling.
7. **Testing strategy.** State what is tested at which level: domain logic as unit
   tests through its interface, adapters as integration tests, critical journeys as
   e2e tests. Cover fixtures and test-data rules, and the speed budget per level.
8. **Quality gates.** List the formatter, linter, type check, dependency-rule check,
   tests and coverage floor (if any). State where each runs (pre-commit, CI) and the
   exact commands. These feed into DOD-001.
9. **Agent conventions.** Add a short *Conventions* section to `AGENTS.md`/`CLAUDE.md`
   with the layout rule, the dependency rule, the canonical example files and the
   commands. Coding agents follow what is written there.

## Output

- A SYS doc section *Codebase structure*: the tree, the rules table with its
  enforcement config, the conventions and the gates.
- ADRs for the style and any non-obvious rule.
- DOD-001 updated with the gate commands.
- `AGENTS.md` conventions.

Diagrams go through `fk-diagram`, using a layer `flowchart` that shows the allowed
arrows.

## Completion criterion

- Every folder has a purpose.
- Every dependency rule has an enforcement mechanism, or an explicit "manual, because …".
- Every convention has a canonical example.
- The gates have exact commands.
- The ADRs are written, and `check.py` reports 0 errors.
