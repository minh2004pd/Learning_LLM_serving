"""Sinh slides.html cho Chương 2 theo storyboard.md + design-system (phần công cụ chép từ build_slides.py của Chương 1).

  uv run python lectures/ch02-gpu-memory/build_slides.py

Output trong slide code được đọc thẳng từ lab/ch02_lab.ipynb (đã chạy) để luôn khớp số thật.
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


def T(term, tip):
    return f'<abbr class="t" title="{E(tip)}">{term}</abbr>'


S = []   # danh sách slide (html)

# Thuật ngữ -> giải thích ngắn. Mỗi slide: lần xuất hiện ĐẦU TIÊN của mỗi thuật ngữ được gắn tooltip (quy tắc: giải thích ngay tại chỗ).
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
  <div class="kicker">LLM Inference &amp; Serving Engineering · Chương 2</div>
  <h1>GPU, VRAM và<br>quản lý bộ nhớ</h1>
  <p class="mute" style="font-size:22px">GPU đọc dữ liệu từ đâu, mỗi số tốn bao nhiêu byte, VRAM đi vào đâu — và khi đầy thì sao.</p>
  <p class="q">❓ Vì sao model 3 GB trên GPU 6 GB có lúc chậm gấp đôi mà không báo lỗi gì?</p>
  <aside class="notes">Câu hỏi mở đầu được trả lời ở slide 18–19. Phím N để bật/tắt ghi chú; ← → để chuyển slide.</aside>
</section>''')

slide("problem", "Vấn đề", "Model 3 GB, GPU 6 GB: prompt dài thêm 14%, chậm gấp 2.2 lần", '''
<div class="grid2">
  <div class="card"><h4>Prompt 28 672 token</h4><p style="font-size:44px;margin:6px 0"><b>13.6 s</b></p><p>prefill Qwen2.5-1.5B BF16</p></div>
  <div class="card"><h4>Prompt 32 768 token</h4><p style="font-size:44px;margin:6px 0" class="blue"><b>30.5 s</b></p><p>dài hơn 14%, lâu hơn 2.2 lần — <b>không có lỗi</b></p></div>
</div>
<p style="font-size:20px;margin-top:16px">Cần 3 thứ để giải thích: GPU đọc dữ liệu từ đâu · mỗi số tốn bao nhiêu byte · VRAM đi vào những phần nào và khi vượt thì WSL2 làm gì.</p>''',
      "Số đo lab 5 (05_spill_curve.py): 28 672 token → 13 587 ms; 32 768 token → 30 500 ms. 32 768 ÷ 28 672 ≈ 1.14; 30 500 ÷ 13 587 ≈ 2.24. Context tối đa của model là 32 768 token (config) nên cả hai prompt đều hợp lệ.",
      "Số đo: lab/05_spill_curve.py · results/lab5_spill.txt")

slide("concept", "Mục tiêu", "Sau chương này bạn làm được 5 việc", '''
<div class="steps" style="gap:12px">
  <div class="step"><span class="num">1</span><span><b>Giải thích GPU đọc dữ liệu từ đâu</b> và vì sao băng thông VRAM quyết định tốc độ decode.</span></div>
  <div class="step"><span class="num">2</span><span><b>Chọn dtype có lý do:</b> byte, khoảng giá trị, độ mịn, tốc độ tensor core.</span></div>
  <div class="step"><span class="num">3</span><span><b>Tách VRAM thành 6 phần</b> và đo được từng phần.</span></div>
  <div class="step"><span class="num">4</span><span><b>Đọc đúng 3 công cụ đo</b> và thông báo OOM.</span></div>
  <div class="step"><span class="num">5</span><span><b>Ước tính trước</b> model + prompt có vừa GPU không — và biết WSL2 có thể tràn sang RAM.</span></div>
</div>''', "Trùng với mục 1.2 của bài giảng và checklist ở slide cuối.")

slide("concept", "Kiến thức nền", "3 điều từ Chương 1 sẽ dùng lại", '''
<div class="grid3">
  <div class="card"><h4>① Weights</h4><p>= số tham số × byte/số. 0.5B: 494 032 768 tham số; 1.5B: 1 543 714 304.</p></div>
  <div class="card"><h4>② KV cache / token</h4><p>= 2 × layer × KV head × head_dim × byte. 0.5B: 12 KiB; 1.5B: 28 KiB.</p></div>
  <div class="card"><h4>③ Logits</h4><p>Mặc định tính cho <b>mọi</b> vị trí: 151 936 điểm mỗi token. <code>logits_to_keep=1</code> chỉ tính vị trí cuối.</p></div>
</div>
<p style="font-size:19px;margin-top:16px">Đơn vị: <b>MiB</b> = 2<sup>20</sup> byte · <b>GiB</b> = 2<sup>30</sup> byte · <b>GB/s</b> = 10<sup>9</sup> byte/giây.</p>''',
      "1.5B: 2 × 28 layer × 2 KV head × 128 head_dim × 2 byte = 28 672 byte = 28 KiB. Số tham số đọc từ header safetensors (Ch1, knowledge_base/sources.md).")

slide("figure", "Nguyên lý", "GPU có bộ nhớ riêng: dữ liệu đi VRAM → L2 → SM",
      IMG("fig1_gpu_memory.svg", "tầng bộ nhớ GPU", 520),
      "30 SM đo bằng get_device_properties; mỗi SM GA10x có 128 CUDA core, 4 tensor core, thanh ghi 256 KB, L1/shared 128 KB (whitepaper GA102). L2 3 MiB dùng chung — nhỏ hơn 300 lần weights 950 MiB của 0.5B, nên mỗi bước decode đọc lại weights từ VRAM (Ch1 mục 5.3). VRAM đo ~284 GB/s (trung vị, lab 1; dao động giữa các lần chạy), lý thuyết 336 GB/s. PCIe nối chip GPU với RAM hệ thống.",
      'Số đo: lab 1 · <a href="https://www.nvidia.com/content/PDF/nvidia-ampere-ga-102-gpu-architecture-whitepaper-v2.pdf">whitepaper GA102</a> · <a href="https://docs.nvidia.com/cuda/cuda-programming-guide/01-introduction/programming-model.html">CUDA Programming Guide</a>')

slide("figure", "Nguyên lý", "Xin 9 GiB trên GPU 6 GiB: không lỗi, nhưng phần vượt chậm ≈ 65 lần",
      IMG("fig4_oversubscribe.svg", "băng thông khi tràn", 430) +
      '<p style="font-size:19px;margin-top:6px">Windows/WSL2 cho phần vượt <b>tràn sang RAM</b> (system memory fallback). Linux/server: thường báo OOM (chưa đo trong khóa).</p>',
      "Lab 1 xin từng khối 256 MiB, mỗi khối đo băng thông x.add_(1). Tới 5 632 MiB: trung vị 283.9 GB/s; vượt tổng VRAM: 4.4 GB/s → ≈ 65 lần. Mốc phụ thuộc app khác đang dùng GPU. NVIDIA App 11.0.9: 'Migrated CUDA System Fallback policy from the NVIDIA Control Panel'.",
      'Số đo: lab 1 · <a href="https://www.nvidia.com/en-us/software/nvidia-app/release-highlights/">NVIDIA App release highlights</a>')

slide("figure", "Nguyên lý", "dtype = dấu + mũ (khoảng giá trị) + mantissa (độ mịn)",
      IMG("fig2_dtype_bits.svg", "bố cục bit", 470),
      "Ví dụ đời thường: 6.02 × 10^23 — số mũ cho biết lớn cỡ nào, 6.02 cho biết chính xác tới mấy chữ số. BF16 giữ 8 bit mũ như FP32 nên không tràn, nhưng chỉ 7 bit mantissa. FP16 mịn hơn nhưng lớn nhất 65 504. Ampere (CC 8.6) không có tensor core FP8.",
      'Bố cục bit: <a href="https://arxiv.org/abs/1905.12322">Kalamkar et al. 2019</a> · <a href="https://arxiv.org/abs/2209.05433">Micikevicius et al. 2022</a> · số: torch.finfo (lab 3)')

o3 = cell_out("70000.0")
slide("code", "Code · Notebook cell 3", "FP16 tràn ở 70 000; BF16 không tràn nhưng thô", f'''
<div class="codegrid">
  <div><p class="lbl">Code chính</p><pre>{code('big = torch.tensor(70000.0).to(dt).item()' + chr(10) + 'one = (torch.tensor(1.0, dtype=dt)' + chr(10) + '       + torch.tensor(1 / 512, dtype=dt)).item()')}</pre>
    <p class="lbl" style="margin-top:12px">Nhận xét</p><p style="font-size:18px">FP16: 70000 → <b>inf</b>. BF16: 1 + 1/512 → <b>1</b> (bước quanh 1 là 1/128). Cộng dồn thẳng nhiều số nhỏ ở 16 bit dễ sai — chỗ cần cộng dồn thường tính ở FP32 (vd softmax trong Transformers).</p></div>
  <div><p class="lbl">Output thật</p><pre class="out">{E(o3)}</pre></div>
</div>''',
      "Lab 3 còn cộng 10 000 lần 0.01 (đúng = 100): FP32 100.003, FP16 kẹt ở 32, BF16 kẹt ở 4 — khi tổng lớn, bước giữa hai số kề nhau lớn hơn 0.01 nên phép cộng không đổi gì.",
      "Notebook: lab/ch02_lab.ipynb, cell 3 · lab/03_dtypes.py")

slide("result", "Vì sao 16 bit", "Matmul BF16 nhanh ≈ 4.9×, nhưng chỉ đúng ~2–3 chữ số", '''
<div class="row">
  <div class="col" style="flex:1.3"><p class="lbl">Nhân 4096 × 4096: nhanh ↔ sai (lab 3, 3b)</p>
    <table><tr><th>dtype</th><th>TFLOPS</th><th>C[0,0] (đúng 11.5674)</th><th>sai tương đối</th></tr>
    <tr><td>FP32 (không TF32)</td><td>3.5</td><td>11.5674</td><td>6 × 10⁻⁷</td></tr><tr><td>FP32 + TF32</td><td>8.9</td><td>11.5753</td><td>3 × 10⁻⁴</td></tr>
    <tr><td>FP16</td><td>17.0</td><td>11.5781</td><td>4 × 10⁻⁴</td></tr><tr><td><b>BF16</b></td><td><b>16.9</b></td><td><b>11.6250</b></td><td><b>3 × 10⁻³</b></td></tr></table>
    <p style="font-size:17px;margin-top:6px">Sai do <b>lưu</b> A, B và <b>ghi</b> C ở dtype ngắn (BF16: vạch cách nhau 0.0625 ở khoảng 8–16); cách GPU cộng dồn gần như không thêm sai.</p></div>
  <div class="col"><p class="lbl">Weights Qwen2.5-0.5B (lab 3)</p>
    <table><tr><th>dtype</th><th>MiB</th><th>token kế</th></tr>
    <tr><td>FP32</td><td>1 885.3</td><td>“ Việt” 0.577</td></tr><tr><td>BF16</td><td>949.9</td><td>“ Việt” 0.562</td></tr>
    <tr><td>FP16</td><td>950.4</td><td>“ Việt” 0.581</td></tr></table>
    <div class="callout teal" style="margin-top:10px">Cùng đáp án; xác suất lệch tối đa so với FP32: 0.0151 (BF16).</div></div>
</div>''',
      "Sai tương đối = ‖C_dtype − C_FP64‖ / ‖C_FP64‖ (lab 3b, so với FP64); làm tròn để dễ đọc: 5.75e-7, 2.94e-4, 3.60e-4, 2.88e-3. Tách theo bước (lab 3b): chỉ làm tròn A, B → 2.94e-4 / 2.35e-3 (FP16/BF16); + làm tròn kết quả C → 3.60e-4 / 2.88e-3; GPU thật → đúng bằng 3.60e-4 / 2.88e-3. Vậy phần do cộng dồn gần như bằng 0 (suy luận: kernel cộng dồn ở độ chính xác cao hơn). C[0,0]: làm tròn thẳng đáp án 11.5674 về BF16 là 11.5625, nhưng vì A, B đã làm tròn trước nên tích là 11.6498 → ghi BF16 11.625. Bật/tắt allow_bf16_reduced_precision_reduction (mặc định True) cho cùng sai số. Bảng làm tròn 1 chữ số. TFLOPS = 2·4096³ / thời gian, median 10 lần. 39.4 ÷ 8.1 ≈ 4.86 so với FP32 thuần trên CUDA core; so với TF32 (cũng trên tensor core) chỉ 15.4 ÷ 8.1 ≈ 1.9. Decode bị giới hạn bởi đọc weights nên lợi chính của BF16 là đọc nửa số byte — ước tính nhanh ≈ 2×, không phải 4.9×. PyTorch 2.14 mặc định tắt TF32 cho matmul (allow_tf32 = False). Transformers 5 nạp theo dtype trong config.json — Qwen2.5 là bfloat16.",
      'Số đo: lab/03_dtypes.py, lab/03b_matmul_error.py · <a href="https://docs.pytorch.org/docs/2.14/notes/cuda.html">PyTorch: TF32</a>')

slide("figure", "Khái niệm", "VRAM của một tiến trình gồm 6 phần",
      IMG("fig3_vram_parts.svg", "VRAM gồm những phần nào", 450),
      "Một snapshot nvidia-smi 1 855 MiB, tách: CUDA context + thư viện = nvidia-smi − mốc gốc (0) − reserved (143); weights 950 (942.3 lý thuyết + 7.9 làm tròn khối của allocator, lab 7); KV cache 24 (= 2 048 × 12 288 byte); logits 594 (= 2 048 × 151 936 × 2 byte) hoặc 0.3 nếu logits_to_keep=1; khác ≈ 8 (suy luận: workspace của cuBLAS, xuất hiện ngay sau matmul đầu tiên); cache trống của PyTorch = reserved − allocated. Phần tạm (activation) không thấy sau forward, chỉ thấy ở đỉnh (slide 17).",
      "Số đo: lab/02_vram_breakdown.py")

o4 = cell_out("sau khi nạp weights")
slide("code", "Code · Notebook cell 4", "3 cách đo, 3 con số", f'''
<div class="codegrid">
  <div><p class="lbl">Mỗi công cụ thấy gì</p>
    <ul style="font-size:18px"><li><code>memory_allocated</code>: tensor đang sống — khớp tính tay</li>
    <li><code>memory_reserved</code>: PyTorch đang giữ (gồm phần trống)</li>
    <li><code>mem_get_info</code>: cả GPU — trên WSL2 báo “đã dùng” ~1 GiB dù nvidia-smi báo 0</li></ul>
    <div class="callout warn" style="margin-top:10px">Đo tiến trình của mình: <code>max_memory_allocated</code>. GPU còn chỗ không: đo thật (lab 1).</div></div>
  <div><p class="lbl">Output thật</p><pre class="out">{E(o4)}</pre></div>
</div>''',
      "nvidia-smi trong WSL (lab 1) và trên Windows WDDM (lab 7) đều báo 0 MiB đã dùng trước khi chạy, nhưng mem_get_info báo trống 5 118 MiB; lab 1 lại xin nhanh được 5 632 MiB. Suy luận: con số của mem_get_info trên WDDM có thể là ngân sách do Windows đặt — chưa có tài liệu chính thức. NVIDIA WSL guide: NVML chưa hỗ trợ mọi truy vấn.",
      'Notebook: cell 4 · <a href="https://docs.pytorch.org/docs/2.14/notes/cuda.html">PyTorch memory management</a> · <a href="https://docs.nvidia.com/cuda/wsl-user-guide/index.html">CUDA on WSL</a>')

o7 = cell_out("y = torch.empty(512 * MiB")
slide("code", "Code · Notebook cell 7", "del tensor ≠ trả VRAM: allocator giữ lại để dùng sau", f'''
<div class="codegrid">
  <div><p class="lbl">Code chính</p><pre>{code('y = torch.empty(512 * MiB, dtype=torch.uint8, device="cuda")' + chr(10) + 'del y                      # về cache của PyTorch' + chr(10) + 'torch.cuda.empty_cache()   # trả phần trống về driver')}</pre>
    <p class="lbl" style="margin-top:12px">Nhận xét</p><p style="font-size:18px">Sau <code>del</code>, reserved không giảm → nvidia-smi vẫn báo cao. Đây là thiết kế (xin VRAM từ driver chậm), không phải rò rỉ.</p></div>
  <div><p class="lbl">Output thật</p><pre class="out">{E(o7)}</pre></div>
</div>''',
      "Docs PyTorch: vùng cache chưa dùng 'will still show as if used in nvidia-smi'; empty_cache 'releases all unused cached memory … so that those can be used by other GPU applications', không giải phóng tensor đang sống. Trong output, reserved trước khi xin là 2 414 MiB vì cache còn giữ vùng của cell 5–6.",
      "Notebook: lab/ch02_lab.ipynb, cell 7")

slide("figure", "Cơ chế", "Phân mảnh: tách “địa chỉ” khỏi “bộ nhớ thật” thì xin được 1 100 MiB",
      IMG("fig7b_fragmentation_rows.svg", "phân mảnh: địa chỉ và bộ nhớ thật", 500),
      "Tensor cần địa chỉ liền nhau; mỗi địa chỉ phải gắn với bộ nhớ thật. Mặc định: 1 lần cudaMalloc = 1 vùng, địa chỉ + bộ nhớ thật dính liền, chỉ trả được cả vùng → vùng 1 200 MiB còn 15 tensor nên 600 MiB trống vẫn bị giữ → phải xin vùng mới, 1 200 + 1 100 = 2 300 > 2 048 → OOM. expandable_segments: một dải địa chỉ nới dần (docs PyTorch: “one segment that grows … appended to the end”); lab 6b (memory_snapshot): lúc trả tensor reserved vẫn 1 200 (chưa gỡ); khi xin 1 100 MiB thiếu chỗ, allocator gỡ bộ nhớ thật của 15 mẩu trống rồi thử lại → khối mới ở +1 200 MiB (địa chỉ thấp nhất còn vừa), reserved 1 700 = 600 + 1 100. Mã nguồn CUDACachingAllocator.cpp dòng 345–384 (cơ chế), 4250–4264 (mặc định chỉ trả vùng không bị chia). Đặt qua PYTORCH_ALLOC_CONF (tên mới ở PyTorch 2.14; tên cũ PYTORCH_CUDA_ALLOC_CONF vẫn dùng được) trước khi CUDA khởi tạo.",
      "Số đo: lab/06_allocator.py, lab/06b_segments.py")

slide("concept", "Liên hệ", "Đây chính là bộ nhớ ảo / phân trang — áp dụng cho VRAM", '''
<div class="grid2">
  <div class="card"><h4>Hệ điều hành (RAM)</h4><p>Chương trình thấy <b>địa chỉ ảo liền nhau</b>; RAM thật chia thành trang (thường 4 KiB) nằm rời rạc, nối bằng bảng trang.</p></div>
  <div class="card"><h4>expandable_segments (VRAM)</h4><p>Dải địa chỉ dài cho tensor; bộ nhớ thật gắn/gỡ bằng API bộ nhớ ảo của CUDA (<code>cuMemMap</code> / <code>cuMemUnmap</code>). Đơn vị gắn/gỡ nhỏ nhất <b>2 MiB</b> (đo); PyTorch gắn/gỡ theo khối <b>20 MiB</b>.</p></div>
</div>
<div class="callout teal" style="margin-top:14px">Ví dụ: địa chỉ = số nhà, bộ nhớ thật = đất. Mặc định: mua nguyên lô, còn 1 căn có người thì không bán lại được. expandable_segments: phố đánh số sẵn, <b>khi thiếu đất</b> (hoặc empty_cache) thì thu lại đất của căn bỏ trống rồi xây dãy mới.</div>
<p style="font-size:19px;margin-top:12px">Gặp lại ở <b>PagedAttention</b> (vLLM, Ch6/9): KV cache chia block, bảng block logic → block thật.</p>''',
      "Chỗ ví dụ sai: đất chỉ thu theo lô 20 MiB, chỉ khi thiếu chỗ hoặc gọi empty_cache() (bước A của lab 6b: lúc trả tensor reserved vẫn 1 200), và việc gắn/gỡ tốn thời gian (có đồng bộ GPU); con phố dài khoảng 1.125 lần tổng VRAM, không vô hạn. Đơn vị 2 MiB: cuMemGetAllocationGranularity trên máy này (lab 6b). 20 MiB: mã nguồn PyTorch ('we use 2MiB pages for our small pool and 20MiB pages for our large pool'). PagedAttention lấy cảm hứng trực tiếp từ bộ nhớ ảo của hệ điều hành (Kwon et al. 2023); khác: làm riêng cho KV cache, KHÔNG dùng API bộ nhớ ảo của CUDA — vLLM tự quản bảng block, kernel attention tra bảng để đọc block rời rạc.",
      'Số đo: lab/06b_segments.py · <a href="https://github.com/pytorch/pytorch/blob/5c4886908584029761b579af026dcfb627c84070/c10/cuda/CUDACachingAllocator.cpp#L345-L384">PyTorch allocator source</a> · <a href="https://docs.nvidia.com/cuda/cuda-driver-api/group__CUDA__VA.html">CUDA VMM API</a> · <a href="https://arxiv.org/abs/2309.06180">Kwon et al. 2023</a>')

slide("code", "Đọc lỗi", "Thông báo OOM nói gì?", '''
<pre class="out" style="font-size:16px">CUDA out of memory. Tried to allocate 1.07 GiB.
GPU 0 has a total capacity of 6.00 GiB of which 3.83 GiB is free.
2.00 GiB allowed; Of the allocated memory 600.00 MiB is allocated by PyTorch,
and 600.00 MiB is reserved by PyTorch but unallocated.
If reserved but unallocated memory is large try setting
PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True to avoid fragmentation.</pre>
<div class="grid3" style="margin-top:12px">
  <div class="card"><h4>Tried to allocate</h4><p>khối đang xin (1 100 MiB)</p></div>
  <div class="card"><h4>allocated by PyTorch</h4><p>tensor đang sống</p></div>
  <div class="card"><h4>reserved but unallocated</h4><p>cache trống — lớn mà vẫn OOM ⇒ <b>phân mảnh</b></p></div>
</div>''',
      "Output thật của lab 6 (trần 2 GiB đặt bằng set_per_process_memory_fraction để thấy OOM trên WSL2). '3.83 GiB is free' là của cả GPU, không phải của tiến trình bị giới hạn.",
      "Số đo: lab/06_allocator.py · results/lab6_allocator.txt")

slide("concept", "Đoán trước", "Prompt dài thì phần nào chiếm VRAM nhiều nhất?", '''
<div class="grid3">
  <div class="card"><h4>A. KV cache</h4><p>12 KiB/token ở 0.5B</p></div>
  <div class="card"><h4>B. Phần tạm (activation)</h4><p>kết quả trung gian của các layer</p></div>
  <div class="card"><h4>C. Logits</h4><p>151 936 điểm × 2 byte cho mỗi token</p></div>
</div>
<div class="callout warn" style="margin-top:16px">Ghi đáp án ra giấy, cho cả 2 trường hợp: logits chỉ vị trí cuối, và logits mọi vị trí. Kết quả ở slide sau.</div>''',
      "Dự đoán trước rồi đối chiếu giúp phát hiện mô hình tư duy sai. Phần lớn người học đoán KV cache.")

slide("figure", "Kết quả", "Logits mọi vị trí lớn nhất; nếu bỏ đi thì phần tạm lớn hơn KV cache",
      IMG("fig5_prefill_peak.svg", "đỉnh prefill", 470),
      "Logits mọi vị trí: 151 936 × 2 byte ≈ 296.75 KiB mỗi token (12 288 token → 3 561 MiB). Chỉ vị trí cuối: phần tạm ≈ 36 KiB/token (1 152.3 MiB ở 32 768 token) — gấp 3 lần KV cache 12 KiB/token; 1.5B: 65 vs 28 KiB. Ước tính: chủ yếu là các vector trung gian của MLP (4 864 chiều × 2 byte × ~3 ≈ 28.5 KiB/token). Mọi phần tăng tuyến tính theo prompt. Vì sao bên phải không thấy tím? Đỉnh là MỘT thời điểm. Lab 4b (8 192 token, trừ weights): đỉnh giai đoạn layer 390 MiB (phần tạm ≈ 294) ở cả hai chế độ; ngay trước LM head chỉ còn 118 MiB (phần tạm đã giải phóng); chế độ mọi vị trí tạo logits 2 374 MiB sau đó → đỉnh cả lần 2 492 rơi vào lúc tạo logits. Hai đỉnh không chồng lên nhau → không cộng 36 KiB/token vào chế độ này.",
      "Số đo: lab/04_prefill_peak.py, lab/04b_peak_timeline.py · results/lab4_prefill_peak.csv, lab4b_peak_timeline.txt")

slide("figure", "Kết quả", "Vượt VRAM nhanh: không OOM, nhưng mỗi token chậm hẳn",
      IMG("fig6_spill.svg", "điểm tràn", 450),
      "Qwen2.5-1.5B: ms/1k token tăng đều 248 → 485 tới 28 672 token (đỉnh 5 558 MiB); 30 720 token (đỉnh 5 752 MiB) nhảy lên 723; 32 768 token (5 930 MiB) 953. Suy luận: phần vượt ~5 632 MiB nằm ở RAM hệ thống, GPU đọc qua PCIe — khớp mốc lab 1; lab chưa xác định tensor nào bị đặt ở RAM. Lab 7: đỉnh RESERVED đã vượt mốc từ 24 576 token (5 878 MiB) mà thời gian chưa nhảy; chỉ nhảy khi đỉnh ALLOCATED vượt → trên máy này allocated dự báo tốt hơn (suy luận: WDDM đẩy khối cache trống ra RAM trước). Mốc đo theo bước 256 MiB. Đây là lời giải cho slide 2.",
      "Số đo: lab/05_spill_curve.py")

slide("steps", "Ví dụ tính tay", "Qwen2.5-1.5B: prompt dài tối đa bao nhiêu thì vẫn nhanh?", '''
<div class="steps">
  <div class="step"><span class="num">1</span><span>Weights BF16 (đo): <b>2 953.4 MiB</b></span></div>
  <div class="step"><span class="num">2</span><span>Mỗi token: KV 28 KiB + phần tạm 65.006 KiB = <b>93.006 KiB</b></span></div>
  <div class="step"><span class="num">3</span><span>Chỗ còn lại: 5 632 − 2 953.4 = 2 678.6 MiB = 2 742 886 KiB</span></div>
  <div class="step"><span class="num">4</span><span>2 742 886 ÷ 93.006 ≈ <b>29 491 token</b></span></div>
</div>
<div class="callout teal" style="margin-top:12px">Đối chiếu lab 5: 28 672 token vẫn nhanh, 30 720 token đã chậm ✓</div>''',
      "Công thức (logits chỉ vị trí cuối): đỉnh ≈ weights + n × b × (KV/token + phần tạm/token) + logits, so với ~5 632 MiB tensor nhanh (đo theo bước 256 MiB) (lab 1; CUDA context ~143 MiB nằm ngoài con số này). Phần tạm/token phải đo cho từng model: 2 080.2 MiB × 1 024 ÷ 32 768 = 65.006 KiB. Kiểm tra thêm: prompt 16 384 → 2 953.4 + 448 + 1 040.1 + 0.3 ≈ 4 441.8 MiB, đo được 4 442 MiB.",
      'Số đo: lab 4, lab 5 · <a href="interactive/vram-planner.html">▶ mô phỏng ngân sách VRAM</a>')

slide("concept", "Ứng dụng", "vLLM: dành sẵn gần hết VRAM còn lại cho KV cache ngay lúc khởi động", '''
<div class="steps" style="gap:12px">
  <div class="step"><span class="num">1</span><span>Ngân sách = <code>gpu_memory_utilization</code> × VRAM tổng</span></div>
  <div class="step"><span class="num">2</span><span>Nạp weights, chạy thử → biết activation + CUDA graph cần bao nhiêu</span></div>
  <div class="step"><span class="num">3</span><span>Phần còn lại dành sẵn cho KV cache (v0.36 mặc định: tính từ bộ nhớ thật còn trống sau khi chụp CUDA graph)</span></div>
</div>
<div class="grid2" style="margin-top:14px">
  <div class="card"><h4>Vì vậy</h4><p>nvidia-smi báo vLLM chiếm gần hết VRAM ngay khi khởi động — bình thường.</p></div>
  <div class="card"><h4>Khi thiếu</h4><p>Báo lỗi ngay lúc khởi động. Giảm <code>max_model_len</code> (độ dài tối đa 1 request), <code>max_num_seqs</code> (số request cùng lúc) hoặc <code>enforce_eager</code> (tắt CUDA graph).</p></div>
</div>''',
      "vLLM v0.36.0 có 2 cách: (1) ước tính — available_kv = requested_memory − non_kv_cache_memory − cudagraph_memory_estimate (gpu_worker.py), dùng khi tắt extensible KV cache hoặc driver không hỗ trợ; (2) mặc định trên CUDA — extensible KV cache: tính từ bộ nhớ thật còn trống sau khi chụp CUDA graph. CUDA graph: ghi lại chuỗi kernel rồi phát lại bằng 1 lệnh, tốn thêm bộ nhớ. WSL2 dùng cách nào: chưa kiểm tra. Mặc định gpu_memory_utilization: 1.0 khi bật extensible KV cache, 0.92 khi không — xem docs đúng phiên bản. Học kỹ ở Chương 9.",
      '<a href="https://docs.vllm.ai/en/stable/configuration/engine_args.html">vLLM engine args</a> · <a href="https://docs.vllm.ai/en/latest/configuration/conserving_memory.html">conserving memory</a>')

slide("myth", "Ôn tập", "5 hiểu sai hay gặp", '''
<table class="myth">
  <tr><th style="width:46%">❌ Hiểu sai</th><th>✅ Thực tế</th></tr>
  <tr><td>Model 3 GB, GPU 6 GB → thoải mái</td><td>Còn KV, phần tạm, logits, context — 1.5B ở 30k token đã vượt</td></tr>
  <tr><td>nvidia-smi báo đầy → rò rỉ bộ nhớ</td><td>Thường là cache của allocator: xem <code>memory_allocated</code></td></tr>
  <tr><td>Không báo OOM → đủ VRAM</td><td>WSL2 tràn sang RAM, chậm ≈ 65 lần</td></tr>
  <tr><td>BF16 chính xác hơn FP16</td><td>BF16 rộng hơn (không tràn) nhưng <b>kém mịn hơn</b></td></tr>
  <tr><td>OOM = hết chỗ</td><td>Có thể do phân mảnh: xem “reserved but unallocated”</td></tr>
</table>''',
      "Mỗi dòng ứng với một lab: 5, 2, 1, 3, 6.")

slide("check", "Tự kiểm tra", "3 câu hỏi — trả lời trong đầu rồi bấm để xem đáp án", '''
<div class="qa"><b>1.</b> Qwen2.5-1.5B ở FP32 có vừa GPU này không? <span class="hint">(bấm)</span>
  <div class="a">1 543 714 304 × 4 byte ≈ 5 888.8 MiB — đã vượt ~5 632 MiB tensor nhanh trước khi chạy prompt nào. WSL2: chậm; Linux: nhiều khả năng OOM (chưa đo).</div></div>
<div class="qa"><b>2.</b> Sau <code>del out</code>, nvidia-smi không giảm. Có rò rỉ không? <span class="hint">(bấm)</span>
  <div class="a">Thường không: vùng nhớ về cache của PyTorch (reserved). Kiểm tra memory_allocated; empty_cache() mới trả về driver.</div></div>
<div class="qa"><b>3.</b> Vì sao <code>logits_to_keep=1</code> cho 0.5B chạy được prompt dài hơn hẳn? <span class="hint">(bấm)</span>
  <div class="a">Bỏ 296.75 KiB/token logits: giới hạn theo bộ nhớ tăng từ ~15 382 lên ~99 859 token (bị chặn ở 32 768 bởi config).</div></div>''',
      "Làm đủ quiz.html để được chấm điểm và lưu kết quả lên trang chủ.")

slide("summary", "Tổng kết", "Chương 2 trong một hình",
      IMG("fig8_summary.svg", "tổng kết", 540),
      "Một request chiếm VRAM theo 6 phần; tổng so với VRAM nhanh. Vượt: Linux OOM, Windows/WSL2 tràn sang RAM và chậm hẳn. Cách giảm: dtype nhỏ hơn (Ch4), logits_to_keep, giới hạn context, prefill từng đoạn (Ch7), KV cache phân trang (Ch6, vLLM).")

slide("summary", "Tổng kết", "5 điều phải nhớ", '''
<div class="steps" style="gap:14px">
  <div class="step" style="font-size:21px"><span class="num">1</span><span><b>GPU đọc từ VRAM</b> (~284 GB/s); L2 chỉ 3 MiB. RAM qua PCIe ~4.4 GB/s.</span></div>
  <div class="step" style="font-size:21px"><span class="num">2</span><span><b>dtype = byte + khoảng + độ mịn.</b> BF16: 2 byte, khoảng như FP32, kém mịn; decode lợi vì đọc nửa số byte.</span></div>
  <div class="step" style="font-size:21px"><span class="num">3</span><span><b>VRAM = context + weights + KV + phần tạm + logits + cache.</b> Đỉnh lúc prefill, tăng theo prompt × batch.</span></div>
  <div class="step" style="font-size:21px"><span class="num">4</span><span><b>Đo bằng max_memory_allocated.</b> nvidia-smi gồm cả context và cache.</span></div>
  <div class="step" style="font-size:21px"><span class="num">5</span><span><b>Hết VRAM:</b> WSL2 tràn sang RAM chậm ≈ 65× (đo); Linux thường OOM. OOM có thể do phân mảnh.</span></div>
</div>''', "Nếu chỉ nhớ một câu: tính đỉnh lúc prefill, không chỉ weights — và trên laptop này, đo thời gian để biết đã tràn hay chưa.")

slide("checklist", "Tự đánh giá", "Bạn đã nắm Chương 2 chưa?", '''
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
    <a class="card" href="interactive/vram-planner.html" style="display:block;text-decoration:none;color:var(--ink)"><b>▶ Mô phỏng ngân sách VRAM</b></a></div>
</div>''', "Các ô tick được lưu trong trình duyệt (localStorage). Chương chỉ hoàn thành khi làm xong notebook, quiz ≥ 80% và 3 câu tự giải thích đạt.")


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
