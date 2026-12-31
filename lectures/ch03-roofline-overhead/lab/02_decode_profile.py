"""Lab 2 — Kiểm chứng giả thuyết Chương 1: trong 1 bước decode, GPU thật sự bận bao nhiêu % thời gian?

Qwen2.5-0.5B BF16, Transformers eager (mặc định), batch 1, KV cache 512 token.
Dùng torch.profiler (CUPTI) ghi lại 10 bước decode:
  - thời gian thật mỗi bước (đồng hồ, có synchronize),
  - tổng thời gian các kernel GPU thật sự chạy,
  - số kernel GPU mỗi bước, kernel nào tốn nhất.
GPU bận = tổng thời gian kernel / thời gian thật. Phần còn lại GPU ngồi chờ CPU gửi lệnh.
Xuất timeline: results/decode_trace.json — mở bằng https://ui.perfetto.dev để xem tận mắt.
"""
import pathlib
import time
import torch
from torch.profiler import ProfilerActivity, profile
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
STEPS = 10
with profile(activities=[ProfilerActivity.CPU, ProfilerActivity.CUDA]) as prof:
    t0 = time.perf_counter()
    for _ in range(STEPS):
        step()
    torch.cuda.synchronize()
    wall = (time.perf_counter() - t0) / STEPS * 1000

kern = [e for e in prof.events() if e.device_type == torch.autograd.DeviceType.CUDA]
gpu_us = sum(e.device_time for e in kern) / STEPS               # µs kernel mỗi bước
n_k = len(kern) / STEPS
print(f"Qwen2.5-0.5B BF16, eager, batch 1, KV cache ~512 token, trung bình {STEPS} bước decode (có profiler)")
print(f"  thời gian thật mỗi bước        : {wall:7.2f} ms")
print(f"  tổng thời gian kernel GPU chạy : {gpu_us / 1000:7.2f} ms  → GPU bận {gpu_us / 1000 / wall * 100:.1f}%")
print(f"  số kernel GPU mỗi bước         : {n_k:7.0f}   → trung bình {gpu_us / n_k:.1f} µs / kernel")
print(f"  (profiler làm chậm phía CPU, nên thời gian thật ở đây lớn hơn khi không profile — xem lab 3)\n")
print("Kernel tốn nhiều thời gian GPU nhất (cộng 10 bước):")
agg = {}
for e in kern:
    k = e.name[:70]
    c, t = agg.get(k, (0, 0.0)); agg[k] = (c + 1, t + e.device_time)
for k, (c, t) in sorted(agg.items(), key=lambda x: -x[1][1])[:8]:
    print(f"  {t / STEPS / 1000:6.3f} ms/bước | {c // STEPS:4d} lần/bước | {k}")
with profile(activities=[ProfilerActivity.CPU, ProfilerActivity.CUDA]) as prof2:   # timeline gọn: chỉ 2 bước
    for _ in range(2):
        step()
    torch.cuda.synchronize()
out = pathlib.Path(__file__).resolve().parent.parent / "results" / "decode_trace.json"
prof2.export_chrome_trace(str(out))
print(f"\nđã ghi timeline {out.name} ({out.stat().st_size // 1024} KiB) — mở bằng ui.perfetto.dev")
