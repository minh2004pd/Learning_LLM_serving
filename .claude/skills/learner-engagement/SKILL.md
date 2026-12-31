---
name: learner-engagement
description: Use when designing anything meant to motivate, engage or help the learner remember — progress, quizzes, review prompts, chapter openings/endings, home page, knowledge (concept) map, animations, "inspiring" visuals. Evidence-based rules from learning psychology plus what backfires; also how to build and update the home-page concept map.
---
# Tạo hứng khởi và giúp nhớ lâu — quy chuẩn có bằng chứng

Mục tiêu: người học **muốn quay lại**, **biết mình tiến bộ**, và **nhớ lâu**. Không dùng mẹo thao túng.
Nguồn đầy đủ (đã kiểm chứng 2026-12-31) nằm trong `knowledge_base/sources.md`:
- "Tâm lý học học tập & động lực"
- "Sơ đồ tư duy / concept map"
- "UI/UX & responsive"

Quyết định thiết kế cụ thể của site: `design-system/ui-refresh.md`.

## 1. Nguyên tắc nền (xếp theo độ mạnh bằng chứng)
| Nguyên tắc | Bằng chứng | Áp dụng trên site |
|---|---|---|
| **Retrieval practice**: tự nhớ lại tốt hơn đọc lại | Mạnh. Roediger & Karpicke 2006; Dunlosky et al. 2013 (utility "high"); Rowland 2014: tự nhớ ra (recall) > nhận ra đáp án (recognition) | Quiz mỗi chương có giải thích. Chương sau thêm câu điền số / ước tính. Sơ đồ có chế độ "Tự kiểm tra" ẩn nhãn |
| **Spacing**: ôn giãn cách | Mạnh. Cepeda 2006 (317 thí nghiệm), Cepeda 2008 | Trang chủ nhắc "Đến lúc ôn lại" khi quiz đã làm ≥ 3 ngày (`quizt:<dir>`) |
| **Feedback nhắm vào bài làm**, không vào con người | Kluger & DeNisi 1996: d = .41 nhưng > 1/3 số can thiệp làm kết quả kém đi; càng nhắm vào "bản thân" càng hại. Wisniewski 2020: d = .48 | Giải thích đúng/sai từng câu, chỉ bước tiếp theo. **Không** "Bạn thật giỏi!" |
| **Prediction / pretest** trước khi xem đáp án | Richland 2009; Brod 2021 (bằng chứng ban đầu) | Slide "Đoán trước", mô phỏng hỏi dự đoán trước khi chạy. Ghi rõ "đoán sai là bình thường" |
| **Self-explanation** | Chi 1994 (mẫu nhỏ); Dunlosky: "moderate" | 3 câu tự giải thích cuối mỗi chương (progress.md) |
| **Curiosity gap**: câu hỏi mở được trả lời trong chương | Loewenstein 1994; Gruber 2014; Kang 2009 (tương quan) | Mỗi chương mở bằng một câu hỏi thật (`hook` trong `chapters.json`). Thẻ cuối bài hiện hook của chương sau. Câu hỏi phải được trả lời, không làm clickbait |
| **Self-determination theory**: autonomy, competence, relatedness | Ryan & Deci 2000; Patall 2008: cho chọn có tác dụng vừa, tốt nhất 2–4 lựa chọn | Tự chọn thứ tự bài giảng / slide / notebook / mô phỏng. Kết quả **đo thật trên máy người học** (competence). Nối với nghề: hành trình → "LLM serving engineer", câu hỏi phỏng vấn |
| **Goal-gradient / tiến độ có ý nghĩa** | Kivetz 2006; Nunes & Drèze 2006 (marketing, chưa kiểm chứng riêng cho học tập) | 3 bước thật mỗi chương: đọc hết bài · làm quiz · đạt ≥ 80%, kèm "còn N bước". Không tiến độ giả, không đếm lượt mở trang |
| **Ovsiankina**: xu hướng quay lại việc dở | Ghibellini & Meier 2025 meta-analysis | Thẻ "Tiếp tục học" (`localStorage.last`). **Zeigarnik ("việc dở nhớ lâu hơn") KHÔNG lặp lại được: không dùng làm lý do** |
| **Peak-end**: kết thúc đáng nhớ | Kahneman 1993 (trải nghiệm cảm xúc; áp dụng vào học tập là **suy luận**) | Quiz kết bằng thẻ kết quả: vòng điểm, câu sai để xem lại, rồi bước tiếp theo. Bài giảng kết bằng thẻ: kết quả đo nổi bật, các bước đã xong, hook chương sau |
| **Coherence / seductive details** | Mayer 2024; Rey 2012: hại ở mức vừa cho transfer | Không hình, icon hay giai thoại trang trí trong vùng nội dung. Chuyện ngoài lề để trong hộp ghi rõ "Ngoài lề" |
| **Signaling** | Alpizar 2020 d = .38; Mayer 2023 d = .70 khi dùng ít | Callout có icon để phân loại. Mũi tên, khung chỉ đúng chỗ đang giảng |
| **Aesthetic-usability** | Kurosu 1995; Tractinsky 2000; NN/g: cái đẹp có thể che lỗi | Gọn, đẹp, nhất quán, nhưng **vẫn test usability trên điện thoại** (skill `ui-ux-designer`) |

