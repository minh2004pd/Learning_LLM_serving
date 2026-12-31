# Tiến độ học

Tiêu chí **hoàn thành chương**: (1) chạy xong notebook lab trên máy mình, (2) quiz ≥ 80%, (3) trả lời đạt 3 câu tự giải thích bên dưới (agent chấm), (4) làm ít nhất 2 bài "Tự làm tiếp".

| Chương | Trạng thái | Quiz | Lab | Tự giải thích | Ghi chú lỗ hổng |
|---|---|---|---|---|---|
| 1. Bản chất LLM inference | 📘 đã soạn, chờ học | – | – | – | – |
| 2. GPU, VRAM và quản lý bộ nhớ | 📘 đã soạn, chờ học | – | – | – | – |
| 3. Compute/memory-bound, overhead, roofline | 📘 đã soạn, chờ học | – | – | – | – |

## Chương 1 — câu tự giải thích
1. Giải thích cho một đồng nghiệp backend vì sao chatbot trả lời "từng chữ một" và vì sao không thể sinh cả câu một lúc.
2. KV cache lưu gì, vì sao không lưu Q, và nó đánh đổi cái gì?
3. Prompt dài 6 000 token và output 150 token: phần nào ảnh hưởng TTFT, phần nào ảnh hưởng tổng thời gian? Vì sao?

## Chương 2 — câu tự giải thích
1. Giải thích cho một đồng nghiệp vì sao "model 3 GB trên GPU 6 GB" vẫn có thể chậm hẳn hoặc OOM khi prompt dài. Dùng ít nhất 3 phần của VRAM.
2. allocated, reserved và số nvidia-smi khác nhau thế nào? Khi nào chênh lệch giữa chúng là đáng lo?
3. Vì sao LLM thường dùng BF16 thay vì FP16 hay FP32? Nêu một chỗ BF16 kém hơn FP16.

## Chương 3 — câu tự giải thích
1. Giải thích roofline cho một đồng nghiệp: hai trần là gì, ridge point là gì, và vì sao decode batch 1 nằm bên trái.
2. Vì sao trên laptop này decode eager chậm hơn giới hạn băng thông ~15 lần, và CUDA graph gỡ phần nào?
3. Vì sao tăng batch làm throughput tăng gần tỉ lệ, và khi nào điều đó dừng lại?
