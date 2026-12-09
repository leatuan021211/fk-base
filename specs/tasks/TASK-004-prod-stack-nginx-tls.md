---
id: TASK-004
type: task
title: "Production stack with Nginx TLS and smoke test"
status: approved
version: 1
updated: 2026-12-09
lang: en
links: [SYS-001, ADR-0001, ADR-0002, ADR-0003, ADR-0004]
state: review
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
- [ ] Baseline: `make check` (or the backend gates before TASK-001) green
- [ ] Implement in small steps; keep the gates green after each
- [ ] Verify the task checks below with fresh output
- [ ] Update SYS-001 if the result diverges (change request if it changes a decision)

## Definition of done
- [ ] DOD-001 (all lines that apply)
- [ ] `make check-compose` fails when a planted `ports:` is added to api
- [ ] `make smoke` → all services healthy; headercheck 0 high/medium
- [ ] HTTP redirects to HTTPS

## Risk / rollback
- Rollback: revert this task's files; earlier tasks keep working.
