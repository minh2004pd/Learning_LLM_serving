"""Sinh ch02_lab.ipynb (mỗi cell 1 việc nhỏ). Chạy: uv run python build_notebook.py && uv run jupyter nbconvert --execute --inplace ch02_lab.ipynb"""
import json
import pathlib

CELLS = [
("md", """# Chương 2 — Lab: GPU, VRAM và quản lý bộ nhớ
Chạy từng cell bằng Shift+Enter. Trước mỗi cell có câu **Đoán trước** — hãy đoán rồi mới chạy.
Số trong bài giảng lấy từ các script `01_…06_*.py`; notebook này là bản rút gọn để bạn tự thấy."""),
("md", """### Cell 1 — GPU của bạn
Thông số đọc thẳng từ PyTorch. **Đoán trước:** GPU 6 GB có bao nhiêu SM (khối tính toán)?"""),
("code", """import subprocess, torch
MiB = 2 ** 20
p = torch.cuda.get_device_properties(0)
print(p.name, "| compute capability", f"{p.major}.{p.minor}", "| SM:", p.multi_processor_count,
      "| L2:", p.L2_cache_size // MiB, "MiB | VRAM:", round(p.total_memory / MiB), "MiB")"""),
("md", """### Cell 2 — VRAM trống: hai công cụ, hai con số
`nvidia-smi` hỏi driver; `torch.cuda.mem_get_info` hỏi CUDA (cudaMemGetInfo). **Đoán trước:** hai số có bằng nhau không?"""),
("code", """smi = subprocess.run(["nvidia-smi", "--query-gpu=memory.used,memory.free", "--format=csv,noheader"], capture_output=True, text=True).stdout.strip()
free, total = torch.cuda.mem_get_info()
print("nvidia-smi (đã dùng, trống):", smi)
print(f"mem_get_info: trống {free / MiB:,.0f} MiB / tổng {total / MiB:,.0f} MiB")"""),
("md", """### Cell 3 — dtype: khoảng giá trị và độ chính xác
**Đoán trước:** số 70000 lưu ở FP16 thành gì? `1 + 1/512` ở BF16 thành gì?"""),
("code", """for dt in [torch.float32, torch.float16, torch.bfloat16]:
    f = torch.finfo(dt)
    big = torch.tensor(70000.0).to(dt).item()
    one = (torch.tensor(1.0, dtype=dt) + torch.tensor(1 / 512, dtype=dt)).item()
    print(f"{str(dt):<15} {f.bits // 8} byte | max {f.max:.4g} | eps {f.eps:.4g} | 70000 → {big} | 1 + 1/512 → {one:.7f}")"""),
("md", """### Cell 4 — Nạp model BF16 và đo bằng 3 cách
`memory_allocated` = đang chứa tensor · `memory_reserved` = PyTorch đang giữ · `mem_get_info` = cả GPU.
**Đoán trước:** weights Qwen2.5-0.5B BF16 chiếm bao nhiêu MiB? (494 032 768 tham số × 2 byte)"""),
("code", """from transformers import AutoModelForCausalLM
def show(tag):
    torch.cuda.synchronize(); f, t = torch.cuda.mem_get_info()
    print(f"{tag:<34} allocated {torch.cuda.memory_allocated() / MiB:>6.0f} | reserved {torch.cuda.memory_reserved() / MiB:>6.0f} | GPU đã dùng {(t - f) / MiB:>6.0f} MiB")
show("trước khi nạp")
model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen2.5-0.5B-Instruct", dtype=torch.bfloat16).cuda().eval()
show("sau khi nạp weights")
print(f"lý thuyết: {sum(p.numel() for p in model.parameters()) * 2 / MiB:,.1f} MiB")"""),
("md", """### Cell 5 — Prefill 4096 token: logits mọi vị trí vs chỉ vị trí cuối
**Đoán trước:** logits cho mọi vị trí tốn bao nhiêu? (4096 × 151 936 × 2 byte)"""),
("code", """w = torch.cuda.memory_allocated()
x = torch.randint(100, 20000, (1, 4096), device="cuda")
for keep in [False, True]:
    torch.cuda.reset_peak_memory_stats()
    with torch.no_grad():
        out = model(x, use_cache=True, **({"logits_to_keep": 1} if keep else {}))
    print(f"logits {'chỉ vị trí cuối' if keep else 'mọi vị trí':<16}: shape {tuple(out.logits.shape)} | "
          f"đỉnh ngoài weights {(torch.cuda.max_memory_allocated() - w) / MiB:,.0f} MiB")
    del out
show("sau khi xóa output")"""),
("md", """### Cell 6 — KV cache: đo so với công thức
Công thức (Ch1): 2 × 24 layer × 2 KV head × 64 × 2 byte = 12 288 byte/token. **Đoán trước:** 4096 token = ? MiB"""),
("code", """with torch.no_grad():
    out = model(x, use_cache=True, logits_to_keep=1)
cache = out.cache if "cache" in out else out.past_key_values   # Transformers 5: out.cache
kv = sum(l.keys.numel() * l.keys.element_size() + l.values.numel() * l.values.element_size() for l in cache.layers)
print(f"KV cache đo: {kv / MiB:.1f} MiB | công thức: {4096 * 12288 / MiB:.1f} MiB")
del out, cache"""),
("md", """### Cell 7 — Caching allocator: del tensor ≠ trả VRAM
**Đoán trước:** sau `del`, `memory_reserved` giảm không? Sau `empty_cache` thì sao?"""),
("code", """y = torch.empty(512 * MiB, dtype=torch.uint8, device="cuda"); show("xin 512 MiB")
del y; show("del tensor")
torch.cuda.empty_cache(); show("empty_cache")"""),
("md", """### Cell 8 — Phân mảnh và thông báo OOM (chạy lab 6 trong tiến trình riêng, trần 2 GiB)
Lab đặt giới hạn 2 GiB để thấy OOM thật (WSL2 thường cho tràn sang RAM thay vì báo lỗi). **Đoán trước:** còn 1448 MiB trống, xin 1100 MiB có được không?"""),
("code", """import sys
r = subprocess.run([sys.executable, "06_allocator.py"], capture_output=True, text=True)
print(r.stdout[-2600:])"""),
("md", """## Tự làm tiếp
1. Cell 5: đổi 4096 thành 8192. Đỉnh tăng gấp mấy lần? Phần nào tăng tuyến tính?
2. Cell 4: nạp `dtype=torch.float32`. Weights tăng gấp mấy lần? Token kế có đổi không?
3. Chạy `05_spill_curve.py` khi đang mở trình duyệt nặng và khi đã tắt. Điểm "gãy" có dịch chuyển không? Vì sao?
4. Làm `quiz.html`."""),
]


def cell(kind, src, _n=[0]):
    _n[0] += 1
    lines = src.splitlines(keepends=True)
    if kind == "md":
        return {"id": f"c{_n[0]:02d}", "cell_type": "markdown", "metadata": {}, "source": lines}
    return {"id": f"c{_n[0]:02d}", "cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": lines}


nb = {"cells": [cell(k, s) for k, s in CELLS],
      "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3 (ipykernel)", "language": "python"},
                   "language_info": {"name": "python"}},
      "nbformat": 4, "nbformat_minor": 5}
out = pathlib.Path(__file__).with_name("ch02_lab.ipynb")
out.write_text(json.dumps(nb, ensure_ascii=False, indent=1))
print("wrote", out)
