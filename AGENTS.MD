# Agents & spec workflow

Project knowledge lives in `specs/`: requirements, decisions, changelog, tasks, DoD and
evaluation, and system, tech, DB, flow, UI and wireframe designs. Every doc is
bilingual (`*.md` in EN plus `*.vi.md` in VI) and traceable by ID. Conventions are in
the `fk-workspace` skill.

## Who does what

| Agent | Owns | Delegate when |
|---|---|---|
| `strategist` | clarify, research (`RES`), decisions (`ADR`), verify, diagnose | the request is vague, the answer needs outside facts, ≥2 viable options, a claim needs checking, or the cause of a failure is unknown |
| `analyst` | requirements (`REQ`), glossary, DoD and evaluation (`DOD`, `EVAL`) | a new feature, idea or change request arrives; acceptance or testing criteria are needed |
| `architect` | `SYS`, `TS`, `DB`, `FLOW`, design `ADR`s | an approved REQ needs a buildable design |
| `ux-designer` | `UI`, `WF` (HTML wireframes), `DS` (visual direction, tokens, style board) | an approved REQ has user-facing parts; the user wants style options, a palette or a restyle |
| `planner` | `TASK`s, board, progress | approved designs need to become work, re-planning, a progress report |
| `backend-engineer` | Python backend code: FastAPI, Pydantic, PostgreSQL, Alembic, tests | an approved TASK/TS/DB needs implementing in the Python backend, or a backend bug/feature request arrives |
| `frontend-engineer` | Next.js frontend: screens from UI/WF, API integration, UX, security, frontend tests | an approved TASK/UI/WF needs building in the web app, or a frontend bug/feature request arrives |
| `qa-engineer` | test cases (`TC`), API/UI/DB test code, test runs, AC evidence | a feature needs test cases or tests, existing tests need a gap review, or finished work needs test evidence |
| `security-auditor` | threat models (`TM`), security audits (`SEC`), scans, security review, DAST, fix retests | a design touches auth, personal data, money, uploads or integrations; before a release; a vulnerability is reported; a fix needs retesting |
| `refactorer` | behaviour-preserving code changes, quality guard | an approved improvement must be executed, or a diff needs a quality review |

## Pipeline for a new feature

1. **analyst** → REQ in `review`. Ask the user its open questions. The user approves.
2. **strategist** if the REQ has unknowns, needs research, or faces a hard choice →
   RES or ADR.
3. **architect** and **ux-designer** in parallel, in the same turn → designs in
   `review`. Pass the architect's *gaps for ux* and the ux-designer's *gaps for
   architect* across to each other. The user approves.
4. **analyst** → EVAL for the REQ (it can run in parallel with step 3). Then
   **qa-engineer** → TC catalogue (categorised cases traced to ACs) in `review`.
5. **planner** → TASKs and board. The user approves.
6. **backend-engineer** implements Python backend TASKs one at a time (code, migration,
   tests, gates: ruff, mypy, pyguard, pytest ≥90% branch coverage). **frontend-engineer**
   then builds the screens from the UI/WF docs against the backend's regenerated types
   (gates: eslint, tsc, vitest ≥90%, nextguard, build, Playwright + axe). Backend and
   frontend TASKs that share no contract change may run in parallel.
7. **qa-engineer** automates and runs the API, UI and DB cases of the TC doc and
   reports the coverage matrix, results and bugs. Bugs go back to the implementer.
7b. **security-auditor** → SEC audit of the feature (scan, review, DAST). Critical and high
   findings go back to the engineers and are retested; accepted risks need the user's
   decision. For features with auth, personal data, money or uploads it also writes a
   threat model (`TM`) at step 3, alongside the architect.
8. After implementation, **strategist** (VERIFY) checks every AC against evidence, then
   the **planner** marks the tasks done.

For visual design, the **ux-designer** writes a DS doc first (2-3 directions in an
HTML style board, checked with `fk-anti-slop`). The user picks one, and the UI and
WF docs then link it.

Skip the steps that don't apply. A small change may need only the REQ, then a TASK.

## Pipeline for improving an existing codebase

1. **architect** with `fk-codebase-map` → as-is SYS doc (once per codebase; refresh it when it is stale).
2. **architect** with `fk-improve-audit` (scoped to an area or to the hotspots) → a RES doc of ranked candidates, each with a proof record. The user picks.
3. For a structural pick, the **architect** runs `fk-module-design` or `fk-codebase-design` and writes an ADR. The user approves.
4. If the work is more than one step, the **planner** writes TASKs, one ownership boundary each.
5. **refactorer** with `fk-refactor` and `fk-code-guard` takes one task at a time: baseline → steps → equivalent results. Use `isolation: worktree` when dispatching if the repo is git and the change is large.
6. **strategist** (VERIFY) checks the evidence; the user approves the commit.

## Handling replies

Every agent reply starts with `STATUS:`.
- `NEEDS_INPUT`: put the numbered questions to the user, with the agent's
  recommendations, then re-dispatch with the answers.
- `DONE`: spot-check the evidence, then show the user what changed and which docs are
  waiting for approval.
- `BLOCKED`: report the blocker; do not work around it silently.

## Change requests

Any change to an **approved** doc (from the user, an agent, review or implementation)
is first logged with `fk-change-request` (`cr.py add`) and put to the user. Only the user
accepts, rejects or defers it (`cr.py decide`). Rejected requests stay in
`specs/change-requests.md` with their reason, and agents check that list before changing
an approved doc. An accepted CR leads to the doc update (`fk-changelog`), then
`cr.py implemented`.

Only the user moves a doc to `approved`. After any batch of spec edits, run
`check.py specs` (see `fk-workspace`). It must report 0 errors.

## Dispatch prompt checklist

Agents start cold. Give each one:
- the goal,
- the relevant IDs and paths,
- the constraints,
- what has already been decided,
- the output you expect.
