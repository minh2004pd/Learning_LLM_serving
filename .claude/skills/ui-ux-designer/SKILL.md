---
name: ui-ux-designer
description: Use when building or changing any page of the course site (index, lecture, slides, quiz, notebook HTML, interactive simulator, chart) — responsive/mobile (iPhone Safari), light/dark theme, navigation, touch targets, readability, contrast, accessible widgets; then audit at phone and desktop sizes.
---
# UI/UX designer — trang học dùng tốt trên máy tính và điện thoại

Người học mở trang trên laptop **và thỉnh thoảng trên iPhone**. Mọi trang phải đọc được, bấm được và có đường về trang chủ ở cả hai cỡ màn hình.
Nguồn của mọi quy tắc dưới đây: `knowledge_base/sources.md` → "UI/UX & responsive (kiểm tra 2026-12-31)". Mục nào ghi *chưa kiểm chứng* thì coi là kinh nghiệm, không phải chuẩn.

## 1. Bộ khung có sẵn của site (dùng lại, đừng viết lại)
| File | Làm gì | Gắn vào |
|---|---|---|
| `design-system/mobile.css` | ≤ 760 px: lưới 1 cột, bảng/`pre` cuộn ngang trong khối, ảnh `max-width:100%`, ô nhập ≥ 16 px, nút ≥ 44 px, ngắt mã dài; `.topnav` hiện khi ≤ 900 px | lecture, quiz, interactive, index, notebook |
| `design-system/mobile.js` | màn cảm ứng (`hover: none`): **chạm** thuật ngữ `abbr[title]` để hiện giải thích (Esc / chạm chỗ khác để đóng), chạm hình để mở riêng và phóng to | lecture, quiz, interactive, index; slides tự nạp qua slides.js |
| `design-system/theme.css` + `theme.js` | nút ☾ Tối / ☀ Sáng; lưu `localStorage["theme"]` (dùng chung với trang chủ); mặc định theo `prefers-color-scheme`; hình tự đổi `assets/x.svg` ⇄ `assets/dark/x.svg`, `results/x.png` ⇄ `results/x_dark.png` | lecture, quiz (`theme.js` nạp trong `<head>` để không nháy trắng) |
| `design-system/slides.css` + `slides.js` | máy tính: canvas 1280×720 trình chiếu; **điện thoại** (`max-width:760px` hoặc `max-height:500px`): *chế độ đọc* — slide xếp dọc, chữ tự xuống dòng, ghi chú giảng viên mở bằng `<details>` dưới mỗi slide, thanh trên chỉ giữ link | slides |
| `tools/build_site.py` → `add_nav()` | chèn thanh "← Trang chủ · Bài giảng · Slide · Quiz" (sticky) vào notebook HTML do nbconvert sinh | notebook |

Trang mới: chép `<head>` từ trang cùng loại của chương trước (đã có sẵn các thẻ trên), và giữ đúng tên lớp `.wrap .grid .stat .row2 .seg` cho mô phỏng để mobile.css tự xử lý.

## 2. Quy tắc bắt buộc (kèm nguồn)
**Điều hướng**
- Mọi trang (trừ trang chủ) có link **nhìn thấy được** về `index.html` ở cả 1280 px và 390 px. Menu trái của bài giảng bị ẩn ≤ 900 px → bắt buộc có `.topnav`.
- ≤ 4 mục cấp cao thì hiện thẳng, không giấu vào hamburger (NN/g, *Hamburger menus*). Nội dung nâng cao để trong `<details>`, tối đa 2 cấp (NN/g, *Progressive disclosure*).

**Bố cục và reflow**
- Ở bề rộng 320 CSS px, trang chỉ được cuộn dọc. Bảng dữ liệu được phép cuộn ngang *bên trong khối của nó* (WCAG 2.2 SC 1.4.10 Reflow).
- Ảnh và SVG có `max-width:100%`. Không bắt người đọc cuộn ngang cả trang (web.dev, *Responsive web design basics*).
- Đặt breakpoint theo chỗ nội dung bắt đầu vỡ, không theo tên thiết bị (web.dev).
- Lưới và flex trên màn hẹp: con của nó cần `min-width:0`, và dùng `minmax(0,1fr)`. Không có hai thứ này thì khối `pre` hoặc chuỗi dài sẽ đẩy cả cột rộng ra (bài học từ chế độ đọc của slide).
- Mã nội dòng hoặc URL dài: dùng `overflow-wrap:anywhere` (MDN). Chữ thường chỉ dùng `break-word`, nếu không từ sẽ bị cắt giữa chừng ("Transfor/mer").

