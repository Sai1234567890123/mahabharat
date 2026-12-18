"""Build 6-frame filmstrip and side-by-side Original-vs-Blender comparison sheet."""

from __future__ import annotations

import json
import pathlib
import sys
from PIL import Image, ImageDraw, ImageFont


def make_filmstrip(frames_dir: pathlib.Path, out_path: pathlib.Path) -> pathlib.Path | None:
    frames = sorted(frames_dir.glob("f_*.png"))
    if not frames:
        return None
    n = min(6, len(frames))
    picks = [frames[round(i * (len(frames) - 1) / max(1, n - 1))] for i in range(n)]
    tw, th = 480, 270
    cols, rows = 3, 2
    sheet = Image.new("RGB", (cols * tw, rows * th), (16, 16, 20))
    for idx, p in enumerate(picks):
        im = Image.open(p).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        sheet.paste(im, ((idx % cols) * tw, (idx // cols) * th))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, quality=88)
    return out_path


def make_compare_sheet(
    target_id: str,
    title: str,
    ref_sheet_path: pathlib.Path | None,
    hero_still_path: pathlib.Path,
    filmstrip_path: pathlib.Path | None,
    out_path: pathlib.Path,
) -> pathlib.Path:
    W, H = 1920, 1080
    canvas = Image.new("RGB", (W, H), (14, 15, 20))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default()

    # Header bar
    draw.rectangle([0, 0, W, 56], fill=(24, 26, 34))
    draw.text((24, 18), f"{target_id} | {title[:110]}", fill=(245, 220, 160), font=font)
    draw.text((24, 68), "ORIGINAL REFERENCE (Reel Contact Sheet)", fill=(180, 210, 255), font=font)
    draw.text((980, 68), "BLENDER BUILD (Hero Keyframe + 6-Frame Animation Strip)", fill=(180, 255, 200), font=font)

    # Left column (original contact sheet fitted into 920x970)
    if ref_sheet_path and ref_sheet_path.exists():
        ref_im = Image.open(ref_sheet_path).convert("RGB")
        ref_im.thumbnail((920, 960), Image.Resampling.LANCZOS)
        canvas.paste(ref_im, (24, 92))
    else:
        draw.rectangle([24, 92, 944, 620], outline=(80, 80, 95), width=2)
        draw.text((40, 340), "No original contact sheet on disk", fill=(180, 140, 140), font=font)

    # Right column top: Hero still (912x513)
    if hero_still_path.exists():
        hero = Image.open(hero_still_path).convert("RGB")
        hero.thumbnail((912, 513), Image.Resampling.LANCZOS)
        canvas.paste(hero, (980, 92))

    # Right column bottom: Filmstrip 3x2 (912x342)
    if filmstrip_path and filmstrip_path.exists():
        fs = Image.open(filmstrip_path).convert("RGB")
        fs.thumbnail((912, 420), Image.Resampling.LANCZOS)
        canvas.paste(fs, (980, 624))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path, quality=90)
    return out_path


if __name__ == "__main__":
    # Usage: python compare_sheet.py <manifest.json> <out_root> [TARGET_ID ...]
    manifest = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
    out_root = pathlib.Path(sys.argv[2])
    root_dir = pathlib.Path(__file__).resolve().parents[2]
    only = set(sys.argv[3:])
    count = 0
    for t in manifest["targets"]:
        tid = t["target_id"]
        if only and tid not in only:
            continue
        tdir = out_root / tid
        hero = tdir / "hero_still.png"
        if not hero.exists():
            continue
        fs = make_filmstrip(tdir / "frames", tdir / "filmstrip_3x2.jpg")
        ref_rel = t.get("contact_sheet", "")
        ref_path = (root_dir / ref_rel) if ref_rel else None
        title = t.get("concept_title") or t.get("visible_action", "")[:90]
        make_compare_sheet(tid, title, ref_path, hero, fs, tdir / "compare_side_by_side.jpg")
        count += 1
    print(f"Built {count} comparison sheets.")
