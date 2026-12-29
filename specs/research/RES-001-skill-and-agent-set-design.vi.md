---
id: RES-001
type: research
title: "Nên tổ chức các skill và agent fk thế nào"
status: review
version: 2
source_version: 2
updated: 2026-12-28
lang: vi
links: [ADR-0006, SYS-001]
---

# RES-001 Nên tổ chức các skill và agent fk thế nào

## Tóm tắt
Người dùng chọn ít skill hơn: 50 còn 22 (TASK-023). Dù thế nào mô tả cũng phải ngắn, vì bản cũ không vừa danh sách của Claude Code. Chia việc theo ngữ cảnh, không theo chức danh: bằng chứng ủng hộ việc chạy song song và kiểm tra độc lập, không ủng hộ dây chuyền planner, implementer, tester. Bộ kit còn thiếu bước kiểm tra độc lập. Ít agent hơn có thể còn tốt hơn, nhưng đó là quyết định của người dùng (xem *Quyết định còn mở*).

## Claude Code hiển thị bao nhiêu của một bộ skill lớn?
### Kết luận
Bộ 50 skill cần mô tả ngắn, nếu không một số mô tả bị bỏ mà không có cảnh báo dễ thấy.
### Bằng chứng có nguồn
- Danh sách được 1% cửa sổ ngữ cảnh. Tên luôn được giữ; mô tả bị bỏ bắt đầu từ skill ít dùng nhất. Cảnh báo chỉ ghi vào debug log — [Tài liệu Skills](https://code.claude.com/docs/en/skills)
- Tên và mô tả ở đây chiếm 20.200 ký tự. Với 200k token, hạn mức khoảng 8.000 ký tự, theo một [nghiên cứu bên thứ ba](https://jamesyong-42.github.io/claude-code-skills-study/); trang chính thức chỉ nêu tỷ lệ phần trăm.
### Suy luận
- Phép đo định tuyến của TASK-017 đưa cho model mọi mô tả, điều mà một phiên 200k thật không có.

## Bộ skill lớn có làm Claude chọn kém đi không?
### Kết luận
Có, theo các nghiên cứu, chủ yếu từ 100 skill trở lên. Ở đây, với 50 skill, không đo thấy mất mát.
### Bằng chứng có nguồn
- Tỷ lệ đạt giảm 0,10, 0,22 và 0,26 với Haiku 4.5 ở 52, 102 và 202 skill. Với Sonnet 4.6 chỉ mức giảm 0,15 ở 202 skill là rõ hơn nhiễu — [Skill shadowing](https://arxiv.org/html/2605.24050)
- Các model open-weight nạp 73,6% skill cần thiết khi không có skill thừa, 53,3% khi thêm 100 và 27,4% khi thêm 1.000 — [Implicit routing](https://arxiv.org/pdf/2610.18522)
### Đo tại đây (2026-12-28)
Sonnet, mỗi danh sách một lần chạy mù, 158 prompt của `tests/kit/trigger/prompts.json`:

| Danh sách | Ký tự | Đúng |
|---|---|---|
| Mô tả cũ, hiện đủ | 20.403 | 157 |
| Mô tả mới | 6.904 | 157 |
| Mô tả cũ cắt còn 8.000 ký tự (giữ 18 trên 50, chọn ngẫu nhiên) | khoảng 8.000 | 157 |

Cả ba sai cùng một prompt. Riêng tên skill đã gánh phần lớn việc định tuyến, nên cái được là ngữ cảnh, khoảng 3.400 token mỗi phiên, không phải độ chính xác. Bộ prompt này không còn phân biệt được mô tả tốt và mô tả kém.

## Khi nào nên dùng subagent?
### Kết luận
Khi việc chạy song song, khi output ồn, và khi cần kiểm tra độc lập. Không phải để chuyền một tính năng qua một dãy vai trò.
### Bằng chứng có nguồn
- Anthropic cho rằng chia theo loại việc thường phản tác dụng, tốn gấp 3-10 lần token, và khuyên người làm tính năng cũng viết test. Subagent kiểm tra hoạt động tốt vì cần ít ngữ cảnh; lỗi hay gặp là dừng ở test đầu tiên đạt — [Building multi-agent systems](https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them)
- Trong các bài dựng repository, subagent song song thêm khoảng 1-5 điểm với chi phí gấp 2,6-3,8 lần; cùng chi phí thì một agent ngang hoặc hơn. Phần lớn cấu hình chỉ chạy 1-3 lần — [Parallel subagents](https://arxiv.org/pdf/2611.33893)
- Superpowers gộp hai reviewer thành một reviewer cho hai kết luận, gửi vòng sửa về cùng người làm, truyền file thay vì dán diff, và nêu rõ model cho mỗi lần giao việc — [Release notes](https://raw.githubusercontent.com/obra/superpowers/HEAD/RELEASE-NOTES.md)

## Bộ kit này sai ở đâu?
| Phát hiện | Bằng chứng | Thay đổi (TASK-022) |
|---|---|---|
| Mô tả vượt hạn mức danh sách | 20.200 ký tự | 6.699, có test chặn ở 8.000 |
| Luồng bàn giao không có kiểm tra độc lập | `fk-deliver` không nhắc `verifier`; tác giả tự chạy `fk-code-guard` trên diff của mình | bước 5 gọi `verifier`, trả hai kết luận |
| Câu trả lời và vòng sửa đi tới agent mới | `fk-agent-protocol`: "dispatch again with the answers" | cùng agent đó làm tiếp |
| Cài bằng plugin thì không tìm thấy `check.py` | `$FKW` rỗng, exit 2 | lệnh dò tìm cả trong thư mục plugin |
| Plugin đã tải lên bị cũ | không có agent, không có `fk-deliver`, 10 skill cũ hơn repo | `build_plugin.py` đóng gói từ repo |

## Đã loại
- **Cắt nội dung lần nữa.** TASK-019 đã cắt 40%; skill dài nhất khoảng 900 từ.

## Gộp skill
Phiên bản 1 khuyên không gộp: định tuyến không bị nhầm, và mô tả ngắn đã giải quyết kích thước. Người dùng quyết định gộp (CR-006). Cái được là danh sách ngắn hơn (4.073 ký tự), dễ nhớ và dễ bảo trì hơn. Cái mất là đọc thêm một file cho mỗi việc, và đúng 154 trên 158 prompt thay vì 157, mỗi bên một lần chạy.

## Quyết định còn mở
1. Đưa `planner` và `analyst` vào phiên chính. Cả hai cần câu trả lời của người dùng, mà agent không hỏi được. Khuyến nghị, sau khi so sánh hai ba task thật theo mỗi cách.
2. Hạ model của một số agent. Cả 11 đang cố định ở `opus`. Chưa đo gì, nên chỉ thêm một quy tắc cho việc cơ học.

## Khoảng trống
- Chưa có phép thử thật: Claude có gọi skill không, và kết quả có tốt hơn khi không có skill không. Bước tiếp theo là chạy có và không có skill cho những skill dùng nhiều nhất.
- Hai bài báo về bộ skill lớn không thử các model dùng ở đây.
