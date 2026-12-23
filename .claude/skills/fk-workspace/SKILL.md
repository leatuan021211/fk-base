---
name: fk-workspace
description: Conventions and router for the project's specs/ workspace (requirements, decisions, changelog, change requests, tasks, DoD, evaluation, test cases, security audits, system/tech/DB/flow/UI/wireframe/style design, threat models). Use before creating, editing, linking or checking any document under specs/, when setting up specs/ in a new project, or when deciding which fk-* skill or agent handles a request.
---

# fk-workspace

`specs/` is the project's single source of truth: what to build (requirements), why (decisions), how
(designs), who does what (tasks) and how we know it is done. Every document links **upstream** to what
it serves.

## Scripts

Shell variables do not survive to the next Bash call, so put this in the same call as the command:

```bash
FKW="$(for d in .claude/skills/fk-workspace ../.claude/skills/fk-workspace "$HOME/.claude/skills/fk-workspace"; do [ -f "$d/scripts/check.py" ] && echo "$d" && break; done)"
bash "$FKW/scripts/init.sh" .                    # new project: creates ./specs, never overwrites
python3 "$FKW/scripts/check.py" specs            # after every batch of edits; errors exit with code 1
python3 "$FKW/scripts/check.py" specs --matrix   # REQ → design → task traceability
python3 "$FKW/scripts/check.py" specs --board    # regenerate tasks/board.md
```

## Rules for every document

Read [references/conventions.md](references/conventions.md) before your first document in a session: ID
scheme, frontmatter, statuses, twins, changelog.
- File `<ID>-<slug>.md` with a Vietnamese twin `<ID>-<slug>.vi.md`. Write EN first; the twin's
  `source_version` equals the EN `version`.
- Only the user approves; an agent finishes at `review`. The request itself approves a TASK that does
  only what was asked: the main session then writes `approved` and quotes it under *Evidence*.
- An edit to a doc at `review` or later bumps `version` and adds a CHANGELOG line (`fk-changelog`).
- **Done when** `check.py` reports 0 errors, and each warning is fixed or explained.

## Router

| Owner agent | Writes | Skills |
|---|---|---|
| main session | the TASK's evidence, git | `fk-deliver` (request → merge), `fk-git-flow` |
| analyst | `requirements/`, `quality/` (DOD, EVAL), glossary | `fk-requirements`, `fk-dod-eval` |
| strategist | `decisions/`, `research/` | `fk-adr`, `fk-research`, `fk-diagnose` |
| architect | `design/system/`, `design/tech-specs/`, `design/database/`, `design/flows/`, ADRs, audits in `research/` | `fk-system-design`, `fk-tech-spec`, `fk-db-design`, `fk-flow-design`, `fk-codebase-map` (as-is), `fk-codebase-design` (layering, conventions), `fk-module-design` (one interface), `fk-improve-audit` (read-only) |
| ux-designer | `design/ui/`, `design/wireframes/`, `design/style/` | `fk-ui-design` (doc + HTML design), `fk-wireframe`, `fk-design-direction`, `fk-design-tokens`, `fk-assets`, `fk-anti-slop` |
| planner | `tasks/` | `fk-task-breakdown` |
| backend-engineer | Python code and tests | `fk-py-scaffold`, `fk-py-feature`, `fk-py-errors`, `fk-py-testing`, `fk-py-quality` |
| frontend-engineer | Next.js code and tests | `fk-next-scaffold`, `fk-next-screen`, `fk-next-api`, `fk-next-ux`, `fk-next-security` |
| qa-engineer | `quality/` (TC), tests | `fk-test-design` first, then `fk-test-api`, `fk-test-ui`, `fk-test-db` |
| security-auditor | `quality/` (SEC), `design/security/` | `fk-sec-audit` (start here), `fk-sec-threat-model`, `fk-sec-scan`, `fk-sec-review`, `fk-sec-dast` |
| refactorer | code within the approved scope | `fk-refactor`, `fk-code-guard` |
| verifier | nothing | `fk-verify` |
| every agent | | `fk-find`, `fk-diagram`, `fk-changelog`, `fk-change-request` (the user decides), `fk-agent-protocol` |

## Order of work

`fk-deliver` runs a request through these owners, from analysis to merge, and says when to stop for the
user. Each doc is `approved` before the next step builds on it.
