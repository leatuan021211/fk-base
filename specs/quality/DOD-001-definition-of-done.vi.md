---
id: DOD-001
type: dod
title: Định nghĩa hoàn thành chung của dự án
status: approved
version: 2
source_version: 2
updated: 2026-12-23
lang: vi
links: [SYS-001]
---

# DOD-001 Định nghĩa hoàn thành chung của dự án

Áp dụng cho mọi TASK, trừ khi mục *Định nghĩa hoàn thành* của task ghi đè một dòng (và nêu lý do).

## Định nghĩa hoàn thành

- [ ] Mọi tiêu chí chấp nhận của REQ liên kết đã được kiểm chứng có bằng chứng (output lệnh, ảnh chụp, tên test)
- [ ] Đã thêm hoặc cập nhật test tự động trong cùng thay đổi; toàn bộ suite pass (gate theo SYS-001 §Quality gates):
  - backend: `cd backend && uv run pytest` (coverage dòng + nhánh ≥ 90%)
  - frontend: `cd frontend && npm run check` (eslint 0 cảnh báo, tsc, vitest coverage ≥ 90%)
  - e2e cho các luồng bị thay đổi: `make e2e` (Playwright + axe, Chromium)
- [ ] Gate tĩnh sạch:
  - backend: `uv run ruff format --check . && uv run ruff check . && uv run mypy`, `pyguard.py .` 0 lỗi, `uv run lint-imports`
  - frontend: `npx depcruise src`, `nextguard.py .` 0 lỗi
  - repo: `secscan.py scan . --fail-on high`, `make check-compose`
- [ ] Build thành công: `cd frontend && npm run build`; image và stack khoẻ: `make smoke` (khi Dockerfile, compose hoặc infra thay đổi)
- [ ] Có sửa kit (`.claude/`): `uv run pytest -m "not slow"` ở gốc repo (chạy đủ `uv run pytest` khi template hoặc generator thay đổi)
- [ ] Một lệnh cho tất cả mục trên trừ e2e và smoke: `make check`
- [ ] Không có TODO/FIXME mới thiếu TASK liên kết
- [ ] Đã cập nhật spec liên quan (TS/DB/FLOW/UI) và `check.py` = 0 lỗi
- [ ] Đã thêm dòng CHANGELOG nếu tài liệu đã duyệt bị thay đổi
- [ ] Đã xem các màn hình thay đổi trong trình duyệt và chúng khớp với thiết kế HTML (`fk-test-ui`)
- [ ] Nằm trong yêu cầu hoặc phê duyệt của người dùng, và đã merge vào `develop` khi CI xanh (ADR-0006); chỉ người dùng merge vào `main`

## Câu hỏi mở

- Các lệnh phụ thuộc bước 1-4 của lộ trình chuyển đổi (`make`, `lint-imports`, `depcruise`, `frontend/`) áp dụng khi các task đó xong; trước đó chạy trực tiếp gate backend.
