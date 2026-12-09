---
id: TASK-004
type: task
title: "Stack production với Nginx TLS và smoke test"
status: approved
version: 1
updated: 2026-12-09
lang: vi
source_version: 1
links: [SYS-001, ADR-0001, ADR-0002, ADR-0003, ADR-0004]
state: review
owner: backend-engineer
estimate: M
depends_on: [TASK-003]
parallel: false
---

# TASK-004 Stack production với Nginx TLS và smoke test

## Tóm tắt
`compose.prod.yaml` thêm nginx + certbot, chính sách restart và giới hạn; chỉ nginx mở port (D1 kiểm bởi `make check-compose`); `make smoke` build image, chạy stack prod với chứng chỉ tự ký và chạy `headercheck --prod` lên đó.

## Tệp
- Create: `compose.prod.yaml`, `infra/nginx/nginx.conf`, `infra/nginx/conf.d/app.conf`, `infra/nginx/snippets/*.conf`, `infra/scripts/check_compose_ports.py`, `infra/scripts/selfsigned.sh`
- Modify: `Makefile`

## Các bước
- [ ] Baseline: `make check` (hoặc gate backend trước TASK-001) xanh
- [ ] Làm theo bước nhỏ; giữ gate xanh sau mỗi bước
- [ ] Kiểm chứng các mục bên dưới bằng output mới
- [ ] Cập nhật SYS-001 nếu kết quả khác thiết kế (change request nếu đổi một quyết định)

## Định nghĩa hoàn thành
- [ ] DOD-001 (mọi dòng áp dụng)
- [ ] `make check-compose` fail khi cài thêm `ports:` vào api
- [ ] `make smoke` → mọi service khoẻ; headercheck 0 lỗi high/medium
- [ ] HTTP chuyển hướng sang HTTPS

## Rủi ro / rollback
- Rollback: revert các file của task này; các task trước vẫn chạy.
