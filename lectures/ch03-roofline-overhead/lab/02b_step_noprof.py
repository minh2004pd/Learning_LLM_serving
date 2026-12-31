"""Lab 2b — Cùng vòng decode của lab 2 (forward tự viết, KV cache ~512 token), nhưng đo KHÔNG có profiler.

Lab 2 đo GPU bận = tổng kernel / thời gian thật, nhưng profiler làm chậm phía CPU. Ở đây đo lại đúng vòng lặp đó
không profiler, để ước tính % GPU bận khi chạy thật mà không phải ghép số của 2 thí nghiệm khác nhau.
"""
import statistics
import time
import torch
from common import load, get_cache

tok, model = load()
x = torch.randint(100, 20000, (1, 512), device="cuda")
with torch.no_grad():
    out = model(x, use_cache=True, logits_to_keep=1)
cache, nxt = get_cache(out), out.logits[:, -1:].argmax(-1)


@torch.no_grad()
def step():
    global cache, nxt
    o = model(nxt, cache=cache, use_cache=True)
    cache, nxt = get_cache(o), o.logits[:, -1:].argmax(-1)


for _ in range(5):
    step()                                                     # warm-up
torch.cuda.synchronize()
STEPS, runs = 10, []
for _ in range(5):                                             # 5 lần × 10 bước
    t0 = time.perf_counter()
    for _ in range(STEPS):
        step()
    torch.cuda.synchronize()
    runs.append((time.perf_counter() - t0) / STEPS * 1000)
print("Qwen2.5-0.5B BF16, eager, batch 1, KV cache ~512 token, giống lab 2 nhưng KHÔNG có profiler")
print("  ms/bước, 5 lần × 10 bước:", " ".join(f"{r:.2f}" for r in runs))
print(f"  trung vị: {statistics.median(runs):.2f} ms/bước")
