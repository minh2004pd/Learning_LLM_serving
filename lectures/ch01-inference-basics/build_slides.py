"""Sinh slides.html cho Chương 1 theo storyboard.md + design-system.

  uv run python lectures/ch01-inference-basics/build_slides.py

Output trong slide code được đọc thẳng từ lab/ch01_lab.ipynb (đã chạy) để luôn khớp số thật.
"""
import html, json, pathlib, re

CH = pathlib.Path(__file__).resolve().parent
NB = json.load(open(CH / "lab/ch01_lab.ipynb"))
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
 "Decoder-only": "kiến trúc Transformer chỉ gồm khối decoder, sinh chữ từ trái sang phải", "self-attention": "phép tính cho mỗi token lấy thông tin từ các token trước nó",
 "MLP": "mạng vài lớp tuyến tính, biến đổi riêng từng token", "embedding": "bảng tra: mỗi token id → một vector số", "logits": "điểm số thô cho từng token trong từ điển; cao → dễ được chọn",
 "LM head": "lớp cuối: biến vector thành logits có số chiều bằng từ điển", "softmax": "biến điểm số thành xác suất (dương, tổng = 1)", "kernel": "một hàm chạy trên GPU",
 "synchronize": "bắt CPU chờ GPU làm xong trước khi đọc đồng hồ", "warm-up": "chạy thử vài lần trước khi đo để bỏ chi phí khởi tạo", "median": "giá trị ở giữa khi xếp các lần đo; ít bị ảnh hưởng bởi lần đo bất thường",
 "prefill": "giai đoạn xử lý cả prompt trong 1 lần forward", "Prefill": "giai đoạn xử lý cả prompt trong 1 lần forward", "decode": "giai đoạn sinh từng token, mỗi lần forward 1 token", "Decode": "giai đoạn sinh từng token, mỗi lần forward 1 token",
 "KV cache": "vùng nhớ GPU giữ K,V của mọi token đã xử lý ở mọi layer", "TTFT": "Time To First Token: thời gian chờ chữ đầu tiên", "TPOT": "Time Per Output Token: khoảng cách giữa 2 token liên tiếp",
 "forward": "một lần chạy dữ liệu qua toàn bộ model", "greedy": "luôn chọn token có xác suất cao nhất", "Greedy": "luôn chọn token có xác suất cao nhất", "temperature": "số T chia logits trước softmax; nhỏ → nhọn, lớn → phẳng",
 "batching": "gộp nhiều request vào cùng một lần forward", "PagedAttention": "kỹ thuật của vLLM: chia KV cache thành block cố định, cấp phát theo nhu cầu", "projection": "phép nhân ma trận tạo q, k, v hoặc đổi chiều vector",
 "quantize": "lưu số bằng ít bit hơn (vd 16 → 8/4 bit) để giảm bộ nhớ", "activation": "kết quả trung gian của các lớp, chỉ giữ tạm khi chạy", "MHA": "multi-head attention: mỗi query head có K,V riêng",
 "MQA": "multi-query attention: mọi query head dùng chung 1 cặp K,V", "GQA": "grouped-query attention: mỗi nhóm query head dùng chung 1 cặp K,V", "CUDA Graphs": "ghi lại chuỗi kernel rồi phát lại bằng 1 lệnh, giảm chi phí launch",
 "torch.compile": "trình biên dịch của PyTorch: gộp nhiều phép thành ít kernel hơn", "prefix caching": "dùng lại K,V của phần đầu prompt giống nhau giữa các request", "Prefix cache": "dùng lại K,V của phần đầu prompt giống nhau giữa các request",
 "chunked prefill": "chia prompt dài thành nhiều đoạn để prefill dần", "speculative decoding": "model nhỏ đoán trước vài token, model lớn kiểm tra cùng lúc", "KV quantization": "lưu KV cache bằng ít bit hơn",
 "chat template": "định dạng hội thoại (vai trò, thẻ đặc biệt) mà model chat được huấn luyện", "Instruct": "model đã được tinh chỉnh để làm theo hướng dẫn / trò chuyện", "semantic cache": "trả lại câu trả lời cũ cho câu hỏi có nghĩa tương tự",
 "BF16": "kiểu số thực 16 bit (2 byte)", "VRAM": "bộ nhớ riêng của GPU (6 GB trên máy này)", "head_dim": "số chiều của vector q, k, v trong mỗi head", "KV head": "số cặp K,V mỗi layer (GQA: ít hơn số query head)",
 "autoregressive": "tự hồi quy: token mới dựa trên mọi token trước, kể cả token vừa sinh", "Autoregressive": "tự hồi quy: token mới dựa trên mọi token trước, kể cả token vừa sinh", "Tokenizer": "chương trình (CPU) cắt chữ thành token và đổi thành số",
 "layer": "một tầng (block) của Transformer", "query head": "head có vector q riêng (câu hỏi riêng); Qwen2.5-0.5B có 14", "Query head": "head có vector q riêng (câu hỏi riêng); Qwen2.5-0.5B có 14", "eager": "PyTorch chạy từng phép một, Python gửi từng kernel", "OOM": "out of memory: hết bộ nhớ", "SDPA": "scaled dot-product attention: hàm attention tối ưu sẵn của PyTorch", "hook": "hàm PyTorch tự gọi khi một lớp chạy xong, để xem đầu ra bên trong", "uptraining": "huấn luyện thêm checkpoint có sẵn sau khi đổi kiến trúc", "repeat_kv": "hàm Transformers cho mỗi KV head phục vụ n_rep query head", "n_rep": "số query head mà 1 KV head phục vụ (14 ÷ 2 = 7)", "head": "một bản attention chạy trên vector nhỏ (64 số); nhiều head chạy song song", "softmax(q·k/√64)": "điểm q·k chia √head_dim rồi softmax → trọng số, tổng = 1", "RoPE": "Rotary Position Embedding: xoay q, k theo vị trí", "induction": "quy tắc [A][B] … [A] → [B]: gặp lại A thì nhìn token đã đứng sau A", "previous-token head": "head mà mỗi token chủ yếu nhìn token ngay trước", "đối chứng": "phép thử giống hệt nhưng đổi đúng 1 thứ, để so sánh", "one-hot": "vector toàn 0, chỉ một số 1 ở vị trí token id", "residual": "đầu ra mỗi khối được CỘNG vào vector đang đi qua, không thay thế", "logit lens": "đưa vector giữa chừng qua norm cuối + LM head xem nó đang đoán gì", "checkpoint": "file trọng số đã huấn luyện của model", "attention sink": "nhiều head dồn trọng số vào token đầu tiên dù nó không quan trọng về nghĩa", "Tắt head": "đặt đầu ra của head về 0 rồi đo lại — thí nghiệm nhân quả",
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

# 1 ─ title
S.append('''<section class="slide title">
  <div class="kicker">LLM Inference &amp; Serving Engineering · Chương 1</div>
  <h1>Bản chất của<br>LLM inference</h1>
  <p class="mute" style="font-size:22px">Một request đi qua model như thế nào — và vì sao nó chậm ở chỗ nó chậm.</p>
  <p class="q">❓ Vì sao chatbot luôn hiện chữ ra từng chút một, thay vì cả câu trả lời cùng lúc?</p>
  <aside class="notes">Câu hỏi mở đầu là sợi chỉ xuyên suốt chương. Đến slide 6–12 bạn sẽ trả lời được: mỗi lần chạy model chỉ cho ra một token, và token sau phụ thuộc token trước. Phím N để bật/tắt ghi chú này; ← → để chuyển slide.</aside>
</section>''')

# 2 ─ problem
slide("problem", "Vấn đề", "Chữ đầu tiên đến nhanh, nhưng cả câu trả lời thì rất chậm",
      IMG("fig0_streaming.svg", "token hiện ra theo thời gian", 380) +
      '<p style="font-size:20px;margin-top:8px">Trên laptop này: chờ chữ đầu khoảng <b>0.05 s</b>, nhưng 500 token cần <b>23–35 s</b> (= 500 × 46–71 ms). Phần chậm nằm ở việc <b class="blue">sinh từng token một</b>.</p>',
      "Số đo thật trên RTX 3060 Laptop, model Qwen2.5-0.5B-Instruct, BF16, 1 request. TTFT ≈ 51–57 ms là thời gian prefill prompt 16 token (lab 3: 57.4 ms; notebook cell 12: 50.6 ms). TPOT 46–71 ms là khoảng giữa hai token ở giai đoạn decode (lab 3: 54.6–70.7 ms; lab 5: 45.6 ms; cell 12: 45.7–49.1 ms) — dao động giữa các lần chạy là bình thường trên laptop. 500 token: 500 × 45.7 ms ≈ 22.9 s đến 500 × 70.7 ms ≈ 35.4 s. Model nhỏ (0.5B) nên đây là trường hợp nhanh; model lớn hơn còn chậm hơn.",
      "Số đo: lab/03_prefill_vs_decode.py, lab/05_overhead_probe.py, notebook cell 12 · token = mảnh chữ model xử lý; " + T("TTFT", "Time To First Token: thời gian chờ chữ đầu tiên") + " / " + T("TPOT", "Time Per Output Token: khoảng cách giữa 2 token liên tiếp"))

