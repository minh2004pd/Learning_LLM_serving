"""Lab 4 — Prompt dài bao nhiêu thì hết VRAM? Đỉnh VRAM lúc prefill = weights + KV cache + phần tạm (+ logits).

Đo max_memory_allocated cho từng độ dài prompt, 2 model, 2 cách tính logits. So với ước tính tính tay:
  KV cache  = n × 2 × layer × KV head × head_dim × 2 byte
  logits    = n × vocab × 2 byte   (nếu tính logits cho MỌI vị trí)
Ngân sách VRAM nhanh trên máy này ≈ 5 632 MiB tensor (lab 1: sau mốc này bộ nhớ tràn sang RAM, chậm ≈ 65 lần).
Bỏ qua cấu hình mà weights + KV + logits ước tính đã vượt ngân sách (không tính phần tạm, nên vẫn có lần chạy vượt:
1.5B ở 32 768 token, đỉnh 5 930 MiB — số allocated vẫn đúng, chỉ thời gian của lần đó không dùng được).
"""
import csv
import pathlib
import time
import torch
from transformers import AutoModelForCausalLM

MiB = 2 ** 20
FAST_MIB = 5632
rows = []
print(f"{'model':<14} {'logits':<9} {'prompt':>7} | {'weights':>7} {'KV (tính tay)':>13} {'logits (tính tay)':>17} "
      f"{'đỉnh đo được':>12} {'phần tạm':>9} | {'thời gian':>9}")
for mid, plan in [("Qwen/Qwen2.5-0.5B-Instruct", [("cuối", [2048, 8192, 16384, 32768]), ("mọi vị trí", [2048, 4096, 8192, 12288])]),
                  ("Qwen/Qwen2.5-1.5B-Instruct", [("cuối", [2048, 8192, 16384, 32768]), ("mọi vị trí", [2048, 4096])])]:
    torch.cuda.empty_cache()
    m = AutoModelForCausalLM.from_pretrained(mid, dtype=torch.bfloat16).cuda().eval()
    c = m.config
    w = torch.cuda.memory_allocated()
    kv_tok = 2 * c.num_hidden_layers * c.num_key_value_heads * (c.hidden_size // c.num_attention_heads) * 2
    for mode, ns in plan:
        for n in ns:
            kv, lg = n * kv_tok, n * c.vocab_size * 2 if mode == "mọi vị trí" else c.vocab_size * 2
            est = w + kv + lg
            if est / MiB > FAST_MIB * 0.97:
                print(f"{mid.split('/')[1][:13]:<14} {mode:<9} {n:>7} | bỏ qua: ước tính {est / MiB:,.0f} MiB > ngân sách {FAST_MIB:,} MiB")
                rows.append([mid, mode, n, w / MiB, kv / MiB, lg / MiB, "", "", "", "skip"]); continue
            torch.cuda.empty_cache(); torch.cuda.reset_peak_memory_stats()
            x = torch.randint(100, 20000, (1, n), device="cuda")
            torch.cuda.synchronize(); t0 = time.perf_counter()
            with torch.no_grad():
                out = m(x, use_cache=True, **({"logits_to_keep": 1} if mode == "cuối" else {}))
            torch.cuda.synchronize(); t = time.perf_counter() - t0
            peak = torch.cuda.max_memory_allocated()
            tmp = peak - w - kv - lg
            print(f"{mid.split('/')[1][:13]:<14} {mode:<9} {n:>7} | {w / MiB:>7.0f} {kv / MiB:>13.0f} {lg / MiB:>17.0f} "
                  f"{peak / MiB:>12.0f} {tmp / MiB:>9.0f} | {t * 1000:>7.0f} ms")
            rows.append([mid, mode, n, round(w / MiB, 1), round(kv / MiB, 1), round(lg / MiB, 1), round(peak / MiB, 1),
                         round(tmp / MiB, 1), round(t * 1000), "ok"])
            del out, x
    print(f"   {mid.split('/')[1]}: KV cache {kv_tok:,} byte/token; context tối đa theo config = {c.max_position_embeddings:,}")
    del m
print("\n(đơn vị MiB; 'phần tạm' = đỉnh − weights − KV − logits: activation trung gian, workspace của kernel)")
out = pathlib.Path(__file__).resolve().parent.parent / "results" / "lab4_prefill_peak.csv"
with out.open("w", newline="") as f:
    wr = csv.writer(f)
    wr.writerow(["model", "logits", "prompt", "weights_mib", "kv_mib", "logits_mib", "peak_mib", "temp_mib", "ms", "status"])
    wr.writerows(rows)
print("đã ghi", out.name)
