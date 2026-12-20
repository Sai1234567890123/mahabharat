"""Stitch 10 freshly generated Nano Banana 3 v2 keyframes (or Colab L4 4K Cycles renders)
into a 4K 10-Act Concept Art & Storyboard Sheet.

Usage:
  python studio/tools/stitch_10acts_sheet.py --dir studio/episodes/trailer_15min/concept_art_v2 --out studio/episodes/trailer_15min/CONCEPT_ART_V2_10_ACTS_SHEET.png --title "MAHABHARAT 15-MIN TRAILER — v2 CONCEPT ART (1,234 CONCEPTS)"
  python studio/tools/stitch_10acts_sheet.py --dir studio/episodes/trailer_15min/renders_10acts_4k --out studio/episodes/trailer_15min/COLAB_L4_4K_10_ACTS_SHEET.png --title "MAHABHARAT 15-MIN TRAILER — COLAB L4 4K CYCLES RENDERS"
"""
from __future__ import annotations

import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ACT_META = [
    (0, "00:00–01:15", "24 mm", "Cold Open: Chariots at Dawn", "124"),
    (1, "01:15–02:45", "35 mm", "Hastinapur & Oath of Bhishma", "124"),
    (2, "02:45–04:15", "24 mm", "Maya Sabha Hall of Illusions", "124"),
    (3, "04:15–05:45", "85 mm", "The Game of Dice (Chiaroscuro)", "124"),
    (4, "05:45–07:15", "50 mm", "Exile Forest & Hermitage", "123"),
    (5, "07:15–08:45", "24 mm", "Vishvarupa Cosmic Revelation", "123"),
    (6, "08:45–10:15", "85 mm", "The Bhagavad Gita Dialogue", "123"),
    (7, "10:15–11:45", "24 mm", "War Unleashed & Night Battle", "123"),
    (8, "11:45–13:45", "135 mm", "Arjuna vs Karna Sunset Climax", "123"),
    (9, "13:45–15:00", "50 mm", "Aftermath & Panchajanya Title", "123"),
]

BG = (11, 14, 22)
PANEL = (18, 24, 38)
BORDER = (72, 82, 108)
GOLD = (255, 194, 122)
GOLD_DIM = (217, 165, 50)
TEXT = (240, 236, 226)
MUTED = (160, 170, 190)


def load_font(size: int, bold: bool = False):
    for c in [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def find_act_image(folder: Path, act: int) -> Path | None:
    patterns = [f"act{act:02d}*.*", f"act{act}_*.*", f"*{act:02d}*.*"]
    exts = {".png", ".jpg", ".jpeg", ".webp"}
    for pat in patterns:
        matches = sorted([p for p in folder.glob(pat) if p.suffix.lower() in exts])
        if matches:
            return matches[0]
    return None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", default="MAHABHARAT 15-MIN TRAILER — 10-ACT MASTER SHEET")
    args = ap.parse_args()

    src_dir = Path(args.dir)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    W, H = 3840, 1820
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    f_t = load_font(52, True)
    f_sub = load_font(22, False)
    f_h = load_font(22, True)
    f_sm = load_font(16, True)

    draw.rectangle([0, 0, W, 128], fill=(16, 20, 32))
    draw.rectangle([0, 125, W, 128], fill=GOLD_DIM)
    draw.text((44, 22), args.title, fill=GOLD, font=f_t)
    draw.text((44, 84), "Palette: #FFC27A Gold Key  ·  #3E5A86 Slate Blue Shadow  ·  #E8792E Act 8 Sunset  |  Arjuna+Krishna LEFT ->  ·  Karna RIGHT <-  |  123–124 Concepts / Act", fill=MUTED, font=f_sub)

    cw, ch = 728, 780
    gx, gy = 26, 26
    x0, y0 = 44, 158
    found = 0
    for act, tc, lens, title, n_concepts in ACT_META:
        ri, ci = divmod(act, 5)
        x = x0 + ci * (cw + gx)
        y = y0 + ri * (ch + gy)
        draw.rounded_rectangle([x, y, x + cw, y + ch], radius=12, fill=PANEL, outline=GOLD_DIM if act in (5, 8) else BORDER, width=3)
        p = find_act_image(src_dir, act)
        tw, th = cw - 20, 640
        if p and p.exists():
            im = Image.open(p).convert("RGB")
            sc = max(tw / im.width, th / im.height)
            im = im.resize((int(im.width * sc), int(im.height * sc)), Image.Resampling.LANCZOS)
            cx, cy = (im.width - tw) // 2, (im.height - th) // 2
            img.paste(im.crop((cx, cy, cx + tw, cy + th)), (x + 10, y + 10))
            found += 1
        else:
            draw.rectangle([x + 10, y + 10, x + 10 + tw, y + 10 + th], fill=(24, 30, 46), outline=BORDER, width=2)
            draw.text((x + 190, y + 310), f"AWAITING ACT {act:02d} IMAGE", fill=MUTED, font=f_h)
        draw.text((x + 16, y + 668), f"ACT {act} · {tc} · {lens} · {n_concepts} CONCEPTS", fill=GOLD, font=f_sm)
        draw.text((x + 16, y + 700), title, fill=TEXT, font=f_h)
        draw.text((x + 16, y + 740), p.name if p else "missing", fill=MUTED, font=load_font(14, False))

    img.save(out_path, optimize=True)
    print(f"STITCHED {found}/10 -> {out_path} ({out_path.stat().st_size / (1024*1024):.2f} MB)")


if __name__ == "__main__":
    main()
