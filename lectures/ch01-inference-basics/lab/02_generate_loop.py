"""Lab 2 — Tự viết vòng lặp sinh token: KHÔNG cache vs CÓ KV cache."""
import torch
from common import load, Timer, DEVICE, kv_layer0, get_cache

tok, model = load()
prompt = "Hà Nội là thủ đô của"
ids = tok(prompt, return_tensors="pt").input_ids.to(DEVICE)
N_NEW = 64


@torch.no_grad()
def generate_no_cache(ids, n):
    """Mỗi bước đưa LẠI TOÀN BỘ chuỗi vào model -> tính lại attention cho token cũ."""
    seq = ids
    for _ in range(n):
        logits = model(seq, use_cache=False).logits
        nxt = logits[:, -1:].argmax(-1)                 # greedy
        seq = torch.cat([seq, nxt], dim=1)
    return seq


@torch.no_grad()
def generate_with_cache(ids, n, verbose=False):
    """Prefill 1 lần cho cả prompt, sau đó mỗi bước decode chỉ đưa 1 token mới vào."""
    out = model(ids, use_cache=True)                    # PREFILL
    cache = get_cache(out)
    nxt = out.logits[:, -1:].argmax(-1)
    seq = torch.cat([ids, nxt], dim=1)
    for step in range(n - 1):                           # DECODE
        out = model(nxt, cache=cache, use_cache=True)
        cache = get_cache(out)
        nxt = out.logits[:, -1:].argmax(-1)
        seq = torch.cat([seq, nxt], dim=1)
        if verbose and step in (0, 1, n - 2):
            k, _ = kv_layer0(cache)
            print(f"  decode bước {step+1:>2}: input shape={tuple(nxt.shape)}, "
                  f"K layer0 shape={tuple(k.shape)}  (batch, kv_heads, số token đã cache, head_dim)")
    return seq


generate_with_cache(ids, 4); generate_no_cache(ids, 4)     # warm-up (lần đầu chạy GPU luôn chậm hơn)
print(f"Prompt dài {ids.shape[1]} token, sinh thêm {N_NEW} token\n")
b = generate_with_cache(ids, N_NEW, verbose=True)
print("\nKết quả:", tok.decode(b[0, ids.shape[1]:], skip_special_tokens=True))

# So sánh thời gian với prompt NGẮN và prompt DÀI
long_text = "Hà Nội là thủ đô của Việt Nam, một thành phố có lịch sử hơn một nghìn năm. " * 60
long_ids = tok(long_text, return_tensors="pt").input_ids.to(DEVICE)
print(f"\n{'prompt':>7} | {'không cache':>12} | {'có cache':>9} | {'nhanh hơn':>9} | giống nhau?")
for name, x in (("ngắn", ids), ("dài", long_ids)):
    with Timer() as t_nc:
        a = generate_no_cache(x, N_NEW)
    with Timer() as t_c:
        b = generate_with_cache(x, N_NEW)
    print(f"{x.shape[1]:>7} | {t_nc.ms:>9.0f} ms | {t_c.ms:>6.0f} ms | {t_nc.ms / t_c.ms:>8.1f}x | {torch.equal(a, b)}")
print("\n(Có thể lệch vài token giữa 2 cách do sai số BF16 khi tính với shape khác nhau.)")
