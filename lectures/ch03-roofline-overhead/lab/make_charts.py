"""Biểu đồ số liệu Chương 3, đọc thẳng từ results/ (không gõ tay số). Mỗi hình 2 bản: assets/X.svg (sáng),
assets/dark/X.svg (tối, cho slide); có dấu <!-- no-auto-dark --> để tools/make_dark_assets.py bỏ qua.
  uv run python make_charts.py [fig...]
"""
import csv
import io
import json
import pathlib
import re
import statistics
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

CH = pathlib.Path(__file__).resolve().parent.parent
R = CH / "results"
TH = {
    "light": dict(bg="#ffffff", fg="#0f172a", sub="#475569", grid="#e2e8f0", blue="#3478f6", teal="#19a88a", orange="#e8590c", purple="#a855f7", red="#dc2626", gray="#94a3b8"),
    "dark": dict(bg="#111827", fg="#e5e7eb", sub="#9ca3af", grid="#1f2937", blue="#7faaf9", teal="#4fd1b2", orange="#fb923c", purple="#c084fc", red="#f87171", gray="#64748b"),
}
plt.rcParams["font.family"] = "DejaVu Sans"
WANT = set(sys.argv[1:])
BW_GBS = 284.0            # Ch2 lab 1: băng thông VRAM đo được (trung vị)
PEAK_TF = 26.2            # trần lý thuyết BF16 tensor core (cộng dồn FP32): 30 SM × 256 FMA × 2 × 1.703 GHz (sources.md Ch3)


def save(fig, name, th):
    buf = io.StringIO()
    fig.savefig(buf, format="svg", facecolor=TH[th]["bg"], bbox_inches="tight")
    plt.close(fig)
    s = buf.getvalue()
    i = s.index("?>") + 2 if s.startswith("<?xml") else 0
    out = CH / "assets" / ("dark" if th == "dark" else "") / name
    out.parent.mkdir(exist_ok=True)
    out.write_text(s[:i] + "\n<!-- no-auto-dark -->" + s[i:])


def style(ax, t):
    ax.set_facecolor(t["bg"])
    for sp in ax.spines.values():
        sp.set_color(t["grid"])
    ax.tick_params(colors=t["sub"])
    ax.grid(color=t["grid"], lw=0.8, which="both")
    ax.set_axisbelow(True)


def want(n):
    return not WANT or n in WANT


# ---------- fig1: roofline với số đo lab 1 ----------
if want("fig1"):
    rows = list(csv.DictReader((R / "lab1_matmul_roofline.csv").open()))
    ai = [float(r["ai"]) for r in rows]; tf = [float(r["tflops"]) for r in rows]; M = [int(r["M"]) for r in rows]
    tf_max = max(tf)
    for th, t in TH.items():
        fig, ax = plt.subplots(figsize=(10, 4.6), facecolor=t["bg"]); style(ax, t)
        xs = [0.5, 1000]
        ridge = PEAK_TF * 1e12 / (BW_GBS * 1e9)
        ax.plot([xs[0], ridge], [xs[0] * BW_GBS / 1000, PEAK_TF], color=t["blue"], lw=2.2, label=f"trần băng thông: AI × {BW_GBS:.0f} GB/s (Ch2 lab 1)")
        ax.plot([ridge, xs[1]], [PEAK_TF, PEAK_TF], color=t["orange"], lw=2.2, label=f"trần tính: {PEAK_TF} TFLOPS (lý thuyết BF16, whitepaper)")
        ax.axvline(ridge, color=t["sub"], ls=":", lw=1)
        ax.text(ridge * 1.08, 0.35, f"ridge ≈ {ridge:.0f} FLOP/byte", color=t["sub"], fontsize=9.5)
        cols = [t["teal"] if a < ridge else t["purple"] for a in ai]
        ax.scatter(ai, tf, c=cols, s=42, zorder=3, label="số đo: X(M×896) @ W(896×4864), CUDA graph (lab 1)")
        for a, y, m in zip(ai, tf, M):
            if m in (1, 4, 16, 64, 128, 512, 4096):
                ax.annotate(f"M={m}", (a, y), xytext=(4, -12 if m < 128 else 6), textcoords="offset points", fontsize=9, color=t["fg"])
        ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(*xs); ax.set_ylim(0.15, 60)
        ax.set_xlabel("arithmetic intensity (FLOP / byte) — thang log", color=t["sub"])
        ax.set_ylabel("TFLOPS đạt được — thang log", color=t["sub"])
        ax.set_title(f"Roofline của RTX 3060 Laptop: M nhỏ bám trần băng thông, M lớn chạm trần tính (đạt tối đa {tf_max:.1f})",
                     color=t["fg"], loc="left", fontsize=11.5, fontweight="bold")
        ax.legend(fontsize=9, frameon=False, labelcolor=t["fg"], loc="upper left")
        save(fig, "fig1_roofline.svg", th)

