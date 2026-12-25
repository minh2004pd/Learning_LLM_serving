---
name: documentation-researcher
description: Use when a lecture needs a fact, API detail, model config, hardware spec, or citation — find and verify it from primary sources and record it in knowledge_base/sources.md.
---
# Tra cứu nguồn
Thứ tự ưu tiên nguồn:
1. Paper gốc (arXiv / hội nghị) · 2. Docs chính thức (PyTorch, HF Transformers, vLLM, SGLang, llama.cpp, NVIDIA) · 3. Source code repo chính thức (đúng phiên bản) · 4. Blog kỹ thuật của tác giả/đội phát triển · 5. Bài giảng đại học (Stanford CS336, CMU…) · 6. Blog cá nhân uy tín (chỉ làm tài liệu đọc thêm).

Quy tắc:
- Phải mở trang thật (WebFetch / web-fetch agent). Không trích URL từ trí nhớ.
- Config model: đọc `config.json` trên Hugging Face Hub, hoặc `AutoConfig.from_pretrained` chạy thật.
- API thư viện: tra bằng Context7 (`resolve-library-id` → `query-docs`), đối chiếu phiên bản trong `uv.lock`; nếu nghi ngờ, chạy thử bằng `uv run python -c ...`.
- Ghi vào `knowledge_base/sources.md`: tiêu đề — URL — điều đã xác minh — ngày kiểm tra.
- Không tìm được nguồn → ghi "chưa kiểm chứng", không dùng làm khẳng định trong bài.
