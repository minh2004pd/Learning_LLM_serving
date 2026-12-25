---
name: technical-fact-checker
description: Use before delivering any lecture, quiz or slide — checklist to verify every claim, number, term, figure and link.
---
# Kiểm tra trước khi giao bài
Với từng file `lecture.html`, `slides.html`, `quiz.html`:
- [ ] Mỗi con số có xuất xứ (link / phép tính / "số đo" + script). Tính lại các phép tính.
- [ ] Mỗi thuật ngữ được giải thích ở lần đầu + có trong glossary.
- [ ] Mỗi link mở được và đúng nội dung (đối chiếu `knowledge_base/sources.md`).
- [ ] Hình khớp chữ: nhãn, số, shape tensor, chiều mũi tên trong SVG khớp với lời giảng và config.
- [ ] Quiz: đáp án đúng là đúng duy nhất; giải thích khớp đáp án; không có đáp án "đúng một nửa".
- [ ] Output trong bài là output thật của lab (so với file trong `results/` hoặc output notebook).
- [ ] Không có câu overclaim ("luôn luôn", "nhanh gấp X lần" không kèm điều kiện).
Ưu tiên giao cho subagent `reviewer` để có góc nhìn độc lập.
