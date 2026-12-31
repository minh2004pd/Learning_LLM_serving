"""Sinh slides.html cho Chương 3 theo storyboard.md + design-system (phần công cụ chép từ build_slides.py của Chương 1).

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





S.append('''<section class="slide title">
  <div class="kicker">LLM Inference &amp; Serving Engineering · Chương 3</div>
  <h1>Compute-bound, memory-bound,<br>overhead và roofline</h1>
  <p class="mute" style="font-size:22px">Một phép tính bị giới hạn bởi tính, bởi đọc bộ nhớ, hay bởi CPU gửi lệnh? Tính trước, đo để xác nhận, rồi gỡ.</p>
  <p class="q">❓ Lý thuyết 3.5 ms/token, đo được 52 ms — 15 lần chênh lệch nằm ở đâu?</p>
  <aside class="notes">Câu hỏi mở đầu được trả lời ở slide 8–13. Phím N bật/tắt ghi chú; ← → chuyển slide.</aside>
</section>''')

o3 = cell_out("for attempt in range(2)")
o4 = cell_out('for label, kw in [("eager", {}), ("static + compile"')
slide("problem", "Vấn đề", "Lý thuyết 3.48 ms/token, đo được 52.26 ms", '''
<div class="grid2">
  <div class="card"><h4>Nếu chỉ cần đọc weights 1 lần</h4><p style="font-size:44px;margin:6px 0"><b>3.48 ms</b></p><p>988 MB ÷ 284 GB/s (băng thông đo ở Ch2)</p></div>
  <div class="card"><h4>Đo được (eager, batch 1)</h4><p style="font-size:44px;margin:6px 0" class="blue"><b>52.26 ms</b></p><p>chậm ≈ 15 lần — Ch1 đoán là do CPU gửi lệnh</p></div>
</div>
<p style="font-size:20px;margin-top:16px">Chương này: công cụ để biết phép tính bị giới hạn bởi gì (<b>roofline</b>), đo bằng <b>profiler</b>, gỡ bằng <b>CUDA graph</b> và <b>batch</b>.</p>''',
      "988 065 536 byte ÷ 284 × 10^9 byte/s ≈ 3.48 ms. 52.26 ms: lab 3 (generate, eager, batch 1). 52.26 ÷ 3.48 ≈ 15.",
      "Số đo: lab/03_decode_speedup.py · Ch2 lab 1")

slide("concept", "Mục tiêu", "Sau chương này bạn làm được 5 việc", '''
<div class="steps" style="gap:12px">
  <div class="step"><span class="num">1</span><span><b>Tính FLOP, byte, AI</b> của một phép nhân và một bước decode.</span></div>
  <div class="step"><span class="num">2</span><span><b>Vẽ roofline</b> cho GPU của mình và đặt phép tính lên đó.</span></div>
  <div class="step"><span class="num">3</span><span><b>Nhận ra overhead</b> bằng profiler và gỡ nó.</span></div>
  <div class="step"><span class="num">4</span><span><b>Giải thích</b> vì sao batch làm throughput tăng gần miễn phí.</span></div>
  <div class="step"><span class="num">5</span><span><b>Đo TTFT/TPOT/ITL cho đúng</b>: phân vị + điều kiện GPU.</span></div>
</div>''', "Trùng mục 1.2 của bài giảng và checklist ở slide cuối.")

slide("concept", "Nguyên lý", "Mỗi phép tính tốn FLOP và byte — cái nào lâu hơn quyết định", f'''
<div class="formula">thời gian tính ≈ FLOP ÷ (FLOP/s) &nbsp;·&nbsp; thời gian đọc ≈ byte ÷ (byte/s) &nbsp;·&nbsp; AI = FLOP ÷ byte</div>
<div class="codegrid">
  <div><p class="lbl">X (M × 896) @ W (896 × 4864), BF16</p>
    <p style="font-size:18px">FLOP = 2·M·K·N · byte = 2·(MK + KN + MN). M = 1 (decode batch 1): mỗi byte chỉ dùng cho <b>1 phép tính</b>.</p>
    <div class="callout teal">NVIDIA: GEMV (M = 1) “always memory limited”.</div>
    <p style="font-size:17px;margin-top:8px"><b>ridge point</b> = AI mà từ đó trở lên mới có thể chạm trần tính ≈ 92 ở máy này (slide sau).</p></div>
  <div><p class="lbl">Output thật — notebook cell 1</p><pre class="out">{E(cell_out("for M in [1, 64, 4096]:"))}</pre></div>
</div>''',
      "FLOP = 2MNK theo NVIDIA Matrix Multiplication Background. Ridge point = 26.2 × 10^12 ÷ 284 × 10^9 ≈ 92 FLOP/byte.",
      '<a href="https://docs.nvidia.com/deeplearning/performance/dl-performance-matrix-multiplication/index.html">NVIDIA: Matrix Multiplication</a> · notebook cell 1')

slide("figure", "Nguyên lý + số đo", "Roofline: M nhỏ bám trần băng thông, M lớn chạm trần tính",
      IMG("fig1_roofline.svg", "roofline với số đo", 500),
      "Roofline (Williams et al.): hiệu năng ≤ min(trần tính, AI × băng thông). Trần tính 26.2 TFLOPS = 30 SM (Streaming Multiprocessor, cụm lõi tính) × 256 FMA (fused multiply-add = 2 FLOP; BF16 cộng dồn FP32) × 2 × 1.703 GHz (xung boost NVIDIA ghi — không phải giới hạn cứng: lab 1c đo 26.9 TFLOPS ở ~1 890 MHz); lab 1 đo tối đa 25.85. Trần băng thông 284 GB/s (Ch2). Ridge ≈ 92. Lab 1: M = 1–64 thời gian gần như không đổi 35–44 µs (đọc W), M = 128 đạt 19.8 TFLOPS (76% trần), từ M = 256 thời gian tỉ lệ với M.",
      'Số đo: lab/01_matmul_roofline.py · <a href="https://www2.eecs.berkeley.edu/Pubs/TechRpts/2008/EECS-2008-134.html">Williams et al.</a>')

slide("steps", "Ví dụ tính tay", "Decode batch 1: AI ≈ 1 → lẽ ra 3.48 ms/token", '''
<div class="steps">
  <div class="step"><span class="num">1</span><span>FLOP ≈ 2 × 494 032 768 ≈ 9.9 × 10⁸ mỗi token</span></div>
  <div class="step"><span class="num">2</span><span>Byte ≈ đọc weights 988 065 536 byte</span></div>
  <div class="step"><span class="num">3</span><span>AI ≈ <b>1 FLOP/byte</b> — kém ridge (92) gần 100 lần → <b>memory-bound</b></span></div>
  <div class="step"><span class="num">4</span><span>Tối thiểu ≈ 988 065 536 ÷ 284 × 10⁹ ≈ <b>3.48 ms</b>; tính chỉ ≈ 0.038 ms</span></div>
</div>''', "Đây là giới hạn nếu GPU luôn có việc. Đo được 52 ms → còn thứ khác: overhead (slide sau).")

slide("concept", "Đoán trước", "Trong 1 bước decode eager, GPU thật sự bận bao nhiêu %?", '''
<div class="grid3">
  <div class="card"><h4>A. ~90%</h4><p>GPU gần như chạy liên tục</p></div>
  <div class="card"><h4>B. ~50%</h4><p>một nửa thời gian chờ</p></div>
  <div class="card"><h4>C. ~10%</h4><p>phần lớn thời gian ngồi chờ</p></div>
</div>
<div class="callout warn" style="margin-top:16px">Ghi đáp án ra giấy. Kết quả profiler ở slide sau.</div>''', "Đoán trước rồi đối chiếu giúp nhớ lâu.")

slide("code", "Code · Notebook cell 3", "Profiler: ~1 031 kernel mỗi bước, GPU bận chỉ ~6%", f'''
<div class="codegrid">
  <div><p class="lbl">Đọc kết quả</p>
    <ul style="font-size:18px"><li>Mỗi bước decode: <b>1 031 kernel</b>, trung bình <b>5.8 µs</b>/kernel</li>
    <li>Tổng kernel 5.9 ms / bước; có profiler 1 bước ~95 ms</li>
    <li>Cùng vòng lặp, không profiler: 68.5 ms/bước (lab 2b) → GPU bận ≈ 9% (ước tính)</li></ul>
    <div class="callout warn" style="margin-top:10px">Giả thuyết Ch1 được xác nhận: <b>overhead-bound</b>.</div></div>
  <div><p class="lbl">Output thật</p><pre class="out">{E(o3)}</pre></div>
</div>''',
      "Profiler làm chậm phía CPU, nên dùng để xem tỉ lệ và kernel nào, không lấy thời gian tuyệt đối làm benchmark. Lab 2 (10 bước): 97.76 ms/bước có profiler, kernel 5.94 ms (6.1%), 1 031 kernel. Lab 2b chạy đúng vòng lặp đó không profiler: trung vị 68.49 ms/bước → 5.94 ÷ 68.49 ≈ 9% (ước tính, giả định thời gian kernel không đổi). Trên WSL2 lần profile đầu có thể rỗng — chạy 2 lần.",
      "Notebook cell 3 · lab/02_decode_profile.py")

slide("figure", "Số đo", "Timeline thật: GPU bận từng chút, phần lớn là chờ CPU",
      IMG("fig2_decode_timeline.svg", "timeline 1 bước decode", 470),
      "Trên: % của mỗi 1 ms mà GPU chạy kernel (độ rộng thật). Dưới: phóng to 1 ms — cam = CPU gửi 1 kernel (cudaLaunchKernel), xanh = GPU chạy kernel đó, khoảng trống = GPU chờ (vẽ xấp xỉ: vài kernel như memset không có lệnh gửi riêng). Bước này 69.6 ms, GPU bận 8.5% — file timeline 2 bước riêng. Tự xem: mở results/decode_trace.json bằng ui.perfetto.dev.",
      "Số đo: lab 2 · results/decode_trace.json")

slide("concept", "Khái niệm", "Trần thứ ba: overhead", '''
<div class="grid3">
  <div class="card"><h4>Compute</h4><p>FLOP ÷ tốc độ tính. Prefill dài, GEMM lớn.</p></div>
  <div class="card"><h4>Memory</h4><p>byte ÷ băng thông. Decode batch nhỏ.</p></div>
  <div class="card"><h4>Overhead</h4><p>“Everything else”: Python, framework, CPU gửi kernel. Nhiều kernel nhỏ → GPU chờ.</p></div>
</div>
<div class="callout teal" style="margin-top:14px">Dấu hiệu overhead-bound: tăng batch mà thời gian gần như không đổi (Horace He). Nhưng memory-bound cũng phẳng (lab 1, M = 1–64) → cần profiler để tách.</div>''',
      "Horace He chia thời gian thành Compute / Memory / Overhead; overhead gồm cả “time spent launching CUDA kernels (but not executing them)”. Lab 1: với kernel lớn (≥ 35 µs) Python loop ≈ CUDA graph — overhead chỉ lộ ra khi kernel nhỏ và nhiều.",
      '<a href="https://horace.io/brrr_intro.html">Horace He — Go Brrrr</a>')

slide("figure", "Giải pháp", "CUDA graph: chụp chuỗi kernel 1 lần, phát lại bằng 1 lệnh",
      IMG("fig6_cuda_graph.svg", "eager vs CUDA graph", 470),
      "PyTorch: CUDA graph bỏ qua overhead Python/C++/driver bằng một lần cudaGraphLaunch; cần shape và địa chỉ bộ nhớ cố định. KV cache động dài thêm mỗi bước → không chụp được → dùng static cache. Transformers: generate(..., cache_implementation=\"static\") tự torch.compile phần decode (mode reduce-overhead dùng CUDA graph).",
      '<a href="https://docs.pytorch.org/docs/2.14/notes/cuda.html">PyTorch: CUDA Graphs</a> · <a href="https://huggingface.co/docs/transformers/kv_cache">HF: static cache</a>')

slide("code", "Code · Notebook cell 4", "Static cache + torch.compile: nhanh ≈ 9–11 lần", f'''
<div class="codegrid">
  <div><p class="lbl">Code chính</p><pre>{code('model.generate(ids, max_new_tokens=n,' + chr(10) + '    cache_implementation="static")   # tự compile')}</pre>
    <p class="lbl" style="margin-top:12px">Nhận xét</p><p style="font-size:18px">Lần chạy đầu phải biên dịch (vài chục giây). Lab 3: 52.26 → <b>5.83 ms/token</b>; MBU ≈ 60%.</p></div>
  <div><p class="lbl">Output thật</p><pre class="out">{E(o4)}</pre></div>
</div>''',
      "Lab 3: eager 52.26 ms, compile 5.83 ms (≈ 9.0×). Notebook lần này: eager cao hơn (dao động giữa các lần chạy). Suy luận (so sánh thô): 5.83 ms cùng cỡ tổng thời gian kernel của 1 bước eager (5.94 ms, lab 2) → CUDA graph xóa phần lớn thời gian GPU chờ. Nhưng lab 2 dùng vòng lặp tự viết, KV ~512 token; lab 3 dùng generate() 32–160 token; compile còn gộp kernel (fusion). Phần còn cách 3.48 ms có thể nằm ở chính các kernel — cần profile bản compile. MBU = 989.3 MB ÷ 5.83 ms ≈ 169.7 GB/s ≈ 60% của 284.",
      "Notebook cell 4 · lab/03_decode_speedup.py")

slide("figure", "Kết quả", "52.3 → 5.8 ms/token, còn cách giới hạn băng thông 1.7×",
      IMG("fig3_tpot.svg", "TPOT các cấu hình", 400),
      "Giới hạn băng thông: 988 MB weights + 1.2 MB KV, chia 284 GB/s (đo) = 3.48 ms hoặc 336 GB/s (lý thuyết) = 2.94 ms.",
      "Số đo: lab 3")

slide("concept", "Cảnh báo", "Compile không đổi output… trừ khi 2 token hòa điểm", '''
<div class="grid3">
  <div class="card"><h4>Logits lệch nhỏ</h4><p>Kernel khác → làm tròn BF16 khác. Lệch tới 0.35–0.41 giữa 2 cách.</p></div>
  <div class="card"><h4>Thường cùng token</h4><p>Prompt 1: 64/64 token greedy giống nhau.</p></div>
  <div class="card"><h4>Hòa điểm → rẽ hướng</h4><p>Prompt 3, bước 34: 2 token đều 12.9375 → “ như” vs “ nhé” → chỉ 34/64 giống.</p></div>
</div>
<div class="callout warn" style="margin-top:14px">Test “tối ưu không đổi kết quả”: so logits/xác suất gần đúng, đừng đòi chuỗi giống hệt.</div>''',
      "Lab 3b: 3 prompt, mỗi prompt sinh 64 token greedy bằng eager và static + compile, so logits từng bước (chỉ ô hữu hạn). Prompt 2 (đệm token rác): hòa điểm 9.9375 ở bước 11 → 41/64.",
      "Số đo: lab/03b_divergence.py")

slide("figure", "Kết quả", "Batch: mỗi bước gần như không chậm, throughput tăng gần tỉ lệ",
      IMG("fig4_batch.svg", "batch decode", 440),
      "Lab 4: eager 50–55 ms/bước ở batch 1–32 (62 ở 64) → 19.2 → 1 027 token/s. Compile 5.77 → 13.21 ms → 173 → 4 844 token/s. Suy ra: AI ≈ batch (weights đọc 1 lần cho cả batch) nên còn memory/overhead-bound tới khá xa. Pope et al.: ở batch nhỏ thời gian đọc weights chiếm chủ đạo. Vì sao compile batch 64 chậm hơn roofline 3.6×: chưa rõ, cần profile.",
      'Số đo: lab/04_batch_decode.py · <a href="https://arxiv.org/abs/2211.05102">Pope et al. 2022</a>')

slide("concept", "Đo đúng", "TTFT / TPOT / ITL: hỏi định nghĩa, báo phân vị, ghi điều kiện", '''
<table><tr><th>Công cụ</th><th>Định nghĩa</th></tr>
<tr><td>NVIDIA NIM</td><td>TTFT gồm cả xếp hàng + mạng; ITL “also known as TPOT”</td></tr>
<tr><td>vLLM</td><td>“Metric terminology is not standardized”; TPOT ≠ ITL; mặc định báo p99</td></tr>
<tr><td>Khóa học này</td><td>TTFT tới token đầu; ITL giữa 2 token; TPOT = trung bình ITL của 1 request</td></tr></table>
<div class="callout teal" style="margin-top:12px">Luôn kèm: số mẫu, phân vị (p50/p90/p99), xung nhịp + công suất GPU lúc đo.</div>''',
      "Nguồn: NIM metrics, vLLM benchmark docs, vllm bench serve (--metric-percentiles mặc định 99).",
      '<a href="https://docs.nvidia.com/nim/benchmarking/llm/metrics">NIM</a> · <a href="https://docs.vllm.ai/en/latest/benchmarking/cli/">vLLM</a>')

slide("figure", "Kết quả", "ITL p50 49.5 ms nhưng p99 129 ms; GPU chạy ở ~800 MHz",
      IMG("fig5_ttft_tpot.svg", "TTFT và ITL", 400),
      "Lab 5: 24 request, prompt 64–2 048, 64 token, eager. TTFT p50 134.6 ms. ITL 1 512 mẫu: p50 49.5, p99 129.1. Với 24 request, p99 của TTFT gần như là max → chưa đáng tin. Xung nhịp SM trung vị 802 MHz (412–1 717), công suất trung vị 26.5 W — suy luận: GPU chờ CPU nên tự hạ xung. Máy này báo giới hạn công suất 115 W (đo 115 W khi nhân ma trận lớn, lab 1b) — nên không phải bị khóa xung.",
      "Số đo: lab/05_ttft_tpot.py")

slide("concept", "Ứng dụng", "Serving engine gỡ từng trần thế nào?", '''
<div class="grid3">
  <div class="card"><h4>Overhead</h4><p>vLLM chụp CUDA graph mặc định (<code>enforce_eager</code> tắt); llama.cpp viết bằng C/C++ (Ch8).</p></div>
  <div class="card"><h4>Băng thông</h4><p>Batching nhiều request; giảm byte bằng quantization (Ch4).</p></div>
  <div class="card"><h4>Tính toán</h4><p>Kernel attention tốt (FlashAttention, Ch5); chia prefill thành đoạn (Ch7).</p></div>
</div>''', "CUDA graph tốn thêm bộ nhớ (vLLM: conserving memory) — đánh đổi tốc độ lấy VRAM.",
      '<a href="https://docs.vllm.ai/en/latest/configuration/conserving_memory.html">vLLM: conserving memory</a>')

slide("myth", "Ôn tập", "5 hiểu sai hay gặp", '''
<table class="myth">
  <tr><th style="width:46%">❌ Hiểu sai</th><th>✅ Thực tế</th></tr>
  <tr><td>Decode chậm vì GPU yếu</td><td>Eager batch 1: GPU bận ~6–9%; nút cổ chai là CPU gửi lệnh</td></tr>
  <tr><td>Memory-bound thì mua GPU nhiều TFLOPS</td><td>Cần băng thông hoặc giảm byte; TFLOPS không giúp</td></tr>
  <tr><td>Tăng batch thì mỗi request chậm tương ứng</td><td>Eager: 52 ms ở batch 1, 51 ms ở batch 32; compile: 5.8 → 13.2 ms ở batch 64</td></tr>
  <tr><td>torch.compile luôn cho output y hệt</td><td>Logits lệch nhỏ; greedy rẽ hướng ở chỗ hòa điểm</td></tr>
  <tr><td>Báo trung bình là đủ</td><td>Báo phân vị + số mẫu; ITL p99 ≈ 2.6 × p50</td></tr>
</table>''', "Mỗi dòng ứng với lab 2, mục 3.1, lab 4, lab 3b, lab 5.")

slide("check", "Tự kiểm tra", "3 câu hỏi — trả lời trong đầu rồi bấm để xem đáp án", '''
<div class="qa"><b>1.</b> Prefill 2 048 token: compute-bound hay memory-bound? <span class="hint">(bấm)</span>
  <div class="a">Như phép nhân M = 2 048: AI ≈ 552 ≫ ridge 92 → compute-bound. TTFT tăng theo độ dài prompt (số đo nhiễu).</div></div>
<div class="qa"><b>2.</b> Vì sao CUDA graph cần static cache? <span class="hint">(bấm)</span>
  <div class="a">Graph phát lại đúng shape và địa chỉ đã chụp; KV cache động dài thêm mỗi bước nên shape đổi.</div></div>
<div class="qa"><b>3.</b> Tăng batch eager từ 1 lên 32, thời gian mỗi bước gần như không đổi. Điều đó nói gì? <span class="hint">(bấm)</span>
  <div class="a">GPU đang rảnh — bị giới hạn bởi overhead (hoặc băng thông), chưa phải tính toán. Throughput tăng gần 32 lần.</div></div>''',
      "Làm đủ quiz.html để được chấm điểm và lưu kết quả lên trang chủ.")

slide("summary", "Tổng kết", "Chương 3 trong một hình",
      IMG("fig7_summary.svg", "tổng kết", 520),
      "3 trần: băng thông (AI < ridge), tính toán (AI > ridge), overhead (CPU gửi lệnh). Mỗi trần có cách gỡ riêng. Đo trước khi tối ưu.")

slide("summary", "Tổng kết", "5 điều phải nhớ", '''
<div class="steps" style="gap:14px">
  <div class="step" style="font-size:21px"><span class="num">1</span><span><b>AI = FLOP ÷ byte.</b> &lt; ridge (~92) → memory-bound; &gt; ridge → compute-bound.</span></div>
  <div class="step" style="font-size:21px"><span class="num">2</span><span><b>Decode batch 1: AI ≈ 1</b> → lẽ ra ~3.5 ms/token.</span></div>
  <div class="step" style="font-size:21px"><span class="num">3</span><span><b>Eager còn chậm hơn nhiều</b>: 1 031 kernel nhỏ, GPU bận ~6–9%.</span></div>
  <div class="step" style="font-size:21px"><span class="num">4</span><span><b>CUDA graph</b>: 52 → 5.8 ms; <b>batch</b>: tới 4 844 token/s.</span></div>
  <div class="step" style="font-size:21px"><span class="num">5</span><span><b>Đo đúng</b>: profiler, CUDA event, phân vị, xung nhịp + công suất.</span></div>
</div>''', "Nếu chỉ nhớ một câu: tính AI để biết trần nào, rồi đo bằng profiler — trên laptop này, eager batch 1 bị overhead chứ không phải băng thông.")

slide("checklist", "Tự đánh giá", "Bạn đã nắm Chương 3 chưa?", '''
<div class="row">
  <div class="col ck" style="flex:1.4">
    <label><input type="checkbox"><span>1. Tính FLOP, byte, AI của một phép nhân</span></label>
    <label><input type="checkbox"><span>2. Vẽ roofline cho GPU của mình từ 2 số đo</span></label>
    <label><input type="checkbox"><span>3. Dùng profiler biết GPU bận bao nhiêu %</span></label>
    <label><input type="checkbox"><span>4. Giải thích vì sao CUDA graph cần static cache</span></label>
    <label><input type="checkbox"><span>5. Báo TTFT/TPOT/ITL theo phân vị kèm điều kiện đo</span></label>
  </div>
  <div class="col"><p class="lbl">Bước tiếp theo</p>
    <a class="card" href="lab/ch03_lab.html" style="display:block;margin-bottom:10px;text-decoration:none;color:var(--ink)"><b>1. Notebook</b> — chạy từng cell trên laptop</a>
    <a class="card" href="quiz.html" style="display:block;margin-bottom:10px;text-decoration:none;color:var(--ink)"><b>2. Quiz</b> — cần ≥ 80%</a>
    <a class="card" href="lecture.html#s10" style="display:block;margin-bottom:10px;text-decoration:none;color:var(--ink)"><b>3. 3 câu tự giải thích</b> — gửi để được chấm</a>
    <a class="card" href="interactive/roofline.html" style="display:block;text-decoration:none;color:var(--ink)"><b>▶ Mô phỏng roofline</b></a></div>
</div>''', "Các ô tick được lưu trong trình duyệt (localStorage). Chương chỉ hoàn thành khi làm xong notebook, quiz ≥ 80% và 3 câu tự giải thích đạt.")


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
