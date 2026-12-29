# FKSkills

Reusable Claude Code agents and skills that run a **spec-driven workflow**: requirements → decisions → design (system, tech spec, database, flows, UI, wireframes) → tasks → definition of done and evaluation, with change history and bilingual (EN/VI) docs.

Tiếng Việt: [README.vi.md](README.vi.md)

## What's inside

```
.claude/
  agents/      strategist · analyst · architect · ux-designer · planner · refactorer · backend-engineer · frontend-engineer · qa-engineer · security-auditor · verifier
  skills/
    fk-deliver          one request from prompt to merge
    fk-workspace        rules for specs/, router, check.py · guides: changelog, change-request
    fk-agent-protocol   the rules and reply contract every agent follows
    fk-git-flow         branches, commits, hooks, branch_guard.py, pull request, CI, merge, release
    fk-requirements     REQ with testable acceptance criteria · guide: eval (DOD, EVAL)
    fk-adr              ADR: decide and record
    fk-research         RES: outside facts, cited
    fk-task-breakdown   TASK: vertical slices, dependencies, board
    fk-architecture     guides: system (SYS), tech-spec (TS), database (DB), flow (FLOW)
    fk-ui-design        UI: screens, states, copy, HTML design · guide: wireframe (WF)
    fk-visual-design    DS: style directions · guides: tokens, assets, anti-slop
    fk-backend          FastAPI rules and gates · guides: scaffold, feature, errors, testing
    fk-frontend         Next.js · guides: scaffold, screen, api, ux, security
    fk-test             TC: which cases · guides: api, ui, database
    fk-security         SEC: audit and verdict · guides: threat-model (TM), scan, review, dast
    fk-codebase         guides: map, audit, structure, module
    fk-refactor         behaviour-preserving steps
    fk-code-guard       quality gate for a diff
    fk-diagnose         root-cause loop
    fk-verify           evidence before claims
    fk-diagram          Mermaid: lint, render, dependency diagrams
    fk-find             fuzzy file and folder finder
AGENTS.md      which skill or agent takes a request (copied into projects)
install.sh     installer
```

## Install

```bash
./install.sh --user              # all projects (~/.claude)
./install.sh ~/code/my-project   # one project (.claude/ + AGENTS.md)
```

An agent or skill that is already there under the same name is moved to `.claude/fk-backup/<timestamp>/`, where Claude Code does not load it. Your own agents and skills are not touched.

To update a project later, run `python3 sync_kit.py ~/code/my-project` from this repo: it also deletes skills removed here and writes a hash manifest (`--check` only compares). Both installers add two hooks to the project's `.claude/settings.json`: one keeps analyst, architect, planner and ux-designer writing under `specs/` only, the other refuses a badly named branch, and code edits or commits on `develop` and `main`.

For Claude on the web and desktop, run `python3 build_plugin.py --version 1.0.0` and upload `dist/fk-kit.zip` as a plugin. It holds the skills, the agents and the hooks, straight from this repo. Remove any older upload of the `fk-*` skills first, or each skill is listed twice.

Restart Claude Code, then in the project:

```bash
bash ~/.claude/skills/fk-workspace/scripts/init.sh .   # or .claude/skills/... for project installs
```

## Use

Talk to Claude normally. `fk-deliver` takes a request through every step, from analysis to the merge into `develop`, and asks you only what is undecided. You can also ask for one stage. For example:

- "Add a phone number to the profile page, end to end." → TASK with its checklist, HTML design of the screen, code with unit tests, clean-code and commit checks, the test gates, a look at the page in a browser, pull request, CI, merge.
- "release" → a `release/vx.y.z` branch with everything in `develop`, the version tag, and a pull request to `main` that you merge.
- "New feature: users log in with email + password and Google." → analyst writes REQ-001 and asks its open questions.
- "REQ-001 approved, design it." → architect (TS, DB, FLOW) and ux-designer (UI with its HTML design) run in parallel.
- "Give me 3 style options, youthful and focused, with palette and sample screen." → ux-designer writes DS-001 and its HTML style board.
- "Design and run the tests for REQ-003." → qa-engineer writes TC-003 (cases by category, traced to ACs), automates the API, UI and DB cases, runs them and reports coverage, results and bugs.
- "Build the product screens from UI-002." → frontend-engineer writes a screen brief, generates and adapts the screens, logs any deviation from the design as a change request for you to accept or reject, and passes lint, typecheck, unit, nextguard, build and e2e.
- "Audit the security of the product feature." → security-auditor scans, reviews, tests the running app and writes a SEC report with a verdict; fixes go back to the engineers and are retested.
- "Implement TASK-004 (orders API)." → backend-engineer builds model, migration, service, router and tests until ruff, mypy, pyguard and pytest (≥90% branch coverage) pass.
- "Plan the tasks." → planner writes the TASKs and the board.
- "Is TASK-003 really done?" → verifier checks it against the acceptance criteria, with fresh evidence.

Check the workspace at any time:

```bash
python3 <fk-workspace>/scripts/check.py specs --matrix --board
```

`check.py` validates the frontmatter, IDs, links, EN/VI twins (missing or stale) and dependency cycles. It also prints a REQ → design → task traceability matrix and regenerates `tasks/board.md`.

## Running the app

The repo also holds the app the kit builds: `backend/` (FastAPI), `frontend/` (Next.js BFF),
`infra/` (nginx, env examples, scripts) and the compose files at the root. The design is in
`specs/design/system/SYS-001-codebase-structure.md`.

```bash
make up        # dev stack: db, migrate, api on 127.0.0.1:8000, web on 127.0.0.1:3000
make check     # every gate: compose, shell/Dockerfile lint, backend, frontend, kit, secscan
make help      # one target per gate: lint-backend, test-backend-unit, format-frontend, ...
make types     # regenerate the frontend API types after a backend contract change
make smoke     # production stack locally with a self-signed certificate
```

CI (GitHub Actions, `.github/workflows/ci.yml`) runs the same targets on every pull request,
plus branch and commit conventions; smoke runs on the way to `main`. Mark the jobs as required
status checks in the branch protection of `develop` and `main`.

Production runs on one server with Docker Compose behind nginx. Copy
`infra/env/*.prod.env.example` to `infra/env/*.prod.env` and `.env.example` to `.env`, fill
them in, then run `make cert-init` once and `make prod-up`.

Back up daily from cron and copy `backups/` off the host, for example
`0 2 * * * cd /srv/fkskills && make backup COMPOSE_FILES="-f compose.yaml -f compose.prod.yaml"`;
run `make backup-verify` once a month.

## Testing the kit

The scripts under `.claude/skills/*/scripts` are covered by black-box tests in `tests/kit/`
(each script runs through its CLI, as agents run it), plus structure checks on every skill
and agent (frontmatter, cross-references, routing, script locators).

```bash
uv run pytest -m "not slow"   # ~10 s: structure, workspace, change requests, scanners, tools
uv run pytest                 # + generators: scaffold projects and run their own gates (uv, Docker)
```

Run it after changing any skill, agent or script.

## Design notes

- **Instructions are in English** (the model follows them more reliably). **Generated docs are bilingual**: EN is canonical, VI is the twin, and `source_version` tracks staleness.
- **Agents preload** `fk-workspace` (conventions), `fk-agent-protocol` (shared rules and reply) and their core skill via the `skills:` frontmatter field, and invoke the others on demand through the Skill tool. An agent's own file holds only what is specific to it.
- **Sub-agents cannot ask the user**, so every agent returns `STATUS: NEEDS_INPUT` with numbered questions and recommended answers. Only the user approves docs; a request approves the one TASK that does only what it asks.
