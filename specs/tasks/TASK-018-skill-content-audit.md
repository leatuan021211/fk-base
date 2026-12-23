---
id: TASK-018
type: task
title: "Correct what the skills say against scripts, templates and current docs"
status: review
version: 1
updated: 2026-12-23
lang: en
links: [SYS-001, DOD-001]
state: review
owner: refactorer
estimate: M
depends_on: [TASK-017]
parallel: false
---

# TASK-018 Correct what the skills say against scripts, templates and current docs

## Summary
Read all 49 skill bodies, generate a project from each scaffold, run its gates, its browser tests and an API fuzz run, and check the outside facts against current docs. Fix each fault in the skill, in the template and in the app generated from it, and add a test where one can catch it.

## Files
- Backend template and `backend/`: `openapi.py`, `responses.py`, `pagination.py`, `db/errors.py`, `errors/common.py`
- Frontend template and `frontend/`: `error.tsx`, `package.json`, axe tags
- Feature and screen templates; `assets.py`, `tokens.py`
- Skills: next-api, next-ux, next-security, next-scaffold, test-ui, test-api, test-design, py-errors, py-feature, refactor, task-breakdown, code-guard, research, ui-design, workspace, assets
- Test: `tests/kit/test_structure.py`, `test_design_tools.py`, `test_generators.py`

## Definition of done
- [x] The "Try again" button recovers a page whose server render failed once
- [x] The API fuzz run finds no 5xx, undocumented status or undocumented content type
- [x] Next.js is at or above the December 2026 security release, and a test holds the floor
- [x] Every flag and reference file a skill names exists (test)

## Evidence (2026-12-23)
- Retry: with `reset`, 6 clicks and no recovery; with `retry`, recovered as soon as the server did
- Schemathesis on a generated API: 7 failures before, and a 500 on a huge page number and on a NUL character; after, only `ST202` on NUL, which the schema cannot state
- Generated backend: 174 tests, 100% coverage; generated frontend: 121 unit tests and 12 browser tests pass
- `pytest tests/kit` passes, the slow part against a local PostgreSQL 16 (no Docker in this environment)
- `page.route()` on the backend URL was hit 0 times in the BFF app, so the old mock example never worked
