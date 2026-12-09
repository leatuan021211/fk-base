---
id: TASK-004
type: task
title: "Production stack with Nginx TLS and smoke test"
status: approved
version: 1
updated: 2026-12-09
lang: en
links: [SYS-001, ADR-0001, ADR-0002, ADR-0003, ADR-0004]
state: done
owner: backend-engineer
estimate: M
depends_on: [TASK-003]
parallel: false
---

# TASK-004 Production stack with Nginx TLS and smoke test

## Summary
`compose.prod.yaml` adds nginx + certbot, restart policies and limits; only nginx publishes ports (D1 checked by `make check-compose`); `make smoke` builds the images, starts the prod stack with a self-signed certificate and runs `headercheck --prod` on it.

## Files
- Create: `compose.prod.yaml`, `infra/nginx/nginx.conf`, `infra/nginx/conf.d/app.conf`, `infra/nginx/snippets/*.conf`, `infra/scripts/check_compose_ports.py`, `infra/scripts/selfsigned.sh`
- Modify: `Makefile`

## Steps
- [x] Baseline: `make check` (or the backend gates before TASK-001) green
- [x] Implement in small steps; keep the gates green after each
- [x] Verify the task checks below with fresh output
- [x] Update SYS-001 if the result diverges (change request if it changes a decision)

## Definition of done
- [x] DOD-001 (all lines that apply)
- [x] `make check-compose` fails when a planted `ports:` is added to api
- [x] `make smoke` → all services healthy; headercheck 0 high/medium
- [x] HTTP redirects to HTTPS

## Risk / rollback
- Rollback: revert this task's files; earlier tasks keep working.

## Evidence (2026-12-09)
- `check_compose_ports.py` → 0 violations, and 3 with planted ports; `make smoke` → SMOKE PASS (healthy, TLS, BFF, static asset, 301 to HTTPS, D1, headercheck 0 findings).
