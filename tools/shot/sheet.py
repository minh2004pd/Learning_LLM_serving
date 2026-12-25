"""Ghép ảnh slide thành contact sheet để xem nhanh: python sheet.py <dir> <out_prefix> [per_sheet]"""
import sys, pathlib
from PIL import Image
d, out = pathlib.Path(sys.argv[1]), sys.argv[2]
per = int(sys.argv[3]) if len(sys.argv) > 3 else 4
files = sorted(d.glob("slide*.png"))
for k in range(0, len(files), per):
    ims = [Image.open(f).resize((960, 540)) for f in files[k:k + per]]
    w, h = ims[0].size
    sheet = Image.new("RGB", (w * 2, h * ((len(ims) + 1) // 2)), "black")
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % 2) * w, (i // 2) * h))
    sheet.save(f"{out}_{k // per + 1:02d}.png")
    print(f"{out}_{k // per + 1:02d}.png", [f.stem for f in files[k:k + per]])
