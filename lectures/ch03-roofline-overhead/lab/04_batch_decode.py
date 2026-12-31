"""Lab 4 — Tăng batch: mỗi bước decode chậm thêm bao nhiêu, và tổng số token/s tăng bao nhiêu?

Qwen2.5-0.5B BF16, prompt 32 token giống nhau cho mọi request, greedy, sinh 64 token.
TPOT(b) đo như lab 3; throughput = b / TPOT (token/s cho cả batch).
  (a) eager mặc định: b = 1, 2, 4, 8, 16, 32, 64
  (b) static cache + torch.compile: cùng các batch (mỗi batch size phải biên dịch/chụp graph lại)
Lý thuyết: mỗi bước đọc weights 1 lần cho cả batch → FLOP/byte ≈ b (Ch3 mục 3.5). Khi còn memory-bound, tăng b gần như "miễn phí".
"""
import csv
import pathlib
import statistics
import time
import torch
from common import load

tok, model = load()
N = 64
rows = []


def gen(ids, n, **kw):
    torch.cuda.synchronize(); t0 = time.perf_counter()
    with torch.no_grad():
        model.generate(ids, attention_mask=torch.ones_like(ids), max_new_tokens=n, min_new_tokens=n, do_sample=False, **kw)
    torch.cuda.synchronize()
    return time.perf_counter() - t0


print(f"{'cấu hình':<26} {'batch':>5} | {'TPOT (ms)':>9} | {'token/s cả batch':>16}")
for label, kw, bs in [("eager", {}, [1, 2, 4, 8, 16, 32, 64]), ("static + compile", {"cache_implementation": "static"}, [1, 2, 4, 8, 16, 32, 64])]:
    for b in bs:
        ids = torch.randint(100, 20000, (1, 32), device="cuda").repeat(b, 1)
        for _ in range(2): gen(ids, N + 1, **kw)                       # biên dịch / warm-up
        t1 = statistics.median(gen(ids, 1, **kw) for _ in range(5))
        tn = statistics.median(gen(ids, N + 1, **kw) for _ in range(5))
        tpot = (tn - t1) / N * 1000
        rows.append([label, b, round(tpot, 2), round(b / tpot * 1000, 1)])
        print(f"{label:<26} {b:>5} | {tpot:>9.2f} | {b / tpot * 1000:>16.1f}", flush=True)
out = pathlib.Path(__file__).resolve().parent.parent / "results" / "lab4_batch_decode.csv"
with out.open("w", newline="") as f:
    w = csv.writer(f); w.writerow(["config", "batch", "tpot_ms", "tok_per_s"]); w.writerows(rows)
print("đã ghi", out.name)
