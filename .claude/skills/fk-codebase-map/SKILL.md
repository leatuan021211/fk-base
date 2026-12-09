---
name: fk-codebase-map
description: Map an existing codebase as it is (stack, entrypoints, structure, module dependencies and coupling, hotspots, tests, tooling, conventions) into an as-is SYS doc in specs/. Use when joining or inheriting a project, before designing changes or an improvement audit, or when asked how the codebase is organised or works.
---

# fk-codebase-map

Describe **what is**, with evidence, before anyone proposes what should be. Every claim
cites a path, a command and its output, or a `file:line`. Follow the `fk-workspace`
conventions.

Set the script paths as `fk-improve-audit` explains (`$AUD`, `$DG`, `$FF`).

## Steps

Run the independent steps in parallel.

1. **Stack and tooling.** Read the manifests (`package.json`, `pyproject.toml`,
   `go.mod`, `Cargo.toml`, `pom.xml` and similar), the lockfiles, the CI config, the
   Docker and compose files, `AGENTS.md`/`CLAUDE.md`/`README`, the lint, format and
   type configs, and the test runner config. Record the real commands for build, test,
   lint, typecheck and run.
2. **Shape.** Run `python3 "$FF" --tree . --depth 2`. Name each top-level
   folder's responsibility in one line.
3. **Entrypoints.** Find what starts things: the main or bin files, the server
   bootstrap, route registration, CLI commands, job and queue consumers, cron jobs,
   exported package entrypoints. Grep the framework markers.
4. **Dependencies.** From `fk-diagram`:
   - `python3 "$DG/deps.py" . --depth 1` gives the diagram; repeat at depth 2 for big areas.
   - `deps.py . --depth 1 --metrics` gives fan-in, fan-out, instability and cycles.
   - Add `--external` once to list the key third-party dependencies.
5. **Hotspots.** `python3 "$AUD/hotspots.py" . --since 12.months`
   gives churn × complexity. The top 10 are where change concentrates.
6. **Request path.** Trace one representative feature end to end (entry → logic →
   data) and draw it as a `sequenceDiagram`. Name the layers you actually crossed.
7. **Data.** Cover the schema source (migrations, ORM models, SQL), the stores and
   caches, and external services and their clients.
8. **Tests.** Cover where the tests live, their kinds (unit, integration, e2e), the
   rough count per area, which hotspots have no tests, and whether the suite passes
   (run it if it is cheap; say so if you didn't).
9. **Conventions.** Cover the naming, the error-handling style, logging, configuration
   and secrets, and dependency injection. Cite one canonical example file per
   convention. Seed `glossary.md` with the domain terms found in the code.

## Output

Write `specs/design/system/SYS-xxx-as-is.md` (title "As-is architecture",
`status: review`) and its VI twin. Use these sections:

| Section | Content |
|---|---|
| Summary | |
| Stack & commands | |
| Structure | tree + responsibilities |
| Entrypoints | |
| Dependencies | Mermaid diagram + metrics table + cycles |
| Hotspots | top 10 |
| Request path | sequence diagram |
| Data | |
| Tests | |
| Conventions | |
| Risks & smells noticed | leads only; `fk-improve-audit` ranks them |
| Unknowns | |

Lint the diagrams with `mmdlint.py`. Run `check.py`.

## Completion criterion

- Every top-level folder has a responsibility.
- Every entrypoint kind found is listed.
- The dependency diagram, metrics, hotspots and the real commands are included, each
  with its source.
- Unknowns are explicit.
- `mmdlint` and `check.py` report 0 errors.