## 2. Không làm (có bằng chứng phản tác dụng)
1. **Phần thưởng kiểm soát**: XP cho việc mở trang, huy hiệu không gắn năng lực, bảng xếp hạng, streak có cảnh báo mất chuỗi. Deci, Koestner & Ryan 1999: phần thưởng khi hoàn thành d = −0.36 với động lực tự thân. Silverman & Barasch 2023 viết về streak.
   - Nếu có lịch sử học: chỉ ghi nhận, không phạt khi nghỉ.
2. **Khen con người, khẩu hiệu mindset**: Mueller & Dweck 1998. Hiệu ứng mindset gần 0 theo Macnamara & Burgoyne 2023 và Sisk 2018.
3. **Pháo giấy, animation nền, parallax, particle, gradient chuyển động**: NN/g ghi "gratuitous animations distract"; WCAG 2.3.3.
4. **Đọc lại / highlight thay cho tự kiểm tra**: Dunlosky xếp hai cách này "low". "Thấy dễ" không có nghĩa là đã học được (Bjork).
5. **Dùng hiệu ứng yếu như sự thật**: Zeigarnik, mindset. Peak-end và goal-gradient cho việc học chỉ là suy luận, phải ghi rõ như vậy.
6. **Khóa nội dung**, ép thứ tự, chữ "BẮT BUỘC".

## 3. Chuyển động
- Chỉ dùng để giải thích (token sinh từng cái, cache lớn dần) hoặc phản hồi thao tác.
- Thời lượng 100–300 ms, riêng thay đổi lớn tối đa 600 ms (NN/g *animation duration*). Chạy một lần, không lặp.
- Chỉ animate `transform` / `opacity`. Tắt hết khi `prefers-reduced-motion: reduce`.
- Animation `fill-mode` dùng `backwards`, **không** dùng `both`/`forwards`. Nếu giữ opacity cuối, animation sẽ đè các trạng thái làm mờ / nổi bật sau đó (lỗi đã gặp ở sơ đồ).

## 4. Sơ đồ kiến thức trên trang chủ (concept map)
**Vì sao là concept map, không phải mind map:** mỗi mũi tên có nhãn, đọc thành một mệnh đề (Novak & Cañas). Như vậy người học phải nói ra *quan hệ*, không chỉ liệt kê từ khóa.

**Bằng chứng:**
- Nesbit & Adesope 2006: xem bản đồ làm sẵn tốt hơn chút so với đọc văn bản hay outline.
- Schroeder 2018: tự xây bản đồ g = .72, xem bản đồ g = .43, ở đại học g = .32.
- Karpicke & Blunt 2011: retrieval > concept mapping.
- Vì vậy bản đồ là **khung tổng hợp** kèm chế độ tự kiểm tra, không phải công cụ ghi nhớ chính.

**File:**
- `curriculum/knowledge_map.json`: nguồn duy nhất cho nội dung.
- `design-system/kmap.js` + `kmap.css`: phần vẽ.
- `design-system/vendor/rough.min.js`: Rough.js 4.6.6, MIT.
- `tools/build_site.py` nhúng bản đồ (chỉ chương đã xuất bản), sinh bản danh sách và **kiểm tra mọi `anchor` có thật trong bài giảng**.

