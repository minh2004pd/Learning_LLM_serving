"""Lab 3b — Vì sao eager và static + compile đôi khi KHÔNG sinh ra đúng cùng một chuỗi token (greedy)?

Sinh 64 token greedy bằng 2 cấu hình, lấy logits từng bước (output_scores), cho 3 prompt:
  (1) prompt sạch; (2) prompt có 26 token "rác" (id 100) đệm ở cuối — prompt bản đầu của lab 3; (3) prompt hiện tại của lab 3.
Ở vị trí khác nhau đầu tiên: xem 2 token có điểm cao nhất cách nhau bao nhiêu, và logits 2 cấu hình lệch bao nhiêu
(chỉ tính các ô hữu hạn: min_new_tokens đặt điểm token kết thúc = −∞).
Nếu 2 token đầu bảng bằng hoặc gần bằng điểm, sai số làm tròn nhỏ (BF16, kernel khác — Ch2 mục 3.2) đủ đổi lựa chọn.
"""
import torch
from common import load

tok, model = load()
clean = tok("Viết một đoạn văn ngắn về Hà Nội.", return_tensors="pt").input_ids.cuda()
padded = torch.cat([clean, clean.new_full((1, 32 - clean.shape[1]), 100)], 1)
lab3 = tok("Hà Nội là thủ đô của Việt Nam, nổi tiếng với phố cổ, hồ Hoàn Kiếm và nhiều món ăn ngon. Hãy viết tiếp:", return_tensors="pt").input_ids.cuda()
for name, ids in [("(1) prompt sạch", clean), ("(2) prompt đệm 26 token rác (id 100)", padded), ("(3) prompt của lab 3", lab3)]:
    runs = {}
    for label, kw in [("eager", {}), ("static+compile", {"cache_implementation": "static"})]:
        with torch.no_grad():
            for _ in range(2):
                o = model.generate(ids, max_new_tokens=64, min_new_tokens=64, do_sample=False,
                                   output_scores=True, return_dict_in_generate=True, **kw)
        runs[label] = (o.sequences[0, ids.shape[1]:], torch.stack(o.scores)[:, 0].float())
    (sa, la), (sb, lb) = runs["eager"], runs["static+compile"]
    diff = (sa != sb).nonzero()
    first = int(diff[0]) if len(diff) else None
    print(f"{name}: 64 token greedy giống nhau {int((sa == sb).sum())}/64; vị trí khác đầu tiên: {first}")
    end = first + 1 if first is not None else 64
    fin = torch.isfinite(la[:end]) & torch.isfinite(lb[:end])
    print(f"   logits 2 cấu hình lệch nhau tối đa {(la[:end] - lb[:end])[fin].abs().max():.4f} trên {end} bước đầu (cùng ngữ cảnh)")
    if first is not None:
        top = la[first].topk(2)
        print(f"   tại bước {first}: logits eager của 2 token đầu bảng = {top.values[0]:.4f} và {top.values[1]:.4f} "
              f"(cách nhau {top.values[0] - top.values[1]:.4f})")
        print(f"   eager chọn {tok.decode([int(sa[first])])!r}, compile chọn {tok.decode([int(sb[first])])!r}; "
              f"đoạn sau đó: {tok.decode(sa[first:first + 4])!r} vs {tok.decode(sb[first:first + 4])!r}")
    print()
