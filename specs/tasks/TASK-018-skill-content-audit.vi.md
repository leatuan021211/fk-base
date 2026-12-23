---
id: TASK-018
type: task
title: "Sửa nội dung skill cho khớp với script, template và tài liệu hiện tại"
status: review
version: 1
source_version: 1
updated: 2026-12-23
lang: vi
links: [SYS-001, DOD-001]
state: review
owner: refactorer
estimate: M
depends_on: [TASK-017]
parallel: false
---

# TASK-018 Sửa nội dung skill cho khớp với script, template và tài liệu hiện tại

## Tóm tắt
Đọc nội dung cả 49 skill, sinh project từ mỗi scaffold, chạy các gate, test trình duyệt và fuzz API, rồi đối chiếu các thông tin bên ngoài với tài liệu hiện tại. Sửa từng lỗi trong skill, trong template và trong app sinh ra từ template, thêm test ở chỗ test bắt được lỗi.

## Tệp
- Template backend và `backend/`: `openapi.py`, `responses.py`, `pagination.py`, `db/errors.py`, `errors/common.py`
- Template frontend và `frontend/`: `error.tsx`, `package.json`, các tag của axe
- Template feature và screen; `assets.py`, `tokens.py`
- Skill: next-api, next-ux, next-security, next-scaffold, test-ui, test-api, test-design, py-errors, py-feature, refactor, task-breakdown, code-guard, research, ui-design, workspace, assets
- Test: `tests/kit/test_structure.py`, `test_design_tools.py`, `test_generators.py`

## Định nghĩa hoàn thành
- [x] Nút "Thử lại" phục hồi được trang mà server render lỗi một lần
- [x] Fuzz API không còn 5xx, status hay content type không có trong tài liệu
- [x] Next.js từ bản vá bảo mật tháng 12/2026 trở lên, có test giữ mức tối thiểu
- [x] Mọi flag và tệp reference mà skill nhắc tới đều tồn tại (test)

## Bằng chứng (2026-12-23)
- Thử lại: dùng `reset`, bấm 6 lần vẫn không phục hồi; dùng `retry`, phục hồi ngay khi server hết lỗi
- Schemathesis trên API sinh ra: trước có 7 lỗi, và lỗi 500 với số trang quá lớn và với ký tự NUL; sau chỉ còn `ST202` với NUL, điều schema không diễn tả được
- Backend sinh ra: 174 test, coverage 100%; frontend sinh ra: 121 unit test và 12 test trình duyệt đều qua
- `pytest tests/kit` qua, phần slow chạy với PostgreSQL 16 cục bộ (môi trường này không có Docker)
- `page.route()` lên URL backend bị gọi 0 lần trong app BFF, nên ví dụ mock cũ chưa từng hoạt động
