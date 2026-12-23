---
id: TASK-021
type: task
title: "Bản sao lưu của script cài đặt nằm ngoài skills/ và agents/"
status: approved
version: 1
source_version: 1
updated: 2026-12-23
lang: vi
links: [SYS-001, DOD-001]
state: done
owner: refactorer
estimate: S
depends_on: []
parallel: true
---

# TASK-021 Bản sao lưu của script cài đặt nằm ngoài skills/ và agents/

## Tóm tắt
`install.sh` đổi tên agent hoặc skill bị thay ngay tại chỗ, nên lần cài thứ hai để lại các thư mục như `skills/fk-verify.bak-20261223161500/`. Claude Code nạp mọi thư mục trong `skills/` có `SKILL.md`, nên mỗi skill cũ lại xuất hiện bên cạnh skill mới. Bản sao lưu chuyển sang `<dest>/fk-backup/<timestamp>/`, ngoài các thư mục Claude Code nạp, cho cả `--user` lẫn cài theo dự án.

## Phân tích
| Mục trong yêu cầu | Hiện tại | Sau khi sửa |
|---|---|---|
| Nơi sao lưu | `install.sh:20` chạy `mv "$2" "$2.bak-$STAMP"`. Cài v0.2.0 rồi v0.3.0 với `--user` vào một home thử nghiệm → 98 thư mục có `SKILL.md`, 48 là bản sao lưu | `<dest>/fk-backup/<timestamp>/skills/<name>` và `…/agents/<name>`; hai lần cài đó không để lại bản sao lưu nào trong `skills/` hay `agents/` |
| Cài `--user` và cài theo dự án | cả hai đều qua `copy()` | như cũ |
| Comment đầu file | "backed up as *.bak-<timestamp>" | nêu thư mục sao lưu |
| `README.md`, `README.vi.md` | không nhắc tới sao lưu | một câu trong mục *Cài đặt* nói bản sao lưu nằm ở đâu |
| File không thuộc bộ kit | không đụng tới | không đụng tới, có test |
| Test | chưa có cho `install.sh` | `tests/kit/test_install.py` |

Không đổi: các bản `*.bak-<timestamp>` mà script cũ đã để lại vẫn nằm nguyên chỗ. Yêu cầu không bao gồm chúng, và xóa hay chuyển chúng là quyết định của người dùng.

## File
- Sửa: `install.sh` — `copy()` nhận loại (`agents` hoặc `skills`) và chuyển thứ bị thay vào thư mục sao lưu
- Sửa: `README.md`, `README.vi.md` — bản sao lưu nằm ở đâu
- Test: `tests/kit/test_install.py`; `tests/kit/test_structure.py` — thêm `fk-backup` vào các tên trong tài liệu không phải là skill

## Các bước
- [x] Viết test đỏ trước: cài hai lần, khi đã có sẵn skill, agent và `settings.json` riêng của người dùng
- [x] Chạy `uv run pytest tests/kit/test_install.py` → fail vì có tên `*.bak-<timestamp>` trong `skills/`
- [x] Sửa `copy()` và comment đầu file
- [x] Chạy lại → pass
- [x] README ở cả hai ngôn ngữ

## Định nghĩa hoàn thành
- [x] DOD-001 (mọi dòng áp dụng)
- [x] Test mới fail với script cũ và pass với script mới
- [x] Cài v0.2.0 rồi cây này với `--user`: không thư mục có `SKILL.md` nào trong `skills/` là bản sao lưu
- [x] `make lint-kit`, `make test-kit` và `check.py specs` đạt

## Bằng chứng
- Người dùng duyệt: 2026-12-23, chính là yêu cầu ("Change `install.sh` so backups go outside `skills/` and `agents/`")

- Script cũ: `uv run pytest tests/kit/test_install.py` → 4 fail, 4 đạt: `skills/` có `fk-verify.bak-…` và không có thư mục sao lưu, ở cả cài `--user` và cài theo dự án. Script mới: 8 đạt
- Nâng cấp trong một home thử nghiệm, v0.2.0 rồi cây này với `--user` → 50 thư mục trong `skills/`, đúng 50 của bộ kit; 48 skill và 10 agent trong `fk-backup/<timestamp>/`, giống hệt v0.2.0 (`diff -r`)
- Gate: `make lint-kit` → exit 0; `make test-kit`, chạy thành bốn phần song song → exit 0 (831 đạt, 2 bỏ qua); `make scan-secrets` → PASS, 6 mức thấp; `check.py specs` → 0 lỗi
- Không chạy ở đây: chính lệnh `make lint-shell` (đã chạy trực tiếp `shellcheck` trên `install.sh` → exit 0); gate của backend, frontend và compose (không có gì thay đổi ở đó)
- UI của ứng dụng: không thay đổi

## Rủi ro / quay lui
- Rủi ro: có người tìm bản sao lưu theo tên cũ · script in ra đường dẫn từng bản sao lưu · Quay lui: revert pull request
