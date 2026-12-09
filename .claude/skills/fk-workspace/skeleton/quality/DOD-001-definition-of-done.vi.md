---
id: DOD-001
type: dod
title: Định nghĩa hoàn thành chung của dự án
status: draft
version: 1
source_version: 1
updated: {{DATE}}
lang: vi
links: []
---

# DOD-001 Định nghĩa hoàn thành chung của dự án

Áp dụng cho mọi TASK, trừ khi mục *Định nghĩa hoàn thành* của task ghi đè một dòng (và nêu lý do).

## Định nghĩa hoàn thành

- [ ] Mọi tiêu chí chấp nhận của REQ liên kết đã được kiểm chứng có bằng chứng (output lệnh, ảnh chụp, tên test)
- [ ] Đã thêm/cập nhật test tự động; toàn bộ test pass (`<lệnh test>`)
- [ ] Lint + type check sạch (`<lệnh lint>`)
- [ ] Build thành công (`<lệnh build>`)
- [ ] Không có TODO/FIXME mới thiếu TASK liên kết
- [ ] Đã cập nhật spec liên quan (TS/DB/FLOW/UI) và `check.py` = 0 lỗi
- [ ] Đã thêm dòng CHANGELOG nếu tài liệu đã duyệt bị thay đổi
- [ ] Người review: TBD(ai review?)

## Câu hỏi mở

- TBD(điền lệnh thực tế của dự án)
