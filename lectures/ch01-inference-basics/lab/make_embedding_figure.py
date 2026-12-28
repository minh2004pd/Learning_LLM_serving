"""Vẽ Hình 'embedding → các layer → LM head' từ số đo thật results/lab8_embedding.json (chạy 08_embedding.py trước).

  uv run python make_embedding_figure.py
Ghi assets/fig11_embedding_flow.svg (nền sáng) và assets/dark/fig11_embedding_flow.svg (nền tối, cho slide).
Các con số trên hình đọc từ JSON hoặc từ output lab 8 (id, shape), không bịa.
"""
import json
import pathlib
from html import escape

CH = pathlib.Path(__file__).resolve().parent.parent
D = json.loads((CH / "results" / "lab8_embedding.json").read_text())
NL = len(D["cos_bank"])

T = {
    "light": dict(bg="#ffffff", text="#0f172a", sub="#475569", line="#475569", box="#f1f5f9", boxl="#94a3b8",
                  blue="#3478f6", teal="#19a88a", hi="#e8590c", grid="#e2e8f0", strong="đậm"),
    "dark": dict(bg="#111827", text="#e5e7eb", sub="#9ca3af", line="#9ca3af", box="#1b2433", boxl="#475569",
                 blue="#7faaf9", teal="#4fd1b2", hi="#fb923c", grid="#1f2937", strong="sáng"),
}


def box(x, y, w, h, lines, th, fill=None, stroke=None, bold_first=True):
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{fill or th["box"]}" stroke="{stroke or th["boxl"]}"/>']
    n = len(lines)
    for i, t in enumerate(lines):
        yy = y + h / 2 + (i - (n - 1) / 2) * 17 + 5
        o.append(f'<text x="{x + w / 2}" y="{yy}" text-anchor="middle" font-size="{13.5 if i == 0 else 12}" '
                 f'font-weight="{700 if (i == 0 and bold_first) else 400}" fill="{th["text"] if i == 0 else th["sub"]}">{escape(t)}</text>')
    return o


