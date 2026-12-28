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

## Chương 2 — GPU, VRAM, dtype, bộ nhớ (kiểm tra 2026-12-28)

### Kiến trúc GPU (CUDA Programming Guide, bản mới cấu trúc lại)
- CUDA Programming Guide §1.2.2.2 Warps and SIMT — https://docs.nvidia.com/cuda/cuda-programming-guide/01-introduction/programming-model.html#warps-and-simt — "threads are organized into groups of 32 threads called warps" — 2026-12-28
- Cùng trang §1.2.2 GPU Hardware Model (#gpu-hardware-model) — "Each SM contains a local register file, a unified data cache, and a number of functional units" — 2026-12-28
- Cùng trang §1.2.3.3 On-Chip Memory (#on-chip-memory-in-gpus, #caches) — register file "stores thread local variables"; shared memory "accessible by all threads within a thread block or cluster"; "Each SM has an L1 cache which is part of the unified data cache"; "A larger L2 cache is shared by all SMs" — 2026-12-28
- Cùng trang §1.2.3.1 (#dram-memory-in-heterogeneous-systems) — "the DRAM attached to the GPU is called global memory, because it is accessible to all SMs" — 2026-12-28
- Compute Capabilities (appendix 5.1) — https://docs.nvidia.com/cuda/cuda-programming-guide/05-appendices/compute-capabilities.html — CC 8.6: warp size 32; tối đa 48 warp / 1536 thread / 16 block thường trú mỗi SM; 64 K thanh ghi 32-bit mỗi SM; shared memory tối đa 100 KB/SM, 99 KB/block; unified data cache 128 KB/SM (CC 8.0 = 192 KB). Bảng "Tensor Core Input Data Types": 8.6 có TF32/BF16/FP16/INT8/INT4, **không có FP8**; FP8 bắt đầu từ 8.9 (và 9.0) — đã parse bảng HTML — 2026-12-28
- NVIDIA Hopper Architecture In-Depth (blog dev) — https://developer.nvidia.com/blog/nvidia-hopper-architecture-in-depth/ — "The H100 GPU adds FP8 Tensor Cores"; E4M3 "4 exponent bits, 3 mantissa bits, and 1 sign bit", E5M2 "5 exponent bits, 2 mantissa bits" — 2026-12-28
- Lazy Loading (§4.9) — https://docs.nvidia.com/cuda/cuda-programming-guide/04-special-topics/lazy-loading.html — `CUDA_MODULE_LOADING=LAZY`/`EAGER`; bảng lịch sử: 12.2 "Lazy loading enabled by default for Linux", 12.3 mặc định cả Windows; "delays memory allocation for CUDA modules". **Không có con số chính thức về dung lượng CUDA context** → nếu cần thì đo trên máy — 2026-12-28

### GA10x / RTX 3060 Laptop
- GA102 whitepaper (đọc PDF, pdftotext) — https://www.nvidia.com/content/PDF/nvidia-ampere-ga-102-gpu-architecture-whitepaper-v2.pdf — "Each SM in GA10x GPUs contain 128 CUDA Cores, four third-generation Tensor Cores, a 256 KB Register File ... and 128 KB of L1/Shared Memory"; "partitioned into four processing blocks (or partitions), each with a 64 KB register file ... one warp scheduler"; cấu hình compute L1/shared tới "28 KB L1 + 100 KB Shared Memory"; TF32 "8-bit exponent (same as FP32), 10-bit mantissa (same precision as FP16) and 1 sign-bit". Whitepaper chỉ mô tả GA102/GA104, **không mô tả GA106** (cấu trúc SM GA10x áp dụng chung) — 2026-12-28
- NVIDIA 30-series laptop compare — https://www.nvidia.com/en-us/geforce/laptops/compare/30-series/ — RTX 3060 Laptop: 3840 CUDA cores, boost 1283–1703 MHz, 6 GB GDDR6, 192-bit, Tensor Cores 3rd Gen, Ampere — 2026-12-28
- **Số đo trên laptop** (`torch.cuda.get_device_properties(0)`, PyTorch 2.14.1+cu126; nvidia-smi driver 610.60) — CC 8.6, 30 SM, L2 3 MB (3 145 728 B), total_memory 6 441 926 656 B (6144 MiB), 1536 thread/SM, 65 536 reg/SM, shared 102 400 B/SM, 101 376 B/block opt-in, memory_bus_width 192, memory_clock_rate 7 001 000 kHz (nvidia-smi clocks.max.memory 7001 MHz) — 2026-12-28
- Suy ra (phép tính, không phải số NVIDIA công bố): Tensor Core = 30 SM × 4 = 120; 3840 / 128 = 30 SM (khớp số đo); băng thông = 192/8 B × 14.002 Gbps ≈ 336 GB/s (giả định GDDR6 data rate = 2 × 7001 MHz, khớp Notebookcheck 14 Gbps / 336 GB/s — nguồn thứ cấp). TechPowerUp trả 403, chưa đọc được — 2026-12-28

### Định dạng số
- Kalamkar et al. 2019, A Study of BFLOAT16 for Deep Learning Training — https://arxiv.org/abs/1905.12322 — Table 1 (s,e,m): FP32 1,8,23 (max 3.40e38); FP16 1,5,10 (max 6.55e4, min normal 6.10e−5); BFLOAT16 1,8,7 (max 3.38e38, min normal 1.17e−38); abstract: range "the same as that of IEEE 754 floating-point format (FP32)" — 2026-12-28
- Google Cloud TPU bfloat16 — https://docs.cloud.google.com/tpu/docs/bfloat16 (cloud.google.com/tpu/docs/bfloat16 chuyển hướng 301 tới đây) — "The dynamic range of bfloat16 and float32 are equivalent. However, bfloat16 uses half of the memory space"; bf16→fp32 "pads 16 zeros in the mantissa bits" — 2026-12-28
- Micikevicius et al. 2022, FP8 Formats for Deep Learning — https://arxiv.org/abs/2209.05433 — E4M3/E5M2; "E4M3's dynamic range is extended by not representing infinities"; Table 1: max normal E4M3 = 448, E5M2 = 57 344; "recommended use ... E4M3 for weight and activation tensors, and E5M2 for gradient tensors" — 2026-12-28
- **Số đo trên laptop** (`torch.finfo`): fp32 max 3.4028e38 eps 1.19e−7; fp16 max 65504 eps 9.77e−4; bf16 max 3.3895e38 eps 0.0078125; float8_e4m3fn max 448; float8_e5m2 max 57344 — 2026-12-28
- PyTorch 2.14 CUDA semantics: TF32 — https://docs.pytorch.org/docs/2.14/notes/cuda.html — allow_tf32 "defaults to True in PyTorch 1.7 to PyTorch 1.11, and False in PyTorch 1.12 and later" (matmul); cudnn.allow_tf32 mặc định True; API mới `fp32_precision` = `ieee`/`tf32`; không trộn API cũ và mới. **Số đo**: matmul.allow_tf32=False, cudnn.allow_tf32=True, get_float32_matmul_precision()='highest' — 2026-12-28

### PyTorch quản lý bộ nhớ CUDA (2.14)
- CUDA semantics → Memory management — https://docs.pytorch.org/docs/2.14/notes/cuda.html — "PyTorch uses a caching memory allocator"; "the unused memory managed by the allocator will still show as if used in nvidia-smi"; memory_allocated/max_memory_allocated "monitor memory occupied by tensors"; memory_reserved = "total amount of memory managed by the caching allocator"; empty_cache "releases all unused cached memory ... so that those can be used by other GPU applications", "the occupied GPU memory by tensors will not be freed" — 2026-12-28
- Cùng trang, "Optimizing memory usage with PYTORCH_ALLOC_CONF" — tên mới là `PYTORCH_ALLOC_CONF`; "PYTORCH_CUDA_ALLOC_CONF is its alias and is provided only for backward compatibility"; `expandable_segments` "(experimental, default: False)"; `max_split_size_mb` "prevents the native allocator from splitting blocks larger than this size", mặc định không giới hạn; `garbage_collection_threshold` mặc định 1.0 — 2026-12-28
- torch.cuda.memory.mem_get_info — https://docs.pytorch.org/docs/2.14/generated/torch.cuda.memory.mem_get_info.html — "Return the global free and total GPU memory for a given device using cudaMemGetInfo" (đếm cả tiến trình khác, khác memory_allocated) — 2026-12-28
- Understanding CUDA Memory Usage — https://docs.pytorch.org/docs/2.14/torch_cuda_memory.html — `torch.cuda.memory._record_memory_history()` → `_dump_snapshot("my_snapshot.pickle")` → mở https://pytorch.org/memory_viz ("runs locally"); chỉ thấy bộ nhớ do allocator PyTorch quản lý — 2026-12-28
- PyTorch blog, Understanding GPU Memory 1 (Aaron Shi, Zachary DeVito) — https://pytorch.org/blog/understanding-gpu-memory-1/ — `_record_memory_history(max_entries=100000)`, dừng bằng `enabled=None` — 2026-12-28
- torch.no_grad — https://docs.pytorch.org/docs/2.14/generated/torch.no_grad.html — "useful for inference ... It will reduce memory consumption"; Autograd mechanics https://docs.pytorch.org/docs/2.14/notes/autograd.html — "intermediary results to be saved during the forward pass in order to execute the backward pass"; inference mode "not recorded in the backward graph" — 2026-12-28

### vLLM (latest release v0.36.0, 2026-12-25)
- Engine args — https://docs.vllm.ai/en/stable/configuration/engine_args.html — `--gpu-memory-utilization`: "The fraction of GPU memory to be used for the model executor, which can range from 0 to 1"; "a per-instance limit"; **mới**: "If unspecified, 1.0 with the extensible KV cache (sized from measured memory) and 0.92 otherwise"; "A lower value takes memory away from the KV cache". `--kv-cache-memory-bytes` "(when not-None) ignores gpu_memory_utilization". `--max-model-len` "Model context length (prompt and output)" — 2026-12-28
- Conserving memory — https://docs.vllm.ai/en/latest/configuration/conserving_memory.html — giảm `max_model_len`, `max_num_seqs`; "CUDA graphs which take up extra memory"; `enforce_eager` tắt graph capture — 2026-12-28
- Source v0.36.0 `vllm/v1/worker/gpu_worker.py` — https://github.com/vllm-project/vllm/blob/v0.36.0/vllm/v1/worker/gpu_worker.py — `determine_available_memory`: "Profiles the peak memory usage of the model to determine how much memory can be used for KV cache"; `available_kv_cache_memory_bytes = requested_memory - non_kv_cache_memory - cudagraph_memory_estimate`; `vllm/v1/worker/utils.py` `requested_memory = ceil(total_memory * gpu_memory_utilization)` — 2026-12-28
- Source v0.36.0 `vllm/v1/core/kv_cache_planning.py` — https://github.com/vllm-project/vllm/blob/v0.36.0/vllm/v1/core/kv_cache_planning.py — lỗi "No available memory for the cache blocks." và "To serve at least one request with the model's max seq len (...), (... GiB KV cache is needed, which is larger than the available KV cache memory ... the estimated maximum model length is ..." — 2026-12-28

### WSL2
- CUDA on WSL User Guide — https://docs.nvidia.com/cuda/wsl-user-guide/index.html — §4.1 (#known-limitations-for-linux-cuda-applications): pinned system memory bị giới hạn, "Concurrent CPU/GPU access is not supported", managed memory "reduced performance and high system memory usage"; root dùng `/usr/lib/wsl/lib/nvidia-smi`; §4.2: "NVML (nvidia-smi) does not support all the queries yet"; "Do not install any Linux display driver in WSL" — 2026-12-28

### Hugging Face
- Transformers: Loading models → Model data type — https://huggingface.co/docs/transformers/main/en/models — "By default, Transformers loads weights with the dtype or legacy torch_dtype value from config.json"; nếu không có thì lấy dtype của weight float đầu tiên; mục Big Model Inference / device_map="auto" / max_memory. **Số đo** (Transformers 5.27.1): from_pretrained Qwen2.5-0.5B-Instruct không truyền dtype → torch.bfloat16 — 2026-12-28
- Transformers: GPU memory usage — https://huggingface.co/docs/transformers/model_memory_anatomy — activations "cached for the backward pass"; Adam 8 B/param, grad 4 B/param, mixed-precision weights 6 B/param (huấn luyện) — 2026-12-28
- Accelerate: Model memory estimator — https://huggingface.co/docs/accelerate/usage_guides/model_size_estimator — `accelerate estimate-memory <model> --dtypes float32 float16`; load trên meta device; "how much memory is needed to purely load the model in, not to perform inference"; inference "add up to an additional 20%" (dẫn EleutherAI) — 2026-12-28
- Korthikanti et al. 2022, Reducing Activation Recomputation in Large Transformer Models — https://arxiv.org/abs/2205.05198 — "Activation recomputation is commonly used to work around memory capacity constraints"; "reduces activation memory by 5x" (bối cảnh huấn luyện) — 2026-12-28

### Tài liệu học (chương 2)
- Horace He — Making Deep Learning Go Brrrr From First Principles — https://horace.io/brrr_intro.html — compute / memory bandwidth / overhead
- Zach DeVito — A guide to PyTorch's CUDA Caching Allocator (2022-08-04) — https://zdevito.github.io/2022/08/04/cuda-caching-allocator.html
- EleutherAI — Transformer Math 101 (2023-04-18) — https://blog.eleuther.ai/transformer-math/ — 2 B/param fp16/bf16; overhead inference "≤ 20%" (heuristic)
- Modal — GPU Glossary — https://modal.com/gpu-glossary (chỉ xác minh trang mục lục: SM, warp, memory hierarchy)
- System memory fallback (Windows/WDDM, cũng áp dụng cho WSL2 vì WSL dùng driver Windows) — https://nvidia.custhelp.com/app/answers/detail/a_id/5490/~/system-memory-fallback-for-stable-diffusion — trang chặn truy cập tự động (403), CHƯA mở được; nội dung theo kết quả tìm kiếm: có từ driver 536.40, tùy chọn tắt ("Prefer No Sysmem Fallback") từ 546.01 — 2026-12-28 (chưa kiểm chứng trực tiếp)
- NVIDIA App release highlights — https://www.nvidia.com/en-us/software/nvidia-app/release-highlights/ — mục NVIDIA App 11.0.9: "Migrated CUDA System Fallback policy from the NVIDIA Control Panel." — 2026-12-28
- Số đo trên laptop (lab 1, Ch2): cấp phát 9 216 MiB trên GPU 6 GiB không OOM; khối trong VRAM ~240 GB/s, khối vượt ~5.6–5.9 GiB ~4.5 GB/s → bằng chứng trực tiếp cho sysmem fallback trên máy này — 2026-12-28
