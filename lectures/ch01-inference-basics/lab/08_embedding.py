"""Lab 8 — Embedding: từ token id thành vector, vector thay đổi qua từng layer, rồi đổi lại thành token id.

Đo trên Qwen2.5-0.5B (FP32 để so số chính xác):
  1. Bảng embedding nằm ở đâu, to cỡ nào; LM head có dùng chung ma trận không (tie_word_embeddings).
  2. Tra bảng = nhân vector one-hot với ma trận (kiểm tra bằng số).
  3. Bảng học được gì: token nào có vector gần nhau nhất.
  4. Cùng token " bank" ở 2 ngữ cảnh: giống nhau ở embedding, khác dần qua các layer.
  5. Vector của token cuối qua từng layer: độ dài, độ giống với embedding ban đầu.
  6. Đọc thử vector giữa chừng ra token (logit lens): norm cuối + LM head.
  7. Đổi vector cuối về id: logits = vector cuối · từng hàng của bảng embedding.
Ghi: results/lab8_embedding.txt (output) và results/lab8_embedding.json (cho hình).
Lưu ý: hidden_states[i] = vector sau i layer (i = 0: embedding). hidden_states[24] (cuối) ĐÃ qua RMSNorm cuối.
"""
import json
import pathlib
import torch
import torch.nn.functional as F
from transformers import AutoModelForCausalLM, AutoTokenizer
from common import MODEL_ID, DEVICE

tok = AutoTokenizer.from_pretrained(MODEL_ID)
m = AutoModelForCausalLM.from_pretrained(MODEL_ID, dtype=torch.float32).to(DEVICE).eval()
E = m.model.embed_tokens.weight                      # (vocab, hidden)
NL = m.config.num_hidden_layers
n_params = sum(p.numel() for p in m.parameters())
d = lambda i: repr(tok.decode([int(i)]))

# 1. bảng embedding
print("1) BẢNG EMBEDDING")
print(f"   model.embed_tokens = {m.model.embed_tokens} → ma trận {tuple(E.shape)} = {E.numel():,} tham số "
      f"= {E.numel() / n_params * 100:.1f}% của {n_params:,} tham số")
print(f"   lm_head = {m.lm_head} | tie_word_embeddings = {m.config.tie_word_embeddings} | "
      f"lm_head và embedding là CÙNG một tensor: {m.lm_head.weight.data_ptr() == E.data_ptr()}")

# 2. tra bảng = one-hot × ma trận
ids = tok("Hà Nội là thủ đô của", return_tensors="pt").input_ids.to(DEVICE)
i = int(ids[0, -1])                                  # token cuối " của" — cũng là token dùng ở mục 5–7
row = m.model.embed_tokens(torch.tensor([i], device=DEVICE))[0]
onehot = F.one_hot(torch.tensor([i], device=DEVICE), E.shape[0]).float()
print(f"\n2) TRA BẢNG: token {d(i)} có id {i} → lấy hàng {i}: 896 số, 5 số đầu = "
      + ", ".join(f"{x:.4f}" for x in row[:5].tolist()))
print(f"   giống hệt one-hot × ma trận: {torch.allclose(row, (onehot @ E)[0])}")
print(f"   id kề bên không liên quan nghĩa: id {i + 1} = {d(i + 1)}, id {i - 1} = {d(i - 1)}")

# 3. bảng học được gì
print("\n3) TOKEN GẦN NHAU TRONG BẢNG (cos giữa các hàng, bỏ chính nó)")
En = F.normalize(E, dim=-1)
for w in [" Monday", " cat", " Paris", " seven"]:
    t = tok(w, add_special_tokens=False).input_ids
    assert len(t) == 1, w
    sim = En @ En[t[0]]
    top = sim.topk(6)
    print(f"   {w!r:>10}: " + ", ".join(f"{d(k)} {v:.2f}" for v, k in zip(top.values[1:], top.indices[1:])))

# 4. cùng token, khác ngữ cảnh
s1, s2 = "I sat on the river bank", "I put money in the bank"
a, b = tok(s1, return_tensors="pt").input_ids.to(DEVICE), tok(s2, return_tensors="pt").input_ids.to(DEVICE)
assert a[0, -1] == b[0, -1] == tok(" bank", add_special_tokens=False).input_ids[0]
with torch.no_grad():
    h1 = m(a, output_hidden_states=True).hidden_states
    h2 = m(b, output_hidden_states=True).hidden_states
cos_bank = [F.cosine_similarity(h1[l][0, -1], h2[l][0, -1], dim=0).item() for l in range(NL)]
print(f"\n4) CÙNG TOKEN ' bank': {s1!r} vs {s2!r}")
print(f"   số token: {a.shape[1]} và {b.shape[1]} → ' bank' đứng cùng vị trí, khác nhau chỉ do ngữ cảnh")
print("   cos theo số layer đã đi qua (0 = embedding):")
print("   " + "  ".join(f"{l}:{cos_bank[l]:.2f}" for l in range(NL)))

# 5. token cuối qua từng layer
with torch.no_grad():
    hs = m(ids, output_hidden_states=True).hidden_states
last = [h[0, -1] for h in hs]
norms = [last[l].norm().item() for l in range(NL)]
cos0 = [F.cosine_similarity(last[0], last[l], dim=0).item() for l in range(NL)]
print(f"\n5) TOKEN CUỐI {d(ids[0, -1])} QUA TỪNG LAYER (chưa tính norm cuối)")
print(f"   (chỉ tới 23: hidden_states[{NL}] đã qua RMSNorm cuối nên không so cùng thang được)")
print("   độ dài vector:       " + "  ".join(f"{l}:{norms[l]:.1f}" for l in range(0, NL, 2)) + f"  23:{norms[23]:.1f}")
print("   cos với embedding:   " + "  ".join(f"{l}:{cos0[l]:.2f}" for l in range(0, NL, 2)) + f"  23:{cos0[23]:.2f}")

# 6. logit lens
print("\n6) ĐỌC THỬ VECTOR GIỮA CHỪNG RA TOKEN (norm cuối + LM head), top-3:")
lens = []
with torch.no_grad():
    for l in list(range(0, NL, 4)) + [NL - 1, NL]:
        h = last[l] if l == NL else m.model.norm(last[l])      # hidden_states[24] đã có norm
        p = m.lm_head(h).softmax(-1)
        t = p.topk(3)
        lens.append({"layer": l, "top": [[tok.decode([int(k)]), round(v.item(), 2)] for v, k in zip(t.values, t.indices)]})
        print(f"   sau {l:>2} layer: " + ", ".join(f"{d(k)} {v:.2f}" for v, k in zip(t.values, t.indices)))

# 7. đổi vector cuối về id
with torch.no_grad():
    logits = m(ids).logits[0, -1]
    manual = last[NL] @ E.T                                      # vector cuối · từng hàng của bảng embedding
best = int(logits.argmax())
print(f"\n7) ĐỔI VỀ ID: logits = vector cuối (đã norm) · từng hàng của bảng embedding")
print(f"   tự tính khớp logits của model: {torch.allclose(manual, logits, atol=1e-3)} | "
      f"argmax = id {best} = {d(best)} | tokenizer.decode → {tok.decode([best])!r}")

out = pathlib.Path(__file__).resolve().parent.parent / "results" / "lab8_embedding.json"
out.write_text(json.dumps({"cos_bank": cos_bank, "norms_last": norms, "cos0_last": cos0, "lens": lens,
                           "sentences": [s1, s2]}, ensure_ascii=False))
print(f"\nđã ghi {out.name}")
