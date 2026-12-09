---
id: TASK-006
type: task
title: "Conventions trong AGENTS.MD và docs khớp bố cục mới"
status: approved
version: 1
updated: 2026-12-09
lang: vi
source_version: 1
links: [SYS-001, ADR-0001, ADR-0002, ADR-0003, ADR-0004]
state: done
owner: planner
estimate: S
depends_on: [TASK-005]
parallel: false
---

# TASK-006 Conventions trong AGENTS.MD và docs khớp bố cục mới

## Tóm tắt
AGENTS.MD có mục *Conventions* lấy từ SYS-001; README EN/VI mô tả các lệnh của stack; `check.py specs` 0 lỗi.

## Tệp
- Modify: `AGENTS.MD`, `README.md`, `README.vi.md`

## Các bước
- [x] Baseline: `make check` (hoặc gate backend trước TASK-001) xanh
- [x] Làm theo bước nhỏ; giữ gate xanh sau mỗi bước
- [x] Kiểm chứng các mục bên dưới bằng output mới
- [x] Cập nhật SYS-001 nếu kết quả khác thiết kế (change request nếu đổi một quyết định)

## Định nghĩa hoàn thành
- [x] DOD-001 (mọi dòng áp dụng)
- [x] `check.py specs` → 0 lỗi
- [x] test cấu trúc kit xanh

## Rủi ro / rollback
- Rollback: revert các file của task này; các task trước vẫn chạy.

## Bằng chứng (2026-12-09)
- AGENTS.MD có *Conventions* và *Git workflow*; README EN/VI có *Chạy ứng dụng*; `check.py specs` → 0 lỗi; test cấu trúc kit xanh.
