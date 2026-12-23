---
id: TASK-020
type: task
title: "Một luồng bàn giao từ yêu cầu tới merge"
status: approved
version: 1
source_version: 1
updated: 2026-12-23
lang: vi
links: [SYS-001, DOD-001, ADR-0006]
state: done
owner: refactorer
estimate: L
depends_on: [TASK-019]
parallel: false
---

# TASK-020 Một luồng bàn giao từ yêu cầu tới merge

## Tóm tắt
Người dùng yêu cầu nâng cấp, refactor và làm gọn các skill và sub-agent theo mười bước: phân tích, thiết kế (màn hình bằng HTML), code kèm unit test, kiểm tra quy ước và clean code, chạy unit test, xem UI trong trình duyệt, push, chạy CI trừ khi GitHub hết credit, merge, và release khi được yêu cầu. Bộ kit có bước 1-5 nhưng không có điểm vào chung, không có gì cho bước 7-9, và release bằng cách merge vào `main` ở máy. 11 agent lặp lại cùng các quy tắc trong 11 file.

## Phân tích
| Bước | Trước | Sau |
|---|---|---|
| 1-3 phân tích, thiết kế, code | pipeline viết ở hai nơi (`AGENTS.MD`, `fk-workspace`) | một skill, `fk-deliver` |
| 2 màn hình | tài liệu UI và wireframe xám | thêm `UI-xxx-<slug>.html`: mọi màn hình và trạng thái với token thật, mở bằng trình duyệt; `check.py` cảnh báo khi thiếu |
| 4 kiểm tra nhánh, commit, clean code | chỉ có hook và CI | `gitflow.py verify`, rồi `fk-code-guard` |
| 5 unit test | gate liệt kê ở từng agent và từng skill | DOD-001 nêu một lần |
| 6 UI trong trình duyệt | chỉ có test Playwright viết sẵn | `look.mjs` chụp màn hình app đang chạy; `fk-test-ui` nói khi nào dùng browser use hay computer use |
| 7 push, 8 CI, 9 merge | không có | `ship.py push`, `ci`, `merge` |
| 10 release | merge vào `main` ở máy | tag và pull request vào `main` |
| Sub-agent | 878 dòng, quy tắc chung bị lặp | 439 dòng; quy tắc chung nằm một chỗ, trong `fk-agent-protocol` |
| `AGENTS.MD` | không được nạp trên Linux: Claude Code đọc `AGENTS.md` | đổi tên, 10,0 KB → 6,0 KB |

Không đổi: các skill ngoài luồng này. TASK-019 đã cắt 40% nội dung, TASK-017 đo và không thấy nhầm lẫn khi chọn skill, và số cụm mười từ lặp lại giữa skill, agent và `AGENTS.md` giảm từ 87 xuống 12 với thay đổi này, nên cắt thêm cũng không còn gì để bỏ.

## File
- Tạo: `.claude/skills/fk-deliver/SKILL.md` — mười bước, quy tắc phê duyệt, quy tắc quay lại khi đỏ
- Tạo: `.claude/skills/fk-git-flow/scripts/ship.py` — phần GitHub, chỉ dùng REST API
- Tạo: `.claude/skills/fk-ui-design/template.html`, `.claude/skills/fk-test-ui/scripts/look.mjs`
- Sửa: `gitflow.py` — `verify`, `release --all`, phiên bản kế tiếp; tạo nhánh từ base mới nhất trên remote; bỏ `finish-release`
- Sửa: `check.py` — có thiết kế HTML, đủ màn hình, đủ hai ngôn ngữ
- Sửa: các skill `fk-git-flow`, `fk-ui-design`, `fk-test-ui`, `fk-agent-protocol`, `fk-workspace`, `fk-task-breakdown`, `fk-next-screen`, `fk-wireframe`
- Sửa: 11 agent; `AGENTS.MD` → `AGENTS.md`; `README.md`/`.vi.md`; `install.sh`
- Test: `tests/kit/` — `test_ship.py`, `test_look.py`, `test_git_flow.py`, `test_workspace.py`, `test_structure.py`, `trigger/prompts.json`

