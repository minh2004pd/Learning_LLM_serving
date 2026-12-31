"""Lab 1b — Xung nhịp SM lúc chạy phép nhân lớn nhất của lab 1 (M = 4096, CUDA graph).

Trần tính 26.2 TFLOPS trong bài tính ở xung boost 1 703 MHz NVIDIA ghi. GPU có thể chạy cao hơn hoặc thấp hơn,
nên ghi lại xung nhịp thật (nvidia-smi, mỗi 50 ms) trong lúc đo để biết 25.8 TFLOPS đạt ở xung nào.
"""
import statistics
import subprocess
import threading
import time
import torch

K, N, R, M = 896, 4864, 200, 4096
W = torch.randn(K, N, device="cuda", dtype=torch.bfloat16)
X = torch.randn(M, K, device="cuda", dtype=torch.bfloat16)
out = torch.empty(M, N, device="cuda", dtype=torch.bfloat16)


def loop():
    for _ in range(R):
        torch.mm(X, W, out=out)


loop(); torch.cuda.synchronize()
g = torch.cuda.CUDAGraph()
with torch.cuda.graph(g):
    loop()
clk, stop = [], threading.Event()


def poll():
    while not stop.is_set():
        r = subprocess.run(["nvidia-smi", "--query-gpu=clocks.sm,clocks.max.sm,power.draw", "--format=csv,noheader,nounits"],
                           capture_output=True, text=True).stdout.strip().split(",")
        clk.append((int(r[0]), int(r[1]), float(r[2])))
        time.sleep(0.05)


th = threading.Thread(target=poll); th.start()
s, e = torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True)
best, t_end = 1e9, time.time() + 4                            # chạy ~4 s để đủ mẫu xung nhịp
while time.time() < t_end:
    s.record(); g.replay(); e.record(); torch.cuda.synchronize()
    best = min(best, s.elapsed_time(e) / R)
stop.set(); th.join()
sm = [c[0] for c in clk[2:]]                                  # bỏ 2 mẫu đầu (lúc mới bắt đầu)
tf = 2 * M * K * N / (best * 1e-3) / 1e12
print(f"M = {M}: nhanh nhất {best * 1000:.2f} µs/phép nhân → {tf:.2f} TFLOPS")
print(f"xung SM lúc đo ({len(sm)} mẫu): min {min(sm)} | trung vị {statistics.median(sm):.0f} | max {max(sm)} MHz; clocks.max.sm = {clk[0][1]} MHz")
print(f"công suất: trung vị {statistics.median(c[2] for c in clk[2:]):.1f} W, max {max(c[2] for c in clk[2:]):.1f} W")
print(f"trần lý thuyết ở xung trung vị: 30 SM × 256 FMA × 2 × {statistics.median(sm):.0f} MHz = {30 * 256 * 2 * statistics.median(sm) / 1e6:.2f} TFLOPS")
