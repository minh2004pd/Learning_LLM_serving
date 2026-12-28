# Storyboard — Chương 2: GPU, VRAM và quản lý bộ nhớ

## Mục tiêu (sau chương này người học làm được)
1. Giải thích GPU đọc dữ liệu từ đâu và vì sao băng thông VRAM quyết định tốc độ decode (nối Ch1 §5.3).
2. Chọn dtype có lý do: byte/số, khoảng giá trị, độ chính xác, tốc độ tensor core trên Ampere.
3. Tách VRAM của một tiến trình inference thành: CUDA context · weights · KV cache · activation tạm · logits · cache của allocator.
4. Đọc đúng 3 công cụ đo (nvidia-smi, mem_get_info, memory_allocated/reserved) và thông báo OOM.
5. Ước tính trước một model + context có vừa GPU không, và biết máy WSL2 có thể "tràn" sang RAM thay vì OOM.

## Chuỗi khái niệm (phải dạy theo thứ tự này)
GPU có bộ nhớ riêng (VRAM) ≠ RAM → SM đọc dữ liệu từ VRAM qua các tầng cache → băng thông (GB/s) → PCIe nối GPU với RAM (chậm hơn nhiều)
→ bit/byte, MiB vs GB (Ch1) → dtype = cách lưu 1 số: dấu/mũ/mantissa → khoảng giá trị vs độ chính xác → tensor core (nhân ma trận nhanh với dtype 16 bit)
→ VRAM gồm những phần nào (context, weights, KV, activation, logits) → caching allocator (allocated vs reserved) → phân mảnh → OOM
→ sysmem fallback (WSL2/Windows) → lập ngân sách VRAM → vLLM gpu_memory_utilization (ứng dụng).
Khái niệm mượn từ Ch1 (nhắc lại 1 dòng, không dạy lại): weights, KV cache + công thức, prefill/decode, logits, logits_to_keep.

## Bảng slide
| # | phần | layout | thông điệp chính | visual | số liệu/nguồn |
|---|---|---|---|---|---|
| 1 | — | title | Chương 2: GPU, VRAM và quản lý bộ nhớ | — | — |
| 2 | Vấn đề | problem | Model 1.5B (3 GB) trên GPU 6 GB: prompt 32k chậm gấp 7 lần mà không báo lỗi | 2 số lớn | lab 5 |
| 3 | Mục tiêu | concept | 5 việc làm được | list | — |
| 4 | Nền | concept | 3 điều từ Ch1 cần dùng: weights, KV cache/token, logits | 3 card | Ch1 |
| 5 | Nguyên lý | figure | GPU có bộ nhớ riêng; dữ liệu đi VRAM → L2 → SM | fig1 hierarchy | CUDA guide, đo lab 1 |
| 6 | Nguyên lý | compare | Băng thông: VRAM ~240 GB/s đo được vs tràn sang RAM 4.5 GB/s | fig4 chart | lab 1 |
| 7 | Nguyên lý | figure | dtype = dấu + mũ + mantissa; mũ quyết định khoảng, mantissa quyết định độ mịn | fig2 bit layout | Kalamkar 2019, Micikevicius 2022 |
| 8 | Ví dụ | code | FP16 tràn ở 70000; BF16 thô: 1+1/512 = 1; cộng 0.01 kẹt | output lab 3 | lab 3 |
| 9 | Vì sao 16 bit | result | BF16/FP16 nhanh gấp ~5 lần FP32 nhờ tensor core; nhẹ bằng nửa | bảng TFLOPS + MiB | lab 3 |
| 10 | Khái niệm | figure | VRAM của 1 tiến trình gồm 6 phần | fig3 stacked bar | lab 2 |
| 11 | Đo | compare | 3 công cụ đo thấy 3 thứ khác nhau | bảng | lab 2, PyTorch docs |
| 12 | Cơ chế | concept | Caching allocator: del tensor ≠ trả VRAM; empty_cache | sơ đồ ô | lab 6 (a) |
| 13 | Cơ chế | figure | Phân mảnh: còn 1448 MiB trống mà không xin được 1100 MiB | fig7 segments | lab 6 (b) |
| 14 | Đọc lỗi | code | Thông báo OOM nói gì | output lab 6 | lab 6 |
| 15 | Đoán trước | concept | Prompt dài thì cái gì chiếm VRAM nhiều nhất? | 3 lựa chọn | — |
| 16 | Kết quả | figure | Đỉnh prefill: logits mọi vị trí 297 KiB/token; phần tạm ~35 KiB/token > KV 12 KiB/token | fig5 | lab 4 |
| 17 | Kết quả | result | Vượt VRAM nhanh: không OOM, chậm 1.5–2× mỗi token | fig6 spill | lab 5 |
| 18 | Ví dụ tính tay | steps | Ngân sách: 1.5B BF16 + prompt 16k vừa không? | phép tính | config, lab 4 |
| 19 | Ứng dụng | concept | vLLM: gpu_memory_utilization → phần còn lại là KV cache | sơ đồ | vLLM docs v0.36 |
| 20 | Ôn tập | myth | 5 hiểu sai hay gặp | bảng | — |
| 21 | Tự kiểm tra | check | 3 câu hỏi | details | — |
| 22 | Tổng kết | summary | Một hình: request → các phần VRAM → giới hạn | concept map | — |
| 23 | Tổng kết | summary | 5 điều nhớ | list | — |
| 24 | Tự đánh giá | checklist | checklist | — | — |

Code slides chèn sau slide khái niệm tương ứng (notebook cell N): cell đo 3 công cụ, cell dtype, cell allocator.
Mô phỏng: interactive/vram-planner.html — kéo model/dtype/prompt/batch, thấy từng phần VRAM so với 6 GiB và vùng "tràn".
