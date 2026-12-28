"""Sơ đồ cơ chế Chương 2 (SVG tự vẽ, nền sáng). Bản tối: tools/make_dark_assets.py; bản vẽ tay: tools/sketch/sketchify.mjs.
Số trên sơ đồ lấy từ: get_device_properties (lab 1), whitepaper GA102 / bảng compute capability (sources.md Ch2),
torch.finfo (lab 3), lab 6 (phân mảnh).
  uv run python make_diagrams.py
"""
import csv
import pathlib
import statistics
from html import escape

A = pathlib.Path(__file__).resolve().parent.parent / "assets"
_ov = list(csv.DictReader((A.parent / "results" / "lab1_oversubscribe.csv").open()))
FAST_GBS = statistics.median(float(r["block_gbps"]) for r in _ov if float(r["block_gbps"]) > 100)
SLOW_GBS = statistics.median(float(r["block_gbps"]) for r in _ov if int(r["allocated_mib"]) >= 6144)   # như lab 1
INK, SUB, LINE = "#0f172a", "#475569", "#475569"
HEAD = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="14">'
        '<rect width="{w}" height="{h}" fill="#fff"/><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
        'markerHeight="7" orient="auto"><path d="M0,0L10,5L0,10z" fill="#475569"/></marker></defs>')


def T(x, y, s, size=14, fill=INK, w=400, anchor="start"):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{anchor}">{escape(s)}</text>'


def R(x, y, w, h, fill="#f1f5f9", stroke="#94a3b8", rx=8, sw=1.5):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'


