---
id: TASK-010
type: task
title: "Kiểm type API bị lệch"
status: approved
version: 1
updated: 2026-12-09
lang: vi
source_version: 1
links: [SYS-001, DOD-001]
state: done
owner: backend-engineer
estimate: S
depends_on: []
parallel: false
---

# TASK-010 Kiểm type API bị lệch

## Tóm tắt
`make check-types` (nằm trong `make check`) fail khi `frontend/src/lib/api/schema.d.ts` khác OpenAPI của backend, dựng offline từ create_app; `make types` sinh lại theo cùng cách (ADR-0003).

## Tệp
- Create: `infra/scripts/api_types.sh`
- Modify: `Makefile`

## Định nghĩa hoàn thành
- [x] DOD-001 (mọi dòng áp dụng)
- [x] `make check-types` → khớp; cài lệch → exit 1 kèm diff
- [x] `make types` sinh lại file giống hệt
- [x] CR-002 đã đưa người dùng quyết
