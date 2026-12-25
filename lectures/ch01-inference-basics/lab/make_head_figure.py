"""Vẽ Hình 'mỗi head nhìn một kiểu' từ số đo thật results/lab7_heads.json (chạy 07_head_patterns.py trước).

  uv run python make_head_figure.py
Ghi assets/fig10_head_patterns.svg (nền sáng, cho lecture), assets/dark/fig10_head_patterns.svg (nền tối, cho slide)
và interactive/attention-heads.html (mô phỏng, từ attention_heads.tpl.html).
Mọi con số trên hình được đọc từ JSON, không gõ tay.
"""
import json
import pathlib
from html import escape

CH = pathlib.Path(__file__).resolve().parent.parent
D = json.loads((CH / "results" / "lab7_heads.json").read_text())
EX = {e["id"]: e for e in D["examples"]}
H = D["heads_found"]

THEMES = {
    "light": dict(bg="#ffffff", text="#0f172a", sub="#475569", grid="#e2e8f0", hi="#e8590c", strong="đậm",
                  ramp=[(0, "#f3f5f8"), (0.25, "#a9c8fb"), (0.6, "#3478f6"), (1, "#14243a")]),
    "dark": dict(bg="#111827", text="#e5e7eb", sub="#9ca3af", grid="#1f2937", hi="#fb923c", strong="sáng",
                 ramp=[(0, "#1a2332"), (0.25, "#1e4b8f"), (0.6, "#3478f6"), (1, "#cfe1ff")]),
}


