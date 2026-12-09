---
id: TASK-012
type: task
title: "No credentials in the OpenAPI dump URL"
status: approved
version: 1
updated: 2026-12-09
lang: en
links: [SYS-001, DOD-001]
state: done
owner: backend-engineer
estimate: S
depends_on: [TASK-010]
parallel: false
---

# TASK-012 No credentials in the OpenAPI dump URL

## Summary
The placeholder database URL used to build the OpenAPI document offline (api_types.sh, generator test) carried user:password, which secscan rates HIGH and which failed `make check` after TASK-010. It now has no credentials.

## Files
- Modify: `infra/scripts/api_types.sh`, `tests/kit/test_generators.py`

## Definition of done
- [x] DOD-001 (all lines that apply)
- [x] secscan → 0 high
- [x] `make check` → exit 0

## Evidence (2026-12-09)
- secscan before → HIGH `scripts/api_types.sh:18 secrets/url-password`; after → 0 high; `make check` → exit 0
- User approval (after the work, see TASK-014): 2026-12-09
