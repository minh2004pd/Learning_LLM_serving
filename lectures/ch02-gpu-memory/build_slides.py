"""Sinh slides.html cho Chương 2 — slidedoc (deck TỰ ĐỌC) theo skill slide-visual-designer, mục "Slidedoc".
Khuôn và hàm dựng (sd, part, NEW, READ, CALC, M_/S_/E_, annotate, IMG) chép từ build_slides.py của Chương 3.

  uv run python lectures/ch02-gpu-memory/build_slides.py

Output trong slide code được đọc thẳng từ lab/ch02_lab.ipynb (đã chạy) để luôn khớp số thật.
Mọi con số khác lấy từ lecture.html hoặc results/ (ghi ở dòng nguồn của từng slide).
"""
import html, json, pathlib, re

CH = pathlib.Path(__file__).resolve().parent
NB = json.load(open(CH / "lab/ch02_lab.ipynb"))
E = html.escape


def cell_out(marker):
    """stdout của code cell có chứa `marker` trong source."""
    for c in NB["cells"]:
        if c["cell_type"] == "code" and marker in "".join(c["source"]):
            return "".join("".join(o["text"]) for o in c["outputs"] if o.get("name") == "stdout").rstrip()
    raise KeyError(marker)


def code(src):
    s = E(src)
    s = re.sub(r"(#[^\n]*)", r'<span class="c">\1</span>', s)
    return s


S = []   # danh sách slide (html)

# Thuật ngữ -> giải thích ngắn. Mỗi slide: lần xuất hiện ĐẦU TIÊN của mỗi thuật ngữ được gắn tooltip (chỉ để nhắc lại;
# lần đầu gặp, thuật ngữ được giải thích ngay trên slide bằng NEW hoặc trong câu).
TERMS = {
 "VRAM": "bộ nhớ riêng của GPU (6 GiB ở máy này)", "SM": "streaming multiprocessor: khối tính toán của GPU; máy này có 30",
 "warp": "nhóm 32 thread chạy cùng một lệnh", "L2": "bộ nhớ đệm trên chip, dùng chung cho mọi SM (3 MiB)",
 "PCIe": "đường truyền nối GPU với RAM hệ thống — chậm hơn VRAM nhiều", "dtype": "kiểu lưu một số: số bit và cách chia dấu/mũ/mantissa",
 "mantissa": "các bit chữ số có nghĩa — quyết định độ mịn", "BF16": "16 bit: 8 bit mũ, 7 bit mantissa — khoảng như FP32, kém mịn",
 "FP16": "16 bit: 5 bit mũ, 10 bit mantissa — mịn hơn BF16 nhưng lớn nhất 65 504", "TF32": "tensor core Ampere nhân FP32 với 10 bit mantissa bên trong", "CUDA graph": "ghi lại chuỗi kernel rồi phát lại bằng 1 lệnh; tốn thêm bộ nhớ", "cuBLAS": "thư viện nhân ma trận của NVIDIA",
 "tensor core": "phần cứng chuyên nhân ma trận nhanh với dtype ngắn", "TFLOPS": "nghìn tỷ phép tính dấu phẩy động mỗi giây",
 "CUDA context": "trạng thái driver + mã kernel + thư viện của tiến trình trên GPU", "weights": "các ma trận đã học của model",
 "KV cache": "K,V của mọi token đã xử lý ở mọi layer", "logits": "điểm số cho mọi token trong từ điển (151 936)",
 "logits_to_keep": "tham số Transformers: chỉ tính logits ở k vị trí cuối", "activation": "kết quả trung gian của layer, dùng xong là bỏ",
 "prefill": "xử lý cả prompt trong 1 lần forward", "decode": "sinh từng token một", "allocator": "bộ cấp phát VRAM của PyTorch, có giữ cache",
 "memory_allocated": "VRAM đang chứa tensor", "memory_reserved": "VRAM PyTorch đang giữ, gồm cả phần trống",
 "empty_cache": "trả phần cache trống về driver; không xóa tensor đang sống", "phân mảnh": "đủ tổng chỗ trống nhưng không có khoảng liền đủ lớn",
 "expandable_segments": "tùy chọn allocator cho vùng nhớ nới rộng dần, giảm phân mảnh", "OOM": "out of memory: không xin được bộ nhớ",
 "WSL2": "Windows Subsystem for Linux: Linux chạy trong Windows, dùng driver GPU của Windows", "nvidia-smi": "công cụ của NVIDIA xem trạng thái GPU",
 "mem_get_info": "hàm PyTorch hỏi CUDA còn trống bao nhiêu trên cả GPU", "gpu_memory_utilization": "tham số vLLM: phần VRAM dành cho engine",
 "batch": "số request xử lý cùng lúc", "MiB": "2^20 byte = 1 048 576 byte", "GiB": "2^30 byte",
 # thêm cho bản slidedoc
 "băng thông": "số byte đọc/ghi được mỗi giây (GB/s)", "system memory fallback": "Windows/WSL2 cho phần vượt VRAM nằm ở RAM hệ thống thay vì báo OOM",
 "tràn số": "số vượt giá trị lớn nhất của dtype, thành inf", "eps": "khoảng cách từ 1 tới số lớn hơn kế tiếp mà dtype biểu diễn được",
 "sai tương đối": "độ lệch so với đáp án đúng, chia cho độ lớn đáp án; 10^-3 ≈ đúng 3 chữ số",
 "WDDM": "Windows Display Driver Model: hệ thống của Windows quản lý bộ nhớ GPU", "caching allocator": "bộ cấp phát giữ lại VRAM đã xin để dùng lại",
 "max_memory_allocated": "đỉnh của memory_allocated kể từ lần reset gần nhất", "PagedAttention": "vLLM chia KV cache thành block, tra bảng block logic → block thật",
 "phần tạm": "activation: kết quả trung gian của layer trong lúc forward", "LM head": "lớp cuối biến vector của token thành logits",
 "bộ nhớ ảo": "chương trình thấy địa chỉ liền nhau; bộ nhớ thật bên dưới chia trang, nằm rời rạc",
}
_SKIP = ("pre", "code", "a", "abbr", "script", "aside")
def annotate(html_s):
    used, out, depth = set(), [], {t: 0 for t in _SKIP}
    for part in re.split(r"(<[^>]+>)", html_s):
        if part.startswith("<"):
            m = re.match(r"</?\s*(\w+)", part)
            if m and m.group(1) in depth and not part.endswith("/>"):
                depth[m.group(1)] += -1 if part.startswith("</") else 1
            out.append(part); continue
        if any(depth.values()):
            out.append(part); continue
        subs = []                                   # chèn tooltip SAU khi dò xong, để không dò vào nội dung tooltip
        for term, tip in TERMS.items():
            if term in used: continue
            mm = re.search(r"(?<![\wÀ-ỹ.\x00-\x02])" + re.escape(term) + r"(?![\wÀ-ỹ\x00-\x02])", part)
            if mm:
                used.add(term)
                key = f"\x00{len(subs)}\x02"
                subs.append((key, f'<abbr class="t" title="{E(tip)}">{term}</abbr>'))
                part = part[:mm.start()] + key + part[mm.end():]
        for key, rep in subs:
            part = part.replace(key, rep)
        out.append(part)
    return "".join(out)


def IMG(f, alt, h=420):
    """Sơ đồ cơ chế: dùng bản vẽ tay (assets/sketch-dark, Rough.js) nếu có; biểu đồ số liệu: bản chính xác (assets/dark)."""
    d = "sketch-dark" if (CH / "assets/sketch-dark" / f).exists() else "dark"
    return f'<div class="fig"><img src="assets/{d}/{f}" alt="{E(alt)}" style="max-height:{h}px"></div>'


# ======================= Slidedoc (deck TỰ ĐỌC) — khuôn: skill slide-visual-designer, mục "Slidedoc" =======================
PARTS = ["Vấn đề", "GPU & băng thông", "dtype", "VRAM gồm gì", "Allocator", "Đỉnh prefill", "Ngân sách VRAM", "Tổng kết"]


def sd(part, title, ev, ex="", lead="", take="", src="", notes="", cols="", grid=""):
    """Một slide tự đọc: tiêu đề-khẳng định + bằng chứng | giải thích + Nhớ.
    grid: tỉ lệ cột inline (vd "2.3fr 1fr") khi hình rộng cần nhiều chỗ hơn .doc.fig (design-system chưa có lớp này)."""
    crumb = (f'<div class="crumb"><span>Chương 2 · <b>Mở đầu</b></span><span></span></div>' if part == 0 else
             f'<div class="crumb"><span>Chương 2 · <b>{PARTS[part - 1]}</b></span><span>Phần {part}/{len(PARTS)}</span></div>')
    body = (f'<div class="doc {cols}"{f' style="grid-template-columns:minmax(0,{grid.split()[0]}) minmax(0,{grid.split()[1]})"' if grid else ""}><div class="ev">{ev}</div><div class="ex">{ex}</div></div>' if ex
            else f'<div class="doc one"><div class="ev">{ev}</div></div>')
    tb = annotate(f"<h2>{title}</h2>" + (f'<p class="lead">{lead}</p>' if lead else "") + body + (f'<div class="take"><span>{take}</span></div>' if take else ""))
    S.append(f'''<section class="slide sd">{crumb}
  {tb}
  {f'<div class="src">{src}</div>' if src else ''}
  <aside class="notes">{notes or "Không có ý bắt buộc nào ở đây — mọi thứ cần hiểu đã nằm trên slide."}</aside>
</section>''')


def part(n, q):
    m = "".join(f'<span class="{"on" if i + 1 == n else ""}">{i + 1}. {p}</span>' for i, p in enumerate(PARTS))
    S.append(f'''<section class="slide part"><div class="pn">{n:02d}</div><h2>{PARTS[n - 1]}</h2><p class="q">{annotate(q)}</p><div class="map">{m}</div>
  <aside class="notes">Slide mở phần: câu hỏi của phần này. Trả lời được câu hỏi này là đã nắm phần.</aside></section>''')


def NEW(*kv):
    return '<div class="terms"><h5>Thuật ngữ mới</h5>' + "".join(f"<p><b>{k}</b> — {v}</p>" for k, v in kv) + "</div>"


def READ(*items):
    return '<div class="read"><h5>Cách đọc hình</h5><ol>' + "".join(f"<li>{i}</li>" for i in items) + "</ol></div>"


def CALC(rows, ans=None):
    r = "".join(f'<div class="r"><span class="num">{i + 1}</span><p>{t}</p></div>' for i, t in enumerate(rows))
    if ans:
        r += f'<div class="r ans"><span class="num">=</span><p>{ans}</p></div>'
    return f'<div class="calc">{r}</div>'