# 3 ─ objectives
slide("concept", "Mục tiêu", "Sau chương này bạn làm được 5 việc", '''
<div class="steps" style="gap:12px">
  <div class="step"><span class="num">1</span><span><b>Kể lại đường đi của 1 request:</b> text → token → embedding → các block → logits → chọn token, kèm shape tensor.</span></div>
  <div class="step"><span class="num">2</span><span><b>Giải thích vì sao inference phải sinh tuần tự</b>, khác training ở đâu.</span></div>
  <div class="step"><span class="num">3</span><span><b>Phân biệt prefill và decode:</b> cái nào song song, cái nào quyết định TTFT, cái nào quyết định TPOT.</span></div>
  <div class="step"><span class="num">4</span><span><b>Giải thích và tự tính KV cache</b> từ config.json; biết khi nào nó giúp nhanh hơn.</span></div>
  <div class="step"><span class="num">5</span><span><b>Tự viết vòng sinh token và đo đúng</b> trên GPU (synchronize, warm-up, median).</span></div>
</div>''', "5 mục tiêu này trùng với mục 1.2 của bài giảng và checklist tự đánh giá ở slide cuối. Mỗi mục ứng với một phần thực hành trong notebook ch01_lab.ipynb và một nhóm câu trong quiz.")

# 4 ─ prerequisites
slide("concept", "Kiến thức nền", "4 điều cần nhớ trước khi đi tiếp", '''
<div class="grid2">
  <div class="card"><h4>① Decoder-only Transformer</h4><p>Model là <b>N block giống nhau</b> xếp chồng; mỗi block = self-attention + MLP. Qwen2.5-0.5B có 24 block.</p></div>
  <div class="card"><h4>② Attention bằng q, k, v</h4><p>Mỗi token tạo 3 vector: <b>q</b> (đang tìm gì), <b>k</b> (nhãn của mình), <b>v</b> (nội dung). Điểm = q·k → softmax → trung bình có trọng số của các v. Thật ra chia thành nhiều <b>head</b> (slide 13–20).</p></div>
  <div class="card"><h4>③ Softmax</h4><p>Biến danh sách điểm số thành <b>xác suất</b>: mọi giá trị dương và tổng bằng 1.</p></div>
  <div class="card"><h4>④ GPU chạy bất đồng bộ</h4><p>CPU gửi lệnh tính (gọi là <b>kernel</b>) cho GPU rồi chạy tiếp ngay, không chờ. Muốn đo đúng phải chờ GPU xong (<code>synchronize</code>).</p></div>
</div>''',
      "Chưa chắc phần ②? Xem video 3Blue1Brown 'Attention in transformers, step-by-step' (~26 phút) hoặc 'The Illustrated Transformer' của Jay Alammar. Phần ④ là lý do của rất nhiều số đo sai khi mới làm benchmark — PyTorch docs: CUDA semantics, Asynchronous execution.",
      'Học thêm: <a href="https://www.youtube.com/watch?v=eMlx5fFNoYc">3Blue1Brown — Attention</a> · <a href="https://jalammar.github.io/illustrated-transformer/">Illustrated Transformer</a> · <a href="https://docs.pytorch.org/docs/stable/notes/cuda.html#asynchronous-execution">PyTorch: asynchronous execution</a>')

# 5 ─ training vs inference
slide("compare", "Nền tảng", "Inference khác training: đáp án chưa có, phải tự sinh dần", '''
<table>
  <tr><th style="width:24%"></th><th>Training</th><th>Inference</th></tr>
  <tr><td>Đầu vào</td><td>Cả câu đáp án có sẵn</td><td>Chỉ có prompt</td></tr>
  <tr><td>Tính toán</td><td>Forward + backward + cập nhật weights</td><td>Chỉ forward (chạy xuôi qua model)</td></tr>
  <tr><td>Song song theo token</td><td class="good">Toàn bộ chuỗi cùng lúc</td><td>Prompt: có · Phần output: <b class="red">không — từng token</b></td></tr>
  <tr><td>Bộ nhớ chính</td><td>Weights + gradient + optimizer state</td><td>Weights + <b class="teal">KV cache</b> + activation tạm</td></tr>
  <tr><td>Quan tâm</td><td>Loss giảm, thời gian train</td><td>Thời gian chờ, số người phục vụ được, chi phí</td></tr>
</table>
<div class="callout" style="margin-top:14px">Hầu hết kỹ thuật trong khóa học (KV cache, batching, PagedAttention…) tồn tại để xử lý hệ quả của việc <b>sinh tuần tự</b>.</div>''',
      "Khi training dùng teacher forcing: đưa chuỗi đáp án thật làm đầu vào ở mọi vị trí, nên mọi vị trí được tính song song. Khi inference không có đáp án, token sinh ra ở bước t trở thành đầu vào của bước t+1. Activation tạm = kết quả trung gian của các lớp, chỉ cần giữ trong lúc chạy.")

# 6 ─ pipeline
slide("figure", "Cơ chế", "Một lần forward chỉ cho ra phân phối của 1 token tiếp theo",
      IMG("fig1_pipeline.svg", "pipeline", 330) + '''
<div class="grid3" style="margin-top:6px">
  <div class="card"><p><span class="num">1</span><b>Tokenizer</b> (CPU): chữ → số nguyên (token id).</p></div>
  <div class="card"><p><span class="num">2</span><b>24 block</b> biến đổi vector; shape giữ nguyên <code>(1, n, 896)</code>.</p></div>
  <div class="card"><p><span class="num">3</span><b>LM head</b> → <b>logits</b> (điểm cho 151 936 token) → chỉ dùng hàng cuối.</p></div>
</div>''',
      "Forward = một lần chạy dữ liệu từ đầu vào qua toàn bộ model. Logits = điểm số thô cho từng token trong từ điển (vocab); điểm cao → dễ được chọn. Model trả logits cho mọi vị trí (n hàng), nhưng khi sinh văn bản chỉ hàng cuối được dùng. Câu trả lời 500 token ≈ 500 lần forward. Shape lấy từ config Qwen2.5-0.5B-Instruct: hidden 896, vocab 151 936.",
      "Config: Qwen2.5-0.5B-Instruct (hidden_size 896, 24 layer, vocab 151 936) · n = số token đầu vào")

# 7 ─ autoregressive
chain = cell_out("def generate_no_cache(").splitlines()
chain_html = "".join(f'<div class="step"><span class="num">{i + 1}</span><span class="mono">{E(l.split(":", 1)[1].strip())}</span></div>' for i, l in enumerate(chain))
lab8 = (CH / "results/lab8_embedding.txt").read_text()
assert "27.6%" in lab8 and "' Tuesday' 0.76" in lab8, "chạy lab/08_embedding.py trước"
slide("concept", "Cơ chế · Embedding", "Id chỉ là số thứ tự — tra bảng để lấy vector đã học", '''
<div class="row">
  <div class="col" style="flex:1.1">
    <p><b>Vì sao tra bảng?</b> Id 59735 là “ của”, id 59736 là “irez”: số gần nhau, nghĩa chẳng liên quan. Model cần một <b>vector</b>: bảng 151 936 hàng × 896 số, học khi train. Lấy hàng thứ id = tra bảng.</p>
    <p>Tra bảng = one-hot × ma trận (lab kiểm tra: giống hệt), chỉ nhanh hơn.</p>
    <p><b>Ở đâu?</b> Nằm sẵn trong checkpoint: <code>embed_tokens</code>, 136M tham số ≈ 27.6% model. Phải đi đúng cặp với tokenizer. Không phải “embedding model” của RAG.</p>
  </div>
  <div class="col">
    <p class="lbl">Bảng học được gì? Hàng gần nhau nhất (cos)</p>
    <table><tr><th>token</th><th>gần nhất</th></tr>
    <tr><td>Monday</td><td>Tuesday 0.76 · Wednesday 0.71</td></tr>
    <tr><td>Paris</td><td>巴黎 0.65 · France 0.45</td></tr>
    <tr><td>seven</td><td>six 0.76 · eight 0.75</td></tr></table>
    <div class="callout teal" style="margin-top:10px">Không ai dạy “thứ Hai giống thứ Ba” — bảng tự thành như vậy khi huấn luyện (giải thích phổ biến: hay đứng trong ngữ cảnh giống nhau; lab không kiểm tra).</div>
  </div>
</div>''',
      "Token id chỉ là chỉ số trong từ điển, không mang nghĩa. Embedding là ma trận học được cùng toàn bộ model; hàng i là vector của token i. Tra bảng tương đương nhân one-hot với ma trận. Bảng nằm trong checkpoint (model.embed_tokens.weight), chiếm 27.6% tham số của Qwen2.5-0.5B vì vocab rất lớn. Đổi tokenizer thì id trỏ sai hàng. Khác hẳn embedding model dùng cho tìm kiếm trong RAG. Số: lab 8 mục 1–3.",
      "Số đo: lab/08_embedding.py mục 1–3")

