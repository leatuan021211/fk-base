---
id: ADR-0005
type: decision
title: Quy ước nhánh, commit và release
status: superseded
superseded_by: ADR-0006
version: 2
source_version: 2
updated: 2026-12-23
lang: vi
links: [ADR-0001]
---

# ADR-0005 Quy ước nhánh, commit và release

## Quyết định
Người dùng đặt quy trình này ngày 2026-12-09. `fk-git-flow` (`gitflow.py` và các hook của
nó) enforce quy trình.

- **Nhánh.**
  - `main` chỉ chứa code đã release.
  - `develop` là nhánh tích hợp.
  - Mỗi task có nhánh riêng tạo từ `develop`:
    - `feature/TASK-xxx_slug` cho feature;
    - `bugfix/TASK-xxx_slug` cho bug.
  - Nhánh task quay về `develop` qua pull request.
  - Không commit thẳng lên `main` hay `develop`.
- **Release.**
  1. Khi chốt một bản release, tạo `release/vx.y.z` từ `main`.
  2. Cherry-pick các commit đã chốt từ `develop` vào nhánh đó, kèm `-x` để mỗi commit ghi
     nguồn.
  3. Merge nhánh release vào `main` và gắn tag `vx.y.z`.
- **Commit.** Subject có dạng `[TASK-xxx] Tóm tắt dạng mệnh lệnh`, tối đa 100 ký tự. Trên
  nhánh task, mã task phải khớp với nhánh. Commit riêng cho release (tăng version, ghi chú)
  dùng `[RELEASE x.y.z] …`. Thông điệp do git tự tạo (`Merge`, `Revert`, `fixup!`) được giữ
  nguyên.
- **Enforce.**
  - Hook pre-commit chặn commit trên `main` và `develop`, và chặn tên nhánh sai quy ước.
  - Hook commit-msg kiểm subject.
  - Hook nằm trong `.githooks/`; mỗi bản clone chạy `make hooks` một lần.

## Các phương án đã xem xét
| Phương án | Điều kiện bắt buộc | Công sức | Rủi ro | Khả năng đảo ngược | Ghi chú |
|---|---|---|---|---|---|
| A develop + nhánh task + release cherry-pick từ main (người dùng chọn) | ✅ truy vết theo task, release chọn lọc | S | trung bình: commit được cherry-pick có thể phụ thuộc commit bị bỏ lại | dễ | nhánh release được test trước khi merge |
| B Git-flow cổ điển (release tách từ develop) | ⚠️ release mọi thứ đã merge | S | thấp | dễ | không release chọn lọc được |
| C Trunk-based với feature flag | ⚠️ cần hệ thống flag | M | thấp | trung bình | hợp với deploy liên tục |

Điều kiện đảo: chọn C khi deploy trở nên liên tục và team ẩn được phần chưa xong sau flag.

## Hệ quả
- Mọi nhánh, commit và PR truy về một TASK doc, nên board và lịch sử git khớp nhau.
- **`develop` và `main` lệch nhau là có chủ đích.** Cherry-pick tạo hash mới, nên commit ứng
  viên release được liệt kê bằng `git log --cherry-pick` (`gitflow.py release x.y.z`). Lệnh
  này bỏ qua các commit đã release.
- Nhánh release phải qua `make check` và `make smoke` trước khi merge.
- Agent không bao giờ commit. Agent đề xuất tên nhánh và thông điệp `[TASK-xxx]`; phiên chính
  chạy git khi người dùng đồng ý.
- **Pre-mortem: "một bản release thiếu commit mà commit khác phụ thuộc vào".**
  - Giảm thiểu: chọn commit theo thứ tự cũ trước mới sau mà lệnh `release` liệt kê.
  - Chạy đủ gate trên nhánh release.
  - Giữ mỗi nhánh một task để phụ thuộc dễ thấy.
