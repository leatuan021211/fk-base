---
name: fk-flow-design
description: Analyse and design action flows in specs/design/flows/FLOW-*.md, covering user flows (Mermaid flowchart), system interactions (sequenceDiagram) and entity lifecycles (stateDiagram), with main, alternative and error paths. Use when describing how a user completes a goal, how components interact for a feature, or how an entity changes state.
---

# fk-flow-design

A flow makes behaviour over **time** explicit, including what happens when it goes wrong. Copy the
[template](template.md). IDs, frontmatter, VI twin and `check.py`: `fk-workspace`.

| Question | Diagram |
|---|---|
| How does a user reach the goal across screens? | `flowchart TD` |
| Which components call which, in what order? | `sequenceDiagram` |
| What states can an entity be in? | `stateDiagram-v2` |
| Which process spans roles or teams? | `flowchart` with one subgraph per role |

1. Write the numbered steps first, then draw them. The steps are the source.
2. **Alternative flows** branch from a main step (`2a.`) and say where they rejoin or end.
3. **Error flows:** for each external call or validation cover timeout, rejection, duplicate and
   concurrent edit, with what the user sees and how the system recovers. They match the error table in
   the TS.
4. **States:** mark transitions as event [guard] / action. Every state is reachable, and every
   non-terminal state has a way out.
5. **Cross-check:** each screen exists in the UI doc, each call in the TS, each stored change in the
   DB doc, or it is flagged.

Split a diagram past about 15 nodes. Lint with `mmdlint.py` (`fk-diagram`).

**Done when** every path ends in a defined postcondition and every step maps to a screen, an interface
or a data change.
