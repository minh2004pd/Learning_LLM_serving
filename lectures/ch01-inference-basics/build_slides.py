"""Sinh slides.html cho Chương 1 — slidedoc (deck tự đọc) theo skill slide-visual-designer, mục "Slidedoc"
(khuôn: lectures/ch03-roofline-overhead/build_slides.py).

  uv run python lectures/ch01-inference-basics/build_slides.py

Mọi output trong slide được đọc thẳng từ lab/ch01_lab.ipynb (đã chạy) hoặc results/*.txt để luôn khớp số thật.
Số gõ tay trong lời giảng được kiểm bằng need(): nếu notebook/results đổi, build sẽ báo lỗi thay vì in số cũ.
"""
import html, json, pathlib, re

CH = pathlib.Path(__file__).resolve().parent
NB = json.load(open(CH / "lab/ch01_lab.ipynb"))
E = html.escape
R = lambda f: (CH / "results" / f).read_text()


def cell_out(marker):
    """stdout của code cell có chứa `marker` trong source."""
    for c in NB["cells"]:
        if c["cell_type"] == "code" and marker in "".join(c["source"]):
            return "".join("".join(o["text"]) for o in c["outputs"] if o.get("name") == "stdout").rstrip()
    raise KeyError(marker)


def need(text, *subs):
    """Số gõ tay trong slide phải có trong output thật."""
    for s in subs:
        assert s in text, f"không thấy {s!r} trong output — chạy lại lab/notebook rồi sửa slide"


def code(src):
    s = E(src)
    s = re.sub(r"(#[^\n]*)", r'<span class="c">\1</span>', s)
    return s


def T(term, tip):
    return f'<abbr class="t" title="{E(tip)}">{term}</abbr>'


S = []   # danh sách slide (html)

