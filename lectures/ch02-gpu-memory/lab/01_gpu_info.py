"""Lab 1 — GPU của bạn: thông số đọc thẳng từ driver/PyTorch, và VRAM trống thật sự là bao nhiêu."""
import subprocess
import torch

p = torch.cuda.get_device_properties(0)
print("tên GPU               :", p.name)
print("compute capability    :", f"{p.major}.{p.minor}")
print("số SM                 :", p.multi_processor_count)
print("VRAM tổng (PyTorch)   :", f"{p.total_memory:,} byte = {p.total_memory / 2**30:.2f} GiB")
print("L2 cache              :", f"{p.L2_cache_size:,} byte = {p.L2_cache_size / 2**20:.1f} MiB")
print("warp size             :", p.warp_size if hasattr(p, "warp_size") else "(không có trong bản này)")
print("PyTorch / CUDA        :", torch.__version__, "/", torch.version.cuda)
q = "name,driver_version,memory.total,memory.used,memory.free,clocks.max.sm,clocks.max.memory,power.limit,pstate"
print("\nnvidia-smi:", subprocess.run(["nvidia-smi", f"--query-gpu={q}", "--format=csv"], capture_output=True, text=True).stdout.strip())
free, total = torch.cuda.mem_get_info()
print(f"\ntorch.cuda.mem_get_info: trống {free / 2**20:,.0f} MiB / tổng {total / 2**20:,.0f} MiB "
      f"→ 'đã dùng' {(total - free) / 2**20:,.0f} MiB; nvidia-smi lại báo 0 MiB trước khi chạy. Hai công cụ không khớp → đo trực tiếp bên dưới")

# Thực sự cấp phát được bao nhiêu, và khối nào nhanh/chậm?
# Xin từng khối 256 MiB (dừng ở 9 GiB để không làm hỏng CUDA context), mỗi khối đo băng thông của phép x.add_(1)
# (đọc + ghi 256 MiB = 512 MiB dữ liệu). Khối nằm trong VRAM thật phải nhanh; nếu driver cho tràn sang RAM hệ thống
# thì khối đó chậm cỡ tốc độ PCIe.
import csv, pathlib, time
BLOCK = 256
blocks, rows = [], []
while len(blocks) * BLOCK < 9 * 1024:
    x = torch.empty(BLOCK * 2**20, dtype=torch.uint8, device="cuda")
    x.add_(1)                                                  # lần đầu: chạm vào bộ nhớ
    torch.cuda.synchronize(); t0 = time.perf_counter()
    for _ in range(3):
        x.add_(1)
    torch.cuda.synchronize(); dt = (time.perf_counter() - t0) / 3
    blocks.append(x)
    gbs = 2 * BLOCK * 2**20 / dt / 1e9
    rows.append((len(blocks) * BLOCK, round(gbs, 1)))
free2, _ = torch.cuda.mem_get_info()
print("\nđã cấp phát (MiB) → băng thông của khối vừa xin (GB/s):")
print("  " + "  ".join(f"{m}:{g}" for m, g in rows[::2]))
import statistics
fast = [m for m, g in rows if g > 100]
med_fast = statistics.median(g for m, g in rows if g > 100); med_slow = statistics.median(g for m, g in rows if m > total / 2**20)
print(f"trung vị: khối nhanh {med_fast:.1f} GB/s, khối vượt tổng VRAM {med_slow:.1f} GB/s → chậm ≈ {med_fast / med_slow:.0f} lần")
print(f"khối cuối còn nhanh (> 100 GB/s) ở mốc {max(fast):,} MiB; sau đó: {sorted(set(round(g) for m, g in rows if m > max(fast)))[:6]} GB/s")
print(f"cấp phát được {rows[-1][0]:,} MiB mà KHÔNG báo OOM; mem_get_info lúc này báo trống {free2 / 2**20:,.0f} MiB")
out = pathlib.Path(__file__).resolve().parent.parent / "results" / "lab1_oversubscribe.csv"
with out.open("w", newline="") as f:
    w = csv.writer(f); w.writerow(["allocated_mib", "block_gbps"]); w.writerows(rows)
print("đã ghi", out.name)
