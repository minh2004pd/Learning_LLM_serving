"""Sinh bản nền tối cho hình của một chương (dùng cho slides.html).

  uv run python tools/make_dark_assets.py lectures/ch01-inference-basics

- assets/*.svg   -> assets/dark/*.svg : đảo độ sáng (HLS), giữ tông màu (hue), chữ luôn đủ sáng để đọc.
- results/*.csv có biểu đồ tương ứng -> vẽ lại bằng matplotlib nền tối (results/*_dark.png).
Hình gốc (nền sáng) giữ nguyên cho lecture.html.
"""
import colorsys, pathlib, re, sys

CARD = "#111827"      # nền slide tối — trùng màu .slide trong slides.html
TEXT = "#e5e7eb"      # màu chữ mặc định


def hex2rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def rgb2hex(r, g, b):
    return "#%02x%02x%02x" % tuple(round(max(0, min(1, v)) * 255) for v in (r, g, b))


def dark(color, role):
    """role: 'bg' (nền rect), 'text' (chữ; cả <g> vì fill của <g> chỉ dùng cho chữ bên trong), 'line' (viền, mũi tên)."""
    if not color.startswith("#"):
        return color
    r, g, b = hex2rgb(color)
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    if role == "bg" and l > 0.97:
        return CARD                                   # nền trắng -> nền slide
    if role == "text" and l > 0.9:
        return color                                  # chữ trắng trên ô màu đậm: giữ nguyên
    nl = 1 - l
    if role == "bg":
        nl = 0.10 + 0.80 * nl if l > 0.75 else l      # pastel -> tông tối; màu đậm giữ nguyên
        s = s * 0.75 if l > 0.75 else s
    elif role == "text":
        nl = max(nl, 0.72)                            # chữ luôn sáng
    else:
        nl = max(nl, 0.40)                            # viền đủ thấy trên nền tối
    return rgb2hex(*colorsys.hls_to_rgb(h, nl, s))


def convert_svg(src: str) -> str:
    def tag(m):
        name, attrs = m.group(1), m.group(2)
        role_fill = "text" if name in ("text", "tspan", "g") else ("line" if name == "path" else "bg")
        attrs = re.sub(r'fill="(#[0-9a-fA-F]{3,6})"', lambda a: f'fill="{dark(a.group(1), role_fill)}"', attrs)
        attrs = re.sub(r'stroke="(#[0-9a-fA-F]{3,6})"', lambda a: f'stroke="{dark(a.group(1), "line")}"', attrs)
        return f"<{name}{attrs}>"
    out = re.sub(r"<(\w+)([^<>]*)>", tag, src)
    # chữ không ghi màu sẽ thừa hưởng fill của thẻ <svg>
    return out.replace("<svg ", f'<svg fill="{TEXT}" ', 1)


def dark_chart(chapter: pathlib.Path):
    csv = chapter / "results" / "prefill_decode.csv"
    if not csv.exists():
        return
    import csv as _csv
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    runs = [("script 03 (median 3 lần)", csv, "#7FAAF9")]
    nbcsv = chapter / "results" / "prefill_decode_notebook.csv"
    if nbcsv.exists():
        runs.append(("notebook cell 12 (1 lần)", nbcsv, "#F5A524"))
    plt.style.use("dark_background")
    fig, ax = plt.subplots(1, 2, figsize=(10, 4), facecolor=CARD)
    for name, f, c in runs:
        rows = list(_csv.DictReader(open(f)))
        x = [int(r["prompt_len"]) for r in rows]
        ax[0].plot(x, [float(r["prefill_ms"]) for r in rows], "o-", color=c, label=name)
        ax[1].plot(x, [float(r["decode_ms_per_tok"]) for r in rows], "o-", color=c, label=name)
    ax[0].set(title="Prefill (≈ TTFT)", xlabel="số token prompt (trục log₂)", ylabel="ms", ylim=(0, None))
    ax[1].set(title="Decode: ms mỗi token", xlabel="số token prompt (trục log₂)", ylabel="ms / token", ylim=(0, None))
    ax[1].legend(fontsize=9, loc="lower right")
    for a in ax:
        a.set_facecolor(CARD); a.set_xscale("log", base=2); a.grid(alpha=.2)
    fig.tight_layout()
    fig.savefig(chapter / "results" / "prefill_decode_dark.png", dpi=120, facecolor=CARD)
    print("wrote results/prefill_decode_dark.png (vẽ lại từ prefill_decode.csv)")


if __name__ == "__main__":
    ch = pathlib.Path(sys.argv[1])
    outdir = ch / "assets" / "dark"
    outdir.mkdir(exist_ok=True)
    for f in sorted((ch / "assets").glob("*.svg")):
        if "<!-- no-auto-dark -->" in f.read_text()[:300]:
            print("skip (tự sinh bản tối riêng)", f.name)   # vd heatmap: đảo độ sáng sẽ làm sai thang màu
            continue
        (outdir / f.name).write_text(convert_svg(f.read_text()))
        print("wrote", outdir / f.name)
    dark_chart(ch)
