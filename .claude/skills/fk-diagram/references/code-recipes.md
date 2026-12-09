# Code → diagram recipes

First locate the files with `fk-find` (`ff.py`, Glob) and the facts with Grep. Then
draw from the facts, never from assumptions. Cite the source files in a `%%` comment
at the top of the diagram.

| Want | Gather | Draw as |
|---|---|---|
| Module or package dependencies | `deps.py <root> --depth 1-2 [--external]` | flowchart (generated; trim and rename after) |
| Folder overview | `ff.py --tree <dir> --depth 2` | mindmap (root = repo, children = top folders with a one-line purpose) |
| HTTP routes and handlers | Grep `(get\|post\|put\|delete)\(['"]/`, `@app.route`, `@Get(` | flowchart: route → handler → service → DB |
| One request end to end | Read the handler, then follow the calls (Grep each function name) | sequenceDiagram, with each participant a module and each message a real function or endpoint |
| DB schema | ORM models (Grep `class .*\(Base\)`, `model `, `@Entity`, `CREATE TABLE`) | erDiagram, with real columns and relations |
| Entity lifecycle | Grep the status enum and its assignments (`status = `, `.setStatus(`) | stateDiagram-v2, with one transition per assignment site |
| Class structure | Grep `class `, `extends`, `implements` within one module | classDiagram (one module at a time) |
| Event or queue flow | Grep `publish(`, `emit(`, `subscribe(`, `on('` and the topic names | flowchart: producers → topic (`[[topic]]`) → consumers |
| Change over time | `git log --oneline --since=…`, tags | timeline |

## Rules

- **One question per diagram.** For a big repo, draw a top-level `deps.py --depth 1`
  overview, then one zoomed diagram per area of interest.
- **Name nodes as the code does** (the module, function or table name). Add a
  plain-language line with `<br/>` if needed.
- **Mark what is inferred.** Draw dotted edges (`-.->`) for links you inferred rather
  than read, and say so in the caption.
- **`deps.py` cycles** (`%% CYCLE:` lines) are findings. Mention them to the user.
