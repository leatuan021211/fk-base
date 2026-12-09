---
id: TASK-009
type: task
title: "End-to-end tests against the compose stack"
status: approved
version: 1
updated: 2026-12-09
lang: en
links: [SYS-001, DOD-001]
state: done
owner: frontend-engineer
estimate: M
depends_on: []
parallel: false
---

# TASK-009 End-to-end tests against the compose stack

## Summary
`make e2e` rebuilds the dev stack and runs Playwright + axe (Chromium) with E2E_BACKEND=1; a stack spec proves the BFF path to the api and the request id echo. The web proxy now validates an incoming X-Request-ID with the backend's rule and echoes it on the response (SYS-001 §Logging and tracing).

## Files
- Create: `frontend/tests/e2e/stack.spec.ts`, `frontend/src/lib/security/request-id.ts`, `frontend/tests/unit/lib/request-id.test.ts` (same in the fk-next-scaffold template)
- Modify: `frontend/src/proxy.ts` (+ template), `Makefile`

## Definition of done
- [x] DOD-001 (all lines that apply)
- [x] `make e2e` → 6 passed (Chromium)
- [x] `npm run check` → 95 tests passed
- [x] kit Next generator tests green

## Evidence (2026-12-09)
- `make e2e` → 6 passed (Chromium); `npm run check` → 95 tests passed; kit Next generator tests → 6 passed
- Before the fix the web response had no x-request-id (curl showed none)
- User approval (after the work, see TASK-014): 2026-12-09
