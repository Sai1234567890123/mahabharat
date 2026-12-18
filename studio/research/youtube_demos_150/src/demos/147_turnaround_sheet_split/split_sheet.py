"""Split a 4-panel turnaround sheet (front, left, back, right) into equal, same-scale views.

python split_sheet.py sheet.png --out views [--panels 4] [--tol 0.03]
"""
import argparse
import json
import os

from PIL import Image

ORDER = ["front", "left", "back", "right"]          # sheet order from the turnaround prompt
AZIMUTH = {"front": 0, "back": 180, "right": 90, "left": -90}
PIXAL_ORDER = ["front", "back", "right", "left"]    # matches azimuths 0,180,90,-90 in the config node


def bbox(img, thresh=24):
    """Bounding box of the figure: alpha if present, else anything brighter than near-black."""
    if img.mode == "RGBA" and img.getextrema()[3][0] < 255:
        return img.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
    from PIL import ImageChops
    rgb = img.convert("RGB")                       # background = corner colour (white or black sheets both work)
    bg = Image.new("RGB", rgb.size, rgb.getpixel((0, 0)))
    g = ImageChops.difference(rgb, bg).convert("L").point(lambda v: 255 if v > thresh else 0)
    return g.getbbox()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sheet")
    ap.add_argument("--out", default="views")
    ap.add_argument("--panels", type=int, default=4)
    ap.add_argument("--tol", type=float, default=0.03)
    ap.add_argument("--size", type=int, default=1024)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    sheet = Image.open(a.sheet).convert("RGBA")
    pw = sheet.width // a.panels
    crops, stats = {}, {}
    for i, name in enumerate(ORDER[: a.panels]):
        panel = sheet.crop((i * pw, 0, (i + 1) * pw, sheet.height))
        bb = bbox(panel)
        if not bb:
            raise SystemExit(f"empty panel {i} ({name})")
        crops[name] = panel.crop(bb)
        stats[name] = {"height": bb[3] - bb[1], "baseline": bb[3]}

    hs = [s["height"] for s in stats.values()]
    bs = [s["baseline"] for s in stats.values()]
    ok = True
    for name, s in stats.items():
        dh = abs(s["height"] - max(hs)) / max(hs)
        db = abs(s["baseline"] - max(bs)) / sheet.height
        flag = "OK" if dh <= a.tol and db <= a.tol else "WARN"
        ok &= flag == "OK"
        print(f"{name:6s} height {s['height']:5d} ({dh:.1%} off)  baseline {s['baseline']:5d} ({db:.1%} off)  {flag}")

    # one scale for all views: the tallest/widest crop fills 90 % of the square
    big = max(max(c.width, c.height) for c in crops.values())
    k = 0.9 * a.size / big
    for name, c in crops.items():
        c = c.resize((max(1, round(c.width * k)), max(1, round(c.height * k))), Image.LANCZOS)
        sq = Image.new("RGBA", (a.size, a.size), (255, 255, 255, 255))
        # feet on a common baseline 5 % above the bottom
        sq.alpha_composite(c, ((a.size - c.width) // 2, int(a.size * 0.95) - c.height))
        sq.convert("RGB").save(os.path.join(a.out, f"{name}.png"))

    meta = {
        "order": PIXAL_ORDER,
        "files": [f"{n}.png" for n in PIXAL_ORDER],
        "azimuths": [AZIMUTH[n] for n in PIXAL_ORDER],
        "elevations": [0, 0, 0, 0],
        "fov": 20,
        "source": os.path.basename(a.sheet),
        "consistent": ok,
    }
    with open(os.path.join(a.out, "multiview_order.json"), "w") as f:
        json.dump(meta, f, indent=2)
    print("ALL OK" if ok else "Regenerate the sheet (new seed) before 3D")


if __name__ == "__main__":
    main()
