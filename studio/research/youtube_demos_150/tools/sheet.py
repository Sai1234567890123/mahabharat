"""Pick one picture per demo, write cards.json (for the Unreal gallery) and contact sheets.
python tools/sheet.py [--ids 002-036] [--name sheet_a] [--cols 6]"""
import argparse, glob, json, os, re, subprocess
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT, SRC = os.path.join(ROOT, "out"), os.path.join(ROOT, "src", "demos")
FF = r"C:/Users/dharm/AppData/Local/Microsoft/WinGet/Packages/Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-9.1-full_build/bin/ffmpeg.exe"
ap = argparse.ArgumentParser(); ap.add_argument("--ids", default="000-999"); ap.add_argument("--name", default="sheet")
ap.add_argument("--cols", type=int, default=6); a = ap.parse_args()
lo, hi = a.ids.split("-")


def title(did):
    d = glob.glob(os.path.join(SRC, did[:3] + "_*"))
    if not d:
        return did
    rd = os.path.join(d[0], "README.md")
    if os.path.exists(rd):
        for l in open(rd, encoding="utf-8", errors="replace"):
            if l.startswith("#"):
                return re.sub(r"^#+\s*", "", l).strip()
    return os.path.basename(d[0])[4:].replace("_", " ")


def pick(d):
    p = os.path.join(d, "result.png")
    if os.path.exists(p):
        return p
    pngs = [x for x in glob.glob(os.path.join(d, "**", "*.png"), recursive=True) if os.path.getsize(x) > 2000]
    if pngs:
        named = [x for x in pngs if re.search(r"(final|sheet|board|grid|compare|check|contact|result)", os.path.basename(x), re.I)]
        return max(named or pngs, key=os.path.getsize)
    vids = glob.glob(os.path.join(d, "**", "*.mp4"), recursive=True) + glob.glob(os.path.join(d, "**", "*.mov"), recursive=True)
    if vids:
        p = os.path.join(d, "_frame.png")
        subprocess.run([FF, "-y", "-loglevel", "error", "-ss", "1", "-i", vids[0], "-frames:v", "1", p])
        if os.path.exists(p):
            return p
    svg = glob.glob(os.path.join(d, "**", "*.svg"), recursive=True)
    if svg:
        p = os.path.join(d, "_svg.png")
        subprocess.run([os.path.join(ROOT, ".venv", "Scripts", "python.exe"), os.path.join(ROOT, "tools", "svg2png.py"), svg[0], p])
        if os.path.exists(p):
            return p
    return textcard(d)


def textcard(d):
    """Demos whose output is a report: draw the first lines of it as a card."""
    files = [x for x in glob.glob(os.path.join(d, "**", "*"), recursive=True)
             if x.lower().endswith((".md", ".txt", ".csv", ".json", ".html")) and os.path.basename(x) not in ("log.txt",) and not os.path.basename(x).startswith("_")]
    if not files:
        files = [os.path.join(d, "log.txt")] if os.path.exists(os.path.join(d, "log.txt")) else []
    if not files:
        return None
    f = max(files, key=os.path.getsize) if len(files) > 1 else files[0]
    lines = open(f, encoding="utf-8", errors="replace").read().splitlines()
    if os.path.basename(f) == "log.txt":       # keep the demo's own prints, drop add-on noise
        noise = ("Traceback", "  File", "    ", "RuntimeError: unregister", "RLSP", "LOADED", "Error: LZ4", "ModuleNotFound", "###", "Removed console", "Exception in module", "Blender", "Read blend", "Info:", "ImportError", "import boto3", "~", "^")
        lines = [l for l in lines if l.strip() and not l.startswith(noise)]
    im = Image.new("RGB", (960, 540), (30, 28, 26)); dr = ImageDraw.Draw(im)
    try:
        fh = ImageFont.truetype("arialbd.ttf", 22); fb = ImageFont.truetype("consola.ttf", 15)
    except OSError:
        fh = fb = ImageFont.load_default()
    dr.text((24, 16), os.path.relpath(f, OUT).replace("\\", "/"), fill=(255, 196, 122), font=fh)
    for i, l in enumerate(lines[:26]):
        dr.text((24, 56 + i * 18), l[:112], fill=(225, 225, 220), font=fb)
    p = os.path.join(d, "_card.png"); im.save(p); return p


cards = []
for did in sorted(os.listdir(OUT)):
    if not (lo <= did[:3] <= hi) or not os.path.isdir(os.path.join(OUT, did)):
        continue
    p = pick(os.path.join(OUT, did))
    if isinstance(p, tuple):
        p = None
    cards.append({"id": did, "title": title(did), "png": p})
json.dump(cards, open(os.path.join(ROOT, f"cards_{a.name}.json"), "w"), indent=1)

W, H, LH = 320, 180, 34
rows = (len(cards) + a.cols - 1) // a.cols
sheet = Image.new("RGB", (a.cols * W, rows * (H + LH)), (24, 22, 20))
dr = ImageDraw.Draw(sheet)
try:
    f1 = ImageFont.truetype("arialbd.ttf", 15); f2 = ImageFont.truetype("arial.ttf", 12)
except OSError:
    f1 = f2 = ImageFont.load_default()
for k, c in enumerate(cards):
    x, y = (k % a.cols) * W, (k // a.cols) * (H + LH)
    if c["png"]:
        im = Image.open(c["png"]).convert("RGB"); im.thumbnail((W - 6, H - 6))
        sheet.paste(im, (x + (W - im.width) // 2, y + (H - im.height) // 2))
    else:
        dr.rectangle([x + 3, y + 3, x + W - 4, y + H - 4], outline=(120, 60, 50)); dr.text((x + 12, y + H // 2 - 8), "text/data output only", fill=(200, 150, 120), font=f2)
    dr.text((x + 6, y + H + 2), c["id"], fill=(255, 196, 122), font=f1)
    dr.text((x + 46, y + H + 4), c["title"][:44], fill=(225, 225, 225), font=f2)
    dr.text((x + 6, y + H + 19), (os.path.basename(c["png"]) if c["png"] else "")[:52], fill=(140, 140, 140), font=f2)
p = os.path.join(ROOT, f"{a.name}.png"); sheet.save(p); print(p, len(cards), "demos,", sum(1 for c in cards if c["png"]), "with pictures")
