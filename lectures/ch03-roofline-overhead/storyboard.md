# Storyboard — Chương 3: Compute-bound, memory-bound, overhead và roofline

## Mục tiêu (sau chương này người học làm được)
1. Tính FLOP, byte và arithmetic intensity của một phép nhân ma trận / một bước decode.
2. Vẽ roofline cho GPU của mình (2 trần đo được) và đặt một phép tính lên đó để biết nó bị giới hạn bởi gì.
3. Nhận ra trần thứ ba — overhead (CPU gửi lệnh) — bằng profiler, và biết cách gỡ (CUDA graph / torch.compile, batch).
4. Giải thích vì sao decode batch 1 lãng phí GPU và vì sao batch tăng throughput gần như miễn phí.
5. Đo TTFT / TPOT / ITL cho đúng: nhiều request, phân vị, ghi điều kiện phần cứng.

## Chuỗi khái niệm (phải dạy theo thứ tự)
FLOP (phép tính) và byte (dữ liệu đọc/ghi) của một phép tính → thời gian tính = FLOP / tốc độ tính; thời gian đọc = byte / băng thông
→ arithmetic intensity (AI) = FLOP/byte → 2 trần của GPU (trần tính ~26.2 TFLOPS BF16 tính từ thông số; băng thông 284 GB/s đo ở Ch2) → ridge point = trần tính / trần băng thông
→ roofline: hiệu năng đạt được ≤ min(trần tính, AI × băng thông) → GEMV (M = 1) AI ≈ 1 → memory-bound; GEMM lớn → compute-bound
→ decode batch 1 = toàn GEMV → lẽ ra memory-bound ~3.5 ms/token → nhưng đo ~52 ms → trần thứ ba: overhead (launch, Python)
→ profiler: 1 031 kernel/bước, GPU bận ~6–9% (lab 2, 2b) → gỡ overhead: CUDA graph (chụp + phát lại) qua torch.compile reduce-overhead + static cache
→ batch b: AI ≈ b (suy ra), thời gian/bước gần như không đổi khi còn memory/overhead-bound → throughput ∝ b
→ đo TTFT/TPOT/ITL: định nghĩa (NIM, vLLM), phân vị, điều kiện GPU (xung nhịp, công suất 50 W).
Khái niệm mượn: prefill/decode, TTFT/TPOT, synchronize/warm-up/median (Ch1), băng thông VRAM 284 GB/s, TFLOPS theo dtype (Ch2).

## Bảng slide
| # | phần | layout | thông điệp chính | visual | số liệu/nguồn |
|---|---|---|---|---|---|
| 1 | — | title | Chương 3 | — | — |
| 2 | Vấn đề | problem | Lý thuyết 3.5 ms/token, đo 52 ms — 15× khoảng cách nằm ở đâu? | 2 số lớn | Ch1, lab 3 |
| 3 | Mục tiêu | concept | 5 việc | list | — |
| 4 | Nền | concept | 3 điều từ Ch1–2 dùng lại | 3 card | Ch1, Ch2 |
| 5 | Nguyên lý | concept | Mỗi phép tính tốn FLOP và byte; cái nào lâu hơn quyết định | công thức + ví dụ | NVIDIA docs |
| 6 | Nguyên lý | figure | Roofline: 2 trần, ridge point | fig roofline khái niệm | Williams 2009 |
| 7 | Số đo | figure | Phép nhân thật của Qwen trên roofline: M ≤ 64 memory-bound, M ≥ 128 compute-bound | fig1 (lab 1) | lab 1 |
| 8 | Ví dụ tính tay | steps | Decode batch 1: AI ≈ 1, giới hạn 3.5 ms/token | phép tính | Ch2 |
| 9 | Đoán trước | concept | Trong 1 bước decode, GPU bận bao nhiêu %? | 3 lựa chọn | — |
| 10 | Kết quả | figure | Profiler: 1 031 kernel, GPU bận ~6% (có profiler) | timeline (lab 2) | lab 2 |
| 11 | Khái niệm | concept | Trần thứ ba: overhead | 3 card (compute/memory/overhead) | Horace He |
| 12 | Giải pháp | figure | CUDA graph: chụp 1 lần, phát lại bằng 1 lệnh | sơ đồ | PyTorch docs |
| 13 | Kết quả | result | static cache + compile: 50 → 6 ms/token (≈ 9×), gần trần băng thông | bar chart (lab 3) | lab 3 |
| 14 | Cảnh báo | concept | Compile không đổi kết quả... trừ khi 2 token hòa điểm | output lab 3b | lab 3b |
| 15 | Kết quả | figure | Batch: eager phẳng, throughput ×53; compile 4 844 token/s | chart (lab 4) | lab 4 |
| 16 | Đo đúng | concept | TTFT / TPOT / ITL: định nghĩa khác nhau giữa các công cụ | bảng | NIM, vLLM |
| 17 | Kết quả | figure | Phân vị + điều kiện GPU | chart (lab 5) | lab 5 |
| 18 | Ứng dụng | concept | vLLM/SGLang làm gì với 3 trần này (CUDA graph, continuous batching) | sơ đồ | docs |
| 19 | Ôn tập | myth | 5 hiểu sai | bảng | — |
| 20 | Tự kiểm tra | check | 3 câu | — | — |
| 21–23 | Tổng kết | summary/checklist | hình tổng kết, 5 điều nhớ, checklist | — | — |
Mô phỏng: interactive/roofline.html — chọn phép nhân (M) hoặc decode (batch, eager / static + compile), thấy AI, điểm dự đoán trên roofline (= max(tính, đọc)) và điểm đo được (lab 1, lab 4); khoảng cách giữa hai điểm là phần overhead hoặc kernel chưa tối ưu.
