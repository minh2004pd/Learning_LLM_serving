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

# ---------------- Hình 7: phân mảnh — 2 lớp: địa chỉ và bộ nhớ thật (số từ lab 6, 6b) ----------------
X0, PX = 250, 0.29                       # x của địa chỉ 0; pixel / MiB (2 300 MiB ≈ 667 px)
X = lambda mib: X0 + mib * PX
o = [HEAD.format(w=960, h=610), T(20, 30, "Còn 1 448 MiB trống (600 trong cache + 848 dưới trần) mà không xin được 1 100 MiB liền? (lab 6, 6b)", 16, w=700)]
o.append(T(20, 52, "Tensor cần ĐỊA CHỈ liền nhau. Mỗi địa chỉ phải được gắn với BỘ NHỚ THẬT (VRAM) thì mới dùng được.", 13, SUB))
def slots(y, free_style):
    for k in range(30):
        x = X(k * 40)
        if k % 2 == 1:
            o.append(f'<rect x="{x}" y="{y}" width="{40 * PX - 1.5}" height="24" rx="2" fill="#3478f6"/>')
        elif free_style == "held":
            o.append(f'<rect x="{x}" y="{y}" width="{40 * PX - 1.5}" height="24" rx="2" fill="#cbd5e1" stroke="#64748b"/>')
        else:
            o.append(f'<rect x="{x}" y="{y}" width="{40 * PX - 1.5}" height="24" rx="2" fill="#ffffff" stroke="#94a3b8" stroke-dasharray="3 2"/>')
def cap(y0, y1):
    """trần áp cho BỘ NHỚ THẬT → chỉ vẽ ở hàng bộ nhớ thật"""
    o.append(f'<path d="M{X(2048)} {y0} L{X(2048)} {y1}" stroke="#dc2626" stroke-width="2" stroke-dasharray="5 3"/>')
    o.append(T(X(2048), y1 + 12, "trần 2 048 MiB", 11.5, "#dc2626", 700, "middle"))
