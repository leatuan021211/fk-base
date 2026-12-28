# FKSkills

Bộ agent và skill dùng lại được cho Claude Code, vận hành **quy trình dựa trên spec**: yêu cầu → quyết định → thiết kế (hệ thống, tech spec, database, luồng, UI, wireframe) → nhiệm vụ → định nghĩa hoàn thành và phương thức đánh giá. Có lịch sử thay đổi và tài liệu song ngữ (EN/VI).

English: [README.md](README.md)

## Thành phần

```
.claude/
  agents/      strategist · analyst · architect · ux-designer · planner · refactorer · backend-engineer · frontend-engineer · qa-engineer · security-auditor · verifier
  skills/
    fk-deliver          một yêu cầu từ prompt đến merge
    fk-workspace        quy tắc cho specs/, router, check.py · hướng dẫn: changelog, change-request
    fk-agent-protocol   quy tắc và mẫu trả lời chung của mọi agent
    fk-git-flow         nhánh, commit, hook, branch_guard.py, pull request, CI, merge, release
    fk-requirements     REQ với tiêu chí nghiệm thu kiểm được · hướng dẫn: eval (DOD, EVAL)
    fk-adr              ADR: quyết định và ghi lại
    fk-research         RES: thông tin bên ngoài, có trích nguồn
    fk-task-breakdown   TASK: lát cắt dọc, phụ thuộc, board
    fk-architecture     hướng dẫn: system (SYS), tech-spec (TS), database (DB), flow (FLOW)
    fk-ui-design        UI: màn hình, trạng thái, nội dung chữ, thiết kế HTML · hướng dẫn: wireframe (WF)
    fk-visual-design    DS: hướng phong cách · hướng dẫn: tokens, assets, anti-slop
    fk-backend          quy tắc và gate FastAPI · hướng dẫn: scaffold, feature, errors, testing
    fk-frontend         Next.js · hướng dẫn: scaffold, screen, api, ux, security
    fk-test             TC: cần test case nào · hướng dẫn: api, ui, database
    fk-security         SEC: audit và kết luận · hướng dẫn: threat-model (TM), scan, review, dast
    fk-codebase         hướng dẫn: map, audit, structure, module
    fk-refactor         từng bước nhỏ, giữ nguyên hành vi
    fk-code-guard       gate chất lượng cho một diff
    fk-diagnose         vòng lặp tìm nguyên nhân gốc
    fk-verify           có bằng chứng rồi mới kết luận
    fk-diagram          Mermaid: lint, render, sơ đồ phụ thuộc
    fk-find             tìm file và thư mục theo tên gần đúng
AGENTS.md      skill hoặc agent nào nhận yêu cầu nào (được copy vào dự án)
install.sh     script cài đặt
```

## Cài đặt

```bash
./install.sh --user              # cho mọi dự án (~/.claude)
./install.sh ~/code/my-project   # cho một dự án (.claude/ + AGENTS.md)
```

Agent hoặc skill trùng tên đã có sẵn được chuyển vào `.claude/fk-backup/<timestamp>/`, nơi Claude Code không nạp. Agent và skill riêng của bạn không bị đụng tới.

Để cập nhật một dự án, chạy `python3 sync_kit.py ~/code/my-project` từ repo này: lệnh cũng xóa skill đã bị bỏ ở đây và ghi manifest mã băm (`--check` chỉ so sánh). Cả hai cách cài đều thêm hai hook vào `.claude/settings.json` của dự án: một hook để analyst, architect, planner và ux-designer chỉ ghi trong `specs/`, một hook chặn nhánh đặt tên sai, và chặn sửa code hay commit trên `develop` và `main`.

Với Claude trên web và desktop, chạy `python3 build_plugin.py --version 1.0.0` rồi tải `dist/fk-kit.zip` lên làm plugin. File này gồm skill, agent và các hook, lấy thẳng từ repo. Gỡ bản `fk-*` đã tải lên trước đó, nếu không mỗi skill sẽ hiện hai lần.

Khởi động lại Claude Code, rồi trong dự án chạy:

```bash
bash ~/.claude/skills/fk-workspace/scripts/init.sh .   # nếu cài theo dự án thì dùng .claude/skills/...
```

## Sử dụng

Cứ trao đổi với Claude như bình thường. `fk-deliver` đưa yêu cầu qua mọi bước, từ phân tích tới merge vào `develop`, và chỉ hỏi bạn những gì chưa được quyết định. Bạn cũng có thể yêu cầu riêng một bước. Ví dụ:

