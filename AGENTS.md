# Agents & spec workflow

Project knowledge lives in `specs/`: requirements, decisions, designs, tasks, definition of done and
history. Every doc is bilingual (`*.md` in EN plus `*.vi.md` in VI) and traceable by ID
(`fk-workspace`).

## How work flows

| The user wants | Start with |
|---|---|
| something built, fixed or changed | `fk-deliver`: analyse → design (screens as HTML) → implement with unit tests → verify → test → look at the UI → push → CI → merge |
| "release" | `fk-git-flow`, *Release*: version tag and pull request to `main` |
| one stage only (a design, a review, an audit, an answer) | that stage's skill or agent |
| an existing codebase improved | `fk-codebase/map` if there is no as-is SYS doc, then `fk-codebase/audit`; the user picks, and `fk-deliver` carries each pick with the refactorer |

- **Approval:** only the user approves. A request approves the work it describes; `fk-deliver` says when
  to stop and ask. A change to an approved doc goes through `fk-workspace/change-request` first.
- **After any batch of spec edits,** `check.py specs` reports 0 errors.

## Agents

Dispatch one for a piece of work of its own; do small steps in the main session. What the prompt must
hold, how to read the reply, and the rules all agents share are in `fk-agent-protocol`.

| Agent | Owns | Delegate when |
|---|---|---|
| `strategist` | clarify, research (`RES`), decisions (`ADR`), diagnose | the request is vague, the answer needs outside facts, there are two or more viable options, or the cause of a failure is unknown |
| `analyst` | requirements (`REQ`), glossary, `DOD`, `EVAL` | a feature, idea or change arrives; acceptance criteria are needed |
| `architect` | `SYS`, `TS`, `DB`, `FLOW`, design `ADR`s | an approved REQ needs a buildable design; a codebase needs mapping or an audit |
| `ux-designer` | `UI` with its HTML design, `WF`, `DS` | a REQ has user-facing parts; the user wants a screen, layout or style designed |
| `planner` | `TASK`s, board, progress | designs need to become work, re-planning, a progress report |
| `backend-engineer` | FastAPI code, migrations, tests | a TASK, bug or request touches the Python backend |
| `frontend-engineer` | Next.js screens, API integration, tests | a TASK, bug or request touches the web app |
| `refactorer` | behaviour-preserving changes, quality review | an approved improvement must be executed, or a diff needs a quality review |
| `qa-engineer` | `TC`, API, UI and DB tests | a feature needs cases or tests; a suite needs a gap review |
| `security-auditor` | `TM`, `SEC`, scans, DAST, retests | a design touches auth, personal data, money, uploads or integrations; before a release; a vulnerability is reported |
| `verifier` | independent evidence, read-only | an acceptance criterion, a gate result or a "done" claim needs checking |

In parallel: architect with ux-designer (pass each one's gaps to the other), and backend with frontend
tasks that share no contract change.

## Conventions (SYS-001)

- **Layout:** backend features in `backend/src/app/features/<feature>/` (generate with
  `fk-backend/feature`); frontend features in `frontend/src/features/<feature>/`, with routes in
  `frontend/src/app/<route>/` (`fk-frontend/screen`). The same feature name is used in both.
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

## Git (ADR-0006)

- `develop` → `feature/TASK-xxx_slug` or `bugfix/TASK-xxx_slug` → pull request into `develop`. Nobody
  commits on `develop` or `main`. Commits: `[TASK-xxx] Imperative summary`.
- A release is `release/vx.y.z` from `main`, the tag `vx.y.z` and a pull request to `main`, which the
  user merges.
- **Branch first:** run `gitflow.py start TASK-xxx` before the first code edit. A hook refuses edits and
  commits on `develop`, `main` or a misnamed branch. A session that began on another branch renames it:
  `git branch -m feature/TASK-xxx_slug`.
- Git hooks check the names again: run `make hooks` once per clone. Commands: `fk-git-flow`.

## Changing the kit itself

After editing anything under `.claude/` (a skill, agent or script), run
`uv run pytest -m "not slow"` from the repo root; run the full `uv run pytest` when a
template or generator changed. Never put `hooks`, `mcpServers` or `permissionMode` in an agent's
frontmatter: a session started outside the repo then refuses to load that agent. All skill names and
descriptions together stay within 8,000 characters (a test holds it): Claude Code drops what does not fit. A changed script gets a test in `tests/kit/` in the same
change.

Before you add a skill, look for one with the same subject and add a guide there:
`<skill>/<topic>/guide.md`, listed in the skill's *Guides* table. In a guide, `<skill-name>` in angle
brackets stands for the skill's folder, because `${CLAUDE_SKILL_DIR}` is only replaced in `SKILL.md`.
In a `SKILL.md`, write only what a script, a template or `--help` does not already say. Call scripts
through `${CLAUDE_SKILL_DIR}`, and set a shell variable in the same code block that uses it: every
Bash call is a new shell. `fk-workspace` is the exception, because agents preload it.
