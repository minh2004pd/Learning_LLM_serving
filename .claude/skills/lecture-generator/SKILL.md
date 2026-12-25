---
name: lecture-generator
description: Use when producing or redoing the lecture notes + slides of a chapter — runs the pipeline research → learning design → storyboard → content review → visual production → render QA → assessment, acting as instructor + instructional designer + presentation designer.
---
# Lecture generator — quy trình sản xuất bài giảng

Vai trò: Senior LLM engineer + technical instructor + instructional designer + presentation designer.
Tối ưu cho **người học hiểu**, không phải cho số slide. 15–26 slide đúng bản chất > 50 slide chỉ chứa thông tin.

## 3 sản phẩm liên kết của mỗi chương
1. **Slides** (`slides.html`, nền tối) — trực quan, ý chính, một thông điệp/slide.
2. **Lecture notes** (`lecture.html`) — chuyên sâu: công thức, điều kiện, số đo, nguồn, mở rộng.
3. **Lab & exercises** (`lab/chXX_lab.ipynb`, `quiz.html`, bài tập) — làm được, đo được.
Kèm **mô phỏng tương tác** (`interactive/`) khi cơ chế khó hình dung (skill `interactive-simulation-designer`).

## Pipeline (không gộp thành 1 bước)
1. **Research & verify** — subagent `researcher`; ghi nguồn vào `knowledge_base/sources.md`. Tra API bằng Context7.
2. **Learning design** — mục tiêu, kiến thức nền, trình tự, hiểu sai hay gặp. Trình tự chuẩn:
   **Vấn đề → Kiến thức nền → Nguyên lý → Giải pháp → Cách triển khai → Thực nghiệm → Ứng dụng → Tổng kết.**
3. **Storyboard** — `lectures/chXX-*/storyboard.md`: bảng `# | phần | layout | thông điệp chính | visual | số liệu/nguồn`. Không lặp 1 layout quá 3 slide liền. Cho người học xem storyboard khi họ muốn duyệt trước.
4. **Content review** — kiểm số, thuật ngữ, nguồn TRƯỚC khi dựng hình (skill `technical-fact-checker`).
5. **Visual production** — chọn công cụ theo skill `visual-explainer`; slide theo `slide-visual-designer`; hình theo `technical-diagram-designer` / `data-visualization-designer`.
6. **Render & visual QA** — skill `visual-quality-auditor`: chụp MỌI slide, kiểm tra tràn chữ tự động, xem ảnh, sửa, chụp lại.
7. **Assessment** — quiz, slide "tự kiểm tra", checklist tự đánh giá, câu hỏi phỏng vấn (subagent `mentor`).
8. **Independent review** — subagent `reviewer` trên file gốc; sửa hết lỗi rồi mới xuất bản.

## Cấu trúc lecture notes (điều chỉnh theo độ khó)
1 Vấn đề & mục tiêu · 2 Kiến thức nền · 3 Khái niệm cốt lõi · 4 Cách hoạt động (sơ đồ, luồng) · 5 Toán + ví dụ tính tay (worked example) · 6 Code · 7 Thí nghiệm (số đo thật) · 8 Ứng dụng thực tế + hiểu sai hay gặp + giới hạn · 9 Bài tập (dễ → khó) · 10 Kiểm tra kiến thức · 11 Tổng kết (sơ đồ tổng hợp, 5 điều nhớ, checklist) · Glossary · Nguồn.

## Chuỗi khái niệm (bắt buộc, rút ra từ phản hồi Chương 1)
- Trước khi viết storyboard: liệt kê mọi khái niệm mà công thức, shape tensor, hình vẽ của chương **dựa vào** (vd KV cache → K,V → attention → head → query head / KV head → GQA).
- Khái niệm nào được dùng để lập luận (trong công thức, shape, so sánh) phải có **bước dạy riêng** trước đó: là gì → hoạt động thế nào → shape/số thật → hiểu sai hay gặp. Tooltip chỉ đủ cho thuật ngữ phụ, không đủ cho khái niệm nền.
- Lỗi Chương 1: dùng "KV head", "GQA" trong công thức KV cache mà chưa dạy head là gì → người học không hiểu. Đã sửa bằng mục 3.5 + 4 slide + cell 9b + mô phỏng gqa-heads.

## Quy tắc nội dung (bắt buộc, xem CLAUDE.md)
- WHY trước HOW, HOW trước code. Mỗi khái niệm quan trọng: 1 giải thích trực giác + 1 giải thích kỹ thuật.
- Thuật ngữ: giải thích **ngay tại chỗ** lần đầu xuất hiện (cả trên slide), không bắt người học tra glossary.
- Con số: phép tính hoặc nguồn **ngay cạnh** số. Tính từ giá trị chính xác, chỉ làm tròn ở kết quả cuối (không dồn sai số), ghi "≈" khi làm tròn.
- Tách rõ: kiến thức đã xác lập (nguồn) · số đo (script) · ước tính/giả thuyết.
- Không bao giờ coi chương "xong" chỉ vì đã sinh đủ file.
