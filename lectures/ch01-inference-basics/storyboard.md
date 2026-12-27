# Storyboard — Chương 1: Bản chất của LLM inference

> Cập nhật 2026-12-27: thêm 2 slide embedding (5b, 5c) ngay sau slide “một lần forward”: vì sao tra bảng, bảng nằm ở đâu, residual qua 24 layer, LM head dùng chung bảng (lab 8). Sampling đặt ngay trước slide autoregressive. Tổng 37 slide.
> Cập nhật 2026-12-25 (lần 2): thêm cụm 9f1–9f4 “mỗi head nhìn vào đâu?” với số đo thật lab 7 (theo yêu cầu người học: ví dụ thật, giải thích trọng số là q·k hay có v, vì sao head nhìn như vậy, lời văn đơn giản). Đặt SAU cụm GQA để không dùng query head/KV head trước khi dạy. Slide thực tế: 14–17; tổng 35 slide.
> Cập nhật 2026-12-25: thêm cụm 9b–9e (head, query head, KV head, GQA) theo phản hồi người học: các khái niệm này được dùng mà chưa giải thích. Slide thực tế: 10–13; sampling chuyển lên slide 7.

Trình tự sư phạm: **Vấn đề → Kiến thức nền → Nguyên lý → Giải pháp (KV cache) → Ví dụ tính tay → Thí nghiệm → Ứng dụng → Tổng kết**.
Mỗi slide một thông điệp. Số liệu: chỉ lấy từ `results/*.txt`, notebook đã chạy, hoặc nguồn trong `knowledge_base/sources.md`.

| # | Phần | Layout | Thông điệp chính | Visual | Số liệu / nguồn |
|---|---|---|---|---|---|
| 1 | Mở bài | title | Vì sao chatbot hiện chữ từng chút một? | — | — |
| 2 | Vấn đề | problem | Trên laptop này: token đầu sau ~0.05 s, nhưng 500 token mất 23–35 s | fig0 streaming (token thật) | lab 3 + notebook cell 12 |
| 3 | Mục tiêu | concept | 4 việc làm được sau chương | danh sách | — |
| 4 | Kiến thức nền | grid4 | 4 điều cần nhớ: decoder, attention q·k·v, softmax, GPU bất đồng bộ | 4 thẻ + link học thêm | 3B1B, Illustrated Transformer, PyTorch docs |
| 5 | Nền tảng | compare | Inference khác training: không có đáp án sẵn → phải sinh tuần tự | bảng | — |
| 6 | Cơ chế | figure | Một lần forward chỉ cho ra 1 token | fig1 + 3 chú thích | config Qwen2.5-0.5B |
| 7 | Cơ chế | concept | Autoregressive: bước sau cần token của bước trước | chuỗi token thật | notebook cell 8 |
| 8 | Cơ chế | figure | Prefill song song (→ TTFT), decode tuần tự (→ TPOT) | fig2 | định nghĩa: NVIDIA NIM docs |
| 9b | Cơ chế | concept | Attention chia thành nhiều head: 896 = 14 × 64; query head vs KV head | thanh 14 head + 2 KV head | config, Vaswani 2017 §3.2.2 |
| 9c | Cơ chế | figure | 14 query head nhưng chỉ 2 KV head; nhóm 7 head đọc chung 1 cặp K,V | fig8 (vẽ tay) | cell 9b, repeat_kv, enable_gqa |
| 9d | Code | code | k_proj chỉ có 128 hàng = 2 KV head × 64 | cell 9b | notebook |
| 9e | So sánh | compare | MHA / GQA / MQA: KV cache ∝ số KV head (84 → 12 KiB) | fig9 (vẽ tay) | Shazeer 2019, Ainslie 2023 |
| 9f1 | Cơ chế | concept | Ô màu = softmax(q·k/√64): chỉ q và k, chưa có v; v dùng ở bước sau | bảng điểm → trọng số hàng “are” | lab 7 mục 5 |
| 9f2 | Số đo | figure | 3 head thật: token trước, induction, chủ ngữ (chưa chắc) | fig10 (heatmap từ số đo, không vẽ tay) | lab 7 mục 1–3 |
| 9f3 | Vì sao | concept | Vì sao: vị trí (RoPE), head chủ ngữ chỉ đúng 2/4 câu mới (bài học chọn lọc), sink do softmax tổng = 1 | 3 card | lab 7 mục 1, 3, 4; Su 2021; Xiao 2023 |
| 9f4 | Vì sao | steps | Induction cần previous-token head: tắt L8H7 → L9H13, L11H12 sụp; 3 head đối chứng; L16H3 = đường dự phòng | bảng ablation | lab 7 mục 6; Olsson 2022 |
| 9 | Vấn đề | figure | Không cache: tính lại cả chuỗi mỗi bước (18 vs 6 ô) | fig4 | phép đếm |
| 10 | Giải pháp | concept | KV cache = lưu K,V của token cũ, chính xác vì causal mask | sơ đồ HTML 3 thao tác | HF "How caching works" |
| 11 | Cơ chế | figure | Bên trong 1 bước decode: chỉ tính q,k,v của token mới | fig3 + 3 chú thích | notebook cell 9–10 |
| 12 | Ví dụ | steps | Tính tay KV cache Qwen2.5-0.5B: 12 KiB/token → 48 MiB @ 4096 | các bước | config.json |
| 13 | Ví dụ | steps | Phục vụ thật: Llama-3.1-8B, 20 người × 8192 token → 20 GiB KV | các bước | config (mirror), paper Llama 3 |
| 14 | So sánh | compare | KV cache tỉ lệ với số KV head → GQA giảm 4× | fig6 | config, paper GQA |
| 15 | Khái niệm | concept | Sampling: chia logits cho T rồi softmax | fig5 (số thật) | notebook cell 6 |
| 16 | Thí nghiệm | concept | Đoán trước 3 kết quả trước khi chạy | 3 thẻ dự đoán + cấu hình máy | results/env.txt |
| 17 | Code | code | “Hà Nội là thủ đô của” = 7 token | cell 2 | notebook |
| 18 | Code | code | Decode: input luôn (1,1), cache dài thêm 1 | cell 10 | notebook |
| 19 | Kết quả | compare | Bất ngờ: prompt ngắn, cache không nhanh hơn | bảng số thật | lab 2, cell 11 |
| 20 | Kết quả | result | Decode ~46–71 ms/token, gần như phẳng | biểu đồ | lab 3, cell 12 |
| 21 | Kết quả | code | 98% thời gian mỗi bước là CPU gửi lệnh | thanh tỉ lệ + cell 15 | lab 5, cell 15 |
| 22 | Ứng dụng | grid4 | Khi nào các kiến thức này quyết định hệ thống | 4 tình huống | — |
| 23 | Ôn tập | myth | 5 hiểu sai hay gặp | 2 cột | — |
| 24 | Ôn tập | check | 3 câu tự kiểm tra (bấm để xem đáp án) | — | — |
| 25 | Tổng kết | summary | Chương 1 trong một hình | fig7 concept map (toàn slide, chữ ≥ 14 px) | — |
| 26 | Tổng kết | summary | 5 điều phải nhớ | 5 thẻ đánh số | — |
| 27 | Tổng kết | checklist | Tự đánh giá + bước tiếp theo | checklist | — |
