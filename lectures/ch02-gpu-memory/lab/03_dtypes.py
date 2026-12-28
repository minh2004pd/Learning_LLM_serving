"""Lab 3 — dtype: mỗi số tốn bao nhiêu byte, chính xác tới đâu, lớn tới đâu, và chạy nhanh cỡ nào trên GPU này."""
import time
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL_ID = "Qwen/Qwen2.5-0.5B-Instruct"
MiB = 2 ** 20

# 1. bảng dtype: lấy thẳng từ torch.finfo
print("1) BẢNG DTYPE (torch.finfo)")
print(f"   {'dtype':<15} {'byte':>4} {'số lớn nhất':>13} {'bước quanh 1 (eps)':>19} {'số dương nhỏ nhất (normal)':>27}")
for dt in [torch.float32, torch.float16, torch.bfloat16, torch.float8_e4m3fn, torch.float8_e5m2]:
    f = torch.finfo(dt)
    print(f"   {str(dt).replace('torch.', ''):<15} {f.bits // 8:>4} {f.max:>13.4g} {f.eps:>19.4g} {f.tiny:>27.4g}")

# 2. ví dụ: tràn số và mất chính xác
print("\n2) VÍ DỤ")
for dt in [torch.float32, torch.float16, torch.bfloat16]:
    big = torch.tensor(70000.0).to(dt).item()
    one = (torch.tensor(1.0, dtype=dt) + torch.tensor(1 / 512, dtype=dt)).item()
    s = torch.zeros((), dtype=dt)
    for _ in range(10000):                      # cộng 10 000 lần 0.01: đáp án đúng 100
        s = s + torch.tensor(0.01, dtype=dt)
    print(f"   {str(dt).replace('torch.', ''):<9} 70000 → {big:<8} | 1 + 1/512 → {one:<11.7f} | cộng 10 000 lần 0.01 → {s.item():.4f}")

# 3. weights theo dtype: đo thật
print("\n3) WEIGHTS CỦA QWEN2.5-0.5B THEO DTYPE (memory_allocated sau khi nạp)")
tok = AutoTokenizer.from_pretrained(MODEL_ID)
ids = tok("Hà Nội là thủ đô của", return_tensors="pt").input_ids.cuda()
ref = None
for dt in [torch.float32, torch.bfloat16, torch.float16]:
    torch.cuda.empty_cache(); before = torch.cuda.memory_allocated()
    m = AutoModelForCausalLM.from_pretrained(MODEL_ID, dtype=dt).cuda().eval()
    w = torch.cuda.memory_allocated() - before
    n = sum(p.numel() for p in m.parameters())
    with torch.no_grad():
        lg = m(ids).logits[0, -1].float()
    p = lg.softmax(-1)
    top = int(p.argmax())
    if ref is None:
        ref = p
    print(f"   {str(dt).replace('torch.', ''):<9} {w / MiB:>7.1f} MiB (lý thuyết {n:,} × {torch.finfo(dt).bits // 8} byte = "
          f"{n * torch.finfo(dt).bits // 8 / MiB:.1f} MiB) | token kế: {tok.decode([top])!r} p={p[top]:.3f} | "
          f"lệch xác suất lớn nhất so với FP32: {(p - ref).abs().max():.4f}")
    del m
torch.cuda.empty_cache()

# 4. tốc độ matmul theo dtype (4096 × 4096)
print("\n4) TỐC ĐỘ MATMUL 4096×4096 (TFLOPS = 2·n³ / thời gian; median 10 lần)")
n = 4096
TF32_DEFAULT = torch.backends.cuda.matmul.allow_tf32
for label, dt, tf32 in [("FP32 (không TF32)", torch.float32, False), ("FP32 + TF32", torch.float32, True),
                        ("FP16", torch.float16, False), ("BF16", torch.bfloat16, False)]:
    torch.backends.cuda.matmul.allow_tf32 = tf32
    a = torch.randn(n, n, device="cuda", dtype=dt); b = torch.randn(n, n, device="cuda", dtype=dt)
    for _ in range(3): a @ b
    ts = []
    for _ in range(10):
        torch.cuda.synchronize(); t0 = time.perf_counter(); a @ b; torch.cuda.synchronize()
        ts.append(time.perf_counter() - t0)
    t = sorted(ts)[5]
    print(f"   {label:<18} {t * 1000:>6.1f} ms → {2 * n ** 3 / t / 1e12:>5.1f} TFLOPS")
torch.backends.cuda.matmul.allow_tf32 = TF32_DEFAULT
print(f"   (mặc định PyTorch: torch.backends.cuda.matmul.allow_tf32 = {TF32_DEFAULT})")
