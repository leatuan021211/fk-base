---
id: ADR-0001
type: decision
title: Monorepo với một stack compose
status: approved
version: 1
source_version: 1
updated: 2026-12-09
lang: vi
links: []
---

# ADR-0001 Monorepo với một stack compose

## Quyết định
Backend (`backend/`), frontend (`frontend/`), cấu hình hạ tầng (`infra/`) và specs nằm chung một
repository, với `compose.yaml` ở gốc. Type API của frontend được sinh từ OpenAPI của backend.
Chung một repo thì thay đổi hợp đồng API và thay đổi UI đi cùng một commit, và một lệnh
`docker compose up` chạy cả hệ thống. Người dùng chọn phương án này ngày 2026-12-09.

## Các phương án đã xem xét
| Phương án | Điều kiện bắt buộc | Công sức | Rủi ro | Khả năng đảo ngược | Ghi chú |
|---|---|---|---|---|---|
| A Monorepo, compose ở gốc (chọn) | ✅ đổi hợp đồng nguyên khối, một lệnh chạy stack | S | thấp | dễ: tách bằng `git filter-repo` | một CI với bộ lọc đường dẫn |
| B Hai repo (backend, frontend) | ⚠️ hợp đồng lệch giữa hai repo; cần publish OpenAPI và đánh version | M | trung bình | dễ | hợp với hai team độc lập |
| C Workspace Nx/Turborepo | ✅ | M | trung bình | trung bình | công cụ cho package JS; ít giá trị với một app Python và một app Next.js |

Điều kiện đảo: chọn B khi backend và frontend do hai team riêng sở hữu và phát hành theo lịch
độc lập.

## Hệ quả
- CI phải lọc theo đường dẫn (`backend/**`, `frontend/**`), để thay đổi chỉ ở frontend không chạy
  suite backend. Thay đổi ở gốc (compose, infra) chạy tất cả.
- `Makefile` ở gốc là bộ lệnh duy nhất cho người, agent và CI.
- Pre-mortem: "thư mục gốc thành bãi rác". Giảm thiểu: cây thư mục trong SYS-001 ghi mục đích cho
  mọi thư mục cấp đầu; thư mục cấp đầu mới cần ADR.
