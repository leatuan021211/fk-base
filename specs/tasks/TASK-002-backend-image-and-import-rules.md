---
id: TASK-002
type: task
title: "Backend image, migrate service and import rules"
status: approved
version: 1
updated: 2026-12-09
lang: en
links: [SYS-001, ADR-0001, ADR-0002, ADR-0003, ADR-0004]
state: done
owner: backend-engineer
estimate: M
depends_on: [TASK-001]
parallel: false
---

# TASK-002 Backend image, migrate service and import rules

## Summary
A multi-stage non-root `backend/Dockerfile` (uv, bytecode); compose services `migrate` (one-shot) and `api` with healthcheck; `import-linter` contracts B1-B4 run in `make check-backend` (wildcard spike proves B4 fails on a planted violation); backend log lines carry `trace_id`.

## Files
- Create: `backend/Dockerfile`, `backend/.dockerignore`, `backend/.importlinter`
- Modify: `backend/pyproject.toml` (import-linter dev dep), `backend/src/app/core/logging.py`, `backend/src/app/core/middleware.py`, `compose.yaml`, `Makefile`
- Test: `backend/tests/unit/core/test_core.py` (trace id in logs)

## Steps
- [x] Baseline: `make check` (or the backend gates before TASK-001) green
- [x] Implement in small steps; keep the gates green after each
- [x] Verify the task checks below with fresh output
- [x] Update SYS-001 if the result diverges (change request if it changes a decision)

## Definition of done
- [x] DOD-001 (all lines that apply)
- [x] `docker compose up -d api` → migrate exits 0, api healthy, `GET /health/ready` 200 via `docker compose exec`
- [x] `uv run lint-imports` passes; a planted cross-feature import fails it
- [x] container runs as non-root (`id -u` ≠ 0)

## Risk / rollback
- Rollback: revert this task's files; earlier tasks keep working.

## Evidence (2026-12-09)
- migrate exits 0, api healthy, `id -u` = 999; `lint-imports` → 4 kept, 0 broken; the wildcard spike broke all four contracts on planted violations; log lines carry `trace_id=`.