**iOS Safari**
- Thẻ viewport là `width=device-width, initial-scale=1`. **Không** dùng `user-scalable=no` hay `maximum-scale`, vì người thị lực kém cần phóng to (MDN viewport).
- `env(safe-area-inset-*)` chỉ khác 0 khi có `viewport-fit=cover`. Nếu bật cover thì phải đệm lề bằng `max(12px, env(safe-area-inset-left))` (WebKit blog, *Designing websites for iPhone X*).
- Không dùng `100vh` cho khối cao bằng màn hình, vì thanh công cụ động làm nó tràn. Dùng `100svh` hoặc `100dvh`, có fallback `100vh` (web.dev, *viewport units*; có từ Safari 15.4).
- Đặt `-webkit-text-size-adjust:100%`, không dùng `none` (MDN text-size-adjust). Giá trị 100% là suy luận.
- Ô nhập có font-size ≥ 16 px để iOS không tự phóng to khi chạm vào. *Chưa kiểm chứng* bằng tài liệu Apple/WebKit; nguồn thứ cấp là 456 Berea Street.
- Thanh `position:fixed` có thể bị bàn phím ảo che (Chrome for Developers, *viewport resize behavior*). Thanh có nút quan trọng nên để trong luồng trang hoặc `position:sticky`.
- **Màn cảm ứng không có hover**, nên tooltip `title` không hiện (MDN *title*; NN/g *Tooltip guidelines*).
  - Thông tin quan trọng không được chỉ nằm trong tooltip.
  - Thuật ngữ phải mở được bằng chạm. mobile.js đã làm việc này.
  - Nội dung hiện khi hover/focus phải đóng được, rê chuột vào được, và tồn tại đủ lâu (WCAG 1.4.13).

**Vùng chạm**
- Tối thiểu 24×24 CSS px (WCAG 2.2 SC 2.5.8, mức AA). Nút chính nhắm 44×44 (SC 2.5.5, mức AAA; Apple HIG mặc định 44×44 pt, tối thiểu 28×28 pt).
- Android và web.dev khuyên khoảng 48 px, cách nhau khoảng 8 px.

**Chữ và đọc**
- Thân bài có line-height ≥ 1.5. Mỗi dòng nhắm 50–75 ký tự (Baymard) và tối đa 80 (WCAG 1.4.8), ví dụ `max-width:70ch`.
- Phóng chữ tới 200% không vỡ trang (WCAG 1.4.4).
- Cỡ chữ: iOS mặc định 17 pt (Apple HIG). Cỡ nền 16 px trên mobile là kinh nghiệm phổ biến, *chưa có nguồn chính*.
- Chữ trên slide (chế độ đọc) và chữ bài giảng không nhỏ hơn 14 px. Chú thích nguồn tối thiểu 12 px.

**Màu, tương phản, theme**
- Tỉ lệ tương phản: chữ ≥ 4.5:1, chữ lớn ≥ 3:1 (WCAG 1.4.3, không làm tròn). Viền control, vòng focus và đường biểu đồ ≥ 3:1 (1.4.11).
  - Kiểm tra **cả hai theme**.
  - Màu viết cứng như `#fff` hay `#eff6ff` phải có bản ghi đè trong `theme.css`.
- Không truyền thông tin chỉ bằng màu (WCAG 1.4.1). Thêm nhãn, ký hiệu hoặc nét đứt, ví dụ ✓/✗ ở quiz, nhãn "đo được" ở mô phỏng.
- Slide luôn nền tối. Bài giảng và quiz mặc định theo hệ thống, người học bấm nút để đổi. Hình nào dùng trong bài giảng cũng phải có bản tối (`tools/make_dark_assets.py`).

