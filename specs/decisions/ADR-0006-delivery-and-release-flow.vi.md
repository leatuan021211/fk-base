---
id: ADR-0006
type: decision
title: Nhánh task merge vào develop qua CI, release vào main bằng tag và pull request
status: approved
version: 1
source_version: 1
updated: 2026-12-23
lang: vi
links: [ADR-0001, ADR-0005]
---

# ADR-0006 Nhánh task merge vào develop qua CI, release vào main bằng tag và pull request

## Quyết định
Người dùng đặt quy trình này ngày 2026-12-23 (CR-005). ADR này thay ADR-0005: tên nhánh và subject của commit giữ nguyên,
cách đưa code vào `develop` và `main` thay đổi. `fk-git-flow` (`gitflow.py`, `ship.py` và các hook) enforce quy trình;
`fk-deliver` chạy nó từ yêu cầu tới khi merge.

- **Nhánh.** `main` chỉ chứa code đã release; `develop` là nhánh tích hợp. Mỗi task có nhánh riêng tạo từ `develop` mới
  nhất: `feature/TASK-xxx_slug`, hoặc `bugfix/TASK-xxx_slug` cho bug. Không ai commit thẳng lên `main` hay `develop`.
- **Commit.** Subject có dạng `[TASK-xxx] Tóm tắt dạng mệnh lệnh`, tối đa 100 ký tự, mã task khớp với nhánh. Commit chỉ
  dành cho release dùng `[RELEASE x.y.z] …`. Subject do git tự tạo (`Merge`, `Revert`, `fixup!`) được chấp nhận.
- **Vào `develop`.** Push nhánh task, mở pull request, chờ CI, rồi merge.
  - Chỉ merge khi CI xanh cho đúng commit đó. CI đỏ, đang chạy hoặc không có thì dừng.
  - Khi GitHub không chạy được CI (hết credit), các gate chạy ở máy (`make check`), và commit merge ghi rõ điều đó.
- **Release, khi người dùng nói "release".**
  1. Tạo `release/vx.y.z` từ `main`: mặc định gồm mọi thứ trong `develop`, hoặc chỉ các commit được nêu tên,
     cherry-pick kèm `-x`.
  2. Qua các gate, gắn tag `vx.y.z`, push cả hai, và mở pull request vào `main`.
- **Phê duyệt.** Một yêu cầu bàn giao bao gồm commit, push, pull request và merge vào `develop`. Chỉ người dùng merge vào
  `main`.
- **Hook** nằm trong `.githooks/`; mỗi bản clone chạy `make hooks` một lần. CI kiểm lại tên trên mọi pull request.

## Các phương án đã xem xét
| Phương án | Điều kiện bắt buộc | Công sức | Rủi ro | Khả năng đảo ngược | Ghi chú |
|---|---|---|---|---|---|
| A Merge vào `develop` khi CI xanh; release bằng tag và pull request (người dùng chọn) | ✅ truy vết được, không phải chờ giữa các bước, `main` do người dùng giữ | S | trung bình: code vào `develop` trước khi có người đọc | dễ: revert pull request | người dùng xem lại khi release |
| B Giữ ADR-0005: mỗi bước git chờ duyệt, release merge ở máy | ⚠️ luôn phải có người ở mỗi bước | không | thấp | dễ | không có pull request nào cho thấy bản release gồm gì |
| C Pull request chờ review rồi mới vào `develop` | ⚠️ người dùng là reviewer duy nhất | S | thấp | dễ | |

Điều kiện đảo: chọn C khi có người thứ hai làm việc trên repo, hoặc khi merge vào `develop` sẽ deploy một thứ gì đó.

Bản release đầy đủ mang đúng tree của `develop`, trong một merge commit có cha là `main` và `develop`. Merge thông thường bị
conflict ở hơn 60 file, vì các bản release trước được cherry-pick nên hai nhánh có cùng nội dung dưới các commit khác nhau.
Cherry-pick toàn bộ commit còn lại cũng dừng vì conflict.

## Hệ quả
- Sau bản release đầy đủ đầu tiên, `develop` nằm trong lịch sử của `main`, nên các bản sau không còn conflict kiểu này.
- Commit chỉ dành cho release (`[RELEASE x.y.z]`) mà cần giữ lâu dài thì phải có cả trong `develop`: bản release đầy đủ
  tiếp theo lấy nguyên `develop`, và liệt kê những gì bị bỏ lại.
- Lệnh release từ chối chạy khi `main` có thay đổi mà `develop` chưa có, ví dụ một hotfix.
- Tag đã push thì không bao giờ dời. Sửa lỗi sau đó là phiên bản patch tiếp theo.
- **Pre-mortem: "một thay đổi xấu vào `develop` mà không ai thấy".** Các gate, bước xem UI và CI chạy trước mỗi lần merge;
  mỗi pull request một task nên revert gọn.
- **Pre-mortem: "bản release một phần thiếu commit mà commit khác phụ thuộc vào".** `release` liệt kê commit từ cũ tới mới,
  và mọi gate chạy trên nhánh release.