def TABLE(head, rows):
    return ("<table><tr>" + "".join(f"<th>{h}</th>" for h in head) + "</tr>"
            + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</table>")


M_ = '<span class="tag m">đo trên laptop</span>'
S_ = '<span class="tag s">đã xác lập</span>'
E_ = '<span class="tag e">ước tính</span>'

# ---- output thật của notebook (đã chạy) ----
o2 = cell_out('"--query-gpu=memory.used,memory.free"')
o3 = cell_out("70000.0")
o5 = cell_out("for keep in [False, True]:")
o6 = cell_out("KV cache đo:")
o7 = cell_out("y = torch.empty(512 * MiB")
_p5 = re.findall(r"logits (mọi vị trí|chỉ vị trí cuối)\s*: shape (\([^)]*\)) \| đỉnh ngoài weights ([\d,]+) MiB", o5)
_p7 = re.findall(r"^(\S.*?)\s+allocated\s+(\d+) \| reserved\s+(\d+) \| GPU đã dùng\s+(\d+) MiB", o7, re.M)
assert len(_p5) == 2 and len(_p7) == 3, (o5, o7)
T5 = TABLE(["logits", "shape của logits", "đỉnh ngoài weights"], [[a, b, f"<b>{c.replace(',', ' ')} MiB</b>"] for a, b, c in _p5])
T7 = TABLE(["bước", "allocated", "reserved", "GPU đã dùng*"], [[f"<code>{a}</code>" if a != "xin 512 MiB" else a, b, f"<b>{c}</b>", d] for a, b, c, d in _p7])

# ---------------- 0. Mở đầu ----------------
S.append('''<section class="slide title">
  <div class="kicker">LLM Inference &amp; Serving Engineering · Chương 2 · GPU, VRAM và quản lý bộ nhớ</div>
  <h1>Model vừa GPU, prompt chưa quá giới hạn — sao vẫn chậm gấp đôi?</h1>
  <p class="mute" style="font-size:23px;line-height:1.5;max-width:1040px">Chương này đếm byte: GPU đọc dữ liệu từ đâu, mỗi con số tốn bao nhiêu byte, VRAM của một lần chạy đi vào những phần nào — và khi VRAM đầy thì máy của bạn làm gì. Mọi số đều đo trên chính laptop RTX 3060 6 GB.</p>
  <p class="q">❓ Qwen2.5-1.5B trên GPU 6 GiB: prompt 28 672 token mất 13.6 s, prompt 32 768 token mất 30.5 s. Không có lỗi nào. Chuyện gì đã xảy ra?</p>
  <p class="mute" style="font-size:16px;margin-top:26px">Deck này đọc một mình được: mọi ý cần hiểu đều nằm trên slide. Phím → sang slide, N mở ghi chú đào sâu (không bắt buộc).</p>
  <aside class="notes">Số đo lab 5 (05_spill_curve.py): 28 672 token → 13 587 ms; 32 768 token → 30 500 ms. Câu hỏi được trả lời ở Phần 6.</aside>
</section>''')

sd(0, "Trước khi vào bài: 6 từ khóa, mỗi từ một câu", '''<div class="kw">
  <div><b>VRAM</b><p>Bộ nhớ riêng của GPU, nằm ngay cạnh chip. Máy này có <i>6 GiB</i>. Dữ liệu phải nằm ở đây thì GPU mới tính nhanh.</p></div>
  <div><b>byte · KiB · MiB · GiB · GB/s</b><p>1 byte = 8 bit. <i>KiB</i> = 2<sup>10</sup> = 1 024 byte, <i>MiB</i> = 2<sup>20</sup> byte, <i>GiB</i> = 2<sup>30</sup> byte. Tốc độ đọc ghi: GB/s = 10<sup>9</sup> byte mỗi giây.</p></div>
  <div><b>weights</b><p>Các ma trận model đã học. Kích thước = số tham số × số byte mỗi số. Qwen2.5-0.5B có <i>494 032 768</i> tham số.</p></div>
  <div><b>KV cache</b><p>K và V của mọi token đã xử lý, ở mọi layer, giữ lại để khỏi tính lại. Qwen2.5-0.5B: <i>12 KiB mỗi token</i>.</p></div>
  <div><b>prefill · decode</b><p>Prefill: xử lý cả prompt trong 1 lần chạy model. Decode: sinh từng token mới, mỗi lần một token.</p></div>
  <div><b>logits</b><p>Một điểm số cho mỗi token trong từ điển: <i>151 936</i> điểm với Qwen2.5. Mặc định model tính logits cho mọi vị trí của prompt.</p></div>
</div>''', lead="Các từ này đã học ở Chương 1. Đọc lướt lại; slide nào có thuật ngữ mới sẽ giải thích ngay tại chỗ.",
   take="Chương này đếm xem mỗi thứ ở trên chiếm bao nhiêu VRAM, và chuyện gì xảy ra khi tổng vượt VRAM.",
   src="Số tham số: header safetensors (Ch1) · KV cache/token: công thức Ch1 · từ điển: config Qwen2.5",
   notes="KV cache/token = 2 × layer × KV head × head_dim × byte. 0.5B: 12 288 byte; 1.5B: 2 × 28 × 2 × 128 × 2 = 28 672 byte (28 KiB). Qwen2.5-1.5B có 1 543 714 304 tham số.")

# ---------------- 1. Vấn đề ----------------
part(1, "Model vừa GPU, prompt chưa vượt giới hạn của model. Vì sao prompt dài thêm 14% lại chậm gấp 2.2 lần?")

sd(1, "Prompt dài thêm 14% mà prefill lâu hơn 2.2 lần — và không có lỗi nào", '''<div class="big2">
  <div class="bignum"><small>Prompt 28 672 token</small><b>13.6 s</b><span>prefill Qwen2.5-1.5B BF16</span></div>
  <div class="bignum"><small>Prompt 32 768 token (dài hơn 14%)</small><b class="blue">30.5 s</b><span>lâu hơn 2.2 lần, không báo lỗi</span></div>
</div>''', f'''<p>{M_}Weights ở BF16 (2 byte mỗi số, xem Phần 3) khoảng 2.9 GiB; GPU có 6 GiB. Cửa sổ ngữ cảnh (context window: số token tối đa model nhận) là 32 768, nên cả hai prompt đều hợp lệ.</p>
<p>Phép tính: 32 768 ÷ 28 672 ≈ 1.14 và 30 500 ÷ 13 587 ≈ 2.24.</p>
<p>Để giải thích, cần 3 mảnh: GPU đọc dữ liệu từ đâu, mỗi số tốn bao nhiêu byte, và VRAM của một lần chạy đi vào những phần nào.</p>''',
   take="“Weights vừa GPU” chưa có nghĩa là cả lần chạy vừa VRAM.", src="lab/05_spill_curve.py · results/lab5_spill.txt",
   notes="Số đầy đủ lab 5: 28 672 token → 13 587 ms; 32 768 token → 30 500 ms. Cửa sổ ngữ cảnh 32 768 token đọc từ config của model.")

sd(1, "Đoán trước: điều gì làm prompt 32 768 token chậm hẳn?", '''<div class="grid3">
  <div class="card"><h4>A. Attention tốn hơn</h4><p>Prompt dài thì mỗi token phải nhìn lại nhiều token hơn.</p></div>
  <div class="card"><h4>B. Dữ liệu rời khỏi VRAM</h4><p>Một phần dữ liệu không còn nằm trong VRAM nữa.</p></div>
  <div class="card"><h4>C. GPU nóng, hạ xung</h4><p>Chạy lâu thì GPU tự giảm tốc độ để hạ nhiệt.</p></div></div>''',
   '''<p>Chọn một đáp án và ghi ra giấy trước khi đọc tiếp. Đoán sai cũng tốt: lúc thấy kết quả bất ngờ, bạn sẽ nhớ lâu hơn.</p>
<p>Một gợi ý từ số đo: thời gian cho mỗi 1 024 token tăng <b>đều</b> tới 28 672 token, rồi mới <b>nhảy vọt</b>. Đáp án nào giải thích được cú nhảy?</p>''',
   take="Đáp án được đo ở Phần 6, sau khi bạn có đủ 3 mảnh ghép.", src="lab/05_spill_curve.py", cols="one",
   notes="Đây là slide dự đoán (prediction): đoán trước rồi đối chiếu giúp lộ ra mô hình tư duy sai.")

# ---------------- 2. GPU & băng thông ----------------
part(2, "Dữ liệu phải nằm ở đâu thì GPU tính nhanh, và nhanh cỡ nào?")

sd(2, "GPU có bộ nhớ riêng: dữ liệu đi từ VRAM lên L2 rồi vào từng SM", IMG("fig1_gpu_memory.svg", "tầng bộ nhớ GPU: VRAM → L2 → SM, RAM qua PCIe", 470),
   NEW(("SM", "streaming multiprocessor, một khối tính của GPU. Máy này có 30 SM chạy song song."),
       ("L2", "bộ nhớ đệm trên chip, dùng chung cho cả 30 SM; chỉ 3 MiB.")) +
   READ("Đọc từ dưới lên: VRAM (cam) → L2 (xanh lá) → các SM (xanh dương).",
        "Hộp phải: càng xa SM càng to nhưng càng chậm. Cuối cùng là RAM hệ thống (bộ nhớ của CPU), nối với GPU qua PCIe (đường truyền giữa GPU và CPU/RAM)."),
   lead="Minh họa ý niệm: SM là đầu bếp, L2 là mặt bàn nhỏ, VRAM là tủ lạnh cạnh bếp, RAM là kho bên kia đường.",
   take="Mọi thứ GPU tính — weights, KV cache, kết quả trung gian — phải nằm trong VRAM thì mới nhanh.", cols="fig",
   src='get_device_properties (lab 1) · <a href="https://www.nvidia.com/content/PDF/nvidia-ampere-ga-102-gpu-architecture-whitepaper-v2.pdf">whitepaper GA102</a> · <a href="https://docs.nvidia.com/cuda/cuda-programming-guide/01-introduction/programming-model.html">CUDA Programming Guide</a>',
   notes="Mỗi SM GA10x có 128 CUDA core, 4 tensor core thế hệ 3, thanh ghi 256 KB, L1/shared 128 KB (whitepaper GA102; 3 840 CUDA core ÷ 128 = 30 SM, khớp số đo). Mỗi SM chạy các nhóm 32 thread gọi là warp (CUDA Programming Guide).")

sd(2, "L2 chỉ 3 MiB nên mỗi bước decode đọc lại weights từ VRAM", CALC([
    "Weights 0.5B ở BF16: 494 032 768 × 2 = 988 065 536 byte = <b>942.3 MiB</b> (đo ~950, Phần 4 giải thích). L2 chỉ <b>3 MiB</b>.",
    "Nên weights không nằm sẵn trong L2 được: mỗi bước decode đọc lại chúng từ VRAM.",
    f"{S_}Băng thông lý thuyết <b>336 GB/s</b> (Ch1). {M_}Đo bằng <code>x.add_(1)</code> trên khối 256 MiB: trung vị <b>284 GB/s</b>."],
    "Mỗi token tối thiểu: 988 065 536 ÷ (284 × 10<sup>9</sup>) ≈ <b>3.48 ms</b> chỉ để đọc weights."),
   NEW(("băng thông", "số byte đọc hoặc ghi được mỗi giây, đơn vị GB/s.")) + '''
<p>Tốc độ decode bị giới hạn bởi băng thông VRAM (Ch1 mục 5.3): bộ nhớ đệm trên chip quá nhỏ so với model.</p>
<p>Số 284 GB/s dao động giữa các lần chạy, nên coi nó là “cỡ 284”.</p>''',
   take="Decode nhanh hay chậm phụ thuộc vào số byte phải đọc từ VRAM mỗi token.",
   src="lab/01_gpu_info.py · results/lab1_gpu.txt · Ch1 mục 5.3",
   notes="950 ÷ 3 ≈ 317. Băng thông lý thuyết 336 GB/s tính ở Ch1 từ bus 192 bit và tốc độ bộ nhớ. Độ dao động của băng thông: Ch1 lab 6.")

sd(2, "Xin 9 GiB trên GPU 6 GiB: không báo lỗi, nhưng phần vượt chậm ≈ 65 lần", IMG("fig4_oversubscribe.svg", "băng thông theo tổng VRAM đã xin", 420),
   READ("Ngang: tổng VRAM đã xin, tới 9 216 MiB — vượt 6 144 vì không có lỗi nào chặn lại. Dọc: băng thông khối vừa xin, <b>thang log</b>.",
        "Nét đứt: tổng VRAM 6 144 MiB. Khối cuối còn nhanh ở 5 632 MiB.") + f'''
<p>{M_}Sau mốc: ~4.4 GB/s. 284 ÷ 4.4 ≈ 65.</p>
<p>Mốc thấp hơn 6 144 vì một phần VRAM đã bị dùng, và đổi theo app khác đang chạy (chưa tách chi tiết).</p>''',
   lead="Lab 1 xin (tức cấp phát) VRAM theo từng khối 256 MiB, rồi đo tốc độ đọc ghi của mỗi khối.",
   take="Không có lỗi, nhưng phần vượt mốc chậm cỡ 65 lần.", cols="fig",
   src='lab/01_gpu_info.py · results/lab1_gpu.txt',
   notes="Lab 1 xin từng khối 256 MiB tới 9 216 MiB, đo băng thông x.add_(1) của từng khối. Trung vị: khối nhanh 283.9 GB/s, khối vượt tổng VRAM 4.4 GB/s. WSL2 dùng driver GPU của Windows nên có cơ chế này. NVIDIA App 11.0.9 ghi 'Migrated CUDA System Fallback policy from the NVIDIA Control Panel'. Linux không có cơ chế tương tự theo các trao đổi trên diễn đàn NVIDIA (chưa kiểm chứng). Mốc phụ thuộc app khác đang dùng GPU.")

sd(2, "Vì sao không lỗi: Windows và WSL2 cho phần vượt VRAM tràn sang RAM", '''<div class="grid2">
  <div class="card"><h4>Windows · WSL2 (máy này)</h4><p>Driver đặt phần vượt VRAM ở RAM hệ thống. Chương trình chạy tiếp, không lỗi, nhưng mỗi lần GPU đọc phần đó phải đi qua PCIe.</p></div>
  <div class="card"><h4>Linux · server</h4><p>Thường báo OOM: không xin được bộ nhớ thì dừng ngay. Chưa đo trong khóa này.</p></div></div>''',
   NEW(("WSL2", "Windows Subsystem for Linux: Linux chạy bên trong Windows, dùng driver GPU của Windows."),
       ("OOM", "out of memory: lỗi “hết bộ nhớ”; PyTorch báo torch.OutOfMemoryError.")) + f'''
<p>{S_}NVIDIA gọi cơ chế này là “system memory fallback”; NVIDIA App ghi “CUDA System Fallback policy”.</p>''',
   take="Trên laptop này, “chạy được” chưa chắc là “chạy nhanh”: hết VRAM thì máy chậm âm thầm.",
   src='<a href="https://www.nvidia.com/en-us/software/nvidia-app/release-highlights/">NVIDIA App release highlights</a> · <a href="https://forums.developer.nvidia.com/t/system-memory-fallback-for-linux/296874">diễn đàn NVIDIA (chưa kiểm chứng)</a>',
   notes="NVIDIA App 11.0.9: 'Migrated CUDA System Fallback policy from the NVIDIA Control Panel'. Linux không có cơ chế tương tự theo các trao đổi trên diễn đàn NVIDIA (chưa kiểm chứng). Có thể tắt fallback trong cài đặt NVIDIA ('Prefer No Sysmem Fallback') — chưa thử trong khóa.")

sd(2, "Tự kiểm tra: đọc 1 GiB từ VRAM và từ RAM tốn bao lâu?", '''<div class="qa"><b>1.</b> Dùng 2 số đo: VRAM ~284 GB/s, RAM qua PCIe ~4.4 GB/s. Chở 1 GiB = 1 073 741 824 byte mất bao lâu ở mỗi nơi? <span class="hint">(nghĩ xong rồi bấm)</span>
  <div class="a">VRAM: 1 073 741 824 ÷ (284 × 10<sup>9</sup>) ≈ <b>3.78 ms</b>. RAM: 1 073 741 824 ÷ (4.4 × 10<sup>9</sup>) ≈ <b>244 ms</b>. Chênh ≈ 65 lần.</div></div>
<div class="qa"><b>2.</b> Mốc 5 632 MiB được đo bằng cách xin từng khối 256 MiB. Giới hạn thật nằm trong khoảng nào? <span class="hint">(bấm)</span>
  <div class="a">Giữa 5 632 và 5 632 + 256 = <b>5 888 MiB</b>. Mốc còn thay đổi nếu đang mở app khác dùng GPU.</div></div>''',
   f'''<p>Tự nhớ lại trước khi xem đáp án giúp nhớ lâu hơn đọc lại.</p>
<p>{E_}Câu 1 là phép chia đơn giản, giả định băng thông đo bằng <code>add_</code> cũng đúng cho việc đọc một tensor lớn.</p>''',
   take="Mỗi lần GPU phải chạm tới dữ liệu nằm ở RAM, nó chậm đi cỡ 65 lần.", src="Số đo: lab 1")

# ---------------- 3. dtype ----------------
part(3, "Mỗi số trong model tốn bao nhiêu byte — và đổi lại mất bao nhiêu độ chính xác?")

sd(3, "Một số thực gồm 3 phần: dấu, mũ quyết định khoảng giá trị, mantissa quyết định độ mịn", IMG("fig2_dtype_bits.svg", "bố cục bit của các dtype", 440),
   NEW(("dtype", "kiểu lưu một số: dùng bao nhiêu bit, chia cho dấu, mũ, mantissa thế nào."),
       ("mantissa", "các bit chữ số có nghĩa; quyết định hai số gần nhau nhất cách nhau bao xa.")) +
   READ("Mỗi hàng một dtype, mỗi ô 1 bit. Xám: dấu. Xanh dương: mũ. Xanh lá: mantissa.",
        "FP32 = 1 + 8 + 23 bit. FP16 = 1 + 5 + 10. BF16 = 1 + 8 + 7. Cột phải: số lớn nhất và “bước quanh 1”."),
   lead="Ví dụ đời thường: 6.02 × 10²³. Số mũ 23 cho biết số lớn cỡ nào; phần “6.02” cho biết đúng tới mấy chữ số.",
   take="Nhiều bit mũ → số rất lớn không bị tràn. Nhiều bit mantissa → nhiều chữ số đúng.", cols="fig",
   src='<a href="https://arxiv.org/abs/1905.12322">Kalamkar et al. 2019</a> · <a href="https://arxiv.org/abs/2209.05433">Micikevicius et al. 2022</a> · số: torch.finfo (lab 3)',
   notes="FP32: 4 byte; FP16, BF16: 2 byte; FP8: 1 byte. TF32 chỉ dùng bên trong tensor core. Ampere (CC 8.6) không có tensor core FP8 — FP8 có từ compute capability 8.9/9.0.")

sd(3, "FP16 tràn ở 70 000; BF16 không tràn nhưng làm tròn 1 + 1/512 về đúng 1", TABLE(
    ["dtype", "70 000 →", "1 + 1/512 →", "cộng 10 000 lần 0.01<br>(đúng = 100)"],
    [["FP32", "70000.0", "1.0019531", "100.0030"], ["FP16", "<b>inf</b>", "1.0019531", "<b>32.0000</b>"], ["BF16", "70144.0", "<b>1.0000000</b>", "<b>4.0000</b>"]]),
   NEW(("tràn số", "số vượt giá trị lớn nhất của dtype và thành inf (vô cực)."),
       ("eps", "bước quanh 1: khoảng cách từ 1 tới số kế tiếp.")) + f'''
<p>{M_}FP16 chỉ có 5 bit mũ, lớn nhất 65 504, nên 70 000 thành inf. BF16 lớn tới ≈ 3.39 × 10<sup>38</sup> nhưng eps là 1/128 ≈ 0.0078, nên 1 + 1/512 bị làm tròn về 1.</p>
<p>Cộng dồn: khi tổng đủ lớn, bước giữa hai số kề nhau lớn hơn 0.01, nên cộng thêm không đổi gì.</p>''',
   take="Chỗ cần cộng dồn nhiều, code thường tính ở FP32 rồi mới lưu 16 bit (ví dụ softmax trong thư viện Transformers).",
   src="lab/03_dtypes.py · results/lab3_dtypes.txt · notebook cell 3",
   notes=f"Output notebook cell 3 (torch.finfo): <pre>{E(o3)}</pre> Softmax của attention trong Transformers tính ở float32: Ch1 mục 3.5 e.")

sd(3, "Tensor core nhân ma trận BF16 nhanh ≈ 4.9 lần FP32 thuần, nhưng chỉ ≈ 1.9 lần TF32", TABLE(
    ["Nhân 4096 × 4096", "thời gian", "TFLOPS"],
    [["FP32 (không TF32)", "39.4 ms", "3.5"], ["FP32 + TF32", "15.4 ms", "8.9"], ["FP16", "8.1 ms", "17.0"], ["<b>BF16</b>", "<b>8.1 ms</b>", "<b>16.9</b>"]]),
   NEW(("tensor core", "phần cứng trong SM chuyên nhân ma trận, rất nhanh với dtype ngắn."),
       ("TF32", "chế độ tensor core nhân số FP32 nhưng chỉ dùng 10 bit mantissa bên trong.")) + f'''
<p>TFLOPS = nghìn tỷ phép tính số thực mỗi giây. Nhân hai ma trận n × n: n² ô kết quả, mỗi ô n phép nhân + n phép cộng → 2·n³ phép.</p>
<p>{M_}39.4 ÷ 8.1 ≈ 4.86 so với FP32 chạy trên CUDA core (lõi tính thường, 128 mỗi SM); 15.4 ÷ 8.1 ≈ 1.90 so với TF32.</p>''',
   take="Nhanh hơn nhiều nhất khi so với FP32 thuần; so với TF32 thì chỉ gần 2 lần. PyTorch 2.14 mặc định tắt TF32.",
   src='lab/03_dtypes.py · <a href="https://docs.pytorch.org/docs/2.14/notes/cuda.html">PyTorch: TF32</a>',
   notes="torch.backends.cuda.matmul.allow_tf32 = False (lab 3 in ra đúng giá trị này). TFLOPS = nghìn tỷ phép tính mỗi giây; nhân 2 ma trận n × n tốn 2n³ phép tính.")

sd(3, "Đổi lại tốc độ: nhân ma trận ở BF16 chỉ đúng khoảng 2–3 chữ số", TABLE(
    ["dtype", "C[0,0]", "sai tương đối", "≈ đúng tới"],
    [["FP64 (đáp án)", "11.567394", "—", "—"], ["FP32 (không TF32)", "11.567417", "5.8 × 10⁻⁷", "6 chữ số"], ["FP32 + TF32", "11.575323", "2.9 × 10⁻⁴", "3–4 chữ số"],
     ["FP16", "11.578125", "3.6 × 10⁻⁴", "3–4 chữ số"], ["<b>BF16</b>", "<b>11.625000</b>", "<b>2.9 × 10⁻³</b>", "<b>2–3 chữ số</b>"]]),
   NEW(("sai tương đối", "độ lệch so với đáp án đúng, chia cho độ lớn đáp án. 10⁻³ nghĩa là đúng khoảng 3 chữ số.")) + f'''
<p>{M_}Lab 3b tính C = A × B, với A, B là ma trận 4096 × 4096 số ngẫu nhiên, rồi so với đáp án FP64 (64 bit, coi như chính xác). C[0,0] là ô đầu tiên: tổng của 4 096 tích.</p>
<p>Minh họa ý niệm: dtype như cái thước. Trong khoảng 8–16, BF16 chỉ có vạch mỗi 8 ÷ 2⁷ = 0.0625; FP16 có vạch mỗi 8 ÷ 2¹⁰ ≈ 0.0078.</p>''',
   take="BF16 thô hơn FP16 khoảng 8 lần: nhanh như nhau, nhưng ít chữ số đúng hơn. Sai tương đối tính trên cả ma trận.",
   src="lab/03b_matmul_error.py · results/lab3b_matmul_error.txt",
   notes="Sai tương đối = ‖C_dtype − C_FP64‖ ÷ ‖C_FP64‖ (‖·‖ = căn của tổng bình phương mọi phần tử). Số đầy đủ: 5.75e-7, 2.94e-4, 3.60e-4, 2.88e-3. Mỗi phần tử là tổng của 4 096 tích, cỡ ±64 (RMS 64.03). Sai lớn nhất ở 1 phần tử: BF16 1.31 (≈ 2% so với 64), FP16 0.17, TF32 0.10. FP32: vạch mỗi 8 ÷ 2²³ ≈ 0.00000095.")

sd(3, "Sai số đến từ việc lưu A, B và ghi C ở 16 bit — cách GPU cộng dồn gần như không thêm sai", TABLE(
    ["C[0,0], từng bước", "FP16", "BF16"],
    [["đáp án đúng (FP64)", "11.567394", "11.567394"], ["làm tròn thẳng đáp án về dtype", "11.570312", "11.562500"],
     ["tích chính xác của A, B đã làm tròn", "11.575048", "11.649757"], ["… rồi ghi kết quả ở dtype", "11.578125", "<b>11.625000</b>"], ["GPU thật", "11.578125", "<b>11.625000</b>"]]),
   f'''<p>{M_}A và B bị làm tròn về BF16 <b>trước</b> khi nhân, nên tổng đã lệch sẵn thành 11.65. Ghi ra BF16 thành 11.625 — đúng bằng kết quả GPU.</p>
<p>{M_}Trên cả ma trận, BF16: chỉ làm tròn A, B → 2.35 × 10⁻³; thêm ghi C → 2.88 × 10⁻³; GPU thật → vẫn 2.88 × 10⁻³.</p>
<p>{E_}Suy luận: kernel (hàm chạy trên GPU) cộng dồn ở độ chính xác cao hơn rồi mới làm tròn. Khác hẳn ví dụ “cộng 10 000 lần 0.01” ở đầu Phần 3.</p>''',
   take="Ở phép nhân ma trận, sai số của 16 bit nằm ở chỗ lưu số, không phải ở chỗ cộng.",
   src='lab/03b_matmul_error.py · <a href="https://docs.pytorch.org/docs/2.14/notes/cuda.html">PyTorch: reduced precision reduction</a>',
   notes="FP16: chỉ làm tròn A, B → 2.94e-4; + ghi C → 3.60e-4; GPU thật → 3.60e-4. allow_bf16_reduced_precision_reduction mặc định True (docs); FP16 cũng True theo lab 3b in ra; bật hay tắt cho cùng sai số ở phép nhân này (2.8772e-03 cả hai). TF32: A, B vẫn lưu FP32 nên phần 'chỉ do lưu' rất nhỏ (3.6e-8); sai 2.94e-4 đúng bằng việc làm tròn A, B về FP16 — cũng 10 bit mantissa.")

sd(3, "Ở mức cả model, BF16 cho cùng token kế như FP32 và nặng xấp xỉ một nửa", TABLE(
    ["Qwen2.5-0.5B", "weights", "token kế (xác suất)", "lệch xác suất tối đa so với FP32"],
    [["FP32", "1 885.3 MiB", "“ Việt” 0.577", "—"], ["<b>BF16</b>", "<b>949.9 MiB</b>", "“ Việt” 0.562", "0.0151"], ["FP16", "950.4 MiB", "“ Việt” 0.581", "0.0042"]]),
   f'''<p>{M_}Prompt “Hà Nội là thủ đô của”: cả ba dtype chọn cùng token kế. 949.9 ÷ 1 885.3 ≈ 0.504: xấp xỉ một nửa (số đo gồm phần làm tròn khối, Phần 4). FP16 và BF16 lệch 0.5 MiB — không đáng kể, chưa tách nguyên nhân.</p>
<p>{S_}BF16 có cùng khoảng giá trị với FP32 nên ít lo tràn số hơn FP16. Qwen2.5 lưu weights ở BF16; Transformers 5 (thư viện chạy model của Hugging Face) nạp theo dtype ghi trong config.</p>
<p>{E_}Decode bị giới hạn bởi việc đọc weights, nên BF16 lợi chủ yếu vì đọc nửa số byte: nhanh cỡ 2 lần, không phải 4.9.</p>''',
   take="LLM dùng BF16 vì: nửa số byte, không lo tràn, và sai số đủ nhỏ ở mức token (trên 1 prompt đã thử).",
   src='lab/03_dtypes.py · <a href="https://docs.cloud.google.com/tpu/docs/bfloat16">Google Cloud: bfloat16</a> · <a href="https://huggingface.co/docs/transformers/main/en/models">HF: loading models</a>',
   notes="Một prompt chưa đủ để kết luận chất lượng trên mọi bài toán — cách đánh giá chất lượng khi giảm độ chính xác học ở Chương 4 (cùng với INT8/INT4).")

sd(3, "Tự kiểm tra: 3 câu về dtype — nghĩ ra câu trả lời rồi mới bấm", '''<div class="qa"><b>1.</b> Một kết quả trung gian (activation) của layer đạt giá trị 70 000. Lưu ở FP16 hay BF16 thì an toàn hơn? <span class="hint">(bấm)</span>
  <div class="a">BF16: 8 bit mũ, lớn tới ≈ 3.39 × 10<sup>38</sup>. FP16 lớn nhất 65 504 nên 70 000 thành inf và hỏng các phép tính sau.</div></div>
<div class="qa"><b>2.</b> “BF16 chính xác hơn FP16 vì mới hơn.” Đúng hay sai? <span class="hint">(bấm)</span>
  <div class="a">Sai. BF16 rộng hơn (không tràn) nhưng <b>kém mịn hơn</b>: 7 bit mantissa so với 10. Ở phép nhân 4096², sai tương đối 2.9 × 10⁻³ so với 3.6 × 10⁻⁴.</div></div>
<div class="qa"><b>3.</b> Matmul BF16 nhanh ≈ 4.9 lần FP32. Vì sao decode chỉ nhanh cỡ 2 lần? <span class="hint">(bấm)</span>
  <div class="a">Decode bị giới hạn bởi việc đọc weights từ VRAM. BF16 chỉ giảm một nửa số byte phải đọc.</div></div>''',
   take="dtype = số byte + khoảng giá trị + độ mịn. Chọn dtype là chọn đánh đổi giữa ba thứ này.")

# ---------------- 4. VRAM gồm gì ----------------
part(4, "Khi chạy một model, VRAM của tiến trình đi vào những đâu — và đo bằng công cụ nào?")

sd(4, "Đoán trước: weights tính ra 942.3 MiB — nạp xong, nvidia-smi báo bao nhiêu?", '''<div class="grid3">
  <div class="card"><h4>A. ≈ 942 MiB</h4><p>Đúng bằng kích thước weights.</p></div>
  <div class="card"><h4>B. ≈ 1 155 MiB</h4><p>Nhiều hơn weights khoảng 200 MiB.</p></div>
  <div class="card"><h4>C. ≈ 2 018 MiB</h4><p>Gấp đôi weights.</p></div></div>
<div class="qa" style="margin-top:14px"><b>Đáp án</b> <span class="hint">(đoán xong rồi bấm)</span>
  <div class="a"><b>B</b>: nvidia-smi báo 1 155 MiB (lab 2). Nhưng <code>mem_get_info</code> của PyTorch lại báo 2 018 MiB “đã dùng” (notebook cell 4). Hai công cụ, hai con số — Phần này giải thích vì sao.</div></div>''',
   NEW(("nvidia-smi", "công cụ dòng lệnh của NVIDIA, báo VRAM đã dùng trên cả GPU."),
       ("mem_get_info", "hàm PyTorch hỏi CUDA: cả GPU còn trống bao nhiêu, tổng bao nhiêu.")) + '''
<p>Qwen2.5-0.5B: 494 032 768 tham số × 2 byte (BF16) = 942.3 MiB. Ngoài weights, VRAM còn chứa gì, và mỗi công cụ thấy phần nào?</p>''',
   take="Weights chỉ là một phần của VRAM mà tiến trình chiếm.", src="lab/02_vram_breakdown.py · notebook cell 4", cols="one",
   notes="Lab 2 bước 3: nvidia-smi 1 155, reserved 1 012, allocated 958 MiB. 1 155 − 1 012 = 143 MiB là CUDA context + thư viện.")

sd(4, "VRAM của một tiến trình gồm 6 phần — weights chỉ là một trong số đó", IMG("fig3_vram_parts.svg", "VRAM gồm những phần nào", 430),
   READ("Hai thanh: cùng tổng nvidia-smi 1 855 MiB, prefill 2 048 token. Trên: logits mọi vị trí. Dưới: chỉ vị trí cuối.",
        "Xám nhạt: <b>CUDA context</b> — phần cố định của driver (mã kernel, thư viện), ~143 MiB. Xanh: weights. Xanh lá: KV. Cam: logits.",
        "Xám đậm: <b>cache trống</b> — vùng PyTorch đã xin nhưng để trống; hàng dưới 729 MiB vì giữ lại vùng của lần trước.",
        "Ô tím rất nhỏ: “khác” (~8 MiB). Phần tạm không có trong hình vì chỉ sống lúc chạy."),
   take="6 phần: CUDA context, weights, KV cache, phần tạm, logits, cache. Phần tạm chỉ thấy ở đỉnh (Phần 6).", cols="fig",
   src="lab/02_vram_breakdown.py · results/lab2_breakdown.txt",
   notes="Ô nhỏ 'khác (cuBLAS workspace…)' ≈ 8 MiB: suy luận đó là vùng làm việc của cuBLAS, vì nó xuất hiện ngay sau phép matmul đầu tiên (lab 2 bước 2). Phần tạm (activation) không có trong hình vì nó chỉ tồn tại trong lúc forward. CUDA 12.2+ nạp kernel lười (lazy loading) để bớt phần context; không có con số chính thức nên ta đo.")

sd(4, "Mỗi phần VRAM khớp với một phép tính tay", CALC([
    "<b>Weights</b>: 494 032 768 × 2 byte = <b>942.3 MiB</b>. Đo được 950 MiB (giải thích phần dư ở bên phải).",
    "<b>KV cache</b>: 2 048 token × 12 288 byte = <b>24 MiB</b> — khớp tới từng byte.",
    "<b>Logits mọi vị trí</b>: 2 048 × 151 936 × 2 byte = <b>593.5 MiB</b>. Chỉ vị trí cuối: 0.3 MiB.",
    "<b>CUDA context + thư viện</b> = nvidia-smi − reserved (vùng PyTorch đang giữ, Phần 5) ≈ <b>143 MiB</b>."],
    "Weights, KV, logits có công thức. Phần tạm thì phải đo một lần cho mỗi model (Phần 6)."),
   f'''<p>{M_}Notebook cell 6 kiểm tra lại ở prompt 4 096 token:</p><pre class="out">{E(o6)}</pre>
<p>{M_}Phần dư 7.874 MiB của weights là do allocator làm tròn kích thước khối: 292 khối xin tổng 942.293 MiB, khối thật tổng 950.167 MiB (lab 7).</p>''',
   take="Weights, KV cache, logits: tính tay được, khớp số đo. Phần tạm: đo một lần cho mỗi model.",
   src="lab/02_vram_breakdown.py · lab/07_checks.py · notebook cell 6",
   notes="Buffer của model chỉ 256 byte (lab 7). Context: CUDA context + thư viện = nvidia-smi − mốc gốc (0) − reserved.")

sd(4, "Bốn cách đo, bốn con số — và trên WSL2 chúng còn lệch nhau", TABLE(
    ["công cụ", "đo cái gì (trên máy này)"],
    [["<code>memory_allocated</code>", "VRAM đang chứa tensor — khớp tính tay tới byte"], ["<code>memory_reserved</code>", "VRAM PyTorch đang giữ, gồm cả phần trống"],
     ["<code>nvidia-smi</code>", "driver báo VRAM đã dùng = CUDA context + reserved"], ["<code>mem_get_info</code>", "trống / tổng của cả GPU — báo “đã dùng” 1 026 MiB ngay từ đầu"]]),
   f'''<p>{M_}Trước khi chạy: nvidia-smi báo 0 MiB đã dùng, nhưng mem_get_info báo trống chỉ 5 118 MiB. Lab 1 xin thật được 5 632 MiB vẫn ở tốc độ VRAM.</p>
<p>{E_}Suy luận: trên Windows, bộ nhớ GPU do WDDM (hệ thống quản lý GPU của Windows) điều khiển; mem_get_info có thể trả về “ngân sách” WDDM đặt. Chưa có tài liệu chính thức.</p>''',
   take="Tiến trình dùng bao nhiêu: max_memory_allocated (đỉnh của memory_allocated). GPU còn chỗ không (WSL2): xin thật để đo.", cols="one",
   src='notebook cell 2 · <a href="https://docs.pytorch.org/docs/2.14/notes/cuda.html">PyTorch memory management</a> · <a href="https://docs.nvidia.com/cuda/wsl-user-guide/index.html">CUDA on WSL</a>',
   notes=f"Output notebook cell 2: <pre>{E(o2)}</pre> nvidia-smi trong WSL (lab 1) và trên Windows WDDM (lab 7) đều báo 0 MiB đã dùng trước khi chạy. NVIDIA WSL guide §4.2: NVML (nvidia-smi) chưa hỗ trợ mọi truy vấn trên WSL. Docs PyTorch: memory_allocated để 'monitor memory occupied by tensors'.")

# ---------------- 5. Allocator ----------------
part(5, "Vì sao xóa tensor mà nvidia-smi không giảm — và vì sao còn chỗ trống mà vẫn OOM?")

sd(5, "del tensor chưa trả VRAM: PyTorch giữ vùng nhớ lại để dùng cho tensor sau", f'''<pre>{code('y = torch.empty(512 * MiB, dtype=torch.uint8, device="cuda")' + chr(10) + 'del y                      # về cache của PyTorch' + chr(10) + 'torch.cuda.empty_cache()   # trả phần trống về driver')}</pre>
<p class="lbl" style="margin-top:6px">Output thật (cell 7, MiB). *Cột cuối: theo mem_get_info</p>{T7}''',
   NEW(("caching allocator", "bộ cấp phát VRAM của PyTorch: tensor bị xóa thì vùng nhớ được giữ lại."),
       ("empty_cache", "trả phần cache đang trống về driver; không xóa tensor đang sống.")) + f'''
<p>{S_}Xin VRAM từ driver chậm, nên PyTorch giữ lại. Sau <code>del</code>, reserved vẫn 2 414: thiết kế, không phải rò rỉ.</p>
<p>{M_}Reserved 2 414 có từ trước (vùng của cell 5–6). Cột cuối hơn reserved ~1 060: ~1 026 mem_get_info báo sẵn từ đầu (cell 4), phần còn lại chưa rõ.</p>''',
   take="nvidia-smi cao chưa chắc là rò rỉ: xem memory_allocated trước.",
   src='notebook cell 7 · <a href="https://docs.pytorch.org/docs/2.14/notes/cuda.html">PyTorch 2.14: CUDA semantics</a>',
   notes="Reserved trước khi xin là 2 414 MiB vì cache còn giữ vùng của cell 5–6. empty_cache() hiếm khi cần, trừ khi một tiến trình khác cần chỗ.")

sd(5, "Đoán trước: còn 1 448 MiB trống, xin 1 100 MiB liền có được không?", CALC([
    "Lab 6 giới hạn tiến trình ở <b>2 048 MiB</b> để thấy OOM trên WSL2.",
    "Xin 30 khối × 40 MiB = 1 200 MiB (nằm trong 1 vùng), rồi trả xen kẽ 15 khối → <b>600 MiB đang dùng + 600 MiB trống</b>, rời rạc.",
    "Dưới trần còn được xin thêm: 2 048 − 1 200 = <b>848 MiB</b>.",
    "Tổng chỗ trống: 600 + 848 = <b>1 448 MiB</b>, lớn hơn 1 100 MiB cần xin."]),
   '''<div class="qa"><b>Dự đoán của bạn?</b> <span class="hint">(ghi ra giấy rồi bấm)</span>
  <div class="a">Mặc định: <b>OOM</b>. Bật <code>expandable_segments:True</code>: <b>thành công</b>, reserved 1 700 MiB. Hai slide sau giải thích vì sao.</div></div>
<p>Tensor cần địa chỉ <b>liền nhau</b>. 600 MiB trống rời rạc có ghép thành khoảng liền được không?</p>''' +
   NEW(("vùng · khối · địa chỉ", "vùng (segment) = một lần allocator xin VRAM từ driver; khối = phần của vùng cấp cho một tensor; địa chỉ = vị trí của từng byte."),
       ("expandable_segments", "tùy chọn allocator: một dải địa chỉ dài, gắn và gỡ bộ nhớ thật từng phần.")),
   take="“Đủ tổng chỗ trống” và “có một khoảng liền đủ lớn” là hai chuyện khác nhau.",
   src="lab/06_allocator.py · results/lab6_allocator.txt · notebook cell 8",
   notes="Trần 2 GiB đặt bằng torch.cuda.set_per_process_memory_fraction. Mỗi chế độ chạy trong một tiến trình con, vì biến môi trường của allocator phải đặt trước khi CUDA khởi tạo.")

sd(5, "Phân mảnh: chỗ trống bị giữ trong vùng cũ, phải xin vùng mới nên vượt trần", IMG("fig7b_fragmentation_rows.svg", "phân mảnh: địa chỉ và bộ nhớ thật", 420),
   READ("Mỗi chế độ 2 hàng: <b>địa chỉ</b> và <b>bộ nhớ thật</b>. Nét đỏ: trần 2 048 MiB.",
        "Xanh: tensor đang dùng. Xám: đã trả nhưng bị giữ. Viền đứt: đã gỡ bộ nhớ thật.") +
   NEW(("phân mảnh", "đủ tổng chỗ trống nhưng không có một khoảng liền đủ lớn."),
       ("gắn · gỡ", "gắn: nối dải địa chỉ với VRAM thật để dùng được; gỡ: trả VRAM thật, giữ địa chỉ.")),
   take="expandable_segments tách địa chỉ khỏi bộ nhớ thật, nên dùng lại được các mẩu trống.", cols="fig", grid="2.3fr 1fr",
   src='lab/06_allocator.py, lab/06b_segments.py · <a href="https://github.com/pytorch/pytorch/blob/5c4886908584029761b579af026dcfb627c84070/c10/cuda/CUDACachingAllocator.cpp#L345-L384">PyTorch allocator source</a>',
   notes="Mặc định: khối lớn (> 2 MB) xin bằng cudaMalloc đúng kích thước cần; allocator chỉ trả về driver những vùng không bị chia nhỏ (release_blocks chỉ giải phóng khối có !block->prev && !block->next, CUDACachingAllocator.cpp dòng 4250–4264). Docs gọi các mẩu trống không dùng được là 'slivers'. expandable_segments: docs 'one segment (per stream) that grows as necessary … appended to the end of the segment'. Lab 6b (memory_snapshot): bước A, lúc trả tensor, reserved vẫn 1 200 (bộ nhớ thật CHƯA gỡ); bước B, xin 1 100 MiB thiếu chỗ, allocator mới gỡ bộ nhớ thật của 15 mẩu trống rồi thử lại; khối mới bắt đầu ở +1 200 MiB (địa chỉ thấp nhất còn vừa); reserved 1 700, 15 vùng.")

sd(5, "Từng bước: cùng một yêu cầu 1 100 MiB, mặc định thì OOM, expandable_segments thì được", '''<div class="grid2">
  <div class="card"><h4>① Mặc định</h4><p>1. 600 MiB trống nằm kẹt trong vùng 1 200 MiB, vì vùng còn 15 tensor đang sống.</p><p>2. Allocator chỉ trả về driver <b>cả vùng</b>, nên không trả được 600 MiB đó.</p><p>3. Không mẩu trống nào đủ 1 100 MiB liền → xin <b>vùng mới</b> 1 100 MiB.</p><p>4. 1 200 + 1 100 = 2 300 &gt; 2 048 → <b>OOM</b>.</p></div>
  <div class="card"><h4>② expandable_segments</h4><p>1. Lúc trả tensor: chưa gỡ gì, reserved vẫn 1 200 MiB.</p><p>2. Xin 1 100 MiB thiếu chỗ → allocator <b>gỡ</b> VRAM thật của 15 mẩu trống (600 MiB), giữ địa chỉ.</p><p>3. Khối mới đặt ở địa chỉ thấp nhất còn vừa: cuối dải, +1 200 MiB.</p><p>4. 600 + 1 100 = 1 700 ≤ 2 048 → <b>thành công</b>.</p></div></div>''',
   lead=f"{M_}Lab 6b nhìn vào bên trong allocator bằng memory_snapshot():",
   take="Khác biệt duy nhất: có trả lại được VRAM thật của các mẩu trống nằm giữa vùng hay không.",
   src='lab/06b_segments.py · results/lab6b_segments.txt · <a href="https://github.com/pytorch/pytorch/blob/5c4886908584029761b579af026dcfb627c84070/c10/cuda/CUDACachingAllocator.cpp#L4250-L4264">CUDACachingAllocator.cpp 4250–4264</a>',
   notes="Bước B của lab 6b: reserved 1 700 MiB, 15 vùng: 14 vùng 40 MiB đứng riêng, vùng cuối 1 140 MiB = mẩu 40 MiB thứ 15 + khối 1 100 MiB mới. Mặc định: release_blocks chỉ giải phóng khối có !block->prev && !block->next.")

sd(5, "Đây là ý tưởng bộ nhớ ảo của hệ điều hành — và sẽ gặp lại ở PagedAttention", '''<div class="grid3">
  <div class="card"><h4>Hệ điều hành (RAM)</h4><p>Chương trình thấy địa chỉ liền nhau. RAM thật chia thành trang (thường 4 KiB), nằm rời rạc, nối bằng bảng trang.</p></div>
  <div class="card"><h4>expandable_segments</h4><p>Dùng API bộ nhớ ảo của CUDA. Đơn vị gắn/gỡ nhỏ nhất 2 MiB (đo); PyTorch gắn/gỡ theo khối 20 MiB.</p></div>
  <div class="card"><h4>PagedAttention (vLLM)</h4><p>KV cache chia thành block. Bảng của vLLM nối block theo thứ tự request thấy (block logic) với chỗ thật trong VRAM. Ch6, Ch9.</p></div></div>''',
   NEW(("bộ nhớ ảo", "chương trình thấy địa chỉ liền nhau, còn bộ nhớ thật bên dưới chia thành trang rời rạc.")) + '''
<p>Minh họa ý niệm: địa chỉ = số nhà, bộ nhớ thật = đất. Mặc định: mua nguyên lô; lô còn 1 căn có người thì không bán lại được. expandable_segments: phố đã đánh số sẵn; khi thiếu đất thì thu đất của căn bỏ trống để xây dãy mới.</p>''',
   take="“Địa chỉ liền nhau, bộ nhớ thật rời rạc” là ý tưởng quản lý bộ nhớ quan trọng nhất của serving.", cols="one",
   src='lab/06b_segments.py · <a href="https://docs.nvidia.com/cuda/cuda-driver-api/group__CUDA__VA.html">CUDA VMM API</a> · <a href="https://arxiv.org/abs/2309.06180">Kwon et al. 2023</a>',
   notes="Chỗ ví dụ sai: đất chỉ thu theo lô 20 MiB, và chỉ khi thiếu chỗ hoặc gọi empty_cache() — không phải ngay lúc trả tensor; con phố dài khoảng 1.125 lần tổng VRAM (mã nguồn dòng 421), không vô hạn; việc gắn/gỡ tốn thời gian (có đồng bộ GPU). API: cuMemAddressReserve, cuMemCreate, cuMemMap, cuMemSetAccess, cuMemUnmap (blog NVIDIA). 2 MiB: cuMemGetAllocationGranularity trên máy này. Mỗi mẩu 40 MiB trong lab đúng bằng 2 khối 20 MiB, nên trả lại được trọn 600 MiB. PagedAttention lấy cảm hứng trực tiếp từ bộ nhớ ảo (Kwon et al. 2023) nhưng KHÔNG dùng API bộ nhớ ảo của CUDA: kernel attention tra bảng để đọc các block rời rạc.")

sd(5, "Thông báo OOM đã chỉ ra phân mảnh — nếu biết đọc dòng “reserved but unallocated”", '''<pre class="out">CUDA out of memory. Tried to allocate 1.07 GiB.
GPU 0 has a total capacity of 6.00 GiB of which 3.83 GiB is free.
2.00 GiB allowed; Of the allocated memory 600.00 MiB is allocated by PyTorch,
and 600.00 MiB is reserved by PyTorch but unallocated.
If reserved but unallocated memory is large try setting
PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True to avoid fragmentation.</pre>
<div class="grid3">
  <div class="card"><h4>Tried to allocate</h4><p>Khối đang xin: 1 100 MiB.</p></div>
  <div class="card"><h4>allocated by PyTorch</h4><p>Tensor đang sống: 600 MiB.</p></div>
  <div class="card"><h4>reserved but unallocated</h4><p>Cache trống. Lớn mà vẫn OOM → <b>phân mảnh</b>.</p></div></div>''',
   lead=f"{M_}Output thật lab 6 (rút gọn). “3.83 GiB is free” là của cả GPU; tiến trình bị chặn ở “2.00 GiB allowed” (trần lab đặt). Vì sao đúng 3.83: chưa rõ.",
   take="Bật expandable_segments khi dòng “reserved but unallocated” lớn và kích thước tensor thay đổi giữa các lần chạy.",
   src='lab/06_allocator.py · results/lab6_allocator.txt · <a href="https://docs.pytorch.org/docs/2.14/notes/cuda.html">PyTorch: PYTORCH_ALLOC_CONF</a>',
   notes="'3.83 GiB is free' là của cả GPU, không phải của tiến trình bị giới hạn 2 GiB. PyTorch 2.14: biến chính đổi tên thành PYTORCH_ALLOC_CONF; PYTORCH_CUDA_ALLOC_CONF chỉ còn là tên cũ để tương thích (thông báo lỗi vẫn in tên cũ). expandable_segments vẫn ghi 'experimental, default: False' — đo lại trên workload của bạn. Biến phải đặt trước khi CUDA khởi tạo.")

# ---------------- 6. Đỉnh prefill ----------------
part(6, "Prompt dài thì phần nào phình to nhất — và khi vượt VRAM nhanh thì chuyện gì xảy ra?")

sd(6, "Đoán trước: prompt dài thì phần nào chiếm VRAM nhiều nhất?", '''<div class="grid3">
  <div class="card"><h4>A. KV cache</h4><p>12 KiB mỗi token với Qwen2.5-0.5B.</p></div>
  <div class="card"><h4>B. Phần tạm</h4><p>? KiB mỗi token — không có công thức sẵn, phải đoán.</p></div>
  <div class="card"><h4>C. Logits</h4><p>151 936 điểm × 2 byte cho mỗi token.</p></div></div>''',
   NEW(("forward", "một lần chạy model từ đầu vào tới logits (prefill là một lần forward cả prompt)."),
       ("phần tạm (activation)", "kết quả trung gian của từng layer trong lúc forward; dùng xong là bỏ.")) + '''
<p>Ghi đáp án cho <b>hai</b> trường hợp: (1) model tính logits cho mọi vị trí của prompt; (2) chỉ tính logits ở vị trí cuối.</p>
<p>Gợi ý: nhân thử mỗi con số với 10 000 token.</p>''',
   take="Đáp án đo bằng notebook ở slide sau.", cols="one",
   notes="Phần lớn người học đoán KV cache, vì đó là thứ được nhắc nhiều nhất khi nói về bộ nhớ LLM.")

sd(6, "Đo bằng notebook: prompt 4 096 token, logits mọi vị trí cần 1 251 MiB, chỉ vị trí cuối 199 MiB", f'''<pre>{code(chr(10).join([
    'w = torch.cuda.memory_allocated()          # đã có weights',
    'x = torch.randint(100, 20000, (1, 4096), device="cuda")',
    'for keep in [False, True]:',
    '    torch.cuda.reset_peak_memory_stats()   # đặt lại "đỉnh"',
    '    with torch.no_grad():',
    '        out = model(x, use_cache=True,',
    '                    **({"logits_to_keep": 1} if keep else {}))']))}</pre>
<p class="lbl" style="margin-top:6px">Output thật (cell 5, thành bảng): max_memory_allocated() − w</p>{T5}''',
   NEW(("no_grad", "tắt việc ghi lại để tính gradient. Khi training, PyTorch (autograd) phải giữ phần tạm để tính ngược; inference thì không cần.")) + '''
<p><code>logits_to_keep=1</code>: chỉ tính logits ở vị trí cuối. Đỉnh đo bằng max_memory_allocated, sau khi reset.</p>
<p>Ba lỗi đo hay gặp: quên reset (“đỉnh” là của bước trước); đọc nvidia-smi rồi kết luận rò rỉ; quên <code>no_grad</code>.</p>''',
   take="Logits mọi vị trí lớn nhất. Nhưng 1 251 ≠ 199 + logits: hai đỉnh ở hai lúc khác nhau (vài slide sau).",
   src='notebook cell 5 · <a href="https://docs.pytorch.org/docs/2.14/notes/autograd.html">PyTorch autograd</a> · <a href="https://huggingface.co/docs/transformers/model_memory_anatomy">HF: model memory anatomy</a>',
   notes="Training còn cần gradient và trạng thái optimizer (Adam: 8 byte/tham số — HF model memory anatomy). Trong torch.no_grad() không lưu gì cho backward. Công cụ sâu hơn: torch.cuda.memory._record_memory_history() rồi _dump_snapshot('snap.pickle'), mở bằng pytorch.org/memory_viz. 1 251 ÷ 199 ≈ 6.3.")

sd(6, "Logits mọi vị trí lớn nhất; bỏ logits đi thì phần tạm lại lớn hơn KV cache", IMG("fig5_prefill_peak.svg", "đỉnh VRAM lúc prefill theo độ dài prompt", 440),
   READ("Mỗi cột là đỉnh VRAM của một lần prefill Qwen2.5-0.5B (MiB).",
        "4 cột trái: chỉ logits cuối, prompt 2k–32k. 4 cột phải: logits mọi vị trí, lab chỉ đo tới 12k (tính tay ở Phần 7: 16k đã vượt mốc).",
        "Xanh: weights. Xanh lá: KV cache. Tím: phần tạm. Cam: logits. Nét đỏ đứt: mốc VRAM nhanh 5 632 MiB.") + f'''
<p>{M_}Mọi phần trừ weights đều tăng tuyến tính theo độ dài prompt: prompt dài gấp đôi thì phần biến đổi gấp đôi.</p>''',
   take="Khi đã bỏ logits, thứ lớn nhất lúc prefill là phần tạm, không phải KV cache.", cols="fig",
   src="lab/04_prefill_peak.py · results/lab4_prefill_peak.txt",
   notes="'Phần tạm' = đỉnh − weights − KV − logits. Ở các cột phải, tím vẫn có nhưng chỉ 12–35 MiB nên không nhìn thấy (slide sau giải thích). Tăng theo batch: giả định, lab chỉ đo batch 1.")

sd(6, "Mỗi token prompt tốn: logits 296.75 KiB, phần tạm ≈ 36 KiB, KV cache 12 KiB", CALC([
    "<b>Logits</b>: 151 936 × 2 byte = 303 872 byte ≈ <b>296.75 KiB</b> mỗi token. 12 288 token → 3 561 MiB chỉ cho logits.",
    f"{M_}<b>Phần tạm</b> (chỉ logits cuối): 1 152.3 MiB ở 32 768 token ≈ <b>36 KiB</b> mỗi token.",
    "<b>KV cache</b>: 12 288 byte = <b>12 KiB</b> mỗi token. Phần tạm gấp khoảng 3 lần."],
    "Qwen2.5-1.5B: phần tạm khoảng 65 KiB/token, KV cache 28 KiB/token (lab 4)."),
   f'''<p>{E_}Phần tạm chủ yếu là kết quả trung gian của MLP (khối biến đổi riêng từng token trong mỗi layer, Ch1): vector 4 864 chiều × 2 byte; 3 vector ≈ 28.5 KiB — cùng cỡ số đo.</p>
<p>Phần tạm phụ thuộc kiến trúc và kernel, nên phải <b>đo</b> một lần cho mỗi model.</p>''',
   take="Logits ≫ phần tạm > KV cache, tính cho mỗi token prompt lúc prefill.",
   src="lab/04_prefill_peak.py · config Qwen2.5 (vocab 151 936, intermediate_size 4 864)",
   notes="36 KiB/token = 1 152.3 MiB × 1 024 ÷ 32 768 ≈ 36.009 KiB. 4 864 × 2 byte × 3 = 29 184 byte = 28.5 KiB. Engine khác (vLLM, llama.cpp) có kernel khác nên phần tạm khác.")

sd(6, "Đỉnh là một thời điểm: phần tạm của các layer và logits không có mặt cùng lúc", TABLE(
    ["prefill 8 192 token, trừ weights (MiB)", "logits chỉ vị trí cuối", "logits MỌI vị trí"],
    [["(1) đỉnh trong giai đoạn các layer", "390", "390"], ["(2) còn sống ngay trước LM head", "118", "118"], ["(3) đỉnh của cả lần forward", "390", "<b>2 492</b>"]]),
   NEW(("LM head", "lớp cuối của model, biến vector của mỗi token thành logits.")) + f'''
<p>{M_}Ở cả hai chế độ, phần tạm ≈ 294 MiB xuất hiện trong lúc chạy các layer rồi được giải phóng. Trước LM head chỉ còn 118 MiB: KV cache 96 + 22 khác.</p>
<p>Chế độ mọi vị trí tạo logits 2 374 MiB <b>sau đó</b>: đỉnh = 118 + 2 374 = 2 492. Vì vậy cột tím ở hình trước gần như biến mất.</p>''',
   take="Đỉnh không phải tổng mọi thứ từng xuất hiện. Không cộng phần tạm của layer vào chế độ logits mọi vị trí.",
   src="lab/04b_peak_timeline.py · results/lab4b_peak_timeline.txt",
   notes="Lab 4b gắn hook ngay trước LM head. Ở chế độ mọi vị trí, 'phần tạm' trong Hình 6 chỉ 12–35 MiB (≈ 3 KiB/token ở 8k–12k token, ≈ 6 KiB/token ở 2k). Đây là lý do công thức ngân sách (Phần 7) dùng phần tạm khác nhau cho hai chế độ.")

sd(6, "Vượt mốc 5 632 MiB, mỗi 1 024 token nhảy từ 485 lên 723 ms — lời giải của câu hỏi đầu chương", IMG("fig6_spill.svg", "thời gian prefill theo độ dài prompt, Qwen2.5-1.5B", 430),
   READ("Trục ngang: độ dài prompt (token). Trục dọc: ms cho mỗi 1 024 token.",
        "Số trên điểm: đỉnh VRAM (MiB). Điểm đỏ: đỉnh vượt mốc 5 632 MiB.") + f'''
<p>{M_}8 192 → 28 672 token: tăng đều 248 → 485 ms. 30 720 (đỉnh 5 752 MiB): 723 ms. 32 768 (5 930): 953 ms.</p>
<p>Câu đầu chương: 485 × 28 ≈ 13.6 s; 953 × 32 ≈ 30.5 s. Đáp án: <b>B</b>. {E_}Phần tăng đều có lẽ là A. C chưa kiểm tra (lab 5 không đo nhiệt, xung).</p>''',
   take="Thời gian nhảy vọt đúng lúc đỉnh VRAM vượt mốc đo ở lab 1.", cols="fig",
   src="lab/05_spill_curve.py · results/lab5_spill.txt",
   notes="Suy luận từ thời gian nhảy vọt đúng lúc đỉnh vượt mốc đo ở lab 1; lab chưa xác định tensor nào cụ thể bị đặt ở RAM. Phần tăng đều được suy luận là do attention tốn hơn khi prompt dài (chưa tách riêng). Lab 5 có warm-up riêng nên dùng lab 5 khi nói về thời gian; lab 4 lẫn warm-up.")

sd(6, "Trên máy này, đỉnh allocated dự báo lúc chậm tốt hơn đỉnh reserved", TABLE(
    ["prompt (Qwen2.5-1.5B)", "đỉnh allocated", "đỉnh reserved", "ms / 1k token"],
    [["16 384", "4 442", "4 960", "324"], ["24 576", "5 186", "<b>5 878</b>", "415"], ["26 624", "5 380", "chưa đo", "452"], ["28 672", "5 558", "<b>6 332</b>", "485"], ["30 720", "<b>5 752</b>", "<b>6 568</b>", "<b>723</b>"]]),
   f'''<p>{M_}Đỉnh reserved đã vượt mốc 5 632 MiB từ 24 576 token, nhưng thời gian chưa nhảy (415 → 452 → 485 ms). Chỉ khi đỉnh <b>allocated</b> vượt mốc thì thời gian mới nhảy.</p>
<p>{E_}Reserved 6 332 còn lớn hơn cả VRAM 6 144 mà chưa chậm. Suy luận: WDDM có thể đẩy khối cache đang trống ra RAM trước. Chưa kiểm chứng.</p>
<p>Quan sát trên một máy, một model; hệ thống khác hãy đo lại.</p>''',
   take="Trên laptop này: so đỉnh allocated với mốc ~5 632 MiB để biết có sắp chậm không.",
   src="lab/07_checks.py · results/lab7_checks.txt · lab/05_spill_curve.py (hàng 26 624: allocated và thời gian từ lab 5)",
   notes="Về nguyên tắc, cái chiếm VRAM thật là vùng PyTorch giữ (reserved), không chỉ tensor đang sống. 452 ms là điểm 26 624 token của lab 5 (không có trong bảng lab 7).")

# ---------------- 7. Ngân sách VRAM ----------------
part(7, "Trước khi chạy, làm sao biết một model + một prompt có vừa VRAM nhanh không?")

sd(7, "Công thức ngân sách: cộng các phần đã đo, rồi so với mốc ~5 632 MiB", CALC([
    "<b>logits_to_keep=1</b>: đỉnh ≈ CUDA context + weights + n × b × (KV/token + phần tạm/token) + b × vocab × 2 byte",
    "<b>logits mọi vị trí</b>: đỉnh ≈ CUDA context + weights + n × b × (KV/token + vocab × 2 byte + phần tạm/token)",
    "So phần tensor (mọi thứ trừ CUDA context) với mốc <b>~5 632 MiB</b> đo ở lab 1."]),
   '''<p><b>n</b>: số token của prompt. <b>b</b>: batch (số request cùng lúc). CUDA context ≈ 143 MiB (lab 2). KV/token: công thức Ch1. vocab = 151 936.</p>
<p>Phần tạm/token đo cho từng model, và <b>khác nhau giữa hai chế độ</b>. 0.5B: ≈ 36 KiB khi chỉ giữ logits cuối; ≈ 2.92 KiB khi tính mọi vị trí (35.0 MiB ở 12 288 token, lab 4). Cộng cả hai là tính trùng.</p>''',
   take="Đỉnh lúc prefill = phần cố định + (số token × batch) × chi phí mỗi token.",
   src="lab 1, 2, 4 · lecture mục 5",
   notes="Mốc đo theo bước 256 MiB nên giới hạn thật nằm trong khoảng 5 632–5 888 MiB. 0.5B mọi vị trí: 35.0 MiB ở 12 288 token; 1.5B: 14.0 MiB ở 4 096 token ≈ 3.5 KiB/token. Batch > 1: giả định tuyến tính, chưa đo.")

sd(7, "Ví dụ: Qwen2.5-1.5B, prompt 16 384 token — tính tay 4 441.8 MiB, đo được 4 442 MiB", CALC([
    f"{M_}Weights BF16: <b>2 953.4 MiB</b> (đo; lý thuyết 1 543 714 304 × 2 byte ≈ 2 944.4 MiB, chênh do làm tròn khối).",
    "KV/token = 2 × 28 layer × 2 KV head × 128 head_dim × 2 byte = 28 672 byte. KV = 16 384 × 28 672 = <b>448 MiB</b>.",
    "Phần tạm: 16 384 × 65.006 KiB = <b>1 040.1 MiB</b>.",
    "Logits chỉ vị trí cuối: 151 936 × 2 byte ≈ <b>0.3 MiB</b>."],
    "2 953.4 + 448 + 1 040.1 + 0.3 ≈ <b>4 441.8 MiB</b> &lt; 5 632 → vừa. Đo thật: 4 442 MiB (lab 4), 4 443 MiB (lab 5)."),
   f'''<p>{M_}Hệ số phần tạm 65.006 KiB/token lấy từ một lần đo: 2 080.2 MiB × 1 024 ÷ 32 768.</p>
<p>Công thức khớp số đo tới dưới 1 MiB. Mọi phần đều tuyến tính theo số token, nên một lần đo đủ dự báo các độ dài khác.</p>''',
   take="Tính trước được đỉnh VRAM cho một prompt, sai dưới 1 MiB so với đo thật.",
   src="lab/04_prefill_peak.py · lab/05_spill_curve.py",
   notes="Lab 4 có chạy 1.5B ở 32 768 token dù đỉnh 5 930 MiB đã vượt mốc: số allocated không bị ảnh hưởng bởi việc tràn, nên hệ số 65.006 KiB/token lấy từ lần chạy đó vẫn đúng; chỉ thời gian của nó không dùng được.")

sd(7, "Tự kiểm tra: Qwen2.5-1.5B chạy prompt dài tối đa bao nhiêu thì vẫn nhanh?", '''<div class="qa"><b>Câu hỏi.</b> Dùng số ở slide trước: weights 2 953.4 MiB, mỗi token KV 28 KiB + phần tạm 65.006 KiB, mốc 5 632 MiB. Prompt tối đa ≈ ? <span class="hint">(tự tính rồi bấm)</span>
  <div class="a">Mỗi token: 28 + 65.006 = 93.006 KiB. Chỗ còn: 5 632 − 2 953.4 = 2 678.6 MiB = 2 742 886 KiB. Chia: 2 742 886 ÷ 93.006 ≈ <b>29 491 token</b>.</div></div>
<div class="qa"><b>Đối chiếu.</b> Lab 5 đo được gì quanh mốc này? <span class="hint">(bấm)</span>
  <div class="a">28 672 token vẫn nhanh (485 ms/1k token); 30 720 token đã chậm (723 ms/1k token). Mốc tính tay 29 491 nằm trong khoảng 28 672–30 720 ✓</div></div>''',
   '''<p>Đây chính là câu hỏi mở đầu, giờ trả lời được <b>trước khi chạy</b>.</p>
<p>Tự tính trên giấy trước khi bấm. Nếu bước nào kẹt, quay lại slide công thức.</p>''',
   take="Ngân sách VRAM dự báo đúng điểm tràn đo được.", src="lab 4, lab 5 · lecture mục 5 ví dụ 2")

sd(7, "Một dòng logits_to_keep=1 nâng giới hạn của 0.5B từ ~15 382 lên đủ 32 768 token", CALC([
    "<b>Mọi vị trí</b>: mỗi token 12 (KV) + 296.75 (logits) + 2.92 (phần tạm ở chế độ này, slide công thức) = <b>311.67 KiB</b>.",
    "(5 632 − 950.2) × 1 024 ÷ 311.67 ≈ <b>15 382 token</b>.",
    "<b>Chỉ vị trí cuối</b>: mỗi token 48.01 KiB → ≈ 99 859 token theo bộ nhớ."],
    "Nhưng cửa sổ ngữ cảnh của model chỉ 32 768 token (config) → giới hạn thật <b>32 768</b>, gấp hơn 2 lần."),
   f'''<p>{M_}Độ dốc đo được: (4 690.1 − 950.2) × 1 024 ÷ 12 288 ≈ 311.66 KiB/token, khớp với tính tay.</p>
<p>Đây là lý do engine serving không bao giờ tính logits cho cả prompt: chỉ token cuối cần logits để chọn token tiếp theo.</p>''',
   take="Bỏ logits của cả prompt là tối ưu bộ nhớ rẻ nhất: một dòng code.",
   src='lab/04_prefill_peak.py · <a href="interactive/vram-planner.html">▶ mô phỏng ngân sách VRAM</a>',
   notes="48.01 KiB = 12 (KV) + 36.009 (phần tạm). Mô phỏng vram-planner dùng các hệ số đo ở chương này; chỗ nào là ước tính (INT8/INT4, batch > 1) đều ghi rõ. Bài tập: 4 request × 4 096 token, 0.5B, logits cuối → ≈ 950.2 + 192 + 576.15 + 1.16 ≈ 1 719.5 MiB tensor + 143 MiB context (giả định phần tạm tỉ lệ với batch — chưa đo).")

# ---------------- 8. Tổng kết ----------------
part(8, "Ghép lại: từ một request tới từng MiB VRAM, và biết trước khi nào máy sắp chậm.")

sd(8, "Ứng dụng: vLLM dành sẵn gần hết VRAM còn lại cho KV cache ngay lúc khởi động", CALC([
    "Ngân sách = <code>gpu_memory_utilization</code> × VRAM tổng.",
    "Nạp weights, chạy thử để biết phần tạm và CUDA graph (chuỗi kernel ghi sẵn để phát lại bằng 1 lệnh, Ch3; tốn thêm bộ nhớ) cần bao nhiêu.",
    "Phần còn lại dành sẵn cho KV cache (v0.36 mặc định: đo bộ nhớ thật còn trống sau khi chụp CUDA graph)."]),
   NEW(("gpu_memory_utilization", "tham số vLLM: phần VRAM tổng dành cho engine.")) + f'''
<p>KV cache tăng theo số token × số request (Phần 7); engine phục vụ nhiều request cùng lúc nên cần nhiều chỗ cho KV. {S_}Vì vậy nvidia-smi báo vLLM chiếm gần hết VRAM ngay khi khởi động.</p>
<p>Không đủ chỗ cho request dài nhất: báo lỗi lúc khởi động. Sửa: giảm <code>max_model_len</code> (độ dài tối đa 1 request) hoặc <code>max_num_seqs</code> (số request cùng lúc), hay <code>enforce_eager</code> (tắt CUDA graph).</p>''',
   take="Serving engine làm đúng việc của Phần 7: lập ngân sách VRAM một lần, lúc khởi động.",
   src='<a href="https://docs.vllm.ai/en/stable/configuration/engine_args.html">vLLM engine args</a> · <a href="https://docs.vllm.ai/en/latest/configuration/conserving_memory.html">vLLM: conserving memory</a>',
   notes="vLLM v0.36.0 có 2 cách: (1) ước tính — available_kv = requested_memory − non_kv_cache_memory − cudagraph_memory_estimate (gpu_worker.py), dùng khi tắt extensible KV cache hoặc driver không hỗ trợ; (2) mặc định trên CUDA — extensible KV cache. WSL2 dùng cách nào: chưa kiểm tra. Mặc định gpu_memory_utilization: 1.0 khi bật extensible KV cache, 0.92 khi không — xem docs đúng phiên bản. CUDA graph: ghi lại chuỗi kernel rồi phát lại bằng 1 lệnh, tốn thêm bộ nhớ (Ch3). Học kỹ ở Chương 9.")

sd(8, "6 hiểu sai hay gặp — và số đo trả lời", '''<table class="myth">
  <tr><th style="width:42%">❌ Hiểu sai</th><th>✅ Số đo ở chương này</th></tr>
  <tr><td>Model 3 GB, GPU 6 GB → chạy thoải mái</td><td>Còn KV, phần tạm, logits, CUDA context: 1.5B ở 30 720 token đã vượt (lab 5).</td></tr>
  <tr><td>nvidia-smi báo đầy → rò rỉ bộ nhớ</td><td>Thường là cache của allocator: xem <code>memory_allocated</code> (cell 7).</td></tr>
  <tr><td>del tensor là VRAM được trả</td><td>Về cache của PyTorch; <code>empty_cache()</code> mới trả, và chỉ phần trống.</td></tr>
  <tr><td>Không báo OOM → đủ VRAM</td><td>WSL2 tràn sang RAM, chậm ≈ 65 lần (lab 1).</td></tr>
  <tr><td>BF16 chính xác hơn FP16</td><td>Rộng hơn nhưng kém mịn hơn: 7 so với 10 bit mantissa (lab 3b).</td></tr>
  <tr><td>OOM nghĩa là hết chỗ</td><td>Có thể do phân mảnh: xem “reserved but unallocated” (lab 6).</td></tr></table>''',
   take="Mỗi lần nghi ngờ, quay lại câu hỏi: số đo nói gì?")

sd(8, "Tự kiểm tra: 3 câu — nghĩ ra câu trả lời rồi mới bấm", '''<div class="qa"><b>1.</b> Qwen2.5-1.5B ở FP32 có vừa GPU này không? <span class="hint">(bấm)</span>
  <div class="a">Lý thuyết 1 543 714 304 × 4 byte ≈ 5 888.8 MiB — đã vượt ~5 632 MiB tensor nhanh trước khi chạy prompt nào. WSL2: chậm; Linux: nhiều khả năng OOM (chưa đo).</div></div>
<div class="qa"><b>2.</b> Sau <code>del out</code>, nvidia-smi không giảm. Có rò rỉ không? <span class="hint">(bấm)</span>
  <div class="a">Thường không: vùng nhớ về cache của PyTorch (reserved). Kiểm tra memory_allocated; empty_cache() mới trả về driver.</div></div>
<div class="qa"><b>3.</b> Vì sao <code>logits_to_keep=1</code> cho 0.5B chạy được prompt dài hơn hẳn? <span class="hint">(bấm)</span>
  <div class="a">Bỏ 296.75 KiB/token logits: giới hạn theo bộ nhớ tăng từ ~15 382 lên ~99 859 token (bị chặn ở 32 768 bởi config).</div></div>''',
   take="Làm quiz đầy đủ để được chấm và lưu điểm lên trang chủ.")

sd(8, "Cả chương trong một hình: VRAM của một request đi đâu, và khi đầy thì sao", IMG("fig8_summary.svg", "tổng kết chương 2", 440),
   READ("Trái: một request (model, dtype, prompt, batch).", "Giữa: 6 phần VRAM nó chiếm, mỗi phần kèm công thức hoặc số đo.",
        "Phải: tổng có ≤ VRAM nhanh (~5.6 GiB) không. Có → ~284 GB/s. Không → OOM (Linux) hoặc tràn sang RAM (WSL2).",
        "Dải dưới: cách giảm VRAM và cách đo."), cols="fig",
   take="Tổng 6 phần ≤ VRAM nhanh → ~284 GB/s. Vượt → WSL2 tràn sang RAM, chậm hẳn; Linux thường OOM.",
   notes="Cách giảm: dtype nhỏ hơn (Ch4), logits_to_keep, giới hạn context, prefill từng đoạn (Ch7), KV cache phân trang (Ch6, vLLM).")

sd(8, "5 điều phải nhớ", '''<div class="calc">
  <div class="r"><span class="num">1</span><p><b>GPU đọc từ VRAM</b> (~284 GB/s); L2 chỉ 3 MiB nên weights được đọc lại mỗi bước decode. RAM qua PCIe chỉ ~4.4 GB/s.</p></div>
  <div class="r"><span class="num">2</span><p><b>dtype = byte + khoảng + độ mịn.</b> BF16: 2 byte, khoảng như FP32, kém mịn; sai số nằm ở chỗ lưu số.</p></div>
  <div class="r"><span class="num">3</span><p><b>VRAM = CUDA context + weights + KV + phần tạm + logits + cache.</b> Đỉnh lúc prefill, tăng theo prompt × batch.</p></div>
  <div class="r"><span class="num">4</span><p><b>Đo bằng max_memory_allocated.</b> nvidia-smi gồm cả CUDA context và cache; trên WSL2 mem_get_info không đáng tin.</p></div>
  <div class="r"><span class="num">5</span><p><b>Hết VRAM:</b> WSL2 tràn sang RAM, chậm ≈ 65 lần; Linux thường OOM. OOM có thể do phân mảnh.</p></div></div>''',
   notes="Nếu chỉ nhớ một câu: tính đỉnh lúc prefill, không chỉ weights — và trên laptop này, đo thời gian để biết đã tràn hay chưa.")

S.append('''<section class="slide sd"><div class="crumb"><span>Chương 2 · <b>Tổng kết</b></span><span>Phần 8/8</span></div>
<h2>Bạn đã nắm Chương 2 chưa? Đánh dấu những việc bạn làm được</h2>
<div class="row">
  <div class="col ck" style="flex:1.4">
    <label><input type="checkbox"><span>1. Tính được weights ở FP32/BF16 từ số tham số</span></label>
    <label><input type="checkbox"><span>2. Tách đỉnh prefill thành các phần, biết phần nào tăng theo prompt</span></label>
    <label><input type="checkbox"><span>3. Đọc được thông báo OOM, nhận ra phân mảnh</span></label>
    <label><input type="checkbox"><span>4. Ước tính prompt tối đa cho một model trên GPU 6 GB và kiểm tra bằng đo</span></label>
    <label><input type="checkbox"><span>5. Giải thích vì sao vLLM chiếm gần hết VRAM lúc khởi động</span></label>
  </div>
  <div class="col"><p class="lbl">Bước tiếp theo</p>
    <a class="card" href="lab/ch02_lab.html" style="display:block;margin-bottom:10px;text-decoration:none;color:var(--ink)"><b>1. Notebook</b> — chạy từng cell trên laptop</a>
    <a class="card" href="quiz.html" style="display:block;margin-bottom:10px;text-decoration:none;color:var(--ink)"><b>2. Quiz</b> — cần ≥ 80%</a>
    <a class="card" href="lecture.html#s10" style="display:block;margin-bottom:10px;text-decoration:none;color:var(--ink)"><b>3. 3 câu tự giải thích</b> — gửi để được chấm</a>
    <a class="card" href="interactive/vram-planner.html" style="display:block;text-decoration:none;color:var(--ink)"><b>▶ Mô phỏng ngân sách VRAM</b> — tự kéo model, dtype, prompt</a></div>
</div>
<aside class="notes">Các ô tick được lưu trong trình duyệt (localStorage). Chương chỉ hoàn thành khi làm xong notebook, quiz ≥ 80% và 3 câu tự giải thích đạt.</aside></section>''')

page = f'''<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Slide Chương 2 — GPU, VRAM và quản lý bộ nhớ</title>
<link rel="stylesheet" href="../../design-system/slides.css">
</head>
<body>
<div id="prog"></div>
<div id="stage">
{chr(10).join(S)}
</div>
<div id="notes"></div>
<div id="bar"><a href="../../index.html">Trang chủ</a> · <a href="lecture.html">Bài giảng</a> · <a href="quiz.html">Quiz</a> · <button id="prev" aria-label="slide trước">←</button> <button id="next" aria-label="slide sau">→</button> · <kbd>N</kbd> ghi chú giảng viên · <kbd>← →</kbd> chuyển slide</div>
<script src="../../design-system/slides.js"></script>
</body>
</html>
'''
(CH / "slides.html").write_text(page)
print(len(S), "slides")
