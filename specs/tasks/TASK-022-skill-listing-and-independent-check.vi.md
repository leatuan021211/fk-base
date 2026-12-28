---
id: TASK-022
type: task
title: "Danh sách skill ngắn, kiểm tra độc lập, plugin đóng gói từ repo"
status: review
version: 1
source_version: 1
updated: 2026-12-28
lang: vi
links: [RES-001, SYS-001, DOD-001, ADR-0006]
state: review
owner: refactorer
estimate: M
depends_on: [TASK-020]
parallel: false
---

# TASK-022 Danh sách skill ngắn, kiểm tra độc lập, plugin đóng gói từ repo

## Tóm tắt
RES-001 tìm ra năm lỗi của bộ kit: mô tả vượt hạn mức danh sách của Claude Code, `fk-deliver` không có kiểm tra độc lập, câu trả lời gửi tới agent mới, lệnh dò script hỏng khi cài bằng plugin, và plugin đã tải lên cũ hơn repo. Task này sửa cả năm. Task cũng thêm một hook cho tên nhánh, điều người dùng báo là AI luôn quên. Không gộp skill nào, không bỏ agent nào.

## File
- Sửa: `description` của cả 50 `.claude/skills/*/SKILL.md`
- Sửa: skill `fk-deliver`, `fk-agent-protocol`, `fk-workspace`; agent `verifier`; `spec_scope.py`
- Tạo: `branch_guard.py` và test; `spec_scope.py --install` thêm cả hai hook
- Đổi tên: thư mục route động trong template của `fk-next-screen`; `new_screen.py` đổi lại khi sinh
- Tạo: `build_plugin.py`, `tests/kit/test_build_plugin.py`
- Test: `test_structure.py`, `test_spec_scope.py`

## Định nghĩa hoàn thành
- [x] Tên và mô tả cộng lại không quá 8.000 ký tự (test)
- [x] Định tuyến trên 158 prompt không kém trước
- [x] `fk-deliver` gọi `verifier`, agent này trả hai kết luận và không sửa được file (test)
- [x] Plugin đã đóng gói tìm thấy `check.py`, và hook của nó chặn các agent chỉ viết spec (test)
- [x] `new_screen.py` sinh ra đúng các file như trước
- [x] Trong một clone mới, nhánh đặt tên sai, và việc sửa code hay commit trên `develop`, đều bị chặn (test)
- [ ] Các test generator chậm và CI đạt
- [ ] Plugin nạp được trong Claude sau khi tải lên
- [ ] Người dùng duyệt

## Bằng chứng (2026-12-28)
- Định tuyến: mỗi danh sách một lần chạy mù bằng Sonnet → 157/158 với cả mô tả cũ lẫn mới
- `uv run pytest -m "not slow"` → exit 0; `ruff check` và `ruff format --check` sạch; `check.py specs` → 0 lỗi
- `new_screen.py order_item`, kit cũ và mới trên bản sao của `frontend/` → `diff -r` rỗng
- Chưa chạy: test generator chậm, CI, `make lint-shell`, một lần bàn giao có bước verifier mới
- Tên nhánh: clone mới không có `core.hooksPath` nên không gì kiểm tra; `test_branch_guard.py` → 26 đạt, trên clone không cài git hook
- UI của ứng dụng: không thay đổi

## Rủi ro / quay lui
- Rủi ro: verifier thêm một lần chạy Opus mỗi TASK; task nhỏ và an toàn được bỏ qua · Quay lui: revert commit
