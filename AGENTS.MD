# Agents & spec workflow

Project knowledge lives in `specs/`: requirements, decisions, changelog, tasks, DoD and
evaluation, and system, tech, DB, flow, UI and wireframe designs. Every doc is
bilingual (`*.md` in EN plus `*.vi.md` in VI) and traceable by ID. Conventions are in
the `fk-workspace` skill.

## Who does what

| Agent | Owns | Delegate when |
|---|---|---|
| `strategist` | clarify, research (`RES`), decisions (`ADR`), verify, diagnose | the request is vague, the answer needs outside facts, ≥2 viable options, a claim needs checking, or the cause of a failure is unknown |
| `verifier` | read-only check of a claim or finished work against fresh evidence (`fk-verify`) | an AC, a gate result or a "done" claim needs independent evidence and nothing should be edited |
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
8. After implementation, **verifier** (or strategist VERIFY) checks every AC against evidence, then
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
6. **verifier** (or strategist VERIFY) checks the evidence; the user approves the commit.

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

## Conventions (SYS-001)

- **Layout:** backend features in `backend/src/app/features/<feature>/` (generate with
  `fk-py-feature`); frontend features in `frontend/src/features/<feature>/`, with routes in
  `frontend/src/app/<route>/` (`fk-next-screen`). The same feature name is used in both.
  Infra lives in `infra/` (nginx, env examples, scripts); compose files sit at the root.
- **Dependency rules** B1-B5, F1-F5 and D1 in SYS-001, enforced by `pyguard`,
  `lint-imports` (`backend/.importlinter`), `depcruise` (`frontend/.dependency-cruiser.cjs`),
  `nextguard` and `infra/scripts/check_compose_ports.py`. Never add an `ignore_imports`
  line or a dependency-cruiser exception without an ADR or an accepted CR.
- **Canonical examples:** errors `backend/src/app/errors/common.py` and
  `frontend/src/lib/api/call.ts`; config `backend/src/app/core/config.py` and
  `frontend/src/lib/env.ts`; logging and trace id `backend/src/app/core/logging.py`;
  transactions `backend/src/app/db/transaction.py`.
- **Commands** (root `Makefile`):

  | Command | What |
  |---|---|
  | `make up` / `make down` | dev stack (db, migrate, api :8000, web :3000 on 127.0.0.1) |
  | `make check` | every gate except e2e and smoke: compose + D1, shell + Dockerfile lint, backend, frontend, kit, secscan |
  | `make lint-backend`, `make test-backend-unit`, … | one gate each (`make help` lists them); CI runs each as its own step |
  | `make types` | regenerate `frontend/src/lib/api/schema.d.ts` after a backend contract change |
  | `make smoke` | production stack with a self-signed cert: health, TLS, BFF, D1, headers |
  | CI | `.github/workflows/ci.yml` runs these targets on every pull request; add a job when you add a gate |
  | `make prod-up`, `make cert-init` | on the server only |

- The api is never published. The browser talks only to web (BFF); only nginx has ports
  in production.

## Git workflow (ADR-0005)

- **Branches:**
  - every task branches from `develop`: `feature/TASK-xxx_slug`, or `bugfix/TASK-xxx_slug`
    for a bug;
  - the branch goes back to `develop` by pull request;
  - nobody commits on `develop` or `main` directly.
- **Release:** cut `release/vx.y.z` from `main`, cherry-pick the agreed commits
  (`gitflow.py release x.y.z` lists them), pass `make check` and `make smoke`, merge into
  `main` and tag `vx.y.z`.
- **Commits:** `[TASK-xxx] Imperative summary`; release-only commits use `[RELEASE x.y.z] …`.
- **Approve, then branch:** a task branch starts only from an `approved` TASK doc
  (`gitflow.py start` refuses others). A task is `done` only when it is approved, every DoD box
  is ticked and each check is recorded under `## Evidence` (`check.py` errors otherwise).
- **Hooks:** they enforce all of the above. Run `make hooks` once per clone. Use `fk-git-flow`.
- **Agents:** they never commit. They put the branch name and the commit message in their
  `DONE` reply. The main session runs git only with the user's approval.

## Changing the kit itself

After editing anything under `.claude/` (a skill, agent or script), run
`uv run pytest -m "not slow"` from the repo root; run the full `uv run pytest` when a
template or generator changed. Never put `hooks`, `mcpServers` or `permissionMode` in an agent's
frontmatter: a session started outside the repo then refuses to load that agent. A changed script gets a test in `tests/kit/` in the same
change.

In a `SKILL.md`, write only what a script, a template or `--help` does not already say. Call scripts
through `${CLAUDE_SKILL_DIR}`, and set a shell variable in the same code block that uses it: every
Bash call is a new shell. `fk-workspace` is the exception, because agents preload it.

## Dispatch prompt checklist

Agents start cold. Give each one:
- the goal,
- the relevant IDs and paths,
- the constraints,
- what has already been decided,
- the output you expect.
