"""Lab 1 — Một phép nhân ma trận bị giới hạn bởi tính toán hay bởi đọc bộ nhớ? Đặt số đo lên roofline.

Phép nhân giống trong Qwen2.5-0.5B: X (M × 896) @ W (896 × 4864) — lớp gate/up của MLP. M = số token xử lý cùng lúc
(decode batch 1: M = 1; prefill n token: M = n). BF16.
  FLOPs  = 2·M·K·N                       (mỗi phần tử ra = K phép nhân + K phép cộng)
  byte   = 2·(M·K + K·N + M·N)           (đọc X, đọc W, ghi kết quả; BF16 = 2 byte)
  arithmetic intensity (AI) = FLOPs / byte
Đo 2 cách cho mỗi M (lặp R = 200 lần):
  (a) vòng lặp Python thường: CPU gửi từng lệnh → gồm cả chi phí launch;
  (b) CUDA graph: chụp 200 lần nhân thành 1 graph, phát lại bằng 1 lệnh → gần như chỉ còn thời gian GPU.
"""
import csv
import pathlib
import torch

K, N, R = 896, 4864, 200
W = torch.randn(K, N, device="cuda", dtype=torch.bfloat16)
rows = []


def timed(fn):
    s, e = torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True)
    fn(); torch.cuda.synchronize()                       # warm-up
    best = 1e9
    for _ in range(5):
        s.record(); fn(); e.record(); torch.cuda.synchronize()
        best = min(best, s.elapsed_time(e) / R)            # ms cho 1 phép nhân
    return best


print(f"X (M × {K}) @ W ({K} × {N}), BF16, {R} lần mỗi phép đo, lấy lần nhanh nhất trong 5\n")
print(f"{'M':>5} | {'AI (FLOP/byte)':>14} | {'Python loop (µs)':>16} | {'CUDA graph (µs)':>15} | {'TFLOPS (graph)':>14} | {'GB/s (graph)':>12}")
for M in [1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048, 4096]:
    X = torch.randn(M, K, device="cuda", dtype=torch.bfloat16)
    out = torch.empty(M, N, device="cuda", dtype=torch.bfloat16)

    def loop():
        for _ in range(R):
            torch.mm(X, W, out=out)
    g = torch.cuda.CUDAGraph()
    loop()                                                  # warm-up trước khi chụp
    torch.cuda.synchronize()
    with torch.cuda.graph(g):
        loop()
    t_loop, t_graph = timed(loop), timed(g.replay)
    flops, byts = 2 * M * K * N, 2 * (M * K + K * N + M * N)
    ai = flops / byts
    tf, gbs = flops / (t_graph * 1e-3) / 1e12, byts / (t_graph * 1e-3) / 1e9
    rows.append([M, round(ai, 2), round(t_loop * 1000, 2), round(t_graph * 1000, 2), round(tf, 2), round(gbs, 1)])
    print(f"{M:>5} | {ai:>14.2f} | {t_loop * 1000:>16.2f} | {t_graph * 1000:>15.2f} | {tf:>14.2f} | {gbs:>12.1f}")

out = pathlib.Path(__file__).resolve().parent.parent / "results" / "lab1_matmul_roofline.csv"
with out.open("w", newline="") as f:
    w = csv.writer(f); w.writerow(["M", "ai", "loop_us", "graph_us", "tflops", "gbps"]); w.writerows(rows)
print("\nđã ghi", out.name)
