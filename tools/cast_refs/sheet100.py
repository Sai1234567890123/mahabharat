import sys, pathlib
from PIL import Image, ImageDraw, ImageFont
V = pathlib.Path(r"D:\mahabharat_refs") / sys.argv[1] / "v2"; fs = sorted((V / "raw").glob("*.jpg"))
cols, cw, ch = 10, 200, 260; rows = (len(fs) + cols - 1) // cols
G = Image.new("RGB", (cols * cw, rows * ch), (18, 18, 22)); d = ImageDraw.Draw(G)
try: f = ImageFont.truetype("arialbd.ttf", 18)
except Exception: f = ImageFont.load_default()
for i, p in enumerate(fs):
    im = Image.open(p); im.thumbnail((cw - 6, ch - 6)); x, y = (i % cols) * cw, (i // cols) * ch
    G.paste(im, (x + 3, y + 3)); d.rectangle([x, y, x + 46, y + 22], fill=(150, 20, 20) if i < 10 else (20, 90, 150)); d.text((x + 4, y + 1), str(i + 1), font=f, fill="white")
G.save(V / "sheet100.jpg", quality=80); print(V / "sheet100.jpg")
