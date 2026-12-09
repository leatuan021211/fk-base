# Specs

Nguồn sự thật duy nhất về **xây gì**, **tại sao**, **xây thế nào**, **ai làm gì**, và **thế nào là xong**.
Quy ước: xem skill `fk-workspace`. Kiểm tra: `python3 "$FKW/scripts/check.py" specs --matrix`.

| Thư mục | Chứa | ID |
|---|---|---|
| `requirements/` | Yêu cầu đã phân tích, kèm tiêu chí chấp nhận | REQ |
| `decisions/` | Bản ghi quyết định kiến trúc (ADR) | ADR |
| `quality/` | Định nghĩa hoàn thành, phương thức đánh giá | DOD, EVAL |
| `tasks/` | Thẻ nhiệm vụ + `board.md` | TASK |
| `research/` | Ghi chú nghiên cứu có nguồn | RES |
| `design/system/` | Kiến trúc hệ thống | SYS |
| `design/tech-specs/` | Đặc tả kỹ thuật | TS |
| `design/database/` | Thiết kế cơ sở dữ liệu | DB |
| `design/flows/` | Luồng hành động / người dùng / dữ liệu | FLOW |
| `design/ui/` | UI: màn hình, thành phần, trạng thái | UI |
| `design/wireframes/` | Wireframe (`.md` + `.html`) | WF |
| `CHANGELOG.md` | Lịch sử thay đổi tài liệu đã duyệt | — |
| `glossary.md` | Thuật ngữ nghiệp vụ | — |

Mọi tài liệu có bản tiếng Anh gốc `*.md` và bản tiếng Việt `*.vi.md`.

## Trạng thái

_Chạy `check.py --matrix` và dán bảng truy vết vào đây khi báo cáo tiến độ._
