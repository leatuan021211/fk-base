# Changelog

Newest first. One line per change to a doc in `review` or later: `- <ID> v<new>: <what>. Why: <reason/ID>. (<who>)`

## 2026-12-28
- SYS-001 v7, DOD-001 v3: names of merged skills updated (wording). Why: CR-006, the user's request. (Claude)
- RES-001 v2: 50 skills become 22, against the advice of v1. Why: CR-006. (Claude)

## 2026-12-23
- ADR-0006 v1: approved (task branches merge into develop through CI; releases go to main by tag and pull request). Why: CR-005, the user's request. (user)
- ADR-0005 v2: superseded by ADR-0006. Why: CR-005. (user)
- SYS-001 v6: AGENTS.md (renamed from AGENTS.MD, which Claude Code does not load on Linux); names checked before a push; local gates when GitHub cannot start CI. Why: CR-005. (user)
- DOD-001 v2: changed screens are seen in a browser; done means merged into develop on green CI, covered by the user's request. Why: CR-005. (user)

## 2026-12-09
- SYS-001 v5: one make target and one CI step per gate (lint, style, types, rules, unit, integration, coverage, build, shellcheck, hadolint, kit ruff); Prettier for the frontend; job summaries. Why: CR-004 (accepted). (user)
- TASK-016: approved. Why: user approval. (user)
- SYS-001 v4: CI on GitHub Actions; conventions, e2e and smoke rows; open question 2 resolved. Why: CR-003 (accepted). (user)
- TASK-015: approved. Why: user approval. (user)
- SYS-001 v3: make types builds the OpenAPI offline; make check-types gate. Why: CR-002 (accepted). (user)
- TASK-008..012: approved. Why: user approval. (user)
- ADR-0005 v1: approved (branch, commit and release conventions); TASK-007 done. Why: user approval. (user)
- SYS-001 v2, ADR-0004 v2: B3 exception for the Alembic model registry, real .importlinter, prod-only internal networks, dev web image, make cert-init. Why: CR-001 (accepted). (user)
- SYS-001, ADR-0001..0004, DOD-001 v1: approved (codebase structure, monorepo, backend and frontend layout, containers, gates). Why: user approval. (user)
- specs/ created. (fk-workspace)
