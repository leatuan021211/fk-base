---
id: ADR-0003
type: decision
title: "Frontend: Next.js BFF với thư mục theo feature"
status: approved
version: 1
source_version: 1
updated: 2026-12-09
lang: vi
links: []
---

# ADR-0003 Frontend: Next.js BFF với thư mục theo feature

## Quyết định
Frontend là app Next.js 16 App Router sinh từ `fk-next-scaffold`:
- Đóng vai **backend-for-frontend**: trình duyệt chỉ nói chuyện với Next.js; một DAL chỉ chạy phía
  server gọi API qua mạng nội bộ; token nằm trong cookie httpOnly.
- Code nhóm theo **feature** (`src/features/<x>/`: constants, dal, actions, components). Route
  trong `src/app/` giữ mỏng; code dùng chung nằm ở `components/ui` và `lib`.
- `dependency-cruiser` (F1-F3, F5) và `nextguard` (F4) enforce luật.

Cách này giữ API kín, chỉ nginx public, và chỉ có một origin nên không cần CORS. Nó cũng phản
chiếu thư mục feature của backend, nên cùng một tên feature khớp ở cả hai tầng.

## Các phương án đã xem xét
| Phương án | Điều kiện bắt buộc | Công sức | Rủi ro | Khả năng đảo ngược | Ghi chú |
|---|---|---|---|---|---|
| A BFF, thư mục theo feature (chọn) | ✅ API kín, token không ở trình duyệt, thay đổi cục bộ | S (template đã có, đã kiểm e2e) | thấp | trung bình | |
| B SPA gọi thẳng API (CORS, token ở trình duyệt) | ❌ lộ token, API public | S | cao | trung bình | |
| C nginx chuyển `/api` tới FastAPI, trình duyệt gọi cả hai | ⚠️ logic auth gấp đôi | M | trung bình | dễ | chỉ khi có API public cho client khác |

Điều kiện đảo: chọn C khi có yêu cầu API public cho client khác (mobile, đối tác). Web vẫn giữ BFF.

## Hệ quả
- Mỗi Server Action là một endpoint POST public, nên phải tự kiểm quyền bên trong
  (fk-next-security).
- Trang render động vì CSP nonce cần render theo từng request. Cache tĩnh tắt cho tới khi có phần
  public cần đến (quyết định trong fk-next-scaffold).
- Phải chạy `make types` sau mỗi thay đổi hợp đồng của backend. CI fail nếu type sinh ra khác bản
  đã commit.
