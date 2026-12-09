---
id: ADR-0004
type: decision
title: "Containers: multi-stage images, compose base/override/prod, Nginx TLS"
status: approved
version: 2
updated: 2026-12-09
lang: en
links: []
---

# ADR-0004 Containers: multi-stage images, compose base/override/prod, Nginx TLS

## Decision
The system runs on **one VM with Docker Compose**, with **Nginx** for TLS. The user chose both on
2026-12-09.

**Images.** Multi-stage, non-root and pinned:
- **api**: a builder stage copies `uv` from `ghcr.io/astral-sh/uv:<pinned>`, then runs
  `uv sync --frozen --no-dev --no-install-project` (dependency layer) followed by the project
  install, with `UV_COMPILE_BYTECODE=1` and `UV_LINK_MODE=copy`. The runtime stage is
  `python:3.12-slim` with the `.venv` and `src`. It runs as user `app` with
  `uvicorn app.main:create_app --factory --host 0.0.0.0 --port 8000 --proxy-headers`.
- **web**: `node:24-alpine` with three stages: deps (`npm ci`) → build (`next build` with
  `output: "standalone"`) → runner. The runner copies `.next/standalone`, `.next/static` and
  `public/`, sets `HOSTNAME=0.0.0.0`, and runs `node server.js` as user `node`, so SIGTERM
  reaches the server.

**Compose files.**
- `compose.yaml`: services, networks and healthchecks; no host ports.
- `compose.override.yaml`: dev only, merged automatically. It publishes ports on 127.0.0.1 and
  bind-mounts source with reload.
- `compose.prod.yaml`: nginx and certbot, `restart: unless-stopped`, resource limits, and
  `env_file` from `infra/env/*.prod.env`.

**Networks and start order.**
- Networks: `edge` (nginx, web), `app` (web, api; internal), `data` (api, migrate, db; internal).
- `migrate` is a one-shot service using the api image. api starts only after
  `service_completed_successfully`.

**TLS.** certbot uses the webroot method and runs `renew` every 12 h; nginx reloads every 6 h to
pick up new certificates. The first issuance is a manual runbook step (below).

## Considered options
| Option | Must-haves | Effort | Risk | Reversibility | Notes |
|---|---|---|---|---|---|
| A Nginx + certbot (chosen by the user) | ✅ | M | low | easy | widely known; certificates managed by certbot |
| B Caddy | ✅ automatic TLS, short config | S | low | easy | recommended earlier; not chosen |
| C Single compose file with profiles | ⚠️ dev and prod differences blur | S | med | easy | |
| D Kubernetes | ❌ for one VM | L | med | medium | |

Flip condition: move to a managed platform or Kubernetes (the same images) when an availability
NFR needs more than one host or zero-downtime deploys.

## Consequences
- Nobody runs migrations by hand in prod. A failed migration stops api from starting, which is
  visible in `docker compose ps`.
- Dev and prod use the same images and differ only in override files, so `make smoke` tests what
  ships.
- **First certificate:** `DOMAIN=… ACME_EMAIL=… make cert-init` (`infra/scripts/cert-init.sh`)
  places a one-day self-signed placeholder so nginx can start, lets certbot replace it through
  the webroot challenge, then reloads nginx. It replaced the HTTP-only server block step
  (CR-001).
- **Networks:** `app` and `data` are `internal: true` in `compose.prod.yaml` only, because dev
  publishes ports on 127.0.0.1 (CR-001). `make check-compose` checks this together with D1.
- Pre-mortem: "a secret was committed in an env file". Mitigation: `.gitignore` covers `.env.*`
  except `*.example`, and `secscan` runs in CI.
- Pre-mortem: "the DB port was published in prod". Mitigation: rule D1 checks the merged config.
