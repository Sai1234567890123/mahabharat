"""Build a 100% deduplicated Master Concept & Prompt Library combining ALL unique
items across the Mahabharat repository (zero overlapping CON-xxxx double-counts):

  1. YOUTUBE_150         : 150 unique YouTube -> Blender 5.3 demos (YT002..YT151)
  2. CONCEPT_REBUILD_722 : 722 unique Instagram study items (392 CON + 330 REF)
  3. NB3_ASSETS          : 176 unique Nano Banana 3 asset prompts (A001..A200)
  4. WORLD_22_W1_W8      : 22 worlds x W1-W8 concept prompts from Gemini chat archive
  5. ACT_KEYFRAMES_10    : 10 approved 15-min trailer Act concept art keyframes

Outputs under studio/episodes/trailer_15min/:
  - UNIQUE_MASTER_CONCEPT_LIBRARY.csv
  - UNIQUE_MASTER_CONCEPT_LIBRARY.html
  - UNIQUE_MASTER_CONCEPT_LIBRARY.png
"""
from __future__ import annotations

import csv
import html
import json
import re
import zipfile
from collections import Counter
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[2]
TDIR = REPO / "studio" / "episodes" / "trailer_15min"
CONCEPT_DIR = TDIR / "concept_art"
MAPPING_CSV = TDIR / "study_and_722_mapping.csv"
NB3_MD = REPO / "docs" / "claude_artifacts" / "03_nano_banana_3_prompts.md"
WORLD_MD = REPO / "docs" / "claude_artifacts" / "09_world_concept_prompts_22_worlds.md"
ZIP_PATH = Path(r"C:\Users\dharm\Downloads\Mahabharat Blender demos.zip")

OUT_CSV = TDIR / "UNIQUE_MASTER_CONCEPT_LIBRARY.csv"
OUT_HTML = TDIR / "UNIQUE_MASTER_CONCEPT_LIBRARY.html"
OUT_PNG = TDIR / "UNIQUE_MASTER_CONCEPT_LIBRARY.png"

BG = (11, 14, 22)
PANEL = (18, 24, 38)
BORDER = (72, 82, 108)
GOLD = (255, 194, 122)
GOLD_DIM = (217, 165, 50)
SLATE = (62, 90, 134)
SUNSET = (232, 121, 46)
GREEN = (56, 152, 96)
PURPLE = (138, 92, 190)
TEAL = (48, 136, 152)
CRIMSON = (190, 72, 72)
TEXT = (240, 236, 226)
MUTED = (160, 170, 190)

ACT_NAMES = {
    "0": "Cold Open: Chariots at Dawn",
    "1": "Hastinapur & Oath of Bhishma",
    "2": "Maya Sabha Hall of Illusions",
    "3": "The Game of Dice (Chiaroscuro)",
    "4": "Exile Forest & Hermitage",
    "5": "Vishvarupa Cosmic Revelation",
    "6": "The Bhagavad Gita Dialogue",
    "7": "War Unleashed & Night Battle",
    "8": "Arjuna vs Karna Sunset Climax",
    "9": "Aftermath & Panchajanya Title",
}


