# Chart rules
- Dữ liệu từ `results/*.csv|json` do lab sinh; không gõ tay.
- Trục: tên + đơn vị; scale ghi rõ (log₂); bar chart trục y từ 0.
- Dưới chart: điều kiện đo (GPU, power, dtype, batch, số lần lặp, thống kê dùng — median/p95).
- Có dao động giữa các lần chạy → thể hiện (min–max, nhiều series), kèm câu giải thích.
- Web: Plotly CDN (hover giá trị). Tĩnh: Matplotlib sáng + `_dark.png` cho slide.
- Màu theo theme.md: blue = series chính, orange/warn = series so sánh, teal = tốt, red = xấu.
