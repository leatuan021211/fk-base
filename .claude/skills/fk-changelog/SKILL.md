---
name: fk-changelog
description: Bump a spec doc's version and log what changed. Use after editing a reviewed or approved doc, or to ask what changed and when.
---

# fk-changelog

A `draft` doc needs no line. Any edit to a doc at `review`, `approved` or `done` does, also a typo
("wording"). So does superseding one: name the replacement.

1. In the EN doc set `version: N+1` and `updated: <today>`. Update the VI twin and set its
   `source_version: N+1`.
2. In `specs/CHANGELOG.md`, under `## <today>` (newest first; create it if missing), add
   `- <ID> v<N+1>: <what changed>. Why: <reason or triggering ID>. (<agent or person>)`
3. In `CHANGELOG.vi.md`, add
   `- <ID> v<N+1>: <thay đổi gì>. Lý do: <lý do/ID>. (<ai>)`
4. If an approved doc changed in substance, list the TASKs, EVALs and designs that link to it
   (`check.py --matrix`) and report them as possibly stale. Do not edit them silently.

To answer "what changed?", filter `CHANGELOG.md` by ID or date; `git log -p specs/<path>` has the
full detail.
