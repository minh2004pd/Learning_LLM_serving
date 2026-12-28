"""Lab 2 — VRAM đi đâu? Đo từng giai đoạn khi chạy Qwen2.5-0.5B (BF16).

Ba cách đo, mỗi cách thấy một phần:
  - nvidia-smi / torch.cuda.mem_get_info : VRAM đã dùng trên CẢ GPU (gồm CUDA context, mọi tiến trình).
  - torch.cuda.memory_reserved           : VRAM mà bộ cấp phát của PyTorch đang giữ (gồm phần trống trong cache).
  - torch.cuda.memory_allocated          : VRAM đang thật sự chứa tensor.
"""
import subprocess
import time
import torch
from transformers import AutoModelForCausalLM

MODEL_ID = "Qwen/Qwen2.5-0.5B-Instruct"
MiB = 2 ** 20


def smi_used():
    out = subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
                         capture_output=True, text=True).stdout
    return int(out.strip())


rows = []


def snap(stage):
    torch.cuda.synchronize()
    free, total = torch.cuda.mem_get_info()
    r = dict(stage=stage, smi=smi_used(), used=(total - free) / MiB,
             reserved=torch.cuda.memory_reserved() / MiB, allocated=torch.cuda.memory_allocated() / MiB,
             peak=torch.cuda.max_memory_allocated() / MiB)
    rows.append(r)
    print(f"{stage:<44} | nvidia-smi {r['smi']:>5} | GPU đã dùng {r['used']:>6.0f} | reserved {r['reserved']:>6.0f} "
          f"| allocated {r['allocated']:>6.0f} | đỉnh allocated {r['peak']:>6.0f}")


base = smi_used()
print(f"trước khi PyTorch chạm vào GPU: nvidia-smi báo đã dùng {base} MiB (mốc gốc; CUDA context = nvidia-smi − mốc gốc − reserved)\n")
print(f"{'giai đoạn':<44} |  (đơn vị MiB)")
torch.cuda.init()
torch.empty(1, device="cuda")                       # buộc tạo CUDA context
snap("1. tạo CUDA context + tensor 1 phần tử")
a = torch.randn(256, 256, device="cuda", dtype=torch.bfloat16)
(a @ a).sum().item()                                 # lần đầu gọi cuBLAS: nạp thư viện + workspace
snap("2. sau phép matmul đầu tiên (cuBLAS)")
del a
model = AutoModelForCausalLM.from_pretrained(MODEL_ID, dtype=torch.bfloat16).to("cuda").eval()
n_params = sum(p.numel() for p in model.parameters())
snap("3. nạp weights BF16")
print(f"   lý thuyết weights = {n_params:,} tham số × 2 byte = {n_params * 2 / MiB:,.1f} MiB")
torch.cuda.reset_peak_memory_stats()
w_alloc = torch.cuda.memory_allocated()
cfg = model.config
kv_per_tok = 2 * cfg.num_hidden_layers * cfg.num_key_value_heads * (cfg.hidden_size // cfg.num_attention_heads) * 2
for n, keep in [(2048, False), (2048, True)]:
    torch.cuda.reset_peak_memory_stats()
    x = torch.randint(100, 20000, (1, n), device="cuda")
    with torch.no_grad():
        out = model(x, use_cache=True, **({"logits_to_keep": 1} if keep else {}))
    snap(f"4. prefill {n} token, logits {'chỉ vị trí cuối' if keep else 'MỌI vị trí'}")
    held = torch.cuda.memory_allocated() - w_alloc
    peak = torch.cuda.max_memory_allocated() - w_alloc
    logits_b = out.logits.numel() * out.logits.element_size()
    print(f"   còn giữ sau forward (ngoài weights): {held / MiB:,.1f} MiB = KV cache {n * kv_per_tok / MiB:,.1f} MiB "
          f"(= {n} × {kv_per_tok:,} byte) + logits {logits_b / MiB:,.1f} MiB ({tuple(out.logits.shape)}, {out.logits.dtype})")
    print(f"   đỉnh trong lúc forward (ngoài weights): {peak / MiB:,.1f} MiB → phần tạm (activation) ≈ {(peak - held) / MiB:,.1f} MiB")
    del out, x
snap("5. sau khi xóa output (cache PyTorch vẫn giữ)")
torch.cuda.empty_cache()
snap("6. sau torch.cuda.empty_cache()")
del model
torch.cuda.empty_cache()
snap("7. xóa model + empty_cache")
print(f"\n→ phần không về 0 ở bước 7 (≈ {rows[-1]['used']:.0f} MiB GPU đã dùng, allocated {rows[-1]['allocated']:.0f}) "
      f"là CUDA context + thư viện + VRAM của Windows/app khác — PyTorch không quản lý phần này.")
