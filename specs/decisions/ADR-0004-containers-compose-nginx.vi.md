---
id: ADR-0004
type: decision
title: "Container: image multi-stage, compose base/override/prod, Nginx TLS"
status: approved
version: 2
source_version: 2
updated: 2026-12-09
lang: vi
links: []
---

# ADR-0004 Container: image multi-stage, compose base/override/prod, Nginx TLS

## Quyết định
Hệ thống chạy trên **một VM bằng Docker Compose**, dùng **Nginx** cho TLS. Người dùng chọn cả hai
ngày 2026-12-09.

**Image.** Multi-stage, user không phải root, phiên bản pin cố định:
- **api**: stage builder copy `uv` từ `ghcr.io/astral-sh/uv:<pin>`, chạy
  `uv sync --frozen --no-dev --no-install-project` (lớp dependency) rồi mới cài project, với
  `UV_COMPILE_BYTECODE=1` và `UV_LINK_MODE=copy`. Stage runtime là `python:3.12-slim` chứa `.venv`
  và `src`, chạy bằng user `app` với
  `uvicorn app.main:create_app --factory --host 0.0.0.0 --port 8000 --proxy-headers`.
- **web**: `node:24-alpine` gồm ba stage: deps (`npm ci`) → build (`next build` với
  `output: "standalone"`) → runner. Runner copy `.next/standalone`, `.next/static` và `public/`,
  đặt `HOSTNAME=0.0.0.0`, và chạy `node server.js` bằng user `node` để SIGTERM tới được server.

**File compose.**
- `compose.yaml`: service, network và healthcheck; không mở port ra host.
- `compose.override.yaml`: chỉ cho dev, được merge tự động. Mở port trên 127.0.0.1 và bind-mount
  source để reload.
- `compose.prod.yaml`: nginx và certbot, `restart: unless-stopped`, giới hạn tài nguyên, và
  `env_file` từ `infra/env/*.prod.env`.

**Network và thứ tự khởi động.**
- Network: `edge` (nginx, web), `app` (web, api; internal), `data` (api, migrate, db; internal).
- `migrate` là service chạy một lần, dùng image của api. api chỉ khởi động sau khi migrate đạt
  `service_completed_successfully`.

**TLS.** certbot dùng phương thức webroot và chạy `renew` mỗi 12 giờ; nginx reload mỗi 6 giờ để
nhận chứng chỉ mới. Lần cấp đầu tiên là một bước làm tay theo runbook bên dưới.

## Các phương án đã xem xét
| Phương án | Điều kiện bắt buộc | Công sức | Rủi ro | Khả năng đảo ngược | Ghi chú |
|---|---|---|---|---|---|
| A Nginx + certbot (người dùng chọn) | ✅ | M | thấp | dễ | phổ biến; chứng chỉ do certbot quản lý |
| B Caddy | ✅ TLS tự động, config ngắn | S | thấp | dễ | từng được đề xuất; không được chọn |
| C Một file compose với profiles | ⚠️ khác biệt dev và prod bị mờ | S | trung bình | dễ | |
| D Kubernetes | ❌ thừa cho một VM | L | trung bình | trung bình | |

Điều kiện đảo: chuyển sang nền tảng managed hoặc Kubernetes (dùng cùng image) khi một yêu cầu phi
chức năng về độ sẵn sàng cần nhiều hơn một host hoặc deploy không downtime.

## Hệ quả
- Không ai chạy migration bằng tay ở prod. Migration lỗi thì api không khởi động, và thấy được
  trong `docker compose ps`.
- Dev và prod dùng cùng image, chỉ khác file override, nên `make smoke` kiểm đúng thứ sẽ ship.
- **Chứng chỉ đầu tiên:** `DOMAIN=… ACME_EMAIL=… make cert-init` (`infra/scripts/cert-init.sh`)
  đặt một chứng chỉ tự ký tạm một ngày để nginx khởi động được, để certbot thay nó qua thử thách
  webroot, rồi reload nginx. Cách này thay cho bước server block chỉ HTTP (CR-001).
- **Network:** `app` và `data` chỉ đặt `internal: true` trong `compose.prod.yaml` vì dev mở port
  trên 127.0.0.1 (CR-001). `make check-compose` kiểm điều này cùng với D1.
- Pre-mortem: "secret bị commit trong file env". Giảm thiểu: `.gitignore` chặn `.env.*` trừ
  `*.example`, và `secscan` chạy trong CI.
- Pre-mortem: "port DB bị mở ở prod". Giảm thiểu: luật D1 kiểm tra config sau khi merge.
