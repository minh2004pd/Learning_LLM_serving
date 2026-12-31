"""Lab 5 — Đo TTFT / TPOT / ITL cho đúng: nhiều request, báo phân vị, ghi điều kiện phần cứng lúc đo.

Qwen2.5-0.5B BF16, eager, batch 1, 24 request lần lượt; prompt dài ngẫu nhiên 64–2048 token; sinh 64 token mỗi request.
Vòng sinh viết tay (như Ch1) để có mốc thời gian từng token:
  TTFT = từ lúc nhận request tới khi có token đầu (prefill + chọn token đầu)
  ITL  = khoảng cách giữa 2 token liên tiếp;  TPOT của 1 request = trung bình ITL của nó
Song song, một luồng phụ hỏi nvidia-smi mỗi 200 ms: xung nhịp SM, công suất, pstate — để biết GPU chạy ở trạng thái nào.
"""
import csv
import pathlib
import random
import statistics
import subprocess
import threading
import time
import torch
from common import load, get_cache

tok, model = load()
samples, stop = [], threading.Event()


def poll():
    q = "clocks.sm,clocks.mem,power.draw,pstate,temperature.gpu"
    while not stop.is_set():
        o = subprocess.run(["nvidia-smi", f"--query-gpu={q}", "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout.strip()
        samples.append(o.split(", ")); time.sleep(0.2)


@torch.no_grad()
def request(n_prompt, n_out=64):
    x = torch.randint(100, 20000, (1, n_prompt), device="cuda")
    torch.cuda.synchronize(); t0 = time.perf_counter()
    out = model(x, use_cache=True, logits_to_keep=1)
    nxt = out.logits[:, -1:].argmax(-1); cache = get_cache(out)
    nxt.item()                                                   # chờ token đầu thật sự có (đồng bộ)
    stamps = [time.perf_counter()]
    for _ in range(n_out - 1):
        out = model(nxt, cache=cache, use_cache=True)
        nxt = out.logits[:, -1:].argmax(-1); cache = get_cache(out)
        nxt.item()                                               # mỗi token phải về CPU (như streaming thật)
        stamps.append(time.perf_counter())
    itl = [(b - a) * 1000 for a, b in zip(stamps, stamps[1:])]
    return (stamps[0] - t0) * 1000, itl


for _ in range(3): request(256, 8)                               # warm-up
random.seed(0)
th = threading.Thread(target=poll, daemon=True); th.start()
rows, all_itl = [], []
for i in range(24):
    n = random.randint(64, 2048)
    ttft, itl = request(n)
    rows.append([n, round(ttft, 2), round(statistics.mean(itl), 2)]); all_itl += itl
stop.set(); th.join()

pct = lambda xs, p: statistics.quantiles(xs, n=100, method="inclusive")[p - 1]   # inclusive: không ngoại suy ra ngoài [min, max]
ttfts, tpots = [r[1] for r in rows], [r[2] for r in rows]
print(f"24 request, prompt 64–2048 token (ngẫu nhiên, seed 0), 64 token output, batch 1, eager\n")
print(f"{'':<14} {'p50':>8} {'p90':>8} {'p99':>8} {'min':>8} {'max':>8}   (ms)")
for name, xs in [("TTFT", ttfts), ("TPOT", tpots), (f"ITL ({len(all_itl)})", all_itl)]:
    print(f"{name:<14} {pct(xs, 50):>8.2f} {pct(xs, 90):>8.2f} {pct(xs, 99):>8.2f} {min(xs):>8.2f} {max(xs):>8.2f}")
short = [r[1] for r in rows if r[0] < 512]; long_ = [r[1] for r in rows if r[0] > 1536]
print("(chỉ 24 request: p99 của TTFT/TPOT gần như là giá trị lớn nhất, chưa đủ mẫu để tin; ITL có 1 512 mẫu nên p99 đáng tin hơn)")
print(f"\nTTFT theo độ dài prompt: < 512 token: trung vị {statistics.median(short):.1f} ms ({len(short)} req) | "
      f"> 1536 token: trung vị {statistics.median(long_):.1f} ms ({len(long_)} req)")
sm = [float(s[0]) for s in samples if s[0].replace('.', '').isdigit()]
pw = [float(s[2]) for s in samples if s[2].replace('.', '').isdigit()]
print(f"\nĐiều kiện GPU trong lúc đo ({len(samples)} mẫu nvidia-smi):")
print(f"  xung nhịp SM: {min(sm):.0f}–{max(sm):.0f} MHz (trung vị {statistics.median(sm):.0f}) | công suất: {min(pw):.1f}–{max(pw):.1f} W "
      f"(trung vị {statistics.median(pw):.1f}) | pstate: {sorted(set(s[3] for s in samples))} | nhiệt độ tối đa {max(int(s[4]) for s in samples)}°C")
out = pathlib.Path(__file__).resolve().parent.parent / "results" / "lab5_requests.csv"
with out.open("w", newline="") as f:
    w = csv.writer(f); w.writerow(["prompt", "ttft_ms", "tpot_ms"]); w.writerows(rows)
with (out.parent / "lab5_itl.csv").open("w", newline="") as f:
    w = csv.writer(f); w.writerow(["itl_ms"]); w.writerows([[round(x, 3)] for x in all_itl])
print("đã ghi", out.name, "và lab5_itl.csv")
