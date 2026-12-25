# LLM Inference & Serving Engineering — khóa học tự học

📖 **Học trực tiếp trên web:** https://minh2004pd.github.io/Learning_LLM_serving/

Học cách chạy, phục vụ (serving) và tối ưu LLM, bắt đầu trên laptop **RTX 3060 Laptop 6 GB (WSL2)**.
Nguyên tắc: hiểu cơ chế → tự code → đo → giải thích bằng số đo của chính mình. Không phóng đại.

## Cài đặt (dùng uv)

```bash
cd /root/serving_models
uv sync                      # tạo .venv và cài đúng phiên bản trong uv.lock
uv run python lectures/ch01-inference-basics/lab/01_anatomy.py
```

Thêm thư viện: `uv add <tên-gói>`. Không dùng `pip install` trực tiếp.

## Mỗi chương gồm

| File | Dùng để |
|---|---|
| `lecture.html` | Bài giảng đầy đủ 9 phần, có hình và số đo thật |
| `slides.html` | Slide nền tối theo storyboard (phím ← →, N = ghi chú giảng viên) |
| `storyboard.md` | Kế hoạch từng slide: thông điệp, bố cục, hình, nguồn số liệu |
| `interactive/` | Mô phỏng tương tác (HTML + SVG + JS) |
| `quiz.html` | Quiz ngắn có giải thích |
| `lab/chXX_lab.ipynb` | Notebook chạy từng cell (VS Code → kernel `.venv`), đã chạy sẵn kèm output thật |
| `lab/*.py` | Script đầy đủ, đã chạy thử trên máy này |
| `results/` | CSV + biểu đồ từ lab |

Mở file HTML trong WSL: `explorer.exe lectures/ch01-inference-basics/lecture.html`

## Hệ thống giảng dạy (Academy kit)

- `CLAUDE.md` / `AGENTS.md` — quy tắc chung (chính xác, có nguồn, chú thích mọi số và thuật ngữ)
- `.claude/skills/` — 8 skill: chapter-workflow, technical-teacher, curriculum-designer, documentation-researcher, llm-inference-engineer, gpu-memory-optimizer, benchmark-engineer, technical-fact-checker
- `.claude/agents/` — researcher, professor, engineer, reviewer (độc lập, không sửa file), mentor
- `curriculum/roadmap.md`, `curriculum/progress.md` — lộ trình và tiến độ (chương chỉ "xong" khi bạn làm được)
- `knowledge_base/sources.md` — nguồn đã kiểm chứng kèm link
- `design-system/` — theme, typography, layouts, quy tắc sơ đồ/biểu đồ/animation, `slides.css` + `slides.js` dùng chung
- `tools/` — `build_site.py` (trang học), `make_dark_assets.py` (hình nền tối), `shot/` (Playwright: chụp + kiểm tra tràn chữ, dò link, test mô phỏng; Mermaid CLI)
- Công cụ hình ảnh: SVG tự vẽ bằng Python, Mermaid (`npx mmdc`), D2 (`d2`), Plotly; MCP: Context7, Playwright

## Lộ trình

| Giai đoạn | Chương | Trạng thái |
|---|---|---|
| I. Nền tảng | 1. Bản chất LLM inference | ✅ đang học |
| | 2. GPU, VRAM, memory management | ⏳ |
| | 3. Prefill/decode và bottleneck | ⏳ |
| II. Tối ưu trên phần cứng giới hạn | 4. Quantization · 5. Attention/kernels · 6. KV cache · 7. Speculative decoding, batching | ⏳ |
| III. Serving engines | 8. Local runtimes (llama.cpp, Ollama…) · 9. vLLM · 10. SGLang | ⏳ |
| IV. Thiết kế hệ thống | 11. Gateway/routing · 12. LoRA serving · 13. Distributed | ⏳ |
| V. Production | 14. Benchmark/profiling · 15. Monitoring/reliability | ⏳ |
| VI. Nâng cao | 16. Tối ưu quy mô lớn | ⏳ |

## Dự án (xây dần qua các chương)

1. **Local LLM Inference Optimization** — bắt đầu từ lab Chương 1–4 (benchmark harness, quantization trên 6 GB).
2. **High-throughput LLM Serving Platform** — Chương 8–11, 14–15.
3. **Memory-efficient KV cache system** — Chương 6, 9, 10.
