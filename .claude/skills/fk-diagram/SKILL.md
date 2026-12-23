---
name: fk-diagram
description: Draw diagrams in Mermaid (flowchart, sequence, state, ER, class, C4-style architecture, mindmap, timeline, gantt), lint them offline, render them to SVG or PNG when mermaid-cli is installed, and generate dependency diagrams from a codebase. Use when asked to draw, visualise or diagram something, when a doc needs a diagram, when a Mermaid block fails to render, or to map a repo's module dependencies.
---

# fk-diagram

A diagram shows something prose can't: order, branching, ownership, cardinality, state. If removing
the labels leaves no meaning, redesign it.

1. **One question per diagram.** 5-7 nodes for an overview, 10-15 in an engineering doc; past 20,
   split by layer, phase or zoom level.
2. **Pick the type:**

   | Idea | Type |
   |---|---|
   | steps or branching | `flowchart` (never `graph`) |
   | who calls whom over time | `sequenceDiagram` |
   | lifecycle of one entity | `stateDiagram-v2` |
   | data schema / code structure | `erDiagram` / `classDiagram` |
   | system, containers | `flowchart` with subgraphs (C4 style) |
   | hierarchy / history / schedule | `mindmap` / `timeline` / `gantt` |

   A minimal snippet of each: [references/types.md](references/types.md).
3. **Use real names** (endpoints, events, tables, modules), not "Service A". For a codebase start from
   `deps.py`.
4. **Write it:** readable IDs (`authSvc`), quoted labels when they contain punctuation
   (`id["label (x)"]`), `classDef` with `fill`, `stroke` and `color` together. Read
   [references/mermaid-pitfalls.md](references/mermaid-pitfalls.md) before the first lint.
5. **Lint, always; render when `mmdc` exists,** and look at the PNG. If lines cross, reorder the
   declarations, flip `LR`/`TD` or add a subgraph.

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/mmdlint.py" <file.md|file.mmd|dir>       # must report 0 errors
bash "${CLAUDE_SKILL_DIR}/scripts/render.sh" <file.mmd|file.md> [svg|png]     # says so when mmdc is missing
python3 "${CLAUDE_SKILL_DIR}/scripts/deps.py" [root] --depth 2 --lang py --max-nodes 40 > deps.mmd   # imports as a flowchart
```

`deps.py` reads Python and JS/TS imports, groups them by folder at `--depth`, labels edges with import
counts and lists cycles in a comment. `--metrics` gives fan-in, fan-out and instability; `--external`
adds third-party packages. Other views from code:
[references/code-recipes.md](references/code-recipes.md).

In `specs/`, use a fenced `mermaid` block; EN and VI keep the same node IDs. Standalone, deliver a
`.mmd` plus the rendered `.svg`. When `mmdc` is missing, say "lint-only, mmdc not installed".

Only when asked, or when Mermaid can't express it: Excalidraw JSON (hand-drawn, under 30 elements),
Graphviz `dot` (exact layout, huge graphs), the third-party `archify` skill (interactive HTML,
`npx skills add tt-a1i/archify`, which the user installs). A UI layout is a `fk-wireframe`.
