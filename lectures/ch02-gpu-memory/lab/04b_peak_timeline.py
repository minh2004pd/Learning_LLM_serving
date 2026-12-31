"""Lab 4b — "Đỉnh" là MỘT thời điểm: vì sao ở chế độ logits mọi vị trí, phần tạm (tím) gần như biến mất?

Qwen2.5-0.5B BF16, prefill 8 192 token. Gắn hook ngay TRƯỚC lm_head để chụp 2 thời điểm trong cùng một lần forward:
  - đỉnh của giai đoạn các layer (max_memory_allocated tính tới lúc chuẩn bị vào lm_head),
  - VRAM còn sống ngay trước lm_head (memory_allocated),
rồi so với đỉnh của cả lần forward.
"""
import torch
from transformers import AutoModelForCausalLM

MiB = 2 ** 20
n = 8192
m = AutoModelForCausalLM.from_pretrained("Qwen/Qwen2.5-0.5B-Instruct", dtype=torch.bfloat16).cuda().eval()
W = torch.cuda.memory_allocated()
c = m.config
kv = n * 2 * c.num_hidden_layers * c.num_key_value_heads * (c.hidden_size // c.num_attention_heads) * 2
snap = {}
m.lm_head.register_forward_pre_hook(lambda mod, args: snap.update(
    layer_peak=torch.cuda.max_memory_allocated(), alive=torch.cuda.memory_allocated(), hidden=args[0].shape))
x = torch.randint(100, 20000, (1, n), device="cuda")
with torch.no_grad():
    m(x[:, :512], logits_to_keep=1)                                   # warm-up
print(f"Qwen2.5-0.5B BF16, prefill {n} token. Đơn vị MiB, đã trừ weights ({W / MiB:.0f}); KV cache tính tay = {kv / MiB:.0f}\n")
for keep in [True, False]:
    torch.cuda.empty_cache(); torch.cuda.reset_peak_memory_stats(); snap.clear()
    with torch.no_grad():
        out = m(x, use_cache=True, **({"logits_to_keep": 1} if keep else {}))
    torch.cuda.synchronize()
    full = torch.cuda.max_memory_allocated()
    lg = out.logits.numel() * out.logits.element_size()
    print(f"logits {'chỉ vị trí cuối' if keep else 'MỌI vị trí'}:")
    print(f"   (1) đỉnh trong giai đoạn các layer (trước lm_head) : {(snap['layer_peak'] - W) / MiB:>7.0f}"
          f"  → phần tạm lúc đó ≈ {(snap['layer_peak'] - W - kv) / MiB:.0f}")
    print(f"   (2) còn sống ngay trước lm_head                     : {(snap['alive'] - W) / MiB:>7.0f}"
          f"  (KV {kv / MiB:.0f} + {(snap['alive'] - W - kv) / MiB:.0f} khác; đầu vào lm_head có shape {tuple(snap['hidden'])})")
    print(f"   (3) đỉnh của cả lần forward                         : {(full - W) / MiB:>7.0f}"
          f"  (logits {lg / MiB:.0f})")
    print(f"   → đỉnh cả lần rơi vào {'giai đoạn các layer' if full == snap['layer_peak'] else 'lúc tạo logits'}\n")
    del out
