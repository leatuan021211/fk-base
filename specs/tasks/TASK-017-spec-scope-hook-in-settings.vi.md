---
id: TASK-017
type: task
title: "Chuyển hook spec-scope từ agent sang settings của dự án"
status: review
version: 1
updated: 2026-12-22
lang: vi
source_version: 1
links: [SYS-001, DOD-001]
state: review
owner: refactorer
estimate: S
depends_on: []
parallel: false
---

# TASK-017 Chuyển hook spec-scope từ agent sang settings của dự án

## Tóm tắt
Agent có `hooks` trong frontmatter bị từ chối khi phiên khởi động ngoài repo của nó, nên analyst, architect, planner và ux-designer biến mất trong phiên cloud nhiều repo. Chuyển hook sang `.claude/settings.json`, lọc theo `agent_type`, và kiểm thử để không agent nào có `hooks`, `mcpServers` hay `permissionMode`. Thay bộ prompt mẫu bằng bộ đã đo. Bỏ việc gộp skill và tách nội dung: đo định tuyến không thấy nhầm lẫn giữa các nhóm, và mọi skill đều trong giới hạn 500 dòng và 5.000 token.

## Tệp
- Sửa: `spec_scope.py`, `sync_kit.py`, `install.sh`, bốn agent, `AGENTS.MD`, `README.md`/`.vi.md`
- Tạo: `.claude/settings.json`, `tests/kit/test_spec_scope.py`
- Test: `tests/kit/test_structure.py`, `tests/kit/trigger/prompts.json`

## Định nghĩa hoàn thành
- [x] Không frontmatter agent nào có `hooks`, `mcpServers` hay `permissionMode` (có test)
- [x] Hook chỉ chặn bốn agent này khi ghi ngoài `specs/` (có test)
- [x] Bốn agent tải lại được trong phiên cloud nhiều repo mới

## Bằng chứng (2026-12-22)
- Nguyên nhân: Claude Code 2.1.355 báo "this session takes agents with hooks, MCP servers or a wider permission mode only from its launch folders"
- `pytest tests/kit -m "not slow"` đạt
- Định tuyến chỉ theo tên và mô tả, mô tả cũ so với mới, mỗi bên hai lượt: 120 ca rõ ràng (108 từ bộ này, 12 cho skill của Learning) đạt 120/120 ở mọi lượt; 48 prompt ngắn mơ hồ đạt 47 và 47 (cũ), 48 và 47 (mới). Đây là phép đo thay thế, không phải gọi skill thật; đáp án của bộ rõ ràng nằm trên đĩa nên chỉ bộ khó là mù
- 2026-12-23: một phiên cloud nhiều repo trên bản đã merge liệt kê analyst, architect, planner và ux-designer trong danh sách agent
