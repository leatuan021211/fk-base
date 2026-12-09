---
id: TASK-002
type: task
title: "Image backend, service migrate và luật import"
status: approved
version: 1
updated: 2026-12-09
lang: vi
source_version: 1
links: [SYS-001, ADR-0001, ADR-0002, ADR-0003, ADR-0004]
state: done
owner: backend-engineer
estimate: M
depends_on: [TASK-001]
parallel: false
---

# TASK-002 Image backend, service migrate và luật import

## Tóm tắt
`backend/Dockerfile` multi-stage, không chạy root (uv, bytecode); service compose `migrate` (chạy một lần) và `api` có healthcheck; contract `import-linter` B1-B4 chạy trong `make check-backend` (spike wildcard chứng minh B4 fail khi cài sẵn vi phạm); dòng log backend có `trace_id`.

## Tệp
- Create: `backend/Dockerfile`, `backend/.dockerignore`, `backend/.importlinter`
- Modify: `backend/pyproject.toml` (import-linter dev dep), `backend/src/app/core/logging.py`, `backend/src/app/core/middleware.py`, `compose.yaml`, `Makefile`
- Test: `backend/tests/unit/core/test_core.py` (trace id in logs)

## Các bước
- [x] Baseline: `make check` (hoặc gate backend trước TASK-001) xanh
- [x] Làm theo bước nhỏ; giữ gate xanh sau mỗi bước
- [x] Kiểm chứng các mục bên dưới bằng output mới
- [x] Cập nhật SYS-001 nếu kết quả khác thiết kế (change request nếu đổi một quyết định)

## Định nghĩa hoàn thành
- [x] DOD-001 (mọi dòng áp dụng)
- [x] `docker compose up -d api` → migrate thoát 0, api khoẻ, `GET /health/ready` 200 qua `docker compose exec`
- [x] `uv run lint-imports` qua; cài một import chéo feature thì fail
- [x] container không chạy root (`id -u` ≠ 0)

## Rủi ro / rollback
- Rollback: revert các file của task này; các task trước vẫn chạy.

## Bằng chứng (2026-12-09)
- migrate thoát 0, api khoẻ, `id -u` = 999; `lint-imports` → 4 kept, 0 broken; spike wildcard làm cả bốn contract fail khi cài sẵn vi phạm; dòng log có `trace_id=`.
