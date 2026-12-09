---
id: TASK-011
type: task
title: "Backup và restore database"
status: approved
version: 1
updated: 2026-12-09
lang: vi
source_version: 1
links: [SYS-001, DOD-001]
state: done
owner: backend-engineer
estimate: M
depends_on: []
parallel: false
---

# TASK-011 Backup và restore database

## Tóm tắt
`make backup` ghi pg_dump dạng custom vào `backups/` và xoá bản cũ hơn KEEP_DAYS (14); `make backup-verify` restore bản mới nhất vào database tạm và so số dòng từng bảng với database thật; `make restore FILE=… YES=1` thay nội dung database thật (dừng api và web trong lúc đó). `make smoke` chạy backup + verify trên stack production. Người vận hành copy `backups/` ra ngoài host (ví dụ cron trong README).

## Tệp
- Create: `infra/scripts/db_backup.sh`
- Modify: `Makefile`, `infra/scripts/smoke.sh`, `.gitignore`, `README.md`, `README.vi.md`

## Định nghĩa hoàn thành
- [x] DOD-001 (mọi dòng áp dụng)
- [x] backup → verify ok; thêm một dòng sau backup → verify fail; restore thiếu --yes thì từ chối; restore --yes khôi phục 25 dòng đã xoá; bản dump 340 ngày tuổi bị xoá
- [x] `make smoke` → backup restore được và khớp trên stack prod

## Bằng chứng (2026-12-09)
- Stack dev: backup → verify ok (alembic_version 0, backup_probe 25); thêm một dòng sau backup → verify exit 1; restore thiếu --yes → exit 2; restore --yes → 25 dòng quay lại; dump ngày 2026-01-01 → bị xoá
- `make smoke` → "backup restores into a scratch database and matches", SMOKE PASS
- Người dùng duyệt (sau khi làm, xem TASK-014): 2026-12-09