slide("figure", "Cơ chế · Embedding", "Tra bảng → cộng dần qua 24 layer → so với chính bảng để ra id",
      '<div class="fig"><img src="assets/dark/fig11a_slide_flow.svg" alt="embedding qua residual stream tới LM head" style="max-height:470px"></div>',
      "Vector ban đầu chỉ biết ‘tôi là token nào’ — chưa có ngữ cảnh, chưa có vị trí (RoPE thêm vị trí bên trong attention). Mỗi layer đọc vector qua RMSNorm rồi CỘNG kết quả vào (residual, pre-norm): h = h + attention(norm(h)); h = h + MLP(norm(h)). Về lại id: RMSNorm cuối → LM head; ở Qwen2.5-0.5B LM head là CÙNG bảng embedding (tie_word_embeddings), nên logit = vector cuối · hàng của token (tích vô hướng). Serving: tra bảng rẻ (896 số), LM head đắt (136M tham số, 151 936 logits mỗi vị trí) → chỉ tính ở vị trí cuối.",
      'Lab 8 mục 1, 2, 7 · <a href="https://arxiv.org/abs/1512.03385">He et al. 2015 (residual)</a> · <a href="https://arxiv.org/abs/1608.05859">Press &amp; Wolf 2017 (tied embedding)</a>')

slide("figure", "Số đo · Embedding", "Qua 24 layer: cùng token khác dần, vector dài ra",
      '<div class="fig"><img src="assets/dark/fig11b_slide_data.svg" alt="số đo lab 8 qua các layer" style="max-height:480px"></div>',
      "① ' bank' trong 'river bank' và 'money in the bank' (cùng vị trí 6): cos 1.00 ở embedding, thấp nhất 0.46 ở layer 6, 0.79 sau 23 layer → vector đã mang thông tin từ các token khác; có phân biệt nghĩa hay không thì lab chưa kiểm tra. ② ' của': độ dài 0.3 → 84.9 sau 23 layer, giống embedding ban đầu chỉ còn gần 0 → phần cộng thêm lấn át (layer 24 đã qua norm cuối nên không vẽ). ③ logit lens (prompt này, các layer đã thử): sau 0 layer ra chính ' của' vì LM head dùng chung bảng; giữa chừng vô nghĩa; chỉ cuối mới ra ' Việt' 0.58. Logit lens được biết là dễ vỡ (Belrose et al. 2023).",
      "Số đo: lab/08_embedding.py mục 4–6 · results/lab8_embedding.txt")

slide("concept", "Cơ chế", "Autoregressive: bước sau cần token mà bước trước vừa chọn", f'''
<div class="row">
  <div class="col"><div class="formula">P(y₁…y_T | x) = Π<sub>t</sub> P(y<sub>t</sub> | x, y₁…y<sub>t−1</sub>)</div>
    <p style="font-size:19px">x = prompt · y<sub>t</sub> = token output thứ t · Π = nhân lần lượt các xác suất.</p>
    <p>Muốn tính token thứ t phải biết token 1…t−1 → <b class="red">không thể làm các bước cùng lúc</b>.</p>
    <p class="mute" style="font-size:18px">GPU vẫn song song <i>bên trong</i> mỗi bước (theo chiều vector, head, nhiều request) — chỉ các bước là nối tiếp.</p></div>
  <div class="col"><p class="lbl">Output thật (notebook cell 8, không cache)</p><div class="steps">{chain_html}</div></div>
</div>''',
      "Autoregressive = tự hồi quy: mỗi token mới được sinh dựa trên tất cả token trước, kể cả token model vừa sinh. Chuỗi bên phải là output thật: không có cache nên đầu vào dài thêm 1 mỗi bước: (1,7) → (1,8) → (1,9) → (1,10).",
      "Ví dụ: prompt “Hà Nội là thủ đô của” (7 token) · input (1, n) = 1 chuỗi gồm n token")

# 8 ─ prefill vs decode
slide("figure", "Cơ chế", "Prefill xử lý cả prompt một lần; decode sinh từng token",
      IMG("fig2_prefill_decode.svg", "prefill decode", 330) + '''
<div class="grid2" style="margin-top:6px">
  <div class="card"><p><b class="blue">Prefill</b> quyết định <b>TTFT</b> — thời gian chờ chữ đầu tiên. Prompt càng dài, càng lâu.</p></div>
  <div class="card"><p><b class="blue">Decode</b> quyết định <b>TPOT</b> — khoảng cách giữa 2 token. Output càng dài, tổng thời gian càng lâu.</p></div>
</div>''',
      "Định nghĩa theo NVIDIA NIM benchmarking docs: TTFT = thời gian từ lúc gửi request tới token đầu tiên; ITL (inter-token latency) = thời gian trung bình giữa các token liên tiếp, còn gọi là TPOT. Ước tính tổng: E2E ≈ TTFT + TPOT × (số token output − 1). Thực tế TTFT còn cộng thời gian chờ hàng đợi khi server bận. Về nguyên lý prefill thường bận tính toán, decode thường bận đọc bộ nhớ — nhưng trên laptop này còn một yếu tố khác (slide 32).",
      'Định nghĩa: <a href="https://docs.nvidia.com/nim/benchmarking/llm/metrics">NVIDIA NIM — LLM benchmarking metrics</a>')


# 9b ─ HEADS (4 slide): head là gì → 14 query head / 2 KV head → code → MHA/GQA/MQA
segs = "".join(f'<span style="flex:1;background:{"#3478F6" if h < 7 else "#A855F7"};color:#fff;text-align:center;font:13px/38px var(--mono);border-right:1px solid #14243A">q{h}</span>' for h in range(14))
slide("concept", "Cơ chế · Head", "Attention được chia thành nhiều head nhỏ chạy song song", f'''
<div class="row">
  <div class="col" style="flex:1.15">
    <p><b>Head</b> = một bản attention hoàn chỉnh nhưng chạy trên vector <b>nhỏ hơn</b>. Qwen2.5-0.5B chia vector 896 số của mỗi token thành <b>14 head × 64 số</b> (64 = <code>head_dim</code>).</p>
    <p><b>Vì sao nhiều head?</b> Mỗi head có trọng số riêng nên học chú ý tới một kiểu quan hệ khác. Head học gì là do huấn luyện quyết định — số đo thật ở cuối phần head (sau GQA).</p>
    <p>Thiết kế gốc (MHA): mỗi head có cả q, k, v riêng. Model mới cho nhiều head <b>dùng chung</b> k, v, nên đếm riêng: <b>query head</b> (có q riêng): 14 · <b>KV head</b> (cặp k, v): chỉ <b>2</b>.</p>
  </div>
  <div class="col">
    <p class="lbl">Vector q của 1 token: 896 = 14 × 64</p>
    <div style="display:flex;border-radius:8px;overflow:hidden;border:1px solid var(--line)">{segs}</div>
    <p class="lbl" style="margin-top:16px">k và v của 1 token: 128 = 2 × 64</p>
    <div style="display:flex;gap:10px"><div class="card" style="flex:1;border-color:#3478F6;text-align:center"><b>KV head 0</b><br><span style="font-size:16px">dùng bởi q0–q6</span></div><div class="card" style="flex:1;border-color:#A855F7;text-align:center"><b>KV head 1</b><br><span style="font-size:16px">dùng bởi q7–q13</span></div></div>
    <div class="callout teal" style="margin-top:14px">7 query head dùng chung 1 cặp K,V → đây là <b>GQA</b> (grouped-query attention).</div>
  </div>
</div>''',
      "Vaswani et al. 2017, mục 3.2.2: multi-head attention cho phép model cùng lúc lấy thông tin từ nhiều không gian biểu diễn con ở nhiều vị trí. Số head lấy từ config.json: num_attention_heads = 14, num_key_value_heads = 2, hidden_size = 896 → head_dim = 896 ÷ 14 = 64.",
      'Nguồn: <a href="https://arxiv.org/abs/1706.03762">Vaswani et al. 2017 (mục 3.2.2)</a> · config Qwen2.5-0.5B-Instruct')

slide("figure", "Cơ chế · Head", "14 query head, chỉ 2 KV head: 7 head đọc chung 1 cặp K,V",
      IMG("fig8_heads.svg", "14 query head 2 KV head", 540),
      "Đọc hình từ trái sang phải: hidden 896 số → 3 phép chiếu. q_proj tạo 14 query head (14 × 64); k_proj và v_proj chỉ tạo 2 KV head (2 × 64 = 128). Query head h dùng KV head j = ⌊h ÷ 7⌋ (7 = n_rep, số query head mỗi KV head phục vụ). Mỗi head tính attention riêng ra 64 số; nối 14 × 64 = 896 rồi o_proj. Chỉ k, v của 2 KV head được lưu vào KV cache: (1, 2, số token, 64) mỗi layer.",
      "Shape: notebook cell 9b · ánh xạ ⌊h ÷ 7⌋: repeat_kv (Transformers v5.27.1) và enable_gqa (PyTorch SDPA)")