# Thuật ngữ -> giải thích ngắn (tooltip). Mỗi slide: lần xuất hiện ĐẦU TIÊN của mỗi thuật ngữ được gắn tooltip.
# Thứ tự quan trọng: cụm dài trước cụm ngắn (vd "LM head", "KV head", "query head" trước "head").
TERMS = {
 "Decoder-only": "kiến trúc Transformer chỉ gồm khối decoder, sinh chữ từ trái sang phải", "self-attention": "phép tính cho mỗi token lấy thông tin từ các token trước nó",
 "MLP": "mạng vài lớp tuyến tính, biến đổi riêng từng token", "embedding": "bảng tra: mỗi token id → một vector số", "logits": "điểm số thô cho từng token trong từ điển; cao → dễ được chọn",
 "LM head": "lớp cuối: biến vector thành logits có số chiều bằng từ điển", "softmax": "biến điểm số thành xác suất (dương, tổng = 1)", "kernel": "một hàm chạy trên GPU",
 "synchronize": "bắt CPU chờ GPU làm xong trước khi đọc đồng hồ", "warm-up": "chạy thử vài lần trước khi đo để bỏ chi phí khởi tạo", "median": "giá trị ở giữa khi xếp các lần đo; ít bị ảnh hưởng bởi lần đo bất thường",
 "prefill": "giai đoạn xử lý cả prompt trong 1 lần forward", "Prefill": "giai đoạn xử lý cả prompt trong 1 lần forward", "decode": "giai đoạn sinh từng token, mỗi lần forward 1 token", "Decode": "giai đoạn sinh từng token, mỗi lần forward 1 token",
 "KV cache": "vùng nhớ GPU giữ K,V của mọi token đã xử lý ở mọi layer", "TTFT": "Time To First Token: thời gian chờ chữ đầu tiên", "TPOT": "Time Per Output Token: khoảng cách giữa 2 token liên tiếp",
 "ITL": "Inter-Token Latency: thời gian giữa 2 token liên tiếp", "E2E": "end-to-end: tổng thời gian từ lúc gửi request tới token cuối",
 "forward": "một lần chạy dữ liệu qua toàn bộ model", "greedy": "luôn chọn token có xác suất cao nhất", "Greedy": "luôn chọn token có xác suất cao nhất", "temperature": "số T chia logits trước softmax; nhỏ → nhọn, lớn → phẳng",
 "sampling": "bốc ngẫu nhiên một token theo xác suất", "top-k": "chỉ giữ k token mạnh nhất rồi mới bốc", "top-p": "chỉ giữ nhóm token mạnh nhất có tổng xác suất ≥ p rồi mới bốc",
 "batching": "gộp nhiều request vào cùng một lần forward", "PagedAttention": "kỹ thuật của vLLM: chia KV cache thành block cố định, cấp phát theo nhu cầu", "projection": "phép nhân ma trận tạo q, k, v hoặc đổi chiều vector",
 "quantize": "lưu số bằng ít bit hơn (vd 16 → 8/4 bit) để giảm bộ nhớ", "activation": "kết quả trung gian của các lớp, chỉ giữ tạm khi chạy", "MHA": "multi-head attention: mỗi query head có K,V riêng",
 "MQA": "multi-query attention: mọi query head dùng chung 1 cặp K,V", "GQA": "grouped-query attention: mỗi nhóm query head dùng chung 1 cặp K,V", "CUDA Graphs": "ghi lại chuỗi kernel rồi phát lại bằng 1 lệnh, giảm chi phí launch",
 "torch.compile": "trình biên dịch của PyTorch: gộp nhiều phép thành ít kernel hơn", "prefix caching": "dùng lại K,V của phần đầu prompt giống nhau giữa các request", "Prefix cache": "dùng lại K,V của phần đầu prompt giống nhau giữa các request",
 "chunked prefill": "chia prompt dài thành nhiều đoạn để prefill dần", "speculative decoding": "model nhỏ đoán trước vài token, model lớn kiểm tra cùng lúc", "KV quantization": "lưu KV cache bằng ít bit hơn",
 "chat template": "định dạng hội thoại (vai trò, thẻ đặc biệt) mà model chat được huấn luyện", "Instruct": "model đã được tinh chỉnh để làm theo hướng dẫn / trò chuyện", "semantic cache": "trả lại câu trả lời cũ cho câu hỏi có nghĩa tương tự",
 "BF16": "kiểu số thực 16 bit (2 byte)", "VRAM": "bộ nhớ riêng của GPU (6 GB trên máy này)", "head_dim": "số chiều của vector q, k, v trong mỗi head (64 ở Qwen2.5-0.5B)",
 "autoregressive": "tự hồi quy: token mới dựa trên mọi token trước, kể cả token vừa sinh", "Autoregressive": "tự hồi quy: token mới dựa trên mọi token trước, kể cả token vừa sinh", "Tokenizer": "chương trình (CPU) cắt chữ thành token và đổi thành số", "tokenizer": "chương trình (CPU) cắt chữ thành token và đổi thành số",
 "token id": "số thứ tự của token trong từ điển", "teacher forcing": "khi training, đưa chuỗi đáp án thật vào mọi vị trí nên tính được cùng lúc",
 "RMSNorm": "chuẩn hóa độ lớn vector trước mỗi khối", "tie_word_embeddings": "dùng chung một ma trận cho embedding và LM head", "logits_to_keep": "chỉ tính logits cho k vị trí cuối",
 "RAG": "tìm tài liệu liên quan rồi đưa vào prompt", "EOS": "token đặc biệt báo hết câu; gặp EOS thì dừng sinh", "cos": "độ giống hướng của 2 vector: 1 = cùng hướng, 0 = không liên quan",
 "causal mask": "mặt nạ trong attention: token i chỉ nhìn được token 1…i", "launch": "CPU gửi lệnh chạy một kernel cho GPU", "băng thông": "số byte đọc được từ bộ nhớ mỗi giây (GB/s)",
 "memory-bound": "bị giới hạn bởi tốc độ đọc bộ nhớ", "compute-bound": "bị giới hạn bởi tốc độ tính", "nút cổ chai": "phần chậm nhất, quyết định tốc độ của cả hệ thống",
 "KiB": "1 KiB = 1 024 byte", "MiB": "1 MiB = 1 024 KiB", "GiB": "1 GiB = 2³⁰ byte ≈ 1.074 GB",
 "layer": "một tầng (block) của Transformer", "query head": "head có vector q riêng (câu hỏi riêng); Qwen2.5-0.5B có 14", "Query head": "head có vector q riêng (câu hỏi riêng); Qwen2.5-0.5B có 14",
 "KV head": "một cặp k, v dùng chung cho một nhóm query head; là thứ được lưu vào KV cache", "eager": "PyTorch chạy từng phép một, Python gửi từng kernel", "OOM": "out of memory: hết bộ nhớ",
 "SDPA": "scaled dot-product attention: hàm attention tối ưu sẵn của PyTorch", "hook": "hàm PyTorch tự gọi khi một lớp chạy xong, để xem đầu ra bên trong", "uptraining": "huấn luyện thêm checkpoint có sẵn sau khi đổi kiến trúc",
 "repeat_kv": "hàm Transformers cho mỗi KV head phục vụ n_rep query head", "n_rep": "số query head mà 1 KV head phục vụ (14 ÷ 2 = 7)",
 "RoPE": "Rotary Position Embedding: xoay q, k theo vị trí", "induction head": "head làm quy tắc [A][B] … [A] → [B]: gặp lại A thì nhìn token đã đứng sau A",
 "previous-token head": "head mà mỗi token chủ yếu nhìn token ngay trước", "heatmap": "bảng màu: mỗi ô một con số, càng sáng số càng lớn", "đối chứng": "phép thử giống hệt nhưng đổi đúng 1 thứ, để so sánh",
 "one-hot": "vector toàn 0, chỉ một số 1 ở vị trí token id", "residual": "đầu ra mỗi khối được CỘNG vào vector đang đi qua, không thay thế", "logit lens": "đưa vector giữa chừng qua norm cuối + LM head xem nó đang đoán gì",
 "checkpoint": "file trọng số đã huấn luyện của model", "attention sink": "nhiều head dồn trọng số vào token đầu tiên dù nó không quan trọng về nghĩa", "window attention": "chỉ giữ K,V của các token gần nhất trong KV cache",
 "StreamingLLM": "window attention + giữ K,V của vài token đầu (sink)", "Tắt head": "đặt đầu ra của head về 0 rồi đo lại — thí nghiệm nhân quả", "tắt head": "đặt đầu ra của head về 0 rồi đo lại — thí nghiệm nhân quả",
 "in-context learning": "model làm tốt hơn nhờ thông tin ngay trong prompt, không cần huấn luyện lại", "CUDA context": "bộ nhớ + trạng thái driver CUDA tạo cho mỗi tiến trình",
 "trọng số attention": "(điểm chú ý) softmax(q·k/√64): token đang xét chia 100% sự chú ý cho các token trước — khác weights của model",
 "tích vô hướng": "nhân từng cặp số của 2 vector rồi cộng lại", "argmax": "lấy vị trí có giá trị lớn nhất", "engine serving": "phần mềm chạy model để phục vụ nhiều người dùng, vd vLLM",
 "residual stream": "dòng vector đi xuyên qua các layer, mỗi layer cộng thêm vào", "context": "số token model đang giữ cho một hội thoại: prompt + câu trả lời đã sinh",
 "weights": "các số (tham số) model học được khi huấn luyện", "request": "một yêu cầu: prompt vào, câu trả lời ra", "batch": "số chuỗi/request xử lý cùng lúc",
 "hidden size": "số chiều vector của mỗi token bên trong model (896)", "backward": "chạy ngược để tính cách sửa weights (chỉ có khi training)",
 "head": "một bản attention chạy trên vector nhỏ (64 số); nhiều head chạy song song",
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
        part = re.sub(r"(?<=\d) (?=\d{3}(?!\d))", "\u00a0", part)                      # 8 192 không bị tách dòng
        part = re.sub(r"(?<=\d) (?=(ms|µs|s|GB/s|GB|GiB|MiB|KiB|byte|lần|token|phút)(?![\wÀ-ỹ]))", "\u00a0", part)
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


def IMGP(path, alt, h=420):
    return f'<div class="fig"><img src="{path}" alt="{E(alt)}" style="max-height:{h}px"></div>'


# ======================= Slidedoc (deck TỰ ĐỌC) — khuôn: skill slide-visual-designer, mục "Slidedoc" =======================
PARTS = ["Vấn đề", "Một lần forward", "Sinh tuần tự", "KV cache", "Head & GQA", "Head nhìn đâu", "Đo trên laptop", "Tổng kết"]


def sd(part, title, ev, ex="", lead="", take="", src="", notes="", cols=""):
    """Một slide tự đọc: tiêu đề-khẳng định + bằng chứng | giải thích + Nhớ."""
    crumb = f'<div class="crumb"><span>Chương 1 · <b>{PARTS[part - 1]}</b></span><span>Phần {part}/{len(PARTS)}</span></div>'
    body = (f'<div class="doc {cols}"><div class="ev">{ev}</div><div class="ex">{ex}</div></div>' if ex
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


def WIDE(fig, read, text, terms="", ratio=(2.3, 1)):
    """Hình rộng (≈3:1): hình + Cách đọc hình ở hàng trên, giải thích (và thuật ngữ) ở hàng dưới — để hình đủ to."""
    top = (f'<div class="doc" style="grid-template-columns:minmax(0,{ratio[0]}fr) minmax(0,{ratio[1]}fr);flex:none;gap:22px">'
           f'{fig}<div>{read}</div></div>')
    if terms:
        return top + f'<div class="doc even" style="flex:none;gap:22px;align-items:start"><div>{terms}</div><div class="ex">{text}</div></div>'
    return top + f'<div class="ex">{text}</div>'


def QA(q, a):
    return f'<div class="qa"><b>Câu hỏi.</b> {q} <span class="hint">(nghĩ xong rồi bấm)</span><div class="a">{a}</div></div>'


def CODE(lines, lbl):
    return f'<p class="lbl">{lbl}</p><pre>{code(chr(10).join(lines))}</pre>'


def OUT(text, lbl="Output thật", style=""):
    return f'<p class="lbl">{lbl}</p><pre class="out"{f" style={chr(34)}{style}{chr(34)}" if style else ""}>{E(text)}</pre>'


M_ = '<span class="tag m">đo trên laptop</span>'
S_ = '<span class="tag s">đã xác lập</span>'
E_ = '<span class="tag e">ước tính / suy luận</span>'
A_ = '<span class="tag e">minh họa ý niệm</span>'

# ---------------- output thật dùng trong deck ----------------
o1 = cell_out("tok, model = load()")
o2 = cell_out('text = "Hà Nội là thủ đô của"')
o3b = cell_out("En = F.normalize")
o4 = cell_out('print("logits:"')
o5 = cell_out("probs = torch.softmax(last, dim=-1)")
o6 = cell_out("for T in (0.5, 1.0, 1.5)")
o7 = cell_out("torch.multinomial")
o7b = cell_out("apply_chat_template")
o8 = cell_out("def generate_no_cache(")
o9 = cell_out("K layer 0:")
o9b = cell_out("model.model.layers[0].self_attn")
o10 = cell_out("for _ in range(3):\n        out = model(nxt, cache=cache")
o11 = cell_out("short_ids = ids")
o12 = cell_out("def bench(")
o14 = cell_out("def kv_measured")
o15 = cell_out("cpu, tail = [], []")
lab2, lab3, lab4, lab5, lab6, lab7, lab8 = (R(f) for f in ("lab2.txt", "lab3.txt", "lab4.txt", "lab5_overhead.txt", "lab6_logits.txt", "lab7_heads.txt", "lab8_embedding.txt"))

need(o1, "layers=24", "hidden=896", "heads=14", "kv_heads=2", "vocab=151936", "494 M")
need(o3b, "' Tuesday' 0.76", "' Wednesday' 0.71", "' six' 0.76", "' eight' 0.75", "True", "[1.0, 0.73, 0.46, 0.66, 0.79]")
need(o4, "(1, 7, 151936)")
need(o5, "logit= 12.38  p=0.562", "logit=  9.62  p=0.036")
need(o6, "' Việt'=0.984", "' Việt'=0.103")
need(o7b, "' gì' p=0.148", "(40 token)", "Hà Nội.")
need(o9, "(1, 2, 7, 64)")
need(o11, "1554 ms", "1459 ms", "1.1x", "3867 ms", "1715 ms", "2.3x")
need(o12, "50.6 ms", "314.2 ms", "45.7 ms/token", "49.1 ms/token")
need(o14, "12288 byte/token", "48.0 MiB")
need(lab2, "3822 ms", "4145 ms", "0.9x", "14426 ms", "4811 ms", "3.0x")
need(lab3, "57.4", "415.3", "70.72", "54.59")
need(lab4, "942 MiB", "1528", "384.0")
need(lab5, "45.6 ms", "44.8 ms", "0.80 ms", "169", "27.2 µs")
need(lab6, "1.30x", "1.22x", "247.6", "201.7", "1187")
need(lab7, "L8H7: 0.85", "0.10", "0.89  0.90  0.92", "L9H13: 0.95  0.98  0.97", "0.07", "2/4", "0.59", "0/84", "83/87", "70/87",
     "L8H8: nhìn token trước 0.22", "L8H9: nhìn token trước 0.02", "chênh lệch lớn nhất so với trọng số model trả ra: 0.0e+00")
need(lab8, "136,134,656", "27.6%", "id 59736 = 'irez'", "59734 = '.StartPosition'", "0.0046, 0.0074, 0.0131, 0.0142, 0.0146",
     "giống hệt one-hot × ma trận: True", "' Paris': 'Paris' 0.79, '巴黎' 0.65", "6:0.46", "23:0.79", "0:0.3", "23:84.9", "' Việt' 0.58", "id 128324")

samples = re.search(r"\[(.*)\]", o7.splitlines()[1]).group(1)
n_viet = samples.count("' Việt'")
m15 = re.search(r"tổng ([\d.]+) ms \| CPU chạy code \+ launch ([\d.]+) ms \| GPU chạy nốt ([\d.]+) ms", o15)
tot, cpu, gpu = map(float, m15.groups())
pct = round(cpu / tot * 100)
bound = 988065536 / 336e9 * 1000      # ms: byte weights BF16 ÷ băng thông 336 GB/s
w = lambda x: f"{x / tot * 100:.2f}%"

# ======================================== 0. Mở đầu ========================================
S.append('''<section class="slide title">
  <div class="kicker">LLM Inference &amp; Serving Engineering · Chương 1</div>
  <h1>Vì sao chatbot hiện chữ ra từng chút một?</h1>
  <p class="mute" style="font-size:23px;line-height:1.5;max-width:1020px">Chương này đi theo <b>một câu hỏi thật</b> gửi tới model Qwen2.5-0.5B trên laptop của bạn: chữ biến thành số ra sao, model tính gì ở mỗi bước, và <b>thời gian thật sự đi đâu</b>.</p>
  <p class="q">❓ Chữ đầu tiên hiện sau khoảng 0.05 giây. Vậy vì sao một câu trả lời dài khoảng 500 mảnh chữ lại mất 23–35 giây?</p>
  <p class="mute" style="font-size:16px;margin-top:26px">Deck này đọc một mình được: mọi ý cần hiểu đều nằm trên slide. Phím → sang slide, N mở ghi chú đào sâu (không bắt buộc). Rê chuột vào chữ có gạch chấm để xem lại nghĩa.</p>
  <aside class="notes">Câu hỏi mở đầu được trả lời dần: Phần 2–3 (mỗi lần chạy model chỉ ra 1 token), Phần 4 (KV cache), Phần 7 (thời gian mỗi bước nằm ở CPU). Số đo: lab 3, lab 5, notebook cell 12.</aside>
</section>''')

KWL = "Đọc lướt trước. Các phần sau dùng những từ này liên tục; từ mới khác sẽ được giải thích ngay trên slide nơi nó xuất hiện."
sd(1, "Trước khi vào bài (1/3): chữ được biến thành số như thế nào", '''<div class="kw">
  <div><b>token</b><p>Mảnh chữ nhỏ nhất model xử lý: một từ, một phần của từ, hoặc dấu câu.</p></div>
  <div><b>từ điển (vocab)</b><p>Danh sách <i>cố định</i> mọi token model biết. Qwen2.5 có <i>151 936</i> token; mỗi token có một số thứ tự (token id).</p></div>
  <div><b>vector</b><p>Một dãy số. Bên trong model, mỗi token được biểu diễn bằng một vector <i>896 số</i>.</p></div>
  <div><b>tensor · shape</b><p>Tensor = bảng số nhiều chiều. Shape <i>(1, 7, 896)</i> đọc là: 1 chuỗi, 7 token, mỗi token 896 số.</p></div>
  <div><b>request</b><p>Một yêu cầu gửi tới model: <i>prompt</i> (câu hỏi) đi vào, câu trả lời đi ra.</p></div>
  <div><b>batch</b><p>Số chuỗi (request) model xử lý cùng lúc. Chương này dùng batch = 1: số 1 đứng đầu shape.</p></div>
</div>''', lead=KWL, take="Model không đọc chữ: nó làm việc với tensor số, ví dụ (1, 7, 896).")

sd(1, "Trước khi vào bài (2/3): bên trong model có gì", '''<div class="kw">
  <div><b>weights (tham số)</b><p>Các số model học được khi huấn luyện. Qwen2.5-0.5B có <i>494 triệu</i> số. Khác “trọng số attention” ở Phần 4.</p></div>
  <div><b>layer</b><p>Một tầng của model. Qwen2.5-0.5B xếp chồng <i>24 layer</i> giống nhau; mỗi layer = attention + MLP.</p></div>
  <div><b>attention</b><p>Phần giúp mỗi token lấy thông tin từ các token đứng <i>trước</i> nó. Cách làm cụ thể: Phần 4.</p></div>
  <div><b>MLP</b><p>Vài phép nhân ma trận biến đổi <i>riêng</i> từng token: kéo 896 số lên 4 864 số rồi thu về 896.</p></div>
  <div><b>logits</b><p>Điểm số thô model cho <i>mọi</i> token trong từ điển. Điểm cao = dễ được chọn làm token tiếp theo.</p></div>
  <div><b>softmax</b><p>Hàm biến một danh sách điểm số thành <i>xác suất</i>: mọi số dương, cộng lại bằng 1.</p></div>
</div>''', lead=KWL, take="Mỗi layer = attention (lấy thông tin từ token khác) + MLP (biến đổi riêng từng token).",
   notes="MLP chiếm phần lớn số tham số của mỗi layer (glossary bài giảng). 4 864 = intermediate_size trong config. Ôn thêm attention: 3Blue1Brown 'Attention in transformers, step-by-step', Jay Alammar 'The Illustrated Transformer'.",
   src='Ôn thêm: <a href="https://www.youtube.com/watch?v=eMlx5fFNoYc">3Blue1Brown — Attention</a> · <a href="https://jalammar.github.io/illustrated-transformer/">Illustrated Transformer</a> · config Qwen2.5-0.5B, notebook cell 1')

sd(1, "Trước khi vào bài (3/3): model chạy trên máy như thế nào", '''<div class="kw">
  <div><b>training · inference</b><p>Training: chạy xuôi (forward) rồi chạy ngược (backward) để sửa weights. Inference: chỉ <i>dùng</i> model để trả lời.</p></div>
  <div><b>forward</b><p>Một lần chạy dữ liệu từ đầu vào, qua cả <i>24 layer</i>, ra logits.</p></div>
  <div><b>CPU · GPU</b><p>CPU chạy code Python và <i>ra lệnh</i>; GPU làm phần tính nặng (nhân ma trận) theo lệnh đó.</p></div>
  <div><b>VRAM</b><p>Bộ nhớ riêng của GPU (laptop của bạn: <i>6 GB</i>). Weights và mọi thứ GPU tính nằm ở đây.</p></div>
  <div><b>kernel</b><p>Một lệnh tính chạy trên GPU. CPU gửi kernel rồi chạy tiếp ngay, <i>không chờ</i> GPU xong (bất đồng bộ).</p></div>
  <div><b>ms · µs</b><p>1 ms (mili giây) = 1/1 000 giây. 1 µs (micro giây) = 1/1 000 ms.</p></div>
</div>''', lead=KWL, take="CPU ra lệnh, GPU tính. Hai bên chạy song song, không chờ nhau — điều này quan trọng ở Phần 7.",
   src='<a href="https://docs.pytorch.org/docs/stable/notes/cuda.html#asynchronous-execution">PyTorch: asynchronous execution</a>')

sd(1, "Học xong chương này, bạn tự làm được 5 việc cụ thể", CALC([
    "<b>Kể lại đường đi của một request</b>: chữ → token id → vector → 24 layer → logits → token mới, kèm shape tensor ở mỗi bước.",
    "<b>Giải thích vì sao inference phải sinh từng token một</b>, và khác training ở đâu.",
    "<b>Phân biệt prefill và decode</b>: cái nào chạy song song, cái nào quyết định thời gian chờ chữ đầu, cái nào quyết định tốc độ sinh.",
    "<b>Giải thích KV cache</b>: lưu gì, vì sao không lưu q, đổi lại cái gì — và tự tính dung lượng của nó từ config.json.",
    "<b>Tự viết vòng lặp sinh token</b> và đo thời gian trên GPU cho đúng."]),
   lead="Các tên prefill, decode, KV cache, q sẽ được giải thích ở Phần 3–4. Mỗi việc ứng với một nhóm cell trong notebook lab/ch01_lab.ipynb.",
   take="Cuối chương có checklist đúng 5 việc này để bạn tự đánh giá.")

# ======================================== 1. Vấn đề ========================================
part(1, "Chữ đầu tiên đến sau 0.05 giây. Vì sao cả câu trả lời lại mất hàng chục giây?")

sd(1, "Trên laptop này, chữ đầu hiện sau ~0.05 s, nhưng 500 token cần 23–35 s", WIDE(
    IMG("fig0_streaming.svg", "token hiện ra theo thời gian", 290),
    READ("Trục ngang là thời gian, tính từ lúc gửi câu hỏi (0 s). Khoảng cách không theo tỉ lệ.",
         "Mỗi ô xanh là một token model trả về: “ Việt”, “ Nam”, “,” … (output thật).",
         "Mốc ≈ 0.05 s: token đầu tiên. Sau đó mỗi token cách nhau 46–71 ms."),
    f'''<p>{M_}Model Qwen2.5-0.5B, 1 request. Số 0.05 s đo với prompt 16 token (lab 3, cell 12); hình vẽ prompt “Hà Nội là thủ đô của” để minh họa. Mỗi token sau phải chờ thêm 46–71 ms, nên 500 token mất <b>≈ 23–35 s</b> (phép tính ở Phần 3). Phần chậm là <b>sinh từng token một</b>.</p>'''),
   take="Thời gian chờ chữ đầu và tốc độ sinh các chữ sau là hai con số khác nhau. Chương này giải thích cả hai.",
   src="Số đo: lab/03_prefill_vs_decode.py · lab/05_overhead_probe.py · notebook cell 12",
   notes="Chữ đầu ≈ 51–57 ms = prefill prompt 16 token ngẫu nhiên (lab 3: 57.4 ms; notebook cell 12: 50.6 ms). Khoảng giữa 2 token 46–71 ms (cell 12: 45.7–49.1 ms; lab 5: 45.6 ms; lab 3: 54.6–70.7 ms) — dao động giữa các lần chạy là bình thường trên laptop.")

sd(1, "Training có sẵn đáp án; inference phải tự sinh từng token", '''<table class="text">
  <tr><th style="width:26%"></th><th>Training</th><th>Inference</th></tr>
  <tr><td>Đầu vào</td><td>Cả câu đáp án có sẵn</td><td>Chỉ có prompt</td></tr>
  <tr><td>Tính toán</td><td>Forward + backward + sửa weights</td><td>Chỉ forward</td></tr>
  <tr><td>Song song theo token</td><td class="good">Toàn bộ chuỗi cùng lúc</td><td>Prompt: có · Câu trả lời: <b class="red">không, từng token</b></td></tr></table>''',
   NEW(("teacher forcing", "khi training, đưa chuỗi đáp án thật làm đầu vào ở mọi vị trí, nên mọi vị trí được tính cùng lúc.")) + '''
<p>Training: model nhận cả câu “Thủ đô của Việt Nam là Hà Nội” và đoán token tiếp theo ở mọi vị trí <b>cùng lúc</b>.</p>
<p>Inference: model chỉ có “Hà Nội là thủ đô của”. Nó đoán “ Việt”, rồi lấy “ Việt” làm đầu vào để đoán “ Nam”, cứ thế.</p>''',
   take="Hầu hết kỹ thuật tối ưu trong khóa học tồn tại để xử lý hệ quả của việc sinh từng token một.",
   notes="Bài giảng mục 3.1 có bảng đầy đủ hơn: bộ nhớ chính khi training gồm weights + gradient + optimizer state; khi inference gồm weights + KV cache (Phần 4) + kết quả trung gian tạm thời.")

sd(1, "Đoán trước: để viết 500 token, model phải chạy bao nhiêu lần?", '''<div class="grid3">
  <div class="card"><h4>A. 1 lần</h4><p>Model viết cả câu trả lời trong một lần chạy.</p></div>
  <div class="card"><h4>B. Khoảng 500 lần</h4><p>Mỗi lần chạy chỉ ra 1 token mới.</p></div>
  <div class="card"><h4>C. Khoảng 5 lần</h4><p>Mỗi lần chạy ra một đoạn khoảng 100 token.</p></div></div>''' +
   '<div style="margin-top:16px">' + QA("Đáp án nào đúng? Vì sao?", "<b>B.</b> Mỗi lần forward chỉ cho ra xác suất của <b>1 token tiếp theo</b>. Câu trả lời 500 token ≈ 500 lần forward. Phần 2 cho thấy một lần forward làm gì, Phần 3 cho thấy vì sao không gộp được.") + '</div>' +
   '<div class="ex" style="margin-top:6px"><p>Nếu bạn chọn A, đó là hiểu sai rất hay gặp — chương này sẽ sửa nó bằng output thật của notebook.</p></div>',
   lead="Chọn một đáp án trước khi bấm vào ô câu hỏi. Đoán trước rồi mới xem đáp án giúp bạn phát hiện chỗ mình đang hiểu sai, và nhớ lâu hơn là chỉ đọc lại.",
   take="Số lần chạy model ≈ số token output. Vì vậy tốc độ mỗi lần chạy quyết định tốc độ sinh chữ.")

# ======================================== 2. Một lần forward ========================================
part(2, "Một lần chạy model nhận vào cái gì, và trả ra cái gì?")

sd(2, "Một lần forward chỉ cho ra xác suất của 1 token tiếp theo", WIDE(
    IMG("fig1_pipeline.svg", "pipeline một lần forward", 270),
    READ("Chữ → Tokenizer (CPU, cắt chữ thành token id) → shape (1, n), n = số token.",
         "Embedding (bảng tra id → vector) → (1, n, 896). 896 gọi là hidden size.",
         "Khối cam = 1 layer, lặp 24 lần; shape giữ nguyên (1, n, 896).",
         "LM head → logits (1, n, 151 936) → Sampling (chọn 1 token) dùng hàng cuối."),
    f'''<p>Mặc định model tính logits cho <b>cả n hàng</b>, vì training cần mọi vị trí (mỗi vị trí đoán token kế). Khi sinh chữ chỉ <b>hàng cuối</b> được dùng; tính thừa các hàng kia tốn bao nhiêu: hai slide sau.</p>''',
    NEW(("LM head", "lớp cuối: biến vector 896 số thành logits cho cả 151 936 token."),
        ("EOS", "token đặc biệt báo hết câu; gặp EOS thì dừng sinh.")), ratio=(2, 1.15)),
   take="Hiểu sai hay gặp: “model sinh cả câu trả lời”. Thật ra mỗi lần forward chỉ ra 1 token.",
   src='Config: <a href="https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/blob/main/config.json">Qwen2.5-0.5B-Instruct</a> (hidden 896, 24 layer, vocab 151 936) · notebook cell 1, 4',
   notes="Mũi tên quay lại trong hình: token mới được nối vào chuỗi, lặp tới khi gặp EOS hoặc đủ số token tối đa. Tokenizer chạy trên CPU; embedding, 24 layer, LM head (và thường cả sampling) chạy trên GPU. Notebook cell 4: logits (1, 7, 151936).")

sd(2, "“Hà Nội là thủ đô của” có 5 từ, nhưng thành 7 token", CODE(['text = "Hà Nội là thủ đô của"',
    'ids = tok(text, return_tensors="pt").input_ids.to(DEVICE)',
    'print("ids   :", ids[0].tolist())',
    'print("mảnh  :", [tok.decode([i]) for i in ids[0]])',
    'print("shape :", tuple(ids.shape), "= (batch, số token)")'], "Code chính · notebook cell 2") + OUT(o2),
   NEW(("tokenizer", "chương trình chạy trên CPU: cắt chữ thành token và đổi mỗi token thành <i>token id</i> (số thứ tự trong từ điển).")) + f'''
<p>{M_}“Hà” bị cắt thành “H” + “à”. Dấu cách đứng trước từ được gộp vào token (“ Nội”).</p>
<p>Tiếng Việt thường tốn nhiều token hơn tiếng Anh cùng ý. Nhiều token hơn nghĩa là model phải xử lý nhiều hơn cho cùng một câu.</p>''',
   take="Model không thấy chữ, chỉ thấy dãy số: shape (1, 7) = 1 chuỗi, 7 token.",
   src="Notebook: lab/ch01_lab.ipynb, cell 2 · lab/01_anatomy.py",
   notes="Bài tập: đổi sang câu tiếng Anh cùng nghĩa và đếm lại số token.")

sd(2, "Token id chỉ là số thứ tự, nên model tra bảng để lấy một vector 896 số", CALC([
    "Tokenizer cho “ của” id <b>59735</b>. Id kề bên: 59736 = “irez”, 59734 = “.StartPosition” → số gần nhau, nghĩa <b>không liên quan</b>.",
    "Model giữ một bảng <b>151 936 hàng × 896 số</b>: mỗi token một hàng, các số được học trong lúc huấn luyện.",
    "Lấy hàng 59735: 0.0046, 0.0074, 0.0131, 0.0142, 0.0146, … (896 số)."],
    "Vector của “ của”: đây mới là đầu vào thật của các layer."),
   NEW(("embedding", "bảng tra: hàng thứ i là vector của token i."),
       ("one-hot", "vector toàn số 0, chỉ có số 1 ở vị trí token id.")) + f'''
<p>{M_}Tra bảng cho kết quả giống hệt nhân one-hot với cả bảng (lab kiểm tra: True), chỉ nhanh hơn vì không phải nhân 151 935 số 0.</p>
<p>{A_}Giống số báo danh: thí sinh 59735 và 59736 ngồi cạnh nhau không có nghĩa là hai người giống nhau.</p>''',
   take="Model không tính trên số thứ tự; nó tính trên vector lấy ra từ bảng embedding.",
   src="Số đo: lab/08_embedding.py mục 1–2 · notebook cell 3",
   notes="Notebook cell 3: bảng embedding (151936, 896) = (vocab, hidden); embedding của prompt (1, 7, 896) = (batch, số token, hidden).")

sd(2, "Bảng embedding tự học được nghĩa: “ Monday” nằm gần “ Tuesday”", '''<p class="lbl">3 hàng gần nhất trong bảng (đo bằng cos)</p><table>
  <tr><th>token</th><th>gần nhất</th></tr>
  <tr><td>Monday</td><td>Tuesday 0.76 · Monday 0.74 · Wednesday 0.71</td></tr>
  <tr><td>Paris</td><td>Paris 0.79 · 巴黎 0.65 · paris 0.53</td></tr>
  <tr><td>seven</td><td>six 0.76 · eight 0.75 · Seven 0.74</td></tr></table>
<div class="card" style="margin-top:12px"><p><b>Bảng nằm ở đâu?</b> Trong checkpoint, lớp <code>embed_tokens</code>: (151 936, 896) = 136 134 656 tham số ≈ <b>27.6%</b> của 494 032 768 tham số.</p></div>''',
   NEW(("cos", "độ giống hướng của 2 vector: 1 = cùng hướng, 0 = không liên quan."),
       ("checkpoint", "file chứa weights đã huấn luyện của model.")) + f'''
<p>{E_}Không ai dạy model “thứ Hai giống thứ Ba”. Giải thích phổ biến, lab không kiểm tra: các từ này hay đứng trong ngữ cảnh giống nhau.</p>
<p>Bảng phải đi đúng cặp với tokenizer của model. Nó không phải các “embedding model” riêng dùng để tìm kiếm văn bản.</p>''',
   take="Embedding là một phần của model (27.6% tham số ở Qwen2.5-0.5B), không phải một công cụ riêng.",
   src="Số đo: lab/08_embedding.py mục 1, 3 · notebook cell 3b",
   notes="Dùng tokenizer khác thì id trỏ sai hàng. Embedding model dùng trong RAG (sentence-transformers…) là một model riêng, trùng tên nhưng khác việc. Tỉ lệ lớn (27.6%) là vì từ điển rất lớn: 151 936 token.")

sd(2, "Mỗi layer cộng thêm vào vector, không thay thế nó", WIDE(
    '<div class="fig"><img src="assets/dark/fig11a_slide_flow.svg" alt="embedding qua residual stream tới LM head" style="max-height:225px"></div>',
    READ("Trái: id 59735 → hàng trong bảng (x₀). Đường kẻ xanh = vector đi xuyên 24 layer.",
         "Khung “× 24 layer”: mũi tên lên = đọc vector, mũi tên xuống = cộng kết quả vào.",
         "Phải: RMSNorm cuối → LM head → khung cam argmax (lấy id điểm cao nhất) = 128324."),
    f'''<p>{S_}Mỗi layer làm 2 phép cộng: <code>h = h + attention(norm(h))</code>, rồi <code>h = h + MLP(norm(h))</code>. Dòng vector đi xuyên các layer gọi là <i>residual stream</i>.</p>''',
    NEW(("residual", "đầu ra của attention và MLP được CỘNG vào vector đang đi qua, không thay thế nó."),
        ("RMSNorm", "phép chuẩn hóa độ lớn của vector (norm trong công thức), đặt trước mỗi khối."))),
   take="Vector đi xuyên 24 layer như một dòng chảy; mỗi layer chỉ cộng thêm vào dòng đó.",
   src='Lab 8 mục 1, 2, 7 · <a href="https://arxiv.org/abs/1512.03385">He et al. 2015 (residual)</a> · <a href="https://arxiv.org/abs/1706.03762">Vaswani et al. 2017, mục 3.1</a>',
   notes="Qwen đặt norm trước mỗi khối (pre-norm; modeling_qwen2.py dòng 274–289). Transformer gốc đặt norm sau phép cộng (post-norm); Xiong et al. 2020 phân tích khác biệt. Vị trí của token được thêm sau, bên trong attention, bằng RoPE (Phần 6).")

sd(2, "Qua các layer, cùng chữ “ bank” ở 2 câu khác nhau dần, rồi giống lại một phần", WIDE(
    '<div class="fig"><img src="assets/dark/fig11b_slide_data.svg" alt="số đo lab 8 qua các layer" style="max-height:265px"></div>',
    READ("① Trục ngang: số layer đã qua (0 = embedding). Trục dọc: cos giữa 2 vector “ bank”. Nhìn điểm đáy.",
         "② Trục dọc: độ dài vector của “ của” (không đơn vị). Nhìn đoạn tăng vọt cuối.",
         "③ Cột phải: đọc thử vector giữa chừng ra token — slide sau."),
    f'''<p>{M_}① “ bank” trong “river bank” và “money in the bank”: cos 1.00 ở embedding → thấp nhất 0.46 ở layer 6 → 0.79 sau 23 layer. Vector đã mang thông tin từ token khác. ② Độ dài 0.3 → 84.9: phần cộng thêm lấn át phần ban đầu. Hình dừng ở 23 vì vector sau layer 24 model trả ra đã qua RMSNorm cuối, không so cùng thang.</p>'''),
   take="Ngữ cảnh làm cùng một token khác đi; vector cuối gần như là “thứ mới” do các layer tạo ra.",
   src="Số đo: lab/08_embedding.py mục 4–5 · notebook cell 3b",
   notes="Cùng vị trí thứ 6 trong hai câu. Có phân biệt 'bờ sông' với 'ngân hàng' hay không thì lab CHƯA kiểm tra; một phần khác biệt có thể chỉ do token ngay trước khác nhau ('river' vs 'the'). Vì sao về cuối lại giống nhau hơn: chưa kiểm chứng (bài giảng nêu 2 khả năng). Độ giống với embedding ban đầu chỉ còn −0.01 đến 0.14.")

sd(2, "Về lại id: LM head chấm điểm vector cuối với từng hàng của bảng embedding", CALC([
    "Vector cuối (896 số) → RMSNorm cuối.",
    "LM head có ma trận shape (151 936, 896) — ở Qwen2.5-0.5B <b>chính là</b> bảng embedding (lab: cùng một tensor). Vector được nhân với ma trận đó “lật ngang” (896 × 151 936) → 151 936 logits.",
    "Logit của token i = tích vô hướng của vector cuối với hàng i."],
    "argmax = id 128324 = “ Việt” → tokenizer đổi id thành chữ."),
   NEW(("tích vô hướng", "nhân từng cặp số của 2 vector rồi cộng lại: a₁b₁ + a₂b₂ + … + a₈₉₆b₈₉₆."),
       ("tie_word_embeddings", "cấu hình dùng chung một ma trận cho embedding và LM head.")) + f'''
<p>{S_}Dùng chung giảm số tham số và còn giúp model dự đoán tốt hơn (Press &amp; Wolf 2017). Token có hàng “giống” vector cuối nhất được điểm cao nhất.</p>''',
   take="Embedding đi từ id sang vector; LM head đi ngược lại, từ vector về điểm cho mọi id.",
   src='Lab 8 mục 1, 7 · <a href="https://arxiv.org/abs/1608.05859">Press &amp; Wolf 2017</a>',
   notes="Lab 8: lm_head = Linear(in_features=896, out_features=151936); weight của Linear có shape (out, in) = (151936, 896), trùng shape bảng embedding. Nhiều model dùng 2 ma trận riêng; xem tie_word_embeddings trong config.json. Vì là tích vô hướng, độ dài của hàng cũng ảnh hưởng tới điểm. Lab tự tính logits theo cách này và khớp với model (True).")

sd(2, "Cùng một bảng, hai chi phí rất khác: tra 1 hàng thì rẻ, chấm điểm cả 151 936 hàng thì đắt", '''<div class="big2">
  <div class="bignum"><small>Embedding: tra 1 hàng</small><b>896 số</b><span>đọc cho mỗi token</span></div>
  <div class="bignum"><small>LM head: nhân với cả bảng</small><b class="blue">136 triệu số</b><span>ra 151 936 logits cho mỗi vị trí</span></div></div>''',
   NEW(("engine serving", "phần mềm chạy model để phục vụ nhiều người dùng, ví dụ vLLM."),
       ("logits_to_keep", "tham số Transformers: chỉ tính logits cho k vị trí cuối.")) + f'''
<p>{M_}Khi xử lý cả prompt, model mặc định tính logits cho mọi vị trí rồi bỏ hết trừ hàng cuối. Lab 6: cách đó chậm thêm 1.22–1.30×, và ở prompt 4 096 token tạo thêm 1 187 MiB logits để bỏ đi.</p>
<p>Vì vậy engine serving chỉ tính hàng cuối (<code>logits_to_keep=1</code>).</p>''',
   take="Tra bảng gần như miễn phí; LM head là một trong những phép nhân lớn nhất mỗi bước.",
   src="Lab 8 mục 1 (136 134 656 tham số) · lab/06_logits_to_keep.py · results/lab6_logits.txt",
   notes="1 187 MiB = 4096 × 151 936 × 2 byte (BF16). MiB (≈ triệu byte) được định nghĩa ở Phần 5. Lab 6 so hai cách trong cùng một lần chạy, median 5 lần.")

sd(2, "Đọc thử giữa chừng: chỉ sau layer cuối, vector mới “đoán” ra “ Việt”", CALC([
    f"{M_}Sau 0 layer: “ của” 1.00 — vì LM head dùng chung bảng embedding, hàng của chính token đó điểm cao nhất.",
    "Sau 4 / 8 / 12 layer: “és” 0.25 · “*/,” 0.05 · “ومة” 0.02 — vô nghĩa.",
    "Sau 20 / 23 layer: “,www” 0.21 · “ bigot” 0.04 — vẫn vô nghĩa."],
    "Sau layer 24 (đã qua RMSNorm cuối): “ Việt” 0.58."),
   NEW(("logit lens", "đưa vector giữa chừng qua RMSNorm cuối + LM head để xem nó “đang đoán” token gì.")) + f'''
<p>{M_}Với prompt này, ở các layer đã thử, đáp án không hiện dần qua từng layer.</p>
<p>“ Việt” 0.58 ở đây, 0.562 ở notebook cell 5: cùng prompt, nhưng lab 8 dùng số thực 32 bit, notebook dùng 16 bit. Lý do khả dĩ, chưa kiểm chứng riêng.</p>''',
   take="Logit lens là một cách “nhìn trộm” dễ vỡ; đừng kết luận nhiều từ nó (Belrose et al. 2023).",
   src='Số đo: lab/08_embedding.py mục 6 · results/lab8_embedding.txt · <a href="https://arxiv.org/abs/2303.08112">Belrose et al. 2023</a>',
   notes="Logit lens do nostalgebraist 2020 đặt tên (bài blog). Trên GPT-2 dự đoán hội tụ dần; ở prompt này thì không. Belrose et al. 2023 nhận xét logit lens thường dễ vỡ và đề xuất tuned lens.")

sd(2, f"Sau “Hà Nội là thủ đô của”, model cho “ Việt” xác suất 0.562", OUT(o5, "Top-5 token · notebook cell 5") + OUT(o7, "Greedy và 10 lần sampling · notebook cell 7"),
   NEW(("greedy", "luôn chọn token có xác suất cao nhất."),
       ("sampling", "bốc ngẫu nhiên một token theo xác suất của nó.")) + f'''
<p>{M_}Logit 12.38 của “ Việt” cao hơn hẳn 9.62 của “ đất”, nên sau softmax “ Việt” chiếm 0.562, còn “ đất” chỉ 0.036.</p>
<p>Greedy luôn ra “ Việt”. Sampling 10 lần (T=1: chưa chỉnh temperature — slide sau) ra “ Việt” {n_viet} lần, còn lại là token khác.</p>''',
   take="Chênh vài điểm logit đã thành chênh nhiều lần về xác suất, vì softmax dùng hàm mũ.",
   src="Notebook cell 5 và cell 7 · lab/01_anatomy.py",
   notes="Muốn kết quả lặp lại được để test thì dùng greedy hoặc cố định seed (cell 7 dùng torch.manual_seed(0)). Sampling rẻ so với forward.")

sd(2, "Cùng logits, chỉ đổi temperature: xác suất “ Việt” đi từ 0.984 xuống 0.103", WIDE(
    IMG("fig5_temperature.svg", "temperature", 265),
    READ("3 nhóm cột: T = 0.5, 1.0, 1.5.",
         "Mỗi cột là 1 trong 5 token mạnh nhất; chiều cao = xác suất.",
         "Nhìn cột đầu (“ Việt”) của từng nhóm."),
    f'''<p>{S_}Công thức: <code>p<sub>i</sub> = exp(z<sub>i</sub>/T) / Σ<sub>j</sub> exp(z<sub>j</sub>/T)</code>, với z = logits. T = 1 là softmax thường. T nhỏ → phân phối nhọn, gần greedy. T lớn → phẳng hơn: đa dạng hơn nhưng dễ lạc đề.</p>''',
    NEW(("temperature", "số T chia logits trước softmax."),
        ("top-k / top-p", "chỉ giữ k token mạnh nhất, hoặc nhóm mạnh nhất có tổng xác suất ≥ p, rồi mới bốc."))),
   take="Temperature không đổi logits; nó chỉ đổi cách biến logits thành xác suất.",
   src="Số trong hình: notebook cell 6 (T = 0.5 / 1.0 / 1.5 → 0.984 / 0.562 / 0.103)",
   notes="Về hệ thống: sampling rẻ so với forward. Structured output (JSON schema) được làm bằng cách chặn token không hợp lệ ở bước này — Chương 10.")

sd(2, "Tự kiểm tra: đọc được shape của logits là hiểu một lần forward", QA(
    "Logits của prompt 7 token có shape (1, 7, 151 936). Ba số này là gì? Hàng nào dùng để chọn token tiếp theo?",
    "1 = một chuỗi (batch), 7 = số token prompt, 151 936 = số token trong từ điển. Chỉ <b>hàng thứ 7</b> (vị trí cuối) dùng để chọn token tiếp theo.") +
   QA("Vì sao không đưa thẳng token id 59735 vào các layer?",
      "Id chỉ là số thứ tự, không mang nghĩa (59736 là “irez”). Model tra bảng embedding để lấy vector 896 số đã học.") +
   QA("Đổi T từ 1.0 xuống 0.5, xác suất của “ Việt” tăng hay giảm? Logits có đổi không?",
      "Tăng: 0.562 → 0.984 (notebook cell 6). Logits giữ nguyên; chỉ cách biến logits thành xác suất thay đổi."),
   lead="Trả lời trong đầu trước, rồi bấm vào từng câu để xem đáp án. Sai câu nào thì quay lại slide tương ứng của Phần 2.",
   take="Một lần forward: chữ → id → vector → 24 layer → logits (1 hàng dùng) → 1 token.")

# ======================================== 3. Sinh tuần tự ========================================
part(3, "Nếu mỗi lần chỉ ra 1 token, sao không chạy 500 lần cùng lúc?")

chain = o8.splitlines()
sd(3, "Token mới cần token vừa sinh trước nó, nên các bước phải nối tiếp", '<p class="lbl">Output thật · notebook cell 8 (chưa dùng cache)</p>' +
   CALC([E(l) for l in chain]) +
   '<div class="formula" style="margin-top:12px">P(y₁…y<sub>N</sub> | x) = Π<sub>t=1…N</sub> P(y<sub>t</sub> | x, y₁…y<sub>t−1</sub>)</div>',
   NEW(("autoregressive", "tự hồi quy: mỗi token mới dựa trên mọi token trước, kể cả token model vừa sinh.")) + f'''
<p>{M_}Cell 8 chưa dùng bộ nhớ tạm (Phần 4), nên mỗi bước đưa lại cả chuỗi: (1, 7) → (1, 8) → (1, 9) → (1, 10).</p>
<p>Công thức: x = prompt, y<sub>t</sub> = token thứ t, N = số token output, Π = nhân lần lượt. Muốn có token t phải biết token 1…t−1.</p>
<p>{A_}Giống viết truyện nối chữ: bạn chỉ viết được chữ của mình sau khi đọc chữ người trước.</p>''',
   take="GPU vẫn tính song song bên trong mỗi bước (896 số của vector, nhiều request); chỉ các bước là nối tiếp.",
   src="Notebook cell 8 · công thức: chuỗi xác suất có điều kiện (bài giảng mục 3.3)")

sd(3, "Prefill xử lý cả prompt trong 1 lần; decode sinh từng token một", WIDE(
    IMG("fig2_prefill_decode.svg", "prefill decode", 280),
    READ("Khung xanh (trái) = prefill: 7 token prompt vào cùng 1 lần forward.",
         "Khung cam (phải) = decode: mỗi bước 1 token mới (“ Việt” → “ Nam” → “,” → “ có”).",
         "Trục dưới là thời gian; độ rộng các khung <b>không theo tỉ lệ</b> thời gian."),
    f'''<p>Prefill chạy song song được vì <b>mọi token prompt đã biết từ đầu</b>; decode thì token sau phải chờ token trước. Prefill trả về token đầu “ Việt” và lưu kết quả trung gian cho các bước sau (Phần 4). Câu trả lời N token = 1 prefill + (N − 1) bước decode, mỗi bước input (1, 1).</p>''',
    NEW(("prefill", "giai đoạn đầu: xử lý toàn bộ prompt trong một lần forward."),
        ("decode", "giai đoạn sau: mỗi lần forward chỉ xử lý 1 token mới."))),
   take="Prefill song song theo token; decode tuần tự. Hai giai đoạn có chi phí rất khác nhau.",
   src="Token thật: notebook cell 9–10 · bài giảng mục 3.4",
   notes="Hình vẽ request thật: prompt 7 token, greedy, Qwen2.5-0.5B. Tokenizer Qwen2.5 cắt 'Hà' thành 'H' + 'à'.")

sd(3, "Prefill quyết định thời gian chờ chữ đầu; decode quyết định tốc độ sinh", '''<div class="big2">
  <div class="bignum"><small>TTFT · prefill prompt 16 token</small><b>51–57 ms</b><span>cell 12: 50.6 · lab 3: 57.4</span></div>
  <div class="bignum"><small>TPOT · mỗi bước decode</small><b class="blue">46–71 ms</b><span>cell 12: 45.7–49.1 · lab 5: 45.6 · lab 3: 54.6–70.7</span></div></div>''' +
   CALC(["Tổng ≈ TTFT + TPOT × (n − 1), n = số token output.",
         "n = 500: 50.6 + 45.7 × 499 ≈ 22.9 s; 57.4 + 70.7 × 499 ≈ 35.3 s."], "≈ 23–35 s, gần như toàn bộ là decode."),
   NEW(("TTFT", "Time To First Token: từ lúc gửi request tới khi nhận token đầu ≈ chờ hàng đợi + prefill."),
       ("TPOT / ITL", "Time Per Output Token / Inter-Token Latency: thời gian giữa 2 token liên tiếp khi decode.")) + f'''
<p>{M_}Vì sao TPOT dao động: mỗi lần chạy khác nhau — xung nhịp GPU, CPU đổi theo nhiệt độ, chế độ nguồn (lab 6). Vì thế chỉ kết luận khi chênh lớn.</p>''',
   take="Hai con số người dùng cảm nhận: chờ bao lâu mới thấy chữ (TTFT), chữ chạy ra nhanh hay chậm (TPOT).",
   src='Định nghĩa: <a href="https://docs.nvidia.com/nim/benchmarking/llm/metrics">NVIDIA NIM — LLM benchmarking metrics</a> · số đo: notebook cell 12, lab 3, lab 5',
   notes="Lấy cặp nhanh nhất (cell 12: 50.6 ms + 45.7 ms) và cặp chậm nhất (lab 3: 57.4 ms + 70.7 ms). Công thức giả sử khoảng cách giữa các token đều nhau. Mỗi công cụ benchmark định nghĩa TPOT/ITL hơi khác (NIM coi ITL = TPOT). Về nguyên lý (Pope et al. 2022): prefill thường bận tính; decode batch nhỏ bận đọc weights. Phần 7 cho thấy trên laptop này còn một yếu tố khác lớn hơn.")

sd(3, "Tự kiểm tra: một câu trả lời 500 token đi qua những giai đoạn nào?", QA(
    "Câu trả lời 500 token cần mấy lần prefill, mấy bước decode?",
    "1 lần prefill (cả prompt, ra token thứ 1) + <b>499</b> bước decode (mỗi bước 1 token).") +
   QA("Prompt dài gấp đôi, output giữ nguyên. TTFT hay TPOT tăng rõ hơn?",
      "TTFT, vì prefill phải xử lý gấp đôi số token. TPOT gần như không đổi — Phần 7 đo điều này.") +
   QA("Vì sao không tính token thứ 2 và token thứ 3 cùng lúc được?",
      "Token thứ 3 cần biết token thứ 2 là gì, mà token thứ 2 chỉ có sau khi bước trước chọn xong (autoregressive)."),
   lead="Nghĩ ra câu trả lời rồi mới bấm. Nếu câu 1 bạn trả lời “500 bước decode”: token đầu tiên đến từ prefill.",
   take="Prefill: 1 lần cho cả prompt. Decode: 1 lần cho mỗi token sau token đầu.")

# ======================================== 4. KV cache ========================================
part(4, "Mỗi bước decode có phải tính lại cả chuỗi từ đầu không?")

sd(4, "Không có cache, mỗi bước phải chạy lại toàn bộ chuỗi qua model", WIDE(
    IMG("fig4_cache_work.svg", "không cache vs có cache", 290),
    READ("Mỗi hàng = 1 lần forward; mỗi ô = 1 token phải chạy qua model.",
         "Trái (đỏ): không cache, 3 + 4 + 5 + 6 = 18 ô.",
         "Phải (xanh): có cache, 3 + 1 + 1 + 1 = 6 ô."),
    f'''<p>Ví dụ trong hình: prompt 3 token, sinh 4 token. Không cache, mỗi lần chạy lại cả chuỗi đã có; có cache, sau lần đầu mỗi lần chỉ chạy 1 token mới qua các projection và MLP.</p>''',
    NEW(("projection", "phép nhân ma trận biến vector của token thành q, k, v (hoặc đổi số chiều của vector)."))),
   take="Không cache, công việc tăng theo bình phương độ dài output; có cache, chỉ tăng tuyến tính.",
   src="Hình: prompt 3 token, sinh 4 token · bài giảng mục 4.2")

sd(4, "Đếm tay: prompt 1 000, sinh 500 → không cache 624 750 token, có cache 1 499", CALC([
    "Không cache: lần 1 chạy P token, lần 2 chạy P + 1, …, lần G chạy P + G − 1.",
    "Cộng lại: G lần P, cộng thêm 0 + 1 + … + (G − 1) = G(G − 1)/2 → <b>P·G + G(G − 1)/2</b>.",
    "P = 1 000, G = 500: 500 000 + 124 750 = <b>624 750</b>.",
    "Có cache: prefill P token + (G − 1) bước 1 token = P + G − 1 = <b>1 499</b>."],
    "624 750 ÷ 1 499 ≈ 417 lần ít việc hơn ở projection và MLP."),
   f'''<p>Phép cộng 0 + 1 + … + (G − 1) là phần “tam giác” trong hình slide trước: chuỗi dài thêm 1 sau mỗi lần.</p>
<p>Cẩn thận: phần attention thì cả hai cách vẫn phải đọc k, v của mọi token trước đó. Vì vậy có cache rồi, bước decode vẫn chậm dần khi chuỗi dài ra — chỉ là tuyến tính, không bùng nổ.</p>''',
   take="Có cache: tổng công việc ≈ P + G thay vì ≈ P·G.",
   src="Phép đếm: bài giảng mục 4.2",
   notes="624 750 ÷ 1 499 ≈ 416.8. Đây là số token đi qua các lớp tuyến tính (projection, MLP).")

sd(4, "Attention cụ thể: q của token mới được so với k của từng token, rồi lấy v về", CALC([
    "Token mới (“ Việt”, thứ 8) tạo 3 vector bằng 3 projection: q₈, k₈, v₈, mỗi cái 64 số (vì sao 64: Phần 5).",
    "So khớp: điểm<sub>i</sub> = q₈ · k<sub>i</sub> ÷ √64, với i = 1…8 (7 token prompt và chính nó) → 8 điểm.",
    "Softmax 8 điểm → 8 trọng số attention, cộng lại bằng 1.",
    "Đầu ra = w₁·v₁ + w₂·v₂ + … + w₈·v₈ → 64 số."],
    "q để hỏi · k được so với q · v là nội dung được lấy về."),
   NEW(("q, k, v", "query, key, value: 3 vector mỗi token tạo ra trong attention."),
       ("trọng số attention", "(điểm chú ý) w = softmax(q·k/√64): token đang xét chia 100% sự chú ý cho các token trước nó. Khác weights của model.")) +
   f'''<p>{S_}Token chỉ được so với token đứng trước nó và chính nó, không với token sau. Chia √64 để softmax không quá “cứng”.</p>''',
   take="Token mới cần k, v của <i>mọi</i> token trước — đây là thứ đáng giữ lại để khỏi tính lại.",
   src='Công thức: <a href="https://arxiv.org/abs/1706.03762">Vaswani et al. 2017</a> · bài giảng mục 5.1')

sd(4, "KV cache: lưu k, v của token cũ, mỗi bước chỉ tính token mới", '''<div class="ana">
  <div class="card"><h4><span class="ico">📒</span>Ghi “chủ đề”</h4><p>Mỗi người phát biểu xong, thư ký ghi một dòng chủ đề vào sổ.</p><span class="gpu">= <b>k</b> của mỗi token, lưu lại</span></div>
  <div class="card"><h4><span class="ico">📄</span>Ghi “nội dung”</h4><p>Kèm một dòng tóm tắt nội dung của người đó.</p><span class="gpu">= <b>v</b> của mỗi token, lưu lại</span></div>
  <div class="card"><h4><span class="ico">❓</span>Không ghi câu hỏi</h4><p>Người thứ 8 hỏi: thư ký dò sổ, không cần mời 7 người trước nói lại.</p><span class="gpu">= <b>q</b> mới, dùng 1 lần, không lưu</span></div></div>''' +
   '<div class="doc even" style="flex:none;gap:22px;align-items:start;margin-top:6px"><div>' + NEW(("KV cache", "vùng nhớ trên GPU chứa k và v của mọi token đã xử lý, ở mọi layer."),
       ("causal mask", "mặt nạ trong attention: token thứ i chỉ nhìn được token 1…i.")) + f'''</div><div class="ex">
<p>{S_}k, v của token i chỉ được tính từ token 1…i (vì causal mask). Token mới đến sau không làm chúng đổi, nên tính một lần, lưu lại là đủ.</p>
<p>Không lưu q: q cũ chỉ dùng một lần. Đổi lại: tốn VRAM, tăng theo số token và số request.</p></div></div>''',
   lead=f"{A_}So sánh đời thường: KV cache giống sổ ghi chép của thư ký cuộc họp.",
   take="KV cache đổi bộ nhớ lấy tính toán: không tính lại token cũ, nhưng phải giữ k, v của chúng trong VRAM.",
   src='<a href="https://huggingface.co/docs/transformers/cache_explanation">Hugging Face — How caching works</a> · <a href="interactive/kv-cache.html">▶ mô phỏng KV cache</a>',
   notes="HF docs: 'Once a token is processed, its representation never changes with respect to future tokens.' Chính xác hơn: ở mỗi layer, đầu vào của token i chỉ phụ thuộc token 1…i, nên k, v của nó cố định. KV cache là cache bên trong một request; nó khác hẳn semantic cache (lưu câu trả lời ở tầng ứng dụng).")

sd(4, "Bên trong 1 bước decode: token “ Việt” chỉ tính q, k, v của chính nó", IMG("fig3_attention_kv.svg", "attention với KV cache", 330),
   READ("Trái: token mới “ Việt” (thứ 8) tạo q₈, k₈, v₈.",
        "Hai cột giữa: K cache, V cache — 7 token prompt có sẵn từ prefill, cộng k₈, v₈ vừa thêm.",
        "① điểm q₈·kᵢ/√64 (64 — giải thích ở Phần 5) → ② softmax ra 8 trọng số → ③ khung vàng: Σ wᵢ·vᵢ = đầu ra 64 số, đi tiếp vào phần còn lại của layer.") + f'''
<p>{S_}Tổng chạy qua mọi token trước, nên mỗi bước phải <b>đọc</b> toàn bộ cache của layer đó.</p>''',
   take="Có cache rồi, mỗi bước vẫn đọc K, V của mọi token trước: chuỗi càng dài, bước decode càng chậm dần.",
   cols="fig", src='Công thức: <a href="https://arxiv.org/abs/1706.03762">Vaswani et al. 2017</a> · token và shape: notebook cell 9–10',
   notes="Hình là 1 layer, 1 head. Trong model thật việc này lặp ở 24 layer, mỗi layer có nhiều head; đầu ra các head được nối lại rồi qua o_proj (Phần 5).")

sd(4, "Đo thật: mỗi bước decode chỉ đưa vào 1 token, cache dài thêm 1", CODE(["for _ in range(3):",
    "    out = model(nxt, cache=cache, use_cache=True)   # DECODE",
    "    cache = get_cache(out)",
    "    new = out.logits[:, -1:].argmax(-1)",
    "    nxt = new"], "Code chính · notebook cell 10 (bỏ dòng print)") + OUT(o10),
   f'''<p>{M_}Input (1, 1) ở mọi bước. Chiều thứ 3 của K tăng 8 → 9 → 10 = số token đã cache.</p>
<p>Prefill ở cell 9 cho K layer 0 = (1, 2, 7, 64). Shape là (batch, số cặp k-v, số token, số chiều mỗi cặp). Vì sao là 2 và 64: Phần 5.</p>
<p>Tham số <code>cache=</code> là tên mới ở Transformers 5.x (bản cũ: <code>past_key_values=</code>).</p>''',
   take="Decode = đưa 1 token + cache vào model, nhận lại 1 token + cache dài hơn 1.", cols="fig",
   src="Notebook: lab/ch01_lab.ipynb, cell 9–10 · lab/02_generate_loop.py",
   notes="Theo cảnh báo của thư viện, past_key_values sẽ bị bỏ ở bản 5.40. Helper get_cache() chỉ đọc cache ở đầu ra (out.cache hoặc out.past_key_values).")

sd(4, "Tự kiểm tra: KV cache lưu gì, và vì sao kết quả không đổi?", QA(
    "Vì sao KV cache không lưu q của các token cũ?",
    "q của token i chỉ dùng để tính đầu ra của chính token i. Token sau dùng q của chính nó cùng k, v của các token trước. q cũ không bao giờ được dùng lại.") +
   QA("Có cache và không cache cho ra cùng câu trả lời không?",
      "Có: cùng phép tính, vì k, v của token cũ không đổi (causal mask). Notebook cell 11 so 2 cách: “giống nhau: True”. Số có thể lệch ở bit cuối do làm tròn số 16 bit.") +
   QA("Có cache rồi, bước decode thứ 1 000 có tốn bằng bước thứ 10 không?",
      "Không hẳn: mỗi bước vẫn phải đọc k, v của mọi token trước, nên chuỗi càng dài bước càng chậm dần — tuyến tính, không bùng nổ."),
   lead="Trả lời bằng lời của bạn trước khi bấm. Câu 1 là câu phỏng vấn hay gặp.",
   take="KV cache: lưu k, v (không lưu q), chính xác nhờ causal mask, đổi lại tốn VRAM.")

# ======================================== 5. Head & GQA ========================================
part(5, "Vì sao K layer 0 có shape (1, 2, 7, 64)? KV cache tốn bao nhiêu byte mỗi token?")

segs = "".join(f'<span style="flex:1;background:{"#3478F6" if h < 7 else "#A855F7"};color:#fff;text-align:center;font:14px/40px var(--mono);border-right:1px solid #14243A">q{h}</span>' for h in range(14))
sd(5, "Attention thật chia vector 896 số thành 14 head, mỗi head 64 số", f'''<p class="lbl">Vector q của 1 token: 896 = 14 × 64</p>
<div style="display:flex;border-radius:8px;overflow:hidden;border:1px solid var(--line)">{segs}</div>
<p class="lbl" style="margin-top:18px">k và v của 1 token: 128 = 2 × 64</p>
<div style="display:flex;gap:12px"><div class="card" style="flex:1;border-color:#3478F6;text-align:center"><b>cặp k, v số 0</b><br><span style="font-size:17px">dùng bởi q0–q6</span></div><div class="card" style="flex:1;border-color:#A855F7;text-align:center"><b>cặp k, v số 1</b><br><span style="font-size:17px">dùng bởi q7–q13</span></div></div>''',
   NEW(("head", "một bản attention hoàn chỉnh, chạy trên một vector nhỏ; nhiều head chạy song song."),
       ("head_dim", "số chiều của mỗi head: 896 ÷ 14 = 64 ở Qwen2.5-0.5B.")) + f'''
<p>{S_}Mỗi head có weights riêng nên có thể học chú ý tới một kiểu quan hệ khác (Vaswani 2017, mục 3.2.2). Head học gì là do huấn luyện quyết định — Phần 6 đo thật.</p>
<p>Nhưng k, v thì chỉ có <b>2 cặp</b>, mỗi cặp dùng chung cho 7 head.</p>''',
   take="896 = 14 × 64 cho q, nhưng k, v chỉ 2 × 64 = 128. Số 2 trong shape cache chính là đây.",
   src='<a href="https://arxiv.org/abs/1706.03762">Vaswani et al. 2017, mục 3.2.2</a> · config: num_attention_heads = 14, num_key_value_heads = 2',
   notes="head_dim = hidden_size ÷ num_attention_heads = 896 ÷ 14 = 64. Màu xanh / tím trên thanh q là hai nhóm 7 head dùng chung một cặp k, v.")

sd(5, "14 query head nhưng chỉ 2 KV head: mỗi 7 head đọc chung 1 cặp k, v", IMG("fig8_heads.svg", "14 query head 2 KV head", 420),
   READ("Trái: hidden 896 số vào 3 projection: q_proj (tạo q), k_proj (tạo k), v_proj (tạo v).",
        "Hàng trên: 14 ô q (xanh q0–q6, tím q7–q13). Dưới: 2 KV head.",
        "Khung vàng: query head h dùng KV head ⌊h ÷ 7⌋. Cách chia này là GQA (grouped-query attention, 3 slide sau).") +
   NEW(("query head", "head có vector q riêng — câu hỏi riêng. Qwen2.5-0.5B có 14."),
       ("KV head", "một cặp k, v dùng chung cho một nhóm query head; chỉ KV head được lưu vào KV cache. Qwen2.5-0.5B có 2.")),
   take="Số cần nhớ khi tính KV cache là số KV head (2), không phải số query head (14).",
   cols="fig", src="Shape: notebook cell 9b · ánh xạ ⌊h ÷ 7⌋: repeat_kv (Transformers v5.27.1) và enable_gqa (PyTorch SDPA)",
   notes="Mỗi head tính attention riêng ra 64 số; nối 14 × 64 = 896 rồi qua o_proj (896 → 896). 7 = n_rep = số query head mỗi KV head phục vụ. Có 3 cách cài tương đương toán học: SDPA enable_gqa=True, pack_gqa, repeat_kv; kernel tối ưu thường không chép K,V ra bộ nhớ thật. KV cache luôn chỉ giữ 2 KV head.")

o9b_show = "\n".join(l for l in o9b.splitlines() if l.strip())
sd(5, "Nhìn tận mắt trên model thật: k_proj chỉ ra 128 số = 2 KV head × 64", OUT(o9b_show, "Output thật · notebook cell 9b (bỏ dòng trống)") +
   '<div class="doc" style="grid-template-columns:minmax(0,1.7fr) minmax(0,1fr);flex:none;gap:22px;align-items:start;margin-top:8px"><div>' +
   CODE(["att = model.model.layers[0].self_attn",
         "D = att.head_dim",
         'q = out["q_proj"].view(1, ids.shape[1], -1, D).transpose(1, 2)',
         'k = out["k_proj"].view(1, ids.shape[1], -1, D).transpose(1, 2)'], "Code chính (dòng thật, bỏ comment)") +
   f'</div><div class="ex"><p>{M_}Weights có shape (out, in): k_proj (128, 896) nhận 896 số, ra 128 = 2 × 64. k sau khi tách head: (1, 2, 7, 64) — đúng dạng lưu vào cache.</p></div></div>',
   take="14 query head, 2 KV head, mỗi KV head phục vụ 7 query head — đọc từ tensor thật, không phải từ lời kể.",
   src="Notebook: lab/ch01_lab.ipynb, cell 9b · mã nguồn: transformers v5.27.1 modeling_qwen2.py dòng 177–184",
   notes="Shape q, k được đọc từ tensor thật bằng hook ở layer 0, tách head bằng đúng phép view/transpose của mã nguồn. Bảng ánh xạ là kết quả gọi hàm repeat_kv của thư viện lên tensor [0, 1].")

sd(5, "Tính tay: KV cache của Qwen2.5-0.5B là 12 KiB mỗi token", CALC([
    "Config: <b>24</b> layer · <b>2</b> KV head · head_dim <b>64</b> · BF16 = <b>2 byte</b> mỗi số.",
    "1 token, 1 layer: k có 2 × 64 = 128 số, v cũng 128 số → 256 số × 2 byte = <b>512 byte</b>.",
    "× 24 layer = <b>12 288 byte = 12 KiB</b> mỗi token.",
    "× 4 096 token = 50 331 648 byte = <b>48 MiB</b> cho 1 request."],
    "Công thức: 2 × layer × KV head × head_dim × byte × số token."),
   NEW(("BF16", "kiểu số thực 16 bit, tức 2 byte mỗi số."),
       ("KiB / MiB", "1 KiB = 1 024 byte; 1 MiB = 1 024 KiB (PyTorch báo theo hệ này).")) + f'''
<p>{M_}Notebook cell 14 đo từ tensor thật: <b>48.0 MiB</b> ở 4 096 token — khớp công thức.</p>
<p>Số 2 đầu công thức là vì có cả k và v. Dùng nhầm 14 query head sẽ ra 84 KiB, sai 7 lần.</p>''',
   take="KV cache tăng tuyến tính theo số token và số request: 12 KiB × token × request.",
   src='Config: <a href="https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/blob/main/config.json">Qwen2.5-0.5B-Instruct config.json</a> · notebook cell 14 · lab 4 · <a href="interactive/vram-calculator.html">▶ máy tính VRAM</a>',
   notes="Mọi bước dùng số chính xác, không làm tròn giữa chừng. 32 768 token → 384 MiB cho 1 request (lab 4 đo được 384.0 MiB). Nếu lưu KV cache bằng 8 bit thì byte = 1 (Chương 6).")

sd(5, "MHA, GQA, MQA: càng ít KV head, KV cache càng nhỏ và mỗi bước đọc càng ít", WIDE(
    IMG("fig9_mha_gqa_mqa.svg", "MHA GQA MQA", 245),
    READ("Hình dùng 8 query head cho dễ nhìn; Qwen có 14.",
         "Hàng trên = query head; hàng dưới = KV head (được lưu vào cache).",
         "Dòng cuối mỗi khung: KV cache so với MHA (100% / 25% / 12.5%)."),
    f'''<p>Qwen2.5-0.5B: MHA cần 84 KiB/token, GQA chỉ 12 KiB (7 lần ít hơn). Ít KV head cũng nghĩa là mỗi bước decode <b>đọc ít k, v hơn</b>.</p>''',
    NEW(("MHA", "multi-head attention: mỗi query head có cặp k, v riêng."),
        ("GQA / MQA", "grouped- / multi-query attention: mỗi nhóm / tất cả query head dùng chung 1 cặp k, v."))),
   take="KV cache tỉ lệ thuận với số KV head. GQA: chất lượng gần MHA, tốc độ gần MQA (Ainslie 2023).",
   src='<a href="https://arxiv.org/abs/1911.02150">Shazeer 2019 (MQA)</a> · <a href="https://arxiv.org/abs/2305.13245">Ainslie et al. 2023 (GQA)</a>',
   notes="MHA cho Qwen2.5-0.5B: 2 × 24 × 14 × 64 × 2 = 86 016 byte = 84 KiB/token. 86 016 ÷ 12 288 = 7. Đánh đổi: các query head trong nhóm dùng chung k, v nên model có ít 'bộ nhớ riêng' hơn cho từng head.")

sd(5, "Ví dụ đời thường: 14 sinh viên, chỉ 2 bộ tài liệu", '''<div class="ana">
  <div class="card"><h4><span class="ico">📚</span>MHA</h4><p>Mỗi sinh viên một bộ tài liệu riêng. Tốn chỗ nhất.</p><span class="gpu">14 query head, 14 KV head</span></div>
  <div class="card"><h4><span class="ico">👥</span>GQA</h4><p>7 sinh viên dùng chung 1 bộ; cả lớp có 2 bộ.</p><span class="gpu">Qwen2.5-0.5B: 14 query head, 2 KV head</span></div>
  <div class="card"><h4><span class="ico">🏫</span>MQA</h4><p>Cả lớp dùng chung đúng 1 bộ. Tiết kiệm nhất.</p><span class="gpu">14 query head, 1 KV head</span></div></div>''' +
   '<div class="doc even" style="flex:none;gap:22px;align-items:start;margin-top:14px"><div class="ex">' +
   '<p><b>Mỗi sinh viên vẫn có câu hỏi riêng</b> (q riêng), nên hỏi khác nhau và ra kết quả khác nhau. Chỉ “tài liệu” (k, v) là dùng chung.</p></div><div class="ex">' +
   f'<p><b>Chỗ ví dụ sai:</b> 2 bộ tài liệu không giống nhau. Mỗi KV head là một phép chiếu khác nhau do huấn luyện học ra.</p></div></div>',
   lead=f"{A_}Query head = sinh viên có câu hỏi riêng. KV head = bộ tài liệu để tra.",
   take="Không bật được GQA cho model MHA bằng cách sửa config: weights của k_proj, v_proj sẽ sai shape.",
   src='<a href="https://arxiv.org/abs/2305.13245">Ainslie et al. 2023</a> · <a href="interactive/gqa-heads.html">▶ mô phỏng query head ↔ KV head</a>',
   notes="Paper GQA chuyển checkpoint MHA sang GQA bằng cách gộp (lấy trung bình) các K,V head của mỗi nhóm rồi huấn luyện thêm (uptraining) với khoảng 5% compute ban đầu; paper chỉ mô tả chiều giảm số KV head.")

sd(5, "Phục vụ thật: Llama-3.1-8B, 20 người × 8 192 token cần 20 GiB chỉ cho KV cache", CALC([
    "Llama-3.1-8B: <b>32</b> layer · <b>8</b> KV head · head_dim <b>128</b> · BF16.",
    "1 token: 2 × 32 × 8 × 128 × 2 = 131 072 byte = <b>128 KiB</b>.",
    "1 người × 8 192 token: 131 072 × 8 192 = <b>1 GiB</b>. 20 người: <b>20 GiB</b> ≈ 21.47 GB.",
    "Weights: 8 030 261 248 tham số × 2 byte ≈ <b>16.06 GB</b>."],
    "Tổng ≈ <b>37.5 GB</b> — vượt GPU 24 GB, chưa tính bộ nhớ tạm khi chạy."),
   NEW(("context", "số token model đang giữ cho một hội thoại: prompt + câu trả lời đã sinh."),
       ("GB và GiB", "GB = 10⁹ byte; GiB = 2³⁰ byte = 1 073 741 824 byte.")) + f'''
<p>{E_}Ước tính từ config, không phải số đo.</p>
<p>Hướng xử lý: giới hạn context, giới hạn số người, lưu số bằng ít bit hơn (Ch. 4, 6), cấp phát KV cache theo nhu cầu (Ch. 9) — vì phần lớn hội thoại không dùng hết 8 192 token.</p>''',
   take="Khi serving, KV cache của nhiều người cộng lại có thể lớn hơn cả weights.",
   src='Config: <a href="https://huggingface.co/unsloth/Meta-Llama-3.1-8B/blob/main/config.json">Llama-3.1-8B (mirror)</a> · <a href="https://arxiv.org/abs/2407.21783">The Llama 3 Herd of Models</a> · <a href="https://arxiv.org/abs/2309.06180">PagedAttention</a>',
   notes="Số tham số chính xác đọc từ header file safetensors (bản mirror vì repo Meta bị khóa). Bài tập BT1. Máy tính VRAM hiển thị theo GiB: 14.96 GiB weights + 20 GiB KV = 34.96 GiB = 37.5 GB. Cấp phát theo nhu cầu = PagedAttention (Kwon et al. 2023), học ở Chương 9.")

sd(5, "Tự kiểm tra: vì sao Llama-2-7B tốn KV cache gấp 4 lần Llama-3.1-8B?", WIDE(
    IMG("fig6_kv_size.svg", "KV cache theo model", 215),
    READ("Mỗi thanh = KV cache mỗi token (BF16) của một model.",
         "Xanh = GQA, đỏ = MHA. Chữ nhỏ bên trái: layer · KV head · head_dim."),
    QA("Llama-2-7B và Llama-3.1-8B cùng 32 layer, head_dim 128. Vì sao KV cache chênh 4 lần?",
       "Chỉ khác số KV head: <b>32</b> (MHA) so với <b>8</b> (GQA) → 512 KiB so với 128 KiB mỗi token.") +
    QA("Một model MHA cũ: 24 layer, 32 head, head_dim 64. KV cache mỗi token?",
       "2 × 24 × 32 × 64 × 2 = 196 608 byte = <b>192 KiB</b>; 16 384 token → 3 GiB. Ít tham số chưa chắc ít VRAM."), ratio=(2.3, 1)),
   take="Đọc config.json, tìm num_key_value_heads trước khi ước tính VRAM.",
   src='Config: <a href="https://huggingface.co/NousResearch/Llama-2-7b-hf/blob/main/config.json">Llama-2-7B (mirror)</a>, Llama-3.1-8B (mirror) · bài tập BT4 trong bài giảng',
   notes="Llama-2-7B: 32 layer, 32 KV head, head_dim 128 → 2 × 32 × 32 × 128 × 2 = 524 288 byte = 512 KiB. Llama-3.1-8B: 131 072 byte = 128 KiB.")

# ======================================== 6. Head nhìn đâu ========================================
part(6, "Mỗi head thật sự “nhìn” vào đâu — và điều đó quan trọng gì khi serving?")

sd(6, "Vì sao người làm serving cần biết mỗi head nhìn vào đâu", '''<div class="grid2">
  <div class="card"><h4>① Cắt bớt KV cache</h4><p>Hội thoại dài có thể chỉ giữ k, v của các token gần nhất. Nhưng có head luôn dồn trọng số attention vào <b>token đầu</b> — bỏ token đầu là hỏng (cuối phần).</p></div>
  <div class="card"><h4>② GQA không làm head giống nhau</h4><p>7 query head đọc chung 1 KV head vẫn nhìn khác hẳn nhau (slide tự kiểm tra cuối phần).</p></div></div>
<p class="lbl" style="margin-top:16px">Hai thí nghiệm trong phần này (lab 7)</p>
<div class="grid2">
  <div class="card"><p><b>(a) Chuỗi 8 từ</b> (apple, river, … doctor) lặp 2 lần — để <b>vẽ hình</b>.</p></div>
  <div class="card"><p><b>(b) 30 token ngẫu nhiên</b> lặp 2 lần, 3 chuỗi khác nhau — để <b>đo số</b>.</p></div></div>''',
   lead="Ký hiệu: L8H7 = layer 8, query head 7. Model có 24 layer × 14 query head = 336 head. Lab dùng số thực 32 bit cho chính xác.",
   take="Phần này là số đo thật trên Qwen2.5-0.5B: nhìn trọng số attention, rồi tắt head để kiểm tra.",
   src="lab/07_head_patterns.py · results/lab7_heads.txt",
   notes="Lab dùng attn_implementation='eager' vì SDPA không trả ra ma trận trọng số, và FP32 để số chính xác hơn BF16.")

sd(6, "Con số trong mỗi ô màu là trọng số attention: chỉ dùng q và k, chưa có v", '''<p class="lbl">Head L19H4, token đang xét: “are”</p><table>
  <tr><th>token được nhìn</th><th>điểm q·k/√64</th><th>trọng số</th></tr>
  <tr><td>The</td><td>1.00</td><td>0.17</td></tr><tr><td><b>keys</b></td><td><b>1.94</b></td><td><b>0.42</b></td></tr>
  <tr><td>to</td><td>0.48</td><td>0.10</td></tr><tr><td>the · old · wooden</td><td>−2.58 · −2.44 · −1.26</td><td>0.00 · 0.01 · 0.02</td></tr>
  <tr><td>cabinet</td><td>0.73</td><td>0.13</td></tr><tr><td>are (chính nó)</td><td>0.95</td><td>0.16</td></tr></table>''',
   f'''<p><b>Bước 1 — trọng số attention:</b> q của “are” nhân với k của từng token, chia √64, rồi softmax → các số dương, cộng lại bằng 1.</p>
<p><b>Bước 2 — nội dung:</b> nhân v của từng token với trọng số rồi cộng lại = đầu ra của head.</p>
<p>{M_}“keys” chỉ hơn “cabinet” 1.21 điểm, nhưng trọng số gấp ≈ 3 lần (e<sup>1.21</sup> ≈ 3.4). Lab tự tính lại bước 1 từ q_proj, k_proj: khớp hoàn toàn.</p>''',
   lead="Câu: “The keys to the old wooden cabinet are on the table.”",
   take="“Nhìn token i nhiều” nghĩa là v của token i được nhân với hệ số lớn.",
   src="Số đo: lab/07_head_patterns.py mục 5 · results/lab7_heads.txt",
   notes="0.42 ÷ 0.13 ≈ 3.2; lệch so với 3.4 vì đã làm tròn. Lab tính lại có cả RoPE (xoay q, k theo vị trí) và so với trọng số model trả ra: chênh lớn nhất 0.0.")

sd(6, "3 head thật của Qwen2.5-0.5B, 3 kiểu nhìn khác nhau", IMG("fig10_head_patterns.svg", "heatmap trọng số attention thật của 3 head", 330),
   READ("Heatmap: hàng = token đang xét, cột = token được nhìn. Thang màu dưới trái: tối = 0, sáng = 1.",
        "Ô trống trên đường chéo: token đứng sau, không được nhìn.",
        "Tìm đường sáng lệch đường chéo: ① ngay dưới nó (L8H7: token trước); ② nửa dưới, song song, cách 7 ô (L9H13, thí nghiệm a).",
        "③ L19H4: hàng “are” (khung cam) sáng ở “keys”. Chữ nhỏ dưới mỗi hình giải thích hàng đó."),
   take="3 head này được chọn vì nổi bật trong 336 head; phần lớn head khác trông lộn xộn hoặc dồn vào token đầu.",
   cols="fig", src='Số đo: lab 7 · <a href="interactive/attention-heads.html">▶ mô phỏng 336 head (dữ liệu thật)</a>',
   notes="Thí nghiệm (a): 8 từ, mỗi từ là đúng 1 token; ở lần 2, từ thứ j nhìn về vị trí j+1 của lần 1, tức cách đường chéo 8 − 1 = 7 cột. Thử trong mô phỏng: chọn layer, chọn head, bấm vào một token để xem nó nhìn đâu.")

sd(6, "Kiểu ①: L8H7 nhìn token ngay trước — dựa vào vị trí, không dựa vào nghĩa", CALC([
    f"{M_}Trên 3 câu thật (có 1 câu tiếng Việt): <b>0.85</b> trọng số attention rơi vào token ngay trước. Trung bình 336 head: 0.10.",
    f"{M_}Trên chuỗi token ngẫu nhiên, vô nghĩa (thí nghiệm b): vẫn <b>0.89–0.92</b>.",
    f"{M_}Câu tiếng Việt: “ h” → “ nghỉ” 0.99; riêng “ưu” chia đôi: 0.39 vào “ h”, 0.40 vào “ nghỉ”."],
    "Không phụ thuộc nghĩa → head này dựa vào <b>vị trí</b>."),
   NEW(("previous-token head", "head mà mỗi token chủ yếu nhìn token đứng ngay trước nó."),
       ("RoPE", "cách đưa vị trí vào q và k bằng phép xoay vector theo vị trí.")) + f'''
<p>Vì sao model cần thêm vị trí: bảng embedding cho cùng một vector dù token đứng ở đâu (“ bank” ở 2 câu: cos 1.00). Qwen thêm vị trí bằng RoPE.</p>
<p>{E_}Suy luận: RoPE làm q·k phụ thuộc khoảng cách giữa 2 token (Su et al. 2021); head này học cho điểm cao nhất ở khoảng cách 1.</p>''',
   take="Head không hoàn hảo (“ưu” chia đôi), nhưng có quy luật rõ: nhìn 1 bước về trái.",
   src='Số đo: lab/07_head_patterns.py mục 1–2 · <a href="https://arxiv.org/abs/2104.09864">Su et al. 2021 (RoPE)</a>',
   notes="Để làm gì (suy luận): mỗi token biết token bên trái là gì — có ích khi một từ bị cắt nhiều mảnh, như 'hưu' → ' h' + 'ưu'. Lab tính từ token thứ 3: token thứ 2 chỉ có token đầu đứng trước, mà token đầu là 'chỗ đổ' trọng số (attention sink) nên sẽ làm điểm cao giả. Hai previous-token head mạnh tiếp theo: L1H9 (0.72–0.75), L0H11 (0.64–0.69).")

sd(6, "Kiểu ②: induction head — đã thấy “A rồi B”, gặp lại A thì nhìn B", CALC([
    f"{M_}Thí nghiệm (b): ở lần 2, L9H13 đặt <b>0.95–0.98</b> trọng số attention vào “token đứng sau lần trước”. Trung bình 336 head: 0.07.",
    f"{M_}Thí nghiệm (a), hình ②: “chair” lần 2 nhìn “music” 0.99 — từ đã đứng ngay sau “chair” ở lần 1.",
    f"{M_}Thí nghiệm (b), model đoán đúng token kế: lần 1 <b>0/84</b>, lần 2 <b>83/87</b>."],
    "Đoán đúng chỉ xuất hiện khi đã có bản trước → nhờ chép lại."),
   NEW(("induction head", "head làm quy tắc [A][B] … [A] → [B] (Olsson et al. 2022).")) + f'''
<p>{S_}Cơ chế 2 bước (Olsson 2022): ① một previous-token head (như L8H7) ghi vào vector của “music”: “trước tôi là chair”. ② Gặp “chair” lần 2, q của L9H13 tìm “token có token trước là chair” → khớp k của “music”.</p>
<p>87 = 29 vị trí đoán × 3 chuỗi; lần 1: 28 × 3 = 84 (theo code lab/07).</p>''',
   take="Induction head giúp model chép lại tên riêng, đoạn code, câu đã có trong prompt.",
   src='Số đo: lab/07_head_patterns.py mục 2, 6, 8 · <a href="https://arxiv.org/abs/2209.11895">Olsson et al. 2022</a>',
   notes="Mẫu số: lần 2 đoán ở vị trí 30…58 (29 vị trí) mỗi chuỗi; lần 1 bỏ vị trí đầu, đoán ở 28 vị trí. Hai induction head khác: L16H3 (0.95–0.99), L11H12 (0.94–0.97). Thí nghiệm (a): ở lần 2 model đoán đúng 6/7 từ kế tiếp. Olsson et al. đưa bằng chứng sơ bộ và gián tiếp rằng induction head có thể là cơ chế chính của in-context learning.")

sd(6, "Tắt L8H7 thì 2 trong 3 induction head sụp, và số token đoán đúng giảm từ 95% xuống 80%", '''<p class="lbl">Trọng số induction ở lần 2 (thí nghiệm b, TB 3 chuỗi)</p><table>
  <tr><th>tắt head</th><th>L9H13</th><th>L11H12</th><th>L16H3</th><th>đoán đúng</th></tr>
  <tr><td>không tắt</td><td>0.97</td><td>0.96</td><td>0.98</td><td>83/87</td></tr>
  <tr><td><b>L8H7</b></td><td><b class="red">0.12</b></td><td><b class="red">0.14</b></td><td>0.86</td><td><b class="red">70/87</b></td></tr>
  <tr><td>L8H4 (đối chứng)</td><td>0.97</td><td>0.96</td><td>0.98</td><td>83/87</td></tr>
  <tr><td>L8H3 (đối chứng)</td><td>0.96</td><td>0.95</td><td>0.97</td><td>80/87</td></tr>
  <tr><td>L8H6 (đối chứng)</td><td>0.97</td><td>0.96</td><td>0.98</td><td>83/87</td></tr></table>''',
   NEW(("tắt head", "đặt đầu ra của một head về 0 rồi đo lại."),
       ("đối chứng", "phép thử giống hệt, chỉ đổi đúng 1 thứ, để so sánh.")) + f'''
<p>{M_}“Sụp” = trọng số induction 0.97 → 0.12; kéo theo đoán đúng 83/87 (95%) → 70/87 (80%). Tắt 3 head khác cùng layer: gần như không đổi.</p>
<p>{E_}L16H3 chỉ giảm 0.98 → 0.86: suy luận nó lấy thông tin “token trước” từ chỗ khác — một đường dự phòng.</p>''',
   take="Nhìn trọng số chỉ là quan sát; tắt head rồi đo lại mới là thí nghiệm nhân quả.",
   src='Số đo: lab/07_head_patterns.py mục 6 · <a href="https://arxiv.org/abs/2209.11895">Olsson et al. 2022</a>',
   notes="Tắt thêm 2 previous-token head mạnh tiếp theo (L8H7 + L1H9 + L0H11): L9H13 0.11, L11H12 0.13, L16H3 vẫn 0.85, đoán đúng 65/87. Lab chưa tìm ra L16H3 lấy thông tin từ đâu, và chưa tắt L16H3 để kiểm tra nó có phải lý do model vẫn đoán đúng 70/87. 3 head đối chứng chọn ngẫu nhiên trong layer 8.")

sd(6, "Kiểu ③: head “nhìn chủ ngữ” chỉ đúng 2/4 câu mới — chọn head đẹp nhất là cái bẫy", '''<p class="lbl">L19H4 trên 4 câu mới (không dùng để chọn head)</p><table>
  <tr><th>động từ</th><th>trọng số vào chủ ngữ</th><th>nhìn nhiều nhất</th></tr>
  <tr><td>are</td><td>flowers 0.26</td><td class="bad">“The” 0.41</td></tr>
  <tr><td>was</td><td>man 0.53</td><td class="good">“man” 0.53</td></tr>
  <tr><td>hang</td><td>pictures 0.11</td><td class="bad">“hang” 0.36</td></tr>
  <tr><td>were</td><td>cars 0.44</td><td class="good">“cars” 0.44</td></tr></table>''',
   f'''<p>Lab lọc 336 head, giữ head mà ở cả 6 câu thử, động từ nhìn nhiều nhất vào chủ ngữ. Chỉ L19H4 qua lọc. Vì 6 câu đó dùng để <b>chọn</b> head, “đúng 6/6” không còn là bằng chứng.</p>
<p>{M_}Trên 4 câu mới chỉ đúng <b>2/4</b>: có xu hướng, nhưng không ổn định.</p>
<p>Chọn “head đẹp nhất” trong hàng trăm head thì luôn tìm được, kể cả do may. Phải thử trên dữ liệu mới.</p>''',
   take="Trọng số attention cho biết head lấy thông tin từ đâu, chưa cho biết model dùng nó làm gì (Jain & Wallace 2019).",
   src='Số đo: lab/07_head_patterns.py mục 3 · <a href="https://arxiv.org/abs/1902.10186">Jain &amp; Wallace 2019</a> · <a href="https://arxiv.org/abs/1906.04341">Clark et al. 2019</a>',
   notes="Từ các token không phải động từ, L19H4 cũng nhìn chủ ngữ trung bình 0.29 → nó là 'head hay nhìn về danh từ chủ ngữ'. Suy luận chưa kiểm chứng: sau 19 layer trước đó, k của 'keys' có thể đã mang thông tin 'đây là chủ ngữ'. Lab chưa chứng minh model dùng head này để chia động từ. Clark et al. 2019 tìm thấy các kiểu head tương tự ở BERT.")

sd(6, "Attention sink: khi không có gì để tìm, head dồn trọng số attention vào token đầu", '''<p class="lbl">Trọng số vào token đầu tiên, theo layer (TB 14 head, 6 câu tiếng Anh)</p><table>
  <tr><th>layer</th><th>0</th><th>3</th><th>6</th><th>9</th><th>12</th><th>15</th><th>18</th><th>21</th></tr>
  <tr><td>trọng số</td><td>0.10</td><td>0.67</td><td>0.58</td><td>0.80</td><td>0.51</td><td>0.59</td><td>0.65</td><td>0.75</td></tr></table>
<div class="big2" style="margin-top:14px">
  <div class="bignum"><small>TB layer 2–23</small><b>0.59</b><span>token đầu: “The”, “In”, “Every”…</span></div>
  <div class="bignum"><small>induction head, câu không lặp</small><b class="blue">0.97–0.99</b><span>L16H3, L9H13, L11H12</span></div></div>''',
   NEW(("attention sink", "nhiều head dồn trọng số attention vào token đầu dù nó không quan trọng về nghĩa (Xiao et al. 2023).")) + f'''
<p>Vì sao: softmax luôn cộng bằng 1, head không thể “không nhìn gì”. Token đầu là token mọi token sau đều thấy, nên model dùng nó làm “chỗ đổ”.</p>
<p>Đọc bảng: trừ layer 0, mọi layer đều dồn hơn một nửa trọng số vào token đầu.</p>''',
   take="Token đầu được nhìn nhiều không phải vì nó quan trọng, mà vì trọng số phải rơi vào đâu đó.",
   src='Số đo: lab/07_head_patterns.py mục 4 · <a href="https://arxiv.org/abs/2309.17453">Xiao et al. 2023</a>',
   notes="Ở hình ② (L9H13), 8 hàng đầu cũng dồn vào token đầu vì lần 1 chưa có gì để chép. Bảng chỉ in các layer 0, 3, …, 21 như output của lab.")

keep = lambda t, c: f'<span style="flex:1;background:{c};border-radius:6px;padding:10px 4px;text-align:center;font:15px var(--mono)">{t}</span>'
sd(6, "Hệ quả serving: cắt bớt KV cache thì phải giữ lại k, v của vài token đầu", f'''<p class="lbl">{A_}Hội thoại rất dài — giữ k, v của token nào?</p>
<div style="display:flex;gap:6px;margin:6px 0 4px">{keep("đầu", "#19A88A")}{keep("…", "#3a1a22")}{keep("…", "#3a1a22")}{keep("…", "#3a1a22")}{keep("gần", "#3478F6")}{keep("gần", "#3478F6")}{keep("mới", "#3478F6")}</div>
<p style="font-size:17px;color:var(--mute)">xanh ngọc = vài token đầu (giữ) · đỏ sẫm = phần giữa (bỏ) · xanh dương = các token gần nhất (giữ)</p>''',
   NEW(("window attention", "chỉ giữ k, v của các token gần nhất trong KV cache để tiết kiệm VRAM.")) + f'''
<p>{S_}Xiao et al. 2023: chỉ giữ k, v gần nhất mà bỏ vài token đầu → chất lượng sập; giữ lại vài token đầu (StreamingLLM) → phục hồi phần lớn.</p>
<p>Đây là lý do số đo “0.59 vào token đầu” ở slide trước quan trọng cho serving.</p>''',
   take="Khi cắt bớt KV cache cho hội thoại dài, đừng bỏ k, v của vài token đầu.",
   src='<a href="https://arxiv.org/abs/2309.17453">Xiao et al. 2023 (StreamingLLM)</a>',
   notes="Các chương về quản lý KV cache sẽ quay lại chuyện này. Hình là minh họa ý niệm, không phải cấu hình cụ thể của StreamingLLM.")

sd(6, "Tự kiểm tra: 7 head chung 1 KV head có nhìn giống nhau không?", QA(
    "Ở layer 8, query head 7–13 cùng đọc KV head 1. L8H7 nhìn token ngay trước 0.85. Sáu head còn lại nhìn token trước bao nhiêu?",
    "Chỉ 0.02–0.22 (L8H8 0.22, L8H9 0.02, L8H10 0.17 …). <b>Chung k, v nhưng q khác</b> → kiểu nhìn khác hẳn.") +
   QA("Tắt L8H4 không đổi gì, tắt L8H7 làm L9H13 sụp. Kết luận gì?",
      "L9H13 cần thông tin do L8H7 tạo ra (nhân quả). L8H4 là đối chứng: cho thấy không phải tắt head nào cũng làm sụp.") +
   QA("Token đầu “The” nhận trung bình 0.59 trọng số ở layer 2–23. Có phải vì “The” quan trọng?",
      "Không. Softmax luôn cộng bằng 1; khi không có gì để tìm, head dồn trọng số vào token đầu (attention sink)."),
   lead="Câu 1 sửa một hiểu sai hay gặp về GQA. Tự thử trong mô phỏng: layer 8, bấm head 7 → 13.",
   take="GQA dùng chung “tài liệu” (k, v), không dùng chung “câu hỏi” (q).",
   src="Số đo: lab/07_head_patterns.py mục 6–7 · results/lab7_heads.txt")

# ======================================== 7. Đo trên laptop ========================================
part(7, "Trên laptop của bạn, thời gian mỗi bước thật sự đi đâu?")

sd(7, "Đo trên GPU phải chờ GPU làm xong; thiếu synchronize là đo sai", CODE(["class Timer:          # sync() = torch.cuda.synchronize()",
    "    def __enter__(self):",
    "        sync()",
    "        self.t0 = time.perf_counter()",
    "        return self",
    "    def __exit__(self, *exc):",
    "        sync()",
    "        self.ms = (time.perf_counter() - self.t0) * 1000"], "lab/common.py, dòng 21–29") +
   CALC(["Synchronize trước và sau đoạn đo · warm-up · lặp nhiều lần, báo median (giá trị ở giữa khi xếp các lần đo)."]),
   NEW(("synchronize", "<code>torch.cuda.synchronize()</code>: bắt CPU chờ GPU làm xong mọi lệnh đã gửi."),
       ("warm-up", "chạy thử vài lần trước khi đo để bỏ chi phí khởi tạo của lần đầu.")) + '''
<p>CPU gửi kernel bất đồng bộ: Python xếp lệnh vào hàng đợi rồi chạy tiếp. Không có synchronize, bạn đo thời gian <b>xếp lệnh</b>, không phải thời gian GPU tính.</p>
<p>Lần chạy đầu phải khởi tạo môi trường CUDA, cấp phát bộ nhớ, chọn kernel.</p>''',
   take="Đồng hồ quanh model(...) mà không có synchronize, warm-up và median thì con số không đáng tin.",
   src='<a href="https://docs.pytorch.org/docs/stable/notes/cuda.html#asynchronous-execution">PyTorch: CUDA semantics — asynchronous execution</a> · lab/common.py',
   notes="Median ít bị ảnh hưởng bởi một lần đo bất thường. Trong common.py, sync() gọi torch.cuda.synchronize() khi có GPU. Môi trường CUDA (CUDA context) thường tốn vài trăm MB VRAM.")

sd(7, "Đoán trước 3 kết quả, rồi mới xem số đo", '''<div class="grid3">
  <div class="card"><h4>Đoán 1</h4><p>Prompt <b>7 token</b>: có KV cache nhanh hơn bao nhiêu lần? Prompt <b>1 202 token</b> thì sao?</p></div>
  <div class="card"><h4>Đoán 2</h4><p>Prompt tăng từ 16 lên <b>4 096</b> token: mỗi bước decode chậm thêm bao nhiêu?</p></div>
  <div class="card"><h4>Đoán 3</h4><p>Trong 1 bước decode, phần nào chiếm nhiều thời gian nhất: CPU hay GPU?</p></div></div>
<div class="card" style="margin-top:16px"><p><b>Máy đo:</b> RTX 3060 Laptop 6 GB (driver 610.60) · Intel i7-11800H · WSL2 · PyTorch 2.14.1+cu126 · Transformers 5.27.1 · Qwen2.5-0.5B-Instruct, BF16, batch 1.</p></div>''',
   lead="Ghi 3 dự đoán ra giấy trước. So với kết quả thật ở các slide sau: chỗ đoán sai chính là chỗ bạn sẽ nhớ lâu nhất.",
   take="Gợi ý: Phần 4 nói KV cache giảm tính toán rất nhiều. Liệu thời gian có giảm theo?",
   src="Cấu hình máy: results/env.txt (đo ngày 2026-12-23)",
   notes="Ba câu ứng với lab 2, lab 3, lab 5 và notebook cell 11, 12, 15.")

sd(7, "Kết quả 1: prompt 7 token thì KV cache không nhanh hơn (0.9–1.1×)", '''<table>
  <tr><th>prompt → sinh</th><th>không cache</th><th>có cache</th><th>nhanh hơn</th></tr>
  <tr><td>7 → 64 (lab 2)</td><td>3 822 ms</td><td>4 145 ms</td><td class="bad"><b>0.9×</b></td></tr>
  <tr><td>7 → 32 (cell 11)</td><td>1 554 ms</td><td>1 459 ms</td><td class="bad"><b>1.1×</b></td></tr>
  <tr><td>1 202 → 64 (lab 2)</td><td>14 426 ms</td><td>4 811 ms</td><td class="good"><b>3.0×</b></td></tr>
  <tr><td>1 202 → 32 (cell 11)</td><td>3 867 ms</td><td>1 715 ms</td><td class="good"><b>2.3×</b></td></tr></table>''',
   NEW(("nút cổ chai", "phần chậm nhất, quyết định tốc độ của cả hệ thống.")) + f'''
<p>{M_}“Nhanh hơn” = không cache ÷ có cache. Prompt ngắn: tính lại 7–70 token hay chỉ 1 token tốn gần như nhau, vì mỗi bước bị một <b>chi phí cố định</b> chi phối (Kết quả 3).</p>
<p>Prompt dài: không cache phải tính lại hơn 1 200 token mỗi bước, GPU mới thật sự bận, cache mới phát huy.</p>''',
   take="Tối ưu chỉ có tác dụng khi đánh vào đúng nút cổ chai. Phải đo, đừng giả định.",
   src="Số đo: results/lab2.txt (64 token) và notebook cell 11 (32 token)",
   notes="Hai lần chạy cho số khác nhau (0.9× vs 1.1×; 3.0× vs 2.3×) vì số token sinh khác nhau và dao động của laptop; kết luận chỉ dựa vào khoảng chênh lớn (≈1× vs 2–3×). Cả 4 lần đều cho cùng chuỗi token giữa hai cách (True).")

sd(7, "Kết quả 2: decode ~46–71 ms/token, gần như không đổi khi prompt dài gấp 256 lần", WIDE(
    IMGP("results/prefill_decode_dark.png", "biểu đồ prefill và decode theo độ dài prompt", 280),
    READ("Trái: prefill (ms) theo số token prompt. Phải: ms mỗi bước decode.",
         "Trục ngang thang log₂: mỗi vạch gấp đôi (16 → 4 096).",
         "Xanh: lab 3 (script, median 3 lần, logits mọi vị trí). Cam: cell 12 (1 lần, logits_to_keep=1). Lệch nhau vì khác phương pháp và khác lần chạy."),
    f'''<p>{M_}Decode gần như phẳng. Prefill 16 token ≈ 51–57 ms, xấp xỉ một bước decode; 4 096 token mất 0.2–0.42 s tùy lần chạy. Nhưng <b>sinh</b> 4 096 token cần 4 096 × 45.7–70.7 ms ≈ <b>3–5 phút</b>: song song và tuần tự chênh nhau hàng trăm lần.</p>''', ratio=(2, 1.1)),
   take="Decode mới là phần chậm. Vì vậy serving xoay quanh làm decode hiệu quả hơn (gộp nhiều request, Ch. 7, 9).",
   src='Số đo: results/prefill_decode.csv (lab 3) + prefill_decode_notebook.csv (cell 12) · <a href="results/prefill_decode_interactive.html">▶ biểu đồ tương tác</a>',
   notes="4096 × 45.7 ms ≈ 187 s; 4096 × 70.7 ms ≈ 290 s. Prefill 4096 token: cell 12 = 314 ms, lab 3 = 415 ms, lab 6 = 202–248 ms. Cả hai lần đo decode đều chậm nhất ở 4096 token (70.7 ms; 49.1 ms ở notebook): có thể một phần do đọc nhiều K,V hơn, dữ liệu chưa đủ để tách khỏi dao động. Từ 1024 lên 4096 token prefill tăng ~3 lần (141 → 415 ms), tốc độ chững quanh 10 000 token/s: lúc đó GPU thật sự bận tính.")

sd(7, "Giới hạn dưới: mỗi bước decode cần ít nhất 2.94 ms chỉ để đọc hết weights", CALC([
    "Weights BF16: 494 032 768 × 2 byte = <b>988 065 536 byte</b> (≈ 942 MiB), nằm trong VRAM.",
    "Mỗi bước decode (batch 1) phải đọc lại hết weights, cộng k, v trong cache (48 MiB ở 4 096 token).",
    "Băng thông: 192 bit ÷ 8 × 14 Gbps = <b>336 GB/s</b>."],
    "988 065 536 ÷ 336 GB/s ≈ <b>2.94 ms</b>: không bước nào nhanh hơn được."),
   NEW(("băng thông", "số byte GPU đọc được từ VRAM mỗi giây (GB/s).")) + f'''
<p>2.94 ms là <b>giới hạn dưới của thời gian</b>, tức giới hạn trên của tốc độ (≈ 340 token/s).</p>
<p>{M_}Đo được 45.6–71 ms: chậm hơn 15.5–24.1 lần. Thời gian phải đi đâu đó khác.</p>
<p>{E_}Vì sao phải đọc lại mỗi bước: bộ nhớ trên chip GPU nhỏ hơn nhiều so với 942 MiB (số cụ thể: chưa kiểm chứng ở chương này).</p>''',
   take="Lý thuyết: ≥ 2.94 ms mỗi token. Đo: 45–71 ms. Khoảng chênh 15–24 lần là manh mối.",
   src='Bus 192 bit: <a href="https://www.nvidia.com/en-us/geforce/laptops/compare/30-series/">NVIDIA</a> · 14 Gbps, 336 GB/s: <a href="https://www.notebookcheck.net/NVIDIA-GeForce-RTX-3060-Laptop-GPU-Benchmarks-and-Specs.497453.0.html">Notebookcheck</a> (nguồn thứ cấp) · <a href="https://arxiv.org/abs/2211.05102">Pope et al. 2022</a>',
   notes="45.6 ÷ 2.94 ≈ 15.5; 71 ÷ 2.94 ≈ 24.1. Nếu decode chỉ bị chặn bởi đọc bộ nhớ thì gọi là memory-bound (Chương 3). Pope et al. 2022: 'At small batch sizes and sequence lengths, the time to load weights dominates'. Trang NVIDIA không ghi băng thông nên dùng Notebookcheck (nguồn thứ cấp); Chương 2 đo băng thông thật của máy này. Quy tắc ~2·N FLOP mỗi token (Kaplan et al. 2020, pt 2.2): mỗi tham số 2 byte chỉ dùng cho 1 phép nhân-cộng → ~1 FLOP mỗi byte → GPU chủ yếu chờ bộ nhớ.")

stripe = "repeating-linear-gradient(90deg,#19A88A 0 6px,transparent 6px 22px)"
sd(7, f"Cell 15 đo gì: CPU gửi lệnh mất {cpu} ms; sau lệnh cuối, GPU chỉ cần thêm {gpu} ms", f'''<p class="lbl">1 bước decode (notebook cell 15, median 50 lần) — cùng thang thời gian</p>
<p style="font-size:17px;margin:4px 0">CPU</p>
<div class="bar"><span style="width:{w(cpu)};background:#7a2e3a"><span>Python + gửi kernel: {cpu} ms</span></span></div>
<p style="font-size:17px;margin:10px 0 4px">GPU</p>
<div class="bar"><span style="width:{w(cpu)};background:{stripe}"></span><span style="width:{w(gpu)};background:var(--teal)"></span></div>
<p style="font-size:17px;color:var(--mute);margin:6px 0 12px">vạch xanh = kernel chạy xen kẽ trong lúc CPU còn gửi (tổng thời gian chưa đo — Ch. 3) · ô xanh cuối = {gpu} ms chờ thêm</p>
<p class="lbl">Giới hạn dưới do băng thông</p>
<div class="bar"><span style="width:{w(bound)};background:var(--blue)"></span><span style="background:transparent;color:var(--mute)">{bound:.2f} ms</span></div>''',
   f'''<p>{M_}Cell 15 đo 2 đoạn. (a) Từ lúc gọi <code>model(...)</code> tới lúc Python trả về: {cpu} ms. Vì GPU chạy bất đồng bộ, GPU tính từng kernel <b>ngay trong lúc</b> CPU còn gửi các kernel sau.</p>
<p>(b) Sau đó chờ thêm tới khi GPU xong: chỉ {gpu} ms. Đây là <b>phần đuôi</b> sau lệnh cuối, không phải tổng thời gian GPU làm việc.</p>
<p>Đuôi ngắn nghĩa là GPU theo kịp ngay khi nhận lệnh: tốc độ do CPU gửi lệnh quyết định.</p>''',
   take=f"{pct}% thời gian mỗi bước là phía CPU. {gpu} ms không có nghĩa GPU đọc 942 MiB trong {gpu} ms.",
   src="Số đo: notebook cell 15 · results/lab5_overhead.txt · lab/05_overhead_probe.py",
   notes=f"Không dùng profiler vì profiler tự làm chậm code. Lab 5 (lần chạy khác): 45.6 = 44.8 + 0.80 ms. Suy ra (chưa đo trực tiếp): GPU phần lớn thời gian ngồi chờ CPU — Chương 3 xác nhận bằng profiler. Cell 15: {tot} ÷ {bound:.2f} ≈ {tot / bound:.1f} lần chậm hơn giới hạn.")

sd(7, f"Vì sao phía CPU tốn {pct}%: mỗi bước decode phải gửi hàng trăm lệnh nhỏ", CALC([
    "Mỗi layer có 7 phép nhân <code>nn.Linear</code>: q_proj, k_proj, v_proj, o_proj (attention) + gate, up, down (MLP).",
    "24 layer × 7 + 1 LM head = <b>169</b> lần gọi nn.Linear mỗi bước, cộng nhiều phép nhỏ khác (RMSNorm, RoPE, nối tensor…).",
    f"{M_}1 phép nhân rất nhỏ, tính cả gửi lệnh: <b>27.2 µs</b> (lab 5)."],
    "Hàng trăm lệnh × vài chục µs ở phía CPU ≈ hàng chục ms mỗi bước."),
   NEW(("launch", "CPU gửi lệnh chạy một kernel cho GPU."),
       ("eager", "chế độ mặc định của PyTorch: Python gửi từng phép tính ngay khi gặp.")) + f'''
<p>{A_}Bếp (GPU) nấu rất nhanh, nhưng phiếu order (lệnh từ CPU) đến từng tờ.</p>
<p>{E_}Giả thuyết chưa kiểm chứng: launch chậm một phần do WSL2 hoặc chế độ nguồn laptop. Chương 3 đo lại và thử cách giảm số lần gửi lệnh.</p>''',
   take="Trên laptop này, ở batch 1, nút cổ chai của decode là CPU gửi lệnh — không phải băng thông, không phải tính toán.",
   src="Số đo: results/lab5_overhead.txt · lab/05_overhead_probe.py (đếm nn.Linear bằng hook)",
   notes="Dòng cuối của phép tính là ước lượng bậc độ lớn, không phải số đo: 27.2 µs là của 1 matmul rất nhỏ, các phép khác có thể khác. Cách giảm overhead: CUDA Graphs, torch.compile, engine C++ (Ch. 3, 5, 8).")

sd(7, "KV cache đo từ tensor thật khớp công thức; lúc prefill, kết quả tạm còn lớn hơn", '''<table>
  <tr><th>token</th><th>KV lý thuyết</th><th>KV đo được</th><th>đỉnh VRAM prefill</th></tr>
  <tr><td>512</td><td>6.0 MiB</td><td>6.0 MiB</td><td>32 MiB</td></tr>
  <tr><td>2 048</td><td>24.0 MiB</td><td>24.0 MiB</td><td>99 MiB</td></tr>
  <tr><td>8 192</td><td>96.0 MiB</td><td>96.0 MiB</td><td>382 MiB</td></tr>
  <tr><td>16 384</td><td>192.0 MiB</td><td>192.0 MiB</td><td>764 MiB</td></tr>
  <tr><td>32 768</td><td>384.0 MiB</td><td>384.0 MiB</td><td>1 528 MiB</td></tr></table>''',
   NEW(("activation", "kết quả trung gian của các lớp, chỉ giữ tạm trong lúc chạy."),
       ("OOM", "out of memory: hết bộ nhớ, chương trình báo lỗi.")) + f'''
<p>{M_}KV cache = 12 KiB × số token, đúng ở mọi độ dài. Đỉnh VRAM khi prefill gấp ~4 lần KV cache: phần thêm là activation.</p>
<p>{E_}Ở 32 768 token, riêng các tensor trung gian của MLP ≈ 0.9 GiB. Không có <code>logits_to_keep=1</code>, logits sẽ chiếm ≈ 9.3 GiB → OOM.</p>''',
   take="Với model nhỏ, batch 1, prompt dài: activation lúc prefill ăn VRAM nhiều hơn KV cache.",
   src="Số đo: results/lab4.txt · lab/04_kv_cache_memory.py · weights đo được 942 MiB",
   notes="Ước tính: một tensor trung gian MLP = 32 768 × 4 864 (intermediate_size) × 2 byte = 304 MiB; gate, up và tích của chúng cùng tồn tại ≈ 0.9 GiB, cộng 384 MiB KV ≈ 1.3 GiB, gần 1 528 MiB đo được. Logits không có logits_to_keep: 32 768 × 151 936 × 2 byte ≈ 9.3 GiB. Chunked prefill (Ch. 7) xử lý đúng vấn đề đỉnh activation.")

sd(7, "Chỉ tính logits ở vị trí cuối làm prefill nhanh hơn 1.22–1.30×", '''<p class="lbl">Prefill: logits mọi vị trí vs chỉ vị trí cuối (lab 6, cùng một lần chạy, median 5 lần)</p><table>
  <tr><th>prompt</th><th>mọi vị trí</th><th>chỉ vị trí cuối</th><th>chênh</th><th>logits bỏ đi</th></tr>
  <tr><td>1 024</td><td>68.0 ms</td><td>52.2 ms</td><td>1.30×</td><td>297 MiB</td></tr>
  <tr><td>2 048</td><td>121.2 ms</td><td>99.6 ms</td><td>1.22×</td><td>594 MiB</td></tr>
  <tr><td>4 096</td><td>247.6 ms</td><td>201.7 ms</td><td>1.23×</td><td>1 187 MiB</td></tr></table>''',
   f'''<p>{M_}“Logits bỏ đi” = số token × 151 936 × 2 byte: phải tạo ra rồi vứt, vì chỉ hàng cuối dùng để chọn token.</p>
<p>Hai cách được đo <b>trong cùng một lần chạy</b>, nên khoảng chênh 1.22–1.30× là do phương pháp, không phải do dao động máy.</p>''',
   take="Không tính thứ sẽ bỏ đi: engine serving luôn chỉ tính logits ở vị trí cuối.",
   cols="even", src="Số đo: results/lab6_logits.txt · lab/06_logits_to_keep.py",
   notes="4 096 × 151 936 × 2 byte = 1 244 659 712 byte ≈ 1 187 MiB.")

sd(7, "Cùng một phép đo, hai lần chạy lệch tới ~1.7× — so sánh phải trong cùng lần chạy", '''<div class="big2">
  <div class="bignum"><small>Prefill 4 096 token, lab 3</small><b>415 ms</b><span>logits mọi vị trí</span></div>
  <div class="bignum"><small>Cùng phương pháp, lab 6</small><b class="blue">248 ms</b><span>một lần chạy khác</span></div></div>''' +
   CALC(["Đo nhiều lần, báo median, ghi điều kiện đo (kể cả trạng thái nguồn GPU).", "Chỉ kết luận khi chênh lớn hơn nhiều mức dao động (vd 2–3× so với 1×)."]),
   f'''<p>{M_}Cùng cách tính, cùng prompt, chỉ khác lần chạy: 415 ÷ 248 ≈ 1.7.</p>
<p>Lý do theo bài giảng: xung nhịp GPU, CPU thay đổi theo nhiệt độ và chế độ nguồn. Lúc đo lab 3 GPU báo trạng thái nguồn P3, lúc ghi env.txt là P0.</p>''',
   take="So sánh hai cấu hình phải đo trong cùng một lần chạy, cùng phương pháp.",
   src="Số đo: results/lab3.txt · results/lab6_logits.txt · results/env.txt",
   notes="Chưa ghi trạng thái nguồn ở từng lần đo. Decode cũng dao động (46–49 ms ở notebook so với 55–71 ms ở script). Chương 3 cố định chế độ nguồn và ghi xung nhịp khi đo.")

sd(7, "Tự kiểm tra: một con số tốc độ không kèm điều kiện đo thì sai ở đâu?", QA(
    "Đồng nghiệp bấm giờ quanh <code>model(ids)</code> với prompt 2 000 token, không synchronize, rồi báo “model 0.5B chạy 2 000 token/s”. Chỉ ra 4 vấn đề.",
    "(1) Thiếu synchronize → số đo có thể quá thấp. (2) Không rõ có warm-up. (3) Đó là tốc độ <b>prefill</b> (token vào/giây), không phải tốc độ sinh (lab 3). (4) Thiếu điều kiện: batch, dtype, độ dài prompt, output.") +
   QA("Vì sao prompt 7 token thì KV cache không giúp gì trên laptop này?",
      f"Mỗi bước bị chi phí cố định phía CPU chi phối ({pct}% thời gian). Tính 7–70 token hay 1 token, GPU đều xong nhanh rồi chờ CPU.") +
   QA("Prefill 4 096 token: lab 6 đo 248 ms, lab 3 đo 415 ms, cùng phương pháp. Kết luận được gì?",
      "Chỉ thấy dao động giữa các lần chạy (~1.7×). Muốn so hai cấu hình phải đo trong cùng một lần chạy."),
   lead="Câu 1 là bài tập BT3 trong bài giảng.",
   take="Benchmark = con số + phương pháp đo + điều kiện máy.")

# ======================================== 8. Tổng kết ========================================
part(8, "Ghép lại: một request đi qua model thế nào, và thời gian nằm ở đâu?")

sd(8, "Prompt dài thì lo prefill; câu trả lời dài thì lo decode", '''<div class="grid2">
  <div class="card"><h4>📄 Prompt dài (RAG)</h4><p>RAG = tìm tài liệu rồi nhét vào prompt → hàng nghìn token → <b>prefill</b> dài → TTFT cao: 4 096 token mất 0.2–0.42 s so với ~0.05 s cho 16 token.</p></div>
  <div class="card"><h4>💬 Câu trả lời dài</h4><p>Tổng ≈ TTFT + TPOT × (n − 1); 500 token ≈ 23–35 s ở đây. Gần như toàn bộ là <b>decode</b>.</p></div></div>
<p class="lbl" style="margin-top:14px">Hướng xử lý — học ở các chương sau</p>
<div class="grid2">
  <div class="card"><p><b>prefix caching</b> (Ch. 6): dùng lại k, v đã tính của phần đầu prompt giống nhau giữa các request.</p><p><b>chunked prefill</b> (Ch. 7): chia prompt dài thành nhiều đoạn để prefill dần.</p></div>
  <div class="card"><p><b>Giảm thời gian CPU gửi lệnh</b> mỗi bước (Ch. 3).</p><p><b>speculative decoding</b> (Ch. 7): model nhỏ đoán trước vài token, model lớn kiểm tra cùng lúc.</p></div></div>''',
   lead="Mỗi tình huống ứng với một giai đoạn bạn vừa học.",
   take="Prompt dài → TTFT. Output dài → tổng thời gian. Đo đúng giai đoạn trước khi tối ưu.",
   src="Số liệu: lab 3, lab 6, notebook cell 12 · bài giảng mục 8.1")

sd(8, "Nhiều người dùng thì lo VRAM; model chat thì lo định dạng prompt", '''<div class="grid2">
  <div class="card"><h4>👥 Nhiều người, context dài</h4><p>KV cache ăn VRAM: Llama-3.1-8B tốn 1 GiB mỗi người ở 8 192 token.</p>
    <p><b>Hướng:</b> GQA (Phần 5) · <b>KV quantization</b> (Ch. 6): lưu k, v bằng ít bit hơn · <b>PagedAttention</b> (Ch. 9): cấp phát KV cache theo nhu cầu.</p></div>
  <div class="card"><h4>🤖 Model chat</h4><p><b>Instruct</b> = model đã tinh chỉnh để trò chuyện. <b>Chat template</b> = định dạng hội thoại (vai trò, thẻ đặc biệt) model được huấn luyện theo.</p>
    <p>Một câu thô <i>khác</i> (“Thủ đô của Việt Nam là”) → model đoán “ gì” (p = 0.148). Có template: trả lời “Thủ đô của Việt Nam là Hà Nội.”, nhưng prompt dài 7 → 40 token.</p></div></div>''',
   take="Nhiều người → tính VRAM của KV cache. Model chat → luôn kiểm tra chat template được áp dụng.",
   src="Số liệu: notebook cell 7b · bài tập BT1 · bài giảng mục 8.1",
   notes="Notebook cell 7b: câu thô 7 token → ' gì' (0.148) vì model Instruct chỉ 'viết tiếp văn bản'. Bọc bằng tok.apply_chat_template (câu hỏi '…là thành phố nào?') → 40 token. Phần lớn token thêm là system prompt mặc định 'You are Qwen…' và các thẻ <|im_start|>: tốn thêm prefill, một chi phí ẩn khi serving.")

sd(8, "6 hiểu sai hay gặp — và số đo trả lời", '''<table class="myth text">
  <tr><th style="width:44%">❌ Hiểu sai</th><th>✅ Thực tế</th></tr>
  <tr><td>Model sinh cả câu trả lời trong một lần chạy</td><td>Mỗi lần forward chỉ ra phân phối cho <b>1 token</b></td></tr>
  <tr><td>Có KV cache thì lúc nào cũng nhanh hơn</td><td>Prompt 7 token trên laptop này: 0.9–1.1× (lab 2, cell 11)</td></tr>
  <tr><td>Tính KV cache bằng số query head</td><td>Dùng số <b>KV head</b>: Qwen2.5-0.5B là 2, không phải 14</td></tr>
  <tr><td>Có cache rồi thì bước decode nào cũng tốn như nhau</td><td>Mỗi bước vẫn đọc toàn bộ K, V đã cache; chậm dần khi context dài</td></tr>
  <tr><td>“Cache prompt” = “cache câu trả lời”</td><td>Prefix cache dùng lại <b>k, v đã tính</b>; semantic cache trả lại <b>câu trả lời cũ</b> cho câu hỏi có nghĩa giống</td></tr>
  <tr><td>Đo GPU bằng đồng hồ quanh <code>model(...)</code> là đủ</td><td>Phải synchronize, warm-up, lặp nhiều lần, báo median</td></tr></table>''',
   take="Mỗi lần nghi ngờ, quay lại câu hỏi: số đo nói gì?",
   notes="Semantic cache làm ở tầng ứng dụng, không liên quan tới attention.")

sd(8, "Tự kiểm tra: 3 câu — nghĩ ra câu trả lời rồi mới bấm", '''<div class="qa"><b>1.</b> Prompt 6 000 token, output 150 token. Phần nào quyết định thời gian chờ chữ đầu tiên? Phần nào quyết định tổng thời gian? <span class="hint">(bấm)</span>
  <div class="a">Prefill 6 000 token quyết định TTFT. 149 bước decode quyết định phần lớn tổng thời gian.</div></div>
<div class="qa"><b>2.</b> KV cache lưu gì, vì sao không lưu q, và nó đánh đổi cái gì? <span class="hint">(bấm)</span>
  <div class="a">Lưu k, v của mọi token ở mọi layer (chỉ KV head). q cũ không bao giờ dùng lại. Đổi lại: VRAM tăng theo số token × số request.</div></div>
<div class="qa"><b>3.</b> Giới hạn dưới do băng thông là ~2.94 ms/token, sao đo được ~46 ms? <span class="hint">(bấm)</span>
  <div class="a">~98% thời gian mỗi bước là CPU chạy Python và gửi hàng trăm kernel; GPU theo kịp ngay. Nút cổ chai là chi phí launch.</div></div>''',
   lead="Viết câu trả lời ra giấy trước, rồi mới bấm.",
   take="Làm quiz đầy đủ để được chấm và lưu điểm lên trang chủ.", src="Ba câu này cũng là 3 câu tự giải thích ở cuối bài giảng.")

sd(8, "Cả chương trong một hình: prefill, decode, KV cache và cách đo", IMG("fig7_concept_map.svg", "concept map chương 1", 470),
   READ("Đọc theo mũi tên từ trên xuống: Request → Prefill → Decode.",
        "Prefill tạo KV cache và quyết định TTFT. Decode đọc + ghi thêm KV cache, mỗi bước gọi sampling, quyết định TPOT.",
        "Khung xanh ngọc VRAM: công thức KV cache. Khung dài dưới cùng (“Đo đúng TTFT và TPOT”): cách đo.") +
   '<p>Thử che hình lại và tự vẽ lại từ trí nhớ: đó là cách kiểm tra mình đã nắm chương.</p>',
   take="Prefill (song song, TTFT) → decode (tuần tự, TPOT) → KV cache nối hai giai đoạn và ăn VRAM.", cols="fig")

sd(8, "5 điều phải nhớ", '''<div class="calc">
  <div class="r"><span class="num">1</span><p><b>1 lần forward = 1 token mới.</b> Câu trả lời N token ≈ N lần chạy model.</p></div>
  <div class="r"><span class="num">2</span><p><b>Prefill</b> xử lý cả prompt song song → quyết định <b>TTFT</b> (chờ chữ đầu).</p></div>
  <div class="r"><span class="num">3</span><p><b>Decode</b> sinh tuần tự vì autoregressive → quyết định <b>TPOT</b> (khoảng giữa 2 token).</p></div>
  <div class="r"><span class="num">4</span><p><b>KV cache</b> = 2 × layer × KV head × head_dim × byte × token — đổi VRAM lấy tính toán.</p></div>
  <div class="r"><span class="num">5</span><p><b>Đo trước, tối ưu sau:</b> synchronize, warm-up, median, ghi điều kiện. Trên laptop này, nút cổ chai của decode là CPU gửi lệnh (98%).</p></div></div>''',
   take="LLM sinh từng token, nên mọi tối ưu inference xoay quanh làm mỗi bước decode rẻ hơn và quản lý KV cache tốt hơn.")

S.append(annotate('''<section class="slide sd"><div class="crumb"><span>Chương 1 · <b>Tổng kết</b></span><span>Phần 8/8</span></div>
<h2>Bạn đã nắm Chương 1 chưa? Đánh dấu những việc bạn làm được</h2>
<div class="row">
  <div class="col ck" style="flex:1.4">
    <label><input type="checkbox"><span>1. Kể lại đường đi của một request: chữ → token id → vector → 24 layer → logits → token mới, kèm shape</span></label>
    <label><input type="checkbox"><span>2. Giải thích vì sao inference phải sinh từng token một, và khác training ở đâu</span></label>
    <label><input type="checkbox"><span>3. Phân biệt prefill và decode: cái nào song song, cái nào quyết định TTFT, cái nào quyết định tốc độ sinh</span></label>
    <label><input type="checkbox"><span>4. Giải thích KV cache: lưu gì, vì sao không lưu q, đổi lại cái gì — và tự tính dung lượng từ config.json</span></label>
    <label><input type="checkbox"><span>5. Tự viết vòng lặp sinh token và đo thời gian trên GPU cho đúng</span></label>
  </div>
  <div class="col"><p class="lbl">Bước tiếp theo</p>
    <a class="card" href="lab/ch01_lab.html" style="display:block;margin-bottom:10px;text-decoration:none;color:var(--ink)"><b>1. Notebook</b> — chạy từng cell trên laptop</a>
    <a class="card" href="quiz.html" style="display:block;margin-bottom:10px;text-decoration:none;color:var(--ink)"><b>2. Quiz 19 câu</b> — cần ≥ 80%</a>
    <a class="card" href="lecture.html#s11" style="display:block;margin-bottom:10px;text-decoration:none;color:var(--ink)"><b>3. 3 câu tự giải thích</b> — gửi để được chấm</a>
    <a class="card" href="../../index.html" style="display:block;text-decoration:none;color:var(--ink)"><b>→ Chương 2</b>: GPU, VRAM và quản lý bộ nhớ</a></div>
</div>
<aside class="notes">Các ô tick được lưu trong trình duyệt (localStorage). 5 mục trùng đúng 5 mục tiêu ở slide 'Học xong chương này'. Chương chỉ được đánh dấu hoàn thành khi làm xong notebook, quiz ≥ 80% và 3 câu tự giải thích đạt.</aside></section>'''))


page = f'''<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Slide Chương 1 — Bản chất của LLM inference</title>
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
