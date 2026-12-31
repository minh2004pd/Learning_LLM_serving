---
name: interactive-simulation-designer
description: Use when a mechanism is hard to picture (token-by-token generation, KV cache growth, GPU memory vs parameters, attention) — build step-through animations or parameter simulators in plain HTML/SVG/JS for the GitHub Pages site.
---
# Interactive simulation designer

Mục đích sư phạm trước, hiệu ứng sau: animation phải diễn tả đúng trình tự và quan hệ nhân quả.

Kỹ thuật: 1 file HTML tự chứa trong `lectures/chXX-*/interactive/` (HTML + SVG + JS thuần, không cần build) → chạy trên GitHub Pages và mở file local. Theo `design-system/animation-rules.md`.

Bắt buộc có:
- Điều khiển: **Next / Previous step, Play / Pause, Reset**; với simulator: thanh trượt/ô nhập tham số.
- Ô giải thích trạng thái hiện tại (bước này đang làm gì, vì sao).
- Thành phần giữ vị trí cố định; phần đang xử lý được tô sáng; thành phần mới xuất hiện dần.
- Dữ liệu thật: token/shape từ notebook; công thức đã kiểm chứng (ghi nguồn trong trang); preset model từ config.json đã kiểm chứng.
- Nhãn "ước tính" cho mọi kết quả tính từ công thức (vd VRAM chưa gồm activation, CUDA context).
- Hoạt động bằng bàn phím (← → Space) và chuột; đọc được trên màn hình 1280×720.
- Kiểm tra bằng Playwright: chạy qua mọi bước, không lỗi JS, chụp ảnh vài trạng thái và xem.
Giai đoạn sau (chưa cài): Manim (animation toán), Motion Canvas (video kỹ thuật).

## Điện thoại và truy cập
Dùng lớp `.wrap/.grid/.stat/.row2/.seg` + nạp `design-system/mobile.css`, `mobile.js` (lưới tự về 1 cột, nút ≥ 44 px, chạm thay hover). Có link về trang chủ, `<label for>` cho mọi input, tôn trọng `prefers-reduced-motion` khi tự chạy. Xem skill `ui-ux-designer`.