o9b = cell_out("model.model.layers[0].self_attn")
slide("code", "Code · Notebook cell 9b", "Nhìn tận mắt: k_proj chỉ có 128 hàng = 2 KV head × 64", f'''
<p style="font-size:19px;margin:-6px 0 10px"><b>Mục tiêu:</b> kiểm chứng số query head, số KV head trên model thật.</p>
<div class="codegrid" style="grid-template-columns:.72fr 1.48fr">
  <div><p class="lbl">Code chính</p><pre>{code("att.k_proj.weight.shape   # (out, in)" + chr(10) + "# hook: tensor đầu ra thật của q/k/v_proj" + chr(10) + "q = out[\"q_proj\"].view(1, 7, -1, 64).transpose(1, 2)" + chr(10) + "k = out[\"k_proj\"].view(1, 7, -1, 64).transpose(1, 2)" + chr(10) + "# ánh xạ: gọi đúng hàm của thư viện" + chr(10) + "repeat_kv(idx_kv_head, 7)")}</pre>
    <p class="lbl" style="margin-top:12px">Nhận xét</p><p style="font-size:18px">q: 14 head; k, v: 2 head. KV cache lưu (1, 2, số token, 64) — khớp cell 9–10.</p></div>
  <div><p class="lbl">Output thật</p><pre class="out" style="font-size:14px">{E(o9b)}</pre></div>
</div>''',
      "Trọng số nn.Linear trong PyTorch có shape (out, in). k_proj (128, 896): nhận 896 số, ra 128 số = 2 KV head × 64. Shape q, k sau khi tách head được đọc từ tensor thật bằng đúng phép view/transpose của mã nguồn (modeling_qwen2.py dòng 199–201). Bảng ánh xạ là kết quả gọi hàm repeat_kv của Transformers lên tensor [0, 1].",
      "Notebook: lab/ch01_lab.ipynb, cell 9b · mã nguồn: transformers v5.27.1 modeling_qwen2.py dòng 130, 177–184")

slide("compare", "So sánh", "MHA, GQA, MQA: càng ít KV head, KV cache càng nhỏ",
      IMG("fig9_mha_gqa_mqa.svg", "MHA GQA MQA", 375) + '''
<div class="grid2" style="margin-top:8px">
  <div class="callout teal">Qwen2.5-0.5B: MHA cần 14 KV head → 2 (K,V) × 24 layer × 14 KV head × 64 × 2 byte = <b>84 KiB</b>/token; GQA 2 KV head → <b>12 KiB</b>: nhỏ hơn <b>7 lần</b>.</div>
  <div class="callout warn">Mỗi query head vẫn có q riêng → vẫn “hỏi” khác nhau. Sửa config không đổi được số KV head (trọng số sai shape); paper GQA gộp K,V rồi huấn luyện thêm ~5%.</div>
</div>
<a class="card" href="interactive/gqa-heads.html" target="_blank" style="display:block;margin-top:10px;text-decoration:none;color:var(--ink);font-size:17px"><b class="blue">▶ Mô phỏng query head ↔ KV head</b> — bấm từng head, đổi số KV head</a>''',
      "MHA: Vaswani 2017. MQA: Shazeer 2019 (Fast Transformer Decoding: One Write-Head is All You Need). GQA: Ainslie 2023 — chất lượng gần MHA, tốc độ gần MQA; paper chuyển checkpoint MHA sang GQA bằng cách gộp (lấy trung bình) K,V head mỗi nhóm rồi huấn luyện thêm (uptraining) ~5% compute ban đầu; chỉ mô tả chiều giảm số KV head. 84 KiB = 86 016 byte; 12 KiB = 12 288 byte; 86 016 ÷ 12 288 = 7.",
      'Nguồn: <a href="https://arxiv.org/abs/1911.02150">Shazeer 2019 (MQA)</a> · <a href="https://arxiv.org/abs/2305.13245">Ainslie 2023 (GQA)</a>')

# 9 ─ no cache problem
lab7 = (CH / "results/lab7_heads.txt").read_text()
assert "0.85" in lab7 and "0.12" in lab7 and "2/4" in lab7, "chạy lab/07_head_patterns.py trước"
slide("concept", "Số đo · Head", "Ô màu = trọng số: chỉ dùng q và k, chưa có v", '''
<div class="row">
  <div class="col" style="flex:1.05">
    <p><b>Bước 1 — trọng số</b> (số được tô màu): q của token đang xét · k của từng token trước nó và chính nó, chia √64 (để softmax không quá “cứng”), rồi softmax → các số dương, cộng lại = 1.</p>
    <p><b>Bước 2 — nội dung:</b> nhân v của từng token với trọng số, rồi cộng lại = đầu ra của head.</p>
    <p>“Nhìn token i nhiều” = v của token i được nhân hệ số lớn.</p>
    <div class="callout teal">Lab 7 tự tính lại bước 1 từ q_proj, k_proj và RoPE → khớp hoàn toàn với số model trả ra.</div>
  </div>
  <div class="col">
    <p class="lbl">Head L19H4, token đang xét: “are”</p>
    <table><tr><th>token</th><th>q·k/√64</th><th>trọng số</th></tr>
    <tr><td>The</td><td>1.00</td><td>0.17</td></tr><tr><td><b>keys</b></td><td><b>1.94</b></td><td><b>0.42</b></td></tr>
    <tr><td>to</td><td>0.48</td><td>0.10</td></tr><tr><td>the · old · wooden</td><td>−2.58 · −2.44 · −1.26</td><td>0.00 · 0.01 · 0.02</td></tr>
    <tr><td>cabinet</td><td>0.73</td><td>0.13</td></tr><tr><td>are (chính nó)</td><td>0.95</td><td>0.16</td></tr></table>
    <p style="font-size:17px;margin-top:8px">Điểm chỉ hơn 1.21, nhưng softmax cho “keys” gấp ≈ 3 lần “cabinet” (e<sup>1.21</sup> ≈ 3.4).</p>
  </div>
</div>''',
      "Câu hỏi hay gặp: màu trong heatmap là q·k hay có cả v? Chỉ q và k (đã xoay bằng RoPE), chia √64 rồi softmax. v không tham gia vào trọng số; v là thứ được lấy về theo trọng số đó. Số trong bảng: lab 7 mục 5.",
      "Số đo: lab/07_head_patterns.py mục 5 · results/lab7_heads.txt")

slide("figure", "Số đo · Head", "3 head thật của Qwen2.5-0.5B, 3 kiểu nhìn khác nhau",
      IMG("fig10_head_patterns.svg", "heatmap trọng số attention thật của 3 head", 560),
      "Cách đọc: hàng = token đang xét, cột = token được nhìn, ô càng sáng trọng số càng lớn. ① L8H7: ô sáng nằm ngay dưới đường chéo = nhìn token ngay trước. ② L9H13: lần 1 chưa có gì để chép → đổ vào token đầu; lần 2 mỗi từ nhìn từ đã đứng sau nó lần trước (chair → music 0.99). ③ L19H4: are nhìn keys 0.42 hơn cabinet 0.13 — nhưng đây là ví dụ chưa chắc chắn (slide sau). 3 head này được chọn ra từ 336 head; phần lớn head khác trông lộn xộn.",
      'Số đo: lab 7 · <a href="interactive/attention-heads.html">mô phỏng 336 head</a>')

slide("concept", "Vì sao", "Vì sao mỗi head nhìn như vậy?", '''
<div class="grid3">
  <div class="card"><h4>① Token trước — rõ ràng</h4><p><b>Thấy:</b> 0.85 vào token ngay trước (TB mọi head: 0.10).</p><p><b>Vì sao:</b> chuỗi token vô nghĩa vẫn 0.89–0.92 → dựa vào <b>vị trí</b>, không dựa vào nghĩa. (Suy luận: RoPE làm q·k phụ thuộc khoảng cách.)</p><p><b>Để làm gì</b> (suy luận): biết token bên trái là gì — có ích khi một từ bị cắt thành nhiều mảnh.</p></div>
  <div class="card"><h4>③ Chủ ngữ — chưa chắc</h4><p><b>Thấy:</b> “are” nhìn “keys” 0.42, “cabinet” 0.13.</p><p><b>Nhưng:</b> chọn head này nhờ 6 câu → 6/6 không phải bằng chứng. Câu mới: chỉ đúng <b>2/4</b>.</p><p><b>Bài học:</b> chọn “head đẹp nhất” trong 336 thì luôn tìm được; phải thử trên dữ liệu mới.</p></div>
  <div class="card"><h4>Token đầu — attention sink</h4><p><b>Thấy:</b> layer 2–23 dồn TB 0.59 vào token đầu (“The”, “In”…).</p><p><b>Vì sao:</b> softmax luôn cộng = 1; không có gì để tìm thì phải đổ vào đâu đó — token đầu là token mọi token đều thấy.</p><p><b>Serving:</b> chỉ giữ K,V các token gần nhất (window attention) mà bỏ token đầu → chất lượng sập.</p></div>
</div>''',
      "① có số đo: không phụ thuộc nội dung. Vai trò của RoPE là giải thích khả dĩ (Su et al. 2021), chưa tách riêng để đo. ③: lab lọc 336 head, chỉ 1 head qua lọc 6/6; trên 4 câu mới chỉ 2/4 → xu hướng, không ổn định; chưa chứng minh model dùng nó để chia động từ. Sink: Xiao et al. 2023 — khi chỉ giữ K,V các token gần nhất (window attention), bỏ K,V vài token đầu làm chất lượng sập; giữ lại (StreamingLLM) thì phục hồi. ② induction ở slide sau.",
      'Số đo: lab 7 mục 1, 3, 4 · <a href="https://arxiv.org/abs/2104.09864">Su et al. 2021 (RoPE)</a> · <a href="https://arxiv.org/abs/2309.17453">Xiao et al. 2023</a>')

