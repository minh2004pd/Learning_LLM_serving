"""Sinh ch03_lab.ipynb (mỗi cell 1 việc nhỏ). Chạy: uv run python build_notebook.py && uv run jupyter nbconvert --to notebook --execute --inplace ch03_lab.ipynb"""
import json
import pathlib

CELLS = [
("md", """# Chương 3 — Lab: compute-bound, memory-bound, overhead và roofline
Chạy từng cell bằng Shift+Enter. Trước mỗi cell có câu **Đoán trước** — hãy đoán rồi mới chạy.
Số trong bài giảng lấy từ các script `01_…05_*.py`; notebook này là bản rút gọn để bạn tự thấy."""),
("md", """### Cell 1 — Tính tay: FLOP, byte, arithmetic intensity
X (M × 896) @ W (896 × 4864), BF16. **Đoán trước:** M = 1 thì mỗi byte đọc được dùng cho mấy phép tính?"""),
("code", """K, N = 896, 4864
for M in [1, 64, 4096]:
    flops = 2 * M * K * N                     # mỗi phần tử ra: K nhân + K cộng
    byts = 2 * (M * K + K * N + M * N)        # đọc X, đọc W, ghi kết quả (BF16 = 2 byte)
    print(f"M = {M:>4}: FLOP = {flops:>14,} | byte = {byts:>11,} | AI = {flops / byts:7.1f} FLOP/byte")
PEAK, BW = 26.2e12, 284e9                     # trần tính (lý thuyết BF16) và băng thông đo ở Ch2
print(f"ridge point = {PEAK:.3g} / {BW:.3g} = {PEAK / BW:.0f} FLOP/byte")"""),
("md", """### Cell 2 — Đo: M nhỏ tốn thời gian gần bằng M lớn hơn 64 lần?
Dùng CUDA graph để chỉ đo thời gian GPU. **Đoán trước:** M = 1 và M = 64 chênh nhau bao nhiêu lần thời gian?"""),
("code", """import torch
W = torch.randn(K, N, device="cuda", dtype=torch.bfloat16)
def gpu_time(M, R=200):
    X = torch.randn(M, K, device="cuda", dtype=torch.bfloat16); out = torch.empty(M, N, device="cuda", dtype=torch.bfloat16)
    for _ in range(3): torch.mm(X, W, out=out)
    g = torch.cuda.CUDAGraph()
    with torch.cuda.graph(g):
        for _ in range(R): torch.mm(X, W, out=out)
    s, e = torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True)
    g.replay(); s.record(); g.replay(); e.record(); torch.cuda.synchronize()
    return s.elapsed_time(e) / R * 1000          # µs / phép nhân
for M in [1, 64, 4096]:
    t = gpu_time(M); print(f"M = {M:>4}: {t:8.1f} µs → {2 * M * K * N / (t * 1e-6) / 1e12:5.1f} TFLOPS")"""),
("md", """### Cell 3 — Profiler: trong 1 bước decode, GPU bận bao nhiêu %?
**Đoán trước:** trên 100%, GPU thật sự chạy kernel bao nhiêu % thời gian của 1 bước decode eager?"""),
("code", """import time, sys
sys.path.insert(0, ".")
from common import load, get_cache
from torch.profiler import profile, ProfilerActivity
tok, model = load()
x = torch.randint(100, 20000, (1, 256), device="cuda")
with torch.no_grad():
    out = model(x, use_cache=True, logits_to_keep=1)
cache, nxt = get_cache(out), out.logits[:, -1:].argmax(-1)
def step():
    global cache, nxt
    with torch.no_grad():
        o = model(nxt, cache=cache, use_cache=True)
    cache, nxt = get_cache(o), o.logits[:, -1:].argmax(-1)
for _ in range(5): step()
for attempt in range(2):                        # lần profile đầu có thể rỗng trên WSL2 → chạy 2 lần
    with profile(activities=[ProfilerActivity.CPU, ProfilerActivity.CUDA]) as prof:
        torch.cuda.synchronize(); t0 = time.perf_counter()
        for _ in range(5): step()
        torch.cuda.synchronize(); wall = (time.perf_counter() - t0) / 5 * 1000
kern = [e for e in prof.events() if e.device_type == torch.autograd.DeviceType.CUDA]
gpu_ms = sum(e.device_time for e in kern) / 5 / 1000
print(f"1 bước (có profiler): {wall:.1f} ms | GPU chạy kernel {gpu_ms:.2f} ms ({gpu_ms / wall * 100:.1f}%) | {len(kern) // 5} kernel/bước")"""),
("md", """### Cell 4 — Gỡ overhead: static cache + torch.compile
Lần chạy đầu sẽ **biên dịch** (mất vài chục giây). **Đoán trước:** nhanh hơn eager bao nhiêu lần?"""),
("code", """import statistics
ids = tok("Hà Nội là thủ đô của Việt Nam. Hãy viết tiếp:", return_tensors="pt").input_ids.cuda()
def gen(n, **kw):
    torch.cuda.synchronize(); t0 = time.perf_counter()
    with torch.no_grad():
        model.generate(ids, max_new_tokens=n, min_new_tokens=n, do_sample=False, **kw)
    torch.cuda.synchronize(); return time.perf_counter() - t0
for label, kw in [("eager", {}), ("static + compile", {"cache_implementation": "static"})]:
    for _ in range(2): gen(65, **kw)
    t1 = statistics.median(gen(1, **kw) for _ in range(3)); tn = statistics.median(gen(65, **kw) for _ in range(3))
    print(f"{label:<17}: TPOT = {(tn - t1) / 64 * 1000:6.2f} ms/token")
print(f"giới hạn băng thông: 988 MB / 284 GB/s = {988e6 / 284e9 * 1000:.2f} ms/token")"""),
("md", """### Cell 5 — Batch: thêm request có làm chậm mỗi bước không?
**Đoán trước:** eager, batch 1 → 32: mỗi bước chậm đi bao nhiêu? token/s tăng bao nhiêu?"""),
("code", """for b in [1, 32]:
    ids_b = ids.repeat(b, 1)
    def g(n):
        torch.cuda.synchronize(); t0 = time.perf_counter()
        with torch.no_grad():
            model.generate(ids_b, attention_mask=torch.ones_like(ids_b), max_new_tokens=n, min_new_tokens=n, do_sample=False)
        torch.cuda.synchronize(); return time.perf_counter() - t0
    g(9); tpot = (statistics.median(g(33) for _ in range(3)) - statistics.median(g(1) for _ in range(3))) / 32 * 1000
    print(f"eager batch {b:>2}: {tpot:6.2f} ms/bước → {b / tpot * 1000:7.1f} token/s cả batch")"""),
("md", """### Cell 6 — Đo TTFT và ITL, báo phân vị
**Đoán trước:** p99 của ITL lớn hơn p50 bao nhiêu lần?"""),
("code", """def request(n_prompt, n_out=32):
    x = torch.randint(100, 20000, (1, n_prompt), device="cuda")
    torch.cuda.synchronize(); t0 = time.perf_counter()
    with torch.no_grad():
        out = model(x, use_cache=True, logits_to_keep=1)
        nxt = out.logits[:, -1:].argmax(-1); c = get_cache(out); nxt.item(); st = [time.perf_counter()]
        for _ in range(n_out - 1):
            out = model(nxt, cache=c, use_cache=True); nxt = out.logits[:, -1:].argmax(-1); c = get_cache(out); nxt.item(); st.append(time.perf_counter())
    return (st[0] - t0) * 1000, [(b - a) * 1000 for a, b in zip(st, st[1:])]
ttft, itl = [], []
for n in [128, 512, 1024, 2048, 256, 768]:
    a, b = request(n); ttft.append(a); itl += b
q = statistics.quantiles(itl, n=100, method="inclusive")
print(f"TTFT (ms): {[round(v) for v in ttft]}")
print(f"ITL ({len(itl)} mẫu): p50 {q[49]:.1f} | p90 {q[89]:.1f} | p99 {q[98]:.1f} ms")"""),
("md", """## Tự làm tiếp
1. Cell 2: thử M = 128, 256. Từ M nào thời gian bắt đầu tăng tỉ lệ với M? So với ridge point ở cell 1.
2. Cell 4: cắm sạc và đặt chế độ nguồn hiệu năng cao trên Windows rồi chạy lại. TPOT eager có đổi không? Ghi lại điều kiện.
3. Mở `results/decode_trace.json` bằng https://ui.perfetto.dev, tìm một khoảng GPU ngồi chờ.
4. Làm `quiz.html`."""),
]


def cell(kind, src, _n=[0]):
    _n[0] += 1
    lines = src.splitlines(keepends=True)
    if kind == "md":
        return {"id": f"c{_n[0]:02d}", "cell_type": "markdown", "metadata": {}, "source": lines}
    return {"id": f"c{_n[0]:02d}", "cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": lines}


nb = {"cells": [cell(k, s) for k, s in CELLS],
      "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3 (ipykernel)", "language": "python"}, "language_info": {"name": "python"}},
      "nbformat": 4, "nbformat_minor": 5}
out = pathlib.Path(__file__).with_name("ch03_lab.ipynb")
out.write_text(json.dumps(nb, ensure_ascii=False, indent=1))
print("wrote", out)