def AR(x1, y1, x2, y2, color=LINE, sw=1.6, dash=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{color}" stroke-width="{sw}" fill="none"{d} marker-end="url(#a)"/>'


# ---------------- Hình 1: GPU đọc dữ liệu từ đâu ----------------
o = [HEAD.format(w=960, h=560), T(20, 30, "GPU có bộ nhớ riêng: dữ liệu đi VRAM → L2 → SM (RTX 3060 Laptop)", 17, w=700)]
o.append(R(20, 50, 640, 330, fill="#f8fafc", stroke="#64748b", rx=14))
o.append(T(36, 74, "Chip GPU (GA106, Ampere, CC 8.6)", 14, SUB, 700))
for i in range(5):
    x = 40 + i * 122
    o.append(R(x, 88, 108, 118, fill="#eef4ff", stroke="#3478f6"))
    o.append(T(x + 54, 110, f"SM {i}" if i < 4 else "… SM 29", 14, INK, 700, "middle"))
    for j, s in enumerate(["128 CUDA core", "4 tensor core", "thanh ghi 256 KB", "L1/shared 128 KB"]):
        o.append(T(x + 54, 132 + j * 18, s, 11.5, SUB, 400, "middle"))
o.append(T(644, 74, "30 SM chạy song song · mỗi SM chạy nhiều warp (nhóm 32 thread)", 12, SUB, 400, "end"))
for i in range(5):
    o.append(AR(94 + i * 122, 268, 94 + i * 122, 210, "#3478f6"))
o.append(R(40, 270, 600, 44, fill="#e6f6f2", stroke="#19a88a"))
o.append(T(340, 297, "L2 cache — 3 MiB, dùng chung cho cả 30 SM", 14, INK, 700, "middle"))
o.append(T(350, 350, "dữ liệu đi lên", 12, SUB))
o.append(R(40, 400, 600, 70, fill="#fff4ec", stroke="#e8590c", sw=2))
o.append(T(340, 428, "VRAM (GDDR6) — 6 GiB, nằm cạnh chip", 15, INK, 700, "middle"))
o.append(T(340, 452, f"lý thuyết 336 GB/s · đo được ~{FAST_GBS:.0f} GB/s (lab 1) · chứa weights, KV cache, activation", 12.5, SUB, 400, "middle"))
o.append(AR(340, 398, 340, 318, "#e8590c", 2.2))
o.append(R(720, 400, 220, 70, fill="#f1f5f9", stroke="#94a3b8"))
o.append(T(830, 428, "RAM hệ thống (CPU)", 15, INK, 700, "middle"))
o.append(T(830, 452, "WSL: 7.6 GB", 12.5, SUB, 400, "middle"))
o.append('<defs><marker id="r" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="#dc2626"/></marker></defs>')
o.append('<path d="M664 372 L830 372 L830 396" stroke="#dc2626" stroke-width="2.2" stroke-dasharray="6 4" fill="none" marker-start="url(#r)" marker-end="url(#r)"/>')
o.append(T(940, 492, f"PCIe (chip GPU ↔ RAM): ~{SLOW_GBS:.1f} GB/s khi tràn (lab 1)", 12.5, "#dc2626", 700, "end"))
o.append(R(690, 60, 250, 300, fill="#ffffff", stroke="#cbd5e1"))
o.append(T(706, 86, "Càng xa SM: càng to, càng chậm", 14, INK, 700))
for j, (a, b) in enumerate([("thanh ghi", "256 KB / SM"), ("L1 / shared", "128 KB / SM"), ("L2", "3 MiB / cả chip"),
                            ("VRAM", f"6 GiB · ~{FAST_GBS:.0f} GB/s"), ("RAM qua PCIe", f"~{SLOW_GBS:.1f} GB/s")]):
    o.append(T(706, 120 + j * 44, a, 13.5, INK, 700)); o.append(T(706, 138 + j * 44, b, 12.5, SUB))
o.append(T(20, 536, "Nguồn: get_device_properties (30 SM, L2 3 MiB) · whitepaper GA102 (cấu trúc SM GA10x) · số GB/s: lab 1 trên máy này", 11.5, SUB))
o.append("</svg>")
(A / "fig1_gpu_memory.svg").write_text("\n".join(o))

# ---------------- Hình 2: dtype = dấu + mũ + mantissa ----------------
fmts = [("FP32", 8, 23, "4 byte", "3.4e38", "1.2e-7"), ("TF32 *", 8, 10, "trong tensor core", "3.4e38", "9.8e-4"),
        ("FP16", 5, 10, "2 byte", "65 504", "9.8e-4"), ("BF16", 8, 7, "2 byte", "3.4e38", "7.8e-3"),
        ("FP8 E4M3 **", 4, 3, "1 byte", "448", "0.125"), ("FP8 E5M2 **", 5, 2, "1 byte", "57 344", "0.25")]
cw = 15
o = [HEAD.format(w=1000, h=460), T(20, 30, "Một số được lưu bằng: 1 bit dấu + bit mũ (khoảng giá trị) + bit mantissa (độ mịn)", 17, w=700)]
o.append(T(150, 58, "bit", 12, SUB))
o.append(T(800, 58, "lớn nhất", 12.5, SUB, 700)); o.append(T(890, 58, "bước quanh 1", 12.5, SUB, 700))
for r, (name, e, m, by, mx, eps) in enumerate(fmts):
    y = 72 + r * 50
    o.append(T(20, y + 20, name, 14.5, INK, 700)); o.append(T(20, y + 38, by, 11.5, SUB))
    x = 150
    for k, (n, col) in enumerate([(1, "#94a3b8"), (e, "#3478f6"), (m, "#19a88a")]):
        for _ in range(n):
            o.append(f'<rect x="{x}" y="{y + 4}" width="{cw - 2}" height="26" rx="2" fill="{col}"/>'); x += cw
    o.append(T(x + 8, y + 22, f"{e} mũ · {m} mantissa", 11.5, SUB))
    o.append(T(800, y + 22, mx, 14, INK)); o.append(T(890, y + 22, eps, 14, INK))
y = 72 + len(fmts) * 50 + 8
for k, (lab, col) in enumerate([("dấu", "#94a3b8"), ("mũ: quyết định số lớn/nhỏ tới đâu", "#3478f6"), ("mantissa: quyết định độ mịn", "#19a88a")]):
    o.append(f'<rect x="{150 + k * 230}" y="{y}" width="14" height="14" rx="2" fill="{col}"/>'); o.append(T(170 + k * 230, y + 12, lab, 12.5, SUB))
o.append(T(20, y + 40, "* TF32 chỉ dùng bên trong tensor core khi nhân FP32 (PyTorch mặc định tắt cho matmul). ** Ampere (CC 8.6) không có tensor core FP8.", 11.5, SUB))
o.append(T(20, y + 58, "Số: torch.finfo (lab 3); bố cục bit: Kalamkar et al. 2019, Micikevicius et al. 2022, whitepaper GA102 (TF32)", 11.5, SUB))
o.append("</svg>")
(A / "fig2_dtype_bits.svg").write_text("\n".join(o))

# ---------------- Hình 7: phân mảnh ----------------
o = [HEAD.format(w=960, h=400), T(20, 30, "Phân mảnh: còn 1 448 MiB trống mà không xin được 1 100 MiB liền (lab 6, trần 2 048 MiB)", 17, w=700)]
for row, (title, ok) in enumerate([("Mặc định", False), ("expandable_segments:True", True)]):
    y0 = 60 + row * 165
    o.append(T(20, y0 + 16, title, 15, INK, 700))
    o.append(T(20, y0 + 40, "vùng 1 200 MiB (30 khối × 40 MiB):", 12.5, SUB))
    for i in range(30):
        used = i % 2 == 1
        o.append(f'<rect x="{250 + i * 18}" y="{y0 + 26}" width="16" height="26" rx="2" fill="{"#3478f6" if used else "#ffffff"}" stroke="#3478f6"/>')
    o.append(T(250, y0 + 70, "ô đặc = đang dùng (600 MiB) · ô rỗng = đã trả nhưng nằm xen giữa (600 MiB, mỗi mẩu 40 MiB)", 12, SUB))
    if not ok:
        o.append(R(250, y0 + 84, 540 * 848 / 1200, 30, fill="#f8fafc", stroke="#94a3b8"))
        o.append(T(258, y0 + 104, "còn xin thêm được 848 MiB vùng mới", 12.5, SUB))
        o.append(R(250, y0 + 120, 540 * 1100 / 1200, 30, fill="#fdecec", stroke="#dc2626"))
        o.append(T(258, y0 + 140, "cần 1 100 MiB LIỀN → không vừa mẩu nào, không vừa 848 → OOM", 12.5, "#dc2626", 700))
    else:
        o.append(R(250, y0 + 84, 540 * 1100 / 1200, 30, fill="#e6f6f2", stroke="#19a88a"))
        o.append(T(258, y0 + 104, "xin 1 100 MiB → THÀNH CÔNG", 12.5, "#0f766e", 700))
        o.append(T(258, y0 + 132, "vùng nhớ được nới rộng dần thay vì phải tạo vùng mới liền 1 100 MiB (docs PyTorch)", 12, SUB))
o.append(T(20, 388, "Thông báo OOM của PyTorch nói rõ: '600 MiB is reserved by PyTorch but unallocated' → dấu hiệu phân mảnh.", 12, SUB))
o.append("</svg>")
(A / "fig7_fragmentation.svg").write_text("\n".join(o))

# ---------------- Hình 8: tổng kết ----------------
o = [HEAD.format(w=960, h=540), T(20, 30, "Chương 2 trong một hình: VRAM của một request đi đâu, và khi đầy thì sao", 17, w=700)]
o.append(R(20, 60, 180, 70, fill="#eef4ff", stroke="#3478f6")); o.append(T(110, 90, "Request", 15, INK, 700, "middle"))
o.append(T(110, 110, "model · dtype · prompt · batch", 11.5, SUB, 400, "middle"))
items = [("CUDA context + thư viện", "~100–150 MiB, cố định (lab 2)"), ("weights", "tham số × byte/số (dtype)"),
         ("KV cache", "token × 2·layer·KV head·head_dim·byte"), ("phần tạm (activation)", "∝ prompt lúc prefill (~36 KiB/token, 0.5B)"),
         ("logits", "prompt × vocab × byte nếu không dùng logits_to_keep"), ("cache của allocator", "reserved − allocated; phân mảnh")]
for i, (a, b) in enumerate(items):
    y = 60 + i * 66
    o.append(R(300, y, 330, 54, fill="#f8fafc", stroke="#94a3b8"))
    o.append(T(316, y + 22, a, 14, INK, 700)); o.append(T(316, y + 42, b, 11.5, SUB))
    o.append(AR(202, 95, 298, y + 27))
o.append(R(700, 140, 240, 80, fill="#fff4ec", stroke="#e8590c", sw=2))
o.append(T(820, 172, "Tổng ≤ VRAM nhanh?", 15, INK, 700, "middle")); o.append(T(820, 194, "~5.6 GiB dùng được (lab 1)", 12, SUB, 400, "middle"))
for i in range(6):
    o.append(AR(632, 87 + i * 66, 698, 180, "#94a3b8", 1.2))
o.append(R(700, 260, 240, 70, fill="#e6f6f2", stroke="#19a88a")); o.append(T(820, 290, "Có: chạy ở tốc độ VRAM", 14, INK, 700, "middle"))
o.append(T(820, 310, f"~{FAST_GBS:.0f} GB/s", 12, SUB, 400, "middle"))
o.append(R(700, 350, 240, 92, fill="#fdecec", stroke="#dc2626")); o.append(T(820, 376, "Không:", 14, "#dc2626", 700, "middle"))
o.append(T(820, 398, "Linux: thường OOM (chưa đo)", 12.5, INK, 400, "middle")); o.append(T(820, 418, "Windows/WSL2: tràn sang RAM,", 12.5, INK, 400, "middle"))
o.append(T(820, 436, "không lỗi nhưng chậm hẳn", 12.5, INK, 400, "middle"))
o.append(AR(820, 222, 820, 258, "#19a88a"))
o.append('<path d="M940 180 L956 180 L956 396 L944 396" stroke="#dc2626" stroke-width="1.6" fill="none" marker-end="url(#a)"/>')
o.append(R(20, 470, 920, 54, fill="#ffffff", stroke="#cbd5e1"))
o.append(T(36, 494, "Cách giảm: dtype nhỏ hơn (Ch4) · logits_to_keep · giới hạn context · prefill từng đoạn (Ch7) · KV cache phân trang (Ch6, vLLM)", 12.5, INK))
o.append(T(36, 514, "Cách đo: memory_allocated / reserved (PyTorch) · mem_get_info (cả GPU) · nvidia-smi", 12.5, SUB))
o.append("</svg>")
(A / "fig8_summary.svg").write_text("\n".join(o))
print("wrote fig1_gpu_memory, fig2_dtype_bits, fig7_fragmentation, fig8_summary")
