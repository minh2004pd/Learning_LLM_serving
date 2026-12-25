"""Lab 1 — Mổ xẻ MỘT bước inference: text -> token -> logits -> token tiếp theo."""
import torch
from common import load, DEVICE

tok, model = load()
cfg = model.config
print(f"Model: {cfg.num_hidden_layers} layers, hidden={cfg.hidden_size}, "
      f"heads={cfg.num_attention_heads}, kv_heads={cfg.num_key_value_heads}, vocab={cfg.vocab_size}")

text = "Hà Nội là thủ đô của"
ids = tok(text, return_tensors="pt").input_ids.to(DEVICE)

# 1) Tokenization: chuỗi -> danh sách số nguyên
print("\n[1] Token ids :", ids[0].tolist())
print("    Token text:", [tok.decode([i]) for i in ids[0]])

# 2) Embedding: mỗi id -> một vector hidden_size chiều
emb = model.get_input_embeddings()(ids)
print("\n[2] Embedding shape:", tuple(emb.shape), " = (batch, số token, hidden)")

# 3) Forward toàn bộ model: ra logits cho MỌI vị trí
with torch.no_grad():
    out = model(ids)
print("\n[3] Logits shape  :", tuple(out.logits.shape), " = (batch, số token, vocab)")
print("    -> Chỉ hàng CUỐI dùng để chọn token tiếp theo.")

# 4) Logits -> xác suất -> chọn token
last = out.logits[0, -1].float()
probs = torch.softmax(last, dim=-1)
top = torch.topk(probs, 5)
print("\n[4] Top-5 ứng viên cho token tiếp theo:")
for p, i in zip(top.values, top.indices):
    print(f"    {tok.decode([int(i)])!r:>12}  p={p:.3f}")

# 5) Sampling với temperature: chia logits cho T rồi softmax
for T in (0.5, 1.0, 1.5):
    pT = torch.softmax(last / T, dim=-1)
    print(f"\n[5] T={T}: xác suất token top-1 = {pT.max():.3f}")
torch.manual_seed(0)
sampled = torch.multinomial(probs, 1)
print("\n    Greedy chọn:", repr(tok.decode([int(top.indices[0])])),
      "| Sampling (T=1) chọn:", repr(tok.decode([int(sampled)])))
