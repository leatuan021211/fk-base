---
id: TASK-016
type: task
title: "CI hiển thị lint, style, unit, integration và e2e thành từng bước riêng"
status: approved
version: 1
updated: 2026-12-09
lang: vi
source_version: 1
links: [SYS-001, DOD-001]
state: doing
owner: backend-engineer
estimate: M
depends_on: [TASK-015]
parallel: false
---

# TASK-016 CI hiển thị lint, style, unit, integration và e2e thành từng bước riêng

## Tóm tắt
Tách mỗi gate thành Makefile target có tên và gọi mỗi target thành một bước CI riêng, để check đỏ nói rõ cái gì hỏng. Backend: lint-backend (ruff check), format-backend (ruff format --check), typecheck-backend (mypy), rules-backend (pyguard, lint-imports), test-backend-unit (tests/unit), test-backend-integration (tests/api, PostgreSQL qua testcontainers); coverage hai phần được gộp và gate 90% branch ở một bước. Frontend: lint-frontend (eslint), format-frontend (Prettier --check, mới), typecheck-frontend (tsc), test-frontend-unit (vitest + coverage 90%), rules-frontend (depcruise, nextguard), build-frontend. Kit: lint-kit (ruff check + format --check trên tests/kit, mới). Infra: lint-infra (shellcheck trên infra/scripts và .githooks, hadolint trên hai Dockerfile, mới; cả hai chạy từ Docker image đã pin nên không cài gì ở máy). e2e giữ nguyên. Các target check-* và make check thành target tổng hợp của các target trên, nên máy và CI vẫn chung một bộ lệnh. Báo cáo test: JUnit XML từ pytest và vitest cùng tóm tắt coverage đưa vào job summary và, khi fail, thành artifact. Template scaffold (fk-py-scaffold, fk-next-scaffold) có cùng target và cấu hình Prettier. Bảng gate SYS-001 cập nhật qua CR-004.

## Tệp
- Modify: `Makefile`, `.github/workflows/ci.yml`, `backend/pyproject.toml` (coverage combine)
- Create: `frontend/.prettierrc.json`, `frontend/.prettierignore`; reformat `frontend/` once (one formatting-only commit)
- Modify: `frontend/package.json` (prettier, format scripts), `.claude/skills/fk-py-scaffold/template/`, `.claude/skills/fk-next-scaffold/template/`
- Modify: `specs/design/system/SYS-001-*` (after CR-004), `AGENTS.MD`, `README*.md`
- Test: `tests/kit/test_ci_workflow.py` (every gate target has a CI step), `tests/kit/test_generators.py` (scaffolds pass the new targets)

## Định nghĩa hoàn thành
- [ ] DOD-001 (mọi dòng áp dụng)
- [ ] Mỗi target mới fail với lỗi cài sẵn (lỗi lint, file chưa format, lỗi type, unit test fail, integration test fail, lỗi shellcheck và hadolint) và pass khi gỡ lỗi
- [ ] Unit và integration chạy riêng, coverage branch gộp vẫn ≥ 90%
- [ ] `make check` → exit 0 và chạy mọi target mới
- [ ] Pull request hiển thị mỗi gate một bước có tên, tất cả xanh; job summary có số test và coverage
- [ ] `uv run pytest` (toàn bộ kit, kể cả generator) xanh
- [ ] Người dùng quyết định CR-004; chỉ cập nhật SYS-001 khi được chấp nhận
