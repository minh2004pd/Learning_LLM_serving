"""Lab 6 — Tính logits cho mọi vị trí hay chỉ vị trí cuối: prefill chênh bao nhiêu?

Lab 3 (script) gọi model(x) -> logits cho MỌI vị trí; notebook cell 12 gọi model(x, logits_to_keep=1).
Lab này đo cả hai cách trong cùng một lần chạy để biết chênh lệch prefill giữa hai bảng là do phương pháp hay do dao động.
"""
import statistics
import torch
from common import load, Timer, DEVICE

tok, model = load()
V = model.config.vocab_size


@torch.no_grad()
def prefill(n, keep):
    x = torch.randint(100, 20000, (1, n), device=DEVICE)
    with Timer() as t:
        model(x, use_cache=True, **({"logits_to_keep": 1} if keep else {}))
    return t.ms


for _ in range(3): prefill(256, True); prefill(256, False)      # warm-up
print(f"{'prompt':>7} | {'mọi vị trí (ms)':>15} | {'chỉ vị trí cuối (ms)':>20} | {'chênh':>6} | logits bỏ đi (MiB)")
for n in (1024, 2048, 4096):
    full = statistics.median(prefill(n, False) for _ in range(5))
    last = statistics.median(prefill(n, True) for _ in range(5))
    print(f"{n:>7} | {full:>15.1f} | {last:>20.1f} | {full / last:>5.2f}x | {n * V * 2 / 2**20:>8.0f}")
print("\n(median 5 lần mỗi ô; logits BF16 = 2 byte; vocab =", V, ")")