**Widget tương tác**
- Ưu tiên `<button>` và `<input type="range">` gốc. Nếu tự làm thì cần đủ: role, `tabindex`, phím Enter/Space hoặc mũi tên/Home/End, và `aria-pressed` hoặc `aria-valuenow` (MDN ARIA button/slider).
- Mọi input có `<label for>`. Chạm vào label còn giúp vùng chạm to hơn (MDN label; WCAG 3.3.2).
- Có `:focus-visible` rõ ràng. Không dùng `outline:none` mà không thay bằng gì (WCAG 2.4.7).
- Animation hoặc tự chạy trong mô phỏng: khi `prefers-reduced-motion: reduce` thì tắt chuyển động hoặc dừng tự chạy (MDN; WCAG 2.3.3).

**Biểu đồ trên mobile** (data.europa.eu Data Visualisation Guide; Datawrapper; Plotly)
- Thu nhỏ biểu đồ thì chữ trong hình cũng nhỏ theo. Hình chi tiết cần một trong ba cách: chạm để mở riêng (mobile.js), bản dọc/đơn giản, hoặc tách thành 2 hình.
- Không xoay nhãn trục x. Bớt tick. Đặt chú thích dưới biểu đồ. Ưu tiên layout cao thay vì rộng.
- Thay hover bằng chạm hoặc slider. Plotly dùng `config={responsive:true}`.

## 3. Quy trình cho mỗi thay đổi giao diện
1. **Usability:** xác định ai dùng trang, trên thiết bị nào, và việc chính họ cần làm. Đối chiếu 10 heuristic của NN/g, nhất là "Visibility of system status", "User control and freedom" (luôn có đường lui về trang chủ) và "Consistency and standards".
2. **Dựng trang:** dùng lại bộ khung ở mục 1, không thêm CSS rời rạc khi lớp chung đã xử lý được.
3. **Kiểm tra tự động**, tất cả phải đạt:
   - `node tools/shot/mobile_audit.mjs <out_dir> <file.html …>`: báo tràn ngang ở 390 px, phần tử vượt màn hình và lỗi JS.
   - `node tools/shot/home_check.mjs <file.html …>`: mỗi trang phải có link trang chủ nhìn thấy ở 1280 px và 390 px.
   - `node tools/shot/shot.mjs <slides.html> <out>`: slide trên máy tính không tràn.
   - `node tools/shot/quiz_check.mjs`, `crawl.mjs`: quiz chạy được, không link hỏng.
4. **Xem ảnh thật:**
   - `node tools/shot/mobile_full.mjs <file> <out.png>` cho toàn trang ở 390 px.
   - `tools/shot/page.mjs <file> <out> dark|light [width]` cho máy tính, ở cả hai theme.
   - Ghép ảnh thành contact sheet, rồi nhìn từng chỗ: nút đè nội dung, chữ quá nhỏ, khối trắng chói ở theme tối, từ bị cắt.
5. Thử bề rộng 320 px cho trang mới (mức của WCAG Reflow) và ngang điện thoại (844×390).
6. Ghi vào báo cáo cho người học: sửa gì, kiểm tra bằng gì, còn gì chưa làm.

## 4. Lỗi đã gặp ở site này (đừng lặp lại)
- **Slide 16:9 trên điện thoại dọc** bị co còn khoảng 0.3 lần, chữ không đọc được. Đã xử lý bằng chế độ đọc, không co canvas.
- **Bảng và `pre` làm rộng cả trang.** Đã xử lý bằng `display:block; overflow-x:auto` cho bảng, `overflow-x:auto` cho `pre`.
- **Phép đo tràn trên mobile bị sai.** Khi trang tràn, trình duyệt mobile nới rộng chính layout viewport, nên `innerWidth` lớn theo. Luôn so với 390 cố định. Đừng coi `overflow` của `body`/`html` là đã "cắt" phần tràn.
- **Link trang chủ nằm trong menu trái** nên bị ẩn trên điện thoại.
- **Notebook do nbconvert sinh không có điều hướng.** `add_nav()` đã xử lý.
- **Nút cố định ở đáy đè lên thanh điểm của quiz.** Nút theme trên mobile đặt `position:absolute` ở góc trên.

## 5. Động lực và ghi nhớ
Mọi thứ nhằm tạo hứng khởi (tiến độ, quiz, thẻ cuối bài, sơ đồ kiến thức, animation): theo skill `learner-engagement`. Lớp giao diện chung: `design-system/ui.css` + `ui.js` + `icons.js` (Lucide, ISC) + `site-data.js` (sinh bởi build_site.py); quyết định đã chốt: `design-system/ui-refresh.md`.
