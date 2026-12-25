"""Lab 7 — Mỗi head học nhìn vào đâu? Đo trọng số attention thật của 24 layer x 14 head.

Ý tưởng: cho model đọc câu, lấy ma trận trọng số attention (sau softmax) của từng query head,
rồi tính vài "điểm" đơn giản để tìm head có kiểu chú ý rõ ràng:
  1. previous-token: trọng số từ token i tới token i-1 (token đứng ngay trước). Tính từ i = 2:
     hàng 1 chỉ có 2 lựa chọn và cột 0 là "attention sink" (mục 4), nên hàng 1 sẽ thổi phồng điểm.
  2. induction: chuỗi ngẫu nhiên lặp lại 2 lần; ở lần 2, token i nhìn vào token NGAY SAU lần xuất hiện trước của nó.
  3. chủ ngữ: từ động từ, trọng số tới danh từ chủ ngữ (so với danh từ gây nhiễu nằm gần động từ hơn).
  4. attention sink: phần trọng số đổ vào token đầu tiên.
  5. kiểm tra: con số trong ô đúng là softmax(q·k/√64) — tự tính lại từ q_proj, k_proj, RoPE (không có v).
  6. thí nghiệm nhân quả: tắt previous-token head rồi đo lại induction head và độ chính xác đoán token lặp lại
     (3 seed, 3 head đối chứng chọn ngẫu nhiên trong cùng layer).
  7. cùng nhóm GQA (chung K,V), khác q -> khác kiểu nhìn.

Vì sao dùng attn_implementation="eager": đường SDPA mặc định không trả ra ma trận trọng số.
Vì sao FP32: để đọc trọng số chính xác hơn BF16 (ước tính: 494M tham số x 4 byte ≈ 2 GB weights, vẫn vừa 6 GB).
Ghi ra: results/lab7_heads.txt (in ra màn hình) và results/lab7_heads.json (cho hình + mô phỏng).
"""
import json
import pathlib
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from transformers.models.qwen2.modeling_qwen2 import apply_rotary_pos_emb
from common import MODEL_ID, DEVICE

tok = AutoTokenizer.from_pretrained(MODEL_ID)
model = AutoModelForCausalLM.from_pretrained(
    MODEL_ID, dtype=torch.float32, attn_implementation="eager").to(DEVICE).eval()
cfg = model.config
NL, NH = cfg.num_hidden_layers, cfg.num_attention_heads


@torch.no_grad()
def attentions(ids):
    """(layer, query head, token hỏi, token được nhìn) — mỗi hàng cộng lại = 1."""
    out = model(ids.to(DEVICE), output_attentions=True)
    return torch.stack(out.attentions)[:, 0].float().cpu()


def encode(text):
    enc = tok(text, return_tensors="pt", return_offsets_mapping=True)
    return enc.input_ids, enc.offset_mapping[0].tolist(), [tok.decode([i]) for i in enc.input_ids[0]]


def tok_of(text, offsets, word):
    """Vị trí token chứa ký tự đầu của word (lần xuất hiện đầu tiên)."""
    c = text.index(word)
    return next(k for k, (a, b) in enumerate(offsets) if a <= c < b)


def name(i):
    return f"L{i // NH}H{i % NH}"


print(f"Model: {MODEL_ID} | {NL} layer x {NH} query head = {NL * NH} head | eager, FP32\n")

# ---------- 1. previous-token head ----------
SENTS = ["The keys to the old wooden cabinet are on the table.",
         "The doctor who treated my grandmother was very kind.",
         "Hôm qua, cô giáo mà các em học sinh rất yêu quý đã nghỉ hưu."]
prev = []
for s in SENTS:
    A = attentions(encode(s)[0])
    T = A.shape[-1]
    prev.append(torch.stack([A[:, :, i, i - 1] for i in range(2, T)], -1).mean(-1))
