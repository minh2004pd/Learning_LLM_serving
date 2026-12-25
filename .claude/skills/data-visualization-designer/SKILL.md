---
name: data-visualization-designer
description: Use when charting measured data (latency, throughput, VRAM, attention matrices) — chart choice, axes, units, scale, annotations; never invent data.
---
# Data visualization designer

- Dữ liệu chỉ từ CSV/JSON trong `results/` (do lab sinh ra). Không gõ tay số vào biểu đồ.
- Chọn chart: xu hướng theo biến liên tục → line; so sánh loại → bar; phân bố latency → histogram/box; 2 chiều → heatmap; quan hệ → scatter.
- Trục có tên + đơn vị; nêu scale (log₂…) trên trục; trục y bắt đầu từ 0 với bar chart; không cắt trục gây hiểu nhầm.
- Chú thích điều kiện đo (GPU, dtype, batch, số lần lặp, median) ngay dưới chart.
- Dải dao động: nếu có nhiều lần chạy, thể hiện min–max hoặc nhiều đường, không chỉ 1 số đẹp.
- Web: Plotly (`include_plotlyjs="cdn"`, hover hiện giá trị) → `results/*_interactive.html`. Slide/lecture tĩnh: Matplotlib (bản sáng + `_dark.png`).
- Sau chart luôn có 2–3 câu "đọc biểu đồ": điều gì thấy được, vì sao, giới hạn của kết luận.
- Theo `design-system/chart-rules.md`.