# ---------- fig2: timeline 1 bước decode (lab 2, decode_trace.json) ----------
if want("fig2"):
    tr = json.load((R / "decode_trace.json").open())
    ev = tr["traceEvents"] if isinstance(tr, dict) else tr
    X = [e for e in ev if e.get("ph") == "X"]
    starts = sorted(e["ts"] for e in X if e.get("cat") == "cpu_op" and e["name"] == "aten::embedding")
    t0, t1 = starts[0], starts[1]                                   # bước decode thứ nhất
    kern = [(e["ts"], e["dur"]) for e in X if e.get("cat") == "kernel" and t0 <= e["ts"] < t1]
    launch = [(e["ts"], e["dur"]) for e in X if e.get("cat") == "cuda_runtime" and t0 <= e["ts"] < t1 and "Launch" in e["name"]]
    busy = sum(d for _, d in kern); span = t1 - t0
    for th, t in TH.items():
        fig, axs = plt.subplots(2, 1, figsize=(10, 4.1), facecolor=t["bg"], gridspec_kw=dict(height_ratios=[1, 1], hspace=0.8))
        # (a) tổng quan: % thời gian GPU chạy kernel trong mỗi 1 ms (độ rộng thật, không phóng to vạch)
        nb = int(span // 1000) + 1; busy_ms = [0.0] * nb
        for s0, d in kern:
            a, b = s0 - t0, min(s0 - t0 + d, span)
            while a < b:
                k = int(a // 1000); e2 = min(b, (k + 1) * 1000); busy_ms[k] += e2 - a; a = e2
        ax = axs[0]; style(ax, t); ax.grid(axis="x", visible=False)
        ax.bar(range(nb), [v / 10 for v in busy_ms], width=0.9, color=t["blue"])
        ax.set_ylim(0, 100); ax.set_xlim(-0.5, nb - 0.5)
        ax.set_ylabel("GPU bận (%)", color=t["sub"], fontsize=9.5); ax.set_xlabel("ms trong bước decode", color=t["sub"], fontsize=9)
        ax.set_title(f"cả 1 bước decode: {span / 1000:.1f} ms (có profiler) — mỗi cột = % của 1 ms mà GPU đang chạy kernel; trung bình {busy / span * 100:.1f}%",
                     color=t["fg"], loc="left", fontsize=10.5, fontweight="bold")
        # (b) phóng to 1 ms: độ rộng thật
        a, b = t0 + 2000, t0 + 3000
        ax = axs[1]; style(ax, t); ax.grid(False)
        ax.broken_barh([(s0 - a, d) for s0, d in launch if a <= s0 < b], (1.1, 0.8), facecolors=t["orange"])
        ax.broken_barh([(s0 - a, d) for s0, d in kern if a <= s0 < b], (0.0, 0.8), facecolors=t["blue"])
        ax.set_xlim(0, b - a); ax.set_ylim(-0.2, 2.1)
        ax.set_yticks([0.4, 1.5], ["GPU: kernel", "CPU: gửi lệnh"], color=t["fg"], fontsize=9.5)
        ax.set_title("phóng to 1 ms (độ rộng thật): cam = CPU gửi 1 kernel (cudaLaunchKernel); xanh = GPU chạy kernel; khoảng trống = GPU chờ",
                     color=t["fg"], loc="left", fontsize=10, fontweight="bold")
        ax.set_xlabel("µs", color=t["sub"], fontsize=9)
        save(fig, "fig2_decode_timeline.svg", th)
    print(f"fig2: bước decode {span / 1000:.2f} ms, {len(kern)} kernel, GPU bận {busy / span * 100:.1f}%")

# ---------- fig3: TPOT các cấu hình (lab 3) ----------
if want("fig3") and (R / "lab3_decode_speedup.txt").exists():
    txt = (R / "lab3_decode_speedup.txt").read_text()
    eager = float(re.search(r"\(a\).*?TPOT\s+([\d.]+)", txt).group(1)); comp = float(re.search(r"\(b\).*?TPOT\s+([\d.]+)", txt).group(1))
    floors = [float(x) for x in re.findall(r"= ([\d.]+) ms/token", txt)]
    bars = [("eager (mặc định)", eager, "orange"), ("static cache +\ntorch.compile", comp, "teal"),
            (f"giới hạn băng thông\n(284 GB/s đo)", floors[1], "gray"), (f"giới hạn băng thông\n(336 GB/s lý thuyết)", floors[0], "gray")]
    for th, t in TH.items():
        fig, ax = plt.subplots(figsize=(10, 3.4), facecolor=t["bg"]); style(ax, t); ax.grid(axis="y", visible=False)
        for i, (lab, v, c) in enumerate(bars):
            ax.barh(i, v, color=t[c]); ax.text(v + 0.6, i, f"{v:.2f} ms/token", va="center", color=t["fg"], fontsize=10)
        ax.set_yticks(range(len(bars)), [b[0] for b in bars], color=t["fg"], fontsize=9.5); ax.invert_yaxis()
        ax.set_xlim(0, eager * 1.25); ax.set_xlabel("ms / token (batch 1, Qwen2.5-0.5B BF16)", color=t["sub"])
        ax.set_title(f"Bỏ chi phí CPU gửi lệnh: {eager:.1f} → {comp:.1f} ms/token (≈ {eager / comp:.1f}×), còn cách giới hạn băng thông {comp / floors[1]:.1f}×",
                     color=t["fg"], loc="left", fontsize=11, fontweight="bold")
        save(fig, "fig3_tpot.svg", th)

# ---------- fig4: batch (lab 4) ----------
if want("fig4") and (R / "lab4_batch_decode.csv").exists():
    rows = list(csv.DictReader((R / "lab4_batch_decode.csv").open()))
    for th, t in TH.items():
        fig, axs = plt.subplots(1, 2, figsize=(10, 3.7), facecolor=t["bg"])
        for cfg, c in [("eager", "orange"), ("static + compile", "teal")]:
            rr = [r for r in rows if r["config"] == cfg]
            b = [int(r["batch"]) for r in rr]
            axs[0].plot(b, [float(r["tpot_ms"]) for r in rr], "o-", color=t[c], label=cfg)
            axs[1].plot(b, [float(r["tok_per_s"]) for r in rr], "o-", color=t[c], label=cfg)
        for ax, yl, ttl in [(axs[0], "ms / bước decode", "Eager gần như phẳng; compile tăng 2.3× tới b = 64"), (axs[1], "token/s cả batch", "Throughput tăng mạnh theo batch")]:
            style(ax, t); ax.set_xscale("log", base=2); ax.set_xlabel("batch (số request cùng lúc)", color=t["sub"])
            ax.set_ylabel(yl, color=t["sub"]); ax.set_title(ttl, color=t["fg"], loc="left", fontsize=11, fontweight="bold")
            ax.legend(fontsize=9, frameon=False, labelcolor=t["fg"])
        axs[0].set_ylim(0, None); axs[1].set_yscale("log")
        fig.tight_layout()
        save(fig, "fig4_batch.svg", th)

# ---------- fig5: TTFT theo prompt + ITL (lab 5) ----------
if want("fig5") and (R / "lab5_requests.csv").exists():
    rows = list(csv.DictReader((R / "lab5_requests.csv").open()))
    p = [int(r["prompt"]) for r in rows]; ttft = [float(r["ttft_ms"]) for r in rows]; tpot = [float(r["tpot_ms"]) for r in rows]
    for th, t in TH.items():
        fig, axs = plt.subplots(1, 2, figsize=(10, 3.6), facecolor=t["bg"])
        style(axs[0], t); axs[0].scatter(p, ttft, color=t["blue"], s=28)
        axs[0].set_xlabel("độ dài prompt (token)", color=t["sub"]); axs[0].set_ylabel("TTFT (ms)", color=t["sub"])
        axs[0].set_title("TTFT tăng theo độ dài prompt (prefill)", color=t["fg"], loc="left", fontsize=11, fontweight="bold")
        itl = [float(r["itl_ms"]) for r in csv.DictReader((R / "lab5_itl.csv").open())]
        q = statistics.quantiles(itl, n=100, method="inclusive")
        style(axs[1], t); axs[1].hist(itl, bins=60, color=t["teal"])
        for v, lab in [(q[49], "p50"), (q[98], "p99")]:
            axs[1].axvline(v, color=t["orange"], ls="--", lw=1.2); axs[1].text(v + 1.5, axs[1].get_ylim()[1] * 0.85, f"{lab} {v:.1f}", color=t["orange"], fontsize=9.5)
        axs[1].set_xlabel("ITL — khoảng cách giữa 2 token (ms)", color=t["sub"]); axs[1].set_ylabel("số lần", color=t["sub"])
        axs[1].set_title(f"ITL: {len(itl)} mẫu, đuôi dài bên phải", color=t["fg"], loc="left", fontsize=11, fontweight="bold")
        fig.tight_layout()
        save(fig, "fig5_ttft_tpot.svg", th)
print("done:", sorted(WANT) or "all")
