---
id: TASK-023
type: task
title: "Ít skill hơn: 50 còn 22"
status: review
version: 1
source_version: 1
updated: 2026-12-28
lang: vi
links: [RES-001, SYS-001, DOD-001]
state: review
owner: refactorer
estimate: M
depends_on: [TASK-022]
parallel: false
---

# TASK-023 Ít skill hơn: 50 còn 22

## Tóm tắt
Người dùng yêu cầu ít skill hơn (CR-006). Các skill cùng chủ đề thành một skill có hướng dẫn con, `<skill>/<topic>/guide.md`, chỉ đọc khi cần. Không bỏ quy tắc, script hay template nào.

## Cái gì chuyển đi đâu
| Skill hiện nay | Gộp từ | Thành hướng dẫn |
|---|---|---|
| `fk-workspace` | `fk-changelog`, `fk-change-request` | `changelog`, `change-request` |
| `fk-requirements` | `fk-dod-eval` | `eval` |
| `fk-ui-design` | `fk-wireframe` | `wireframe` |
| `fk-visual-design` | `fk-design-direction`, `fk-design-tokens`, `fk-assets`, `fk-anti-slop` | trang chính, `tokens`, `assets`, `anti-slop` |
| `fk-architecture` | `fk-system-design`, `fk-tech-spec`, `fk-db-design`, `fk-flow-design` | `system`, `tech-spec`, `database`, `flow` |
| `fk-codebase` | `fk-codebase-map`, `fk-codebase-design`, `fk-module-design`, `fk-improve-audit` | `map`, `structure`, `module`, `audit` |
| `fk-backend` | `fk-py-quality`, `fk-py-scaffold`, `fk-py-feature`, `fk-py-errors`, `fk-py-testing` | trang chính, `scaffold`, `feature`, `errors`, `testing` |
| `fk-frontend` | `fk-next-scaffold`, `fk-next-screen`, `fk-next-api`, `fk-next-ux`, `fk-next-security` | `scaffold`, `screen`, `api`, `ux`, `security` |
| `fk-test` | `fk-test-design`, `fk-test-api`, `fk-test-ui`, `fk-test-db` | trang chính, `api`, `ui`, `database` |
| `fk-security` | `fk-sec-audit`, `fk-sec-threat-model`, `fk-sec-scan`, `fk-sec-review`, `fk-sec-dast` | trang chính, `threat-model`, `scan`, `review`, `dast` |

Không đổi: `fk-deliver`, `fk-agent-protocol`, `fk-git-flow`, `fk-adr`, `fk-research`, `fk-task-breakdown`, `fk-refactor`, `fk-code-guard`, `fk-diagnose`, `fk-verify`, `fk-diagram`, `fk-find`.

## File
- Chuyển: 33 thư mục skill, bằng `git mv`; mọi tham chiếu trong kit, ứng dụng, `Makefile`, test và các spec đang dùng
- Sửa: `install.sh` chuyển bản đã cài của các skill bị gộp vào `fk-backup/`
- Test: `test_structure.py` (hướng dẫn), `test_install.py` (nâng cấp), `trigger/prompts.json`

## Định nghĩa hoàn thành
- [x] 22 skill; mỗi hướng dẫn được skill của nó liệt kê, mọi đường dẫn và biến trong đó đều chạy (test)
- [x] Các generator sinh ra cùng code như trước, trừ tên kit trong comment
- [x] Nâng cấp không để sót skill đã gộp, và không đụng skill của người dùng (test)
- [x] Marker trong các dự án đang có, như `[fk-py-feature]`, vẫn dùng được
- [ ] Các test generator chậm và CI đạt
- [ ] Người dùng duyệt

## Bằng chứng (2026-12-28)
- Tên và mô tả: 6.699 → 4.073 ký tự
- Định tuyến, một lần chạy mù bằng Sonnet: 154/158, so với 157/158 khi có 50 skill. Ba lỗi nằm ở ranh giới hai skill (bảo mật frontend, coverage backend); `fk-security` và `fk-test` nay chỉ sang đúng hướng dẫn
- `scaffold.py`, `new_feature.py`, `new_screen.py`, kit cũ và mới → `diff -r` chỉ khác năm comment
- `uv run pytest -m "not slow"` → exit 0; ruff sạch; `check.py specs` → 0 lỗi
- Chưa chạy: test generator chậm, CI, một lần bàn giao đầy đủ

## Rủi ro / quay lui
- Rủi ro: có người gõ tên skill cũ; bảng trên cho biết tên mới · Quay lui: revert commit
- ADR-0002 và ADR-0003 giữ tên cũ: ADR đã chấp nhận thì không viết lại
