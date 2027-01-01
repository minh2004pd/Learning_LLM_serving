"""Sinh slides.html cho Chương 3 — slidedoc (deck tự đọc) theo skill slide-visual-designer + design-system (phần công cụ chép từ build_slides.py của Chương 1).

  uv run python lectures/ch03-roofline-overhead/build_slides.py

Output trong slide code được đọc thẳng từ lab/ch03_lab.ipynb (đã chạy) để luôn khớp số thật.
"""
import html, json, pathlib, re

CH = pathlib.Path(__file__).resolve().parent
NB = json.load(open(CH / "lab/ch03_lab.ipynb"))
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


def T(term, tip):
    return f'<abbr class="t" title="{E(tip)}">{term}</abbr>'


S = []   # danh sách slide (html)

# Thuật ngữ -> giải thích ngắn. Mỗi slide: lần xuất hiện ĐẦU TIÊN của mỗi thuật ngữ được gắn tooltip (quy tắc: giải thích ngay tại chỗ).
TERMS = {
 "FLOP": "1 phép tính số thực (nhân hoặc cộng)", "TFLOPS": "10^12 phép tính mỗi giây", "arithmetic intensity": "FLOP ÷ byte: mỗi byte đọc vào được dùng cho bao nhiêu phép tính",
 "AI": "arithmetic intensity = FLOP ÷ byte", "roofline": "hiệu năng ≤ min(trần tính, AI × băng thông)", "ridge point": "AI tại chỗ 2 trần gặp nhau = trần tính ÷ băng thông",
 "memory-bound": "bị giới hạn bởi tốc độ đọc bộ nhớ", "compute-bound": "bị giới hạn bởi tốc độ tính", "overhead": "mọi thứ ngoài tính và đọc bộ nhớ: Python, framework, CPU gửi kernel",
 "kernel": "một hàm chạy trên GPU", "GEMV": "nhân ma trận với vector (M = 1) — luôn memory-bound", "CUDA graph": "chụp chuỗi kernel 1 lần, phát lại bằng 1 lệnh",
 "torch.compile": "trình biên dịch của PyTorch; reduce-overhead dùng CUDA graph", "static cache": "KV cache cấp phát sẵn độ dài cố định → shape không đổi",
 "profiler": "công cụ ghi thời gian từng thao tác CPU và kernel GPU", "batch": "số request chạy cùng lúc", "throughput": "tổng token/s cho mọi request",
 "TTFT": "thời gian tới token đầu tiên", "TPOT": "thời gian trung bình mỗi token output", "ITL": "khoảng cách giữa 2 token liên tiếp",
 "p99": "giá trị mà 99% số đo nhỏ hơn", "eager": "PyTorch chạy từng phép, Python gửi từng kernel", "decode": "sinh từng token một", "prefill": "xử lý cả prompt trong 1 lần forward",
 "VRAM": "bộ nhớ riêng của GPU", "MBU": "băng thông đạt được ÷ băng thông đỉnh", "BF16": "số thực 16 bit, 8 bit mũ, 7 bit mantissa",
 "KV cache": "K,V của mọi token đã xử lý", "logits": "điểm số cho mọi token trong từ điển", "CUPTI": "thư viện NVIDIA để ghi thời gian từng kernel", "SM": "Streaming Multiprocessor: cụm lõi tính của GPU (30 SM ở máy này)", "FMA": "fused multiply-add a·b + c = 1 nhân + 1 cộng = 2 FLOP",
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


def slide(layout, kicker, title, body, notes, src=""):
    tb = annotate(f"<h2>{title}</h2>\n  {body}")
    S.append(f'''<section class="slide l-{layout}">
  <div class="kicker">{kicker}</div>{tb}
  {f'<div class="src">{src}</div>' if src else ''}
  <aside class="notes">{notes}</aside>
</section>''')


def IMG(f, alt, h=420):
    """Sơ đồ cơ chế: dùng bản vẽ tay (assets/sketch-dark, Rough.js) nếu có; biểu đồ số liệu: bản chính xác (assets/dark)."""
    d = "sketch-dark" if (CH / "assets/sketch-dark" / f).exists() else "dark"
    return f'<div class="fig"><img src="assets/{d}/{f}" alt="{E(alt)}" style="max-height:{h}px"></div>'






# ======================= Slidedoc (deck TỰ ĐỌC) — khuôn: skill slide-visual-designer, mục "Slidedoc" =======================
PARTS = ["Vấn đề", "FLOP, byte, AI", "Roofline", "Overhead", "CUDA graph", "Batching", "Đo cho đúng", "Tổng kết"]


def sd(part, title, ev, ex="", lead="", take="", src="", notes="", cols=""):
    """Một slide tự đọc: tiêu đề-khẳng định + bằng chứng | giải thích + Nhớ."""
    crumb = f'<div class="crumb"><span>Chương 3 · <b>{PARTS[part - 1]}</b></span><span>Phần {part}/{len(PARTS)}</span></div>'
    body = (f'<div class="doc {cols}"><div class="ev">{ev}</div><div class="ex">{ex}</div></div>' if ex
            else f'<div class="doc one"><div class="ev">{ev}</div></div>')
    tb = annotate(f"<h2>{title}</h2>" + (f'<p class="lead">{lead}</p>' if lead else "") + body + (f'<div class="take">{take}</div>' if take else ""))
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


M_ = '<span class="tag m">đo trên laptop</span>'
S_ = '<span class="tag s">đã xác lập</span>'
E_ = '<span class="tag e">ước tính</span>'

o1 = cell_out("for M in [1, 64, 4096]:")
import re as _re
_rows = [_re.findall(r"[\d,.]+", l) for l in o1.splitlines() if l.startswith("M =")]
AI_TABLE = ('<table><tr><th>M (số token)</th><th>FLOP</th><th>byte chở</th><th>AI = FLOP ÷ byte</th></tr>'
            + "".join(f"<tr><td>{r[0]}</td><td>{r[1].replace(',', ' ')}</td><td>{r[2].replace(',', ' ')}</td><td><b>{r[3]}</b></td></tr>" for r in _rows)
            + '</table>')
o3 = cell_out("for attempt in range(2)")
o4 = cell_out('for label, kw in [("eager", {}), ("static + compile"')

# ---------------- 0. Mở đầu ----------------
S.append('''<section class="slide title">
  <div class="kicker">LLM Inference &amp; Serving Engineering · Chương 3</div>
  <h1>Vì sao GPU mạnh mà sinh token vẫn chậm?</h1>
  <p class="mute" style="font-size:23px;line-height:1.5;max-width:1000px">Chương này học cách nhìn một phép tính và biết ngay nó bị chặn bởi đâu: <b>tốc độ tính</b>, <b>tốc độ đọc bộ nhớ</b>, hay <b>tốc độ CPU gửi lệnh</b>. Rồi đo trên chính laptop của bạn để xác nhận, và gỡ nút thắt.</p>
  <p class="q">❓ Lý thuyết chỉ cần 3.5 ms cho mỗi token. Đo được 52 ms. 15 lần chênh lệch đi đâu?</p>
  <p class="mute" style="font-size:16px;margin-top:26px">Deck này đọc một mình được: mọi ý cần hiểu đều nằm trên slide. Phím → sang slide, N mở ghi chú đào sâu (không bắt buộc).</p>
  <aside class="notes">Câu hỏi mở đầu được trả lời dần ở Phần 1–5.</aside>
</section>''')

sd(1, "Trước khi vào bài: 6 từ khóa, mỗi từ một câu", '''<div class="kw">
  <div><b>FLOP</b><p>1 phép tính số thực: một phép nhân <i>hoặc</i> một phép cộng. TFLOPS = 10<sup>12</sup> FLOP mỗi giây.</p></div>
  <div><b>byte & băng thông</b><p>Dữ liệu phải chở từ VRAM vào chip. <i>Băng thông</i> = chở được bao nhiêu byte mỗi giây (GB/s).</p></div>
  <div><b>weights</b><p>Các số của model. Qwen2.5-0.5B có 494 triệu số, mỗi số 2 byte (BF16) → <i>988 MB</i>.</p></div>
  <div><b>kernel</b><p>Một "lệnh" chạy trên GPU, ví dụ một phép nhân ma trận. GPU không tự chạy code Python: <i>CPU</i> chạy chương trình và gửi từng kernel cho GPU.</p></div>
  <div><b>request · batch</b><p>Request: một yêu cầu của người dùng (một prompt). Batch: <i>nhóm</i> request được xử lý cùng lúc trong một bước.</p></div>
  <div><b>eager</b><p>Cách PyTorch chạy mặc định: Python gửi từng kernel một, ngay khi tới dòng code đó.</p></div>
</div>''', lead=f"Đọc lướt 6 từ này trước; slide nào có thuật ngữ mới sẽ giải thích ngay tại chỗ. Nhãn trên slide: {M_}= đo trên chính laptop này, {S_}= có nguồn chính thức, {E_}= tính gần đúng / suy luận.",
   take="Mọi phép tính trên GPU tốn 2 thứ: FLOP (tính) và byte (chở dữ liệu). Chương này xoay quanh việc thứ nào chậm hơn.")

sd(1, "Ôn nhanh từ Chương 1–2: những gì xảy ra khi model sinh chữ", '''<div class="kw">
  <div><b>token</b><p>Một mẩu chữ — thường là một từ hoặc một phần của từ. Model đọc và sinh chữ theo từng token.</p></div>
  <div><b>prefill → decode</b><p><i>Prefill</i>: đọc cả prompt trong 1 lượt để ra token đầu tiên. <i>Decode</i>: sau đó sinh từng token một, mỗi token 1 lượt qua cả model.</p></div>
  <div><b>KV cache</b><p>Kết quả trung gian (K, V) của các token đã xử lý, giữ lại để token mới không phải tính lại. Mỗi token sinh thêm → cache dài thêm 1 ô.</p></div>
  <div><b>VRAM và chip</b><p>VRAM: bộ nhớ lớn (6 GB) của card, nằm <i>ngoài</i> chip tính. Bộ nhớ đệm trong chip (L2) chỉ 3 MiB.</p></div>
  <div><b>BF16</b><p>Cách lưu một số thực bằng 2 byte. Chỉ ~2–3 chữ số có nghĩa, nên mọi phép tính đều có làm tròn.</p></div>
  <div><b>CUDA</b><p>Nền tảng của NVIDIA để chạy chương trình trên GPU. PyTorch gọi CUDA bên dưới.</p></div>
</div>''', lead="Chương này dùng lại 6 ý từ hai chương trước. Nếu ý nào lạ, xem lại Chương 1 (token, prefill, KV cache) hoặc Chương 2 (VRAM, BF16).",
   take="Weights (988 MB) lớn hơn bộ nhớ trong chip (3 MiB) hàng trăm lần → mỗi token phải chở lại từ VRAM.",
   src="Ch1 mục 3 · Ch2 mục 3.1–3.2")

# ---------------- 1. Vấn đề ----------------
part(1, "Đọc hết weights một lần chỉ mất 3.48 ms. Vì sao một token lại mất 52 ms?")

sd(1, "Mỗi token, GPU phải đọc lại cả 988 MB weights: tối thiểu 3.48 ms", CALC([
    "Qwen2.5-0.5B có <b>494 032 768</b> số, mỗi số BF16 2 byte → weights = <b>988 065 536 byte</b> ≈ 988 MB.",
    "Sinh 1 token = 1 lượt qua cả model. Bộ nhớ trong chip chỉ 3 MiB, không giữ nổi weights → mỗi token lại đọc cả 988 MB từ VRAM.",
    "Băng thông đo ở Chương 2: <b>284 GB/s</b> = 284 × 10<sup>9</sup> byte mỗi giây."],
    "988 065 536 ÷ 284 × 10<sup>9</sup> ≈ <b>3.48 ms</b> mỗi token — nếu GPU chỉ phải chở dữ liệu."),
   f'''<p>Đây là <b>giới hạn dưới</b>: không cách nào sinh 1 token nhanh hơn thời gian chở weights từ VRAM vào chip.</p>
   <p>Phép tính thì rất ít: mỗi số weight được dùng cho 1 phép nhân + 1 phép cộng (Phần 2 sẽ đếm kỹ) → 9.9 × 10<sup>8</sup> FLOP. GPU tính được ~26 × 10<sup>12</sup> FLOP/s, nên phần <b>tính chỉ ~0.04 ms</b>.</p>
   <p>Vậy theo lý thuyết, việc <b>chở dữ liệu</b> mới là thứ quyết định — chậm gấp gần 100 lần việc tính.</p>''',
   take="Lý thuyết: decode 1 token ≈ 3.48 ms, và gần như toàn bộ là thời gian đọc weights.",
   src="Số tham số: config Qwen2.5-0.5B · băng thông: Ch2 lab 1")

sd(1, "Nhưng đo thật được 52.26 ms — chậm hơn lý thuyết 15 lần", '''<div class="big2">
  <div class="bignum"><small>Lý thuyết (chỉ đọc weights)</small><b>3.48 ms</b><span>988 MB ÷ 284 GB/s</span></div>
  <div class="bignum"><small>Đo được (PyTorch eager, batch 1)</small><b class="blue">52.26 ms</b><span>lab 3, trung bình 128 token</span></div>
</div>''', f'''<p>{M_}Cùng model, cùng laptop: mỗi token mất <b>52.26 ms</b>, tức chỉ ~19 token mỗi giây.</p>
<p>52.26 ÷ 3.48 ≈ <b>15 lần</b>. Chỉ việc chở weights và việc tính thì không giải thích được ~48 ms còn lại.</p>
<p>Chương 1 đã <b>đoán</b>: CPU gửi lệnh cho GPU quá chậm. Chương này sẽ <b>đo</b> để biết đoán đúng hay sai.</p>''',
   take="Khoảng cách 3.48 ms → 52 ms là câu hỏi của cả chương.", src="lab/03_decode_speedup.py")

sd(1, "Một phép tính có thể bị chặn bởi 1 trong 3 thứ — giống một bếp ăn", '''<div class="ana">
  <div class="card"><h4><span class="ico">👨‍🍳</span>Đầu bếp nấu</h4><p>Nấu nhanh tới đâu thì cũng có giới hạn số món mỗi phút.</p><span class="gpu">GPU: <b>tốc độ tính</b> (FLOP/s). Bị chặn ở đây = <b>compute-bound</b>.</span></div>
  <div class="card"><h4><span class="ico">🚚</span>Xe chở nguyên liệu</h4><p>Món cần nhiều nguyên liệu thì bếp đứng chờ xe chở từ kho.</p><span class="gpu">GPU: <b>băng thông VRAM</b> (byte/s). Bị chặn ở đây = <b>memory-bound</b>.</span></div>
  <div class="card"><h4><span class="ico">🧾</span>Người chuyển phiếu order</h4><p>Bếp và xe đều rảnh, nhưng phiếu order đến chậm từng tờ.</p><span class="gpu">GPU: <b>CPU gửi kernel</b>. Bị chặn ở đây = <b>overhead-bound</b> (overhead = thời gian phụ, không phải tính, không phải chở).</span></div>
</div>''', lead="So sánh đời thường để dễ hình dung (minh họa ý niệm, không phải mô hình chính xác):",
   take="Muốn tăng tốc, trước hết phải biết đang chờ ai: đầu bếp, xe chở, hay phiếu order. Tối ưu sai chỗ thì không nhanh hơn.")

# ---------------- 2. FLOP, byte, AI ----------------
part(2, "Làm sao biết một phép tính cần nhiều tính hay nhiều chở dữ liệu?")

sd(2, "Đếm thử một phép nhân thật trong model: 8.7 triệu FLOP cho 8.7 triệu byte", CALC([
    "Một phép nhân trong khối MLP của mỗi layer: <code>X (1 × 896) @ W (896 × 4 864)</code> (<code>@</code> = nhân ma trận; 896, 4 864 lấy từ config).",
    "Mỗi số kết quả = 896 phép nhân + 896 phép cộng. Có 4 864 số kết quả → FLOP = 2 × 1 × 896 × 4 864 = <b>8 716 288</b>.",
    "Byte phải chở (BF16 = 2 byte): đọc X (896 số) + đọc W (896 × 4 864 số) + ghi kết quả (4 864 số) → 2 × 4 363 904 = <b>8 727 808</b>."],
    "Gần như <b>1 FLOP cho mỗi byte</b> chở vào."),
   f'''<p>{S_}Tổng quát: nhân ma trận (M × K) với (K × N) — M là số token, K và N là kích thước W — thì FLOP = 2·M·K·N, byte = 2·(M·K + K·N + M·N) ở BF16.</p>
<p>Khi M = 1 (decode, 1 token), gần như toàn bộ byte là ma trận W. Mỗi số trong W được chở vào chỉ để dùng <b>đúng 1 lần</b>.</p>
<p>Giống xe chở cả một bao gạo tới chỉ để nấu một bát cơm.</p>''',
   take="Với 1 token, phép nhân ma trận gần như chỉ là chở dữ liệu.",
   src='<a href="https://docs.nvidia.com/deeplearning/performance/dl-performance-matrix-multiplication/index.html">NVIDIA: Matrix Multiplication Background</a> · notebook cell 1')

sd(2, "Arithmetic intensity = FLOP ÷ byte: con số cho biết phép tính “nặng tính” hay “nặng chở”", AI_TABLE,
   NEW(("Arithmetic intensity (AI)", "số phép tính làm được cho mỗi byte chở vào. AI lớn = nặng tính; AI nhỏ = nặng chở.")) + f'''
<p><span class="tag s">tính bằng công thức</span>Cùng ma trận W, chỉ đổi M (số token xử lý cùng lúc). M = 1 là decode 1 token; M = 4 096 giống prefill một prompt dài.</p>
<p>W chở <b>1 lần</b> nhưng dùng cho M token → M càng lớn, mỗi byte càng được dùng nhiều lần.</p>''',
   take="AI tăng gần theo số token xử lý cùng lúc. Đây là chìa khóa của batching ở Phần 6.",
   src="Output thật của notebook cell 1, trình bày thành bảng · lab/01_matmul_roofline.py")

# ---------------- 3. Roofline ----------------
part(3, "AI bao nhiêu thì GPU bị chặn bởi băng thông, bao nhiêu thì bị chặn bởi tốc độ tính?")

sd(3, "GPU của bạn có 2 trần: chở 284 GB/s và tính 26.2 TFLOPS", CALC([
    f"{M_}<b>Trần băng thông</b> = 284 GB/s (đo ở Chương 2; thông số NVIDIA cho phép tối đa 336 GB/s, đo thật luôn thấp hơn).",
    f"{E_}<b>Trần tính BF16</b> = 30 SM × 256 FMA/chu kỳ × 2 FLOP × 1.703 GHz ≈ <b>26.2 TFLOPS</b>.",
    "Mỗi giây chở được 284 tỉ byte → làm được tối đa AI × 284 tỉ FLOP. Con số này chạm trần tính khi AI = 26.2 × 10<sup>12</sup> ÷ 284 × 10<sup>9</sup> ≈ <b>92</b>."],
    "Ridge point ≈ <b>92 FLOP/byte</b>: AI phải ≥ 92 thì mới có thể dùng hết sức tính."),
   NEW(("SM", "Streaming Multiprocessor — một cụm lõi tính; RTX 3060 Laptop có 30 SM."),
       ("FMA", "fused multiply-add: a·b + c trong 1 lệnh = 2 FLOP.")) + '''
<p>Nếu AI &lt; 92: xe chở không kịp → <b>memory-bound</b>. Nếu AI &gt; 92: bếp bận → <b>compute-bound</b>.</p>
<p>26.2 là trần ở xung nhịp chuẩn 1.703 GHz (1.7 tỉ chu kỳ mỗi giây). Khi GPU tự tăng xung, trần nhích lên theo (lab 1c đo 26.9 TFLOPS).</p>''',
   take="Ridge point ≈ 92: dưới 92 là bị chặn bởi băng thông, trên 92 là bị chặn bởi tốc độ tính.",
   src='<a href="https://www.nvidia.com/content/PDF/nvidia-ampere-ga-102-gpu-architecture-whitepaper-v2.pdf">GA102 whitepaper</a> · Ch2 lab 1 · lab 1c')

sd(3, "Vì sao trần băng thông là AI × 284&nbsp;GB/s: mỗi byte chở vào cho AI phép tính", CALC([
    "Đơn vị: (FLOP / byte) × (byte / giây) → “byte” triệt tiêu → còn <b>FLOP / giây</b>.",
    "Mỗi giây chở vào 284 tỉ byte; mỗi byte dùng cho AI phép tính → tối đa <b>AI × 284 tỉ</b> phép tính mỗi giây."],
    "Nhanh hơn là không thể: dữ liệu chưa tới chip thì GPU không có gì để tính."),
   f'''<table class="text"><tr><th>AI</th><th>AI × 284 GB/s</th></tr>
<tr><td>1</td><td>≈ 0.28 TFLOPS — {M_}lab 1 đo 0.25</td></tr>
<tr><td>10</td><td>≈ 2.84 TFLOPS</td></tr>
<tr><td>92</td><td>≈ 26.1 TFLOPS — chạm trần tính</td></tr></table>
<p>AI gấp đôi → tốc độ tối đa gấp đôi. Trên roofline đó là <b>đường nghiêng</b>, gặp trần tính ở AI ≈ 92.</p>''', cols="even",
   take="AI × băng thông = số phép tính mỗi giây mà việc chở dữ liệu cho phép. Hiệu năng thật ≤ số này và ≤ trần tính.",
   src="1 × 284 × 10<sup>9</sup> = 2.84 × 10<sup>11</sup> FLOP/s ≈ 0.28 TFLOPS · 92 × 284 × 10<sup>9</sup> ≈ 26.1 × 10<sup>12</sup> · lab 1")

sd(3, "Roofline vẽ cả 2 trần lên một hình: phép tính không thể nằm trên mái", IMG("fig1_roofline.svg", "roofline với số đo", 480),
   READ("Trục ngang: AI; trục dọc: TFLOPS. <b>Thang log</b> — mỗi vạch gấp 10 lần.",
        "<b>Đường nghiêng</b>: AI × 284 GB/s — tốc độ tối đa khi bị chặn bởi việc chở dữ liệu (slide trước).",
        "<b>Đường ngang</b>: trần tính 26.2 TFLOPS.",
        "<b>Chấm</b>: phép nhân đo ở lab 1. M ≤ 64 nằm sát <i>dưới</i> đường nghiêng, M ≥ 256 sát dưới đường ngang.") + f'''
<p>{S_}Hiệu năng (TFLOPS = FLOP ÷ thời gian đo) ≤ min(trần tính, AI × băng thông).</p>''',
   take="Biết AI của phép tính → nhìn roofline là biết nó bị chặn bởi gì, trước khi đo.",
   cols="fig", src='<a href="https://www2.eecs.berkeley.edu/Pubs/TechRpts/2008/EECS-2008-134.html">Williams, Waterman, Patterson</a> · lab/01_matmul_roofline.py')

sd(3, "Đo xác nhận: M = 1 → 64, thời gian gần như không đổi — GPU vẫn chỉ chờ chở W", '''<pre class="out">    M | AI (FLOP/byte) | thời gian (µs) | TFLOPS
    1 |           1.00 |          35.31 |   0.25
   64 |          59.01 |          43.89 |  12.71
  128 |         109.48 |          56.28 |  19.82
  256 |         191.28 |         101.59 |  21.97
 4096 |         638.65 |        1380.96 |  25.85</pre>''', f'''<p>{M_}Tăng M lên 64 lần (1 → 64) mà thời gian chỉ tăng 35 → 44 µs: GPU vẫn đang chờ chở 8.7 MB của W, phép tính thêm vào gần như "miễn phí".</p>
<p>Từ M = 256, thời gian tăng tỉ lệ với M: đã chạm trần tính. M = 4 096 đạt <b>25.85 TFLOPS</b> — sát trần 26.2.</p>
<p>Đây chính là hai đoạn của hình roofline ở slide trước.</p>''',
   take="Bên trái ridge, thêm phép tính không tốn thêm thời gian. Bên phải, thời gian tăng theo phép tính.",
   src="lab/01_matmul_roofline.py — đo bằng CUDA graph (Phần 5) để bỏ thời gian chờ CPU, chỉ đo kernel; lấy lần nhanh nhất trong 5")

sd(3, "Tự kiểm tra: decode 1 token nằm ở đâu trên roofline?", '''<div class="qa"><b>Câu hỏi.</b> Một bước decode đọc 988 MB weights và làm ~9.9 × 10<sup>8</sup> FLOP. AI ≈ ? Nằm bên trái hay phải ridge (92)? Thời gian tối thiểu ≈ ? <span class="hint">(nghĩ xong rồi bấm)</span>
  <div class="a">AI ≈ 9.9 × 10<sup>8</sup> ÷ 9.9 × 10<sup>8</sup> ≈ <b>1</b> — cách ridge ~92 lần, bên trái → <b>memory-bound</b>. Thời gian tối thiểu = thời gian chở weights ≈ <b>3.48 ms</b>.</div></div>''',
   '''<p>Tự nhớ lại trước khi xem đáp án giúp nhớ lâu hơn đọc lại (retrieval practice).</p>
<p>Câu hỏi tiếp theo của chương: nếu decode bị chặn bởi băng thông thì lẽ ra mất ~3.5 ms. Vậy <b>48 ms còn lại</b> nằm ở đâu?</p>''',
   take="Theo roofline, decode batch 1 là memory-bound, ~3.5 ms. Đo được 52 ms → còn một trần khác.")

# ---------------- 4. Overhead ----------------
part(4, "Roofline giả định GPU luôn có việc. Nếu GPU ngồi chờ CPU thì sao?")

sd(4, "Đoán trước: khi decode eager, GPU thật sự bận bao nhiêu % thời gian?", '''<div class="grid3">
  <div class="card"><h4>A. ~90%</h4><p>GPU gần như chạy liên tục.</p></div>
  <div class="card"><h4>B. ~50%</h4><p>Một nửa thời gian chờ.</p></div>
  <div class="card"><h4>C. ~10%</h4><p>Phần lớn thời gian ngồi chờ.</p></div></div>''',
   '<p>Chọn một đáp án trước khi sang slide sau. Đoán sai cũng tốt: bất ngờ khi thấy kết quả giúp nhớ hơn (prediction).</p>',
   take="Đáp án đo bằng profiler ở slide sau.")

sd(4, "Profiler cho thấy: GPU chỉ chạy kernel ~9% thời gian, còn lại ngồi chờ", f'''<div class="big2">
  <div class="bignum"><small>Số kernel mỗi bước decode</small><b>1 031</b><span>trung bình mỗi kernel chỉ 5.8 µs</span></div>
  <div class="bignum"><small>GPU thật sự chạy kernel</small><b class="blue">5.94 ms</b><span>trong một bước dài 68.5 ms</span></div></div>
<pre class="out">{E(o3)}</pre>''', NEW(("profiler", "công cụ ghi lại mỗi kernel GPU chạy lúc nào và bao lâu (ở đây: torch.profiler).")) + f'''
<p>{M_}Lab này dùng prompt dài hơn (~512 token) nên 1 bước dài <b>68.5 ms</b> (khác 52.26 ms ở Phần 1). Bật profiler thì chậm thêm (95 ms) → tính % theo bản không profiler: 5.94 ÷ 68.5 ≈ <b>9%</b> ({E_}giả định kernel không đổi).</p>
<p>Đáp án là <b>C</b>: GPU rảnh ~90%. Slide sau cho thấy nó chờ ai.</p>''',
   take="GPU chạy kernel chỉ ~6% (có profiler) đến ~9% (không profiler) thời gian của một bước decode eager.",
   src="notebook cell 3 · lab/02_decode_profile.py · lab/02b_step_noprof.py")

sd(4, "Nhìn tận mắt: các kernel nhỏ xíu, xen giữa là những khoảng GPU chờ", IMG("fig2_decode_timeline.svg", "timeline 1 bước decode", 430),
   READ("<b>Hình trên</b>: mỗi cột = 1 ms của bước decode; chiều cao = % thời gian của ms đó mà GPU đang chạy kernel.",
        "Hầu hết cột thấp dưới 25% → GPU rảnh phần lớn mỗi ms.",
        "<b>Hình dưới</b>: phóng to 1 ms (trục µs). <b>Cam</b> = CPU đang gửi 1 kernel, <b>xanh</b> = GPU chạy kernel đó (vài µs), <b>khoảng trống</b> = GPU chờ.") + '''
<p>Mỗi kernel chạy vài µs, nhưng CPU (Python → PyTorch → driver, tức phần mềm điều khiển GPU) cần lâu hơn thế để gửi kernel tiếp theo. Giả thuyết Chương 1 đúng: GPU chờ CPU gửi lệnh.</p>''',
   take="Overhead lộ ra khi kernel nhỏ và nhiều: 1 031 kernel × vài µs, mỗi cái phải chờ CPU gửi.",
   cols="fig", src="lab 2 · results/decode_trace.json (mở bằng ui.perfetto.dev)")

sd(4, "Overhead là trần thứ ba: mọi thứ ngoài tính và chở dữ liệu", '''<div class="grid3">
  <div class="card"><h4>Compute</h4><p>FLOP ÷ tốc độ tính. Ví dụ: prefill prompt dài.</p></div>
  <div class="card"><h4>Memory</h4><p>byte ÷ băng thông. Ví dụ: decode batch nhỏ, khi đã gỡ hết overhead.</p></div>
  <div class="card"><h4>Overhead</h4><p>Python, framework, CPU gửi từng kernel. Ví dụ: decode eager.</p></div></div>''',
   f'''<p>{S_}Horace He chia thời gian chạy thành 3 phần như trên; overhead gồm cả “thời gian <i>gửi</i> kernel CUDA, không phải thời gian <i>chạy</i> chúng”.</p>
<p>Cẩn thận: cả memory-bound lẫn overhead-bound đều có dấu hiệu "tăng batch mà thời gian không đổi". Muốn tách hai trường hợp, phải dùng profiler.</p>''',
   take="Thứ tự chẩn đoán: profiler xem GPU bận bao nhiêu % → nếu thấp, đó là overhead; nếu cao, xem roofline.",
   src='<a href="https://horace.io/brrr_intro.html">Horace He — Making Deep Learning Go Brrrr</a>')

# ---------------- 5. CUDA graph ----------------
part(5, "Nếu vấn đề là CPU gửi 1 031 lệnh mỗi bước, có cách nào gửi một lần cho cả bước không?")

sd(5, "CUDA graph: ghi lại cả chuỗi kernel một lần, sau đó phát lại bằng 1 lệnh", IMG("fig6_cuda_graph.svg", "eager vs CUDA graph", 410),
   READ("<b>Trên (eager)</b>: CPU gửi từng kernel (ô cam); giữa các kernel GPU chờ.",
        "<b>Dưới (CUDA graph)</b>: CPU gửi 1 lệnh; GPU chạy liền cả chuỗi.") + f'''
<p>{S_}Điều kiện: mỗi lần phát lại dùng <b>cùng shape và cùng địa chỉ bộ nhớ</b> (PyTorch docs). KV cache thường dài thêm 1 ô mỗi bước → phải dùng <b>static cache</b>: giữ sẵn chỗ cho độ dài tối đa, kích thước không đổi.</p>''',
   take="CUDA graph biến 1 031 lần gửi lệnh thành 1 lần — đổi lại phải cố định shape.",
   cols="fig", src='<a href="https://docs.pytorch.org/docs/2.14/notes/cuda.html">PyTorch: CUDA Graphs</a> · <a href="https://huggingface.co/docs/transformers/kv_cache">HF: KV cache</a>')

sd(5, "Static cache + torch.compile (bên trong có CUDA graph): decode nhanh ≈ 9 lần", IMG("fig3_tpot.svg", "thời gian mỗi token của các cấu hình", 330) + f'<pre>{code(chr(10).join(["model.generate(ids, max_new_tokens=n,", "    cache_implementation=\"static\")  # + tự compile"]))}</pre>',
   READ("Mỗi thanh = thời gian sinh 1 token (ms), ngắn hơn là tốt hơn.",
        "Cam: eager (mặc định). Xanh: static cache + torch.compile. Xám: giới hạn băng thông.") + f'''
<p>{M_}52.26 → <b>5.83 ms/token</b>. Thư viện Transformers tự gọi <b>torch.compile</b> (bộ dịch của PyTorch): gộp kernel nhỏ + dùng CUDA graph. Lab không tách riêng hai phần này.</p>
<p>Vẫn chậm hơn giới hạn 3.48 ms <b>1.7 lần</b> (~60% băng thông).</p>''',
   take="Gỡ overhead đưa decode từ 19 lên 171 token/s. Muốn nhanh hơn nữa phải tối ưu chính các kernel (Ch5).",
   src="notebook cell 4 · lab/03_decode_speedup.py")

sd(5, "Lưu ý: bản compile đôi khi sinh chữ khác — khi 2 token hòa điểm", '''<div class="grid3">
  <div class="card"><h4>Logits lệch nhỏ</h4><p>Kernel khác → làm tròn BF16 khác. Điểm của token đầu bảng cỡ 10–13; hai cách lệch nhau tới 0.35–0.41.</p></div>
  <div class="card"><h4>Thường không sao</h4><p>Prompt 1: cả 64 token greedy giống hệt nhau.</p></div>
  <div class="card"><h4>Hòa điểm → rẽ hướng</h4><p>Prompt 3: 34 token đầu giống nhau; ở token kế tiếp hai ứng viên cùng 12.9375 → “ như” vs “ nhé”.</p></div></div>''',
   NEW(("logits", "điểm số model cho mỗi token có thể đi tiếp; greedy chọn token điểm cao nhất.")) + f'''
<p>{M_}Không phải compile làm sai model: hai cách tính cho ra số hơi khác nhau ở chữ số cuối. Khi hai token bằng điểm, một chút lệch cũng đổi lựa chọn.</p>''',
   take="Khi kiểm tra “tối ưu không đổi kết quả”, so logits gần đúng; đừng đòi chuỗi chữ giống hệt.",
   src="lab/03b_divergence.py")

# ---------------- 6. Batching ----------------
part(6, "Một lần chở weights phục vụ 1 request. Phục vụ 64 request cùng lúc thì tốn thêm bao nhiêu?")

sd(6, "Batching: chở weights 1 lần, dùng cho cả b request → AI tăng gần b lần", CALC([
    "Batch 1: chở 988 MB weights, làm ~2 × 494 triệu FLOP → AI ≈ 1.",
    "Batch b: vẫn chở 988 MB weights (một lần), nhưng làm b lần số FLOP → AI ≈ b.",
    "Nhưng mỗi request còn phải đọc KV cache của chính nó — phần này tăng theo b."],
    "Nếu chỉ tính weights: b &lt; 92 thì mỗi bước gần như không chậm thêm. Thực tế vẫn chậm dần vì KV cache và kernel chưa đạt trần."),
   f'''<p>{E_}Đây là suy ra từ Phần 2 (không phải trích dẫn): giống phép nhân với M = b ở lab 1.</p>
<p>Giống xe chở một chuyến nguyên liệu cho 64 suất ăn thay vì 1 suất: chi phí chuyến xe gần như không đổi.</p>''',
   take="Ở batch nhỏ, GPU dư sức — thêm request rất rẻ. Vì vậy serving engine (phần mềm phục vụ model cho nhiều người dùng) luôn gom batch.",
   src='<a href="https://arxiv.org/abs/2211.05102">Pope et al. 2022</a>')

sd(6, "Đo thật: batch 64 cho 4 844 token/s, gấp 28 lần batch 1 cùng cấu hình", IMG("fig4_batch.svg", "batch decode", 420),
   READ("<b>Trái</b>: thời gian mỗi bước (ms) theo batch. <b>Phải</b>: tổng token/s của cả batch (thang log).",
        "Trục ngang: batch 1, 2, 4 … 64 (mỗi vạch gấp đôi).") + f'''
<p>{M_}<b>Eager</b>: mỗi bước 52 → 62 ms từ batch 1 tới 64 — gần phẳng vì vẫn kẹt overhead. Throughput (tổng token/s) 19 → 1 027.</p>
<p>{M_}<b>Static + compile</b>: 5.8 → 13.2 ms (chậm thêm 2.3 lần) nhưng phục vụ 64 người → token/s 173 → <b>4 844</b>.</p>''',
   take="Cái giá của batch: KV cache tăng theo số request (Ch2), và phải xếp lịch request khéo (Ch7).",
   cols="fig", src="lab/04_batch_decode.py")

# ---------------- 7. Đo cho đúng ----------------
part(7, "Người dùng cảm nhận tốc độ thế nào, và đo sao cho không tự lừa mình?")

sd(7, "Ba con số người dùng cảm nhận: TTFT, ITL, TPOT", '''<div class="card" style="padding:16px 18px">
  <p class="lbl">Một request, theo thời gian →</p>
  <div style="display:flex;align-items:center;gap:6px;margin:10px 0 6px;font:14px var(--mono)">
    <span style="flex:3.2;background:#1e3a8a;border-radius:6px;padding:8px;text-align:center">gửi prompt → prefill</span>
    <span style="background:#19A88A;border-radius:6px;padding:8px 10px">tok 1</span><span style="flex:.6"></span>
    <span style="background:#19A88A;border-radius:6px;padding:8px 10px">tok 2</span><span style="flex:.6"></span>
    <span style="background:#19A88A;border-radius:6px;padding:8px 10px">tok 3</span><span style="flex:.6"></span><span style="color:var(--mute)">…</span></div>
  <div style="display:flex;gap:6px;font-size:15px;color:var(--blue-ink)"><span style="flex:3.6;border-top:2px solid #3478F6;padding-top:4px">TTFT: tới token đầu tiên</span><span style="flex:1.4;border-top:2px solid #19A88A;padding-top:4px;color:var(--teal-ink)">ITL: giữa 2 token</span><span style="flex:1"></span></div></div>''',
   NEW(("TTFT", "time to first token — từ lúc gửi request tới khi thấy chữ đầu tiên; do prefill quyết định."),
       ("ITL", "inter-token latency — khoảng giữa 2 token liên tiếp. <b>TPOT</b> = trung bình ITL của 1 request. Cả hai do decode quyết định.")) + f'''
<p>{S_}Mỗi công cụ định nghĩa hơi khác: NIM (dịch vụ chạy model của NVIDIA) coi ITL “cũng là TPOT”; vLLM tách riêng hai số. Khi đọc số của người khác, hỏi định nghĩa trước.</p>''',
   take="TTFT = chờ bao lâu mới thấy chữ. ITL = chữ chạy ra đều hay khựng.",
   src='<a href="https://docs.nvidia.com/nim/benchmarking/llm/metrics">NIM metrics</a> · <a href="https://docs.vllm.ai/en/latest/benchmarking/cli/">vLLM</a>')

sd(7, "Báo phân vị, không chỉ trung bình: ITL thường 50 ms nhưng có lúc 129 ms", IMG("fig5_ttft_tpot.svg", "TTFT và ITL", 420),
   READ("<b>Trái</b>: mỗi chấm = 1 request; prompt dài → TTFT lớn.",
        "<b>Phải</b>: 1 512 khoảng ITL; vạch p50, p99.") +
   NEW(("p50 / p99", "50% / 99% số mẫu nhỏ hơn giá trị này. p99 cho biết những lúc chậm nhất mà người dùng gặp.")) + f'''
<p>{M_}ITL p50 = <b>49.5 ms</b>, p99 = <b>129 ms</b>: lúc “khựng” gấp 2.6 lần bình thường. TTFT chỉ có 24 mẫu → p99 chưa đáng tin.</p>''',
   take="Luôn ghi: số mẫu, p50/p90/p99, và điều kiện máy lúc đo.", cols="fig", src="lab/05_ttft_tpot.py")

sd(7, "Ghi cả điều kiện phần cứng: lúc decode eager, GPU chỉ chạy ~800 MHz", '''<div class="big2">
  <div class="bignum"><small>Xung nhịp trung vị (= p50) khi decode eager</small><b>802 MHz</b><span>dao động 412–1 717 MHz</span></div>
  <div class="bignum"><small>Khi nhân ma trận lớn liên tục</small><b class="blue">~1 725 MHz</b><span>công suất 115 W (lab 1b)</span></div></div>''',
   f'''<p>{M_}Cùng GPU, xung nhịp chênh hơn 2 lần tùy việc đang chạy.</p>
<p>{E_}Suy luận: GPU rảnh ~90% thời gian khi decode eager, nên tự hạ xung để tiết kiệm điện — thêm một hệ quả của overhead.</p>
<p>Vì vậy một con số benchmark không kèm xung nhịp, công suất, phiên bản phần mềm thì khó so sánh với máy khác.</p>''',
   take="Benchmark = con số + điều kiện đo. Thiếu điều kiện thì con số không lặp lại được.",
   src="lab/05_ttft_tpot.py (nvidia-smi mỗi lần đo) · lab/01b_matmul_clock.py")

# ---------------- 8. Tổng kết ----------------
part(8, "Ghép lại: nhìn một phép tính, biết nó bị chặn ở đâu và gỡ bằng gì.")

sd(8, "Serving engine thật gỡ cả 3 trần — đó là nội dung các chương tới", '''<div class="grid3">
  <div class="card"><h4>Overhead</h4><p><b>vLLM</b> (serving engine phổ biến) dùng CUDA graph cho decode theo mặc định. <b>llama.cpp</b> viết bằng C/C++ nên không có chi phí Python (Ch8).</p></div>
  <div class="card"><h4>Băng thông</h4><p>Gom batch nhiều request; quantization lưu weights ít bit hơn → chở ít byte hơn mỗi token (Ch4).</p></div>
  <div class="card"><h4>Tính toán</h4><p>Kernel <b>attention</b> (phần so token mới với các token cũ) tốt hơn, ví dụ FlashAttention, làm prefill dài nhanh hơn (Ch5).</p></div></div>''',
   f'''<p>{S_}CUDA graph tốn thêm VRAM vì phải giữ sẵn bộ nhớ cố định cho mỗi graph — vLLM ghi rõ đánh đổi này.</p>
<p>Từ giờ, mỗi kỹ thuật tối ưu mới đều có thể hỏi: nó gỡ trần nào trong 3 trần?</p>''',
   take="Mỗi tối ưu trong khóa học đều nhắm vào một trong ba trần: tính, chở dữ liệu, hoặc gửi lệnh.",
   src='<a href="https://docs.vllm.ai/en/latest/configuration/conserving_memory.html">vLLM: conserving memory</a>')

sd(8, "5 hiểu sai hay gặp — và số đo trả lời", '''<table class="myth">
  <tr><th style="width:44%">❌ Hiểu sai</th><th>✅ Chương này cho thấy</th></tr>
  <tr><td>Decode chậm vì GPU yếu</td><td>GPU chỉ bận ~6–9% ở eager batch 1; nút thắt là CPU gửi lệnh (lab 2).</td></tr>
  <tr><td>Memory-bound thì mua GPU nhiều TFLOPS</td><td>Theo roofline: cần băng thông lớn hơn hoặc chở ít byte hơn; thêm TFLOPS không giúp.</td></tr>
  <tr><td>Thêm request thì mỗi request chậm tương ứng</td><td>Eager: 52 ms ở batch 1, 51 ms ở batch 32 (lab 4).</td></tr>
  <tr><td>torch.compile luôn cho output y hệt</td><td>Logits lệch nhỏ; greedy rẽ hướng ở chỗ hòa điểm (lab 3b).</td></tr>
  <tr><td>Báo trung bình là đủ</td><td>ITL p99 ≈ 2.6 × p50 (lab 5).</td></tr></table>''', take="Mỗi lần nghi ngờ, quay lại câu hỏi: số đo nói gì?")

sd(8, "Tự kiểm tra: 3 câu — nghĩ ra câu trả lời rồi mới bấm", '''<div class="qa"><b>1.</b> Prefill 2 048 token cùng lúc: compute-bound hay memory-bound? <span class="hint">(bấm)</span>
  <div class="a">Như phép nhân M = 2 048 ở lab 1: AI ≈ 552 ≫ ridge 92 → compute-bound. Thời gian ∝ FLOP, mà FLOP ∝ số token → TTFT tăng theo độ dài prompt.</div></div>
<div class="qa"><b>2.</b> Vì sao CUDA graph cần static cache? <span class="hint">(bấm)</span>
  <div class="a">Graph phát lại đúng shape và địa chỉ đã ghi; KV cache mặc định dài thêm mỗi bước nên shape đổi.</div></div>
<div class="qa"><b>3.</b> Tăng batch eager từ 1 lên 32, thời gian mỗi bước gần như không đổi. Điều đó nói gì? <span class="hint">(bấm)</span>
  <div class="a">GPU còn dư sức: đang bị chặn bởi overhead (hoặc băng thông), chưa phải tính toán. Throughput tăng gần 32 lần.</div></div>''',
   take="Làm quiz đầy đủ để được chấm và lưu điểm lên trang chủ.")

sd(8, "Cả chương trong một hình: 3 trần và cách gỡ từng trần", IMG("fig7_summary.svg", "tổng kết", 470),
   READ("Trái: một phép tính, đặc trưng bằng AI.", "Giữa: 3 trần — băng thông, tính toán, overhead — kèm dấu hiệu và ví dụ.", "Phải: cách gỡ từng trần.") +
   "<p>Câu hỏi chẩn đoán theo thứ tự: GPU có bận không (profiler)? Nếu bận: AI so với ridge là bao nhiêu (roofline)?</p>", cols="fig", take="AI &lt; ridge → chở dữ liệu · AI &gt; ridge → tính · GPU bận thấp → overhead. Đo trước, tối ưu sau.")

sd(8, "5 điều phải nhớ", '''<div class="calc">
  <div class="r"><span class="num">1</span><p><b>AI = FLOP ÷ byte.</b> Nhỏ hơn ridge (~92 trên máy này) → memory-bound; lớn hơn → compute-bound.</p></div>
  <div class="r"><span class="num">2</span><p><b>Decode batch 1 có AI ≈ 1</b> → lẽ ra bị chặn bởi băng thông, ~3.5 ms/token.</p></div>
  <div class="r"><span class="num">3</span><p><b>Nhưng eager chậm hơn nhiều</b> vì overhead: 1 031 kernel nhỏ mỗi bước, GPU bận ~6–9%.</p></div>
  <div class="r"><span class="num">4</span><p><b>CUDA graph</b> (static cache + torch.compile): 52 → 5.8 ms/token. <b>Batch</b>: tới 4 844 token/s.</p></div>
  <div class="r"><span class="num">5</span><p><b>Đo cho đúng</b>: profiler để biết GPU bận bao nhiêu, phân vị cho TTFT/ITL, ghi xung nhịp và công suất.</p></div></div>''')

S.append('''<section class="slide sd"><div class="crumb"><span>Chương 3 · <b>Tổng kết</b></span><span>Phần 8/8</span></div>
<h2>Bạn đã nắm Chương 3 chưa? Đánh dấu những việc bạn làm được</h2>
<div class="row">
  <div class="col ck" style="flex:1.4">
    <label><input type="checkbox"><span>1. Tính FLOP, byte, AI của một phép nhân ma trận</span></label>
    <label><input type="checkbox"><span>2. Vẽ roofline cho GPU của mình từ 2 con số</span></label>
    <label><input type="checkbox"><span>3. Dùng profiler để biết GPU bận bao nhiêu %</span></label>
    <label><input type="checkbox"><span>4. Giải thích vì sao CUDA graph cần static cache</span></label>
    <label><input type="checkbox"><span>5. Báo TTFT/ITL theo phân vị, kèm điều kiện đo</span></label>
  </div>
  <div class="col"><p class="lbl">Bước tiếp theo</p>
    <a class="card" href="lab/ch03_lab.html" style="display:block;margin-bottom:10px;text-decoration:none;color:var(--ink)"><b>1. Notebook</b> — chạy từng cell trên laptop</a>
    <a class="card" href="quiz.html" style="display:block;margin-bottom:10px;text-decoration:none;color:var(--ink)"><b>2. Quiz</b> — cần ≥ 80%</a>
    <a class="card" href="lecture.html#s10" style="display:block;margin-bottom:10px;text-decoration:none;color:var(--ink)"><b>3. 3 câu tự giải thích</b> — gửi để được chấm</a>
    <a class="card" href="interactive/roofline.html" style="display:block;text-decoration:none;color:var(--ink)"><b>▶ Mô phỏng roofline</b> — tự kéo M và batch</a></div>
</div>
<aside class="notes">Các ô tick được lưu trong trình duyệt (localStorage).</aside></section>''')

page = f'''<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Slide Chương 3 — Compute-bound, memory-bound, overhead và roofline</title>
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
