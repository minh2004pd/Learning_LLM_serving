---
name: slide-visual-designer
description: Use when building or editing slides.html — the dark 16:9 design system (design-system/slides.css + slides.js), layout per teaching purpose, typography limits, speaker notes.
---
# Slide visual designer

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
- Canvas cố định 1280×720; chữ ≥ 14 px; body 20–22 px; tối đa 3–5 ý; mỗi ý ≤ 2 dòng.
- Tiêu đề slide = thông điệp (câu khẳng định), không chỉ là tên chủ đề.
- Chọn layout theo mục đích (layouts.md): concept, figure, steps, compare, code, result, myth, check, summary, checklist… không lặp > 3 slide liền.
- Hình/sơ đồ chiếm ≥ 50% diện tích khi slide có hình. Hình dùng bản `assets/dark/`.
- Slide code: mục tiêu · code chính ≤ 14 dòng (dòng thật từ notebook) · output thật · nhận xét · nhãn "Notebook cell N".
- Slide có số liệu → dòng `.src` ghi nguồn/script. Thuật ngữ mới → giải thích trong câu hoặc `<abbr class="t" title="…">`.
- Mỗi slide có `aside.notes` (giải thích sâu, điều kiện, nguồn) — phím N.
- Tối đa 2 màu nhấn/slide; màu mang nghĩa cố định (theme.md).

## Tooltip thuật ngữ & bẫy đã gặp (Chương 1)
- Dùng hàm `annotate()` + từ điển `TERMS` (mẫu: `lectures/ch01-inference-basics/build_slides.py`): tự gắn tooltip ở **lần đầu mỗi thuật ngữ xuất hiện trên từng slide**. Thêm thuật ngữ mới của chương vào `TERMS`.
- Annotator phải: chèn tooltip SAU khi dò xong (nếu không sẽ dò vào nội dung tooltip → chuỗi rác `layer">KV cache`); khớp theo ranh giới từ (`decode` không khớp trong `decoder`); bỏ qua `pre/code/a/abbr/aside`.
- Phần tử `display:flex` chứa chữ + tooltip (`label`, `.step`, `.bar span`) phải bọc chữ trong 1 `<span>`, nếu không flex nuốt khoảng trắng ("launchkernel").
- Class bố cục dùng tiền tố `l-` (`.slide.l-steps`) — tránh trùng class tiện ích (lỗi: mọi slide hiện slide 13).
- Mẫu tái dùng cho chương mới: copy `build_slides.py` của Chương 1 (IMG chọn bản vẽ tay, `cell_out()` lấy output thật từ notebook, `annotate()`).

## Điện thoại
slides.js tự chuyển sang *chế độ đọc* khi màn hẹp (≤ 760 px) hoặc thấp (≤ 500 px): slide xếp dọc, lưới 1 cột, ghi chú mở dưới mỗi slide. Giữ bố cục bằng các lớp chung (`grid2/grid3/codegrid/row/steps/callout`) để chế độ đọc xử lý được; tránh `width`/`height` cố định trong inline style. Xem skill `ui-ux-designer`.
