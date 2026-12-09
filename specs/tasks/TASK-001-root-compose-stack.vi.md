---
id: TASK-001
type: task
title: "Stack compose ở gốc, file env mẫu và Makefile"
status: approved
version: 1
updated: 2026-12-09
lang: vi
source_version: 1
links: [SYS-001, ADR-0001, ADR-0002, ADR-0003, ADR-0004]
state: done
owner: backend-engineer
estimate: S
depends_on: []
parallel: false
---

# TASK-001 Stack compose ở gốc, file env mẫu và Makefile

## Tóm tắt
`compose.yaml` (db, network) và `compose.override.yaml` nằm ở gốc repo; bỏ `backend/docker-compose.yml`; `infra/env/*.example` ghi mọi biến; `Makefile` có `up`, `down`, `ps`, `logs`, `check-backend`, `check-compose`, `check`.

## Tệp
- Create: `compose.yaml`, `compose.override.yaml`, `Makefile`, `infra/env/db.env.example`, `infra/env/api.env.example`
- Delete: `backend/docker-compose.yml`
- Modify: `.gitignore`, backend `.env.example` (DB URL comment)

## Các bước
- [x] Baseline: `make check` (hoặc gate backend trước TASK-001) xanh
- [x] Làm theo bước nhỏ; giữ gate xanh sau mỗi bước
- [x] Kiểm chứng các mục bên dưới bằng output mới
- [x] Cập nhật SYS-001 nếu kết quả khác thiết kế (change request nếu đổi một quyết định)

## Định nghĩa hoàn thành
- [x] DOD-001 (mọi dòng áp dụng)
- [x] `docker compose config -q` chạy qua
- [x] `make up` → db khoẻ; `make check-backend` xanh

## Rủi ro / rollback
- Rollback: revert các file của task này; các task trước vẫn chạy.

## Bằng chứng (2026-12-09)
- `docker compose config -q` qua; `make up` → db, api, web khoẻ; `make check-backend` → 113 passed, coverage 95.32%; đã bỏ `backend/docker-compose.yml` (9754d4f).
