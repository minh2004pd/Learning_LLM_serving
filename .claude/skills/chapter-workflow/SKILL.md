---
name: chapter-workflow
description: Use when starting, building or finishing a chapter of the LLM inference course — orchestrates research → lecture → lab → independent review → quiz → progress update.
---
# Quy trình soạn một chương

Phần sản xuất bài giảng + slide + hình: theo skill `lecture-generator` (storyboard trước, render QA sau). Mô phỏng tương tác: `interactive-simulation-designer`.

1. **Research** — gọi subagent `researcher`: lấy nguồn chính thống cho các khái niệm của chương, kiểm tra config model, thông số phần cứng. Ghi nguồn đã kiểm chứng vào `knowledge_base/sources.md`.
2. **Lecture** — theo skill `technical-teacher`. Tạo `lectures/chXX-<slug>/lecture.html` với 9 phần + glossary + tài liệu tham khảo có link.
3. **Lab** — theo skill `llm-inference-engineer` / `benchmark-engineer`. Viết `.py` + notebook `chXX_lab.ipynb` (mỗi cell 1 việc nhỏ). Chạy thật bằng `uv run`. Lưu CSV/PNG vào `results/`. Điền output thật vào bài giảng.
4. **Review độc lập** — gọi subagent `reviewer` với đường dẫn file + nguồn gốc (không đưa bản tóm tắt). Sửa mọi lỗi được báo. Reviewer không tự sửa file.
5. **Assessment** — subagent `mentor` hoặc skill `technical-teacher` mục 8: `quiz.html` (8–12 câu, có giải thích, hình khớp nội dung) + bài tập tình huống + câu hỏi phỏng vấn.
6. **Slides** — `slides.html` **nền tối** (người học yêu cầu, đỡ chói mắt): slide nội dung + slide code (block code + output thật + "Notebook cell N"). Hình dùng bản tối: `uv run python tools/make_dark_assets.py lectures/chXX-<slug>` → `assets/dark/*.svg`, `results/*_dark.png`. Kiểm tra bằng ảnh chụp: `cd tools/shot && node shot.mjs <slides.html> <outdir>` rồi xem từng ảnh (chữ đọc được, không đè hình, không khối trắng).
7. **Progress** — cập nhật `curriculum/progress.md`: trạng thái "đã soạn", chờ người học làm lab/quiz.
8. **Xuất bản lên trang học** (GitHub Pages, https://minh2004pd.github.io/Learning_LLM_serving/):
   - Sửa `curriculum/chapters.json`: chương mới `status: "published"`, `dir`, `published`, `updated`; thêm 1 dòng vào `updates`.
   - Thêm link "← Trang chủ" (`../../index.html`) vào lecture/slides/quiz; quiz lưu điểm vào localStorage key `quiz:<dir>`.
   - Giao diện: theo skill `ui-ux-designer` — trang mới chép `<head>` từ chương trước (mobile.css/js, theme.css/js), chạy `mobile_audit.mjs` + `home_check.mjs`.
   - `uv run python tools/build_site.py` (sinh `index.html` + notebook HTML, báo lỗi nếu thiếu file) → chụp kiểm tra `node tools/shot/page.mjs index.html out.png dark`.
   - Commit + push lên `main` khi người học đồng ý; Pages tự cập nhật sau ~1 phút.

Không đánh dấu chương "hoàn thành" cho tới khi người học: chạy xong lab, đạt quiz ≥ 80%, trả lời được 3 câu tự giải thích trong progress.md.

## Động lực và sơ đồ kiến thức
Khi xuất bản chương: làm checklist ở mục 5 của skill `learner-engagement` (hook, highlight đo thật, cập nhật `curriculum/knowledge_map.json` với 4–6 khái niệm + ≥ 2 cross-link).
