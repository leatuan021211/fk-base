---
id: TASK-005
type: task
title: "Template của kit có sẵn file Docker và luật"
status: approved
version: 1
updated: 2026-12-09
lang: vi
source_version: 1
links: [SYS-001, ADR-0001, ADR-0002, ADR-0003, ADR-0004]
state: done
owner: refactorer
estimate: M
depends_on: [TASK-004]
parallel: false
---

# TASK-005 Template của kit có sẵn file Docker và luật

## Tóm tắt
`fk-py-scaffold` có sẵn Dockerfile, .dockerignore, .importlinter và log có trace id; `fk-next-scaffold` có sẵn Dockerfile, .dockerignore, .dependency-cruiser.cjs và output standalone; test của kit kiểm project sinh ra có các file này và qua luật.

## Tệp
- Modify: `.claude/skills/fk-py-scaffold/template/**`, `.claude/skills/fk-next-scaffold/template/**`, both SKILL.md
- Test: `tests/kit/test_generators.py`

## Các bước
- [x] Baseline: `make check` (hoặc gate backend trước TASK-001) xanh
- [x] Làm theo bước nhỏ; giữ gate xanh sau mỗi bước
- [x] Kiểm chứng các mục bên dưới bằng output mới
- [x] Cập nhật SYS-001 nếu kết quả khác thiết kế (change request nếu đổi một quyết định)

## Định nghĩa hoàn thành
- [x] DOD-001 (mọi dòng áp dụng)
- [x] `uv run pytest` (kit, gồm cả slow) xanh
- [x] backend sinh ra: `lint-imports` qua

## Rủi ro / rollback
- Rollback: revert các file của task này; các task trước vẫn chạy.

## Bằng chứng (2026-12-09)
- `uv run pytest` (kit, gồm slow) → 465 passed, 2 skipped; backend sinh ra `lint-imports` → 4 kept; frontend sinh ra qua api:types, lint, typecheck, deps.
