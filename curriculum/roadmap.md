# Lộ trình: LLM Inference & Serving Engineering

| GĐ | Chương | Chạy trên 6 GB? | Dự án liên quan |
|---|---|---|---|
| I. Nền tảng | 1. Bản chất LLM inference (prefill, decode, KV cache, sampling) | ✅ | P1 |
| | 2. GPU, VRAM, memory management, dtype | ✅ | P1 |
| | 3. Prefill/decode, compute- vs memory-bound, TTFT/TPOT, roofline | ✅ | P1 |
| II. Tối ưu phần cứng giới hạn | 4. Quantization (bitsandbytes, GPTQ, AWQ, GGUF) | ✅ | P1 |
| | 5. Attention optimization (SDPA, FlashAttention), kernels | ✅ (một phần) | P1 |
| | 6. KV cache optimization (GQA, paged, prefix cache, quantized KV, offload) | ✅ | P3 |
| | 7. Speculative decoding, continuous batching, chunked prefill | ✅ model nhỏ | P1, P2 |
| III. Serving engines | 8. Local runtimes: llama.cpp, Ollama, ONNX Runtime | ✅ | P1, P2 |
| | 9. vLLM | ⚠️ model ≤1.5B | P2, P3 |
| | 10. SGLang, structured generation | ⚠️ model nhỏ | P2, P3 |
| IV. Thiết kế hệ thống | 11. Gateway, routing, rate limit, fallback | ✅ | P2 |
| | 12. LoRA serving, multi-LoRA | ⚠️ | P2 |
| | 13. Distributed inference, multi-GPU | ❌ cần thuê GPU | – |
| V. Production | 14. Benchmark & profiling (Nsight) | ✅ | P1, P2 |
| | 15. Monitoring, reliability (Prometheus, Grafana) | ✅ | P2 |
| VI. Nâng cao | 16. Disaggregated serving, KV transfer, cost | đọc + mô phỏng | P3 |

Dự án: **P1** Local LLM Inference Optimization · **P2** High-throughput LLM Serving Platform · **P3** Memory-efficient KV cache system.
