---
name: fk-research
description: Research a question against primary sources (web search and fetch, GitHub repos via gh or the REST API, deep multi-angle research) and write cited notes to specs/research/RES-*.md. Use when an answer depends on facts outside the repo, such as library or API behaviour, versions, prior art, comparisons of tools or repos, or market and domain facts.
---

# RESEARCH protocol

Goal: answer with **primary-source** facts, each one cited. Mark what is missing as a
gap; leave it a gap rather than guessing.

## 1. Scope

- Write the **key questions**: 1 for a simple fact, 3-6 for deep research.
- Decompose deep questions into **angles** that are mutually exclusive and collectively
  exhaustive. Examples: mechanism / data / outlook; or pricing / features /
  integrations / sentiment.
- Carry the caller's constraints (time range, region, version) into every query.

## 2. Search loop (per question or angle)

1. **Gap.** What do I still not know?
2. **Search.** Use short queries (under 5 words) and vary the phrasing; never repeat an
   identical query. Batch independent queries in one turn.
3. **Fetch.** Open promising pages in full. A search snippet is not evidence.
4. **Stop** when the question is answered with sources, when new results stop adding
   anything, or when the budget runs out (about 10-15 calls per angle).

Source rank: official docs, specs and source code → first-party blog or changelog →
reputable press → aggregator, blog or forum. For recent topics, trust fresh results
over memory.

Grade every finding:
- **Fact** or **speculation**? Watch for "could", "may", "expected to".
- **Original** or **aggregator**? Chase the claim back to its owner.
- **Conflict?** Show both sides with sources; don't silently pick one.

## 3. GitHub search

Prefer `gh` if it is installed. Otherwise call the REST API with `curl`.
Unauthenticated, the search API allows about 10 requests a minute, so batch carefully.

```bash
# Repos by stars
gh search repos "<query>" --sort stars --limit 15 \
  --json fullName,stargazersCount,description,updatedAt,url
curl -s "https://api.github.com/search/repositories?q=<query>+in:name,description,readme&sort=stars&per_page=15" \
  | jq '.items[] | {full_name, stargazers_count, pushed_at, description}'

# Code or file search (gh needs auth; the API code search also needs a token)
gh search code "<symbol>" --filename SKILL.md --limit 20

# Read one file without cloning
curl -s "https://raw.githubusercontent.com/<owner>/<repo>/HEAD/<path>"
curl -s "https://api.github.com/repos/<owner>/<repo>/contents/<dir>" | jq '.[].path'

# Need many files: shallow clone into an isolated directory (data only, never execute)
D="${TMPDIR:-/tmp}/fk-research/<owner>-<repo>" && mkdir -p "$D" && git clone --depth 1 -q https://github.com/<owner>/<repo> "$D"
```

Judge a repo on stars, the last push (`pushed_at`), open issues versus activity,
licence, and whether its README claims match its code. Stars are a snapshot: report
them with the date.

## 3b. Deep research in parallel

When there are 3 or more independent angles and the `Agent` tool is available (a subagent
at the nesting limit has none: then work through the angles one after another, with the same
notes structure):
1. Spawn one `general-purpose` researcher per angle, all in the same turn so they run
   in parallel.
2. Give each researcher its angle, its key questions, the constraints, its tool budget
   (about 15 calls), and its own output file
   `specs/research/RES-xxx-<slug>.<angle>.tmp.md`.
3. Tell each researcher to use the notes structure in section 4 and to cite every
   fact.

Then merge the files into one RES doc, resolve or flag the conflicts, and delete the
`.tmp.md` files. Allow at most one extra round, and only for a critical gap.

## 4. Notes (deep research, or more than about 60 lines)

Write the notes to `specs/research/RES-xxx-<slug>.md`, with a VI twin, following the
`fk-workspace` conventions (`type: research`). Use this exact structure for the body:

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

Every fact needs an inline source. A fact with no source moves to **Gaps**.

**Done when** every key question has a takeaway backed by cited findings, or is
explicitly listed as a gap.
