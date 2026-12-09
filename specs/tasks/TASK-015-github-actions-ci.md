---
id: TASK-015
type: task
title: "GitHub Actions CI runs the gates on every pull request"
status: approved
version: 1
updated: 2026-12-09
lang: en
links: [SYS-001, DOD-001]
state: doing
owner: backend-engineer
estimate: M
depends_on: []
parallel: false
---

# TASK-015 GitHub Actions CI runs the gates on every pull request

## Summary
Add .github/workflows/ci.yml so the gates that today run only on a developer machine also run on GitHub. Triggers: pull_request into develop, main and release/**; push to develop and main; tags v*. Jobs (ubuntu-latest, run in parallel, each calls the existing make target so CI and local runs never drift): conventions (gitflow.py check-branch on the PR head and check-commit on every commit of the PR, because local hooks are skipped by anyone who did not run make hooks), compose (make check-compose), backend (make check-backend; PostgreSQL through testcontainers on the runner's Docker), types (make check-types), frontend (make check-frontend), kit (make check-kit), e2e (make e2e, Playwright Chromium). smoke (make smoke) runs only on pull requests into main or release/**, on push to main and on v* tags. Hardening: permissions contents: read; every third-party action pinned to a full commit SHA with its version in a comment; concurrency cancels superseded runs of the same ref; no secrets used; timeouts per job; uv and npm caches. Logs the change to SYS-001 (CI row and open question 2) as CR-003. After merge the user marks the jobs as required status checks in the branch protection of develop and main.

## Files
- Create: `.github/workflows/ci.yml`
- Modify: `specs/design/system/SYS-001-codebase-structure.md`/`.vi.md` (after CR-003 is accepted), `AGENTS.MD` (CI line), `README.md`/`README.vi.md` (CI badge and note)
- Test: `tests/kit/test_ci_workflow.py` (workflow parses; every job calls a Makefile target that exists; actions pinned by SHA; permissions read-only)

## Definition of done
- [ ] DOD-001 (all lines that apply)
- [ ] `tests/kit/test_ci_workflow.py` green; it fails on an unpinned action and on a job calling a missing make target
- [ ] `actionlint .github/workflows/ci.yml` → 0 findings (if the user installs actionlint)
- [ ] A pull request into develop shows every job green on GitHub; a PR with a bad commit subject fails the conventions job
- [ ] `make check` → exit 0
- [ ] CR-003 decided by the user; SYS-001 updated only if accepted