def load_font(size: int, bold: bool = False):
    for c in [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def main() -> None:
    items: list[dict[str, str]] = []
    seen_ids: set[str] = set()

    def add(item_id: str, group: str, title: str, status: str, act: str, shot: str, note: str) -> None:
        if item_id in seen_ids:
            return
        seen_ids.add(item_id)
        items.append({
            "item_id": item_id,
            "group": group,
            "title": title.strip()[:120],
            "status": status.strip(),
            "act": act.strip(),
            "shot": shot.strip(),
            "note": note.strip()[:220],
        })

    # YT zip status
    yt_zip_status: dict[str, str] = {}
    if ZIP_PATH.exists():
        with zipfile.ZipFile(ZIP_PATH) as zf:
            for d in json.loads(zf.read("demos.json").decode("utf-8")):
                yt_zip_status[f"YT{str(d.get('id', '')).zfill(3)}"] = str(d.get("status", "Done"))

    # 1 & 2. study_and_722_mapping.csv (deduped: YOUTUBE_150 + CONCEPT_REBUILD_722)
    with MAPPING_CSV.open("r", encoding="utf-8", errors="replace") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        if r["source_group"] == "YOUTUBE_150":
            add(r["item_id"], "YOUTUBE_150", r["title"], yt_zip_status.get(r["item_id"], r["status"]), r["act"], r["shot_id"], r["reason"])
    for r in rows:
        if r["source_group"] == "CONCEPT_REBUILD_722":
            add(r["item_id"], "CONCEPT_REBUILD_722", r["title"], r["status"], r["act"], r["shot_id"], r["reason"])

    # 3. Nano Banana 3 asset prompts (A001..A200)
    nb3_text = NB3_MD.read_text(encoding="utf-8", errors="replace")
    nb3_seen: set[str] = set()
    for line in nb3_text.splitlines():
        m = re.match(r"^(A\d{3})\s+(.+)$", line.strip())
        if m and m.group(1) not in nb3_seen:
            nb3_seen.add(m.group(1))
            add(f"NB3-{m.group(1)}", "NB3_ASSETS", m.group(2), "PROMPT_READY", "-", "-", "TRELLIS.2 1:1 2K isolated asset prompt")

    # 4. World concept prompts (22 worlds x W1-W8)
    w_text = WORLD_MD.read_text(encoding="utf-8", errors="replace")
    cur_world = ""
    cur_world_name = ""
    for line in w_text.splitlines():
        mw = re.match(r"^([A-Z]{3})\.\s+(.+)$", line.strip())
        if mw:
            cur_world = mw.group(1)
            cur_world_name = mw.group(2)
            continue
        mp = re.match(r"^(W[1-8])\s+(.+)$", line.strip())
        if mp and cur_world:
            add(f"WLD-{cur_world}-{mp.group(1)}", "WORLD_22_PROMPTS", f"{cur_world}: {mp.group(2)}", "PROMPT_READY", "-", "-", cur_world_name)

    # 5. 10 approved Act concept art keyframes
    for i in range(10):
        add(f"ACT-{i:02d}", "ACT_KEYFRAMES_10", ACT_NAMES[str(i)], "APPROVED", str(i), f"ACT{i}", "Nano Banana 3 approved 15-min trailer keyframe")

    counts = Counter(it["group"] for it in items)
    total = len(items)
    print(f"TOTAL UNIQUE ITEMS: {total}")
    for k, v in counts.items():
        print(f"  {k:22s}: {v}")

    # Write CSV
    with OUT_CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["num", "item_id", "group", "title", "status", "act", "shot", "note"])
        for idx, it in enumerate(items, 1):
            w.writerow([f"{idx:04d}", it["item_id"], it["group"], it["title"], it["status"], it["act"], it["shot"], it["note"]])

    # Render PNG matrix
    cols = 45
    rows_n = (total + cols - 1) // cols
    cell_w, cell_h, cgx, cgy = 84, 54, 3, 3
    W = 48 * 2 + cols * (cell_w + cgx) - cgx
    act_row_h = 2 * (230 + 16)
    grid_y0 = 156 + 44 + act_row_h + 62
    H = grid_y0 + rows_n * (cell_h + cgy) + 74

    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    f_title = load_font(52, True)
    f_sub = load_font(23, False)
    f_h2 = load_font(26, True)
    f_lbl = load_font(16, True)
    f_tiny = load_font(10, True)
    f_sm = load_font(14, False)

    draw.rectangle([0, 0, W, 140], fill=(16, 20, 32))
    draw.rectangle([0, 137, W, 140], fill=GOLD_DIM)
    draw.text((48, 24), f"MAHABHARAT UNIQUE MASTER CONCEPT LIBRARY (#0001–#{total:04d})", fill=GOLD, font=f_title)
    draw.text(
        (48, 90),
        f"ZERO DUPLICATES  ·  {counts['YOUTUBE_150']} YT Demos  +  {counts['CONCEPT_REBUILD_722']} IG 722 Rebuild  +  {counts['NB3_ASSETS']} NB3 Asset Prompts  +  {counts['WORLD_22_PROMPTS']} World Prompts (22xW1–W8)  +  {counts['ACT_KEYFRAMES_10']} Act Keyframes",
        fill=MUTED,
        font=f_sub,
    )

    # 10-Act strip
    draw.text((48, 158), "APPROVED 10-ACT CONCEPT ART KEYFRAMES (ACTS 0–9)", fill=GOLD, font=f_h2)
    act_imgs = sorted(CONCEPT_DIR.glob("act*.jpg"))
    cw = (W - 96 - 4 * 18) // 5
    ch = 230
    for i in range(10):
        ri, ci = divmod(i, 5)
        x = 48 + ci * (cw + 18)
        y = 200 + ri * (ch + 16)
        draw.rounded_rectangle([x, y, x + cw, y + ch], radius=8, fill=PANEL, outline=GOLD_DIM if i in (5, 8) else BORDER, width=2)
        if i < len(act_imgs):
            im = Image.open(act_imgs[i]).convert("RGB")
            tw, th = cw - 12, ch - 44
            sc = max(tw / im.width, th / im.height)
            im = im.resize((int(im.width * sc), int(im.height * sc)), Image.Resampling.LANCZOS)
            cx, cy = (im.width - tw) // 2, (im.height - th) // 2
            img.paste(im.crop((cx, cy, cx + tw, cy + th)), (x + 6, y + 6))
        draw.text((x + 10, y + ch - 30), f"ACT {i}: {ACT_NAMES[str(i)]}", fill=TEXT, font=f_lbl)

    # Legend + grid title
    gy_hdr = grid_y0 - 44
    draw.text((48, gy_hdr), f"ALL {total} UNIQUE ITEMS (#0001–#{total:04d})", fill=GOLD, font=f_h2)
    gcolors = {
        "YOUTUBE_150": (SUNSET, (118, 56, 22), "YT 150"),
        "CONCEPT_REBUILD_722": (SLATE, (32, 50, 82), "IG 722"),
        "NB3_ASSETS": (GREEN, (24, 68, 46), "NB3 Assets"),
        "WORLD_22_PROMPTS": (PURPLE, (62, 38, 92), "22 Worlds"),
        "ACT_KEYFRAMES_10": (GOLD, (96, 72, 24), "10 Acts"),
    }
    lx = 620
    for grp, (stripe, _, label) in gcolors.items():
        draw.rectangle([lx, gy_hdr + 6, lx + 18, gy_hdr + 24], fill=stripe)
        draw.text((lx + 24, gy_hdr + 6), f"{label} ({counts[grp]})", fill=TEXT, font=f_sm)
        lx += 205

    for idx, it in enumerate(items):
        ri, ci = divmod(idx, cols)
        x = 48 + ci * (cell_w + cgx)
        y = grid_y0 + ri * (cell_h + cgy)
        stripe, fill, _ = gcolors[it["group"]]
        if it["group"] == "YOUTUBE_150" and it["status"] != "Done":
            stripe, fill = CRIMSON, (108, 30, 28)
        draw.rectangle([x, y, x + cell_w, y + cell_h], fill=fill, outline=(38, 46, 62), width=1)
        draw.rectangle([x, y, x + cell_w, y + 5], fill=stripe)
        draw.text((x + 4, y + 8), f"#{idx+1:04d}", fill=GOLD, font=f_tiny)
        draw.text((x + 4, y + 22), it["item_id"][:11], fill=TEXT, font=f_tiny)
        sub = f"A{it['act']} {it['shot']}" if it["act"] != "-" else it["status"][:11]
        draw.text((x + 4, y + 36), sub[:11], fill=MUTED, font=load_font(9, False))

    fy = H - 62
    draw.rectangle([0, fy, W, H], fill=(16, 20, 32))
    draw.rectangle([0, fy, W, fy + 2], fill=GOLD_DIM)
    draw.text((48, fy + 20), f"100% deduplicated unique library: {total} items. Source: study_and_722_mapping.csv + 03_nano_banana_3_prompts.md + 09_world_concept_prompts_22_worlds.md + 10 Act keyframes.", fill=MUTED, font=f_sm)
    img.save(OUT_PNG, optimize=True)
    print(f"SAVED PNG:  {OUT_PNG.name} ({OUT_PNG.stat().st_size/(1024*1024):.2f} MB, {W}x{H})")

    # Write interactive HTML
    gcls = {
        "YOUTUBE_150": "yt",
        "CONCEPT_REBUILD_722": "ig",
        "NB3_ASSETS": "nb",
        "WORLD_22_PROMPTS": "wl",
        "ACT_KEYFRAMES_10": "ac",
    }
    tiles = []
    for idx, it in enumerate(items, 1):
        tiles.append(
            f'<div class="tile {gcls[it["group"]]}" data-g="{html.escape(it["group"])}" data-a="{html.escape(it["act"])}">'
            f'<div class="num">#{idx:04d} <span class="iid">{html.escape(it["item_id"])}</span></div>'
            f'<div class="ttl">{html.escape(it["title"])}</div>'
            f'<div class="meta">{html.escape(it["group"])} · {html.escape(it["status"])} · A{html.escape(it["act"])} {html.escape(it["shot"])}</div></div>'
        )
    html_doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>Mahabharat Unique Master Concept Library ({total} items)</title>
