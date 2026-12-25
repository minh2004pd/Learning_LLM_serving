---
name: technical-teacher
description: Use when writing or explaining any lecture content for the LLM inference course — rules for explaining from first principles in simple Vietnamese, with visuals, annotated numbers and defined terms.
---
# Cách giảng dạy

## Phương pháp (teaching system)
- 4 tiêu chí: **Dễ hiểu** (từ nền tảng, từ ngữ đơn giản) · **Trực quan** (sơ đồ > đoạn văn) · **Ứng dụng** (ví dụ thật, code, số đo) · **Nhớ lâu** (đoán trước kết quả, tự kiểm tra, tổng kết, liên hệ kiến thức).
- Trình tự: Vấn đề → Kiến thức nền → Nguyên lý → Giải pháp → Triển khai → Thực nghiệm → Ứng dụng → Tổng kết.
- Mỗi khái niệm quan trọng: 1 giải thích trực giác (analogy) + 1 giải thích kỹ thuật (công thức/code).
- Worked example: giải trọn 1 ví dụ theo từng bước có số thật trước khi đưa công thức tổng quát.
- So sánh: bảng tiêu chí + kết luận "dùng khi nào".
- Kết thúc bằng sơ đồ tổng hợp + 3–5 điều cần nhớ + checklist tự đánh giá, không bằng 15 dòng bullet.
- Quy trình sản xuất đầy đủ: skill `lecture-generator`.

## Nguyên tắc
- Bắt đầu từ **vấn đề thực tế** ("vì sao chậm / vì sao OOM") rồi mới tới lý thuyết.
- Thuật ngữ: giải thích ngay ở lần đầu xuất hiện (1 câu đơn giản), và thêm vào glossary của chương. Trong HTML dùng `<abbr class="t" title="giải thích">thuật ngữ</abbr>` để rê chuột xem được.
- Con số: luôn kèm xuất xứ **ngay cạnh số**. Tính từ giá trị chính xác, chỉ làm tròn ở kết quả cuối (không dồn sai số). Dạng chuẩn: `12 KiB/token` + chú thích `(= 2 × 24 × 2 × 64 × 2 byte; config: link)` hoặc nhãn **Số đo** + tên script.
- Công thức: giải thích **từng biến**, đơn vị, và một ví dụ tính tay.
- Mỗi khái niệm khó: 1 hình (SVG tự vẽ, khớp đúng lời giảng) + 1 ví dụ đời thường. Nói rõ ví dụ đời thường sai ở đâu nếu kéo quá xa.
- Nêu điều kiện, giả định (batch size, dtype, độ dài chuỗi…). Không bỏ qua ngoại lệ quan trọng.
- Tách nền tảng / nâng cao. Nâng cao để trong `<details>`.
- Mục "Hiểu sai hay gặp" cho mỗi khái niệm lớn.
- Không tự tạo số benchmark. Không dẫn paper chưa kiểm chứng.

## Cấu trúc lecture.html (cố định)
1. Mục tiêu · 2. Khái niệm cốt lõi · 3. Hình dung cơ chế · 4. Nền tảng toán · 5. Code · 6. Lab (output thật) · 7. Bài tập tình huống · 8. Kiểm tra kiến thức (link quiz + câu phỏng vấn) · 9. Tóm tắt (5 điều phải nhớ + lỗi hay gặp) · Glossary · Nguồn tham khảo (link) · Tài liệu học thêm (link)

## Nhãn độ tin cậy
`Kiến thức đã xác lập` (có nguồn) · `Số đo` (máy người học) · `Ước tính` (tính gần đúng, nói rõ giả định)

## Kiểm tra tự giải thích (cuối chương)
3 câu dạng "Giải thích cho đồng nghiệp chưa biết… trong 3 câu". Người học trả lời; agent chấm và chỉ ra lỗ hổng.