def lerp(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def color(w, ramp):
    """w ∈ [0, 1] -> màu, nội suy tuyến tính theo các mốc của ramp (thang tuyến tính, không nén)."""
    for (p0, c0), (p1, c1) in zip(ramp, ramp[1:]):
        if w <= p1:
            return lerp(c0, c1, (w - p0) / (p1 - p0))
    return ramp[-1][1]


def head(hname):
    l, h = hname[1:].split("H")
    return int(l), int(h)


def label(t):
    t = t.replace("\n", "⏎").strip() or "␣"
    return escape(t)


def panel(x0, y0, ex, hname, q, cell, title, sub, callout, th):
    L, Hh = head(hname)
    A = ex["attn"][L][Hh]
    toks = ex["tokens"]
    n = len(toks)
    gx, gy = x0 + 74, y0 + 96                     # góc trên-trái lưới
    o = [f'<text x="{x0}" y="{y0}" font-weight="700" font-size="17" fill="{th["text"]}">{title}</text>',
         f'<text x="{x0}" y="{y0 + 20}" font-size="13" fill="{th["sub"]}">{sub}</text>']
    for k, t in enumerate(toks):                   # nhãn cột (token được nhìn) — xoay
        cx = gx + k * cell + cell / 2
        o.append(f'<text transform="translate({cx + 4},{gy - 6}) rotate(-60)" font-size="11.5" '
                 f'fill="{th["hi"] if k == callout[0] else th["sub"]}">{label(t)}</text>')
    for r in range(n):
        o.append(f'<text x="{gx - 6}" y="{gy + r * cell + cell / 2 + 4}" text-anchor="end" font-size="11.5" '
                 f'fill="{th["hi"] if r == q else th["sub"]}" font-weight="{700 if r == q else 400}">{label(toks[r])}</text>')
        for c in range(n):
            if c <= r:
                w = A[r][c] / 100
                o.append(f'<rect x="{gx + c * cell}" y="{gy + r * cell}" width="{cell - 1}" height="{cell - 1}" '
                         f'fill="{color(w, th["ramp"])}"><title>{label(toks[r])} → {label(toks[c])}: {w:.2f}</title></rect>')
            else:                                  # causal: không được nhìn token tương lai
                o.append(f'<rect x="{gx + c * cell}" y="{gy + r * cell}" width="{cell - 1}" height="{cell - 1}" '
                         f'fill="none" stroke="{th["grid"]}" stroke-width="0.6"/>')
    # khung hàng được giải thích + ô đích
    o.append(f'<rect x="{gx - 1}" y="{gy + q * cell - 1}" width="{(q + 1) * cell + 1}" height="{cell + 1}" '
             f'fill="none" stroke="{th["hi"]}" stroke-width="2"/>')
    c = callout[0]
    o.append(f'<rect x="{gx + c * cell - 2}" y="{gy + q * cell - 2}" width="{cell + 3}" height="{cell + 3}" '
             f'fill="none" stroke="{th["hi"]}" stroke-width="3"/>')
    yb = gy + n * cell + 26
    for i, line in enumerate(callout[1]):
        o.append(f'<text x="{x0}" y="{yb + i * 19}" font-size="13.5" fill="{th["text"]}">{line}</text>')
    return o


def build(th):
    W, Hgt = 1280, 600
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {Hgt}" font-family="Inter,Segoe UI,Arial,sans-serif">',
         "<!-- no-auto-dark -->",
         f'<rect width="{W}" height="{Hgt}" fill="{th["bg"]}"/>',
         f'<text x="24" y="32" font-weight="700" font-size="19" fill="{th["text"]}">'
         f'Trọng số attention thật của 3 head trong Qwen2.5-0.5B — mỗi head “nhìn” một kiểu khác nhau</text>',
         f'<text x="24" y="54" font-size="13.5" fill="{th["sub"]}">Ô = trọng số softmax(q·k/√64) — chỉ q và k, chưa nhân v. Hàng = token đang hỏi (query), cột = token được nhìn. '
         f'Ô càng {th["strong"]} = trọng số càng lớn; mỗi hàng cộng lại = 1. Ô trống trên đường chéo: causal.</text>']
    s, r = EX["subject"], EX["repeat"]
    q = s["query"]                                 # vị trí " are"
    LP, HP = head(H["previous_token"]); LS, HS = head(H["subject"]); LI, HI = head(H["induction"])
    w_prev = s["attn"][LP][HP][q][q - 1] / 100
    w_subj = s["attn"][LS][HS][q][s["subject"]] / 100
    cab = s["tokens"].index(" cabinet")
    w_cab = s["attn"][LS][HS][q][cab] / 100
    nw = len(r["tokens"]) // 2
    rq = nw + 3                                    # lần 2 của từ thứ 4 (" music")
    w_ind = r["attn"][LI][HI][rq][4] / 100
    w_first = r["attn"][LI][HI][rq][3] / 100
    t = lambda k, toks: label(toks[k])
    o += panel(24, 92, s, H["previous_token"], q, 23,
               f'① {H["previous_token"]} — nhìn token ngay trước', f'layer {LP}, head {HP}',
               (q - 1, [f'Hàng “{t(q, s["tokens"])}”: {w_prev:.2f} vào “{t(q - 1, s["tokens"])}”',
                        f'gần như mọi hàng: ô {th["strong"]} nằm ngay dưới đường chéo']), th)
    o += panel(444, 92, r, H["induction"], rq, 18,
               f'② {H["induction"]} — induction: chép lại chuỗi lặp', f'layer {LI}, head {HI} · 8 từ lặp lại 2 lần',
               (4, [f'Hàng “{t(rq, r["tokens"])}” (lần 2): {w_ind:.2f} vào “{t(4, r["tokens"])}”',
                    f'= từ đứng SAU “{t(3, r["tokens"])}” ở lần 1']), th)
    o += panel(864, 92, s, H["subject"], q, 23,
               f'③ {H["subject"]} — nhìn về chủ ngữ (chưa chắc)', f'layer {LS}, head {HS}',
               (s["subject"], [f'Hàng “{t(q, s["tokens"])}”: {w_subj:.2f} vào chủ ngữ “{t(s["subject"], s["tokens"])}”,',
                               f'chỉ {w_cab:.2f} vào “{t(cab, s["tokens"])}” dù “{t(cab, s["tokens"])}” gần hơn']), th)
    # thang màu
    x, y = 24, Hgt - 30
    o.append(f'<text x="{x}" y="{y + 12}" font-size="12.5" fill="{th["sub"]}">trọng số</text>')
    for i in range(101):
        o.append(f'<rect x="{x + 62 + i * 2}" y="{y}" width="2.2" height="14" fill="{color(i / 100, th["ramp"])}"/>')
    o.append(f'<text x="{x + 62}" y="{y + 28}" font-size="11.5" fill="{th["sub"]}">0</text>'
             f'<text x="{x + 262}" y="{y + 28}" font-size="11.5" fill="{th["sub"]}" text-anchor="end">1</text>')
    o.append(f'<text x="330" y="{y + 12}" font-size="12.5" fill="{th["sub"]}">'
             f'Cột đầu {th["strong"]} ở ② (8 hàng đầu) và phần lớn hàng ở ③: “attention sink” — token đầu nhận rất nhiều trọng số (xem bài).</text>')
    o.append(f'<text x="{W - 24}" y="{y + 12}" font-size="12" fill="{th["sub"]}" text-anchor="end">'
             f'Số đo trên laptop: lab/07_head_patterns.py (eager, FP32). </text>')
    o.append("</svg>")
    return "\n".join(o)


(CH / "assets" / "fig10_head_patterns.svg").write_text(build(THEMES["light"]))
(CH / "assets" / "dark").mkdir(exist_ok=True)
(CH / "assets" / "dark" / "fig10_head_patterns.svg").write_text(build(THEMES["dark"]))
print("wrote fig10_head_patterns.svg (light + dark)")

# mô phỏng tương tác: nhúng dữ liệu thật vào template (để mở được cả bằng file://, không cần fetch)
tpl = (CH / "lab" / "attention_heads.tpl.html").read_text()
(CH / "interactive" / "attention-heads.html").write_text(
    tpl.replace("/*DATA*/null", json.dumps(D, ensure_ascii=False, separators=(",", ":"))))
print("wrote interactive/attention-heads.html")