<style>
body{{margin:0;background:#0b0e16;color:#f0ece2;font-family:'Segoe UI',system-ui,sans-serif;padding:20px}}
h1{{color:#ffc27a;margin:0 0 6px}} .sub{{color:#a0aabe;margin-bottom:14px;font-size:14px}}
.controls{{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:14px}}
input,select{{background:#121826;color:#f0ece2;border:1px solid #48526c;border-radius:6px;padding:7px 10px;font-size:13px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:8px}}
.tile{{background:#121826;border:1px solid #2b3348;border-top:4px solid #3e5a86;border-radius:6px;padding:8px;font-size:12px}}
.tile.yt{{border-top-color:#e8792e}} .tile.ig{{border-top-color:#3e5a86}} .tile.nb{{border-top-color:#389860}} .tile.wl{{border-top-color:#8a5cbe}} .tile.ac{{border-top-color:#ffc27a}}
.num{{color:#ffc27a;font-weight:700}} .iid{{color:#cbd5e1;font-weight:600;margin-left:4px}}
.ttl{{margin:4px 0;color:#fff;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.meta{{color:#9aa8c4;font-size:11px}}
</style></head><body>
<h1>Mahabharat Unique Master Concept Library — {total} Unique Items</h1>
<div class="sub">Zero duplicates: {counts['YOUTUBE_150']} YT Demos · {counts['CONCEPT_REBUILD_722']} IG 722 Rebuild · {counts['NB3_ASSETS']} NB3 Asset Prompts · {counts['WORLD_22_PROMPTS']} World Prompts · {counts['ACT_KEYFRAMES_10']} Act Keyframes.</div>
<div class="controls">
<input id="q" placeholder="Search #0001, ID, title..." style="min-width:260px">
<select id="g"><option value="">All groups ({total})</option>{''.join(f'<option value="{k}">{k} ({counts[k]})</option>' for k in counts)}</select>
<select id="a"><option value="">All Acts</option><option value="-">Non-Act / Library</option>{''.join(f'<option value="{i}">Act {i}</option>' for i in range(10))}</select>
</div>
<div class="grid">{''.join(tiles)}</div>
<script>
const q=document.getElementById('q'),g=document.getElementById('g'),a=document.getElementById('a'),ts=[...document.querySelectorAll('.tile')];
function f(){{const qv=q.value.toLowerCase(),gv=g.value,av=a.value;ts.forEach(t=>{{t.style.display=(!gv||t.dataset.g===gv)&&(!av||t.dataset.a===av)&&(!qv||t.textContent.toLowerCase().includes(qv))?'':'none';}});}}
q.oninput=f;g.onchange=f;a.onchange=f;
</script></body></html>"""
    OUT_HTML.write_text(html_doc, encoding="utf-8")
    print(f"SAVED HTML: {OUT_HTML.name} ({OUT_HTML.stat().st_size/1024:.1f} KB)")
    print(f"SAVED CSV:  {OUT_CSV.name} ({OUT_CSV.stat().st_size/1024:.1f} KB)")


if __name__ == "__main__":
    main()
