---
id: TASK-014
type: task
title: "Task chỉ hoàn thành khi đã duyệt và có bằng chứng"
status: approved
version: 1
updated: 2026-12-09
lang: vi
source_version: 1
links: [SYS-001, DOD-001]
state: done
owner: planner
estimate: M
depends_on: []
parallel: false
---

# TASK-014 Task chỉ hoàn thành khi đã duyệt và có bằng chứng

## Tóm tắt
check.py báo lỗi khi task có state done mà tài liệu chưa duyệt, còn ô DoD chưa đánh, hoặc không có mục Bằng chứng với ít nhất một dòng; cảnh báo khi việc đã bắt đầu (doing/review) trên task chưa duyệt. gitflow.py start từ chối task chưa có tài liệu hoặc chưa duyệt (khi project có specs/tasks). Planner, fk-task-breakdown và template TASK ghi rõ: chỉ đánh ô DoD khi có bằng chứng, ghi ở mục Bằng chứng. TASK-007..014 được bổ sung mục Bằng chứng.

## Tệp
- Modify: `.claude/skills/fk-workspace/scripts/check.py`, `.claude/skills/fk-git-flow/scripts/gitflow.py`, `.claude/skills/fk-git-flow/SKILL.md`, `.claude/skills/fk-task-breakdown/SKILL.md`, `.claude/skills/fk-task-breakdown/template.md`, `.claude/agents/planner.md`
- Modify: `specs/tasks/TASK-007..014` (Evidence)
- Test: `tests/kit/test_workspace.py`, `tests/kit/test_git_flow.py`

## Định nghĩa hoàn thành
- [x] DOD-001 (mọi dòng áp dụng)
- [x] Test check.py mới fail trước khi sửa và pass sau
- [x] Test gitflow start mới fail trước và pass sau
- [x] `check.py specs` → 0 lỗi với bằng chứng đã bổ sung
- [x] `make check` → exit 0

## Bằng chứng (2026-12-09)
- Test check.py mới (TestTaskCompletion) trước khi sửa → 6 failed, 2 passed; sau → `test_workspace.py` 21 passed
- Test gitflow start mới trước → 2 failed; sau → `test_git_flow.py` 50 passed
- `check.py specs` với luật mới → 7 lỗi (TASK-007..013 thiếu Bằng chứng); sau khi bổ sung → 0 lỗi
- `make check` → exit 0 (backend 113, frontend 95, type khớp, secscan 0 high); `uv run pytest -m "not slow"` → 468 passed, 2 skipped
- Người dùng duyệt task trước khi bắt đầu: 2026-12-09
