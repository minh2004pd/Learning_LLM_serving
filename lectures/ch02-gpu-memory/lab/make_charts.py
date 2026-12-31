"""Biểu đồ số liệu Chương 2, đọc thẳng từ results/ (không gõ tay số). Mỗi hình có 2 bản: assets/X.svg (sáng) và
assets/dark/X.svg (tối, cho slide). Có dấu <!-- no-auto-dark --> để tools/make_dark_assets.py không đảo màu lại.
  uv run python make_charts.py
"""
import csv
import io
import pathlib
import re
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

CH = pathlib.Path(__file__).resolve().parent.parent
R = CH / "results"
FAST = 5632                                         # lab 1: mốc cuối còn nhanh (MiB)
TH = {
    "light": dict(bg="#ffffff", fg="#0f172a", sub="#475569", grid="#e2e8f0", c=["#94a3b8", "#3478f6", "#19a88a", "#e8590c", "#a855f7", "#cbd5e1"], warn="#dc2626"),
    "dark": dict(bg="#111827", fg="#e5e7eb", sub="#9ca3af", grid="#1f2937", c=["#64748b", "#7faaf9", "#4fd1b2", "#fb923c", "#c084fc", "#334155"], warn="#f87171"),
}
plt.rcParams["font.family"] = "DejaVu Sans"


def save(fig, name, th):
    buf = io.StringIO()
    fig.savefig(buf, format="svg", facecolor=TH[th]["bg"], bbox_inches="tight")
    plt.close(fig)
    s = buf.getvalue()
    i = s.index("?>") + 2 if s.startswith("<?xml") else 0      # chèn dấu ngay sau dòng <?xml …?> (trong 300 ký tự đầu)
    s = s[:i] + "\n<!-- no-auto-dark -->" + s[i:]
    out = CH / "assets" / ("dark" if th == "dark" else "") / name
    out.parent.mkdir(exist_ok=True)
    out.write_text(s)


def style(ax, t):
    ax.set_facecolor(t["bg"])
    for sp in ax.spines.values():
        sp.set_color(t["grid"])
    ax.tick_params(colors=t["sub"])
    ax.grid(axis="y", color=t["grid"], lw=0.8)
    ax.set_axisbelow(True)


# ---------- Hình: VRAM gồm những gì (lab 2) ----------
txt = (R / "lab2_breakdown.txt").read_text()
def row(prefix):
    line = next(l for l in txt.splitlines() if l.startswith(prefix))
    nums = [float(x) for x in re.findall(r"(?:nvidia-smi|dùng|reserved|allocated|allocated)\s+(\d+)", line)]
    return dict(zip(["smi", "used", "reserved", "allocated", "peak"], nums))
s2, s3 = row("2. sau phép matmul"), row("3. nạp weights")
full = row("4. prefill 2048 token, logits MỌI")
last = row("4. prefill 2048 token, logits chỉ")
kv = float(re.search(r"KV cache ([\d.]+) MiB", txt).group(1))
BASE = int(re.search(r"nvidia-smi báo đã dùng (\d+) MiB", txt).group(1))     # mốc gốc trước khi chạy (0 ở lần đo này)
lg_full = float(re.findall(r"logits ([\d.]+) MiB", txt)[0])
weights = s3["allocated"] - s2["allocated"]
def parts(r, lg):
    other = r["allocated"] - weights - kv - lg              # cuBLAS workspace, input ids, buffers nhỏ
    return [("CUDA context + thư viện", r["smi"] - BASE - r["reserved"]), ("weights BF16", weights), ("KV cache", kv),
            ("logits", lg), ("khác (cuBLAS workspace…)", other), ("cache trống của PyTorch", r["reserved"] - r["allocated"])]
bars = [("prefill 2048 token\nlogits MỌI vị trí", parts(full, lg_full)), ("prefill 2048 token\nlogits chỉ vị trí cuối", parts(last, 0.3))]
for th, t in TH.items():
    fig, ax = plt.subplots(figsize=(10, 3.4), facecolor=t["bg"]); style(ax, t); ax.grid(axis="x", color=t["grid"]); ax.grid(axis="y", visible=False)
    for i, (lab, ps) in enumerate(bars):
        x = 0
        for k, (name, v) in enumerate(ps):
            ax.barh(i, v, left=x, color=t["c"][k], edgecolor=t["bg"], label=name if i == 0 else None)
            if v > 90:
                ax.text(x + v / 2, i, f"{v:.0f}", ha="center", va="center", color="#ffffff" if k in (1, 2, 3, 4) else t["fg"], fontsize=10)
            x += v
        ax.text(x + 20, i, f"= {x:.0f} MiB (nvidia-smi)", va="center", color=t["fg"], fontsize=10)
    ax.set_yticks(range(len(bars)), [b[0] for b in bars], color=t["fg"])
    ax.invert_yaxis(); ax.set_xlim(0, 2400); ax.set_xlabel("MiB", color=t["sub"])
    ax.set_title("VRAM của 1 tiến trình chạy Qwen2.5-0.5B (đo lab 2)", color=t["fg"], loc="left", fontsize=12, fontweight="bold")
    ax.legend(ncol=3, fontsize=9, frameon=False, labelcolor=t["fg"], loc="upper center", bbox_to_anchor=(0.5, -0.22))
    save(fig, "fig3_vram_parts.svg", th)