def arrow(x1, y1, x2, y2, th, color=None):
    return [f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{color or th["line"]}" stroke-width="1.6" fill="none" marker-end="url(#a)"/>']


def chart(x, y, w, h, xs, ys, ymin, ymax, th, title, ylabel, note, color, ticks):
    o = [f'<text x="{x}" y="{y - 30}" font-size="14" font-weight="700" fill="{th["text"]}">{escape(title)}</text>',
         f'<text x="{x}" y="{y - 12}" font-size="12" fill="{th["sub"]}">{escape(note)}</text>']
    px = lambda v: x + (v - xs[0]) / (xs[-1] - xs[0]) * w
    py = lambda v: y + h - (v - ymin) / (ymax - ymin) * h
    for t in ticks:
        o.append(f'<line x1="{x}" x2="{x + w}" y1="{py(t)}" y2="{py(t)}" stroke="{th["grid"]}"/>'
                 f'<text x="{x - 6}" y="{py(t) + 4}" text-anchor="end" font-size="11" fill="{th["sub"]}">{t:g}</text>')
    for t in range(0, xs[-1] + 1, 4):
        o.append(f'<text x="{px(t)}" y="{y + h + 16}" text-anchor="middle" font-size="11" fill="{th["sub"]}">{t}</text>')
    o.append(f'<text x="{x + w / 2}" y="{y + h + 32}" text-anchor="middle" font-size="11.5" fill="{th["sub"]}">số layer đã đi qua (0 = embedding)</text>')
    o.append(f'<text transform="translate({x - 34},{y + h / 2}) rotate(-90)" text-anchor="middle" font-size="11.5" fill="{th["sub"]}">{escape(ylabel)}</text>')
    pts = " ".join(f"{px(a):.1f},{py(b):.1f}" for a, b in zip(xs, ys))
    o.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2.2"/>')
    for a, b in zip(xs, ys):
        o.append(f'<circle cx="{px(a):.1f}" cy="{py(b):.1f}" r="2.6" fill="{color}"><title>{a}: {b:.2f}</title></circle>')
    return o, px, py


def build(th):
    W, H = 1280, 640
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Inter,Segoe UI,Arial,sans-serif">',
         "<!-- no-auto-dark -->",
         f'<rect width="{W}" height="{H}" fill="{th["bg"]}"/>',
         f'<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
         f'<path d="M0,0L10,5L0,10z" fill="{th["line"]}"/></marker>'
         f'<marker id="b" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="14" markerHeight="14" markerUnits="userSpaceOnUse" orient="auto">'
         f'<path d="M0,0L10,5L0,10z" fill="{th["blue"]}"/></marker></defs>',
         f'<text x="24" y="32" font-weight="700" font-size="19" fill="{th["text"]}">Token cuối “ của” đi qua Qwen2.5-0.5B: tra bảng → cộng dần qua 24 layer → so với bảng → đoán token kế</text>']
    y0, hb = 70, 120
    # A: id
    o += box(20, y0 + 25, 92, 70, ["id 59735", "“ của”", "(token cuối)"], th)
    o += arrow(112, y0 + 60, 134, y0 + 60, th)
    # B: bảng embedding
    bx, bw = 136, 176
    o.append(f'<rect x="{bx}" y="{y0}" width="{bw}" height="{hb}" rx="6" fill="{th["box"]}" stroke="{th["boxl"]}"/>')
    for k in range(9):
        yy = y0 + 22 + k * 10
        hl = k == 5
        o.append(f'<rect x="{bx + 10}" y="{yy}" width="{bw - 20}" height="7" rx="2" '
                 f'fill="{th["hi"] if hl else th["grid"]}" opacity="{1 if hl else 0.9}"/>')
    o.append(f'<text x="{bx + bw / 2}" y="{y0 + 14}" text-anchor="middle" font-size="12.5" font-weight="700" fill="{th["text"]}">Bảng embedding</text>')
    o.append(f'<text x="{bx + bw / 2}" y="{y0 + hb + 16}" text-anchor="middle" font-size="11.5" fill="{th["sub"]}">151 936 hàng × 896 số · học khi train</text>')
    o.append(f'<text x="{bx + bw / 2}" y="{y0 + hb + 31}" text-anchor="middle" font-size="11.5" fill="{th["hi"]}">lấy hàng 59735</text>')
    o += arrow(bx + bw, y0 + 60, bx + bw + 22, y0 + 60, th)
    # C: x0
    o += box(bx + bw + 24, y0 + 25, 112, 70, ["x₀: 896 số", "chỉ biết “tôi là", "token nào”"], th)
    # D: residual stream
    sx, ex = bx + bw + 24 + 112, 876
    ys = y0 + 60
    o.append(f'<path d="M{sx} {ys} L{ex} {ys}" stroke="{th["blue"]}" stroke-width="5" fill="none" marker-end="url(#b)"/>')
    o.append(f'<text x="{(sx + ex) / 2}" y="{y0 + hb + 22}" text-anchor="middle" font-size="12" fill="{th["blue"]}">'
             f'“dòng residual”: mỗi layer đọc vector (qua norm), rồi CỘNG kết quả vào — không thay thế</text>')
    for k, (cx, lab) in enumerate([(sx + 66, "layer 1"), (sx + 186, "layer 2"), (sx + 288, "…"), (sx + 368, "layer 24")]):
        if lab == "…":
            o.append(f'<text x="{cx}" y="{ys - 12}" text-anchor="middle" font-size="18" fill="{th["sub"]}">…</text>')
            continue
        o += box(cx - 56, y0 - 2, 112, 40, [lab, "+attention +MLP"], th, stroke=th["blue"])
        # đọc từ dòng residual (norm → khối) rồi cộng kết quả trở lại
        o.append(f'<path d="M{cx - 30} {ys - 4} L{cx - 30} {y0 + 42}" stroke="{th["sub"]}" stroke-width="1.4" marker-end="url(#a)"/>')
        o.append(f'<path d="M{cx + 18} {y0 + 38} L{cx + 18} {ys - 6}" stroke="{th["blue"]}" stroke-width="1.6" marker-end="url(#a)"/>')
        o.append(f'<text x="{cx + 25}" y="{ys - 9}" font-size="14" font-weight="700" fill="{th["blue"]}">+</text>')
    # E: norm
    o += box(880, y0 + 35, 78, 50, ["RMSNorm", "cuối"], th)
    o += arrow(958, y0 + 60, 974, y0 + 60, th)
    # F: LM head = bảng
    o += box(976, y0 + 20, 150, 80, ["LM head", "= CÙNG bảng embedding", "(tie_word_embeddings)", "→ 151 936 logits"], th, stroke=th["teal"])
    o += arrow(1126, y0 + 60, 1146, y0 + 60, th)
    # G: id
    o += box(1148, y0 + 25, 112, 70, ["argmax", "id 128324", "= “ Việt” (kế tiếp)"], th, stroke=th["hi"])
    o.append(f'<text x="1051" y="{y0 + hb + 16}" text-anchor="middle" font-size="11.5" fill="{th["sub"]}">logit = vector cuối · hàng của token</text>')
    o.append(f'<text x="1051" y="{y0 + hb + 31}" text-anchor="middle" font-size="11.5" fill="{th["sub"]}">(tích vô hướng) → token điểm cao nhất thắng</text>')

    # bottom: charts
    xs = list(range(NL))
    c1, _, py1 = chart(80, 330, 330, 210, xs, D["cos_bank"], 0.4, 1.0, th,
                       "① Cùng “ bank”, khác ngữ cảnh", "độ giống (cos)", "“river bank” vs “money in the bank” (cùng vị trí 6)",
                       th["blue"], [0.4, 0.6, 0.8, 1.0])
    o += c1
    lo = min(range(NL), key=lambda l: D["cos_bank"][l])
    o.append(f'<text x="{80 + 10}" y="604" font-size="12" fill="{th["text"]}">0 layer: {D["cos_bank"][0]:.2f} (embedding giống hệt) → '
             f'thấp nhất {D["cos_bank"][lo]:.2f} ở layer {lo}</text>')
    c2, _, _ = chart(520, 330, 330, 210, xs, D["norms_last"], 0, 90, th,
                     "② Độ dài vector của “ của” (token cuối)", "độ dài (norm)", "nhìn chung lớn dần (sau 23 layer; layer 24 đã qua norm cuối)",
                     th["teal"], [0, 30, 60, 90])
    o += c2
    o.append(f'<text x="530" y="604" font-size="12" fill="{th["text"]}">{D["norms_last"][0]:.1f} → {D["norms_last"][-1]:.1f}; '
             f'độ giống với embedding ban đầu chỉ còn {D["cos0_last"][-1]:.2f}</text>')
    # logit lens
    lx = 930
    o.append(f'<text x="{lx}" y="300" font-size="14" font-weight="700" fill="{th["text"]}">③ Đọc thử giữa chừng ra token</text>')
    o.append(f'<text x="{lx}" y="318" font-size="12" fill="{th["sub"]}">(norm cuối + LM head; top-1)</text>')
    for i, r in enumerate(D["lens"]):
        t, p = r["top"][0]
        t = t.replace("\n", "⏎")
        t = (t[:14] + "…") if len(t) > 15 else t
        good = r["layer"] in (0, NL)
        o.append(f'<text x="{lx}" y="{348 + i * 26}" font-size="13" fill="{th["sub"]}">sau {r["layer"]:>2} layer:</text>'
                 f'<text x="{lx + 92}" y="{348 + i * 26}" font-size="13" font-weight="{700 if good else 400}" '
                 f'fill="{th["hi"] if r["layer"] == NL else th["text"]}">“<tspan style="unicode-bidi:isolate">{escape(t)}</tspan>” {p:.2f}</text>')
    o.append(f'<text x="{lx}" y="{348 + len(D["lens"]) * 26 + 4}" font-size="12" fill="{th["sub"]}">prompt này, các layer đã thử: giữa chừng ra token vô nghĩa</text>')
    o.append(f'<text x="{W - 24}" y="{H - 8}" text-anchor="end" font-size="12" fill="{th["sub"]}">Số đo trên laptop: lab/08_embedding.py (FP32). Prompt “Hà Nội là thủ đô của”.</text>')
    o.append("</svg>")
    return "\n".join(o)


(CH / "assets" / "fig11_embedding_flow.svg").write_text(build(T["light"]))
(CH / "assets" / "dark" / "fig11_embedding_flow.svg").write_text(build(T["dark"]))
print("wrote fig11_embedding_flow.svg (light + dark)")


# ---------------- bản cho slide (chỉ nền tối), chữ to: tách 2 hình ----------------
def slide_flow(th):
    W, H = 1200, 430
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Inter,Segoe UI,Arial,sans-serif">',
         f'<rect width="{W}" height="{H}" fill="{th["bg"]}"/>',
         f'<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="12" markerHeight="12" markerUnits="userSpaceOnUse" orient="auto">'
         f'<path d="M0,0L10,5L0,10z" fill="{th["line"]}"/></marker>'
         f'<marker id="b" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="18" markerHeight="18" markerUnits="userSpaceOnUse" orient="auto">'
         f'<path d="M0,0L10,5L0,10z" fill="{th["blue"]}"/></marker></defs>']

    def bx(x, y, w, h, lines, stroke=None):
        r = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{th["box"]}" stroke="{stroke or th["boxl"]}" stroke-width="2"/>']
        n = len(lines)
        for i, t in enumerate(lines):
            yy = y + h / 2 + (i - (n - 1) / 2) * 24 + 7
            r.append(f'<text x="{x + w / 2}" y="{yy}" text-anchor="middle" font-size="{20 if i == 0 else 17}" '
                     f'font-weight="{700 if i == 0 else 400}" fill="{th["text"] if i == 0 else th["sub"]}">{escape(t)}</text>')
        return r

    def ar(x1, x2, y):
        return [f'<path d="M{x1} {y} L{x2} {y}" stroke="{th["line"]}" stroke-width="2" marker-end="url(#a)"/>']

    y, h, cy = 70, 130, 135
    o += bx(10, y, 120, h, ["id 59735", "“ của”", "token cuối"]); o += ar(130, 152, cy)
    # bảng
    o.append(f'<rect x="154" y="{y}" width="180" height="{h}" rx="10" fill="{th["box"]}" stroke="{th["boxl"]}" stroke-width="2"/>')
    o.append(f'<text x="244" y="{y + 26}" text-anchor="middle" font-size="19" font-weight="700" fill="{th["text"]}">Bảng embedding</text>')
    for k in range(7):
        o.append(f'<rect x="170" y="{y + 40 + k * 12}" width="148" height="8" rx="2" fill="{th["hi"] if k == 3 else th["grid"]}"/>')
    o += ar(334, 356, cy)
    o += bx(358, y, 130, h, ["x₀", "896 số", "“tôi là ai”"])
    # dòng residual
    o.append(f'<path d="M488 {cy} L780 {cy}" stroke="{th["blue"]}" stroke-width="7" fill="none" marker-end="url(#b)"/>')
    o += bx(540, y - 40, 190, 64, ["× 24 layer", "+ attention + MLP"], stroke=th["blue"])
    o.append(f'<path d="M575 {cy - 6} L575 {y + 26}" stroke="{th["sub"]}" stroke-width="2" marker-end="url(#a)"/>')
    o.append(f'<path d="M695 {y + 24} L695 {cy - 8}" stroke="{th["blue"]}" stroke-width="2.4" marker-end="url(#a)"/>')
    o.append(f'<text x="560" y="{cy + 34}" font-size="17" fill="{th["sub"]}">đọc</text>'
             f'<text x="680" y="{cy + 34}" font-size="17" font-weight="700" fill="{th["blue"]}">+ cộng</text>')
    o += bx(784, y + 25, 110, 80, ["RMSNorm", "cuối"]); o += ar(894, 914, cy)
    o += bx(916, y, 150, h, ["LM head", "= CÙNG", "bảng embedding"], stroke=th["teal"]); o += ar(1066, 1086, cy)
    o += bx(1088, y, 104, h, ["argmax", "id 128324", "“ Việt”"], stroke=th["hi"])
    notes = [("①", "Tra bảng: lấy hàng 59735 (151 936 hàng × 896 số, học khi train) = one-hot × ma trận."),
             ("②", "Mỗi layer đọc vector (qua norm) rồi CỘNG kết quả vào — không thay vector cũ (residual)."),
             ("③", "Về lại id: logit = vector cuối · từng hàng của chính bảng embedding → token điểm cao nhất.")]
    for i, (k, t) in enumerate(notes):
        o.append(f'<text x="20" y="{262 + i * 44}" font-size="20" fill="{th["text"]}"><tspan font-weight="700" fill="{th["blue"]}">{k}</tspan> {escape(t)}</text>')
    o.append("</svg>")
    return "\n".join(o)


