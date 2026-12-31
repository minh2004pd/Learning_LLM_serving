"""Lab 3 — Bỏ chi phí CPU gửi lệnh thì decode nhanh tới đâu? So với giới hạn băng thông (roofline).

Qwen2.5-0.5B BF16, batch 1, greedy, prompt thật (~30 token). Đo TPOT (thời gian mỗi token output) bằng generate():
  TPOT ≈ [T(1 + N token) − T(1 token)] / N   (trừ đi prefill + token đầu; ép sinh đủ N token bằng min_new_tokens)
Hai cấu hình:
  (a) mặc định: KV cache động, PyTorch eager (CPU gửi từng kernel);
  (b) cache_implementation="static": Transformers tự torch.compile phần decode (mode reduce-overhead → CUDA graph).
Giới hạn băng thông: mỗi token phải đọc toàn bộ weights + KV cache → byte / băng thông đo được (Ch2 lab 1: ~284 GB/s).
"""
import statistics
import time
import torch
from common import load

tok, model = load()
PROMPT = "Hà Nội là thủ đô của Việt Nam, nổi tiếng với phố cổ, hồ Hoàn Kiếm và nhiều món ăn ngon. Hãy viết tiếp:"
ids = tok(PROMPT, return_tensors="pt").input_ids.cuda()
print(f"prompt {ids.shape[1]} token")
N = 128


def gen(n, **kw):
    torch.cuda.synchronize(); t0 = time.perf_counter()
    with torch.no_grad():
        model.generate(ids, max_new_tokens=n, min_new_tokens=n, do_sample=False, **kw)
    torch.cuda.synchronize()
    return time.perf_counter() - t0


res = {}
for label, kw in [("(a) mặc định: cache động, eager", {}), ("(b) static cache + torch.compile (CUDA graph)", {"cache_implementation": "static"})]:
    t_first = time.perf_counter(); gen(N + 1, **kw); first = time.perf_counter() - t_first   # lần đầu: gồm biên dịch
    for _ in range(2): gen(N + 1, **kw)                                                     # warm-up
    t1 = statistics.median(gen(1, **kw) for _ in range(5))
    tn = statistics.median(gen(N + 1, **kw) for _ in range(5))
    tpot = (tn - t1) / N * 1000
    res[label] = tpot
    print(f"{label:<48} TPOT {tpot:6.2f} ms/token  ({1000 / tpot:5.1f} token/s) | lần chạy đầu tiên {first:5.1f} s")

w_bytes = sum(p.numel() * p.element_size() for p in model.parameters())
kv_bytes = (ids.shape[1] + N // 2) * 12288                                 # KV cache trung bình khi sinh N token
for bw in (336e9, 284e9):
    print(f"giới hạn băng thông: ({w_bytes / 1e6:.0f} MB weights + {kv_bytes / 1e6:.1f} MB KV) / {bw / 1e9:.0f} GB/s = {(w_bytes + kv_bytes) / bw * 1000:.2f} ms/token")
with torch.no_grad():
    o1 = model.generate(ids, max_new_tokens=64, do_sample=False)
    o2 = model.generate(ids, max_new_tokens=64, do_sample=False, cache_implementation="static")
n_cmp = min(o1.shape[1], o2.shape[1]) - ids.shape[1]
same = int((o1[:, ids.shape[1]:ids.shape[1] + n_cmp] == o2[:, ids.shape[1]:ids.shape[1] + n_cmp]).sum()); tot = n_cmp
print(f"kiểm tra: token greedy của (a) và (b) giống nhau {same}/{tot} (xem lab 3b khi không giống)")
a, b = res.values()
print(f"\nstatic + compile nhanh hơn mặc định {a / b:.1f} lần")
