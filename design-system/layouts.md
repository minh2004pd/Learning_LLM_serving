# Layouts (class trong design-system/slides.css)

Trên `<section>` dùng `class="slide l-<layout>"` (tiền tố `l-` tránh trùng class tiện ích như `.steps`, `.result`). Ngoại lệ: slide mở bài dùng `class="slide title"`.

Một slide = **một thông điệp chính** (ghi trong storyboard). Chọn layout theo mục đích, không lặp một layout quá 3 slide liền nhau.

| Layout | Mục đích | Cấu trúc |
|---|---|---|
| `title` | mở bài | kicker, tiêu đề lớn, câu hỏi dẫn dắt |
| `problem` | tạo vấn đề | 1 câu hỏi lớn + hình/số liệu thật làm bằng chứng |
| `concept` | định nghĩa thuật ngữ | trái: tên + định nghĩa 1 câu + 3 ý đơn giản · phải: hình bản chất |
| `figure` | cơ chế, kiến trúc, luồng | hình lớn (≥ 60% diện tích) + 2–3 chú thích đánh số |
| `steps` | worked example | các bước đánh số theo hàng ngang/dọc → ô kết quả |
| `compare` | so sánh | bảng tiêu chí + ô "Dùng khi / kết luận" |
| `code` | thực hành | mục tiêu · code chính (ngắn) · output thật · nhận xét · "Notebook cell N" |
| `result` | kết quả thí nghiệm | biểu đồ + 3 nhận xét + điều kiện đo |
| `myth` | hiểu sai hay gặp | cột "Hiểu sai" (red) ↔ "Thực tế" (teal) |
| `check` | tự kiểm tra | câu hỏi, bấm để hiện đáp án |
| `summary` | tổng kết | concept map + 3–5 điều cần nhớ |
| `checklist` | tự đánh giá | ô tick (lưu trong trình duyệt) + bước tiếp theo |

Mọi slide có `<aside class="notes">` = speaker notes (phím **N** để bật/tắt): giải thích sâu hơn, điều kiện, nguồn.
