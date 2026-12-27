# Nguồn đã kiểm chứng

Mỗi dòng: tiêu đề — link — điều đã xác minh — ngày kiểm tra. Chỉ ghi nguồn đã mở trang thật và đọc.
Không có ở đây = chưa kiểm chứng → không dùng làm khẳng định trong bài.

## Papers
- Attention Is All You Need (Vaswani et al., 2017) — https://arxiv.org/abs/1706.03762 — kiến trúc Transformer, scaled dot-product attention — 2026-12-23
- Efficiently Scaling Transformer Inference (Pope et al., 2022) — https://arxiv.org/abs/2211.05102 — "At small batch sizes and sequence lengths, the time to load weights dominates"; "requires 2N matmul FLOPs in the forward pass per token" — 2026-12-23
- Scaling Laws for Neural Language Models (Kaplan et al., 2020) — https://arxiv.org/abs/2001.08361 — Eq. 2.2: C_forward ≈ 2N + 2·n_layer·n_ctx·d_model; **N = số tham số không tính embedding** — 2026-12-23
- GQA (Ainslie et al., 2023) — https://arxiv.org/abs/2305.13245 — "quality close to multi-head attention with comparable speed to MQA" — 2026-12-23
- Efficient Memory Management for Large Language Model Serving with PagedAttention (Kwon et al., 2023) — https://arxiv.org/abs/2309.06180 — 2026-12-23
- The Llama 3 Herd of Models (Grattafiori et al., 2024) — https://arxiv.org/abs/2407.21783 — chỉ xác minh tiêu đề/tác giả — 2026-12-23
- Llama 2 (Touvron et al., 2023) — https://arxiv.org/abs/2307.09288 — 2026-12-23
- What Does BERT Look At? (Clark et al., 2019) — https://arxiv.org/abs/1906.04341 — abstract: heads attend to "delimiter tokens, specific positional offsets"; "heads that attend to the direct objects of verbs, determiners of nouns, objects of prepositions, and coreferent mentions" — 2026-12-25
- In-context Learning and Induction Heads (Olsson et al., 2022) — https://arxiv.org/abs/2209.11895 — "[A][B] ... [A] -> [B]"; "strong, causal evidence" cho model nhỏ chỉ có attention, "correlational evidence" cho model lớn có MLP — 2026-12-25
- Efficient Streaming Language Models with Attention Sinks (Xiao et al., 2023) — https://arxiv.org/abs/2309.17453 — attention sink: "strong attention scores towards initial tokens as a 'sink' even if they are not semantically important"; giữ KV token đầu phục hồi window attention — 2026-12-25
- Attention is not Explanation (Jain & Wallace, 2019) — https://arxiv.org/abs/1902.10186 — giới hạn khi coi trọng số attention là lời giải thích — 2026-12-25
- RoFormer (Su et al., 2021) — https://arxiv.org/abs/2104.09864 — RoPE: tích q·k phụ thuộc vị trí tương đối — 2026-12-25
- Deep Residual Learning (He et al., 2015) — https://arxiv.org/abs/1512.03385 — kết nối residual — 2026-12-27
- Using the Output Embedding to Improve Language Models (Press & Wolf, 2017) — https://arxiv.org/abs/1608.05859 — tied input/output embedding — 2026-12-27
- interpreting GPT: the logit lens (nostalgebraist, 2020, blog LessWrong) — https://www.lesswrong.com/posts/AcKRB8wDpdaN6v6ru/interpreting-gpt-the-logit-lens — nguồn thứ cấp/blog, chỉ dùng để đặt tên phương pháp — 2026-12-27
- On Layer Normalization in the Transformer Architecture (Xiong et al., 2020) — https://arxiv.org/abs/2002.04745 — Post-LN vs Pre-LN — 2026-12-27
- Tuned Lens (Belrose et al., 2023) — https://arxiv.org/abs/2303.08112 — "the earlier 'logit lens' technique, which yielded useful insights but is often brittle" — 2026-12-27
- Qwen2 decoder layer pre-norm — https://github.com/huggingface/transformers/blob/v5.27.1/src/transformers/models/qwen2/modeling_qwen2.py dòng 274–289 (input_layernorm trước attention, post_attention_layernorm trước MLP) — 2026-12-27

