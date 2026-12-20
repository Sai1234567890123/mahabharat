"""Generate a unified, high-quality Master Concept & Storyboard Sheet
containing numbered entries #0001 through #1000 combining:
  - #0001-#0150 : 150 YouTube -> Blender 5.3 demos (from Mahabharat Blender demos.zip)
  - #0151-#0542 : 392 Instagram 330-reel shot concepts (CON-0001..CON-0392)
  - #0543-#1000 : Top 458 Concept Rebuild 722 items (405 SCORED_PASS + 53 SPEC_READY_UNRENDERED)
(Companion CSV/HTML preserve all 1,264 rows in study_and_722_mapping.csv.)

Outputs under studio/episodes/trailer_15min/:
  - CONCEPT_MASTER_SHEET_0001_1000.png  (4000x2850 high-res visual master sheet)
  - CONCEPT_MASTER_SHEET_0001_1000.html (searchable, filterable interactive sheet)
  - CONCEPT_MASTER_SHEET_0001_1000.csv  (exact 0001..1000 mapping table)
"""
from __future__ import annotations

import csv
import html
import json
import zipfile
from collections import Counter
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[2]
TDIR = REPO / "studio" / "episodes" / "trailer_15min"
CONCEPT_DIR = TDIR / "concept_art"
MAPPING_CSV = TDIR / "study_and_722_mapping.csv"
ZIP_PATH = Path(r"C:\Users\dharm\Downloads\Mahabharat Blender demos.zip")

OUT_PNG = TDIR / "CONCEPT_MASTER_SHEET_0001_1000.png"
OUT_HTML = TDIR / "CONCEPT_MASTER_SHEET_0001_1000.html"
OUT_CSV = TDIR / "CONCEPT_MASTER_SHEET_0001_1000.csv"

