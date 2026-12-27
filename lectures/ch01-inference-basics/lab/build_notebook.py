"""Sinh ch01_lab.ipynb từ danh sách cell (markdown, code). Chạy: uv run python build_notebook.py"""
import json, pathlib

CELLS = [
("md", """# Lab Chương 1 — Bản chất LLM Inference (chạy từng cell)

**Cách chạy trong VS Code:** mở file này → góc trên phải chọn kernel **`.venv (Python 3.12)`** → chạy từng cell bằng `Shift+Enter`.

Mỗi cell làm **một việc nhỏ**. Đọc phần giải thích phía trên, đoán trước kết quả, rồi mới chạy — so sánh với dự đoán là cách nhớ lâu nhất.

Lộ trình: **A.** text → token → logits → sampling · **B.** tự viết vòng sinh token, có và không có KV cache · **C.** đo prefill vs decode · **D.** KV cache tốn bao nhiêu VRAM"""),

("md", """## Cell 1 — Nạp model

`common.py` chứa hàm `load()`, `Timer` (đo thời gian có `synchronize`) và công thức KV cache. Model: **Qwen2.5-0.5B-Instruct**, BF16 (~1 GB), vừa GPU 6 GB."""),
("code", """import torch
from common import load, Timer, DEVICE, kv_layer0, kv_bytes_per_token, get_cache

tok, model = load()
cfg = model.config
print("device:", DEVICE, "| dtype:", model.dtype)
print(f"layers={cfg.num_hidden_layers}  hidden={cfg.hidden_size}  heads={cfg.num_attention_heads}  "
      f"kv_heads={cfg.num_key_value_heads}  vocab={cfg.vocab_size}")
print(f"số tham số: {sum(p.numel() for p in model.parameters())/1e6:.0f} M")"""),

("md", """## A. Một bước inference

### Cell 2 — Tokenization (CPU)
Chuỗi → danh sách số nguyên. **Đoán trước:** câu tiếng Việt 5 từ “Hà Nội là thủ đô của” sẽ thành bao nhiêu token?"""),
("code", """text = "Hà Nội là thủ đô của"
ids = tok(text, return_tensors="pt").input_ids.to(DEVICE)
print("ids   :", ids[0].tolist())
print("mảnh  :", [tok.decode([i]) for i in ids[0]])
print("shape :", tuple(ids.shape), "= (batch, số token)")"""),

("md", """### Cell 3 — Embedding
Tra bảng: mỗi id lấy ra một hàng của ma trận `(vocab, hidden)`."""),
("code", """emb_table = model.get_input_embeddings().weight
print("bảng embedding:", tuple(emb_table.shape), "= (vocab, hidden)")
emb = model.get_input_embeddings()(ids)
print("embedding     :", tuple(emb.shape), "= (batch, số token, hidden)")"""),

("md", """### Cell 3b — Bảng embedding học được gì, và vector đổi thế nào qua các layer
Id chỉ là số thứ tự; bảng cho mỗi token một vector học được (bài giảng mục 3.2b). Cell này kiểm tra 3 điều: (1) token gần nghĩa có hàng gần nhau, (2) LM head dùng chung bảng embedding, (3) cùng token " bank" ở 2 ngữ cảnh: giống nhau ở embedding, khác dần qua các layer. Model ở đây là BF16 nên số hơi khác lab 8 (FP32).
**Đoán trước:** hàng của " Monday" gần nhất với hàng của token nào?"""),
("code", """import torch.nn.functional as F
En = F.normalize(emb_table.float(), dim=-1)
for w in [" Monday", " seven"]:
    t = tok(w, add_special_tokens=False).input_ids[0]
    top = (En @ En[t]).topk(4)
    print(f"{w!r} gần:", ", ".join(f"{tok.decode([int(k)])!r} {v:.2f}" for v, k in zip(top.values[1:], top.indices[1:])))
print("LM head dùng chung bảng embedding:", model.lm_head.weight.data_ptr() == emb_table.data_ptr())

a = tok("I sat on the river bank", return_tensors="pt").input_ids.to(DEVICE)
b = tok("I put money in the bank", return_tensors="pt").input_ids.to(DEVICE)
with torch.no_grad():
    ha = model(a, output_hidden_states=True).hidden_states   # 25 = embedding + 24 layer
    hb = model(b, output_hidden_states=True).hidden_states
print("cos(' bank' câu 1, câu 2) sau 0/2/6/12/23 layer:",
      [round(F.cosine_similarity(ha[l][0, -1].float(), hb[l][0, -1].float(), dim=0).item(), 2) for l in (0, 2, 6, 12, 23)])"""),

("md", """### Cell 4 — Forward toàn bộ model → logits
Model trả logits cho **mọi** vị trí, nhưng chỉ **hàng cuối** dùng để chọn token tiếp theo."""),
("code", """with torch.no_grad():
    out = model(ids)
print("logits:", tuple(out.logits.shape), "= (batch, số token, vocab) | dtype:", out.logits.dtype)
last = out.logits[0, -1].float()          # hàng cuối: điểm số cho từng token trong vocab
print("hàng cuối:", tuple(last.shape))"""),

("md", """### Cell 5 — Logits → xác suất
`softmax` biến điểm số thành xác suất (tổng = 1). Xem 5 ứng viên mạnh nhất."""),
("code", """probs = torch.softmax(last, dim=-1)
top = torch.topk(probs, 5)
for p, i in zip(top.values, top.indices):
    print(f"{tok.decode([int(i)])!r:>12}  logit={last[i]:6.2f}  p={p:.3f}")"""),

("md", """### Cell 6 — Temperature
`p = softmax(logits / T)`. **Đoán trước:** T = 0.5 làm xác suất top-1 tăng hay giảm?"""),
("code", """for T in (0.5, 1.0, 1.5):
    pT = torch.softmax(last / T, dim=-1)
    t5 = torch.topk(pT, 5)
    print(f"T={T}: " + "  ".join(f"{tok.decode([int(i)])!r}={p:.3f}" for p, i in zip(t5.values, t5.indices)))"""),

("md", """### Cell 7 — Greedy vs sampling
Greedy luôn chọn argmax. Sampling bốc ngẫu nhiên theo xác suất — chạy cell nhiều lần với seed khác nhau để thấy."""),
("code", """greedy = int(probs.argmax())
torch.manual_seed(0)
samples = torch.multinomial(probs, 10, replacement=True)
print("greedy  :", repr(tok.decode([greedy])))
print("10 lần sampling (T=1):", [tok.decode([int(s)]) for s in samples])"""),

("md", """### Cell 7b — Model Instruct cần chat template
Đưa câu thô vào model Instruct thì nó chỉ “viết tiếp văn bản”. Bọc bằng chat template thì nó trả lời như trợ lý. Chú ý prompt dài lên bao nhiêu token."""),
("code", """for t in ["Thủ đô của Việt Nam là"]:
    x = tok(t, return_tensors="pt").input_ids.to(DEVICE)
    with torch.no_grad(): p = torch.softmax(model(x).logits[0, -1].float(), -1)
    print(f"câu thô ({x.shape[1]} token) → token tiếp theo có p cao nhất:", repr(tok.decode([int(p.argmax())])), f"p={p.max():.3f}")

msgs = [{"role": "user", "content": "Thủ đô của Việt Nam là thành phố nào?"}]
x = tok.apply_chat_template(msgs, add_generation_prompt=True, return_tensors="pt", return_dict=True)["input_ids"].to(DEVICE)
print("\\nprompt sau khi áp template:\\n" + tok.decode(x[0]))
out = model.generate(x, max_new_tokens=20, do_sample=False)
print(f"({x.shape[1]} token) → trả lời:", tok.decode(out[0, x.shape[1]:], skip_special_tokens=True))"""),

("md", """## B. Tự viết vòng sinh token

### Cell 8 — Không KV cache
Mỗi bước đưa **lại toàn bộ chuỗi** vào model. Chú ý shape đầu vào tăng dần."""),
("code", """@torch.no_grad()
def generate_no_cache(ids, n, verbose=False):
    seq = ids
    for step in range(n):
        logits = model(seq, use_cache=False).logits
        nxt = logits[:, -1:].argmax(-1)
        if verbose: print(f"bước {step+1}: input {tuple(seq.shape)} → token {tok.decode(nxt[0])!r}")
        seq = torch.cat([seq, nxt], dim=1)
    return seq

_ = generate_no_cache(ids, 4, verbose=True)"""),

("md", """### Cell 9 — Prefill (có cache)
Một lần forward cho cả prompt, nhận về token đầu tiên **và** KV cache. Shape K của layer 0: `(batch, kv_heads, số token, head_dim)`."""),
("code", """with torch.no_grad():
    out = model(ids, use_cache=True)                 # PREFILL
cache = get_cache(out)
nxt = out.logits[:, -1:].argmax(-1)
k, v = kv_layer0(cache)
print("token đầu tiên:", repr(tok.decode(nxt[0])))
print("K layer 0:", tuple(k.shape), "| V layer 0:", tuple(v.shape))
print("số layer có cache:", cfg.num_hidden_layers)"""),

("md", """### Cell 9b — Bên trong attention: head, query head, KV head
Vector 896 chiều của mỗi token được chiếu thành **14 query head** (mỗi head 64 chiều) nhưng chỉ **2 KV head**. Mỗi nhóm 7 query head dùng chung 1 cặp K,V (GQA). Mọi shape dưới đây đọc từ **tensor thật** (bắt bằng *hook* — hàm PyTorch gọi tự động khi một lớp chạy xong). **Đoán trước:** `k_proj` có bao nhiêu hàng?"""),
("code", """from transformers.models.qwen2.modeling_qwen2 import repeat_kv
att = model.model.layers[0].self_attn            # lớp attention của layer 0
print("trọng số (out, in):", {n: tuple(getattr(att, n).weight.shape) for n in ("q_proj", "k_proj", "v_proj", "o_proj")})
print("head_dim =", att.head_dim, "| query head =", cfg.num_attention_heads, "| KV head =", cfg.num_key_value_heads,
      "| n_rep (query head / 1 KV head) =", att.num_key_value_groups)

out = {}                                          # hook: giữ TENSOR đầu ra thật của q/k/v_proj
hooks = [getattr(att, n).register_forward_hook(lambda m, i, o, n=n: out.__setitem__(n, o)) for n in ("q_proj", "k_proj", "v_proj")]
with torch.no_grad(): model(ids)                   # ids: prompt 7 token ở Cell 2
for h in hooks: h.remove()
print("\\nđầu ra projection (tensor thật):", {k: tuple(v.shape) for k, v in out.items()})
D = att.head_dim                                   # tách head đúng như mã nguồn: view(..., -1, head_dim).transpose(1, 2)
q = out["q_proj"].view(1, ids.shape[1], -1, D).transpose(1, 2)
k = out["k_proj"].view(1, ids.shape[1], -1, D).transpose(1, 2)
print("q sau khi tách head:", tuple(q.shape), "= (batch, query head, token, head_dim)")
print("k sau khi tách head:", tuple(k.shape), "= (batch, KV head, token, head_dim)  ← dạng được lưu vào KV cache")

# Ánh xạ query head -> KV head: gọi đúng hàm repeat_kv của thư viện lên một tensor chứa số thứ tự KV head
idx = torch.arange(cfg.num_key_value_heads, dtype=torch.float32).view(1, -1, 1, 1)
mapping = repeat_kv(idx, att.num_key_value_groups).flatten().int().tolist()
print("\\nrepeat_kv: query head h dùng KV head", {h: j for h, j in enumerate(mapping)})"""),

("md", """### Cell 9c — Mỗi head nhìn vào đâu? (trọng số attention thật)
Trọng số attention = **softmax(q·k/√64)** — chỉ dùng q và k, **chưa có v** (v dùng ở bước sau: đầu ra head = Σ trọng số × v). Đường SDPA mặc định không trả ma trận trọng số, nên cell này nạp thêm 1 bản model với `attn_implementation="eager"`, FP32 (ước tính ~2 GB weights, xóa ngay sau khi dùng). Lab đầy đủ: `07_head_patterns.py` (mục 3.5 e của bài giảng).
**Đoán trước:** ở câu “The keys to the old wooden cabinet are on the table.”, token “ are” sẽ nhìn “ keys” hay “ cabinet” nhiều hơn?"""),
("code", """from transformers import AutoModelForCausalLM
from common import MODEL_ID
m32 = AutoModelForCausalLM.from_pretrained(MODEL_ID, dtype=torch.float32, attn_implementation="eager").to(DEVICE).eval()
sent = tok("The keys to the old wooden cabinet are on the table.", return_tensors="pt").input_ids.to(DEVICE)
toks = [tok.decode([i]) for i in sent[0]]
with torch.no_grad():
    A = m32(sent, output_attentions=True).attentions      # 24 tensor, mỗi cái (batch, query head, token hỏi, token được nhìn)
print("shape trọng số 1 layer:", tuple(A[0].shape), "| mỗi hàng cộng lại =", round(A[8][0, 7, 5].sum().item(), 3))
are = toks.index(" are")
for L, H, kind in [(8, 7, "nhìn token ngay trước"), (19, 4, "nhìn về chủ ngữ")]:
    row = A[L][0, H, are]
    top = row.argsort(descending=True)[:3]
    print(f"L{L}H{H} ({kind}): ' are' nhìn ->", ", ".join(f"{toks[i]!r} {row[i]:.2f}" for i in top))
del m32, A; torch.cuda.empty_cache()                 # trả VRAM cho các cell đo thời gian phía sau"""),

("md", """### Cell 10 — Từng bước decode
Đầu vào mỗi bước chỉ là **1 token** `(1, 1)`. Quan sát chiều "số token" trong cache tăng thêm 1 sau mỗi bước. Chạy cell này nhiều lần để sinh tiếp."""),
("code", """with torch.no_grad():
    for _ in range(3):
        out = model(nxt, cache=cache, use_cache=True)   # DECODE
        cache = get_cache(out)
        new = out.logits[:, -1:].argmax(-1)
        print(f"input {tuple(nxt.shape)} = {tok.decode(nxt[0])!r:>8} → ra {tok.decode(new[0])!r:>8} | "
              f"K layer0 {tuple(kv_layer0(cache)[0].shape)}")
        nxt = new"""),

("md", """### Cell 11 — So sánh thời gian: không cache vs có cache, prompt ngắn và dài
Hai hàm cho cùng kết quả (greedy), khác nhau ở lượng tính toán. **Đoán trước:** với prompt 7 token, có cache nhanh hơn bao nhiêu lần? Với prompt ~1200 token thì sao? (Kết quả trên máy soạn bài nằm trong lecture.html mục 6 — đừng xem trước.)"""),
("code", """@torch.no_grad()
def generate_with_cache(ids, n):
    out = model(ids, use_cache=True)
    cache, nxt = get_cache(out), out.logits[:, -1:].argmax(-1)
    seq = torch.cat([ids, nxt], dim=1)
    for _ in range(n - 1):
        out = model(nxt, cache=cache, use_cache=True)
        cache, nxt = get_cache(out), out.logits[:, -1:].argmax(-1)
        seq = torch.cat([seq, nxt], dim=1)
    return seq

short_ids = ids
long_ids = tok("Hà Nội là thủ đô của Việt Nam, một thành phố có lịch sử hơn một nghìn năm. " * 60,
               return_tensors="pt").input_ids.to(DEVICE)
generate_with_cache(short_ids, 4); generate_no_cache(short_ids, 4)     # warm-up
for name, x in (("ngắn", short_ids), ("dài", long_ids)):
    with Timer() as a: s1 = generate_no_cache(x, 32)
    with Timer() as b: s2 = generate_with_cache(x, 32)
    print(f"prompt {name} {x.shape[1]:>5} token | không cache {a.ms:6.0f} ms | có cache {b.ms:6.0f} ms | "
          f"nhanh hơn {a.ms/b.ms:4.1f}x | giống nhau: {torch.equal(s1, s2)}")"""),

("md", """## C. Prefill vs decode

### Cell 12 — Đo theo độ dài prompt
Prompt là token ngẫu nhiên (chỉ để đo tốc độ). Prefill tính bằng **token vào/giây**, decode bằng **token ra/giây** — đừng nhầm hai con số này. Bản đầy đủ (lặp 3 lần, lưu CSV) là `03_prefill_vs_decode.py`."""),
("code", """import statistics

@torch.no_grad()
def bench(n_prompt, n_decode=32):
    x = torch.randint(100, 20000, (1, n_prompt), device=DEVICE)
    with Timer() as tp:
        out = model(x, use_cache=True, logits_to_keep=1)
    cache, nxt = get_cache(out), out.logits[:, -1:].argmax(-1)
    ts = []
    for _ in range(n_decode):
        with Timer() as td:
            out = model(nxt, cache=cache, use_cache=True)
        cache, nxt = get_cache(out), out.logits[:, -1:].argmax(-1)
        ts.append(td.ms)
    return tp.ms, statistics.median(ts)

bench(32)  # warm-up
rows = []
for n in (16, 128, 512, 2048, 4096):
    p, d = bench(n)
    rows.append((n, p, d))
    print(f"prompt {n:>5} | prefill {p:7.1f} ms ({n/p*1000:7.0f} tok vào/s) | decode {d:5.1f} ms/token ({1000/d:5.1f} tok ra/s)")"""),

("md", """### Cell 13 — Vẽ biểu đồ
**Câu hỏi:** prefill tăng theo độ dài prompt thế nào? Decode thay đổi nhiều không? Vì sao?"""),
("code", """import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 2, figsize=(10, 3.5))
ax[0].plot([r[0] for r in rows], [r[1] for r in rows], "o-"); ax[0].set(title="Prefill (≈ TTFT)", xlabel="token prompt", ylabel="ms")
ax[1].plot([r[0] for r in rows], [r[2] for r in rows], "o-", color="C1"); ax[1].set(title="Decode", xlabel="token prompt", ylabel="ms / token", ylim=(0, None))
for a in ax: a.set_xscale("log", base=2); a.grid(alpha=.3)
plt.tight_layout(); plt.show()"""),

("md", """## D. KV cache tốn bao nhiêu VRAM

### Cell 14 — Công thức vs đo thật
`2 × layers × kv_heads × head_dim × 2 byte`. **Tính tay trước** cho Qwen2.5-0.5B (24, 2, 64), rồi chạy để kiểm tra."""),
("code", """per_tok = kv_bytes_per_token(cfg)
print(f"công thức: {per_tok} byte/token = {per_tok/1024:.0f} KiB/token\\n")

@torch.no_grad()
def kv_measured(n):
    x = torch.randint(100, 20000, (1, n), device=DEVICE)
    c = get_cache(model(x, use_cache=True, logits_to_keep=1))
    k, v = kv_layer0(c)
    return (k.numel()*k.element_size() + v.numel()*v.element_size()) * cfg.num_hidden_layers

for n in (1024, 4096, 16384):
    print(f"{n:>6} token | công thức {n*per_tok/2**20:6.1f} MiB | đo từ tensor {kv_measured(n)/2**20:6.1f} MiB")
torch.cuda.empty_cache()"""),

("md", """## E. Thời gian nằm ở CPU hay GPU?

### Cell 15 — Tách một bước decode thành phần CPU và phần GPU
Không dùng profiler (vì profiler tự làm chậm code). `t_cpu`: từ lúc gọi `model(...)` tới lúc Python trả về. `t_tail`: phần GPU còn phải chạy sau đó. **Đoán trước:** GPU chiếm bao nhiêu % thời gian mỗi bước?"""),
("code", """import time, statistics
with torch.no_grad():
    c = get_cache(model(ids, use_cache=True)); x = ids[:, -1:]
    for _ in range(10): model(x, cache=c, use_cache=True)          # warm-up
    cpu, tail = [], []
    for _ in range(50):
        torch.cuda.synchronize(); t0 = time.perf_counter()
        model(x, cache=c, use_cache=True)
        t1 = time.perf_counter(); torch.cuda.synchronize(); t2 = time.perf_counter()
        cpu.append((t1 - t0) * 1000); tail.append((t2 - t1) * 1000)
tot = statistics.median([a + b for a, b in zip(cpu, tail)])
print(f"tổng {tot:.1f} ms | CPU chạy code + launch {statistics.median(cpu):.1f} ms | GPU chạy nốt {statistics.median(tail):.2f} ms")
print(f"-> CPU chiếm {100 * statistics.median(cpu) / tot:.0f}% mỗi bước decode")"""),

("md", """## Tự làm tiếp
1. Cell 2: đổi sang câu tiếng Anh cùng nghĩa — số token thay đổi thế nào?
2. Cell 11: thêm `n = 256`. Thời gian "không cache" tăng theo kiểu gì?
3. Cell 1: đổi model sang `Qwen/Qwen2.5-1.5B-Instruct` (sửa `load("Qwen/Qwen2.5-1.5B-Instruct")`) rồi chạy lại Cell 12. Decode chậm đi bao nhiêu lần? Ghi giả thuyết — sẽ kiểm chứng ở Chương 3.
4. Làm `quiz.html`."""),
]


def cell(kind, src, _n=[0]):
    _n[0] += 1
    cid = f"c{_n[0]:02d}"
    lines = src.splitlines(keepends=True)
    if kind == "md":
        return {"id": cid, "cell_type": "markdown", "metadata": {}, "source": lines}
    return {"id": cid, "cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": lines}


nb = {
    "cells": [cell(k, s) for k, s in CELLS],
    "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3 (ipykernel)", "language": "python"},
                 "language_info": {"name": "python"}},
    "nbformat": 4, "nbformat_minor": 5,
}
out = pathlib.Path(__file__).with_name("ch01_lab.ipynb")
out.write_text(json.dumps(nb, ensure_ascii=False, indent=1))
print("wrote", out)