slide("steps", "Vì sao · Induction", "② Induction: “trước đó A rồi B, gặp lại A thì đoán B”", '''
<div class="row">
  <div class="col">
    <p>Vì sao “chair” lần 2 nhìn “music”? 2 bước:</p>
    <p><b>1.</b> Head “token trước” (L8H7) ghi vào vector của “music”: <i>trước tôi là chair</i>.</p>
    <p><b>2.</b> Gặp “chair” lần 2, q của L9H13 tìm “token có token trước là chair” → khớp k của “music”.</p>
    <p><b>Thử:</b> tắt bước 1, xem bước 2 có hỏng không.</p>
  </div>
  <div class="col">
    <p class="lbl">Tắt head (đầu ra = 0), TB 3 chuỗi ngẫu nhiên</p>
    <table><tr><th>tắt</th><th>L9H13</th><th>L11H12</th><th>L16H3</th><th>đoán đúng</th></tr>
    <tr><td>không</td><td>0.97</td><td>0.96</td><td>0.98</td><td>83/87</td></tr>
    <tr><td><b>L8H7</b></td><td><b>0.12</b></td><td><b>0.14</b></td><td>0.86</td><td>70/87</td></tr>
    <tr><td>3 head đối chứng</td><td>0.96–0.97</td><td>0.95–0.96</td><td>0.97–0.98</td><td>80–83/87</td></tr></table>
    <div class="callout warn" style="margin-top:10px">2/3 induction head sụp. L16H3 gần như vẫn chạy → suy luận: model có <b>đường dự phòng</b>.</div>
  </div>
</div>''',
      "Cơ chế 2 bước theo Olsson et al. 2022. Tắt L8H7 làm L9H13 và L11H12 sụp, còn tắt 3 head khác cùng layer (chọn ngẫu nhiên) thì không → số đo nhân quả, khớp với cơ chế 2 bước. L9H13 được chọn để vẽ hình vì nó giảm nhiều nhất; L11H12 cũng sụp nên kết luận không dựa vào 1 head. L16H3 chỉ giảm 0.98 → 0.86, kể cả khi tắt thêm L1H9 và L0H11 (0.85). Suy luận: nó lấy thông tin ‘token trước’ từ chỗ khác (lab chưa tìm ra), và việc model vẫn đoán đúng 70/87 có thể nhờ nó — lab chưa tắt L16H3 để kiểm tra. Lần 1 của chuỗi ngẫu nhiên model đoán đúng 0/84, lần 2 đúng 83/87 → suy luận: khả năng đoán đến từ việc chép lại. Olsson et al. đưa bằng chứng sơ bộ, gián tiếp rằng induction head có thể là cơ chế chính của in-context learning.",
      'Số đo: lab/07_head_patterns.py mục 6 · <a href="https://arxiv.org/abs/2209.11895">Olsson et al. 2022</a>')

slide("figure", "Vấn đề", "Không có cache: mỗi bước tính lại toàn bộ chuỗi",
      IMG("fig4_cache_work.svg", "không cache vs có cache", 360) + '''
<p style="font-size:19px;margin-top:6px">Prompt P token, sinh G token — số token phải chạy qua model: không cache <b class="red">P·G + G(G−1)/2</b>, có cache <b class="teal">P + G − 1</b>. Ví dụ P = 1000, G = 500: <b>624 750</b> so với <b>1 499</b> (≈ 417 lần).</p>''',
      "Đếm chính xác: không cache, lần forward thứ k (k = 0…G−1) đưa vào P + k token → tổng = P·G + (0+1+…+(G−1)) = P·G + G(G−1)/2 = 500 000 + 124 750 = 624 750. Có cache: prefill P token rồi G−1 bước 1 token = P + G − 1 = 1 499. Tỉ lệ 624 750 / 1 499 ≈ 416.8. Đây là số token đi qua các lớp tuyến tính (projection, MLP); phần attention vẫn phải đọc K,V của mọi token trước đó ở cả hai cách.",
      "Hình: prompt 3 token, sinh 4 token → 3+4+5+6 = 18 ô so với 3+1+1+1 = 6 ô")

# 10 ─ KV cache concept
slide("concept", "Giải pháp", "KV cache: lưu K, V của token cũ để không tính lại", f'''
<div class="row">
  <div class="col">
    <p><b class="teal">KV cache</b> = vùng nhớ trên GPU chứa vector <b>K và V</b> của mọi token đã xử lý, ở <b>mọi layer</b>.</p>
    <ul>
      <li>Token mới chỉ tính q, k, v của <b>chính nó</b>.</li>
      <li>K, V của token cũ <b>đọc lại từ cache</b>.</li>
      <li>Không lưu Q: q của token cũ không bao giờ dùng lại.</li>
    </ul>
    <div class="callout teal" style="margin-top:8px">Vì sao kết quả <b>giống hệt</b> tính lại? Nhờ {T("causal mask", "mặt nạ trong attention: token i chỉ nhìn được token 1…i, không nhìn token phía sau")}: token cũ không bao giờ nhìn token mới, nên K, V của nó không đổi.</div>
  </div>
  <div class="col" style="flex:.8">
    <div class="steps" style="margin-top:4px">
      <div class="step"><span class="num">1</span>Tính q, k, v cho token mới</div>
      <div class="step"><span class="num">2</span>Ghi thêm k, v vào cache (dài thêm 1)</div>
      <div class="step"><span class="num">3</span>Đọc toàn bộ K, V trong cache để tính attention</div>
    </div>
    <a class="card" href="interactive/kv-cache.html" target="_blank" style="display:block;margin-top:14px;text-decoration:none;color:var(--ink)"><b class="blue">▶ Mô phỏng tương tác</b><br><span style="font-size:17px">Bấm từng bước, bật/tắt cache để thấy khác biệt</span></a>
  </div>
</div>''',
      "HF Transformers docs (How caching works): 'Once a token is processed, its representation never changes with respect to future tokens.' Chính xác ở đây nghĩa là cùng phép tính; số có thể lệch ở bit cuối do làm tròn BF16 khi shape khác nhau — notebook cell 11 cho thấy hai cách sinh ra cùng chuỗi token (True). Đánh đổi: tốn VRAM, tăng tuyến tính theo số token và số request.",
      'Nguồn: <a href="https://huggingface.co/docs/transformers/cache_explanation">Hugging Face — How caching works</a>')

# 11 ─ inside decode step
slide("figure", "Cơ chế", "Bên trong 1 bước decode: chỉ token mới được tính",
      IMG("fig3_attention_kv.svg", "attention với KV cache", 400),
      "Hình vẽ decode bước 1 của request thật: token thứ 8 (“ Việt”) đi vào 1 layer, 1 head. ① điểm = q₈·kᵢ/√64 với i = 1…8 (64 = head_dim; chia √d để softmax không quá 'cứng'). ② softmax → 8 trọng số tổng = 1. ③ output = Σ wᵢ·vᵢ. Qwen2.5-0.5B có 14 query head nhưng chỉ 2 cặp K,V (GQA) và lặp lại ở 24 layer. Shape K layer 0 sau bước này: (1, 2, 8, 64) — notebook cell 10.",
      "Công thức attention: Vaswani et al. 2017 · head_dim = 64 (= 896 ÷ 14 head) · token và shape: notebook cell 9–10")

# 12 ─ worked example KV Qwen
slide("steps", "Ví dụ tính tay", "KV cache của Qwen2.5-0.5B: 12 KiB mỗi token", '''
<div class="row">
  <div class="col" style="flex:1.4"><div class="steps">
    <div class="step"><span class="num">1</span><span>Đọc config: <b>24</b> layer · <b>2</b> KV head · head_dim <b>64</b> · BF16 = <b>2 byte</b>/số</span></div>
    <div class="step"><span class="num">2</span><span>1 token, 1 layer: K có 2 × 64 = 128 số, V cũng 128 số → 256 số × 2 byte = <b>512 byte</b></span></div>
    <div class="step"><span class="num">3</span><span>× 24 layer = <b>12 288 byte = 12 KiB</b> mỗi token <span class="mute">(1 KiB = 1024 byte)</span></span></div>
    <div class="step"><span class="num">4</span><span>× 4096 token = 50 331 648 byte = <b>48 MiB</b> <span class="mute">(1 MiB = 1024 KiB)</span></span></div>
  </div></div>
  <div class="col"><div class="result"><div class="lbl">Công thức tổng quát</div>
    <p class="mono" style="font-size:18px">2 × layer × KV head × head_dim × byte × token</p>
    <div class="big">48 MiB</div><p style="font-size:18px">cho 1 request 4096 token</p>
    <p style="font-size:17px" class="teal">✓ Khớp số đo từ tensor thật: 48.0 MiB (notebook cell 14)</p></div>
    <a class="card" href="interactive/vram-calculator.html" target="_blank" style="display:block;margin-top:12px;text-decoration:none;color:var(--ink)"><b class="blue">▶ Máy tính VRAM</b><br><span style="font-size:17px">Đổi model, số token, batch, precision</span></a></div>
</div>''',
      "Số 2 đầu công thức là vì có cả K và V. KV head là số cặp K,V mỗi layer — KHÔNG phải số query head (Qwen2.5-0.5B có 14 query head; dùng nhầm 14 sẽ ra 84 KiB, sai 7 lần). BF16 = kiểu số thực 16 bit = 2 byte. Mọi bước dùng số chính xác, không làm tròn giữa chừng.",
      'Config: <a href="https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/blob/main/config.json">Qwen2.5-0.5B-Instruct config.json</a> · lab 4 và notebook cell 14')

