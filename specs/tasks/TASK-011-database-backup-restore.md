---
id: TASK-011
type: task
title: "Database backup and restore"
status: approved
version: 1
updated: 2026-12-09
lang: en
links: [SYS-001, DOD-001]
state: done
owner: backend-engineer
estimate: M
depends_on: []
parallel: false
---

# TASK-011 Database backup and restore

## Summary
`make backup` writes a custom-format pg_dump to `backups/` and prunes copies older than KEEP_DAYS (14); `make backup-verify` restores the newest dump into a scratch database and compares every table's row count with the live one; `make restore FILE=… YES=1` replaces the live contents (api and web stopped meanwhile). `make smoke` runs backup + verify on the production stack. The operator copies `backups/` off the host (cron example in the README).

## Files
- Create: `infra/scripts/db_backup.sh`
- Modify: `Makefile`, `infra/scripts/smoke.sh`, `.gitignore`, `README.md`, `README.vi.md`

## Definition of done
- [x] DOD-001 (all lines that apply)
- [x] backup → verify ok; a row added after the backup → verify fails; restore without --yes refuses; restore --yes brings back 25 dropped rows; a 340-day-old dump is pruned
- [x] `make smoke` → backup restores and matches on the prod stack

## Evidence (2026-12-09)
- Dev stack: backup → verify ok (alembic_version 0, backup_probe 25); a row added after the backup → verify exit 1; restore without --yes → exit 2; restore --yes → 25 rows back; a dump dated 2026-01-01 → pruned
- `make smoke` → "backup restores into a scratch database and matches", SMOKE PASS
- User approval (after the work, see TASK-014): 2026-12-09
