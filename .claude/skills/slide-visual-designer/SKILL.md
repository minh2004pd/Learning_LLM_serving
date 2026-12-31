---
name: slide-visual-designer
description: Use when building or editing slides.html — self-study "slidedoc" decks a beginner can read alone (assertion headline, evidence, full-sentence explanation, terms on-slide, how-to-read-figure, takeaway), the dark 16:9 design system (design-system/slides.css + slides.js), layouts, typography, beginner test.
---
# Slide visual designer

> **Deck của khóa học là SLIDEDOC: người học đọc MỘT MÌNH, không có người giảng.** Đọc mục "Slidedoc" ở dưới trước. Các quy tắc "ít chữ" của slide thuyết trình KHÔNG áp dụng ở đây.

Dùng chung: `<link rel="stylesheet" href="../../design-system/slides.css">` + `<script src="../../design-system/slides.js">`. Đọc `design-system/{theme,typography,layouts}.md`.

Khung HTML:
```html
<div id="prog"></div><div id="stage">
  <section class="slide l-LAYOUT"><div class="kicker">PHẦN</div><h2>Thông điệp chính</h2> … <div class="src">nguồn</div>
    <aside class="notes">speaker notes</aside></section> …
</div><div id="notes"></div>
<div id="bar"><a href="../../index.html">Trang chủ</a> · <a href="lecture.html">Bài giảng</a> · <button id="prev">←</button> <button id="next">→</button> · <kbd>N</kbd> notes</div>
```
Quy tắc:
- Canvas cố định 1280×720. Slidedoc: tiêu đề 34 px, giải thích 22 px, ô thuật ngữ / cách đọc hình 18.5 px, nhãn trong hình ≥ 14 px.
- Tiêu đề slide = thông điệp (câu khẳng định), không chỉ là tên chủ đề.
- Chọn layout theo mục đích (layouts.md): concept, figure, steps, compare, code, result, myth, check, summary, checklist… không lặp > 3 slide liền.
- Hình/sơ đồ chiếm ≥ 50% diện tích khi slide có hình. Hình dùng bản `assets/dark/`.
- Slide code: mục tiêu · code chính ≤ 14 dòng (dòng thật từ notebook) · output thật · nhận xét · nhãn "Notebook cell N".
- Slide có số liệu → dòng `.src` ghi nguồn/script. Thuật ngữ mới → giải thích trong câu hoặc `<abbr class="t" title="…">`.
- `aside.notes` chỉ để **đào sâu** (điều kiện đo, phép tính phụ, nguồn). Không bao giờ chứa ý bắt buộc phải biết — người tự học không mở notes.
- Tối đa 2 màu nhấn/slide; màu mang nghĩa cố định (theme.md).

## Tooltip thuật ngữ & bẫy đã gặp (Chương 1)
- Dùng hàm `annotate()` + từ điển `TERMS` (mẫu: `lectures/ch01-inference-basics/build_slides.py`): tự gắn tooltip ở **lần đầu mỗi thuật ngữ xuất hiện trên từng slide**. Thêm thuật ngữ mới của chương vào `TERMS`.
- Annotator phải: chèn tooltip SAU khi dò xong (nếu không sẽ dò vào nội dung tooltip → chuỗi rác `layer">KV cache`); khớp theo ranh giới từ (`decode` không khớp trong `decoder`); bỏ qua `pre/code/a/abbr/aside`.
- Phần tử `display:flex` chứa chữ + tooltip (`label`, `.step`, `.bar span`) phải bọc chữ trong 1 `<span>`, nếu không flex nuốt khoảng trắng ("launchkernel").
- Class bố cục dùng tiền tố `l-` (`.slide.l-steps`) — tránh trùng class tiện ích (lỗi: mọi slide hiện slide 13).
- Mẫu tái dùng cho chương mới: copy `build_slides.py` của Chương 1 (IMG chọn bản vẽ tay, `cell_out()` lấy output thật từ notebook, `annotate()`).

## Điện thoại
slides.js tự chuyển sang *chế độ đọc* khi màn hẹp (≤ 760 px) hoặc thấp (≤ 500 px): slide xếp dọc, lưới 1 cột, ghi chú mở dưới mỗi slide. Giữ bố cục bằng các lớp chung (`grid2/grid3/codegrid/row/steps/callout`) để chế độ đọc xử lý được; tránh `width`/`height` cố định trong inline style. Xem skill `ui-ux-designer`.

## Slidedoc — khuôn chuẩn cho deck tự đọc (đã chốt 2026-12-31, mẫu: `lectures/ch03-roofline-overhead/build_slides.py`)
Nguồn: `knowledge_base/sources.md` → "Thiết kế slide & trình bày để dạy".

