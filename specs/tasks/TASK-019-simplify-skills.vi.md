---
id: TASK-019
type: task
title: "Rút gọn 49 skill, chỉ giữ điều Claude không tự làm"
status: review
version: 1
source_version: 1
updated: 2026-12-23
lang: vi
links: [SYS-001, DOD-001]
state: review
owner: refactorer
estimate: M
depends_on: [TASK-018]
parallel: false
---

# TASK-019 Rút gọn 49 skill, chỉ giữ điều Claude không tự làm

## Tóm tắt
Rút mỗi `SKILL.md` về lệnh, quyết định, bảng và tiêu chí hoàn thành riêng của nó. Bỏ lời khuyên chung chung, đoạn lặp giữa các skill, và quy tắc mà template, linter hoặc `--help` đã nêu. Gọi script qua `${CLAUDE_SKILL_DIR}`. Không để bốn công cụ kiểm tra báo đạt khi chưa kiểm tra gì.

## Tệp
- Sửa: cả 49 `.claude/skills/*/SKILL.md`; `AGENTS.MD` (cách viết skill)
- Sửa: `pyguard.py`, `nextguard.py`, `slopscan.py`, `secscan.py`
- Test: `tests/kit/test_structure.py`, `tests/kit/test_quality_tools.py`

## Định nghĩa hoàn thành
- [x] Nội dung ngắn đi ít nhất một phần ba, và mọi câu "Use when" giữ nguyên
- [x] Mỗi khối lệnh tự chạy được trong một shell mới (test)
- [x] Mọi đường dẫn script trong skill đều tồn tại (test)
- [x] Công cụ kiểm tra không thấy tệp nào thì thoát với mã 2 (test)
- [ ] Đo lại định tuyến bằng một mô hình chỉ thấy tên và mô tả

## Bằng chứng (2026-12-23)
- Kích thước: nội dung 189.863 → 113.724 ký tự (-40%); mô tả 21.716 → 18.734 (-14%)
- Trước đây 8 skill có khối lệnh dùng biến đường dẫn đặt ở khối khác. Mỗi lần gọi Bash là một shell mới, không có biến đó, nên các lệnh ấy lỗi. 20 skill lặp lại cùng một vòng lặp tìm thư mục. Test mới báo lỗi với bản cũ của `fk-py-feature`, `fk-sec-scan` và `fk-test-design`
- Đã thấy `${CLAUDE_SKILL_DIR}` được thay bằng thư mục thật trong một skill đã nạp
- 35 lệnh trong tài liệu chạy đúng như viết; các lần lỗi là do thư mục thử thiếu `src/` hoặc `app.css`, một tìm kiếm không có kết quả, và tên nhánh sai quy ước
- Trước đây `slopscan.py nope/`, `pyguard.py`, `nextguard.py` và `secscan.py scan nope` báo 0 lỗi và thoát với mã 0
- Định tuyến: chỉ so một phép xếp hạng theo từ trùng nhau, kết quả gần như ngang nhau. Chưa chạy phép đo bằng mô hình
