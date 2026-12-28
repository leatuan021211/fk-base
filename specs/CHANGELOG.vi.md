# Lịch sử thay đổi

Mới nhất ở trên. Mỗi thay đổi trên tài liệu từ trạng thái `review` trở lên = 1 dòng: `- <ID> v<mới>: <thay đổi gì>. Lý do: <lý do/ID>. (<ai>)`

## 2026-12-28
- SYS-001 v7, DOD-001 v3: cập nhật tên các skill đã gộp (câu chữ). Lý do: CR-006, yêu cầu của người dùng. (Claude)
- RES-001 v2: 50 skill còn 22, khác khuyến nghị của v1. Lý do: CR-006. (Claude)

## 2026-12-23
- ADR-0006 v1: đã duyệt (nhánh task merge vào develop qua CI; release vào main bằng tag và pull request). Lý do: CR-005, yêu cầu của người dùng. (user)
- ADR-0005 v2: được thay bằng ADR-0006. Lý do: CR-005. (user)
- SYS-001 v6: AGENTS.md (đổi tên từ AGENTS.MD, tên mà Claude Code không nạp trên Linux); kiểm tên trước khi push; gate ở máy khi GitHub không chạy được CI. Lý do: CR-005. (user)
- DOD-001 v2: màn hình thay đổi phải được xem trong trình duyệt; xong nghĩa là đã merge vào develop khi CI xanh, trong phạm vi yêu cầu của người dùng. Lý do: CR-005. (user)

## 2026-12-09
- SYS-001 v5: mỗi gate một make target và một bước CI (lint, style, type, luật, unit, integration, coverage, build, shellcheck, hadolint, ruff cho kit); Prettier cho frontend; job summary. Lý do: CR-004 (đã chấp nhận). (user)
- TASK-016: đã duyệt. Lý do: người dùng duyệt. (user)
- SYS-001 v4: CI trên GitHub Actions; thêm dòng quy ước, e2e và smoke; đóng câu hỏi mở 2. Lý do: CR-003 (đã chấp nhận). (user)
- TASK-015: đã duyệt. Lý do: người dùng duyệt. (user)
- SYS-001 v3: make types dựng OpenAPI offline; gate make check-types. Lý do: CR-002 (đã chấp nhận). (user)
- TASK-008..012: đã duyệt. Lý do: người dùng duyệt. (user)
- ADR-0005 v1: đã duyệt (quy ước nhánh, commit và release); TASK-007 hoàn thành. Lý do: người dùng duyệt. (user)
- SYS-001 v2, ADR-0004 v2: ngoại lệ B3 cho registry model của Alembic, .importlinter thực tế, network internal chỉ ở prod, image web cho dev, make cert-init. Lý do: CR-001 (đã chấp nhận). (user)
- SYS-001, ADR-0001..0004, DOD-001 v1: đã duyệt (cấu trúc codebase, monorepo, bố cục backend và frontend, container, gate). Lý do: người dùng duyệt. (user)
- Khởi tạo specs/. (fk-workspace)
