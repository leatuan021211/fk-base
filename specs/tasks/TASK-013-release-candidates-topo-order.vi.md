---
id: TASK-013
type: task
title: "Commit ứng viên release theo thứ tự cha trước con"
status: approved
version: 1
updated: 2026-12-09
lang: vi
source_version: 1
links: [SYS-001, DOD-001]
state: done
owner: refactorer
estimate: S
depends_on: []
parallel: false
---

# TASK-013 Commit ứng viên release theo thứ tự cha trước con

## Tóm tắt
gitflow.py release liệt kê ứng viên với --topo-order, nên commit không bao giờ đứng trước commit mà nó dựa vào, kể cả khi ngày commit bị lệch; chọn theo thứ tự liệt kê là an toàn.

## Tệp
- Modify: `.claude/skills/fk-git-flow/scripts/gitflow.py`
- Test: `tests/kit/test_git_flow.py`

## Định nghĩa hoàn thành
- [x] DOD-001 (mọi dòng áp dụng)
- [x] Test ngày lệch fail trước khi sửa và pass sau khi sửa
- [x] `uv run pytest tests/kit/test_git_flow.py` xanh
