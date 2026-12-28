# FKSkills

Bộ agent và skill dùng lại được cho Claude Code, vận hành **quy trình dựa trên spec**: yêu cầu → quyết định → thiết kế (hệ thống, tech spec, database, luồng, UI, wireframe) → nhiệm vụ → định nghĩa hoàn thành và phương thức đánh giá. Có lịch sử thay đổi và tài liệu song ngữ (EN/VI).

English: [README.md](README.md)

## Thành phần

```
.claude/
  agents/      strategist · analyst · architect · ux-designer · planner · refactorer · backend-engineer · frontend-engineer · qa-engineer · security-auditor · verifier
  skills/
    fk-workspace        quy ước, điều hướng, init.sh, check.py, khung specs/
    fk-deliver          đưa một yêu cầu từ prompt tới merge: phân tích, thiết kế, code, kiểm tra, test, xem UI, push, CI, merge
    fk-requirements     REQ: phân tích yêu cầu + tiêu chí chấp nhận kiểm thử được
    fk-dod-eval         DOD + EVAL: định nghĩa hoàn thành, phương thức đánh giá
    fk-adr              ADR: ra quyết định + ghi lại quyết định
    fk-changelog        tăng version + ghi CHANGELOG
    fk-system-design    SYS: kiến trúc C4 (Mermaid)
    fk-tech-spec        TS: giao diện kết nối, lỗi, bảo mật, triển khai
    fk-db-design        DB: mẫu truy cập, ERD, bảng, index, migration
    fk-flow-design      FLOW: luồng người dùng, sequence, máy trạng thái
    fk-ui-design        UI: màn hình, dữ liệu, hành động, trạng thái, nội dung EN/VI + bản thiết kế HTML của mọi màn hình và trạng thái
    fk-wireframe        WF: wireframe HTML low-fi, có nút chuyển EN/VI
    fk-task-breakdown   TASK: chia lát dọc, phụ thuộc, DoD, bảng nhiệm vụ
    fk-research         RES: nghiên cứu web + GitHub + deep research, có trích nguồn
    fk-verify           cổng kiểm chứng: có bằng chứng rồi mới khẳng định
    fk-agent-protocol   quy tắc và hợp đồng phản hồi chung của mọi agent (STATUS, câu hỏi, không commit)
    fk-diagnose         vòng lặp tìm nguyên nhân gốc
    fk-find             tìm file/thư mục kiểu fuzzy (ff.py), cây thư mục, Spotlight
    fk-diagram          Mermaid: các loại sơ đồ, lint offline, render, sinh sơ đồ phụ thuộc từ code
    fk-codebase-map     bản đồ codebase hiện tại: stack, điểm vào, phụ thuộc, điểm nóng
    fk-codebase-design  cấu trúc, phân tầng + cách cưỡng chế, quy ước, cổng chất lượng
    fk-module-design    module sâu, seam, thiết kế hai lần
    fk-improve-audit    điểm nóng/trùng lặp/coupling + hồ sơ bằng chứng (chỉ đọc)
    fk-refactor         refactor từng bước giữ nguyên hành vi, chiến lược cho thay đổi lớn
    fk-code-guard       cổng chất lượng cho code mới viết hoặc vừa sửa
    fk-design-direction DS: từ khoá phong cách → 2-3 hướng thiết kế + bảng phong cách HTML
    fk-design-tokens    tokens.py: bảng màu OKLCH, vai trò màu sáng/tối, tương phản WCAG, thang chữ
    fk-assets           assets.py: icon (Iconify) kèm giấy phép, sprite, font hỗ trợ tiếng Việt
    fk-anti-slop        checklist kế hoạch + slopscan.py (dấu hiệu "AI slop", P1-P3)
    fk-py-scaffold      template dự án FastAPI + Pydantic + PostgreSQL + Alembic (scaffold.py)
    fk-py-feature       sinh lát tính năng (new_feature.py) + rà soát migration
    fk-py-errors        mỗi lỗi một class, một mã và message EN/VI riêng; problem+json
    fk-py-testing       class Test*, test_should_<x>_when_<y>, fixture, mock, subtest, coverage nhánh ≥90%
    fk-py-quality       SOLID, không magic value, phân lớp; cổng pyguard.py + ruff + mypy
    fk-test-design      phân tích tính năng → test case theo loại (HP/VAL/BV/EDGE/ERR/AUTH/…) → doc TC; boundaries.py, tccheck.py
    fk-test-api         test API: hợp đồng, mã lỗi, OWASP API Top 10, race condition, fuzz bằng Schemathesis
    fk-test-ui          test UI/e2e bằng Playwright: locator, trạng thái, a11y bằng axe, responsive, đa trình duyệt; look.mjs chụp màn hình app đang chạy
    fk-test-db          test DB: migration up/down, ràng buộc, transaction, đồng thời, N+1
    fk-next-scaffold    template Next.js 16: App Router, next-intl EN/VI, API client có kiểu chạy phía server, session BFF, CSP nonce, Vitest + Playwright
    fk-next-screen      wireframe → screen brief → màn hình CRUD (new_screen.py) nối backend; chỗ lệch thành CR
    fk-next-api         kiểu từ OpenAPI, DAL server-only, problem+json → lỗi form, Server Action, xác thực BFF
    fk-next-ux          trạng thái UI, form, a11y (WCAG 2.2 AA), Core Web Vitals, responsive, nội dung EN/VI
    fk-next-security    điểm vào phía server, DAL, bí mật, cookie, CSP, CSRF/XSS/open redirect; nextguard.py
    fk-change-request   sổ yêu cầu thay đổi + quyết định chấp nhận/từ chối (cr.py, EN/VI)
    fk-git-flow         nhánh, commit [TASK-xxx], hook, release (gitflow.py); push, pull request, CI, merge (ship.py)
    fk-sec-audit        quy trình audit bảo mật, mức độ, vòng đời finding, báo cáo SEC + kết luận
    fk-sec-threat-model STRIDE theo phần tử, sơ đồ luồng dữ liệu có ranh giới tin cậy, tài liệu TM
    fk-sec-review       review tay source → sink, checklist OWASP Top 10:2025 × ASVS 5.0, độ tin cậy ≥ 0.8
    fk-sec-scan         secscan.py: secret, luật AST Python, thư viện, semgrep/bandit/gitleaks/trufflehog/osv/trivy; baseline
    fk-sec-dast         headercheck.py trên app đang chạy, ma trận phân quyền, payload thử, Schemathesis, ZAP baseline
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
