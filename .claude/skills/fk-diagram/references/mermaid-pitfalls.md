# Mermaid pitfalls (read before the first lint)

These rules are ranked by how often they break rendering. `mmdlint.py` checks the ones
marked ✓.

1. ✓ **Quote any label that contains punctuation.** Write `id["Text (x): y"]`. Without
   quotes, `( ) [ ] { } : ; # < > | "` end or confuse the shape. `<br/>` is the one
   allowed tag. For a literal `"` inside a quoted label, use `#quot;`.
2. ✓ **`end` is reserved** as a node ID in flowcharts, and it closes blocks. Use
   `done["end"]`. Also avoid bare `default`, `style`, `class`, `classDef`, `click`,
   `call` and `href` as IDs.
3. ✓ **Write `flowchart`, not `graph`.** It supports subgraph directions and newer
   shapes.
4. ✓ **Comments are `%%`.** A single `%` breaks the parse.
5. ✓ **Every `subgraph`, `alt`, `opt`, `loop`, `par`, `critical`, `rect` and `box`
   needs its `end`.**
6. ✓ **Node IDs starting with `o` or `x` right after `--`** become circle or cross
   arrowheads (`A--oB`). Put a space before them or rename the node.
7. ✓ **A `;` inside a sequence message** ends the statement. Write `#59;`.
8. ✓ **Frontmatter `---` must be line 1** of the block.
9. ✓ **Each `classDef` sets `fill`, `stroke` and `color`.** Missing `color` makes text
   unreadable in dark mode.
10. **Don't link to a subgraph ID and to a nested subgraph at the same time.** Link to
    the nodes inside instead.
11. **A subgraph's `direction` is ignored** when its nodes link outside it.
12. **Labels render as Markdown in Mermaid v11**, so `_` and `*` may turn into italics.
    Quote such labels.
13. **Hard limits** are about 50k characters and about 500 edges per diagram. These
    can't be raised from the diagram itself, so split the diagram.
14. **erDiagram attribute lines** follow `type name PK|FK|UK "comment"`. Types contain
    no spaces (use `varchar_255` or `decimal`).
15. **stateDiagram-v2.** A state name with spaces needs `state "Long name" as s1`.
    Notes use `note right of s1 ... end note`.

## Layout tips (since you can't position by pixels)

- Declaration order drives placement. Declare in reading order, and keep groups
  together.
- If lines cross, flip `LR` ↔ `TD` first, then wrap related nodes in a subgraph.
- If one node has 5 or more edges, insert a grouping node between it and its targets.
- Back-edges (cycles) tangle a flowchart. Use a state diagram, or put the loop inside a
  subgraph.
