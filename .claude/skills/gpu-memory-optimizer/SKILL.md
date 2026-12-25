---
name: gpu-memory-optimizer
description: Use when analyzing VRAM usage, OOM errors, KV cache size, quantization memory trade-offs, or estimating whether a model fits on given hardware.
---
# Phân tích bộ nhớ GPU
Luôn tách VRAM thành: weights · KV cache · activation tạm thời · CUDA context + allocator cache · phân mảnh.

Công thức (nêu biến + nguồn khi dùng trong bài):
- Weights ≈ số tham số × byte/tham số (BF16 = 2, INT8 = 1, INT4 ≈ 0.5 + overhead scale/zero-point).
- KV cache = 2 × n_layers × n_kv_heads × head_dim × byte × số token × batch.

Quy trình: (1) tính lý thuyết từ `config.json` → (2) đo bằng `torch.cuda.memory_allocated / max_memory_allocated / memory_reserved` và `nvidia-smi` → (3) đối chiếu → (4) giải thích chênh lệch (context ~ vài trăm MB, allocator giữ block, activation đỉnh lúc prefill, logits lớn nếu không dùng `logits_to_keep`).
Không phán "chạy được" nếu chưa tính cả KV cache ở context mục tiêu.
