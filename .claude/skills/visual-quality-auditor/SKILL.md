---
name: visual-quality-auditor
description: Use before publishing any slide deck, figure, chart or interactive demo — render everything, auto-check overflow, inspect screenshots, verify labels/arrows/numbers against sources, fix and re-render.
---
# Visual quality auditor

Công cụ: `tools/shot/shot.mjs` (chụp từng slide + báo tràn chữ), `tools/shot/page.mjs` (chụp 1 trang/hình), `tools/shot/crawl.mjs` (dò link trang thật), `tools/shot/sheet.py` (ghép ảnh thành contact sheet để xem nhanh).

Checklist cho MỖI slide/hình:
1. Render → xem ảnh thật (không đoán).
2. Chữ không tràn khung (shot.mjs tự báo phần tử vượt slide), không chữ < 14 px trên slide.
3. Mũi tên có đầu, đúng hướng, không bị khối che; nhãn không đè đường/khối.
4. Số, token, shape trong hình khớp output thật / nguồn.
5. Tương phản đủ trên nền tối (không khối trắng chói, không chữ tối trên nền tối).
6. Căn lề, khoảng cách nhất quán; tối đa 2 màu nhấn.
7. Interactive: chạy hết các bước, không lỗi JS.
8. Tooltip: không có chuỗi rác (`">` trong chữ hiển thị), không tooltip dính liền chữ, mỗi slide mọi thuật ngữ mới đều có tooltip hoặc giải thích trong câu.
9. Bản vẽ tay: chữ tiếng Việt đủ dấu, đầu mũi tên còn, nội dung khớp bản chính xác.
Sửa → render lại → chỉ xuất bản khi tất cả đạt. Ghi số lỗi đã sửa trong báo cáo cho người học.

10. Mobile + theme (skill `ui-ux-designer`): `mobile_audit.mjs` không tràn ngang ở 390 px, `home_check.mjs` mọi trang có link trang chủ, xem ảnh cả theme sáng/tối.
