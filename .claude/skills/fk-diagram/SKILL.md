---
name: fk-diagram
description: Draw diagrams in Mermaid (flowchart, sequence, state, ER, class, C4-style architecture, mindmap, timeline, gantt), lint them offline, render them to SVG or PNG when mermaid-cli is installed, and generate dependency diagrams from a codebase. Use when asked to draw, visualise or diagram something, when a doc needs a diagram, when a Mermaid block fails to render, or to map a repo's module dependencies.
---

# fk-diagram

A diagram should **argue, not decorate**. Its shape shows something prose can't:
order, branching, ownership, cardinality, state. If removing the labels leaves no
meaning, redesign it.

Scripts live in `$DG`. Set it once per shell:
`DG="$(for d in .claude/skills/fk-diagram ../.claude/skills/fk-diagram "$HOME/.claude/skills/fk-diagram"; do [ -d "$d/scripts" ] && echo "$d/scripts" && break; done)"`

## Steps

1. **Purpose and audience.** Name the one question the diagram answers. Size it to the
   reader:

   | Reader | Nodes |
   |---|---|
   | Overview | 5-7 |
   | Engineering doc | 10-15 |
   | More than 20 | split into several diagrams (by layer, phase or zoom level) |

2. **Pick the type** by the shape of the idea:

   | Idea | Type |
   |---|---|
   | Steps or branching | `flowchart` |
   | Who calls whom over time | `sequenceDiagram` |
   | Lifecycle of one entity | `stateDiagram-v2` |
   | Data schema | `erDiagram` |
   | Code structure | `classDiagram` |
   | System, containers | `flowchart` with subgraphs (C4 style) |
   | Hierarchy | `mindmap` |
   | History | `timeline` |
   | Schedule | `gantt` |

   Read [references/types.md](references/types.md) for a minimal working snippet of
   each type.

3. **Ground it.** For a real system, use the real names (endpoints, events, tables,
   modules), found with `fk-find` or Grep. Placeholders like "Service A" teach nothing.
   For a codebase, generate the skeleton with `deps.py` (below), then edit it.

4. **Write it.**
   - Use `flowchart`, never `graph`.
   - Use readable IDs (`authSvc`, not `A`).
   - Quote any label that contains punctuation (`id["label (x)"]`).
   - Declare nodes in reading order.
   - Use subgraphs for boundaries.
   - Use `classDef` for meaning (error, external, new), and always set `fill`,
     `stroke` and `color` together.

   Before the first lint, read
   [references/mermaid-pitfalls.md](references/mermaid-pitfalls.md).

5. **Lint, always.**
   `python3 "$DG"/mmdlint.py <file.md|file.mmd|dir>` checks every
   Mermaid block offline. Fix everything it reports.

6. **Render, if mermaid-cli exists.** Run
   `bash "$DG"/render.sh <file.mmd|file.md> [svg|png]`. Read the
   PNG to inspect the layout. If lines cross, reorder the declarations, flip `LR`/`TD`,
   or add a subgraph. If `mmdc` is missing, `render.sh` says so: report it and rely on
   the lint.

7. **Deliver.**
   - Inside docs, use a fenced ```` ```mermaid ```` block. This is the default for
     `specs/`, and GitHub renders it.
   - Standalone, use a `.mmd` file plus a rendered `.svg` when available.
   - Bilingual docs keep the same node IDs; only the labels are translated.

## Code to diagram

```bash
python3 "$DG"/deps.py [root] --depth 2 [--lang py|js] [--max-nodes 40] > deps.mmd
```

`deps.py` scans Python and JS/TS imports, resolves the local ones, groups them into
folders at `--depth`, and emits a Mermaid flowchart (edge label = import count).
External packages are omitted unless you pass `--external`. Use it for architecture
overviews, coupling checks and cycle spotting; cycles are listed in a comment block.
For other views, see the recipes in [references/code-recipes.md](references/code-recipes.md).

## Other formats (only when asked or when Mermaid can't express it)

| Need | Use |
|---|---|
| Hand-drawn, editable whiteboard | Excalidraw JSON (`.excalidraw`). Write elements by hand; keep to fewer than 30 |
| Exact layout control, huge graphs | Graphviz `dot` (needs `brew install graphviz`) |
| Interactive, explorable HTML diagrams | the `archify` skill (third party, `npx skills add tt-a1i/archify`; the user installs it) |
| A wireframe or UI layout | `fk-wireframe` |

## Completion criterion

- `mmdlint.py` reports 0 errors.
- The diagram is rendered and viewed when `mmdc` exists; otherwise the report says
  "lint-only, mmdc not installed".
- Node count is within budget, and every label is real rather than a placeholder.
