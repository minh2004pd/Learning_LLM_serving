# Làm mới giao diện (2026-12-31): brainstorm và quyết định

**Mục tiêu:** trang hấp dẫn hơn nhưng **vẫn là trang để học**. Hiệu ứng nào cũng phải giúp người học làm việc chính:
- biết đang ở đâu,
- biết còn bao nhiêu,
- biết đúng hay sai,
- tìm lại được chỗ cần.

Đây là heuristic NN/g số 1 *Visibility of system status* và số 8 *Aesthetic and minimalist design*. Hiệu ứng chỉ để trang trí thì bỏ.

## Người dùng và bối cảnh
- **Người dùng:** một người học. Họ đọc dài trên laptop, thỉnh thoảng ôn trên iPhone.
- **Việc chính:**
  1. Mở chương đang học.
  2. Đọc và tra lại thuật ngữ.
  3. Làm quiz.
  4. Quay lại chỗ đang học dở.
- **Trang tham khảo về phong cách:** các trang tài liệu kỹ thuật hiện nay như docs của Vercel, Stripe, Tailwind, MDN và web.dev. Điểm chung:
  - nền phẳng, nhiều khoảng trắng, chữ Inter;
  - icon nét mảnh, một màu nhấn;
  - mục lục bên tự sáng mục đang đọc, có nút copy cho code;
  - callout có icon;
  - chuyển động ngắn, nhỏ, có ý nghĩa.

## Ý tưởng đã cân nhắc

| # | Ý tưởng | Lợi ích cho người học | Quyết định |
|---|---|---|---|
| 1 | Bộ icon nét mảnh (Lucide, ISC) cho nút tài liệu, callout, thanh điều hướng | Nhận diện nhanh "bài giảng / slide / quiz / notebook / mô phỏng" mà không phải đọc chữ | ✅ Làm. Tự host, không gọi CDN |
| 2 | Thẻ **"Tiếp tục học"** trên trang chủ: trang mở gần nhất và điểm quiz | Quay lại chỗ dở trong 1 lần chạm | ✅ Làm. Chỉ lưu localStorage |
| 3 | Vòng tiến độ quiz trên mỗi thẻ chương | Biết chương nào đã đạt 80% | ✅ Làm |
| 4 | Thẻ chương nâng nhẹ khi rê chuột (2 px, đổ bóng, viền màu nhấn) | Cho thấy thẻ bấm được | ✅ Làm. Tắt khi `prefers-reduced-motion` |
| 5 | Nền hero gradient tĩnh rất nhạt | Trang chủ có điểm nhấn, không ảnh hưởng chữ | ✅ Làm. Không chuyển động |
| 6 | Thanh tiến độ đọc mỏng ở đỉnh bài giảng | Biết đã đọc bao nhiêu của bài dài | ✅ Làm |
| 7 | Mục lục trái tự sáng mục đang đọc (scrollspy) | Biết đang ở đâu | ✅ Làm |
| 8 | Callout có icon: 💡 key, ⚠ warn, ✓ fact | Phân loại hộp mà không dựa riêng vào màu (WCAG 1.4.1) | ✅ Làm |
| 9 | Nút copy trên khối code | Copy lệnh lab nhanh | ✅ Làm |
| 10 | Nút "lên đầu trang" hiện sau khi cuộn | Bài dài nhiều chục màn hình, nhất là trên điện thoại | ✅ Làm |
| 11 | Thời gian đọc ước tính dưới tiêu đề | Lên kế hoạch học | ✅ Làm, ghi rõ "ước tính ~200 từ/phút" |
| 12 | Quiz: chữ cái A/B/C/D trong ô tròn, icon ✓/✗ khi chọn, giải thích hiện dần, thanh tiến độ | Biết đúng/sai bằng cả icon lẫn màu; biết còn bao nhiêu câu | ✅ Làm |
| 13 | Quiz: thẻ kết quả khi làm xong (vòng điểm, mốc đạt 80%, nút "về bài giảng") | Kết thúc rõ ràng, biết bước tiếp theo | ✅ Làm. Không pháo giấy |
| 14 | Chuyển trang mượt bằng View Transitions (`@view-transition`) | Đỡ giật khi chuyển trang | ✅ Làm. Trình duyệt không hỗ trợ thì bỏ qua, tắt khi giảm chuyển động |
| 15 | Link có gạch chân mảnh, cách chữ, đổi màu khi rê | Dễ đọc hơn gạch chân mặc định | ✅ Làm |
| 16 | Hình hiện dần khi cuộn tới (fade-in on scroll) | Ít. Gây chậm, nhảy layout, khó đọc lướt | ❌ Bỏ |
| 17 | Parallax, hạt bay, con trỏ phát sáng, gradient chuyển động | Không giúp học, tốn pin, gây mất tập trung | ❌ Bỏ |
| 18 | Pháo giấy khi đạt điểm | Vui một lần, sau đó gây khó chịu | ❌ Bỏ. Thay bằng thông điệp và vòng điểm |
| 19 | Glassmorphism (mờ nền) cho mọi thẻ | Giảm tương phản chữ, nặng trên iPhone | ❌ Bỏ. Chỉ dùng nhẹ cho thanh cố định |
| 20 | Emoji trong tiêu đề | Thiếu nhất quán, hiển thị khác nhau giữa hệ điều hành | ❌ Bỏ. Dùng icon SVG |
| 21 | Hamburger menu cho bài giảng trên điện thoại | NN/g: giảm khả năng tìm thấy | ❌ Bỏ. Giữ `.topnav` hiện thẳng |
| 22 | Đổi giao diện slide | Slide đã có design system riêng và đã kiểm chứng | ⏸ Chỉ thêm icon cho thanh dưới; không đổi bố cục |

