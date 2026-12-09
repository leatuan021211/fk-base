---
id: ADR-0001
type: decision
title: Monorepo with one compose stack
status: approved
version: 1
updated: 2026-12-09
lang: en
links: []
---

# ADR-0001 Monorepo with one compose stack

## Decision
Backend (`backend/`), frontend (`frontend/`), infrastructure config (`infra/`) and specs live in
one repository, with `compose.yaml` at the root. The frontend's API types are generated from the
backend's OpenAPI. In one repository a contract change and its UI change land in the same commit,
and one `docker compose up` starts the whole system. The user chose this on 2026-12-09.

## Considered options
| Option | Must-haves | Effort | Risk | Reversibility | Notes |
|---|---|---|---|---|---|
| A Monorepo, root compose (chosen) | ✅ atomic contract changes, one-command stack | S | low | easy: split with `git filter-repo` | one CI with path filters |
| B Two repos (backend, frontend) | ⚠️ contract drift between repos; needs published OpenAPI + versioning | M | med | easy | fits two independent teams |
| C Nx/Turborepo workspace | ✅ | M | med | medium | tooling for JS packages; adds little for one Python + one Next.js app |

Flip condition: choose B when separate teams own the backend and frontend and release on
independent schedules.

## Consequences
- CI must use path filters (`backend/**`, `frontend/**`), so a frontend-only change does not run
  the backend suite. Root changes (compose, infra) run everything.
- The `Makefile` at the root is the single command surface for humans, agents and CI.
- Pre-mortem: "the root becomes a junk drawer". Mitigation: the tree in SYS-001 gives every
  top-level folder a purpose, and new top-level folders need an ADR.
