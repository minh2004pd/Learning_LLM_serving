"""Sơ đồ cơ chế Chương 3 (SVG tự vẽ, nền sáng). Bản tối: tools/make_dark_assets.py; vẽ tay: tools/sketch/sketchify.mjs.
Số trên sơ đồ lấy từ results/ (lab 2, 3) — không gõ tay.
  uv run python make_diagrams.py
"""
import pathlib
import re
from html import escape

CH = pathlib.Path(__file__).resolve().parent.parent
A, R = CH / "assets", CH / "results"
INK, SUB = "#0f172a", "#475569"
HEAD = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="14">'
        '<rect width="{w}" height="{h}" fill="#fff"/><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
        'markerHeight="7" orient="auto"><path d="M0,0L10,5L0,10z" fill="#475569"/></marker></defs>')
T = lambda x, y, s, size=14, fill=INK, w=400, anchor="start": f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{anchor}">{escape(s)}</text>'
Rr = lambda x, y, w, h, fill="#f1f5f9", stroke="#94a3b8", rx=6, sw=1.5: f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
AR = lambda x1, y1, x2, y2, c="#475569": f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{c}" stroke-width="1.6" fill="none" marker-end="url(#a)"/>'

l2 = (R / "lab2_decode_profile.txt").read_text()
n_k = int(re.search(r"số kernel GPU mỗi bước\s*:\s*(\d+)", l2).group(1))
nk = f"{n_k:,}".replace(",", " ")
l3 = (R / "lab3_decode_speedup.txt").read_text()
eager = float(re.search(r"\(a\).*?TPOT\s+([\d.]+)", l3).group(1)); comp = float(re.search(r"\(b\).*?TPOT\s+([\d.]+)", l3).group(1))

# ---------- Hình: eager vs CUDA graph ----------
o = [HEAD.format(w=960, h=450), T(20, 30, f"Vì sao CUDA graph nhanh: phần forward chỉ cần 1 lần phát lại thay vì {nk} lệnh gửi kernel", 17, w=700)]
for row, (title, y, graph) in enumerate([("① Eager (mặc định)", 60, False), ("② CUDA graph (torch.compile reduce-overhead + static cache)", 255, True)]):
    o.append(T(20, y + 4, title, 15, INK, 700))
    o.append(T(20, y + 40, "CPU", 13, SUB, 700)); o.append(T(20, y + 100, "GPU", 13, SUB, 700))
    if not graph:
        x = 70
        for k in range(14):
            o.append(Rr(x, y + 22, 26, 26, fill="#fff4ec", stroke="#e8590c", rx=3))
            o.append(Rr(x + 30, y + 82, 6, 26, fill="#3478f6", stroke="#3478f6", rx=1))
            o.append(f'<path d="M{x + 13} {y + 48} L{x + 33} {y + 80}" stroke="#94a3b8" stroke-width="1" fill="none" marker-end="url(#a)"/>')
            x += 58
        o.append(T(70, y + 140, f"mỗi kernel: CPU chạy Python + gửi lệnh (cam) rồi GPU mới chạy (xanh). {nk} kernel/bước, mỗi kernel ~6 µs trên GPU.", 12.5, SUB))
        o.append(T(70, y + 160, f"GPU chờ CPU phần lớn thời gian → {eager:.1f} ms/token (lab 3).", 12.5, "#e8590c", 700))
    else:
        o.append(Rr(70, y + 22, 120, 26, fill="#e6f6f2", stroke="#19a88a", rx=3))
        o.append(T(130, y + 40, "replay(graph)", 12.5, "#0f766e", 700, "middle"))
        o.append(AR(130, y + 48, 160, y + 80))
        xx = 160
        for k in range(14):
            o.append(Rr(xx, y + 82, 6, 26, fill="#3478f6", stroke="#3478f6", rx=1)); xx += 9
        o.append(T(300, y + 100, "… các kernel chạy liền nhau, không chờ CPU", 12.5, SUB))
        o.append(T(70, y + 140, "Lần đầu: chụp lại cả chuỗi kernel của 1 bước decode (cần shape cố định → static cache). Các bước sau: phát lại bằng 1 lệnh.", 12.5, SUB))
        o.append(T(70, y + 160, f"→ {comp:.1f} ms/token (lab 3), gần giới hạn băng thông hơn nhiều. Đổi lại: lần chạy đầu phải biên dịch/chụp (lâu), tốn thêm bộ nhớ.", 12.5, "#0f766e", 700))
o.append(T(20, 438, "Nguồn cơ chế: PyTorch 2.14 docs — CUDA Graphs (“a single call to cudaGraphLaunch”), torch.compile mode=\"reduce-overhead\". Số: lab 2, lab 3.", 11.5, SUB))
o.append("</svg>")
(A / "fig6_cuda_graph.svg").write_text("\n".join(o))

# ---------- Hình: tổng kết chương ----------
o = [HEAD.format(w=960, h=470), T(20, 30, "Chương 3 trong một hình: một phép tính bị giới hạn bởi trần nào?", 17, w=700)]
o.append(Rr(20, 60, 200, 76, fill="#eef4ff", stroke="#3478f6")); o.append(T(120, 92, "Phép tính", 15, INK, 700, "middle"))
o.append(T(120, 114, "FLOP và byte → AI = FLOP/byte", 12, SUB, 400, "middle"))
boxes = [("Trần băng thông", "AI < ridge (~92 FLOP/byte): byte ÷ 284 GB/s", "decode batch nhỏ, GEMV (M = 1)", "#e6f6f2", "#19a88a"),
         ("Trần tính toán", "AI > ridge: FLOP ÷ ~26 TFLOPS", "prefill dài, GEMM lớn (M ≥ 256)", "#f3e8ff", "#a855f7"),
         ("Trần overhead", "CPU gửi lệnh chậm hơn GPU chạy", "eager batch 1: 1 031 kernel nhỏ/bước", "#fff4ec", "#e8590c")]
for i, (a, b, c, fill, stroke) in enumerate(boxes):
    y = 60 + i * 100
    o.append(Rr(300, y, 330, 80, fill=fill, stroke=stroke))
    o.append(T(316, y + 24, a, 14.5, INK, 700)); o.append(T(316, y + 46, b, 12, SUB)); o.append(T(316, y + 66, "ví dụ: " + c, 12, SUB))
    o.append(AR(222, 98, 298, y + 40))
fixes = [("Giảm byte: dtype nhỏ hơn (Ch4),", "tăng batch để dùng chung weights"), ("Dùng tensor core đúng dtype,", "kernel gộp / tối ưu hơn (Ch5)"),
         ("CUDA graph / torch.compile (vLLM),", "engine C/C++ (llama.cpp), batch")]
for i, (a, b) in enumerate(fixes):
    y = 60 + i * 100
    o.append(Rr(700, y + 8, 240, 64, fill="#ffffff", stroke="#cbd5e1"))
    o.append(T(712, y + 34, a, 12.5, INK)); o.append(T(712, y + 54, b, 12.5, INK))
    o.append(AR(632, y + 40, 698, y + 40))
o.append(Rr(20, 370, 920, 80, fill="#f8fafc", stroke="#cbd5e1"))
o.append(T(36, 396, "Đo trước khi tối ưu: profiler (GPU bận bao nhiêu %), roofline (so với 2 trần), TTFT/TPOT/ITL theo phân vị,", 13, INK))
o.append(T(36, 418, "kèm điều kiện GPU (xung nhịp, công suất). Trên laptop này: eager batch 1 → overhead-bound; compile → ~60% băng thông đỉnh.", 13, INK))
o.append(T(36, 440, f"Số: lab 1–5 của chương (eager {eager:.1f} → compile {comp:.1f} ms/token).", 12, SUB))
o.append("</svg>")
(A / "fig7_summary.svg").write_text("\n".join(o))
print("wrote fig6_cuda_graph, fig7_summary")
