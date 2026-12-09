---
id: TASK-008
type: task
title: "Slug nhánh được cắt theo ranh giới từ"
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

# TASK-008 Slug nhánh được cắt theo ranh giới từ

## Tóm tắt
slugify của gitflow.py cắt tiêu đề dài sau từ trọn vẹn cuối cùng trong 40 ký tự thay vì cắt giữa từ (đã gặp: feature/TASK-004_…-tls-and-smok).

## Tệp
- Modify: `.claude/skills/fk-git-flow/scripts/gitflow.py`
- Test: `tests/kit/test_git_flow.py`

## Định nghĩa hoàn thành
- [x] DOD-001 (mọi dòng áp dụng)
- [x] Tiêu đề 60 ký tự cho slug kết thúc bằng một từ trọn vẹn
- [x] `uv run pytest tests/kit/test_git_flow.py` xanh

## Bằng chứng (2026-12-09)
- Test ranh giới từ trước khi sửa → fail `'feature/TASK...-tls-and-smok' == 'feature/TASK...nginx-tls-and'`; sau khi sửa → pass
- `uv run pytest -m "not slow"` → 456 passed, 2 skipped
- Người dùng duyệt (sau khi làm, xem TASK-014): 2026-12-09
