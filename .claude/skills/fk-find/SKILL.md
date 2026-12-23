---
name: fk-find
description: Quickly locate files and folders by fuzzy name, extension, recency or structure, map a directory tree, search inside files, or find things outside the project (whole disk via Spotlight). Use when asked where something is, to list or map a folder, to find recently changed files, or before reading code to build context.
---

# fk-find

| Question | Tool |
|---|---|
| files by glob (`**/*.test.ts`) | Glob |
| text or regex inside files | Grep; count first, narrow with `glob` or `type` |
| fuzzy name ("usr ctrl"), **folders**, several terms, ranked | `ff.py QUERY` |
| recently changed files | `ff.py --changed 2h` |
| directory overview | `ff.py --tree PATH --depth 2` |
| anywhere on the Mac | `ff.py NAME --spotlight [-p ~/Desktop]` |

```bash
FF="${CLAUDE_SKILL_DIR}/scripts/ff.py"    # set it again in each Bash call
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

It respects `.gitignore`. Add `--hidden` for dotfiles and `--no-ignore` for ignored files. It exits 1
when nothing matches; the footer on stderr gives the count and the lister used.

**No hits?** Widen in this order: exact name → fuzzy → `--hidden` → `--no-ignore` → `--spotlight`. Try
camelCase, snake_case and kebab-case spellings and synonyms, and consider that the file is generated.

Answer with exact paths (`file:line` for content), or "not found" with the queries and levels you
tried.