# ---------- Hình: tràn sang RAM (lab 1) ----------
ov = list(csv.DictReader((R / "lab1_oversubscribe.csv").open()))
xs = [int(r["allocated_mib"]) for r in ov]; ys = [float(r["block_gbps"]) for r in ov]
import statistics
fast_med = statistics.median(y for y in ys if y > 100); slow = statistics.median(y for x, y in zip(xs, ys) if x >= 6144)   # như lab 1: > total_memory (6143.6 MiB)
for th, t in TH.items():
    fig, ax = plt.subplots(figsize=(10, 3.6), facecolor=t["bg"]); style(ax, t)
    ax.semilogy(xs, ys, "o-", color=t["c"][1], ms=4)
    ax.axvline(6144, color=t["sub"], ls="--", lw=1); ax.text(6200, 120, "tổng VRAM\n6 144 MiB", color=t["sub"], fontsize=9)
    ax.axvspan(FAST, xs[-1] + 200, color=t["warn"], alpha=0.10)
    ax.text(7400, 9, f"tràn sang RAM\n~{slow:.1f} GB/s (trung vị)", color=t["warn"], fontsize=10)
    ax.text(600, 330, f"trong VRAM: ~{fast_med:.0f} GB/s (trung vị)", color=t["c"][1], fontsize=10)
    ax.set_xlabel("tổng VRAM đã xin (MiB)", color=t["sub"]); ax.set_ylabel("băng thông của khối vừa xin (GB/s, thang log)", color=t["sub"])
    ax.set_ylim(2, 600)
    ax.set_title(f"Xin 9 GiB trên GPU 6 GiB: không báo OOM, nhưng phần vượt chậm ≈ {fast_med / slow:.0f} lần (đo lab 1)", color=t["fg"], loc="left", fontsize=12, fontweight="bold")
    save(fig, "fig4_oversubscribe.svg", th)

# ---------- Hình: đỉnh prefill theo độ dài prompt (lab 4, model 0.5B) ----------
pk = [r for r in csv.DictReader((R / "lab4_prefill_peak.csv").open()) if r["status"] == "ok" and "0.5B" in r["model"]]
names = [("weights_mib", "weights"), ("kv_mib", "KV cache"), ("temp_mib", "phần tạm (activation)"), ("logits_mib", "logits")]
for th, t in TH.items():
    fig, ax = plt.subplots(figsize=(10, 3.9), facecolor=t["bg"]); style(ax, t)
    labels = []
    for i, r in enumerate(pk):
        b = 0
        for k, (col, nm) in enumerate(names):
            v = float(r[col]); ax.bar(i, v, bottom=b, color=t["c"][[1, 2, 4, 3][k]], edgecolor=t["bg"], label=nm if i == 0 else None); b += v
        ax.text(i, b + 60, f"{float(r['peak_mib']):.0f}", ha="center", color=t["fg"], fontsize=9)
        labels.append(f"{int(r['prompt']) // 1024}k\n{'cuối' if r['logits'] == 'cuối' else 'mọi vị trí'}")
    ax.axhline(FAST, color=t["warn"], ls="--", lw=1.2); ax.text(len(pk) - 0.6, FAST + 100, "VRAM nhanh ≈ 5 632 MiB (lab 1)", color=t["warn"], fontsize=9, ha="right")
    ax.set_xticks(range(len(pk)), labels, color=t["sub"]); ax.set_ylabel("đỉnh VRAM lúc prefill (MiB)", color=t["sub"]); ax.set_ylim(0, 7300)
    ax.annotate("mọi vị trí: tím vẫn có, chỉ 12–35 MiB (≈ 3–6 KiB/token)\nđỉnh rơi vào lúc tạo logits, khi phần tạm\ncủa các layer đã giải phóng (lab 4b)",
                xy=(4.0, 1030), xytext=(3.55, 4250), fontsize=9, color=t["c"][4],
                arrowprops=dict(arrowstyle="->", color=t["c"][4], lw=1))
    ax.set_title("Qwen2.5-0.5B: đỉnh VRAM lúc prefill theo độ dài prompt (đo lab 4)", color=t["fg"], loc="left", fontsize=12, fontweight="bold")
    ax.legend(ncol=4, fontsize=9, frameon=False, labelcolor=t["fg"], loc="upper left")
    save(fig, "fig5_prefill_peak.svg", th)

# ---------- Hình: tràn làm chậm (lab 5, model 1.5B) ----------
sp = list(csv.DictReader((R / "lab5_spill.csv").open()))
n = [int(r["prompt"]) for r in sp]; ms1k = [int(r["ms"]) / int(r["prompt"]) * 1024 for r in sp]; pkm = [int(r["peak_mib"]) for r in sp]
for th, t in TH.items():
    fig, ax = plt.subplots(figsize=(10, 3.7), facecolor=t["bg"]); style(ax, t)
    cols = [t["warn"] if p > FAST else t["c"][1] for p in pkm]
    ax.plot(n, ms1k, "-", color=t["sub"], lw=1); ax.scatter(n, ms1k, c=cols, s=40, zorder=3)
    for x, y, p in zip(n, ms1k, pkm):
        ax.text(x, y + 25, f"{p:,}", ha="center", fontsize=8.5, color=t["warn"] if p > FAST else t["sub"])
    ax.set_xlabel("độ dài prompt (token)", color=t["sub"]); ax.set_ylabel("ms cho mỗi 1 024 token", color=t["sub"])
    ax.set_ylim(0, max(ms1k) * 1.2)
    ax.set_title("Qwen2.5-1.5B: vượt VRAM nhanh → mỗi token chậm hẳn (đo lab 5)", color=t["fg"], loc="left", fontsize=12, fontweight="bold")
    ax.text(0.01, 0.96, "số trên điểm = đỉnh VRAM (MiB); đỏ = vượt 5 632 MiB", transform=ax.transAxes, va="top", color=t["sub"], fontsize=9.5)
    save(fig, "fig6_spill.svg", th)
print("wrote fig3_vram_parts, fig4_oversubscribe, fig5_prefill_peak, fig6_spill (light + dark)")