# --- Mặc định
y = 80
o.append(T(20, y + 4, "① Mặc định", 15, INK, 700))
o.append(T(20, y + 24, "1 lần cudaMalloc = 1 vùng:", 12, SUB)); o.append(T(20, y + 40, "địa chỉ + bộ nhớ thật dính", 12, SUB)); o.append(T(20, y + 56, "liền, chỉ trả được CẢ vùng", 12, SUB))
o.append(T(X0 - 8, y + 30, "địa chỉ", 12, SUB, 700, "end"))
slots(y + 14, "held")
o.append(f'<rect x="{X(1200) + 10}" y="{y + 14}" width="{1100 * PX - 10}" height="24" rx="3" fill="#fdecec" stroke="#dc2626" stroke-dasharray="5 3"/>')
o.append(T(X(1200) + 18, y + 31, "cần 1 vùng MỚI 1 100 MiB (ở đâu đó)", 12, "#dc2626", 700))
o.append(T(X0 - 8, y + 70, "bộ nhớ thật", 12, SUB, 700, "end"))
o.append(f'<rect x="{X(0)}" y="{y + 54}" width="{1200 * PX}" height="24" rx="3" fill="#94a3b8"/>')
o.append(T(X(600), y + 71, "1 200 MiB bị giữ (600 đang dùng + 600 trống)", 12, "#ffffff", 700, "middle"))
o.append(f'<rect x="{X(1200)}" y="{y + 54}" width="{1100 * PX}" height="24" rx="3" fill="#fdecec" stroke="#dc2626"/>')
o.append(T(X(1750), y + 71, "+1 100 → 2 300 MiB", 12, "#dc2626", 700, "middle"))
cap(y + 48, y + 84)
o.append(T(X0, y + 112, "Ô xám = đã trả, nhưng nằm trong vùng còn tensor đang dùng → bộ nhớ thật vẫn bị giữ.", 12.5, "#dc2626", 700))
o.append(T(X0, y + 130, "Phải xin vùng mới: 1 200 + 1 100 = 2 300 MiB > 2 048 → OOM.", 12.5, "#dc2626", 700))
# --- expandable
y = 260
o.append(T(20, y + 4, "② expandable_segments", 15, INK, 700))
o.append(T(20, y + 24, "1 dải địa chỉ dài; khi thiếu", 12, SUB)); o.append(T(20, y + 40, "chỗ thì gỡ bộ nhớ thật của", 12, SUB)); o.append(T(20, y + 56, "trang trống, đặt khối mới", 12, SUB)); o.append(T(20, y + 72, "ở địa chỉ thấp nhất còn vừa", 12, SUB))
o.append(T(X0 - 8, y + 30, "địa chỉ", 12, SUB, 700, "end"))
slots(y + 14, "returned")
o.append(f'<rect x="{X(1200)}" y="{y + 14}" width="{1100 * PX}" height="24" rx="3" fill="#19a88a"/>')
o.append(T(X(1200) + 8, y + 31, "khối 1 100 MiB nối vào cuối (+1 200)", 12, "#ffffff", 700))
o.append(T(X0 - 8, y + 70, "bộ nhớ thật", 12, SUB, 700, "end"))
o.append(f'<rect x="{X(0)}" y="{y + 54}" width="{600 * PX}" height="24" rx="3" fill="#3478f6"/>')
o.append(T(X(300), y + 71, "600 đang dùng", 12, "#ffffff", 700, "middle"))
o.append(f'<rect x="{X(600)}" y="{y + 54}" width="{1100 * PX}" height="24" rx="3" fill="#19a88a"/>')
o.append(T(X(1150), y + 71, "+1 100 → 1 700 MiB", 12, "#ffffff", 700, "middle"))
cap(y + 48, y + 84)
o.append(T(X0, y + 112, "Khi xin 1 100 MiB thiếu chỗ: gỡ bộ nhớ thật của các ô trống (600 MiB) — địa chỉ vẫn còn (ô viền đứt).", 12.5, "#0f766e", 700))
o.append(T(X0, y + 130, "Khối mới nối vào cuối dải địa chỉ: 600 + 1 100 = 1 700 MiB ≤ 2 048 → THÀNH CÔNG.", 12.5, "#0f766e", 700))
# --- chú giải + ví dụ đời thường
y = 418
for k, (fill, stroke, dash, lab) in enumerate([("#3478f6", "none", "", "tensor đang dùng"), ("#cbd5e1", "#64748b", "", "đã trả, nhưng bộ nhớ thật vẫn bị giữ"),
                                               ("#ffffff", "#94a3b8", "3 2", "bộ nhớ thật đã gỡ ra khi thiếu chỗ (còn địa chỉ)")]):
    xx = 20 + k * 300
    o.append(f'<rect x="{xx}" y="{y}" width="16" height="16" rx="2" fill="{fill}" stroke="{stroke}" stroke-dasharray="{dash}"/>')
    o.append(T(xx + 24, y + 13, lab, 12.5, SUB))
SLIDE7 = [x.replace('viewBox="0 0 960 610"', 'viewBox="0 0 960 445"') for x in o] + ["</svg>"]
o.append(R(20, 450, 920, 120, fill="#f8fafc", stroke="#cbd5e1"))
o.append(T(36, 474, "Ví dụ đời thường: địa chỉ = số nhà trên một con phố; bộ nhớ thật = đất để xây nhà.", 13.5, INK, 700))
o.append(T(36, 498, "① Mặc định: mỗi lần mua là mua nguyên một lô đất kèm dãy số nhà. Lô còn 1 căn có người ở thì không bán lại được phần nào.", 12.5, SUB))
o.append(T(36, 518, "   Muốn xây dãy nhà 1 100 MiB liền → phải mua lô mới → hết tiền (vượt trần).", 12.5, SUB))
o.append(T(36, 542, "② expandable_segments: con phố đã đánh số sẵn rất dài. Khi cần đất mà hết tiền, thu lại đất của căn bỏ trống (số nhà vẫn còn),", 12.5, SUB))
o.append(T(36, 562, "   rồi xây dãy mới ở chỗ số nhà thấp nhất còn đủ dài. (Sai ở đâu: thu theo lô 20 MiB, chỉ khi thiếu chỗ/empty_cache, tốn thời gian.)", 12.5, SUB))
o.append(T(20, 596, "Số: lab 6, lab 6b (memory_snapshot). Cơ chế: docs PyTorch 2.14 + mã nguồn CUDACachingAllocator.cpp (dòng 345–384, 4250–4264).", 11.5, SUB))
o.append("</svg>")
(A / "fig7_fragmentation.svg").write_text("\n".join(o))
(A / "fig7b_fragmentation_rows.svg").write_text("\n".join(SLIDE7))      # bản cho slide: chỉ 2 hàng, chữ to hơn khi hiển thị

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
