"""Lab 5 — Khi đỉnh VRAM vượt VRAM nhanh: không OOM, nhưng chậm hẳn. Qwen2.5-1.5B, prefill (logits chỉ vị trí cuối).

Đo thời gian prefill và đỉnh VRAM ở nhiều độ dài prompt. Nếu thời gian tăng đều theo độ dài rồi nhảy vọt đúng lúc
đỉnh vượt ~5 632 MiB (lab 1), thì phần vượt đã tràn sang RAM hệ thống qua PCIe.
"""
import csv
import pathlib
import time
import torch
from transformers import AutoModelForCausalLM

MiB = 2 ** 20
m = AutoModelForCausalLM.from_pretrained("Qwen/Qwen2.5-1.5B-Instruct", dtype=torch.bfloat16).cuda().eval()
x0 = torch.randint(100, 20000, (1, 1024), device="cuda")
with torch.no_grad():
    m(x0, logits_to_keep=1)                                   # warm-up
rows = []
print(f"{'prompt':>7} | {'đỉnh VRAM (MiB)':>15} | {'thời gian':>9} | {'ms / 1k token':>13}")
for n in [8192, 12288, 16384, 20480, 24576, 26624, 28672, 30720, 32768]:
    torch.cuda.empty_cache(); torch.cuda.reset_peak_memory_stats()
    x = torch.randint(100, 20000, (1, n), device="cuda")
    torch.cuda.synchronize(); t0 = time.perf_counter()
    with torch.no_grad():
        out = m(x, use_cache=True, logits_to_keep=1)
    torch.cuda.synchronize(); t = time.perf_counter() - t0
    peak = torch.cuda.max_memory_allocated() / MiB
    rows.append([n, round(peak), round(t * 1000)])
    print(f"{n:>7} | {peak:>15,.0f} | {t * 1000:>7,.0f} ms | {t * 1000 / n * 1024:>13,.0f}")
    del out, x
out = pathlib.Path(__file__).resolve().parent.parent / "results" / "lab5_spill.csv"
with out.open("w", newline="") as f:
    w = csv.writer(f); w.writerow(["prompt", "peak_mib", "ms"]); w.writerows(rows)
print("đã ghi", out.name, "| ngân sách VRAM nhanh ≈ 5 632 MiB (lab 1)")
