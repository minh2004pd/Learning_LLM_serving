---
name: curriculum-designer
description: Use when deciding chapter order, scope, prerequisites, or adjusting the roadmap of the LLM inference course based on learner progress.
---
# Thiết kế lộ trình
- Roadmap chuẩn: `curriculum/roadmap.md`. Mỗi chương ghi: mục tiêu, kiến thức cần có trước, lab chạy được trên 6 GB hay không, phần nào cần GPU thuê.
- Thứ tự: hiểu cơ chế → đo → tối ưu → serving → hệ thống → production. Không nhảy vào framework trước khi hiểu vấn đề nó giải quyết.
- Mỗi chương nối vào ít nhất một trong 3 dự án CV (`projects/`) — ghi rõ phần nào của dự án được làm thêm.
- Điều chỉnh dựa trên `curriculum/progress.md`: câu quiz sai nhiều → thêm phần ôn ở đầu chương sau.
- Giới hạn phần cứng: nếu lab vượt 6 GB VRAM / 7.6 GB RAM, đưa phương án thay thế (model nhỏ hơn, quantized, mô phỏng) trước khi đề xuất thuê server.
