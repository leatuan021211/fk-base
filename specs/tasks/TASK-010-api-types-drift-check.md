---
id: TASK-010
type: task
title: "API types drift check"
status: approved
version: 1
updated: 2026-12-09
lang: en
links: [SYS-001, DOD-001]
state: done
owner: backend-engineer
estimate: S
depends_on: []
parallel: false
---

# TASK-010 API types drift check

## Summary
`make check-types` (in `make check`) fails when `frontend/src/lib/api/schema.d.ts` differs from the backend's OpenAPI, built offline from create_app; `make types` regenerates it the same way (ADR-0003).

## Files
- Create: `infra/scripts/api_types.sh`
- Modify: `Makefile`

## Definition of done
- [x] DOD-001 (all lines that apply)
- [x] `make check-types` → in sync; a planted drift → exit 1 with a diff
- [x] `make types` regenerates an identical file
- [x] CR-002 put to the user

## Evidence (2026-12-09)
- `make check-types` → in sync; a planted `// drift` line → exit 1 with a diff; `make types` → no change to the committed file
- CR-002 accepted and implemented (SYS-001 v3)
- User approval (after the work, see TASK-014): 2026-12-09
