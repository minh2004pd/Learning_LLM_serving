---
name: benchmark-engineer
description: Use when measuring latency/throughput (TTFT, TPOT, ITL, tokens/s, percentiles) or writing benchmark code and reports.
---
# Benchmark đúng phương pháp
- GPU bất đồng bộ: `torch.cuda.synchronize()` trước/sau khi đo (hoặc CUDA events). Có warm-up. Lặp ≥ 3 lần, báo median (và p95 khi có nhiều request).
- Báo cáo luôn kèm điều kiện: GPU + power mode, driver, phiên bản torch/transformers/engine, model, dtype, batch, độ dài prompt/output, số lần lặp.
- Phân biệt: tốc độ prefill (token vào/s) ≠ tốc độ decode (token ra/s) ≠ throughput tổng của server.
- Lưu số liệu thô vào CSV trong `results/` hoặc `experiments/results/`, vẽ PNG bằng matplotlib; biểu đồ có trục, đơn vị, chú thích điều kiện đo.
- Diễn giải: nêu giới hạn lý thuyết (vd băng thông ÷ bytes đọc mỗi bước) để so với số đo, giải thích khoảng chênh. Không ngoại suy ra phần cứng khác.
- Laptop: ghi lại có cắm sạc không, nhiệt độ; số có thể dao động 10–30%.
