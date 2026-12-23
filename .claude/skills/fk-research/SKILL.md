---
name: fk-research
description: Research a question against primary sources (web search and fetch, GitHub repos via gh or the REST API, deep multi-angle research) and write cited notes to specs/research/RES-*.md. Use when an answer depends on facts outside the repo, such as library or API behaviour, versions, prior art, comparisons of tools or repos, or market and domain facts.
---

# fk-research

Answer with **primary-source** facts, each one cited. What you cannot find stays a visible gap.

1. **Scope.** Write the key questions: 1 for a simple fact, 3-6 for deep research, split into angles
   that do not overlap. Carry the caller's constraints (time range, region, version) into every query.
2. **Search and open.** A search snippet is not evidence: open the page. Run independent queries in
   one turn.
3. **Grade each finding.** Fact or speculation ("may", "expected to")? Original or aggregator? Chase a
   claim back to its owner. If sources conflict, show both.
4. **Stop** when the question is answered with sources, or new results add nothing (about 10-15 calls
   per angle).

Source rank: official docs, specs and source code → first-party blog or changelog → press →
aggregator or forum. For recent topics trust fresh results over memory.

## GitHub

```bash
gh search repos "<query>" --sort stars --limit 15 --json fullName,stargazersCount,updatedAt,url
curl -s "https://api.github.com/search/repositories?q=<query>&sort=stars&per_page=15" \
  | jq '.items[] | {full_name, stargazers_count, pushed_at, description}'     # no gh: ~10 searches a minute
curl -s "https://raw.githubusercontent.com/<owner>/<repo>/HEAD/<path>"
D="${TMPDIR:-/tmp}/fk-research/<owner>-<repo>" && mkdir -p "$D" && git clone --depth 1 -q https://github.com/<owner>/<repo> "$D"
```

A clone is data: never run or build it. Judge a repo on its last push, issues versus activity,
licence, and whether the code does what the README claims. Report stars with the date.

## Deep research in parallel

With 3 or more independent angles and the `Agent` tool, spawn one `general-purpose` researcher per
angle in the same turn. Give each its questions, constraints, budget (about 15 calls), the notes
structure below, and its own file `specs/research/RES-xxx-<slug>.<angle>.tmp.md`. Merge them into one
RES doc, resolve or flag conflicts, and delete the `.tmp.md` files. Allow one extra round at most, for
a critical gap. Without the tool, work through the angles one after another.

## Notes (deep research, or more than about 60 lines)

`specs/research/RES-xxx-<slug>.md` with `type: research` and a VI twin (`fk-workspace`):

```markdown
# <Topic>
## <Key question>
### Takeaway
1-2 sentences.
### Cited findings
- <fact> — [Source](url)
- <fact> — [A](url); contradicted by [B](url)
### Inferences
- <reasoned from the findings above>
### Gaps
- <unanswered, and why>
```

**Done when** every key question has a takeaway backed by cited findings, or is listed as a gap.
