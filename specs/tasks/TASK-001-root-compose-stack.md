---
id: TASK-001
type: task
title: "Root compose stack, env examples and Makefile"
status: approved
version: 1
updated: 2026-12-09
lang: en
links: [SYS-001, ADR-0001, ADR-0002, ADR-0003, ADR-0004]
state: done
owner: backend-engineer
estimate: S
depends_on: []
parallel: false
---

# TASK-001 Root compose stack, env examples and Makefile

## Summary
`compose.yaml` (db, networks) and `compose.override.yaml` live at the repo root; `backend/docker-compose.yml` is removed; `infra/env/*.example` documents every variable; the `Makefile` gives `up`, `down`, `ps`, `logs`, `check-backend`, `check-compose`, `check`.

## Files
- Create: `compose.yaml`, `compose.override.yaml`, `Makefile`, `infra/env/db.env.example`, `infra/env/api.env.example`
- Delete: `backend/docker-compose.yml`
- Modify: `.gitignore`, backend `.env.example` (DB URL comment)

## Steps
- [x] Baseline: `make check` (or the backend gates before TASK-001) green
- [x] Implement in small steps; keep the gates green after each
- [x] Verify the task checks below with fresh output
- [x] Update SYS-001 if the result diverges (change request if it changes a decision)

## Definition of done
- [x] DOD-001 (all lines that apply)
- [x] `docker compose config -q` passes
- [x] `make up` → db healthy; `make check-backend` green

## Risk / rollback
- Rollback: revert this task's files; earlier tasks keep working.

## Evidence (2026-12-09)
- `docker compose config -q` passes; `make up` → db, api, web healthy; `make check-backend` → 113 passed, coverage 95.32%; `backend/docker-compose.yml` removed (9754d4f).
