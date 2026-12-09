---
id: TASK-007
type: task
title: "Quy ước nhánh, commit và release cùng hook enforce"
status: review
version: 1
updated: 2026-12-09
lang: vi
source_version: 1
links: [ADR-0005]
state: review
owner: planner
estimate: M
depends_on: []
parallel: false
---

# TASK-007 Quy ước nhánh, commit và release cùng hook enforce

## Tóm tắt
ADR-0005 được ghi lại và enforce: skill `fk-git-flow` (gitflow.py: init, start, release, finish-release, kiểm tra, hook), mục *Git workflow* trong AGENTS.MD, `make hooks`, test kit.

## Tệp
- Tạo: `.claude/skills/fk-git-flow/SKILL.md`, `.claude/skills/fk-git-flow/scripts/gitflow.py`, `.githooks/*`
- Tạo: `specs/decisions/ADR-0005-branch-commit-release-conventions.md` (+ VI)
- Sửa: `AGENTS.MD`, `Makefile`, `README.md`, `README.vi.md`, agent planner/backend/frontend, router fk-workspace
- Test: `tests/kit/test_git_flow.py`

## Định nghĩa hoàn thành
- [x] `uv run pytest tests/kit/test_git_flow.py` → 44 passed (5 lần liên tiếp)
- [x] `uv run pytest -m "not slow"` xanh; `check.py specs` 0 lỗi
- [ ] Người dùng duyệt ADR-0005
