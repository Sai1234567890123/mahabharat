import json, pathlib, sys
from PIL import Image, ImageDraw, ImageFont
R = pathlib.Path(r"D:\mahabharat_refs")
out = sys.argv[1]; ids = sys.argv[2:]
cols, cw, ch, pad = 14, 140, 186, 5
f = ImageFont.truetype("arialbd.ttf", 17); hf = ImageFont.truetype("arialbd.ttf", 26)
blocks = []
for i, cid in enumerate(ids):
    k = json.loads((R / cid / "candidates.json").read_text())
    blocks.append((chr(65 + i), cid, k))
H = sum(40 + ((len(k) + cols - 1) // cols) * (ch + pad) for _, _, k in blocks) + pad
W = cols * (cw + pad) + pad
c = Image.new("RGB", (W, H), (18, 18, 22)); d = ImageDraw.Draw(c); y = pad
for L, cid, k in blocks:
    d.text((pad, y + 5), f"{L} = {cid} ({len(k)})", fill=(255, 210, 60), font=hf); y += 40
    for j, it in enumerate(k):
        r, q = divmod(j, cols); x = pad + q * (cw + pad); yy = y + r * (ch + pad)
        im = Image.open(it["file"]).convert("RGB"); im.thumbnail((cw, ch)); c.paste(im, (x + (cw - im.width) // 2, yy + (ch - im.height) // 2))
        t = f"{L}{it['n']}"; d.rectangle([x, yy, x + 48, yy + 21], fill=(200, 30, 30)); d.text((x + 3, yy + 1), t, fill="white", font=f)
    y += ((len(k) + cols - 1) // cols) * (ch + pad)
c.save(out, quality=84); print(W, H)