# 13 ─ worked example serving
slide("steps", "Ví dụ tính tay", "Phục vụ thật: 20 người × 8192 token cần 20 GiB chỉ cho KV cache", '''
<div class="row">
  <div class="col" style="flex:1.45"><div class="steps">
    <div class="step"><span class="num">1</span><span>Llama-3.1-8B: <b>32</b> layer · <b>8</b> KV head · head_dim <b>128</b> · BF16</span></div>
    <div class="step"><span class="num">2</span><span>1 token: 2 × 32 × 8 × 128 × 2 = 131 072 byte = <b>128 KiB</b></span></div>
    <div class="step"><span class="num">3</span><span>1 người × 8192 token: 131 072 × 8192 = <b>1 GiB</b> <span class="mute">(đúng 2³⁰ byte)</span></span></div>
    <div class="step"><span class="num">4</span><span>20 người cùng lúc: <b>20 GiB</b> ≈ 21.5 GB</span></div>
    <div class="step"><span class="num">5</span><span>Weights: 8 030 261 248 tham số × 2 byte ≈ <b>16.06 GB</b></span></div>
  </div></div>
  <div class="col"><div class="result" style="border-color:var(--red);background:linear-gradient(135deg,#3a1a22,#14243A)"><div class="lbl">Tổng ước tính</div>
    <div class="big" style="color:var(--red)">≈ 37.5 GB</div><p style="font-size:18px">vượt GPU 24 GB — chưa tính activation</p></div>
    <p style="font-size:17px;margin-top:12px" class="mute">GB = 10⁹ byte; GiB = 2³⁰ byte. 20 GiB + 16.06 GB = 21.47 + 16.06 ≈ 37.5 GB.</p>
    <p style="font-size:18px">Hướng xử lý: giới hạn context, giới hạn số người, quantize (Ch. 4, 6), cấp phát theo nhu cầu (PagedAttention, Ch. 9).</p></div>
</div>''',
      "Số tham số chính xác đọc từ header file safetensors (bản mirror vì repo Meta bị khóa). Đây là bài tập BT1 trong bài giảng. Thực tế phần lớn hội thoại không dùng hết 8192 token, nên đặt trước tối đa cho mỗi người là lãng phí — đó là động lực của PagedAttention (Kwon et al. 2023).",
      'Config: <a href="https://huggingface.co/unsloth/Meta-Llama-3.1-8B/blob/main/config.json">Llama-3.1-8B (mirror)</a> · <a href="https://arxiv.org/abs/2407.21783">The Llama 3 Herd of Models</a> · <a href="https://arxiv.org/abs/2309.06180">PagedAttention</a>')

# 14 ─ GQA compare
slide("compare", "So sánh", "KV cache tỉ lệ với số KV head — GQA giảm đúng 4 lần",
      IMG("fig6_kv_size.svg", "KV cache theo model", 340) + '''
<div class="callout teal" style="margin-top:8px"><b>GQA</b> (grouped-query attention): nhiều query head <b>dùng chung</b> một cặp K,V. Llama-2-7B (32 KV head) → Llama-3.1-8B (8 KV head): 512 → 128 KiB/token. Paper GQA: chất lượng gần MHA, tốc độ gần MQA.</div>''',
      "MHA (multi-head attention): mỗi query head có K,V riêng. MQA (multi-query): mọi query head dùng chung 1 cặp K,V. GQA nằm giữa. Llama-2-7B và Llama-3.1-8B cùng 32 layer, head_dim 128 → khác biệt chỉ do số KV head 32 vs 8. Vì sao quan trọng cho serving: cùng VRAM, KV nhỏ hơn 4 lần = phục vụ nhiều request hơn hoặc context dài hơn, và mỗi bước decode đọc ít dữ liệu hơn.",
      'Nguồn: <a href="https://arxiv.org/abs/2305.13245">Ainslie et al. 2023 (GQA)</a> · config: <a href="https://huggingface.co/NousResearch/Llama-2-7b-hf/blob/main/config.json">Llama-2-7B (mirror)</a>, Llama-3.1-8B (mirror)')

# 15 ─ sampling
slide("concept", "Khái niệm", "Chọn token: chia logits cho temperature rồi softmax", '''
<div class="formula">p<sub>i</sub> = exp(z<sub>i</sub>/T) / Σ<sub>j</sub> exp(z<sub>j</sub>/T)</div>
<p style="font-size:19px;margin:-4px 0 8px">z = logits (điểm thô của từng token) · T = temperature · p = xác suất được chọn. <b>Greedy</b> = luôn chọn token có p lớn nhất.</p>''' +
      IMG("fig5_temperature.svg", "temperature", 330),
      "Cùng một vector logits, chỉ đổi T: T nhỏ → phân phối nhọn (gần greedy); T lớn → phẳng hơn (đa dạng hơn, dễ lạc đề). Top-k / top-p: chỉ giữ k token mạnh nhất hoặc nhóm token mạnh nhất có tổng xác suất ≥ p rồi mới bốc. Về hệ thống: sampling rẻ so với forward; muốn kết quả lặp lại được để test thì dùng greedy hoặc cố định seed. Structured output (JSON) chặn token không hợp lệ ở bước này — Chương 10.",
      "Số trong hình: notebook cell 6 (P(“ Việt”) = 0.984 / 0.562 / 0.103 với T = 0.5 / 1.0 / 1.5)")

# 16 ─ experiment predictions
env = (CH / "results/env.txt").read_text()
slide("concept", "Thí nghiệm", "Trước khi chạy: hãy đoán 3 kết quả", '''
<div class="grid3">
  <div class="card"><h4>Đoán 1</h4><p>Prompt <b>7 token</b>: có KV cache nhanh hơn bao nhiêu lần? Prompt <b>1202 token</b> thì sao?</p></div>
  <div class="card"><h4>Đoán 2</h4><p>Prompt tăng từ 16 lên <b>4096</b> token: thời gian mỗi bước decode tăng bao nhiêu?</p></div>
  <div class="card"><h4>Đoán 3</h4><p>Trong 1 bước decode, GPU thực sự bận bao nhiêu % thời gian?</p></div>
</div>
<div class="callout warn" style="margin-top:16px">Ghi dự đoán ra giấy. So với kết quả thật ở 3 slide sau — chỗ đoán sai chính là chỗ bạn sẽ nhớ lâu nhất.</div>
<p class="mute" style="font-size:17px;margin-top:14px">Máy đo: RTX 3060 Laptop 6 GB (driver 610.60) · Intel i7-11800H · WSL2 · PyTorch 2.14.1+cu126 · Transformers 5.27.1 · Qwen2.5-0.5B-Instruct, BF16, batch 1</p>''',
      "Đoán trước rồi đối chiếu (prediction → feedback) giúp phát hiện mô hình tư duy sai. Ba câu này ứng với lab 2, lab 3, lab 5 và notebook cell 11, 12, 15.",
      "Cấu hình máy: results/env.txt")

# 17 ─ code tokenization
o2 = cell_out('text = "Hà Nội là thủ đô của"')
slide("code", "Code · Notebook cell 2", "“Hà Nội là thủ đô của” = 7 token, không phải 5", f'''
<p style="font-size:19px;margin:-6px 0 10px"><b>Mục tiêu:</b> xem tokenizer cắt câu tiếng Việt thế nào.</p>
<div class="codegrid">
  <div><p class="lbl">Code chính</p><pre>{code('text = "Hà Nội là thủ đô của"' + chr(10) + 'ids = tok(text, return_tensors="pt").input_ids.to(DEVICE)' + chr(10) + 'print("ids   :", ids[0].tolist())' + chr(10) + 'print("mảnh  :", [tok.decode([i]) for i in ids[0]])')}</pre>
    <p class="lbl" style="margin-top:12px">Nhận xét</p><p style="font-size:18px">“Hà” bị tách thành “H” + “à”. Tiếng Việt thường tốn nhiều token hơn tiếng Anh cùng ý → prefill lâu hơn, KV cache lớn hơn.</p></div>
  <div><p class="lbl">Output thật</p><pre class="out">{E(o2)}</pre></div>
</div>''',
      "Tokenizer chạy trên CPU. Token id là chỉ số trong từ điển 151 936 token của Qwen2.5. Dấu cách đứng trước từ được gộp vào token (“ Nội”). Bài tập: đổi sang câu tiếng Anh cùng nghĩa và đếm lại.",
      "Notebook: lab/ch01_lab.ipynb, cell 2")