**Vì sao:**
- Bằng chứng về slide ít chữ (Mayer, Alley) được đo **khi có người thuyết minh**.
- Mayer: khi người học tự chỉnh nhịp và không có lời nói, chữ in trên slide là cần thiết; hiệu ứng redundancy "diminished or even reversed".
- Duarte (Slidedocs): "require full sentences, because they don't have a presenter to fill in the gaps"; khoảng 100 từ mỗi trang.
- Kosslyn 2012, nguyên tắc Appropriate Knowledge: lỗi "người mới không hiểu gì" là do slide đòi kiến thức chưa dạy.

**Các phần của một slide** (dùng `sd(part, title, ev, ex, lead, take, src, notes, cols)` trong build_slides.py):
1. **Thanh định vị** `.crumb`: "Chương N · tên phần" và "Phần p/P".
2. **Tiêu đề-khẳng định** (`h2`): một câu đầy đủ, tối đa 2 dòng (`text-wrap: balance`), nêu đúng điều cần nhớ.
   - Alley 2006: nhớ ý chính 79% với tiêu đề câu, so với 69% với tiêu đề cụm từ.
   - **Đọc nối các tiêu đề phải ra bản tóm tắt chương.**
3. **Câu dẫn** `.lead` (tùy chọn, 1–2 câu): vì sao slide này cần, nối với slide trước.
4. **Bằng chứng** `.ev` (khoảng 60%): hình, số đo, bảng hoặc phép tính từng bước (`CALC`). Mỗi bằng chứng có nhãn loại: `M_` "đo trên laptop", `S_` "đã xác lập", `E_` "ước tính".
5. **Giải thích** `.ex`: câu đầy đủ, 40–90 từ. Có hình thì kèm **"Cách đọc hình"** (`READ`): trục, đơn vị, mỗi màu là gì, nhìn vào đâu.
6. **Thuật ngữ mới** (`NEW`): **tối đa 2 thuật ngữ mỗi slide**, mỗi thuật ngữ một câu, ngay trên slide. Tooltip `TERMS` chỉ để nhắc lại.
7. **"Nhớ:"** (`take`): một dòng kết luận.
8. **Nguồn** `.src`: link bấm được và script lab.

**Cấu trúc deck:**
1. Slide tiêu đề: câu hỏi gây tò mò bằng một con số thật.
2. **"Trước khi vào bài: N từ khóa, mỗi từ một câu"** (pre-training; Mayer d = 0.78).
3. **5–8 phần**, mở mỗi phần bằng slide `part(n, câu hỏi)` có bản đồ các phần.
4. Mỗi phần đi theo: **vấn đề → số đo / ví dụ cụ thể → cơ chế → xác nhận bằng đo**.
   - Concreteness fading: số thật trước, công thức sau.
   - Khái niệm trừu tượng thì có **so sánh đời thường**, ghi rõ "minh họa ý niệm".
5. Mỗi phần có ít nhất một slide **"Đoán trước"** hoặc **"Tự kiểm tra"**: câu hỏi trước, bấm mới hiện đáp án (retrieval / prediction).
6. Tổng kết gồm: ứng dụng, hiểu sai hay gặp, 3 câu tự kiểm tra, sơ đồ cả chương, 5 điều phải nhớ, checklist.

**Không làm:**
- Ý chính chỉ có trong notes.
- Bullet chỉ có cụm từ.
- Bullet lồng nhiều cấp.
- Slide hơn khoảng 150 từ.
- Mở đầu bằng định nghĩa hay công thức.
- Thuật ngữ chưa giải thích (curse of knowledge).
- Một slide nhiều hơn 2 khái niệm mới.
- Ảnh hay chuyện vui không liên quan (seductive details).

**Kiểm tra (bắt buộc trước khi xuất bản):**
1. `node tools/shot/shot.mjs <slides.html> <out>`: không lỗi.
2. `node tools/shot/slide_fit.mjs <slides.html>` phải báo **"fit: ok"**: nội dung không đè dòng "Nhớ" / nguồn / mép, số lớn không xuống dòng, `pre` không bị cắt.
   `node tools/shot/overlap.mjs <slides.html>` phải báo **"overlap: ok"**: nội dung không đè lên tiêu đề, dòng cuối của tiêu đề không còn lẻ 1 từ.
   `node tools/shot/qa_open.mjs <slides.html>`: mở mọi đáp án "Tự kiểm tra", mọi dòng phải "ok" (không đè "Nhớ"). Bảng chữ dùng `<table class="text">` (cho xuống dòng); hình rất rộng dùng `cols="wide"` (hình trên, giải thích dưới).
3. Xem contact sheet **từng slide**: không trống nửa dưới, tiêu đề không có chữ lẻ dòng.
4. `mobile_audit.mjs`: chế độ đọc trên điện thoại.
5. **Beginner test**: xuất chữ hiển thị của slide (bỏ notes) ra file text, cho một agent đóng vai người mới chỉ đọc file đó. Agent ghi lại từ bị kẹt, bước nhảy logic, và thử tự giải thích 5 ý cốt lõi. Sửa mọi chỗ kẹt rồi mới xuất bản.
