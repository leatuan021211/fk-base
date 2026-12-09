# Yêu cầu thay đổi

Mọi đề xuất thay đổi phạm vi, thiết kế hay hành vi đã thống nhất, cùng quyết định. Không bao giờ xoá dòng. Quản lý bằng `cr.py`; chỉ người dùng quyết định.

| ID | Ngày đề xuất | Nguồn | Ảnh hưởng | Thay đổi | Lý do đề xuất | Trạng thái | Ngày quyết định | Người quyết định | Lý do quyết định |
|---|---|---|---|---|---|---|---|---|---|
| CR-001 | 2026-12-09 | implementation | SYS-001, ADR-0004 → SYS-001 v2, ADR-0004 v2 | SYS-001/ADR-0004: cập nhật theo kết quả triển khai | Triển khai TASK-002..004 cho thấy năm điểm khác với bản đã duyệt: (1) B3 cần một ngoại lệ app.db.models -> app.features.*.models vì registry model của Alembic import model của mọi feature; (2) .importlinter cần include_external_packages và contract layers cho B1 (wildcard chạy được: spike đạt); (3) network app và data chỉ internal trong compose.prod.yaml vì dev mở port trên 127.0.0.1; (4) dev chạy image web production, hot reload dùng npm run dev trên máy; (5) chứng chỉ đầu tiên dùng make cert-init (chứng chỉ tạm rồi certbot) thay cho server block chỉ HTTP. | implemented | 2026-12-09 | user | Chấp nhận như đã triển khai. |
| CR-002 | 2026-12-09 | implementation | SYS-001 → SYS-001 v3 | SYS-001: make types đọc OpenAPI offline | SYS-001 ghi make types sinh lại type frontend từ api đang chạy. TASK-010 dựng tài liệu OpenAPI từ create_app mà không cần server (infra/scripts/api_types.sh), nên make types và gate mới make check-types (nằm trong make check) không cần make up hay database. | implemented | 2026-12-09 | user | Chấp nhận như đã triển khai. |