# 18 ─ code decode steps
o10 = cell_out("for _ in range(3):\n        out = model(nxt, cache=cache")
slide("code", "Code · Notebook cell 10", "Decode: đầu vào luôn là 1 token, cache dài thêm 1 mỗi bước", f'''
<p style="font-size:19px;margin:-6px 0 10px"><b>Mục tiêu:</b> nhìn tận mắt shape đầu vào và shape cache qua từng bước.</p>
<div class="codegrid" style="grid-template-columns:1fr 1fr">
  <div><p class="lbl">Code chính</p><pre>{code("for _ in range(3):" + chr(10) + "    out = model(nxt, cache=cache, use_cache=True)" + chr(10) + "    cache = out.cache        # K,V cũ + 1 token mới" + chr(10) + "    new = out.logits[:, -1:].argmax(-1)  # greedy" + chr(10) + "    nxt = new")}</pre>
    <p class="lbl" style="margin-top:12px">Nhận xét</p><p style="font-size:18px">Input <code>(1, 1)</code> ở mọi bước. Chiều thứ 3 của K: 8 → 9 → 10 = số token đã cache.</p></div>
  <div><p class="lbl">Output thật</p><pre class="out" style="font-size:13.5px">{E(o10)}</pre><p class="mute" style="font-size:15px;margin-top:8px">Shape K: (batch, KV head, số token, head_dim)</p></div>
</div>''',
      "Code chính rút gọn từ cell 10 (bỏ dòng print). Transformers 5.x dùng tham số cache= (bản cũ: past_key_values=, sắp bị bỏ ở 5.40). Cache được tạo ở cell 9 (prefill 7 token → K layer 0 = (1, 2, 7, 64)).",
      "Notebook: lab/ch01_lab.ipynb, cell 9–10")

# 19 ─ result cache vs no cache
slide("compare", "Kết quả · Đoán 1", "Bất ngờ: prompt ngắn thì KV cache không nhanh hơn", '''
<table>
  <tr><th>Prompt</th><th>Sinh</th><th>Không cache</th><th>Có cache</th><th>Nhanh hơn</th><th>Nguồn</th></tr>
  <tr><td>7 token</td><td>64 token</td><td>3 822 ms</td><td>4 145 ms</td><td class="bad"><b>0.9×</b></td><td>lab 2</td></tr>
  <tr><td>7 token</td><td>32 token</td><td>1 554 ms</td><td>1 459 ms</td><td class="bad"><b>1.1×</b></td><td>cell 11</td></tr>
  <tr><td>1202 token</td><td>64 token</td><td>14 426 ms</td><td>4 811 ms</td><td class="good"><b>3.0×</b></td><td>lab 2</td></tr>
  <tr><td>1202 token</td><td>32 token</td><td>3 867 ms</td><td>1 715 ms</td><td class="good"><b>2.3×</b></td><td>cell 11</td></tr>
</table>
<div class="callout" style="margin-top:14px">“Nhanh hơn” = không cache ÷ có cache. Prompt ngắn: tính lại 7–70 token hay 1 token tốn gần như nhau, vì mỗi bước bị một <b>chi phí cố định</b> chi phối (slide 32). Prompt dài: GPU mới thật sự bận → cache phát huy.</div>''',
      "Bài học: một kỹ thuật tối ưu chỉ có tác dụng khi đánh vào đúng nút cổ chai — phải đo, đừng giả định. Hai lần chạy cho số khác nhau (0.9× vs 1.1×; 3.0× vs 2.3×) vì số token sinh khác nhau và dao động của laptop; kết luận chỉ dựa vào khoảng chênh lớn (≈1× vs 2–3×). Cả 4 lần đều cho cùng chuỗi token giữa hai cách (True).",
      "Số đo: results/lab2.txt (64 token) và notebook cell 11 (32 token)")

# 20 ─ result prefill decode chart
slide("result", "Kết quả · Đoán 2", "Decode ~46–71 ms/token, gần như không đổi theo độ dài prompt", '''
<div class="row">
  <div class="col" style="flex:1.5"><div class="fig"><img src="results/prefill_decode_dark.png" alt="biểu đồ" style="max-height:450px"></div></div>
  <div class="col"><ul style="font-size:19px">
    <li><b>Decode</b> phẳng: prompt dài gấp 256 lần nhưng mỗi bước gần như không chậm thêm.</li>
    <li><b>Prefill</b> 16 token ≈ 51–57 ms ≈ 1 bước decode; 4096 token: 202–415 ms tùy lần chạy và cách tính logits (lab 6).</li>
    <li>Prefill 4096 token &lt; 0.5 s, nhưng <b>sinh</b> 4096 token ≈ 4096 × 0.046–0.071 s ≈ <b>3–5 phút</b>.</li>
  </ul>
  <a class="card" href="results/prefill_decode_interactive.html" target="_blank" style="display:block;margin-top:8px;text-decoration:none;color:var(--ink)"><b class="blue">▶ Biểu đồ tương tác</b><br><span style="font-size:16px">Rê chuột để xem từng số</span></a></div>
</div>''',
      "Hai đường là hai lần đo khác phương pháp: script 03 tính logits cho mọi vị trí (median 3 lần), notebook cell 12 chỉ tính vị trí cuối (1 lần). Lab 6 đo trong cùng một lần chạy: tính mọi vị trí chậm thêm 1.22–1.30×; ngoài ra dao động giữa các lần chạy trên laptop có thể tới ~1.7× (prefill 4096 token cùng phương pháp: 248 ms ở lab 6 so với 415 ms ở lab 3). Decode chậm nhất ở 4096 token trong cả hai lần — có thể một phần do đọc nhiều K,V hơn, dữ liệu chưa đủ để tách khỏi dao động. Vì sao decode gần như phẳng? KV cache của 4096 token chỉ 48 MiB, nhỏ so với 942 MiB weights, và như slide sau cho thấy, thời gian mỗi bước chủ yếu nằm ở phía CPU. 4096 × 45.7 ms ≈ 187 s ≈ 3.1 phút; 4096 × 70.7 ms ≈ 290 s ≈ 4.8 phút.",
      "Số đo: results/prefill_decode.csv (lab 3) + results/prefill_decode_notebook.csv (cell 12) · trục x log₂")

# 21 ─ CPU vs GPU
o15 = cell_out("cpu, tail = [], []")
m = re.search(r"tổng ([\d.]+) ms \| CPU chạy code \+ launch ([\d.]+) ms \| GPU chạy nốt ([\d.]+) ms", o15)
tot, cpu, gpu = map(float, m.groups())
bound = 988065536 / 336e9 * 1000      # ms: bytes weights BF16 / băng thông
w = lambda x: f"{x / tot * 100:.2f}%"
slide("code", "Kết quả · Đoán 3", f"{round(cpu / tot * 100)}% thời gian mỗi bước decode nằm ở CPU gửi lệnh", f'''
<div class="row" style="flex:none">
  <div class="col">
    <p class="lbl">1 bước decode đo được (notebook cell 15, median 50 lần)</p>
    <div class="bar"><span style="width:{w(cpu)};background:#7a2e3a">CPU chạy Python + launch kernel: {cpu} ms</span><span style="width:{w(gpu)};background:var(--teal)"></span></div>
    <p class="mono" style="font-size:15px;margin:6px 0 14px">tổng {tot} ms = CPU {cpu} ms + GPU chạy nốt {gpu} ms (phần xanh ngọc)</p>
    <p class="lbl">Giới hạn lý thuyết nếu chỉ bị chặn bởi băng thông VRAM (cùng thang đo)</p>
    <div class="bar"><span style="width:{w(bound)};background:var(--blue)"></span><span style="background:transparent;color:var(--mute)">{bound:.2f} ms = 988 065 536 byte weights ÷ 336 GB/s</span></div>
  </div>
</div>
<div class="grid2" style="margin-top:16px">
  <div class="card"><p>Một bước decode gọi <code>nn.Linear</code> <b>169 lần</b> (24 layer × 7 + LM head) và nhiều phép nhỏ khác; mỗi lần {T("launch", "CPU gửi lệnh chạy một kernel (hàm chạy trên GPU)")} tốn thời gian ở CPU.</p></div>
  <div class="card"><p>Cell 15: {tot} ms ÷ {bound:.2f} ms ≈ <b>{tot / bound:.1f} lần</b> chậm hơn giới hạn băng thông. <span class="warn">Suy ra</span> (chưa đo trực tiếp): GPU phần lớn thời gian chờ CPU — Chương 3 xác nhận bằng profiler.</p></div>
</div>''',
      f"Cách đo (lab 5, cell 15): t_cpu = từ lúc gọi model(...) tới lúc Python trả về; t_tail = thời gian chờ thêm tới khi GPU xong (synchronize). Không dùng profiler vì profiler tự làm chậm code. Giới hạn băng thông: mỗi bước decode batch 1 phải đọc toàn bộ weights; 494 032 768 tham số × 2 byte = 988 065 536 byte; ÷ 336 GB/s (băng thông RTX 3060 Laptop theo Notebookcheck — nguồn thứ cấp) = {bound:.2f} ms. Các lần đo decode khác (lab 3, lab 5, cell 12) dao động 45.6–71 ms → 15.5–24 lần chậm hơn giới hạn. Cách giảm overhead: CUDA Graphs, torch.compile, engine C++ (Chương 3, 5, 8). Giả thuyết CHƯA kiểm chứng: overhead cao một phần do WSL2 hoặc chế độ nguồn laptop — Chương 3 sẽ kiểm tra. 169 = 24 × 7 (q, k, v, o, gate, up, down) + 1 LM head, đếm bằng hook trong lab 5.",
      "Số đo: notebook cell 15, results/lab5_overhead.txt · băng thông: Notebookcheck RTX 3060 Laptop (336 GB/s)")

