---
id: TASK-003
type: task
title: "Frontend từ scaffold, image và luật phụ thuộc"
status: approved
version: 1
updated: 2026-12-09
lang: vi
source_version: 1
links: [SYS-001, ADR-0001, ADR-0002, ADR-0003, ADR-0004]
state: done
owner: frontend-engineer
estimate: M
depends_on: [TASK-002]
parallel: false
---

# TASK-003 Frontend từ scaffold, image và luật phụ thuộc

## Tóm tắt
`frontend/` sinh bằng fk-next-scaffold với `output: "standalone"`; `frontend/Dockerfile` multi-stage, không chạy root; service compose `web` trên network edge+app, gọi `api` nội bộ; luật `.dependency-cruiser.cjs` F1-F3, F5; `make check-frontend` và `make types`.

## Tệp
- Create: `frontend/**` (scaffold), `frontend/Dockerfile`, `frontend/.dockerignore`, `frontend/.dependency-cruiser.cjs`
- Modify: `frontend/next.config.ts`, `frontend/package.json` (depcruise script), `compose.yaml`, `compose.override.yaml`, `Makefile`

## Các bước
- [x] Baseline: `make check` (hoặc gate backend trước TASK-001) xanh
- [x] Làm theo bước nhỏ; giữ gate xanh sau mỗi bước
- [x] Kiểm chứng các mục bên dưới bằng output mới
- [x] Cập nhật SYS-001 nếu kết quả khác thiết kế (change request nếu đổi một quyết định)

## Định nghĩa hoàn thành
- [x] DOD-001 (mọi dòng áp dụng)
- [x] `npm run check`, `npm run build`, `npx depcruise src`, nextguard đều xanh
- [x] `make up` → web khoẻ; trang chủ hiện API status ready qua network nội bộ
- [x] cài một import chéo feature thì depcruise fail

## Rủi ro / rollback
- Rollback: revert các file của task này; các task trước vẫn chạy.

## Bằng chứng (2026-12-09)
- `npm run check` → 88 test pass, coverage ≥ 90%; `npm run build` ok; depcruise 0 vi phạm; nextguard 0 lỗi; web khoẻ với `id -u` = 1000; smoke cho thấy trang chủ báo api sẵn sàng; cài import chéo feature thì `features-independent` fail.
