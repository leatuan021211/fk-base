---
id: ADR-0002
type: decision
title: "Backend: modular monolith theo feature, chia layer trong từng feature"
status: approved
version: 1
source_version: 1
updated: 2026-12-09
lang: vi
links: []
---

# ADR-0002 Backend: modular monolith theo feature, chia layer trong từng feature

## Quyết định
Backend FastAPI vẫn là một deployable. Code nhóm theo **feature** (`app/features/<x>/`), bên trong
mỗi feature giữ các layer hiện có: router → dependencies → service → repository → models. Phần
platform dùng chung (`core`, `db`, `errors`) không phụ thuộc feature nào. Các feature chỉ gọi nhau
qua package gốc của feature, và mỗi phụ thuộc như vậy phải được liệt kê và giải thích. Công cụ
enforce luật: `pyguard` LAYER/OOP (đã có) và `import-linter` (luật B1-B5 trong SYS-001). Cách này
giữ mỗi thay đổi trong một thư mục, khớp với generator `fk-py-feature`, và để sẵn ranh giới sạch
nếu sau này một feature phải tách thành service.

## Các phương án đã xem xét
| Phương án | Điều kiện bắt buộc | Công sức | Rủi ro | Khả năng đảo ngược | Ghi chú |
|---|---|---|---|---|---|
| A Modular monolith theo feature (chọn) | ✅ thay đổi cục bộ, một deploy, enforce được | S (scaffold đã có hình dạng này) | thấp | dễ | |
| B Theo layer (`routers/`, `services/`, `repositories/`) | ⚠️ đổi một feature phải chạm 5 thư mục | S | thấp | dễ | phổ biến trong tutorial; mở rộng kém |
| C Hexagonal với package `domain` riêng | ✅ | M | trung bình | trung bình | đáng làm khi có nhiều hệ thống ngoài; hiện chưa có |
| D Microservices | ❌ chi phí vận hành trên một VM, chưa có nhu cầu chứng minh | L | cao | khó | |

Điều kiện đảo: chọn C cho feature tích hợp nhiều hệ thống ngoài (thanh toán, nhắn tin). Chỉ tách
một feature thành service (D) khi *đo được* nhu cầu scale hoặc nhịp deploy khác biệt.

## Hệ quả
- Đọc dữ liệu chéo feature, chẳng hạn orders cần tên product, đi qua service của feature kia được
  export trong `__init__.py`, không bao giờ qua repository hay models của nó. Mỗi trường hợp thành
  một dòng `ignore_imports` trong `.importlinter`, có dẫn ADR cho phép.
- Code dùng chung chỉ chuyển vào platform khi đã có hai feature cần.
- Pre-mortem: "contract wildcard không chạy, nên luật B4 lặng lẽ không được enforce". Giảm thiểu:
  spike ở bước 2 của lộ trình chuyển đổi phải chứng minh luật fail khi cài sẵn một vi phạm; nếu
  không fail thì thêm luật pyguard FEAT001.
