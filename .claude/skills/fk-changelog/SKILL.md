---
name: fk-changelog
description: Record change history for specs by bumping a doc's version, updating its date, and adding a line to specs/CHANGELOG.md and CHANGELOG.vi.md. Use after any edit to a spec doc whose status is review, approved or done, after superseding a doc, or when asked what changed, when and why.
---

# fk-changelog

The changelog lets anyone answer "what changed in the specs, when, and why?" without
reading a git diff.

## When a line is required

| Doc status before the edit | Bump `version` | CHANGELOG line |
|---|---|---|
| draft | no | no |
| review, approved, done | yes | yes |
| → superseded | yes | yes, naming the replacement |

A typo fix still bumps the version, but its line can be short ("wording").

## Steps

1. In the EN doc, set `version: N+1` and `updated: <today>`.
2. Update the VI twin and set its `source_version: N+1`.
3. At the top of `specs/CHANGELOG.md`, under the `## <today>` heading (create it if it
   is missing, newest first), add:
   `- <ID> v<N+1>: <what changed>. Why: <reason or triggering ID>. (<agent or person>)`
4. Add the same line, in Vietnamese, to `CHANGELOG.vi.md`:
   `- <ID> v<N+1>: <thay đổi gì>. Lý do: <lý do/ID>. (<ai>)`
5. If an approved doc changed in substance, list the downstream docs that may now be
   stale. Get them from `check.py --matrix`: the TASKs, EVALs and designs linking to
   it. Report them to the caller; do not silently edit them.

## Answering "what changed?"

Filter `CHANGELOG.md` by ID or date. Use `git log -p specs/<path>` for full detail.

## Completion criterion

- The version is bumped in both files of the pair.
- The line exists in both changelogs.
- Downstream docs that may be stale are reported.
