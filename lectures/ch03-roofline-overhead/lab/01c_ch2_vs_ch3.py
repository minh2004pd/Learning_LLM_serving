"""Lab 1c — Vì sao Ch2 lab 3 đo matmul BF16 ~17 TFLOPS mà lab 1 chương này đo ~26?

Cùng phép nhân 4096 × 4096 × 4096 BF16, đo 2 cách:
  (A) cách Ch2: mỗi lần 1 phép nhân, synchronize + perf_counter, median 10 lần (sau 3 lần warm-up);
  (B) cách lab 1: CUDA event quanh 20 phép nhân liên tiếp, lấy lần nhanh nhất trong 5.
Ghi xung nhịp SM ngay trước/sau mỗi cách.
"""
import statistics
import subprocess
import time
import torch


def clock():
    return subprocess.run(["nvidia-smi", "--query-gpu=clocks.sm", "--format=csv,noheader,nounits"],
                          capture_output=True, text=True).stdout.strip()


n = 4096
a = torch.randn(n, n, device="cuda", dtype=torch.bfloat16)
b = torch.randn(n, n, device="cuda", dtype=torch.bfloat16)
fl = 2 * n ** 3
time.sleep(3)                                        # để GPU nghỉ, giống lúc vừa bắt đầu 1 phép đo
c0 = clock()
for _ in range(3):
    a @ b
ts = []
for _ in range(10):
    torch.cuda.synchronize(); t0 = time.perf_counter(); a @ b; torch.cuda.synchronize()
    ts.append(time.perf_counter() - t0)
c1 = clock()
print(f"(A) cách Ch2  : median {statistics.median(ts) * 1000:.2f} ms → {fl / statistics.median(ts) / 1e12:.1f} TFLOPS"
      f" | lần nhanh nhất {min(ts) * 1000:.2f} ms → {fl / min(ts) / 1e12:.1f} | xung SM trước/sau: {c0}/{c1} MHz")
s, e = torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True)
best = 1e9
for _ in range(5):
    s.record()
    for _ in range(20):
        a @ b
    e.record(); torch.cuda.synchronize()
    best = min(best, s.elapsed_time(e) / 20 / 1000)
c2 = clock()
print(f"(B) cách lab 1: nhanh nhất {best * 1000:.2f} ms → {fl / best / 1e12:.1f} TFLOPS | xung SM sau: {c2} MHz")
