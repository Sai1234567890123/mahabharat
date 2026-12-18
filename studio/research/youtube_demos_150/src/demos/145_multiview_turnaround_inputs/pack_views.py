"""Square, centre and scale-match painted views for Pixal3D multiview; writes mv_0..3.png + contact.png.
python pack_views.py <in_dir with view_*.png> <out_dir> [--size 1024]"""
import sys, os, glob
from PIL import Image

src, dst = sys.argv[1], sys.argv[2]
size = int(sys.argv[sys.argv.index("--size") + 1]) if "--size" in sys.argv else 1024
os.makedirs(dst, exist_ok=True)
files = sorted(glob.glob(os.path.join(src, "view_*.png")))      # view_0_az0, view_1_az180, view_2_az90, view_3_az-90
ims = [Image.open(f).convert("RGBA") for f in files]
boxes = [im.getbbox() or (0, 0, im.width, im.height) for im in ims]
tallest = max(b[3] - b[1] for b in boxes)
scale = (size * 0.88) / tallest                                  # same scale for all views
out = []
for i, (im, b) in enumerate(zip(ims, boxes)):
    crop = im.crop(b); crop = crop.resize((max(1, int(crop.width * scale)), max(1, int(crop.height * scale))))
    canvas = Image.new("RGBA", (size, size), (255, 255, 255, 255))
    canvas.alpha_composite(crop, ((size - crop.width) // 2, size - crop.height - int(size * 0.06)))  # feet aligned
    p = os.path.join(dst, f"mv_{i}.png"); canvas.convert("RGB").save(p); out.append(canvas)
sheet = Image.new("RGB", (size * len(out), size), "white")
for i, c in enumerate(out):
    sheet.paste(c.convert("RGB"), (i * size, 0))
sheet.save(os.path.join(dst, "contact.png"))
print("packed", len(out), "views at scale", round(scale, 3))