**Quy tắc nội dung** (bắt buộc khi thêm chương):
1. Giữ focus question: "Điều gì quyết định tốc độ và bộ nhớ khi một LLM sinh token?". Chỉ đổi khi đổi giai đoạn lớn.
2. **4–6 khái niệm mỗi chương**. Tổng hiện đang 15–25 (Novak). Khi vượt khoảng 30 thì chỉ vẽ giai đoạn hiện tại và gộp các giai đoạn cũ.
3. Mỗi link là một mệnh đề `A —nhãn→ B`.
   - Nhãn là động từ 1–4 từ, cụ thể; không dùng "liên quan".
   - **Mỗi mệnh đề phải đúng theo bài giảng.** Số liệu trong `def` lấy từ lab hoặc bài, không bịa.
4. Mỗi chương mới phải có **≥ 2 cross-link** (`"cross": true`) nối về chương cũ. Đây là chỗ hiểu sâu (Novak: "creative leaps").
5. `type`: `concept` = chữ nhật, `qty` = lục giác (đại lượng / số đo, chữ mono), `tech` = viên thuốc (kỹ thuật / công cụ). Màu theo chương `c1…c6`. Có chú giải (legend).
6. `def`: 1 câu, ≤ 120 ký tự. `anchor`: id của `<h2>`/`<h3>` trong `lecture.html`; thiếu thì thêm `id` vào bài.

**Bố cục** (đặt tay, viewBox 1200 × y 118–718):
- Mỗi chương một cột rộng 380 px: `chapters[k].x` = tâm cột (200, 600, 1000…).
- Khái niệm xếp 2 cột con lệch nhau, hàng cách khoảng 110 px, y từ 230 tới 590.
- Link ngắn nằm ngang thì nhãn tự đặt lên trên.
- Link dài giữa các chương dùng `curve` (âm = cong lên, dương = cong xuống) để không cắt qua nút.
- **Luôn chụp màn hình và xem lại**: nhãn bị che, đường cắt qua nút, các cột chồng nhau.

**Tương tác:**
- Bấm hoặc Enter trên khái niệm: hiện định nghĩa ngay cạnh nút (spatial contiguity), link "Đọc mục này", làm mờ phần không liên quan.
- Ô định nghĩa **không được che nút hay nhãn đang nổi bật**: `place()` thử 10 vị trí quanh nút và chọn chỗ chồng ít nhất. Có nút ▾/▸ thu gọn thành chip tên; trạng thái thu gọn được nhớ (`localStorage["kmap:tipmin"]`).
- Bấm tên chương: làm nổi bật cả chương.
- Nhãn liên kết chéo ẩn mặc định cho đỡ rối. Chúng hiện khi chọn một đầu mũi tên, hoặc khi bật "Hiện nhãn liên kết chéo".
- "Tự kiểm tra": ẩn mọi nhãn thành "?", bấm để lật.
- Esc để bỏ chọn.
- Hình vẽ hiện dần một lần, ≤ 600 ms.

**Nét vẽ tay:**
- Chỉ khung và mũi tên dùng Rough.js. **Chữ là `<text>` thường, sắc nét.** Wood et al. 2012: nét vẽ tay làm giảm độ chính xác khi đọc, nhưng có thể tăng hứng thú.
- `seed` cố định để hình không rung khi vẽ lại.
- Màu đặt bằng CSS: `.f` là nét gạch (hachure), `.fs` là tô đặc. Nhờ vậy đổi theme không cần vẽ lại.
- Không để kích thước hay diện tích nút mang ý nghĩa số liệu.

**Điện thoại và truy cập:**
- ≤ 720 px: ẩn sơ đồ, hiện bản danh sách. Mỗi chương là một accordion, chương mới nhất mở sẵn.
- Bản danh sách luôn có trong HTML, làm mô tả dài cho trình đọc màn hình (W3C *complex images*).

## 5. Checklist khi thêm một chương
- [ ] `chapters.json`:
  - `hook`: câu hỏi mở thật, trùng câu hỏi ở slide tiêu đề.
  - `highlight`: một kết quả **đo thật**, có `value`, `text` và `src` (lab).
- [ ] `knowledge_map.json`: 4–6 khái niệm và ≥ 2 cross-link. Mọi mệnh đề khớp bài, anchor có thật. Build sẽ báo lỗi nếu thiếu anchor.
- [ ] Quiz có giải thích cho từng phương án. Có ít nhất 2 câu tự nhớ ra hoặc ước tính.
- [ ] Bài giảng có slide hoặc mục "Đoán trước" và 3 câu tự giải thích.
- [ ] Chụp trang chủ (sơ đồ sáng/tối, điện thoại 390 px), thẻ cuối bài và thẻ kết quả quiz. Chạy `mobile_audit.mjs`, `home_check.mjs`, `crawl.mjs`.