prev = torch.stack(prev)                                    # (câu, layer, head)
order = prev.mean(0).flatten().argsort(descending=True)
print("1) PREVIOUS-TOKEN: trọng số trung bình từ token i tới token i-1, i >= 2 (3 câu, gồm 1 câu tiếng Việt)")
for i in order[:3]:
    print(f"   {name(int(i)):>6}: " + "  ".join(f"{float(x):.2f}" for x in prev[:, i // NH, i % NH]))
print(f"   (đối chứng) trung bình mọi head: {float(prev.mean()):.2f}")
print("   token của câu tiếng Việt:", encode(SENTS[2])[2], "\n")
PREV = int(order[0])

# ---------- 2. induction head ----------
N = 30
ind, prev_rand = [], []
for seed in range(3):
    g = torch.Generator().manual_seed(seed)
    r = torch.randint(1000, 20000, (1, N), generator=g)
    A = attentions(torch.cat([r, r], 1))
    # token ở vị trí N+k (lần 2) giống token k; token ngay sau lần trước là k+1 = (N+k) - N + 1
    ind.append(torch.stack([A[:, :, i, i - N + 1] for i in range(N, 2 * N - 1)], -1).mean(-1))
    prev_rand.append(float(torch.stack([A[PREV // NH, PREV % NH, i, i - 1] for i in range(2, 2 * N)]).mean()))
ind = torch.stack(ind)
order = ind.mean(0).flatten().argsort(descending=True)
print(f"2) INDUCTION: {N} token ngẫu nhiên lặp 2 lần; ở lần 2, trọng số tới token ngay sau lần xuất hiện trước (3 seed)")
for i in order[:3]:
    print(f"   {name(int(i)):>6}: " + "  ".join(f"{float(x):.2f}" for x in ind[:, i // NH, i % NH]))
print(f"   (đối chứng) trung bình mọi head: {float(ind.mean()):.2f}")
IND3 = [int(i) for i in order[:3]]
print(f"   head {name(PREV)} (previous-token ở mục 1) trên 3 chuỗi ngẫu nhiên này: "
      + "  ".join(f"{x:.2f}" for x in prev_rand) + " → vẫn nhìn token trước dù chuỗi vô nghĩa\n")

# ---------- 3. head nhìn về chủ ngữ ----------
SUBJ = [("The keys to the old wooden cabinet are on the table.", "keys", "cabinet", " are"),
        ("In my opinion, the doctor who treated my grandmother was very kind.", "doctor", "grandmother", " was"),
        ("Every night, the dogs that live next to our house bark loudly.", "dogs", "house", " bark"),
        ("As expected, the teacher of the students in the back row is angry.", "teacher", "row", " is"),
        ("This morning the boxes on the shelf near the window were empty.", "boxes", "window", " were"),
        ("Under the bridge, the girl with the red umbrella smiles.", "girl", "umbrella", " smiles")]
rows = []
for s, subj, dis, verb in SUBJ:
    ids, off, toks = encode(s)
    si, di, vi = tok_of(s, off, subj), tok_of(s, off, dis), tok_of(s, off, verb)
    A = attentions(ids)
    rows.append((s, toks, si, di, vi, A))
# chọn head: trọng số động từ -> chủ ngữ cao nhất ở câu TỆ nhất (để không chọn head chỉ may ở 1 câu)
score = torch.stack([A[:, :, vi, si] for _, _, si, _, vi, A in rows]).min(0).values
# loại head mà chủ ngữ không phải token được nhìn nhiều nhất ở mọi câu
top1 = torch.stack([(A[:, :, vi].argmax(-1) == si) for _, _, si, _, vi, A in rows]).all(0)
cand = [int(i) for i in (score * top1).flatten().argsort(descending=True) if top1.flatten()[i]]
SUBJH = cand[0]
L, H = SUBJH // NH, SUBJH % NH
print(f"3) CHỦ NGỮ: lọc head mà ở CẢ 6 câu, từ động từ, chủ ngữ là token được nhìn nhiều nhất: {len(cand)}/{NL * NH} head qua lọc")
print(f"   chọn {name(SUBJH)} (trọng số tới chủ ngữ ở câu tệ nhất cao nhất). 6/6 là TIÊU CHÍ CHỌN, chưa phải bằng chứng:")
print(f"   {'động từ':>8} | {'chủ ngữ':>9} | {'danh từ gần':>13} | xa (token)")
for s, toks, si, di, vi, A in rows:
    w = A[L, H, vi]
    print(f"   {toks[vi]:>8} | {toks[si]:>6} {float(w[si]):.2f} | {toks[di]:>9} {float(w[di]):.2f} | {vi - si}")
HOLD = [("The flowers in the small garden behind the school are beautiful.", "flowers", "school", " are"),
        ("Yesterday the man with the two large black dogs was tired.", "man", "dogs", " was"),
        ("The pictures that my brother painted last summer hang in the hall.", "pictures", "summer", " hang"),
        ("Last week, the cars parked near the old church were stolen.", "cars", "church", " were")]
print(f"   KIỂM TRA TRÊN 4 CÂU MỚI (không dùng để chọn head):")
held_ok = 0
for s, subj, dis, verb in HOLD:
    ids, off, toks = encode(s)
    si2, di2, vi2 = tok_of(s, off, subj), tok_of(s, off, dis), tok_of(s, off, verb)
    w = attentions(ids)[L, H, vi2]
    top = int(w.argmax()); held_ok += top == si2
    print(f"   {toks[vi2]:>8} | {toks[si2]:>8} {float(w[si2]):.2f} | {toks[di2]:>8} {float(w[di2]):.2f} | "
          f"nhìn nhiều nhất: {toks[top]!r} {float(w[top]):.2f}")
print(f"   → câu mới: chủ ngữ là token được nhìn nhiều nhất ở {held_ok}/4 câu")
other = [float(A[L, H, q, si]) for _, toks, si, _, vi, A in rows for q in range(si + 2, len(toks)) if q != vi]
print(f"   lưu ý: từ các token KHÔNG phải động từ, head này cũng nhìn chủ ngữ trung bình {sum(other) / len(other):.2f}"
      " → nó là 'head hay nhìn về danh từ chủ ngữ', không chỉ dùng cho động từ.\n")

# ---------- 4. attention sink ----------
sink = []
for s, toks, si, di, vi, A in rows:
    sink.append(A[:, :, 2:, 0].mean(-1))                   # từ hàng 2: hàng 0 chỉ nhìn chính nó, hàng 1 trùng với "token trước"
sink = torch.stack(sink).mean(0)                           # (layer, head)
print("4) ATTENTION SINK: phần trọng số đổ vào token ĐẦU TIÊN (trung bình 14 head, 6 câu tiếng Anh ở mục 3)")
print("   token đầu của 6 câu:", [r_[1][0] for r_ in rows])
print("   layer:  " + " ".join(f"{l:>4}" for l in range(0, NL, 3)))
print("   token0: " + " ".join(f"{float(sink[l].mean()):>4.2f}" for l in range(0, NL, 3)))
print(f"   trung bình layer 2-23: {float(sink[2:].mean()):.2f}")
Avi = attentions(encode(SENTS[2])[0])
print("   induction head trên câu tiếng Việt KHÔNG có gì lặp lại — trọng số vào token đầu (trung bình hàng 2..cuối): "
      + "  ".join(f"{name(i)} {float(Avi[i // NH, i % NH, 2:, 0].mean()):.2f}" for i in IND3))

# ---------- 5. con số trong ô là gì? tự tính lại từ q, k ----------
s, toks, si, di, vi, A = rows[0]
L, H = SUBJH // NH, SUBJH % NH
att = model.model.layers[L].self_attn
cap = {}
hk = att.register_forward_hook(lambda m, a, kw, o: cap.update(x=kw["hidden_states"], pe=kw["position_embeddings"]),
                               with_kwargs=True)
attentions(encode(s)[0]); hk.remove()
with torch.no_grad():
    x, (cos, sin) = cap["x"], cap["pe"]
    T, hd = x.shape[1], cfg.hidden_size // NH
    q = att.q_proj(x).view(1, T, NH, hd).transpose(1, 2)
    k = att.k_proj(x).view(1, T, cfg.num_key_value_heads, hd).transpose(1, 2)
    q, k = apply_rotary_pos_emb(q, k, cos, sin)                 # RoPE: xoay q, k theo vị trí
    j = H // (NH // cfg.num_key_value_heads)                     # KV head mà query head H dùng (GQA)
    sc = (q[0, H] @ k[0, j].T) / hd ** 0.5                       # điểm = q·k/√64, chưa có v
    sc = sc.masked_fill(torch.triu(torch.ones(T, T, dtype=torch.bool, device=DEVICE), 1), float("-inf"))
    w = sc.softmax(-1).cpu()
print(f"5) CON SỐ TRONG Ô: tự tính softmax(q·k/√{hd}) cho {name(SUBJH)} (q của query head {H}, k của KV head {j})")
print(f"   chênh lệch lớn nhất so với trọng số model trả ra: {float((w - A[L, H]).abs().max()):.1e}")
print(f"   hàng {toks[vi]!r}:  token | điểm q·k/√{hd} | trọng số sau softmax")
for c in range(vi + 1):
    print(f"   {toks[c]:>10} | {float(sc[vi, c]):>6.2f} | {float(w[vi, c]):.2f}")
print("   → trọng số chỉ dùng q và k. v dùng ở bước SAU: đầu ra head = Σ trọng số × v.\n")

# ---------- 6. nhân quả: tắt previous-token head ----------
SEEDS = [0, 1, 2]
seqs = []
for seed in SEEDS:
    g = torch.Generator().manual_seed(seed)
    r = torch.randint(1000, 20000, (1, N), generator=g)
    seqs.append(r)


@torch.no_grad()
def run_ablate(heads):
    """Tắt head = đặt đầu ra 64 số của head đó về 0 trước o_proj. Trả: điểm induction (TB 3 seed), số đoán đúng."""
    hs = [model.model.layers[l].self_attn.o_proj.register_forward_pre_hook(
        lambda m, a, h=h: (a[0].index_fill(-1, torch.arange(h * 64, (h + 1) * 64, device=DEVICE), 0.),))
          for l, h in heads]
    sc, acc, acc1 = torch.zeros(len(IND3)), 0, 0
    for r in seqs:
        out = model(torch.cat([r, r], 1).to(DEVICE), output_attentions=True)
        sc += torch.tensor([float(torch.stack([out.attentions[i // NH][0, i % NH, t, t - N + 1]
                                               for t in range(N, 2 * N - 1)]).mean()) for i in IND3]) / len(seqs)
        pred = out.logits[0, N:2 * N - 1].argmax(-1).cpu()      # vị trí N+k đoán token N+k+1 = r[k+1]
        acc += int((pred == r[0, 1:]).sum())
        pred1 = out.logits[0, 1:N - 1].argmax(-1).cpu()         # lần 1: chưa có bản trước để chép
        acc1 += int((pred1 == r[0, 2:]).sum())
    for x in hs: x.remove()
    return sc, acc, acc1


Lp, Hp = PREV // NH, PREV % NH
gc = torch.Generator().manual_seed(0)
CTRL = [int(h) for h in torch.randperm(NH, generator=gc) if int(h) != Hp][:3]
PREV3 = [int(i) for i in prev.mean(0).flatten().argsort(descending=True)[:3]]
n2, n1 = len(SEEDS) * (N - 1), len(SEEDS) * (N - 2)
print(f"6) NHÂN QUẢ: tắt head rồi đo lại (chuỗi {N} token ngẫu nhiên lặp 2 lần, TB {len(SEEDS)} seed)")
print(f"   {'tắt head':>22} | " + " | ".join(f"{name(i):>6}" for i in IND3) + f" | đoán đúng: lần 2 (/{n2}) | lần 1 (/{n1})")
res = {}
cases = [("không tắt", []), (name(PREV), [(Lp, Hp)])] + [(f"L{Lp}H{h} (đối chứng)", [(Lp, h)]) for h in CTRL] + \
        [("+".join(name(i) for i in PREV3), [(i // NH, i % NH) for i in PREV3])]
for label, heads in cases:
    sc, acc, acc1 = run_ablate(heads)
    res[label] = sc
    print(f"   {label:>22} | " + " | ".join(f"{float(x):>6.2f}" for x in sc) + f" | {acc:>3}/{n2} = {acc / n2:.0%} | {acc1}/{n1}")
drop = res["không tắt"] - res[name(PREV)]
INDF = IND3[int(drop.argmax())]                                # induction head phụ thuộc previous-token head nhiều nhất
print(f"   → head dùng để minh họa (giảm nhiều nhất khi tắt {name(PREV)}): {name(INDF)}\n")

# ---------- 7. cùng nhóm GQA, khác q -> khác kiểu nhìn ----------
s, toks, si, di, vi, A = rows[0]
Lp, Hp = PREV // NH, PREV % NH
grp = NH // cfg.num_key_value_heads
g0 = (Hp // grp) * grp
print(f"7) CÙNG NHÓM GQA: layer {Lp}, query head {g0}-{g0 + grp - 1} dùng chung KV head {Hp // grp} (câu: {s!r})")
for h in range(g0, g0 + grp):
    T = A.shape[-1]
    pv = float(torch.stack([A[Lp, h, i, i - 1] for i in range(2, T)]).mean())
    sk = float(A[Lp, h, 2:, 0].mean())
    print(f"   L{Lp}H{h}: nhìn token trước {pv:.2f} | nhìn token đầu {sk:.2f}")
print("   → chung K,V nhưng q khác nên kiểu nhìn khác.\n")

# ---------- lưu dữ liệu cho hình + mô phỏng ----------
WORDS = " apple river seven chair music green window doctor".split(" ")[1:]
wid = tok(" " + " ".join(WORDS), return_tensors="pt").input_ids
assert wid.shape[1] == len(WORDS), "mỗi từ phải là đúng 1 token"
wseq = torch.cat([wid, wid], 1)
Aw = attentions(wseq)
nw = len(WORDS)
wind = float(torch.stack([Aw[INDF // NH, INDF % NH, i, i - nw + 1] for i in range(nw, 2 * nw - 1)]).mean())
print(f"8) CHUỖI TỪ LẶP LẠI (dùng trong hình): {WORDS} x 2")
print(f"   head {name(INDF)} ở lần 2, trọng số trung bình tới 'từ ngay sau lần trước': {wind:.2f}")
with torch.no_grad():
    lw = model(wseq.to(DEVICE)).logits[0].argmax(-1).cpu()
print("   model đoán token kế ở lần 2: " + ", ".join(f"{tok.decode([int(wseq[0, i])])!r}→{tok.decode([int(lw[i])])!r}"
                                                for i in range(nw, 2 * nw - 1)))


def pack(toks, A):
    """attn[layer][head][q] = trọng số (đơn vị %, làm tròn) từ token q tới token 0..q."""
    return {"tokens": toks, "attn": [[[[round(float(x) * 100) for x in row[:q + 1]] for q, row in enumerate(Ah)]
                                      for Ah in Al] for Al in A]}


s0 = rows[0]
data = {"model": MODEL_ID, "layers": NL, "heads": NH,
        "heads_found": {"previous_token": name(PREV), "induction": name(INDF), "subject": name(SUBJH)},
        "examples": [
            {"id": "subject", "label": "Câu có chủ ngữ ở xa", **pack(s0[1], s0[5]), "query": s0[4], "subject": s0[2]},
            {"id": "repeat", "label": "Chuỗi từ lặp lại 2 lần", **pack([tok.decode([i]) for i in wseq[0]], Aw)},
            {"id": "vi", "label": "Câu tiếng Việt", **pack(encode(SENTS[2])[2], attentions(encode(SENTS[2])[0]))},
        ]}
p = pathlib.Path(__file__).resolve().parent.parent / "results" / "lab7_heads.json"
p.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")))
print(f"đã ghi {p.name} ({p.stat().st_size // 1024} KiB)")