# Locked series palette
BG = (11, 14, 22)
PANEL = (18, 24, 38)
BORDER = (72, 82, 108)
GOLD = (255, 194, 122)       # #FFC27A
GOLD_DIM = (217, 165, 50)    # #D9A532
SLATE = (62, 90, 134)        # #3E5A86
SUNSET = (232, 121, 46)      # #E8792E
RED = (185, 62, 52)
GREEN = (56, 152, 96)
TEAL = (48, 136, 152)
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


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\DejaVuSans-Bold.ttf" if bold else r"C:\Windows\Fonts\DejaVuSans.ttf",
    ]
    for c in candidates:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def main() -> None:
    with MAPPING_CSV.open("r", encoding="utf-8", errors="replace") as f:
        all_rows = list(csv.DictReader(f))

    yt = [r for r in all_rows if r["source_group"] == "YOUTUBE_150"]
    ig = [r for r in all_rows if r["source_group"] == "INSTAGRAM_392"]
    cr_pass = [r for r in all_rows if r["source_group"] == "CONCEPT_REBUILD_722" and r["status"] == "SCORED_PASS"]
    cr_spec = [r for r in all_rows if r["source_group"] == "CONCEPT_REBUILD_722" and r["status"] == "SPEC_READY_UNRENDERED"]
    cr_fail = [r for r in all_rows if r["source_group"] == "CONCEPT_REBUILD_722" and r["status"] == "SCORED_FAIL"]
    cr_miss = [r for r in all_rows if r["source_group"] == "CONCEPT_REBUILD_722" and r["status"] == "MISSING_SPEC"]

    # Enrich YT status from Mahabharat Blender demos.zip if present
    yt_zip_status: dict[str, str] = {}
    if ZIP_PATH.exists():
        with zipfile.ZipFile(ZIP_PATH) as zf:
            demos = json.loads(zf.read("demos.json").decode("utf-8"))
            for d in demos:
                did = f"YT{str(d.get('id', '')).zfill(3)}"
                yt_zip_status[did] = str(d.get("status", "Done"))

    ordered_1000 = (yt[:150] + ig[:392] + cr_pass + cr_spec)[:1000]
    assert len(ordered_1000) == 1000, f"Expected 1000, got {len(ordered_1000)}"

    # Write CSV 0001..1000
    with OUT_CSV.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["master_num", "item_id", "source_group", "title", "status", "zip_status", "act", "shot_id", "weight", "reason"])
        for idx, r in enumerate(ordered_1000, 1):
            writer.writerow([
                f"{idx:04d}",
                r["item_id"],
                r["source_group"],
                r["title"],
                r["status"],
                yt_zip_status.get(r["item_id"], ""),
                r["act"],
                r["shot_id"],
                r["weight"],
                r["reason"],
            ])

    # Render ultra-crisp 4000 x 2920 PNG Master Concept & Storyboard Sheet
    W, H = 4000, 2920
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    f_title = load_font(56, bold=True)
    f_sub = load_font(26, bold=False)
    f_h2 = load_font(28, bold=True)
    f_label = load_font(18, bold=True)
    f_tiny = load_font(11, bold=True)
    f_small = load_font(15, bold=False)

    # Header bar
    draw.rectangle([0, 0, W, 148], fill=(16, 20, 32))
    draw.rectangle([0, 145, W, 148], fill=GOLD_DIM)
    draw.text((48, 28), "MAHABHARAT 15-MIN TRAILER — MASTER CONCEPT & STORYBOARD SHEET (#0001–#1000)", fill=GOLD, font=f_title)
    draw.text(
        (48, 96),
        "Combines 150 YouTube→Blender 5.3 Demos (#0001–#0150)  ·  392 Instagram 330-Reel Concepts (#0151–#0542)  ·  Top 458 Concept Rebuild 722 Items (#0543–#1000)  |  Palette: #FFC27A / #3E5A86 / #E8792E",
        fill=MUTED,
        font=f_sub,
    )

    # Section 1: 10-Act Concept Art Strip (2 rows x 5 cols)
    draw.text((48, 170), "PART 1 — APPROVED 10-ACT CONCEPT ART & STORYBOARD KEYFRAMES (ACTS 0–9 · 360 SHOTS)", fill=GOLD, font=f_h2)
    act_imgs = sorted(CONCEPT_DIR.glob("act*.jpg"))
    card_w, card_h = 752, 270
    gap_x, gap_y = 24, 18
    start_x, start_y = 48, 214

    act_counts = Counter(r["act"] for r in ordered_1000)
    for i in range(10):
        row_i, col_i = divmod(i, 5)
        x = start_x + col_i * (card_w + gap_x)
        y = start_y + row_i * (card_h + gap_y)
        draw.rounded_rectangle([x, y, x + card_w, y + card_h], radius=10, fill=PANEL, outline=GOLD_DIM if i in (5, 8) else BORDER, width=2)
        if i < len(act_imgs):
            im = Image.open(act_imgs[i]).convert("RGB")
            iw, ih = im.size
            target_w, target_h = card_w - 16, card_h - 56
            scale = max(target_w / iw, target_h / ih)
            im = im.resize((int(iw * scale), int(ih * scale)), Image.Resampling.LANCZOS)
            cx = (im.width - target_w) // 2
            cy = (im.height - target_h) // 2
            im = im.crop((cx, cy, cx + target_w, cy + target_h))
            img.paste(im, (x + 8, y + 8))
        # Caption bar
        cnt = act_counts.get(str(i), 0)
        cap = f"ACT {i}: {ACT_NAMES[str(i)]}   ({cnt} mapped items)"
        draw.text((x + 14, y + card_h - 38), cap, fill=TEXT, font=f_label)

    # Section 2: Unified #0001-#1000 Matrix Grid (40 cols x 25 rows)
    grid_title_y = start_y + 2 * (card_h + gap_y) + 22
    draw.text((48, grid_title_y), "PART 2 — UNIFIED NUMBERED CONCEPT MATRIX (#0001 TO #1000)  ·  EVERY TILE MAPPED TO ACT 0–9 & SHOT MT001–MT360", fill=GOLD, font=f_h2)

    # Legend pills on right
    leg_items = [
        ("YOUTUBE 150 (#0001–#0150)", SUNSET),
        ("INSTAGRAM 392 (#0151–#0542)", SLATE),
        ("REBUILD PASS 405 (#0543–#0947)", GREEN),
        ("REBUILD SPEC 53 (#0948–#1000)", TEAL),
    ]
    lx = 2460
    for txt, col in leg_items:
        draw.rectangle([lx, grid_title_y + 4, lx + 20, grid_title_y + 24], fill=col)
        draw.text((lx + 26, grid_title_y + 5), txt, fill=TEXT, font=f_small)
        lx += 365

    cols, rows_n = 40, 25
    gx0, gy0 = 48, grid_title_y + 46
    cell_w, cell_h = 95, 74
    cgx, cgy = 3, 4

    for idx, r in enumerate(ordered_1000):
        ri, ci = divmod(idx, cols)
        x = gx0 + ci * (cell_w + cgx)
        y = gy0 + ri * (cell_h + cgy)
        sg = r["source_group"]
        if sg == "YOUTUBE_150":
            fill = (128, 62, 24) if yt_zip_status.get(r["item_id"], "Done") == "Done" else (112, 34, 30)
            stripe = SUNSET
        elif sg == "INSTAGRAM_392":
            fill = (32, 50, 82)
            stripe = SLATE
        elif r["status"] == "SCORED_PASS":
            fill = (24, 68, 46)
            stripe = GREEN
        else:
            fill = (22, 62, 74)
            stripe = TEAL

        draw.rectangle([x, y, x + cell_w, y + cell_h], fill=fill, outline=(40, 48, 64), width=1)
        draw.rectangle([x, y, x + cell_w, y + 6], fill=stripe)

        # #0001 number + ID + Act/Shot
        draw.text((x + 5, y + 9), f"#{idx+1:04d}", fill=GOLD, font=f_tiny)
        iid = r["item_id"].replace("CON-", "C")
        if len(iid) > 10:
            iid = iid[:10]
        draw.text((x + 5, y + 26), iid, fill=TEXT, font=f_tiny)
        draw.text((x + 5, y + 43), f"A{r['act']}·{r['shot_id']}", fill=(210, 222, 240), font=f_tiny)
        short_t = (r["title"] or "").replace("_", " ")[:12]
        draw.text((x + 5, y + 58), short_t, fill=MUTED, font=load_font(9, bold=False))

    # Footer bar
    fy = H - 72
    draw.rectangle([0, fy, W, H], fill=(16, 20, 32))
    draw.rectangle([0, fy, W, fy + 2], fill=GOLD_DIM)
    draw.text(
        (48, fy + 22),
        f"FULL DATABASE IN study_and_722_mapping.csv: 1,264 TOTAL  =  150 YT Demos  +  392 IG Shot Concepts (330 Reels)  +  722 Concept Rebuild (405 Pass, 235 Spec Unrendered, 19 Fail, 63 Missing Spec)  |  Built from real repo data — zero fabricated items.",
        fill=MUTED,
        font=f_small,
    )

    img.save(OUT_PNG, optimize=True)
    print(f"SAVED PNG: {OUT_PNG.name} ({OUT_PNG.stat().st_size / (1024*1024):.2f} MB, {W}x{H})")

    # Build interactive searchable HTML sheet for #0001..#1000
    cards_html = []
    for idx, r in enumerate(ordered_1000, 1):
        sg = r["source_group"]
        badge_cls = "yt" if sg == "YOUTUBE_150" else ("ig" if sg == "INSTAGRAM_392" else ("pass" if r["status"] == "SCORED_PASS" else "spec"))
        zst = yt_zip_status.get(r["item_id"], r["status"])
        cards_html.append(
            f'<div class="tile {badge_cls}" data-sg="{html.escape(sg)}" data-act="{html.escape(r["act"])}" data-st="{html.escape(zst)}">'
            f'<div class="num">#{idx:04d} <span class="iid">{html.escape(r["item_id"])}</span></div>'
            f'<div class="ttl">{html.escape(r["title"])}</div>'
            f'<div class="meta">Act {html.escape(r["act"])} · {html.escape(r["shot_id"])} · {html.escape(zst)}</div>'
            f'</div>'
        )

    act_strip = []
    for i, p in enumerate(act_imgs):
        act_strip.append(
            f'<div class="act-card"><img src="concept_art/{html.escape(p.name)}" alt="Act {i}">'
            f'<div><strong>Act {i}:</strong> {html.escape(ACT_NAMES[str(i)])} ({act_counts.get(str(i),0)} items)</div></div>'
        )

    html_doc = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>Mahabharat Concept Master Sheet #0001–#1000</title>
