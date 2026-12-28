# specs/ conventions

## Layout

```
specs/
  README.md / README.vi.md          index: how to navigate, current status
  CHANGELOG.md / CHANGELOG.vi.md    history of every change to approved docs
  glossary.md / glossary.vi.md      domain terms (one meaning per term)
  change-requests.md / .vi.md       proposed changes + accepted/rejected decisions (fk-workspace/change-request, cr.py)
  requirements/   REQ-001-<slug>.md
  decisions/      ADR-0001-<slug>.md
  quality/        DOD-001-definition-of-done.md, EVAL-001-<slug>.md, TC-001-<slug>.md, SEC-001-<slug>.md
  tasks/          TASK-001-<slug>.md, board.md
  research/       RES-001-<slug>.md
  design/
    system/       SYS-001-<slug>.md
    tech-specs/   TS-001-<slug>.md
    database/     DB-001-<slug>.md
    flows/        FLOW-001-<slug>.md
    ui/           UI-001-<slug>.md + UI-001-<slug>.html (HTML design of every screen)
    wireframes/   WF-001-<slug>.md + WF-001-<slug>.html
    style/        DS-001-<slug>.md + DS-001-<slug>.html (style board)
    security/     TM-001-<slug>.md (threat model)
```

## IDs

| Prefix | Type (`type:`) | Digits |
|---|---|---|
| REQ | requirement | 3 |
| ADR | decision | 4 |
| DOD | dod | 3 |
| EVAL | evaluation | 3 |
| TC | test-cases | 3 |
| TASK | task | 3 |
| RES | research | 3 |
| SYS | system | 3 |
| TS | tech-spec | 3 |
| DB | database | 3 |
| FLOW | flow | 3 |
| UI | ui | 3 |
| WF | wireframe | 3 |
| DS | design-system | 3 |
| TM | threat-model | 3 |
| SEC | security-audit | 3 |

To assign the next ID, take the highest existing number in the folder and add 1.
- IDs are never reused or renumbered.
- A dropped document becomes `status: superseded` and stays in place.

## Frontmatter (required on every `<ID>-*.md`)

```yaml
---
id: REQ-001
type: requirement
title: Password login
status: draft          # draft | review | approved | done | superseded
version: 1             # integer; bump on every change once approved
updated: 2026-12-08
lang: en               # en | vi
links: [ADR-0001]      # IDs this doc serves or depends on (upstream). [] if none
---
```

A VI twin adds `source_version: <EN version it translates>`.
- `superseded` docs add `superseded_by: <ID>`.
- `task` docs add:
  - `state: todo|doing|blocked|review|done`
  - `owner`
  - `estimate: S|M|L`
  - `depends_on: [TASK-…]`
  - `parallel: true|false`

  `tasks/board.md` and its VI twin are generated from these fields by
  `check.py --board`.

Link direction is always **upstream**:

| Document | Links to |
|---|---|
| TASK | REQ, TS, DB, FLOW, UI, WF, DS |
| TS, DB, FLOW, UI, WF | REQ, SYS, ADR (UI and WF may also link DS) |
| DS | REQ, RES, ADR |
| EVAL | REQ |
| TC | REQ, EVAL, TS, DB, FLOW, UI |
| ADR | the REQ or RES that raised it |

Downstream views (which tasks serve REQ-001?) come from `check.py --matrix`; nobody
maintains them by hand.

## Status lifecycle

`draft` → `review` (the agent finished; the user is asked) → `approved` (the user said
yes) → `done` (implemented and verified; tasks only) or `superseded`.

Only the user approves. An agent sets `review`, never `approved`. A request approves the single TASK that
does only what it asks: the main session writes `approved` and quotes the request under *Evidence*
(`fk-deliver`).

## Bilingual pairs

- The EN file is canonical. Write or edit it first, then update the VI twin in the same
  turn.
- The VI twin mirrors the EN structure 1:1: the same sections in the same order, and
  the same IDs, code, identifiers, table columns and Mermaid node IDs. Translate the
  prose and the labels.
- Keep technical terms in English when Vietnamese engineers use them as-is (API,
  endpoint, schema, cache, token, deploy). Add Vietnamese in parentheses on first use
  if helpful.
- Use the fixed heading map in [bilingual-glossary.md](bilingual-glossary.md).
- `check.py` flags a missing twin or a stale one (`source_version` < EN `version`).
- `.html` files (UI design, wireframe, style board) are single files with an EN/VI toggle: every
  `data-en` has its `data-vi`.

## Changelog rule

Changes to `draft` docs are free. For any change to a doc that is `review` or later:
1. Bump `version` and set `updated`.
2. Add one line at the top of today's section in `CHANGELOG.md`, and its VI
   equivalent:

```
## 2026-12-08
- REQ-001 v2: split "login" into password and SSO paths. Why: ADR-0003. (analyst)
```

The line holds what changed and why, the doc's new version, and who changed it.

## Writing style

- Lead with the point. Prefer tables and lists over paragraphs.
- Make every requirement and criterion **testable**: a number, a state, or an
  observable behaviour. Words like "fast", "user-friendly" or "secure" are
  placeholders until quantified.
- Write diagrams in Mermaid inside fenced blocks.
- Mark unknowns `TBD(<question>)` and list them under *Open questions*. Leave the gap
  visible rather than inventing an answer.
