---
id: TASK-015
type: task
title: "GitHub Actions CI chạy các gate trên mọi pull request"
status: approved
version: 1
updated: 2026-12-09
lang: vi
source_version: 1
links: [SYS-001, DOD-001]
state: done
owner: backend-engineer
estimate: M
depends_on: []
parallel: false
---

# TASK-015 GitHub Actions CI chạy các gate trên mọi pull request

## Tóm tắt
Thêm .github/workflows/ci.yml để các gate hiện chỉ chạy trên máy dev cũng chạy trên GitHub. Kích hoạt: pull_request vào develop, main và release/**; push lên develop và main; tag v*. Job (ubuntu-latest, chạy song song, mỗi job gọi đúng make target có sẵn để CI và local không lệch nhau): conventions (gitflow.py check-branch trên nhánh PR và check-commit trên mọi commit của PR, vì hook local bị bỏ qua nếu chưa chạy make hooks), compose (make check-compose), backend (make check-backend; PostgreSQL qua testcontainers trên Docker của runner), types (make check-types), frontend (make check-frontend), kit (make check-kit), e2e (make e2e, Playwright Chromium). smoke (make smoke) chỉ chạy với PR vào main hoặc release/**, push lên main và tag v*. Bảo mật: permissions contents: read; mọi action bên thứ ba pin theo full commit SHA, ghi version ở comment; concurrency huỷ run cũ cùng ref; không dùng secret; timeout cho từng job; cache uv và npm. Ghi thay đổi SYS-001 (dòng CI và câu hỏi mở 2) thành CR-003. Sau khi merge, người dùng đặt các job thành required status check trong branch protection của develop và main.

## Tệp
- Create: `.github/workflows/ci.yml`
- Modify: `specs/design/system/SYS-001-codebase-structure.md`/`.vi.md` (after CR-003 is accepted), `AGENTS.MD` (CI line), `README.md`/`README.vi.md` (CI badge and note)
- Test: `tests/kit/test_ci_workflow.py` (workflow parses; every job calls a Makefile target that exists; actions pinned by SHA; permissions read-only)

## Định nghĩa hoàn thành
- [x] DOD-001 (mọi dòng áp dụng)
- [x] `tests/kit/test_ci_workflow.py` xanh; fail khi có action không pin và khi job gọi make target không tồn tại
- [x] `actionlint .github/workflows/ci.yml` → 0 lỗi (nếu người dùng cài actionlint) — không áp dụng (chưa cài)
- [x] Một pull request vào develop có mọi job xanh trên GitHub; PR có commit sai quy ước làm job conventions fail
- [x] `make check` → exit 0
- [x] Người dùng quyết định CR-003; chỉ cập nhật SYS-001 khi được chấp nhận

## Bằng chứng (2026-12-09)
- `make check` → exit 0 (backend 113 passed, frontend 95, type khớp, secscan 0 high)
- `tests/kit/test_ci_workflow.py` → 9 passed; các ca đột biến làm luật fail với action không pin (`@v7`), make target không tồn tại, gate của `make check` không có job, thiếu smoke, `permissions: write-all`, `${{ github.head_ref }}` trong script, và job thiếu timeout
- Test `gitflow.py check-range` mới trước khi sửa → 4 failed; sau → `test_git_flow.py` 54 passed
- Clone sạch, HEAD detached, không có `.env`/`node_modules`/`.venv` (như trên runner): conventions (`check-range` trên nhánh này) → ok; `check-compose` 0; `npm ci` 0; `check-types` 0; `check-kit` 0; `check-backend` 0 (testcontainers); `check-frontend` 0
- CR-003 được người dùng chấp nhận và implemented: SYS-001 v4
- actionlint chưa cài (người dùng chọn không cài thêm): ô không áp dụng; luật YAML do test_ci_workflow.py bao phủ
- Người dùng duyệt task trước khi bắt đầu: 2026-12-09
- GitHub Actions run 48276837885 (pull request #2 vào develop, 7ef0f7d): conventions, compose, backend, types, frontend, kit, e2e → success; smoke → skipped đúng thiết kế. Nhánh lỗi commit sai của job conventions chưa chạy trên GitHub; job dùng đúng `gitflow.py check-range` mà `TestCheckRange` cho fail với subject sai
- Người dùng merge PR #2 vào develop: 2026-12-09
