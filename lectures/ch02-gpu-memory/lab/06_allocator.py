"""Lab 6 — Bộ cấp phát (caching allocator) của PyTorch: allocated vs reserved, phân mảnh, và đọc thông báo OOM.

Để thấy OOM thật (WSL2 thường cho tràn sang RAM thay vì báo lỗi), lab giới hạn tiến trình chỉ được dùng 2 GiB
bằng torch.cuda.set_per_process_memory_fraction. Chạy 2 lần: cấu hình mặc định và expandable_segments:True
(biến môi trường PYTORCH_ALLOC_CONF phải đặt TRƯỚC khi CUDA khởi tạo, nên mỗi chế độ chạy trong 1 tiến trình con).
"""
import os
import subprocess
import sys

CHILD = r'''
import torch
MiB = 2 ** 20
total = torch.cuda.get_device_properties(0).total_memory
torch.cuda.set_per_process_memory_fraction(2 * 2**30 / total)        # trần 2 GiB cho tiến trình này
def st(tag):
    print(f"   {tag:<52} allocated {torch.cuda.memory_allocated() / MiB:>6.0f} | reserved {torch.cuda.memory_reserved() / MiB:>6.0f} MiB")

# (a) xin rồi trả: reserved không giảm
x = torch.empty(512 * MiB, dtype=torch.uint8, device="cuda"); st("(a) xin 512 MiB")
del x;                                                              st("    del tensor  → allocated giảm, reserved giữ nguyên")
torch.cuda.empty_cache();                                           st("    empty_cache → trả phần cache về cho GPU")

# (b) phân mảnh: tạo 1 vùng (segment) 1200 MiB rồi trả lại vào cache; 30 khối 40 MiB sau đó được CẮT từ vùng này.
#     Trả xen kẽ 15 khối → 600 MiB trống nhưng nằm rời rạc BÊN TRONG một vùng còn đang dùng, không trả về GPU được.
seg = torch.empty(1200 * MiB, dtype=torch.uint8, device="cuda"); del seg
blocks = [torch.empty(40 * MiB, dtype=torch.uint8, device="cuda") for _ in range(30)]
for i in range(0, 30, 2):
    blocks[i] = None
st("(b) 30 khối 40 MiB, trả xen kẽ 15 khối")
print(f"   reserved − allocated = {(torch.cuda.memory_reserved() - torch.cuda.memory_allocated()) / MiB:.0f} MiB trống trong cache, rời rạc; "
      f"còn được xin thêm tối đa 2048 − {torch.cuda.memory_reserved() / MiB:.0f} = {2048 - torch.cuda.memory_reserved() / MiB:.0f} MiB")
print(f"   tổng 'chỗ trống' = {(2048 * MiB - torch.cuda.memory_allocated()) / MiB:.0f} MiB > 1100 MiB cần xin")
try:
    big = torch.empty(1100 * MiB, dtype=torch.uint8, device="cuda")   # cần 1100 MiB liền
    st("    xin 1100 MiB liền → THÀNH CÔNG")
    del big
except torch.OutOfMemoryError as e:
    msg = str(e).split("\n")[0]
    print("    xin 1100 MiB liền → OOM. Thông báo lỗi:\n      " + msg.replace(". ", ".\n      "))
'''

for mode in ["mặc định", "expandable_segments:True"]:
    env = dict(os.environ)
    env.pop("PYTORCH_ALLOC_CONF", None); env.pop("PYTORCH_CUDA_ALLOC_CONF", None)
    if mode != "mặc định":
        env["PYTORCH_ALLOC_CONF"] = mode
    print(f"\n=== allocator: {mode} (trần 2 GiB) ===")
    r = subprocess.run([sys.executable, "-c", CHILD], env=env, capture_output=True, text=True)
    print(r.stdout.rstrip())
    if r.returncode:
        print(r.stderr[-800:])