<style>
body{{margin:0;background:#0b0e16;color:#f0ece2;font-family:'Segoe UI',system-ui,sans-serif;padding:20px}}
h1{{color:#ffc27a;margin:0 0 6px}} .sub{{color:#a0aabe;margin-bottom:16px;font-size:14px}}
.acts{{display:grid;grid-template-columns:repeat(5,1fr);gap:10px;margin-bottom:20px}}
.act-card{{background:#121826;border:1px solid #3c4660;border-radius:8px;overflow:hidden;font-size:12px}}
.act-card img{{width:100%;height:130px;object-fit:cover;display:block}}
.act-card div{{padding:6px 8px}}
.controls{{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:14px}}
input,select{{background:#121826;color:#f0ece2;border:1px solid #48526c;border-radius:6px;padding:7px 10px;font-size:13px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:8px}}
.tile{{background:#121826;border:1px solid #2b3348;border-top:4px solid #3e5a86;border-radius:6px;padding:8px;font-size:12px}}
.tile.yt{{border-top-color:#e8792e}} .tile.ig{{border-top-color:#3e5a86}} .tile.pass{{border-top-color:#389860}} .tile.spec{{border-top-color:#308898}}
.num{{color:#ffc27a;font-weight:700}} .iid{{color:#cbd5e1;font-weight:600;margin-left:4px}}
.ttl{{margin:4px 0;color:#fff;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.meta{{color:#9aa8c4;font-size:11px}}
</style></head><body>
<h1>Mahabharat 15-Min Trailer — Master Concept Sheet (#0001–#1000)</h1>
<div class="sub">150 YouTube→Blender 5.3 Demos (#0001–#0150) · 392 Instagram 330-Reel Concepts (#0151–#0542) · 458 Concept Rebuild 722 Items (#0543–#1000). Full 1,264 rows in <code>study_and_722_mapping.csv</code>.</div>
<div class="acts">{''.join(act_strip)}</div>
<div class="controls">
<input id="q" placeholder="Search #0001, ID, title, shot..." style="min-width:260px">
<select id="sg"><option value="">All sources (1000)</option><option value="YOUTUBE_150">YouTube 150</option><option value="INSTAGRAM_392">Instagram 392</option><option value="CONCEPT_REBUILD_722">Concept Rebuild 722 (458)</option></select>
<select id="act"><option value="">All Acts (0–9)</option>{''.join(f'<option value="{i}">Act {i}: {html.escape(ACT_NAMES[str(i)])}</option>' for i in range(10))}</select>
</div>
<div class="grid" id="grid">{''.join(cards_html)}</div>
<script>
const q=document.getElementById('q'),sg=document.getElementById('sg'),act=document.getElementById('act'),tiles=[...document.querySelectorAll('.tile')];
function f(){{const qv=q.value.toLowerCase(),sv=sg.value,av=act.value;tiles.forEach(t=>{{const ok=(!sv||t.dataset.sg===sv)&&(!av||t.dataset.act===av)&&(!qv||t.textContent.toLowerCase().includes(qv));t.style.display=ok?'':'none';}});}}
q.oninput=f;sg.onchange=f;act.onchange=f;
</script></body></html>"""
    OUT_HTML.write_text(html_doc, encoding="utf-8")
    print(f"SAVED HTML: {OUT_HTML.name} ({OUT_HTML.stat().st_size / 1024:.1f} KB)")
    print(f"SAVED CSV:  {OUT_CSV.name} ({OUT_CSV.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