# 22 ─ applications
slide("concept", "Ứng dụng", "Khi nào những điều này quyết định hệ thống thật?", '''
<div class="grid2">
  <div class="card"><h4>📄 RAG, prompt dài</h4><p>Nhét hàng nghìn token tài liệu vào prompt (RAG = tìm tài liệu rồi đưa vào prompt) → <b>prefill</b> dài → <b>TTFT</b> cao. Hướng: prefix caching, chunked prefill (Ch. 6, 7).</p></div>
  <div class="card"><h4>💬 Câu trả lời dài</h4><p>Tổng thời gian ≈ TTFT + TPOT × (số token − 1). 500 token ≈ 23–35 s ở đây. Hướng: giảm overhead decode, speculative decoding (Ch. 3, 7).</p></div>
  <div class="card"><h4>👥 Nhiều người dùng, context dài</h4><p><b>KV cache</b> ăn VRAM: Llama-3.1-8B tốn 1 GiB mỗi người ở 8192 token. Hướng: GQA, KV quantization, PagedAttention (Ch. 6, 9).</p></div>
  <div class="card"><h4>🤖 Model chat (Instruct)</h4><p>Phải áp <b>chat template</b>. Thiếu template, Qwen đoán “ gì” (p = 0.148) thay vì trả lời. Template thêm system prompt mặc định + thẻ vai trò → prompt 40 token (cell 7b).</p></div>
</div>''',
      "Ví dụ chat template lấy từ notebook cell 7b: câu thô 'Thủ đô của Việt Nam là' → token tiếp theo có xác suất cao nhất là ' gì' (0.148); bọc bằng tok.apply_chat_template → 40 token → 'Thủ đô của Việt Nam là Hà Nội.'. Template làm prompt dài hơn, tức tốn thêm prefill — một chi phí ẩn khi serving.",
      "Số liệu: lab 2–6, notebook cell 7b, slide 25")

# 23 ─ myths
slide("myth", "Ôn tập", "5 hiểu sai hay gặp", '''
<table class="myth">
  <tr><th style="width:46%">❌ Hiểu sai</th><th>✅ Thực tế</th></tr>
  <tr><td>Model sinh cả câu trả lời trong một lần chạy</td><td>Mỗi lần forward chỉ ra phân phối cho <b>1 token</b></td></tr>
  <tr><td>Có KV cache thì lúc nào cũng nhanh hơn</td><td>Chỉ nhanh khi tính toán là nút cổ chai — prompt 7 token: 0.9–1.1× (slide 30)</td></tr>
  <tr><td>Tính KV cache bằng số query head</td><td>Dùng số <b>KV head</b>: Qwen2.5-0.5B là 2, không phải 14</td></tr>
  <tr><td>Prefix cache = semantic cache</td><td>Prefix cache dùng lại <b>K,V đã tính</b>; semantic cache dùng lại <b>câu trả lời</b> cũ</td></tr>
  <tr><td>Đo GPU bằng đồng hồ quanh <code>model(...)</code> là đủ</td><td>Phải <code>synchronize</code>, warm-up, lặp nhiều lần và báo median</td></tr>
</table>''',
      "Prefix caching: nhiều request có cùng phần đầu prompt (vd cùng system prompt) dùng lại K,V của phần đó, chỉ prefill phần mới (Ch. 6, 9). Semantic cache: tìm câu hỏi cũ có nghĩa tương tự và trả lại câu trả lời cũ — làm ở tầng ứng dụng, không liên quan tới attention. Warm-up: chạy thử vài lần trước khi đo để bỏ chi phí khởi tạo lần đầu.")

# 24 ─ check
slide("check", "Tự kiểm tra", "3 câu hỏi — trả lời trong đầu rồi bấm để xem đáp án", '''
<div class="qa"><b>1.</b> Prompt 6 000 token, output 150 token. Phần nào quyết định thời gian chờ chữ đầu tiên? <span class="hint">(bấm)</span>
  <div class="a">Prefill 6 000 token → TTFT. Độ dài output ảnh hưởng tổng thời gian, không ảnh hưởng TTFT.</div></div>
<div class="qa"><b>2.</b> Vì sao KV cache mỗi token của Llama-2-7B gấp 4 lần Llama-3.1-8B dù cùng 32 layer, head_dim 128? <span class="hint">(bấm)</span>
  <div class="a">KV cache tỉ lệ với số KV head: 32 (MHA) so với 8 (GQA) → 512 KiB so với 128 KiB mỗi token.</div></div>
<div class="qa"><b>3.</b> Giới hạn băng thông là ~2.94 ms/token, sao đo được ~46 ms? <span class="hint">(bấm)</span>
  <div class="a">98% thời gian mỗi bước là CPU chạy Python và gửi hàng trăm kernel; GPU chỉ chạy thêm ~0.8 ms (lab 5). Nút cổ chai là chi phí launch, không phải băng thông.</div></div>''',
      "Làm đủ 19 câu trong quiz.html để được chấm điểm và lưu kết quả lên trang chủ.")

# 25 ─ summary (concept map)
slide("summary", "Tổng kết", "Chương 1 trong một hình",
      IMG("fig7_concept_map.svg", "concept map", 540),
      "Sơ đồ đọc theo mũi tên: Request đi qua Prefill (tạo KV cache, quyết định TTFT) rồi Decode (đọc và ghi thêm KV cache, mỗi bước gọi sampling, quyết định TPOT). KV cache chiếm VRAM theo công thức. TTFT/TPOT phải đo đúng cách.")

# 26 ─ 5 takeaways
slide("summary", "Tổng kết", "5 điều phải nhớ", '''
<div class="steps" style="gap:14px">
  <div class="step" style="font-size:22px"><span class="num">1</span><span><b>1 lần forward = 1 token mới.</b> Câu trả lời N token ≈ N lần chạy model.</span></div>
  <div class="step" style="font-size:22px"><span class="num">2</span><span><b>Prefill</b> xử lý cả prompt song song → quyết định <b>TTFT</b> (chờ chữ đầu).</span></div>
  <div class="step" style="font-size:22px"><span class="num">3</span><span><b>Decode</b> sinh tuần tự vì autoregressive → quyết định <b>TPOT</b> (khoảng giữa 2 token).</span></div>
  <div class="step" style="font-size:22px"><span class="num">4</span><span><b>KV cache</b> = 2 × layer × KV head × head_dim × byte × token — đổi VRAM lấy tính toán.</span></div>
  <div class="step" style="font-size:22px"><span class="num">5</span><span><b>Đo trước, tối ưu sau:</b> synchronize, warm-up, median, ghi điều kiện — trên laptop này nút cổ chai là CPU gửi lệnh (98%).</span></div>
</div>''', "Nếu chỉ nhớ một câu: LLM sinh từng token, nên mọi tối ưu inference đều xoay quanh việc làm mỗi bước decode rẻ hơn và quản lý KV cache tốt hơn — nhưng phải đo để biết nút cổ chai thật nằm đâu.")

# 27 ─ checklist
slide("checklist", "Tự đánh giá", "Bạn đã nắm Chương 1 chưa?", '''
<div class="row">
  <div class="col ck" style="flex:1.4">
    <label><input type="checkbox"><span>1. Kể lại được đường đi text → token → logits → token, kèm shape</span></label>
    <label><input type="checkbox"><span>2. Giải thích được vì sao inference phải sinh tuần tự</span></label>
    <label><input type="checkbox"><span>3. Phân biệt prefill / decode và TTFT / TPOT</span></label>
    <label><input type="checkbox"><span>4. Tự tính KV cache từ config.json và giải thích vì sao prompt ngắn thì cache không nhanh hơn trên laptop này</span></label>
    <label><input type="checkbox"><span>5. Tự viết vòng sinh token và đo GPU đúng cách (synchronize, warm-up, median)</span></label>
  </div>
  <div class="col"><p class="lbl">Bước tiếp theo</p>
    <a class="card" href="lab/ch01_lab.html" style="display:block;margin-bottom:10px;text-decoration:none;color:var(--ink)"><b>1. Notebook</b> — chạy từng cell trên laptop</a>
    <a class="card" href="quiz.html" style="display:block;margin-bottom:10px;text-decoration:none;color:var(--ink)"><b>2. Quiz 19 câu</b> — cần ≥ 80%</a>
    <a class="card" href="lecture.html#s11" style="display:block;margin-bottom:10px;text-decoration:none;color:var(--ink)"><b>3. 3 câu tự giải thích</b> — gửi để được chấm</a>
    <a class="card" href="../../index.html" style="display:block;text-decoration:none;color:var(--ink)"><b>→ Chương 2</b>: GPU, VRAM và quản lý bộ nhớ</a></div>
</div>''', "Các ô tick được lưu trong trình duyệt của bạn (localStorage). Chương chỉ được đánh dấu hoàn thành khi làm xong notebook, quiz ≥ 80% và 3 câu tự giải thích đạt.")

_samp = S.pop(next(i for i, x in enumerate(S) if 'Chọn token: chia' in x))
S.insert(next(i for i, x in enumerate(S) if 'bước sau cần token' in x), _samp)   # sampling ngay trước autoregressive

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
