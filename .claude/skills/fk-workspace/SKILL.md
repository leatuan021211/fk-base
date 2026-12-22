---
name: fk-workspace
description: Conventions and router for the project's specs/ workspace (requirements, decisions, changelog, change requests, tasks, DoD, evaluation, test cases, security audits, system/tech/DB/flow/UI/wireframe/style design, threat models). Use before creating, editing, linking or checking any document under specs/, when setting up specs/ in a new project, or when deciding which fk-* skill or agent handles a request.
---

# fk-workspace

`specs/` is the project's single source of truth. It holds what to build (requirements),
why (decisions), how (designs), who does what (tasks), and how we know it is done (DoD
and evaluation). Every document is **traceable**: it links upstream to what it serves.

## Locate the scripts

The skill may be installed per project or per user. Run this once per shell:

```bash
FKW="$(for d in .claude/skills/fk-workspace ../.claude/skills/fk-workspace "$HOME/.claude/skills/fk-workspace"; do [ -f "$d/scripts/check.py" ] && echo "$d" && break; done)"
```

## Setup (once per project)

```bash
bash "$FKW/scripts/init.sh" .        # creates ./specs from skeleton/, never overwrites
```

## Rules for every document

Read [references/conventions.md](references/conventions.md) before writing your first
document in a session. It holds the ID scheme, frontmatter, statuses, bilingual pairs
and changelog rule.

In short:
- File name `<ID>-<slug>.md`, with a Vietnamese twin `<ID>-<slug>.vi.md`.
- Frontmatter fields: `id`, `type`, `title`, `status`, `version`, `updated`, `lang`,
  `links`.
- Any change to an `approved` document bumps `version` and adds a line to
  `specs/CHANGELOG.md` (and its `.vi.md`).
- Write the English file first, then translate. The VI file's `source_version` equals
  the EN file's `version`.

## Router: which skill handles which document

| Need | Skill | Folder | Owner agent |
|---|---|---|---|
| Capture or analyse a requirement | `fk-requirements` | `requirements/` | analyst |
| Definition of done, evaluation method | `fk-dod-eval` | `quality/` | analyst |
| Record a decision | `fk-adr` | `decisions/` | strategist / architect |
| Log a change | `fk-changelog` | `CHANGELOG.md` | every agent |
| System architecture | `fk-system-design` | `design/system/` | architect |
| Technical spec for a component or feature | `fk-tech-spec` | `design/tech-specs/` | architect |
| Database design | `fk-db-design` | `design/database/` | architect |
| Action, user or data flow | `fk-flow-design` | `design/flows/` | architect |
| UI design (screens, components, states) | `fk-ui-design` | `design/ui/` | ux-designer |
| Wireframe | `fk-wireframe` | `design/wireframes/` | ux-designer |
| Visual direction options, style board | `fk-design-direction` | `design/style/` | ux-designer |
| Palette, contrast, type scale, tokens | `fk-design-tokens` | `design/style/` | ux-designer |
| Icon, image, illustration, font sources | `fk-assets` | `design/style/` | ux-designer |
| Anti-AI-slop review of a design or UI code | `fk-anti-slop` | — | ux-designer / refactorer |
| Break work into tasks | `fk-task-breakdown` | `tasks/` | planner |
| Research, verify, diagnose | `fk-research`, `fk-verify`, `fk-diagnose` | `research/` | strategist (verify: verifier) |
| Reply contract for every agent | `fk-agent-protocol` | none | all agents |
| Find files or folders, map the repo | `fk-find` | — | any |
| Map an existing codebase (as-is) | `fk-codebase-map` | `design/system/` | architect |
| Codebase structure, layering, conventions | `fk-codebase-design` | `design/system/` + ADR | architect |
| A module's interface, seams | `fk-module-design` | `design/tech-specs/` | architect |
| Improvement audit (read-only) | `fk-improve-audit` | `research/` | architect |
| Execute a refactor; quality guard | `fk-refactor`, `fk-code-guard` | code + docs | refactorer |
| Python backend project (FastAPI, Pydantic, PostgreSQL, Alembic) | `fk-py-scaffold` | code | backend-engineer |
| Python backend feature, migration | `fk-py-feature` | code | backend-engineer |
| Backend errors: one code + message per failure | `fk-py-errors` | code | backend-engineer |
| Backend tests, coverage ≥ 90% | `fk-py-testing` | tests | backend-engineer |
| Next.js frontend project | `fk-next-scaffold` | code | frontend-engineer |
| Screens / flows from UI + WF docs | `fk-next-screen` | code | frontend-engineer |
| Frontend ↔ backend API integration, auth (BFF) | `fk-next-api` | code | frontend-engineer |
| UX: states, forms, a11y, Core Web Vitals | `fk-next-ux` | code | frontend-engineer |
| Frontend security, nextguard | `fk-next-security` | code | frontend-engineer |
| Threat model (STRIDE) | `fk-sec-threat-model` | design/security/TM | security-auditor |
| Security audit, verdict | `fk-sec-audit` | quality/SEC | security-auditor |
| Automated security scan, CI gate | `fk-sec-scan` | code | security-auditor |
| Manual security code review | `fk-sec-review` | code | security-auditor |
| Running-app security tests (headers, authz matrix) | `fk-sec-dast` | code | security-auditor |
| Change to an approved doc; accepted / rejected decisions | `fk-change-request` | change-requests.md | any agent (user decides) |
| Analyse a feature into categorised test cases (TC doc), coverage gaps | `fk-test-design` | quality | qa-engineer |
| API tests (contract, errors, auth, OWASP, races, fuzz) | `fk-test-api` | tests | qa-engineer |
| UI / e2e tests (Playwright, states, a11y, browsers) | `fk-test-ui` | tests | qa-engineer |
| Database tests (migrations, constraints, transactions, concurrency) | `fk-test-db` | tests | qa-engineer |
| Backend quality gates (SOLID, no magic, pyguard) | `fk-py-quality` | code | backend-engineer / refactorer |
| Draw, lint or render a diagram; code → diagram | `fk-diagram` | inside the docs | any |
| Branch, commit, PR and release names; hooks | `fk-git-flow` | git | planner (names), main session (runs git) |

## Default pipeline (new feature)

```
REQ (analyst) ──► clarify gaps (strategist) ──► ADRs for hard choices
     │
     ├──► SYS / TS / DB / FLOW (architect) ─┐
     └──► DS ► UI / WF (ux-designer) ───────┤  run these two branches in parallel
                                            ▼
                         TASKs + board (planner) ──► verify trace (strategist)
```

Each step's output is `approved` by the user before the next step builds on it.

## Check (after every batch of edits)

```bash
python3 "$FKW/scripts/check.py" specs            # errors exit with code 1
python3 "$FKW/scripts/check.py" specs --matrix   # REQ → design → task traceability
```

**Done when** `check.py` reports 0 errors. Read each warning and either fix it or
explain why it stays.
