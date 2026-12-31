"""Lab 6b — Nhìn vào bên trong allocator: vì sao expandable_segments xin được 1 100 MiB còn mặc định thì OOM?

Lặp lại đúng thí nghiệm phân mảnh của lab 6 (trần 2 GiB), nhưng sau mỗi bước in ra danh sách VÙNG NHỚ (segment)
từ torch.cuda.memory_snapshot(): địa chỉ bắt đầu, kích thước, bao nhiêu MiB đang chứa tensor.
Mỗi chế độ chạy trong 1 tiến trình con (PYTORCH_ALLOC_CONF phải đặt trước khi CUDA khởi tạo).
"""
import os
import subprocess
import sys

CHILD = r'''
import torch
MiB = 2 ** 20
torch.cuda.set_per_process_memory_fraction(2 * 2**30 / torch.cuda.get_device_properties(0).total_memory)
base = None
def segs(tag):
    global base
    ss = sorted(torch.cuda.memory_snapshot(), key=lambda s: s["address"])
    if base is None and ss:
        base = ss[0]["address"]
    print(f"  {tag}: reserved {torch.cuda.memory_reserved() / MiB:.0f} MiB, allocated {torch.cuda.memory_allocated() / MiB:.0f} MiB, {len(ss)} vùng")
    for s in ss:
        used = sum(b["size"] for b in s["blocks"] if b["state"] == "active_allocated")
        print(f"     vùng @ +{(s['address'] - base) / MiB:>7.0f} MiB | kích thước {s['total_size'] / MiB:>6.0f} MiB | đang dùng {used / MiB:>5.0f} MiB")
seg = torch.empty(1200 * MiB, dtype=torch.uint8, device="cuda"); del seg
blocks = [torch.empty(40 * MiB, dtype=torch.uint8, device="cuda") for _ in range(30)]
for i in range(0, 30, 2):
    blocks[i] = None
segs("A. sau khi trả xen kẽ 15 khối")
try:
    big = torch.empty(1100 * MiB, dtype=torch.uint8, device="cuda")
    off = (big.data_ptr() - base) / MiB
    segs(f"B. xin 1 100 MiB → THÀNH CÔNG, khối mới bắt đầu ở địa chỉ +{off:.0f} MiB")
except torch.OutOfMemoryError:
    segs("B. xin 1 100 MiB → OOM")
'''
import ctypes
# Kích thước "trang" mà API bộ nhớ ảo của CUDA dùng để gắn/gỡ bộ nhớ thật (hỏi thẳng driver)
_cu = ctypes.CDLL("libcuda.so.1"); _cu.cuInit(0)
class _Loc(ctypes.Structure): _fields_ = [("type", ctypes.c_int), ("id", ctypes.c_int)]
class _Flags(ctypes.Structure): _fields_ = [("compressionType", ctypes.c_ubyte), ("gpuDirectRDMACapable", ctypes.c_ubyte),
                                            ("usage", ctypes.c_ushort), ("reserved", ctypes.c_ubyte * 4)]
class _Prop(ctypes.Structure): _fields_ = [("type", ctypes.c_int), ("requestedHandleTypes", ctypes.c_int), ("location", _Loc),
                                           ("win32HandleMetaData", ctypes.c_void_p), ("allocFlags", _Flags)]
_p = _Prop(); _p.type = 1; _p.location.type = 1; _p.location.id = 0      # PINNED, trên GPU 0
_g = ctypes.c_size_t()
_cu.cuMemGetAllocationGranularity(ctypes.byref(_g), ctypes.byref(_p), 0)
print(f"cuMemGetAllocationGranularity (tối thiểu): {_g.value:,} byte = {_g.value / 2**20:g} MiB — đơn vị nhỏ nhất để gắn/gỡ bộ nhớ thật")
for mode in ["mặc định", "expandable_segments:True"]:
    env = {k: v for k, v in os.environ.items() if k not in ("PYTORCH_ALLOC_CONF", "PYTORCH_CUDA_ALLOC_CONF")}
    if mode != "mặc định":
        env["PYTORCH_ALLOC_CONF"] = mode
    print(f"\n=== allocator: {mode} (trần 2 048 MiB) ===")
    r = subprocess.run([sys.executable, "-c", CHILD], env=env, capture_output=True, text=True)
    print(r.stdout.rstrip() or r.stderr[-1500:])