## Model configs
- Qwen2.5-0.5B-Instruct — https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct (config.json) — 24 layer, hidden 896, 14 head, 2 KV head, vocab 151 936, tie_word_embeddings=true, bfloat16; 0.49B tham số, 0.36B không tính embedding — 2026-12-23
- Qwen2.5-1.5B-Instruct — https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct/blob/main/config.json — 28 layer, hidden 1536, 12 head, 2 KV head (head_dim 128) — 2026-12-23
- Llama-3.1-8B — repo meta-llama bị gated; đã đọc config qua bản mirror https://huggingface.co/unsloth/Meta-Llama-3.1-8B/blob/main/config.json — 32 layer, hidden 4096, 32 head, 8 KV head — 2026-12-23
- Llama-2-7b-hf — gated; mirror https://huggingface.co/NousResearch/Llama-2-7b-hf/blob/main/config.json — 32 layer, hidden 4096, 32 head, 32 KV head (MHA) — 2026-12-23

## Số tham số chính xác (đọc header safetensors bằng `huggingface_hub.get_safetensors_metadata`, 2026-12-25)
- Qwen/Qwen2.5-0.5B-Instruct: 494 032 768 (BF16) → weights 988 065 536 byte = 942.3 MiB (khớp số đo lab 4)
- Qwen/Qwen2.5-1.5B-Instruct: 1 543 714 304 (BF16)
- unsloth/Meta-Llama-3.1-8B (mirror): 8 030 261 248 (BF16) → 16.06 GB
- NousResearch/Llama-2-7b-hf (mirror): 6 738 417 664 (F16 + 2 048 F32)

## Phần cứng
- NVIDIA GeForce RTX 30 Series Laptops (so sánh) — https://www.nvidia.com/en-us/geforce/laptops/compare/30-series/ — RTX 3060 Laptop: 6 GB GDDR6, 192-bit (trang không ghi băng thông) — 2026-12-23
- Notebookcheck RTX 3060 Laptop — https://www.notebookcheck.net/NVIDIA-GeForce-RTX-3060-Laptop-GPU-Benchmarks-and-Specs.497453.0.html — GA106, 14 Gbps effective, **336 GB/s** (nguồn thứ cấp) — 2026-12-23
- NVIDIA Ampere GA102 whitepaper — https://www.nvidia.com/content/PDF/nvidia-ampere-ga-102-gpu-architecture-whitepaper-v2.pdf — GA10x Tensor Core hỗ trợ TF32 và BF16 — 2026-12-23

## Docs chính thức
- PyTorch CUDA semantics: asynchronous execution — https://docs.pytorch.org/docs/stable/notes/cuda.html#asynchronous-execution — "time measurements without synchronizations are not accurate" — 2026-12-23
- HF Transformers: How caching works — https://huggingface.co/docs/transformers/cache_explanation — causal mask ⇒ token đã xử lý không đổi; truy cập `cache.layers[idx].keys/.values` — 2026-12-23
- HF Transformers: Cache strategies — https://huggingface.co/docs/transformers/kv_cache — 2026-12-23
- Transformers source (v4.56+): `DynamicLayer.keys/.values`; forward có `logits_to_keep`; `torch_dtype` deprecated → `dtype` — 2026-12-23
- NVIDIA NIM LLM benchmarking metrics — https://docs.nvidia.com/nim/benchmarking/llm/metrics — định nghĩa TTFT, ITL (= TPOT theo trang này), E2E latency — 2026-12-23
- vLLM blog: PagedAttention — https://vllm.ai/blog/2023-06-20-vllm — 2026-12-23
- vLLM Paged Attention design doc (tài liệu lịch sử) — https://docs.vllm.ai/en/latest/design/paged_attention.html — 2026-12-23

## Tài liệu học (cho người học)
- Jay Alammar — The Illustrated Transformer — https://jalammar.github.io/illustrated-transformer/
- Andrej Karpathy — Let's build GPT: from scratch, in code, spelled out — https://www.youtube.com/watch?v=kCc8FmEb1nY
- 3Blue1Brown — Attention in transformers, step-by-step (Deep Learning Chapter 6) — https://www.youtube.com/watch?v=eMlx5fFNoYc
- Lilian Weng — Large Transformer Model Inference Optimization (2023) — https://lilianweng.github.io/posts/2023-01-10-inference-optimization/
- Hugging Face blog — Optimizing your LLM in production — https://huggingface.co/blog/optimize-llm
- Stanford CS336 — Language Modeling from Scratch — https://cs336.stanford.edu/ (bài Inference: spring 2025 lecture 10, https://cs336.stanford.edu/spring2025/)
