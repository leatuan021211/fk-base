---
name: fk-find
description: Quickly locate files and folders by fuzzy name, extension, recency or structure, map a directory tree, search inside files, or find things outside the project (whole disk via Spotlight). Use when asked where something is, to list or map a folder, to find recently changed files, or before reading code to build context.
---

# fk-find

Pick the **cheapest tool that answers the question**, narrow first, and batch
independent lookups in one turn.

## Decision table

| Question | Tool |
|---|---|
| Files by glob in the project (`**/*.test.ts`) | **Glob** tool (built in, fastest) |
| Text or regex inside files | **Grep** tool (ripgrep). Narrow with `glob`/`type`; use `output_mode: count` first |
| Fuzzy name ("usr ctrl"), **folders**, several terms, ranked | `ff.py QUERY` |
| Recently changed files | `ff.py --changed 2h` (with or without a query) |
| Directory map or overview | `ff.py --tree PATH --depth 2` |
| Something outside the project or anywhere on the Mac | `ff.py NAME --spotlight [-p ~/Desktop]` (mdfind) |
| Code structure (calls, classes) | Grep for the definition, then Read the narrow range. Use `ast-grep` only if it is installed |

`ff.py` lives at `<this-skill-dir>/scripts/ff.py`. It needs no dependencies. It lists
files through ripgrep if a real `rg` binary exists, otherwise through
`git ls-files` (which respects `.gitignore`), otherwise by walking the tree with noisy
folders pruned (`node_modules`, `.git`, `dist` and so on).

## ff.py cheatsheet

```bash
FF="$(for d in .claude/skills/fk-find ../.claude/skills/fk-find "$HOME/.claude/skills/fk-find"; do [ -f "$d/scripts/ff.py" ] && echo "$d/scripts/ff.py" && break; done)"
python3 "$FF" user ctrl                 # fuzzy, all terms must match → src/users/user_controller.ts
python3 "$FF" auth -t d                 # folders only
python3 "$FF" "^index" -e ts -e tsx     # basename starts with "index", .ts or .tsx
python3 "$FF" /api/ route               # a term with "/" matches the path literally
python3 "$FF" "'config" "json$"         # 'literal substring, ends with json
python3 "$FF" --changed 1d -n 50        # everything modified in the last day
python3 "$FF" model -p backend -p shared -d 3   # several roots, depth limit
python3 "$FF" --tree src --depth 2      # tree with file counts per folder
python3 "$FF" invoice --spotlight -p ~/Documents   # whole-disk search by name
python3 "$FF" spec --json               # JSON lines: path, type, score, size, mtime
```

Hidden or ignored paths: add `--hidden` for dotfiles, `--no-ignore` for
`.gitignore`d files and noise folders.

`ff.py` exits with code 1 when nothing matches. The footer on stderr gives the count,
the time taken and the lister used.

## Search patterns

1. **Locate, then read narrowly.** Find the file with `ff` or Glob, find the line with
   Grep (`-n`), then Read only that range with `offset` and `limit`.
2. **Count before listing.** Run Grep with `output_mode: count`, or `ff -n 5`, to size
   the hit set before dumping it.
3. **Batch.** Send independent Glob, Grep and `ff` calls in the same message.
4. **Widen gradually.** Go from exact name, to fuzzy, to `--hidden`, to `--no-ignore`,
   to `--spotlight`. Say which level found the result.
5. **No hits?** Check the spelling variants (camelCase, snake_case, kebab-case), the
   synonyms, and whether the file is generated or gitignored. Then report "not found",
   listing what you tried.

## Optional speed-ups (the user installs them; never install them yourself)

`brew install fd fzf ripgrep ast-grep tree`. `ff.py` picks up a real `rg`
automatically. For an interactive picker in the user's own terminal (not the agent),
use `fd | fzf`.

## Completion criterion

The answer gives exact paths (and `file:line` for content). For "not found", it gives
the list of queries and levels tried.
