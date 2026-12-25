# Diagram guidelines

1. **SVG tự vẽ**, nền trắng cho lecture; bản tối sinh bằng `tools/make_dark_assets.py` cho slide.
2. Mỗi hình trả lời đúng 1 câu hỏi; tiêu đề hình nói câu trả lời, không chỉ tên chủ đề.
3. Mọi khối có nhãn; mọi mũi tên có hướng rõ; luồng đọc trái → phải hoặc trên → dưới.
4. Dữ liệu thật: token, shape, số liệu trong hình phải lấy từ output thật (ghi nguồn ở chân hình).
5. Màu theo nghĩa cố định (theme.md). Không trang trí vô nghĩa, không ảnh stock.
6. Chữ trong hình ≥ 12 px ở kích thước gốc; không chữ đè lên đường/khối (kiểm tra bằng ảnh chụp).
7. Hình minh họa ước lệ (không theo tỉ lệ) phải ghi "không theo tỉ lệ".
8. **Vẽ tay** (Rough.js, `tools/sketch/sketchify.mjs`) cho sơ đồ trên slide; sinh TỪ bản SVG chính xác nên nội dung y hệt. Biểu đồ số liệu luôn giữ nét chuẩn.
9. Font vẽ tay: Patrick Hand (OFL, hỗ trợ tiếng Việt) — `design-system/fonts/`, nhúng base64 vào SVG.