## Quy tắc chuyển động (house rules)
- Thời lượng 120–250 ms, `ease-out`. Chỉ đổi `transform` và `opacity`, vì đổi kích thước gây nhảy layout.
- Mọi chuyển động tắt khi `prefers-reduced-motion: reduce` (WCAG 2.3.3; MDN).
- Không chuyển động lặp vô hạn. Không tự chạy khi người học chưa bấm.

## Cài đặt
- `design-system/icons.js` + `icons.json`: 30 icon Lucide v1.98.0 (ISC, xem `icons-LICENSE.txt`). Thẻ `<i data-icon="tên">` được thay bằng SVG; trang chủ chèn SVG ngay lúc build.
- `design-system/ui.css` + `ui.js`: chung cho bài giảng và quiz: tiến độ đọc, scrollspy, callout icon, copy code, lên đầu trang, thời gian đọc, quiz UI, nhớ trang gần nhất.
- `tools/build_site.py`: trang chủ có thẻ tiếp tục học, icon trên nút, vòng điểm, hero.

## Vòng 2 (2026-12-31): tạo cảm hứng dựa trên tâm lý học học tập
Nguồn: `knowledge_base/sources.md`, mục "Tâm lý học học tập & động lực" và "Sơ đồ tư duy / concept map". Quy chuẩn dùng lâu dài nằm trong skill `learner-engagement`.

| Làm | Cơ sở |
|---|---|
| Tiến độ 3 bước thật mỗi chương (đọc hết bài · làm quiz · ≥ 80%) + "còn N bước" | goal-gradient (suy luận cho học tập); competence (SDT) |
| "Đến lúc ôn lại" khi quiz đã làm ≥ 3 ngày | spacing + retrieval (bằng chứng mạnh) |
| Thẻ cuối bài: kết quả đo nổi bật + bước đã xong + câu hỏi mở của chương sau | peak-end (suy luận) + curiosity gap |
| Thẻ kết quả quiz: câu sai để xem lại, rồi bước tiếp theo; nhắc làm lại sau vài ngày | feedback nhắm vào bài làm; retrieval |
| Mỗi thẻ chương có 1 kết quả **đo thật** | competence (SDT) |
| Hành trình 6 giai đoạn → "LLM serving engineer · 3 dự án CV" | relatedness / mục tiêu nghề (SDT) |
| Hero: minh họa prefill/decode, chạy 1 lần | animation chỉ để giải thích |
| Sơ đồ kiến thức vẽ tay thay ô "Bài mới nhất"; chế độ tự kiểm tra | concept map (Novak) + retrieval |
| Bỏ "Nhật ký cập nhật" trên trang chủ | coherence: bớt nội dung không cần cho việc học (theo yêu cầu người học) |

| Loại bỏ | Lý do |
|---|---|
| Streak, XP, huy hiệu, bảng xếp hạng | overjustification (Deci 1999, d = −0.36) |
| Khen "bạn thật giỏi", khẩu hiệu growth mindset | Kluger & DeNisi 1996; mindset d ≈ 0 (Macnamara 2023) |
| Pháo giấy, animation nền | seductive details (Rey 2012); NN/g |
| Lấy hiệu ứng Zeigarnik làm lý do thiết kế | meta-analysis 2025 không lặp lại được |
