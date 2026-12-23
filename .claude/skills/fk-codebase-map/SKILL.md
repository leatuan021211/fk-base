---
name: fk-codebase-map
description: Map an existing codebase as it is (stack, entrypoints, structure, module dependencies and coupling, hotspots, tests, tooling, conventions) into an as-is SYS doc in specs/. Use when joining or inheriting a project, before designing changes or an improvement audit, or when asked how the codebase is organised or works.
---

# fk-codebase-map

Describe **what is**, before anyone proposes what should be. Every claim cites a path, a `file:line`,
or a command with its output.

```bash
S="${CLAUDE_SKILL_DIR}/.."                                         # set it again in each Bash call
python3 "$S/fk-find/scripts/ff.py" --tree . --depth 2             # structure
python3 "$S/fk-diagram/scripts/deps.py" . --depth 1               # diagram; depth 2 for big areas
python3 "$S/fk-diagram/scripts/deps.py" . --depth 1 --metrics     # fan-in, fan-out, instability, cycles
python3 "$S/fk-improve-audit/scripts/hotspots.py" . --since 12.months   # churn × complexity
```

Also find out:
- the **real** commands for build, test, lint, typecheck and run (manifests, CI config, `AGENTS.md`);
- every kind of entrypoint: server bootstrap, routes, CLI, jobs and queue consumers, cron, exported
  packages;
- one representative request end to end, naming the layers it actually crossed;
- the schema source, stores, caches and external clients;
- where tests live, which hotspots have none, and whether the suite passes (say so if you did not run
  it);
- one canonical example file per convention (naming, errors, logging, configuration, injection).

Write `specs/design/system/SYS-xxx-as-is.md` ("As-is architecture", `status: review`) and its VI twin
(`fk-workspace`), with these sections: Summary · Stack & commands · Structure (tree and
responsibilities) · Entrypoints · Dependencies (diagram, metrics, cycles) · Hotspots (top 10) ·
Request path (`sequenceDiagram`) · Data · Tests · Conventions · Risks & smells noticed (leads only;
`fk-improve-audit` ranks them) · Unknowns. Add the domain terms you met to `glossary.md`.

**Done when** every top-level folder has a responsibility, every entrypoint kind is listed, the
measurements are included with their commands, and `mmdlint.py` and `check.py` report 0 errors.
