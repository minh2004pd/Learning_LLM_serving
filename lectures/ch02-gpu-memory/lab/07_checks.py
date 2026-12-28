"""Lab 7 — Kiểm tra bổ sung (sau review độc lập):
  (a) nvidia-smi phía Windows (WDDM) báo gì trước khi chạy.
  (b) Weights BF16 chiếm nhiều hơn lý thuyết ~8 MiB: là buffer hay là làm tròn khối của allocator? (memory_snapshot)
  (c) Qwen2.5-1.5B: đỉnh ALLOCATED vs đỉnh RESERVED lúc prefill. Tràn sang RAM phụ thuộc vùng nhớ thật sự được giữ
      (reserved), không chỉ tensor đang sống (allocated). Không đo thời gian ở đây (thời gian: lab 5).
"""
import subprocess
import torch
from transformers import AutoModelForCausalLM

MiB = 2 ** 20
print("(a) nvidia-smi.exe (Windows, WDDM) trước khi PyTorch chạm GPU:")
r = subprocess.run(["/mnt/c/Windows/System32/nvidia-smi.exe", "--query-gpu=driver_model.current,memory.total,memory.used,memory.free",
                    "--format=csv"], capture_output=True, text=True)
print("   " + r.stdout.strip().replace("\n", "\n   "))

m = AutoModelForCausalLM.from_pretrained("Qwen/Qwen2.5-0.5B-Instruct", dtype=torch.bfloat16).cuda().eval()
p_bytes = sum(p.numel() * p.element_size() for p in m.parameters())
b_bytes = sum(b.numel() * b.element_size() for b in m.buffers())
alloc = torch.cuda.memory_allocated()
blocks = [b for s in torch.cuda.memory_snapshot() for b in s["blocks"] if b["state"] == "active_allocated"]
req = sum(b.get("requested_size", b["size"]) for b in blocks)
size = sum(b["size"] for b in blocks)
print("\n(b) Qwen2.5-0.5B BF16 sau khi nạp:")
print(f"   tham số {p_bytes / MiB:.3f} MiB | buffer {b_bytes:,} byte | memory_allocated {alloc / MiB:.3f} MiB")
print(f"   memory_snapshot: {len(blocks)} khối đang dùng; tổng kích thước xin {req / MiB:.3f} MiB, tổng kích thước khối {size / MiB:.3f} MiB")
print(f"   → phần dư = làm tròn kích thước khối của allocator: {(size - req) / MiB:.3f} MiB")
del m; torch.cuda.empty_cache()

m = AutoModelForCausalLM.from_pretrained("Qwen/Qwen2.5-1.5B-Instruct", dtype=torch.bfloat16).cuda().eval()
print("\n(c) Qwen2.5-1.5B BF16, prefill (logits chỉ vị trí cuối): đỉnh allocated vs đỉnh reserved (MiB)")
for n in [16384, 24576, 28672, 30720]:
    torch.cuda.empty_cache(); torch.cuda.reset_peak_memory_stats()
    x = torch.randint(100, 20000, (1, n), device="cuda")
    with torch.no_grad():
        out = m(x, use_cache=True, logits_to_keep=1)
    torch.cuda.synchronize()
    print(f"   {n:>6} token | đỉnh allocated {torch.cuda.max_memory_allocated() / MiB:>7,.0f} | đỉnh reserved {torch.cuda.max_memory_reserved() / MiB:>7,.0f}")
    del out, x
