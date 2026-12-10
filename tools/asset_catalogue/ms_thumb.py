"""Make a 160 px thumbnail for one installed Megascans asset from its colour texture (free, local files only).

    python ms_thumb.py SEARCH_DIR OUT_JPG

Called by install_megascans_batch.ps1 after the upload check and before the local copy is deleted:
the headless (-nullrhi) editor saves no thumbnails, but the raw download holds the basecolor map.
Looks for *_B / *_Basecolor / *_Albedo / *_D images, loose or inside the downloaded zip. Exit 0 = written.
"""
import io, re, sys, zipfile
from pathlib import Path

from PIL import Image

Image.MAX_IMAGE_PIXELS = None
PAT = re.compile(r"(_B|_Basecolor|_BaseColor|_Albedo|_D)\.(png|jpe?g|tga)$", re.I)
SIZE = 160


def rank(name):  # prefer the smallest resolution tag, then a jpg over a png
    m = re.search(r"_(\d+)K_", name, re.I)
    return (int(m.group(1)) if m else 99, 0 if name.lower().endswith(("jpg", "jpeg")) else 1, name)


def find(root):
    loose = sorted((p for p in root.rglob("*") if p.is_file() and PAT.search(p.name)), key=lambda p: rank(p.name))
    if loose: return loose[0].read_bytes()
    for z in root.rglob("*.zip"):
        with zipfile.ZipFile(z) as zf:
            names = sorted((n for n in zf.namelist() if PAT.search(n)), key=rank)
            if names: return zf.read(names[0])
    return None


def main():
    data = find(Path(sys.argv[1]))
    if not data: print("no colour texture found"); return 1
    im = Image.open(io.BytesIO(data)); im.draft("RGB", (SIZE * 2, SIZE * 2)); im = im.convert("RGB")
    w, h = im.size; s = min(w, h)
    im = im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s)).resize((SIZE, SIZE), Image.LANCZOS)
    out = Path(sys.argv[2]); out.parent.mkdir(parents=True, exist_ok=True); im.save(out, "JPEG", quality=85)
    print("thumb", out); return 0


if __name__ == "__main__":
    sys.exit(main())
