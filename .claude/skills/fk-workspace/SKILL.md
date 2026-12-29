---
name: fk-workspace
description: "Rules for docs under specs/, the version and change log, the register of changes to approved scope with the user's yes or no, and the router to every fk skill. Use before editing specs/, when signed-off work changes, or to ask what changed or was refused."
---

# fk-workspace

`specs/` is the project's single source of truth: what to build (requirements), why (decisions), how
(designs), who does what (tasks) and how we know it is done. Every document links **upstream** to what
it serves.

## Scripts

Shell variables do not survive to the next Bash call, so put this in the same call as the command:

```bash
FKW="$(for d in .claude/skills/fk-workspace ../.claude/skills/fk-workspace "$HOME/.claude/skills/fk-workspace" $(find "$HOME/.claude/plugins" -type d -path "*/skills/fk-workspace" 2>/dev/null); do [ -f "$d/scripts/check.py" ] && echo "$d" && break; done)"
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
- An edit to a doc at `review` or later bumps `version` and adds a CHANGELOG line (`fk-workspace/changelog`).
- **Done when** `check.py` reports 0 errors, and each warning is fixed or explained.

## Guides

Read only the guide you need. In a guide, `<fk-workspace>` stands for this folder: `${CLAUDE_SKILL_DIR}`.

| Work | Guide |
|---|---|
| Version bump and `CHANGELOG` line | [changelog/guide.md](changelog/guide.md) |
| A change to something already approved | [change-request/guide.md](change-request/guide.md) |

## Router

| Owner agent | Writes | Skills |
|---|---|---|
| main session | the TASK's evidence, git | `fk-deliver` (request → merge), `fk-git-flow` |
| analyst | `requirements/`, `quality/` (DOD, EVAL), glossary | `fk-requirements` |
| strategist | `decisions/`, `research/` | `fk-adr`, `fk-research`, `fk-diagnose` |
| architect | `design/system/`, `design/tech-specs/`, `design/database/`, `design/flows/`, ADRs, audits in `research/` | `fk-architecture`, `fk-codebase` |
| ux-designer | `design/ui/`, `design/wireframes/`, `design/style/` | `fk-ui-design`, `fk-visual-design` |
| planner | `tasks/` | `fk-task-breakdown` |
| backend-engineer | Python code and tests | `fk-backend` |
| frontend-engineer | Next.js code and tests | `fk-frontend` |
| qa-engineer | `quality/` (TC), tests | `fk-test` |
| security-auditor | `quality/` (SEC), `design/security/` | `fk-security` |
| refactorer | code within the approved scope | `fk-refactor`, `fk-code-guard` |
| verifier | nothing | `fk-verify`, `fk-code-guard` |
| every agent | | `fk-find`, `fk-diagram`, `fk-agent-protocol` |

## Order of work

`fk-deliver` runs a request through these owners, from analysis to merge, and says when to stop for the
user. Each doc is `approved` before the next step builds on it.
