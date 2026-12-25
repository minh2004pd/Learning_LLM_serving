---
name: visual-explainer
description: Use before creating any figure, diagram, chart, animation or interactive demo — decide what the visual must show and pick the right tool; turn abstract concepts into accurate visuals with analogies.
---
# Visual explainer — chọn hình đúng mục đích

1. Viết 1 câu: *hình này giúp người học hiểu điều gì?* Nếu không viết được → không cần hình.
2. Tách khái niệm thành thành phần + quan hệ + trình tự + số liệu.
3. Chọn loại hình và công cụ:

| Nội dung | Loại visual | Công cụ trong repo |
|---|---|---|
| Luồng xử lý, sequence API | flowchart / sequence | Mermaid (`npx mmdc`, xem technical-diagram-designer) hoặc SVG tự vẽ |
| Kiến trúc hệ thống, deployment | architecture | D2 (`d2`) hoặc SVG |
| Cơ chế chi tiết có số/shape thật (attention, KV cache) | annotated diagram | SVG tự vẽ bằng Python (chính xác từng nhãn) |
| Số liệu benchmark | chart | Plotly (tương tác, web) + Matplotlib (ảnh tĩnh) |
| Ma trận, attention weights | heatmap | Plotly / Matplotlib từ tensor thật |
| Trình tự từng bước (token sinh ra, cache lớn dần) | step-through simulation | HTML + SVG + JS (`interactive/`), skill interactive-simulation-designer |
| Tham số → kết quả (VRAM theo batch/seq len) | calculator / simulator | HTML + JS, công thức đã kiểm chứng |
| Tổng kết | concept map | SVG |
| Sơ đồ cơ chế trên slide, cảm giác "giảng viên vẽ bảng" | sketch | SVG chính xác → Rough.js `tools/sketch/sketchify.mjs` |
| Hình minh họa ý niệm (không cần chính xác cấu trúc) | illustration | Chỉ khi thật cần; ghi rõ "minh họa ý niệm" |

4. Tìm analogy đời thường, nói rõ analogy sai ở đâu nếu kéo quá xa.
5. Không dùng ảnh AI sinh ra hay ảnh stock cho kiến trúc, số liệu, hình cần đúng cấu trúc.
6. Tách rõ "minh họa ý niệm" với "sơ đồ đúng cài đặt thật".
