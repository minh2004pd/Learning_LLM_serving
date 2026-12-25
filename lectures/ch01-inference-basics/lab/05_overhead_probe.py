"""Lab 5 — Một bước decode: thời gian nằm ở CPU (gửi lệnh) hay ở GPU (tính)?

Không dùng profiler (profiler tự làm chậm code). Đo 2 mốc cho mỗi bước:
  t_cpu  = từ lúc gọi model(...) tới lúc Python trả về  -> CPU chạy code + launch kernel
  t_tail = từ lúc Python trả về tới lúc GPU xong (synchronize) -> phần GPU còn phải làm sau khi CPU đã gửi hết lệnh
Nếu t_tail rất nhỏ so với t_cpu: GPU xong việc gần như ngay khi nhận lệnh cuối -> GPU đang chờ CPU.
"""
import statistics, time
import torch
from common import load, DEVICE, get_cache

assert DEVICE == "cuda"
tok, model = load()
ids = tok("Hà Nội là thủ đô của", return_tensors="pt").input_ids.to(DEVICE)

with torch.no_grad():
    cache = get_cache(model(ids, use_cache=True))
    nxt = ids[:, -1:]
    for _ in range(10):                                    # warm-up
        model(nxt, cache=cache, use_cache=True)
    cpu, tail = [], []
    for _ in range(50):
        torch.cuda.synchronize()
        t0 = time.perf_counter()
        model(nxt, cache=cache, use_cache=True)
        t1 = time.perf_counter()
        torch.cuda.synchronize()
        t2 = time.perf_counter()
        cpu.append((t1 - t0) * 1000); tail.append((t2 - t1) * 1000)

total = [a + b for a, b in zip(cpu, tail)]
print(f"1 bước decode (median của 50): tổng {statistics.median(total):.1f} ms | "
      f"CPU chạy code + launch {statistics.median(cpu):.1f} ms | GPU chạy nốt sau đó {statistics.median(tail):.2f} ms")
print(f"-> phần CPU chiếm {100 * statistics.median(cpu) / statistics.median(total):.0f}% thời gian mỗi bước")

# Chi phí của 1 lần launch: 1000 phép matmul rất nhỏ (1x896 @ 896x896), GPU tính gần như tức thì
x = torch.randn(1, 896, device=DEVICE, dtype=torch.bfloat16)
w = torch.randn(896, 896, device=DEVICE, dtype=torch.bfloat16)
for _ in range(100): x @ w
torch.cuda.synchronize(); t = time.perf_counter()
for _ in range(1000): x @ w
torch.cuda.synchronize()
print(f"1 matmul nhỏ (gồm launch): {(time.perf_counter() - t) * 1000:.1f} µs")

# Đếm số lần gọi nn.Linear trong 1 bước decode
n = 0
def hook(*_):
    global n; n += 1
hs = [m.register_forward_hook(hook) for m in model.modules() if isinstance(m, torch.nn.Linear)]
with torch.no_grad(): model(nxt, cache=cache, use_cache=True)
for h in hs: h.remove()
print(f"số lần gọi nn.Linear trong 1 bước decode: {n}  (= 24 layer × 7 + 1 LM head)")
