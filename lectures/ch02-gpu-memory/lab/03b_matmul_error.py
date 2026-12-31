"""Lab 3b — Nhân ma trận ở FP32 / TF32 / FP16 / BF16 sai bao nhiêu? So với đáp án FP64 (gần như chính xác).

Cùng phép nhân với lab 3: A @ B, A và B là ma trận 4096 × 4096 số ngẫu nhiên N(0, 1).
Mỗi phần tử của C = tổng 4096 tích → giá trị cỡ ±64 (độ lệch chuẩn √4096 = 64).
Tách sai số theo từng bước (sai tương đối = ‖C_x − C_FP64‖ / ‖C_FP64‖, chuẩn Frobenius):
  (1) LƯU A, B : làm tròn A, B về dtype ngắn, rồi nhân CHÍNH XÁC bằng FP64.
  (2) + GHI C  : như (1), rồi làm tròn kết quả C về dtype đó (vì kết quả cũng được lưu ở dtype đó).
  (3) GPU thật : nhân bằng dtype đó trên GPU (tensor core). (3) − (2) = phần sai do cách cộng dồn bên trong kernel.
Thêm: bật/tắt torch.backends.cuda.matmul.allow_{fp16,bf16}_reduced_precision_reduction (cho phép cộng một phần ở
độ chính xác thấp) để xem có đổi sai số không.
"""
import torch

torch.manual_seed(0)
n = 4096
A = torch.randn(n, n, device="cuda", dtype=torch.float64)
B = torch.randn(n, n, device="cuda", dtype=torch.float64)
C = A @ B                                                    # đáp án gốc, FP64
nC = C.norm()
rel = lambda X: ((X.double() - C).norm() / nC).item()
print(f"C = A @ B, {n}×{n}; độ lớn điển hình của một phần tử (RMS) = {(nC / n).item():.2f}")
print(f"ví dụ phần tử C[0,0] đúng (FP64) = {C[0, 0].item():.6f}\n")

print("1) SAI TƯƠNG ĐỐI CẢ MA TRẬN, tách theo bước")
print(f"{'dtype':<18} | {'(1) lưu A,B':>11} | {'(2) + ghi C':>11} | {'(3) GPU thật':>12} | {'sai lớn nhất':>12} (so với RMS)")
TF32_DEFAULT = torch.backends.cuda.matmul.allow_tf32
for label, dt, tf32 in [("FP32 (không TF32)", torch.float32, False), ("FP32 + TF32", torch.float32, True),
                        ("FP16", torch.float16, False), ("BF16", torch.bfloat16, False)]:
    torch.backends.cuda.matmul.allow_tf32 = tf32
    a, b = A.to(dt), B.to(dt)
    P = a.double() @ b.double()                              # tích chính xác của A, B đã làm tròn
    Cd = (a @ b).double()
    mx = (Cd - C).abs().max().item()
    print(f"{label:<18} | {rel(P):>11.2e} | {rel(P.to(dt)):>11.2e} | {rel(Cd):>12.2e} | {mx:>12.4f} ({mx / (nC / n).item() * 100:.2f}%)")
torch.backends.cuda.matmul.allow_tf32 = TF32_DEFAULT

print("\n2) PHẦN TỬ C[0,0] — đi từng bước")
print(f"   đáp án đúng (FP64)                         : {C[0, 0].item():.6f}")
for label, tf32 in [("FP32 (không TF32)", False), ("FP32 + TF32", True)]:
    torch.backends.cuda.matmul.allow_tf32 = tf32
    print(f"   {label}: GPU thật{' ' * (27 - len(label))}: {(A.float() @ B.float())[0, 0].item():.6f}")
torch.backends.cuda.matmul.allow_tf32 = TF32_DEFAULT
for label, dt in [("FP16", torch.float16), ("BF16", torch.bfloat16)]:
    a, b = A.to(dt), B.to(dt)
    P00 = (a.double() @ b.double())[0, 0]
    print(f"   {label}: làm tròn THẲNG đáp án đúng về {label} : {C[0, 0].to(dt).item():.6f}  (vạch gần nhất)")
    print(f"   {label}: tích chính xác của A, B đã làm tròn  : {P00.item():.6f}  → ghi ở {label}: {P00.to(dt).item():.6f}")
    print(f"   {label}: GPU thật                            : {(a @ b)[0, 0].item():.6f}")

print("\n3) allow_*_reduced_precision_reduction (mặc định PyTorch) — bật/tắt có đổi sai số không?")
for label, dt, flag in [("FP16", torch.float16, "allow_fp16_reduced_precision_reduction"),
                        ("BF16", torch.bfloat16, "allow_bf16_reduced_precision_reduction")]:
    default = getattr(torch.backends.cuda.matmul, flag)
    a, b = A.to(dt), B.to(dt)
    res = {}
    for v in (True, False):
        setattr(torch.backends.cuda.matmul, flag, v)
        res[v] = rel(a @ b)
    setattr(torch.backends.cuda.matmul, flag, default)
    print(f"   {label}: mặc định {flag} = {default} | bật: {res[True]:.4e} | tắt: {res[False]:.4e}")
print("\n(sai tương đối 1e-3 ≈ đúng 3 chữ số có nghĩa; tính trên cả ma trận, từng phần tử gần 0 có thể sai tương đối lớn hơn)")
