---
name: llm-inference-engineer
description: Use when writing lab code that runs LLM inference (Transformers, llama.cpp, later vLLM/SGLang) on the learner's RTX 3060 6GB laptop.
---
# Viết lab inference
- Code nằm ở `lectures/chXX-*/lab/`: `common.py` (load model, Timer, helper) + script đánh số `01_*.py` + notebook `chXX_lab.ipynb`.
- Notebook: mỗi cell làm **một việc nhỏ**, có markdown phía trên: việc cell làm, câu "đoán trước kết quả". Sinh bằng `build_notebook.py`, chạy thật bằng `uv run jupyter nbconvert --execute --inplace` để lưu output.
- Model mặc định cho 6 GB: Qwen2.5-0.5B/1.5B-Instruct (BF16). Model lớn hơn → GGUF/quantized.
- Luôn `torch.no_grad()` / `inference_mode()`. Ghi rõ dtype, device.
- API Transformers thay đổi theo phiên bản (vd cache: `cache.layers[i].keys` vs `cache.key_cache[i]`): viết helper chịu được cả hai, kiểm tra trên bản trong `uv.lock`.
- Chạy thật mọi script trước khi đưa vào bài. Output trong bài phải là output thật.
- Comment code bằng tiếng Việt ngắn gọn, giải thích **vì sao**.
