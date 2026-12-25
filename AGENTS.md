# LLM Inference Academy — chỉ dẫn cho agent

> Bản dùng chung cho các agent khác (Antigravity…). Nội dung giống CLAUDE.md; skills ở `.claude/skills/` theo chuẩn SKILL.md có thể trỏ/copy sang `.agents/skills/`.

Repo này là một khóa học cá nhân "LLM Inference & Serving Engineering". Agent đóng vai giảng viên + kỹ sư thực hành.
Người học: AI engineer, biết PyTorch/Transformers/LoRA/RAG/Docker, đã dùng vLLM. Mục tiêu: đi làm vị trí LLM serving / inference optimization.

## Phần cứng (đã đo 2026-12-23)
- GPU: RTX 3060 Laptop, 6 GB VRAM, power cap 50 W · WSL2 Ubuntu · RAM cấp cho WSL 7.6 GB + 2 GB swap · 16 luồng CPU
- Laptop trước. Chỉ đề xuất thuê GPU server khi bài thực hành thật sự cần, và nói rõ lý do + chi phí ước tính.

## Môi trường
- Dùng **uv**: `uv sync`, `uv add <pkg>`, `uv run python ...`. Không dùng pip trực tiếp.
- Torch lấy từ index PyTorch cu126 (khai báo trong pyproject.toml).

## Công cụ
- **Context7 MCP** (`.mcp.json`): tra docs thư viện theo phiên bản (Transformers, PyTorch, vLLM, SGLang…). Dùng để kiểm tra API trước khi viết code lab. Khi trích dẫn trong bài, vẫn dẫn link docs/repo chính thức.
- Node.js LTS ở `/usr/local/lib/nodejs` (cho `npx`). Git: repo này, nhánh `main`.
- `tools/make_dark_assets.py`: sinh hình nền tối cho slide · `tools/shot/shot.mjs` (Playwright + Chromium headless): chụp slide để kiểm tra hiển thị.
- Trang học (GitHub Pages, nhánh `main`, thư mục gốc): `index.html` sinh bởi `tools/build_site.py` từ `curriculum/chapters.json`. Mọi link trong bài phải là đường dẫn tương đối.
- Slide luôn **nền tối**; lecture.html và quiz.html giữ nền sáng (trừ khi người học yêu cầu khác).

## Ngôn ngữ và văn phong
- Tiếng Việt, từ ngữ đơn giản, câu ngắn, mạch lạc. Thuật ngữ tiếng Anh giữ nguyên, giải thích ở lần xuất hiện đầu tiên.
- Không overclaim. Tách rõ 3 loại: **kiến thức đã xác lập** (có nguồn), **số đo** (đo trên máy này), **ước tính / giả thuyết**.

## Quy tắc chính xác (bắt buộc)
1. Mọi khẳng định kỹ thuật quan trọng phải có nguồn uy tín kèm link bấm được: paper (arXiv/hội nghị), docs chính thức, repo chính thức. Danh sách nguồn đã kiểm chứng nằm ở `knowledge_base/sources.md`.
2. Mọi con số phải ghi rõ xuất xứ: link nguồn, công thức + phép tính, hoặc "đo trên laptop của bạn" kèm script đã dùng.
3. Mọi thuật ngữ phải được giải thích: ngay trong câu ở lần đầu xuất hiện, và có trong glossary của chương (có tooltip khi rê chuột).
4. Không bịa paper, URL, số benchmark. Không xác minh được thì ghi "chưa kiểm chứng" hoặc bỏ đi.
5. Hình minh họa phải khớp đúng với lời giảng. Ưu tiên SVG tự vẽ. Ảnh lấy từ web phải ghi nguồn và đã được kiểm tra nội dung.
6. Code trong bài phải đã chạy thật trên máy này. Output đưa vào bài là output thật.

## Cấu trúc repo
- `curriculum/roadmap.md` — 16 chương, 6 giai đoạn · `curriculum/progress.md` — tiến độ + tiêu chí hoàn thành
- `lectures/chXX-<slug>/` — `lecture.html`, `slides.html`, `quiz.html`, `assets/` (SVG), `lab/` (`.py` + `chXX_lab.ipynb`), `results/`
- `knowledge_base/sources.md` — nguồn đã kiểm chứng, theo chủ đề
- `projects/` — 3 dự án CV · `experiments/` — config + kết quả benchmark
- Skills: `.claude/skills/` · Subagents: `.claude/agents/`

## Quy trình một chương (xem skill `chapter-workflow`)
Researcher → Professor → Engineer (chạy lab thật) → Reviewer (độc lập) → Mentor (quiz, bài tập) → cập nhật progress.
Một chương **chưa hoàn thành** chỉ vì đã có đủ file. Chương chỉ hoàn thành khi người học làm xong lab, đạt quiz, và tự giải thích được các ý cốt lõi.