def slide_data(th):
    W, H = 1200, 470
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Inter,Segoe UI,Arial,sans-serif">',
         f'<rect width="{W}" height="{H}" fill="{th["bg"]}"/>']
    xs = list(range(NL))

    def ch(x, ys, ymin, ymax, ticks, color, title, sub, foot):
        y, w, h = 90, 320, 270
        px = lambda v: x + v / (NL - 1) * w
        py = lambda v: y + h - (v - ymin) / (ymax - ymin) * h
        r = [f'<text x="{x - 40}" y="30" font-size="21" font-weight="700" fill="{th["text"]}">{escape(title)}</text>',
             f'<text x="{x - 40}" y="58" font-size="16" fill="{th["sub"]}">{escape(sub)}</text>']
        for t in ticks:
            r.append(f'<line x1="{x}" x2="{x + w}" y1="{py(t)}" y2="{py(t)}" stroke="{th["grid"]}"/>'
                     f'<text x="{x - 8}" y="{py(t) + 6}" text-anchor="end" font-size="16" fill="{th["sub"]}">{t:g}</text>')
        for t in range(0, NL, 6):
            r.append(f'<text x="{px(t)}" y="{y + h + 24}" text-anchor="middle" font-size="16" fill="{th["sub"]}">{t}</text>')
        r.append(f'<text x="{x + w / 2}" y="{y + h + 48}" text-anchor="middle" font-size="16" fill="{th["sub"]}">số layer đã qua</text>')
        r.append(f'<polyline points="{" ".join(f"{px(a):.1f},{py(b):.1f}" for a, b in zip(xs, ys))}" fill="none" stroke="{color}" stroke-width="3"/>')
        r.append(f'<text x="{x - 40}" y="{H - 10}" font-size="17" font-weight="700" fill="{th["text"]}">{escape(foot)}</text>')
        return r

    lo = min(range(NL), key=lambda l: D["cos_bank"][l])
    o += ch(60, D["cos_bank"], 0.4, 1.0, [0.4, 0.7, 1.0], th["blue"], "① cùng “ bank”, 2 câu",
            "độ giống (cos) giữa 2 vector", f'1.00 → {D["cos_bank"][lo]:.2f} (layer {lo}) → {D["cos_bank"][-1]:.2f}')
    o += ch(470, D["norms_last"], 0, 90, [0, 45, 90], th["teal"], "② độ dài vector “ của”",
            "nhìn chung lớn dần", f'{D["norms_last"][0]:.1f} → {D["norms_last"][-1]:.1f}')
    lx = 860
    o.append(f'<text x="{lx}" y="30" font-size="21" font-weight="700" fill="{th["text"]}">③ đọc thử giữa chừng</text>'
             f'<text x="{lx}" y="58" font-size="16" fill="{th["sub"]}">norm cuối + LM head, top-1</text>')
    rows = [r for r in D["lens"] if r["layer"] in (0, 8, 16, 23, NL)]
    for i, r in enumerate(rows):
        t, p = r["top"][0]
        t = t.replace("\n", "⏎"); t = (t[:9] + "…") if len(t) > 10 else t
        o.append(f'<text x="{lx}" y="{110 + i * 48}" font-size="19" fill="{th["sub"]}">sau {r["layer"]} layer</text>'
                 f'<text x="{lx + 135}" y="{110 + i * 48}" font-size="19" font-weight="{700 if r["layer"] in (0, NL) else 400}" '
                 f'fill="{th["hi"] if r["layer"] == NL else th["text"]}">“<tspan style="unicode-bidi:isolate">{escape(t)}</tspan>” {p:.2f}</text>')
    o.append(f'<text x="{lx}" y="{H - 10}" font-size="17" font-weight="700" fill="{th["text"]}">prompt này: giữa chừng vô nghĩa</text>')
    o.append("</svg>")
    return "\n".join(o)


(CH / "assets" / "dark" / "fig11a_slide_flow.svg").write_text(slide_flow(T["dark"]))
(CH / "assets" / "dark" / "fig11b_slide_data.svg").write_text(slide_data(T["dark"]))
print("wrote dark/fig11a_slide_flow.svg + dark/fig11b_slide_data.svg (bản slide, chữ to)")