- "Thêm số điện thoại vào trang hồ sơ, làm trọn gói." → TASK kèm checklist, thiết kế HTML của màn hình, code kèm unit test, kiểm tra clean code và commit, các cổng test, xem trang trong trình duyệt, pull request, CI, merge.
- "release" → nhánh `release/vx.y.z` với mọi thứ trong `develop`, tag phiên bản và pull request vào `main` để bạn merge.
- "Tính năng mới: đăng nhập bằng email + mật khẩu và Google." → analyst viết REQ-001 và hỏi lại các câu hỏi còn mở.
- "REQ-001 đã duyệt, thiết kế đi." → architect (TS, DB, FLOW) và ux-designer (UI kèm thiết kế HTML) chạy song song.
- "Cho 3 phương án phong cách trẻ trung, tập trung, kèm bảng màu và màn hình mẫu." → ux-designer viết DS-001 và bảng phong cách HTML.
- "Thiết kế và chạy test cho REQ-003." → qa-engineer viết TC-003 (case theo loại, truy vết tới AC), tự động hoá các case API, UI, DB, chạy và báo cáo độ phủ, kết quả, bug.
- "Dựng màn hình sản phẩm theo UI-002." → frontend-engineer viết screen brief, sinh và chỉnh màn hình, ghi mọi chỗ lệch thiết kế thành change request để bạn chấp nhận hay từ chối, và qua lint, typecheck, unit, nextguard, build, e2e.
- "Kiểm tra bảo mật tính năng sản phẩm." → security-auditor quét, review, thử app đang chạy và viết báo cáo SEC có kết luận; lỗi trả về cho engineer sửa rồi kiểm lại.
- "Làm TASK-004 (API đơn hàng)." → backend-engineer viết model, migration, service, router và test đến khi ruff, mypy, pyguard và pytest (coverage nhánh ≥90%) đều đạt.
- "Lên task." → planner viết các TASK và bảng nhiệm vụ.
- "TASK-003 xong thật chưa?" → verifier kiểm chứng theo tiêu chí chấp nhận, với bằng chứng mới.

Kiểm tra workspace bất cứ lúc nào:

```bash
python3 <fk-workspace>/scripts/check.py specs --matrix --board
```

`check.py` kiểm tra frontmatter, ID, liên kết, cặp EN/VI (thiếu hoặc bản dịch cũ) và phụ thuộc vòng tròn. Nó còn in ma trận truy vết REQ → thiết kế → task và tạo lại `tasks/board.md`.

## Chạy ứng dụng

Repo cũng chứa ứng dụng mà bộ kit xây: `backend/` (FastAPI), `frontend/` (Next.js BFF),
`infra/` (nginx, file env mẫu, script) và các file compose ở gốc. Thiết kế nằm trong
`specs/design/system/SYS-001-codebase-structure.vi.md`.

```bash
make up        # stack dev: db, migrate, api ở 127.0.0.1:8000, web ở 127.0.0.1:3000
make check     # mọi gate: compose, lint shell/Dockerfile, backend, frontend, kit, secscan
make help      # mỗi gate một target: lint-backend, test-backend-unit, format-frontend, ...
make types     # sinh lại type API của frontend sau khi hợp đồng backend đổi
make smoke     # chạy stack production ở máy với chứng chỉ tự ký
```

CI (GitHub Actions, `.github/workflows/ci.yml`) chạy đúng các target này trên mọi pull request,
kèm kiểm tra quy ước nhánh và commit; smoke chạy khi vào `main`. Đặt các job làm required status
check trong branch protection của `develop` và `main`.

Production chạy trên một server bằng Docker Compose sau nginx. Copy
`infra/env/*.prod.env.example` thành `infra/env/*.prod.env` và `.env.example` thành `.env`,
điền giá trị, rồi chạy `make cert-init` một lần và `make prod-up`.

Backup hằng ngày bằng cron và copy `backups/` ra ngoài host, ví dụ
`0 2 * * * cd /srv/fkskills && make backup COMPOSE_FILES="-f compose.yaml -f compose.prod.yaml"`;
chạy `make backup-verify` mỗi tháng một lần.

## Kiểm thử bộ kit

Các script trong `.claude/skills/*/scripts` có test hộp đen trong `tests/kit/` (gọi qua CLI,
giống cách agent dùng), cùng kiểm tra cấu trúc của mọi skill và agent (frontmatter, tham
chiếu chéo, router, đoạn tìm đường dẫn script).

```bash
uv run pytest -m "not slow"   # ~10 giây: cấu trúc, workspace, change request, scanner, công cụ
uv run pytest                 # + generator: sinh project rồi chạy gate của chính nó (uv, Docker)
```

Chạy sau mỗi lần sửa skill, agent hoặc script.

## Ghi chú thiết kế

- **Hướng dẫn cho agent viết bằng tiếng Anh** để model bám sát hơn. **Tài liệu sinh ra là song ngữ**: bản EN là gốc, bản VI đi kèm; trường `source_version` dùng để phát hiện bản dịch bị cũ.
- **Agent nạp sẵn** `fk-workspace` (quy ước), `fk-agent-protocol` (quy tắc và cách phản hồi chung) và skill chính của mình qua trường `skills:` trong frontmatter; các skill khác chỉ được gọi khi cần qua Skill tool. File của mỗi agent chỉ giữ phần riêng của nó.
- **Sub-agent không hỏi trực tiếp người dùng được**, nên agent nào cũng trả về `STATUS: NEEDS_INPUT` kèm câu hỏi đánh số và đáp án đề xuất. Chỉ người dùng mới duyệt tài liệu; một yêu cầu đồng thời là lời duyệt cho TASK chỉ làm đúng điều được yêu cầu.