## Các bước
- [x] Test đỏ trước cho `verify`, `release --all`, phiên bản kế tiếp và từng lệnh của `ship.py`, với `gh` giả
- [x] `gitflow.py` và `ship.py` cho tới khi test xanh
- [x] `fk-deliver`; thiết kế HTML trong `fk-ui-design`; bước xem trình duyệt trong `fk-test-ui`
- [x] Đưa quy tắc chung của agent vào `fk-agent-protocol`; mỗi agent giữ vai trò, skill, quy tắc riêng và các mục phản hồi
- [x] `AGENTS.md`: vai trò, một luồng, quy ước của repo; không lặp lại điều skill đã nói
- [x] ADR-0006, SYS-001 v6, DOD-001 v2, changelog

## Định nghĩa hoàn thành
- [x] Mỗi bước trong mười bước có một skill hoặc lệnh phụ trách, và `fk-deliver` nêu tên nó (có test)
- [x] Mọi màn hình của tài liệu UI được thiết kế trong một file HTML mở được bằng trình duyệt, `check.py` kiểm tra (có test)
- [x] Phân biệt được CI không chạy vì hết credit với CI bị fail (có test)
- [x] `merge` từ chối khi CI đỏ, đang chạy hoặc không có, và từ chối `main` (có test)
- [x] `release --all` trên lịch sử thật của repo này merge vào `main` không conflict
- [x] Các agent ngắn đi ít nhất một phần ba, và mỗi quy tắc bị bỏ đều có trong một skill mà agent nạp
- [x] `make check-kit` và `check.py specs` đạt
- [x] `gitflow.py verify` đạt, và chỉ `ship.py merge` khi CI xanh mới đưa nhánh này vào `develop`

## Bằng chứng
- Người dùng duyệt: 2026-12-23, chính là yêu cầu ("Upgrade, refactor, simplify all skills, sub-agents", kèm mười bước; sau đó "add to step 2: create design ui using HTML")
- Mười bước có chủ: `test_structure.py` → `TestDeliveryFlow` đạt
- Thiết kế HTML: `test_workspace.py` → `TestHtmlDesign` đạt; template được `look.mjs` mở ở 360, 768 và 1440 px, EN và VI ở nền sáng, VI ở nền tối → 9 ảnh chụp, không báo vấn đề nào; đã xem hai ảnh sau khi sửa lỗi mép phải bị cắt
- Quy tắc CI và merge: `test_ship.py` đạt với `gh` giả. Trên commit thật, `ship.py ci` → "CI passed" (c2407fd) và "CI failed: Branch and commit conventions" (c30f904). Trường hợp hết credit chỉ được mô phỏng: repo này còn credit
- Release: trên bản clone dùng thử, `release --all` → `release/v0.3.0`, tree giống hệt `develop`, merge vào `main` không conflict. Chưa release gì cả
- Agent: 40.938 → 21.775 byte, 878 → 439 dòng. Đã so bản cũ và bản mới theo từng quy tắc; một quy tắc bị mất (hỏi trước khi quét chủ động một môi trường dùng chung) đã được đưa lại vào `fk-sec-audit`
- Gate: `make check-kit` → exit 0 (823 đạt, 2 bỏ qua; ruff sạch; secscan PASS, 6 mức thấp); `check.py specs` → 0 lỗi
- Không chạy ở đây: `lint-shell` (cần Docker; đã chạy trực tiếp `shellcheck` → exit 0) và các test generator chậm (không template nào của generator thay đổi)
- UI của ứng dụng: không thay đổi

## Rủi ro / quay lui
- Rủi ro: một agent mất quy tắc khi cắt gọn · Quay lui: revert pull request; các dự án giữ bản của mình cho tới khi chạy `sync_kit.py`
