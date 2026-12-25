"""Lab 4 — KV cache tốn bao nhiêu VRAM? So sánh công thức với số đo thật."""
import torch
from common import load, DEVICE, kv_layer0, kv_bytes_per_token, get_cache

assert DEVICE == "cuda", "Lab này cần GPU"
tok, model = load()
cfg = model.config
per_tok = kv_bytes_per_token(cfg)
w_bytes = sum(p.numel() * p.element_size() for p in model.parameters())
print(f"Weights: {w_bytes / 2**20:.0f} MiB | KV cache lý thuyết: {per_tok} byte/token = {per_tok / 1024:.1f} KiB/token\n")
print(f"{'tokens':>7} | {'KV lý thuyết MiB':>16} | {'KV đo được MiB':>14} | {'đỉnh VRAM khi prefill MiB':>25}")


@torch.no_grad()
def measure(n):
    torch.cuda.empty_cache(); torch.cuda.reset_peak_memory_stats()
    base = torch.cuda.memory_allocated()
    ids = torch.randint(100, 20000, (1, n), device=DEVICE)
    out = model(ids, use_cache=True, logits_to_keep=1)   # chỉ giữ logits token cuối
    cache = get_cache(out)
    del out
    k, v = kv_layer0(cache)
    measured = (k.numel() * k.element_size() + v.numel() * v.element_size()) * cfg.num_hidden_layers
    peak = torch.cuda.max_memory_allocated() - base
    del cache, ids
    return measured, peak


for n in [512, 2048, 8192, 16384, 32768]:
    try:
        m, peak = measure(n)
        print(f"{n:>7} | {n * per_tok / 2**20:>16.1f} | {m / 2**20:>14.1f} | {peak / 2**20:>25.0f}")
    except torch.OutOfMemoryError:
        print(f"{n:>7} | OOM — vượt 6 GB VRAM"); break
print("\nGhi chú: 'đỉnh VRAM' gồm KV cache + activation tạm thời của prefill, nên lớn hơn KV cache.")
