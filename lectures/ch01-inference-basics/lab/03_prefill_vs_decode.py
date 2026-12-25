"""Lab 3 — Đo thời gian prefill (≈ TTFT) và decode (thời gian/token) theo độ dài prompt."""
import csv, statistics, pathlib
import torch
from common import load, Timer, DEVICE, get_cache

tok, model = load()
OUT = pathlib.Path(__file__).resolve().parent.parent / "results"
OUT.mkdir(exist_ok=True)
LENGTHS = [16, 64, 256, 1024, 2048, 4096]
N_DECODE = 32
REPEAT = 3


@torch.no_grad()
def run(n_prompt):
    ids = torch.randint(100, 20000, (1, n_prompt), device=DEVICE)   # token ngẫu nhiên: chỉ đo tốc độ
    with Timer() as tp:
        out = model(ids, use_cache=True)
    cache, nxt = get_cache(out), out.logits[:, -1:].argmax(-1)
    times = []
    for _ in range(N_DECODE):
        with Timer() as td:
            out = model(nxt, cache=cache, use_cache=True)
        cache, nxt = get_cache(out), out.logits[:, -1:].argmax(-1)
        times.append(td.ms)
    return tp.ms, statistics.median(times)


run(32)                                                     # warm-up
rows = []
print(f"{'prompt':>7} | {'prefill ms':>10} | {'prefill tok/s':>13} | {'decode ms/tok':>13} | {'decode tok/s':>12}")
for n in LENGTHS:
    res = [run(n) for _ in range(REPEAT)]
    p = statistics.median(r[0] for r in res)
    d = statistics.median(r[1] for r in res)
    rows.append(dict(prompt_len=n, prefill_ms=round(p, 2), decode_ms_per_tok=round(d, 2)))
    print(f"{n:>7} | {p:>10.1f} | {n / p * 1000:>13.0f} | {d:>13.2f} | {1000 / d:>12.1f}")

with open(OUT / "prefill_decode.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)

import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 2, figsize=(10, 4))
x = [r["prompt_len"] for r in rows]
ax[0].plot(x, [r["prefill_ms"] for r in rows], "o-"); ax[0].set(title="Prefill (≈ TTFT)", xlabel="số token prompt", ylabel="ms")
ax[1].plot(x, [r["decode_ms_per_tok"] for r in rows], "o-", color="C1"); ax[1].set(title="Decode: ms mỗi token", xlabel="số token prompt", ylabel="ms/token")
for a in ax: a.set_xscale("log", base=2); a.grid(alpha=.3)
fig.tight_layout(); fig.savefig(OUT / "prefill_decode.png", dpi=120)
print("\nĐã lưu results/prefill_decode.csv và results/prefill_decode.png")
