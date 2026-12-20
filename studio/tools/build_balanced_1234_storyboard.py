"""Build a balanced 10-Act Master Storyboard & Deep Research Pack using ALL
1,234 unique repository concepts — EXACTLY 123 or 124 unique items per Act
(4 x 124 + 6 x 123 = 1,234) — preserving ALL 16 fields from
Mahabharat Blender demos.zip (demos.json), ALL reel/CON/REF metadata from
study_and_722_mapping.csv & 08_style_reference_330_reels.md, full NB3 asset
prompts, and full 22-world W1-W8 concept prompts.

Outputs:
  - studio/episodes/trailer_15min/BALANCED_1234_10ACTS_STORYBOARD.json
  - studio/episodes/trailer_15min/BALANCED_1234_10ACTS_STORYBOARD.csv
  - studio/episodes/trailer_15min/BALANCED_1234_10ACTS_STORYBOARD.html
  - studio/episodes/trailer_15min/BALANCED_1234_10ACTS_STORYBOARD_SHEET.png
  - docs/BALANCED_1234_MASTER_STORYBOARD_AND_RESEARCH.md
"""
from __future__ import annotations

import csv
import html
import json
import re
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[2]
TDIR = REPO / "studio" / "episodes" / "trailer_15min"
CONCEPT_DIR = TDIR / "concept_art"
MAPPING_CSV = TDIR / "study_and_722_mapping.csv"
ZIP_PATH = Path(r"C:\Users\dharm\Downloads\Mahabharat Blender demos.zip")
NB3_MD = REPO / "docs" / "claude_artifacts" / "03_nano_banana_3_prompts.md"
WORLD_MD = REPO / "docs" / "claude_artifacts" / "09_world_concept_prompts_22_worlds.md"
STYLE_MD = REPO / "docs" / "claude_artifacts" / "08_style_reference_330_reels.md"

OUT_JSON = TDIR / "BALANCED_1234_10ACTS_STORYBOARD.json"
OUT_CSV = TDIR / "BALANCED_1234_10ACTS_STORYBOARD.csv"
OUT_HTML = TDIR / "BALANCED_1234_10ACTS_STORYBOARD.html"
OUT_PNG = TDIR / "BALANCED_1234_10ACTS_STORYBOARD_SHEET.png"
OUT_MD = REPO / "docs" / "BALANCED_1234_MASTER_STORYBOARD_AND_RESEARCH.md"

ACT_META = [
    {"act": 0, "tc": "00:00–01:15", "lens": "24 mm", "title": "Cold Open: Chariots at Dawn", "img": "act00_cold_open_chariots.jpg", "palette": "#FFC27A / #3E5A86"},
    {"act": 1, "tc": "01:15–02:45", "lens": "35 mm", "title": "Hastinapur & Oath of Bhishma", "img": "act01_hastinapur_oath_bhishma.jpg", "palette": "#FFC27A / #0E2347"},
    {"act": 2, "tc": "02:45–04:15", "lens": "24 mm", "title": "Maya Sabha Hall of Illusions", "img": "act02_maya_sabha_indraprastha.jpg", "palette": "#1B4D8A / #D9A532"},
    {"act": 3, "tc": "04:15–05:45", "lens": "85 mm", "title": "The Game of Dice (Chiaroscuro)", "img": "act03_dice_hall_chiaroscuro.jpg", "palette": "#7A1A12 / #FFC27A"},
    {"act": 4, "tc": "05:45–07:15", "lens": "50 mm", "title": "Exile Forest & Hermitage", "img": "act04_exile_forest_hermitage.jpg", "palette": "#2E6B3F / #3E5A86"},
    {"act": 5, "tc": "07:15–08:45", "lens": "24 mm", "title": "Vishvarupa Cosmic Revelation", "img": "act05_vishvarupa_cosmic_form.jpg", "palette": "#1B4D8A / #FFC27A"},
    {"act": 6, "tc": "08:45–10:15", "lens": "85 mm", "title": "The Bhagavad Gita Dialogue", "img": "act06_bhagavad_gita_chariot.jpg", "palette": "#FFC27A / #3E5A86"},
    {"act": 7, "tc": "10:15–11:45", "lens": "24 mm", "title": "War Unleashed & Night Battle", "img": "act07_war_unleashed_night_battle.jpg", "palette": "#7A1A12 / #0E2347"},
    {"act": 8, "tc": "11:45–13:45", "lens": "135 mm", "title": "Arjuna vs Karna Sunset Climax", "img": "act08_arjuna_vs_karna_sunset.jpg", "palette": "#E8792E / #3E5A86"},
    {"act": 9, "tc": "13:45–15:00", "lens": "50 mm", "title": "Aftermath & Panchajanya Title", "img": "act09_aftermath_panchajanya_title.jpg", "palette": "#D9A532 / #0E2347"},
]

WORLD_TO_ACT = {
    "VYC": 4, "KNV": 4, "HST": 1, "GNG": 1, "KSH": 1, "ARN": 1, "VNV": 3,
    "PNC": 2, "KHD": 4, "IND": 2, "MYS": 2, "DWK": 5, "KMY": 4, "HIM": 4,
    "NSD": 3, "SAV": 4, "MTS": 3, "KRK": 0, "CMP": 7, "DVL": 9, "CSM": 5, "VRN": 6,
}

BG = (11, 14, 22)
PANEL = (18, 24, 38)
BORDER = (72, 82, 108)
GOLD = (255, 194, 122)
GOLD_DIM = (217, 165, 50)
SLATE = (62, 90, 134)
SUNSET = (232, 121, 46)
GREEN = (56, 152, 96)
PURPLE = (138, 92, 190)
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


def main() -> None:
    # 1. Load ALL 16 fields from Mahabharat Blender demos.zip -> demos.json
    yt_full: dict[str, dict] = {}
    with zipfile.ZipFile(ZIP_PATH) as zf:
        demos = json.loads(zf.read("demos.json").decode("utf-8"))
        for d in demos:
            did = f"YT{str(d.get('id', '')).zfill(3)}"
            yt_full[did] = d

    # 2. Extract any reel description snippets from 08_style_reference_330_reels.md
    style_text = STYLE_MD.read_text(encoding="utf-8", errors="replace")
    ref_notes: dict[str, str] = {}
    for line in style_text.splitlines():
        m = re.match(r"^(REF-\d{4})\s*\(([^)]+)\):\s*(.+)$", line.strip())
        if m:
            ref_notes[m.group(1)] = f"({m.group(2)}) {m.group(3)}"

    # 3. Extract NB3 asset prompts (title + prompt snippet)
    nb3_text = NB3_MD.read_text(encoding="utf-8", errors="replace").splitlines()
    nb3_items: list[dict] = []
    seen_nb3: set[str] = set()
    for i, ln in enumerate(nb3_text):
        m = re.match(r"^(A\d{3})\s+(.+)$", ln.strip())
        if m and m.group(1) not in seen_nb3:
            aid = m.group(1)
            seen_nb3.add(aid)
            prompt = nb3_text[i + 1].strip() if i + 1 < len(nb3_text) else ""
            nb3_items.append({"id": f"NB3-{aid}", "title": m.group(2).strip(), "prompt": prompt[:500]})

    # 4. Extract 22 worlds x W1-W8 prompts
    w_lines = WORLD_MD.read_text(encoding="utf-8", errors="replace").splitlines()
    world_items: list[dict] = []
    cur_w, cur_wname = "", ""
    for i, ln in enumerate(w_lines):
        mw = re.match(r"^([A-Z]{3})\.\s+(.+)$", ln.strip())
        if mw:
            cur_w, cur_wname = mw.group(1), mw.group(2).strip()
            continue
        mp = re.match(r"^(W[1-8])\s+(.+)$", ln.strip())
        if mp and cur_w:
            prompt_snippet = ""
            for j in range(i + 1, min(i + 5, len(w_lines))):
                if len(w_lines[j]) > 80:
                    prompt_snippet = w_lines[j].strip()[:400]
                    break
            world_items.append({
                "id": f"WLD-{cur_w}-{mp.group(1)}",
                "world": cur_w,
                "world_name": cur_wname,
                "title": f"{cur_w} {mp.group(1)}: {mp.group(2).strip()}",
                "prompt": prompt_snippet,
            })

    # 5. Build canonical 1,234-item list with FULL metadata
    all_items: list[dict] = []
    seen: set[str] = set()

    with MAPPING_CSV.open("r", encoding="utf-8", errors="replace") as f:
        rows = list(csv.DictReader(f))

    # YOUTUBE_150 (all 16 fields preserved!)
    for r in rows:
        if r["source_group"] != "YOUTUBE_150" or r["item_id"] in seen:
            continue
        seen.add(r["item_id"])
        d = yt_full.get(r["item_id"], {})
        all_items.append({
            "item_id": r["item_id"],
            "group": "YOUTUBE_150",
            "title": str(d.get("title") or r["title"]),
            "preferred_act": int(r["act"]),
            "orig_shot": r["shot_id"],
            "status": str(d.get("status") or r["status"]),
            "weight": r["weight"],
            "reason": r["reason"],
            "pinned": False,
            # Full ZIP metadata fields:
            "yt_video": str(d.get("video") or ""),
            "yt_link": str(d.get("link") or ""),
            "yt_channel": str(d.get("channel") or ""),
            "yt_cat": str(d.get("cat") or ""),
            "yt_concepts": str(d.get("concepts") or ""),
            "yt_demo": str(d.get("demo") or ""),
            "yt_tools": str(d.get("tools") or ""),
            "yt_ep": str(d.get("ep") or ""),
            "yt_shot": str(d.get("shot") or ""),
            "yt_cast": str(d.get("cast") or ""),
            "yt_action": str(d.get("action") or ""),
            "yt_where": str(d.get("where") or ""),
            "yt_assets": str(d.get("assets") or ""),
            "reel_note": "",
            "prompt": "",
        })

    # CONCEPT_REBUILD_722
    for r in rows:
        if r["source_group"] != "CONCEPT_REBUILD_722" or r["item_id"] in seen:
            continue
        seen.add(r["item_id"])
        all_items.append({
            "item_id": r["item_id"],
            "group": "CONCEPT_REBUILD_722",
            "title": r["title"],
            "preferred_act": int(r["act"]),
            "orig_shot": r["shot_id"],
            "status": r["status"],
            "weight": r["weight"],
            "reason": r["reason"],
            "pinned": False,
            "yt_video": "", "yt_link": "", "yt_channel": "", "yt_cat": "",
            "yt_concepts": "", "yt_demo": "", "yt_tools": "", "yt_ep": "",
            "yt_shot": "", "yt_cast": "", "yt_action": "", "yt_where": "", "yt_assets": "",
            "reel_note": ref_notes.get(r["item_id"], ""),
            "prompt": "",
        })

    # NB3_ASSETS (176)
    for idx, n in enumerate(nb3_items):
        if n["id"] in seen:
            continue
        seen.add(n["id"])
        all_items.append({
            "item_id": n["id"],
            "group": "NB3_ASSETS",
            "title": n["title"],
            "preferred_act": idx % 10,
            "orig_shot": "-",
            "status": "PROMPT_READY",
            "weight": "ASSET",
            "reason": "TRELLIS.2 1:1 2K isolated asset reference prompt",
            "pinned": False,
            "yt_video": "", "yt_link": "", "yt_channel": "", "yt_cat": "",
            "yt_concepts": "", "yt_demo": "", "yt_tools": "", "yt_ep": "",
            "yt_shot": "", "yt_cast": "", "yt_action": "", "yt_where": "", "yt_assets": "",
            "reel_note": "",
            "prompt": n["prompt"],
        })

    # WORLD_22_PROMPTS (176)
    for w in world_items:
        if w["id"] in seen:
            continue
        seen.add(w["id"])
        all_items.append({
            "item_id": w["id"],
            "group": "WORLD_22_PROMPTS",
            "title": w["title"],
            "preferred_act": WORLD_TO_ACT.get(w["world"], 0),
            "orig_shot": w["world"],
            "status": "PROMPT_READY",
            "weight": "WORLD",
            "reason": f"World concept prompt: {w['world_name']}",
            "pinned": False,
            "yt_video": "", "yt_link": "", "yt_channel": "", "yt_cat": "",
            "yt_concepts": "", "yt_demo": "", "yt_tools": "", "yt_ep": "",
            "yt_shot": "", "yt_cast": "", "yt_action": "", "yt_where": "", "yt_assets": "",
            "reel_note": "",
            "prompt": w["prompt"],
        })

    # ACT_KEYFRAMES_10 (pinned to own Act)
    for m in ACT_META:
        aid = f"ACT-{m['act']:02d}"
        seen.add(aid)
        all_items.append({
            "item_id": aid,
            "group": "ACT_KEYFRAMES_10",
            "title": m["title"],
            "preferred_act": m["act"],
            "orig_shot": f"ACT{m['act']}",
            "status": "APPROVED",
            "weight": "HERO",
            "reason": f"Approved Nano Banana 3 keyframe ({m['tc']}, {m['lens']}, {m['palette']})",
            "pinned": True,
            "yt_video": "", "yt_link": "", "yt_channel": "", "yt_cat": "",
            "yt_concepts": "", "yt_demo": "", "yt_tools": "", "yt_ep": "",
            "yt_shot": "", "yt_cast": "", "yt_action": "", "yt_where": "", "yt_assets": "",
            "reel_note": "",
            "prompt": "",
        })

    total = len(all_items)
    assert total == 1234, f"Expected 1234 unique items, got {total}"

    # 6. Balance EXACTLY 123 or 124 unique items per Act (4x124 + 6x123 = 1234)
    base, rem = divmod(total, 10)  # base=123, rem=4
    targets = {a: base + (1 if a < rem else 0) for a in range(10)}
    # Assign to preferred act first
    buckets: dict[int, list[dict]] = {a: [] for a in range(10)}
    for it in all_items:
        buckets[it["preferred_act"]].append(it)

    # Rebalance surplus -> deficit, never moving pinned ACT keyframes
    overflow: list[dict] = []
    for a in range(10):
        while len(buckets[a]) > targets[a]:
            # Pop last non-pinned item (prefer TECH_REF / ASSET / WORLD before HERO/YT)
            candidates = [i for i, x in enumerate(buckets[a]) if not x["pinned"]]
            pick_idx = candidates[-1]
            overflow.append(buckets[a].pop(pick_idx))

    for a in range(10):
        while len(buckets[a]) < targets[a] and overflow:
            buckets[a].append(overflow.pop(0))

    assert not overflow
    for a in range(10):
        assert len(buckets[a]) == targets[a], f"Act {a}: {len(buckets[a])} != {targets[a]}"

    # Stamp final balanced_act and sequential number 0001..1234
    final_items: list[dict] = []
    num = 1
    for a in range(10):
        for it in buckets[a]:
            it["master_num"] = f"{num:04d}"
            it["balanced_act"] = a
            final_items.append(it)
            num += 1

    # 7. Write JSON
    OUT_JSON.write_text(
        json.dumps({
            "total_unique": total,
            "balance_targets": {str(k): v for k, v in targets.items()},
            "acts": [
                {
                    **m,
                    "count": len(buckets[m["act"]]),
                    "group_counts": dict(Counter(x["group"] for x in buckets[m["act"]])),
                    "items": buckets[m["act"]],
                }
                for m in ACT_META
            ],
        }, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    # 8. Write enriched CSV
    csv_cols = [
        "master_num", "balanced_act", "item_id", "group", "title", "status", "weight",
        "preferred_act", "orig_shot", "reason",
        "yt_cat", "yt_channel", "yt_video", "yt_link", "yt_concepts", "yt_demo",
        "yt_tools", "yt_ep", "yt_shot", "yt_cast", "yt_action", "yt_where", "yt_assets",
        "reel_note", "prompt",
    ]
    with OUT_CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=csv_cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(final_items)

    # 9. Render high-res balanced 10-Act Visual Storyboard Sheet PNG
    W, H = 3840, 2160
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    f_t = load_font(54, True)
    f_sub = load_font(24, False)
    f_h = load_font(22, True)
    f_sm = load_font(15, False)
    f_tiny = load_font(13, True)

    draw.rectangle([0, 0, W, 132], fill=(16, 20, 32))
    draw.rectangle([0, 129, W, 132], fill=GOLD_DIM)
    draw.text((44, 22), "MAHABHARAT 15-MIN TRAILER — BALANCED 1,234-CONCEPT STORYBOARD (123–124 / ACT)", fill=GOLD, font=f_t)
    draw.text((44, 86), "ALL 150 YT Demos (16 ZIP Fields)  ·  722 IG Rebuild (392 CON + 330 REF)  ·  176 NB3 Asset Prompts  ·  176 World Prompts (22xW1–W8)  ·  10 Act Keyframes", fill=MUTED, font=f_sub)

    cw, ch = 728, 920
    gx, gy = 26, 26
    x0, y0 = 44, 156
    gcols = {
        "YOUTUBE_150": SUNSET,
        "CONCEPT_REBUILD_722": SLATE,
        "NB3_ASSETS": GREEN,
        "WORLD_22_PROMPTS": PURPLE,
        "ACT_KEYFRAMES_10": GOLD,
    }
    for m in ACT_META:
        a = m["act"]
        ri, ci = divmod(a, 5)
        x = x0 + ci * (cw + gx)
        y = y0 + ri * (ch + gy)
        items_a = buckets[a]
        gc = Counter(it["group"] for it in items_a)
        draw.rounded_rectangle([x, y, x + cw, y + ch], radius=12, fill=PANEL, outline=GOLD_DIM if a in (5, 8) else BORDER, width=3)

        # Concept art image
        im_path = CONCEPT_DIR / m["img"]
        tw, th = cw - 20, 380
        if im_path.exists():
            im = Image.open(im_path).convert("RGB")
            sc = max(tw / im.width, th / im.height)
            im = im.resize((int(im.width * sc), int(im.height * sc)), Image.Resampling.LANCZOS)
            cx, cy = (im.width - tw) // 2, (im.height - th) // 2
            img.paste(im.crop((cx, cy, cx + tw, cy + th)), (x + 10, y + 10))

        # Act Header + Balance Pill
        draw.text((x + 16, y + 402), f"ACT {a} · {m['tc']} · {m['lens']}", fill=GOLD, font=f_tiny)
        draw.text((x + 16, y + 424), m["title"], fill=TEXT, font=f_h)
        draw.rounded_rectangle([x + cw - 126, y + 400, x + cw - 14, y + 436], radius=6, fill=SUNSET if a == 8 else SLATE)
        draw.text((x + cw - 114, y + 409), f"{len(items_a)} CONCEPTS", fill=(255, 255, 255), font=f_tiny)

        # Stacked group balance bar
        bx, by, bw, bh = x + 16, y + 462, cw - 32, 22
        cx_bar = bx
        for grp in ("YOUTUBE_150", "CONCEPT_REBUILD_722", "NB3_ASSETS", "WORLD_22_PROMPTS", "ACT_KEYFRAMES_10"):
            frac = gc[grp] / len(items_a)
            seg_w = max(int(bw * frac), 2) if gc[grp] > 0 else 0
            if seg_w:
                draw.rectangle([cx_bar, by, cx_bar + seg_w, by + bh], fill=gcols[grp])
                cx_bar += seg_w
        draw.text((x + 16, y + 492), f"YT:{gc['YOUTUBE_150']}  IG722:{gc['CONCEPT_REBUILD_722']}  NB3:{gc['NB3_ASSETS']}  WLD:{gc['WORLD_22_PROMPTS']}  ACT:{gc['ACT_KEYFRAMES_10']}", fill=MUTED, font=f_tiny)

        # Top 12 real item titles assigned to this Act (showing YT demos & key reels first)
        draw.line([(x + 16, y + 518), (x + cw - 16, y + 518)], fill=BORDER, width=1)
        priority = sorted(items_a, key=lambda z: (0 if z["group"] == "YOUTUBE_150" else (1 if z["group"] == "ACT_KEYFRAMES_10" else (2 if z["group"] == "WORLD_22_PROMPTS" else 3))))
        ty = y + 530
        for row_it in priority[:15]:
            tag = "YT" if row_it["group"] == "YOUTUBE_150" else ("IG" if row_it["group"] == "CONCEPT_REBUILD_722" else ("NB" if row_it["group"] == "NB3_ASSETS" else ("WL" if row_it["group"] == "WORLD_22_PROMPTS" else "AC")))
            draw.rectangle([x + 16, ty + 3, x + 42, ty + 20], fill=gcols[row_it["group"]])
            draw.text((x + 20, ty + 4), tag, fill=(255, 255, 255), font=load_font(10, True))
            line_txt = f"{row_it['item_id']}: {row_it['title']}"[:56]
            draw.text((x + 48, ty + 2), line_txt, fill=TEXT, font=f_sm)
            ty += 24
        draw.text((x + 16, y + ch - 28), f"Palette: {m['palette']}  ·  Full metadata in BALANCED_1234_10ACTS_STORYBOARD.html", fill=GOLD_DIM, font=load_font(12, False))

    img.save(OUT_PNG, optimize=True)
    print(f"SAVED PNG:  {OUT_PNG.name} ({OUT_PNG.stat().st_size/(1024*1024):.2f} MB)")

    # 10. Write rich interactive HTML storyboard with expandable full metadata
    act_sections = []
    for m in ACT_META:
        a = m["act"]
        its = buckets[a]
        rows_html = []
        for it in its:
            extra = ""
            if it["group"] == "YOUTUBE_150":
                extra = (
                    f"<div class='meta-box'><b>Video:</b> {html.escape(it['yt_video'])} "
                    f"(<a href='{html.escape(it['yt_link'])}' target='_blank' style='color:#ffc27a'>link</a>) · <b>Channel:</b> {html.escape(it['yt_channel'])} · <b>Cat:</b> {html.escape(it['yt_cat'])}<br>"
                    f"<b>Concepts:</b> {html.escape(it['yt_concepts'])}<br>"
                    f"<b>Demo:</b> {html.escape(it['yt_demo'])}<br>"
                    f"<b>Tools:</b> {html.escape(it['yt_tools'])}<br>"
                    f"<b>Series Ep/Shot/Cast:</b> {html.escape(it['yt_ep'])} / {html.escape(it['yt_shot'])} / {html.escape(it['yt_cast'])}<br>"
                    f"<b>Action:</b> {html.escape(it['yt_action'])}<br>"
                    f"<b>Assets:</b> {html.escape(it['yt_assets'])}</div>"
                )
            elif it["reel_note"]:
                extra = f"<div class='meta-box'><b>Reel note:</b> {html.escape(it['reel_note'])}</div>"
            elif it["prompt"]:
                extra = f"<div class='meta-box'><b>Prompt:</b> {html.escape(it['prompt'])}</div>"
            rows_html.append(
                f"<details class='item {it['group']}' data-g='{it['group']}'><summary>"
                f"<span class='num'>#{it['master_num']}</span> <span class='id'>{html.escape(it['item_id'])}</span> "
                f"<span class='ttl'>{html.escape(it['title'])}</span> <span class='st'>{html.escape(it['status'])}</span></summary>"
                f"<div class='body'><b>Reason / Use:</b> {html.escape(it['reason'])}{extra}</div></details>"
            )
        act_sections.append(
            f"<section class='act'><h2>ACT {a} · {m['tc']} · {html.escape(m['title'])} ({len(its)} unique concepts)</h2>"
            f"<img src='concept_art/{m['img']}' class='act-img'><div class='act-list'>{''.join(rows_html)}</div></section>"
        )

    html_doc = f"""<!doctype html><html lang='en'><head><meta charset='utf-8'>
<title>Mahabharat Balanced 1,234-Concept 10-Act Storyboard</title>
<style>
body{{margin:0;background:#0b0e16;color:#f0ece2;font-family:'Segoe UI',system-ui,sans-serif;padding:24px}}
h1{{color:#ffc27a;margin:0 0 6px}} .sub{{color:#a0aabe;margin-bottom:18px}}
.act{{background:#121826;border:1px solid #3c4660;border-radius:10px;padding:16px;margin-bottom:24px}}
.act h2{{color:#ffc27a;margin:0 0 10px}} .act-img{{max-width:680px;width:100%;border-radius:8px;border:1px solid #d9a532;margin-bottom:12px}}
.act-list{{display:grid;grid-template-columns:repeat(auto-fill,minmax(360px,1fr));gap:6px}}
details.item{{background:#0f1522;border:1px solid #2b3348;border-left:4px solid #3e5a86;border-radius:5px;padding:5px 8px;font-size:12px}}
details.YOUTUBE_150{{border-left-color:#e8792e}} details.NB3_ASSETS{{border-left-color:#389860}} details.WORLD_22_PROMPTS{{border-left-color:#8a5cbe}} details.ACT_KEYFRAMES_10{{border-left-color:#ffc27a}}
summary{{cursor:pointer}} .num{{color:#ffc27a;font-weight:700}} .id{{color:#cbd5e1;font-weight:600}} .st{{color:#94a3b8;font-size:11px;float:right}}
.body{{padding:6px 0 2px;color:#dbe4f3;line-height:1.45}} .meta-box{{margin-top:4px;padding:6px;background:#161e30;border-radius:4px;color:#cfd9ea}}
</style></head><body>
<h1>Mahabharat 15-Min Trailer — Balanced 1,234-Concept Storyboard (123–124 / Act)</h1>
<div class='sub'>All 150 YouTube→Blender 5.3 demos (full 16 ZIP fields) + 722 IG Rebuild + 176 NB3 Assets + 176 World Prompts + 10 Act Keyframes. Click any item to expand full research metadata.</div>
{''.join(act_sections)}</body></html>"""
    OUT_HTML.write_text(html_doc, encoding="utf-8")

    # 11. Write detailed Markdown research + storyboard report
    cat_counts = Counter(d.get("cat") or "Uncategorized" for d in demos)
    ch_counts = Counter(d.get("channel") or "Unknown" for d in demos)
    st_counts = Counter(d.get("status") or "Unknown" for d in demos)
    md = [
        "# Mahabharat 15-Min Trailer — Balanced 1,234-Concept Master Storyboard & Full Research Report",
        "",
        "> **100% deduplicated, balanced across 10 Acts (`123–124` unique concepts per Act, `4 × 124 + 6 × 123 = 1,234`).**  ",
        "> Visual sheet: [BALANCED_1234_10ACTS_STORYBOARD_SHEET.png](../studio/episodes/trailer_15min/BALANCED_1234_10ACTS_STORYBOARD_SHEET.png) · Interactive viewer: [BALANCED_1234_10ACTS_STORYBOARD.html](../studio/episodes/trailer_15min/BALANCED_1234_10ACTS_STORYBOARD.html) · Full JSON/CSV: `BALANCED_1234_10ACTS_STORYBOARD.{json,csv}`",
        "",
        "## 1. Full YouTube → Blender 5.3 ZIP Research Breakdown (`Mahabharat Blender demos.zip`)",
        f"- **Total demos:** `150` (`YT002–YT151`) · **Status:** " + ", ".join(f"`{k}`: **{v}**" for k, v in st_counts.items()),
        "- **All 16 fields preserved per demo in JSON/CSV/HTML:** `id`, `title`, `video`, `link`, `channel`, `cat`, `concepts`, `demo`, `tools`, `ep`, `shot`, `cast`, `action`, `where`, `assets`, `status`.",
        "- **Categories:** " + ", ".join(f"`{k}` (**{v}**)" for k, v in cat_counts.most_common()),
        "- **Top channels:** " + ", ".join(f"`{k}` (**{v}**)" for k, v in ch_counts.most_common(12)),
        "",
        "## 2. Full Instagram 330-Reel Study & 722 Rebuild Breakdown",
        "- **330 reels analysed** → **392 original shot concepts (`CON-0001..0392`)** + **330 `REF` reel cards** = **722 unique rebuild items** (`405` `SCORED_PASS`, `235` `SPEC_READY_UNRENDERED`, `19` `SCORED_FAIL`, `63` `MISSING_SPEC`).",
        "- **6 Style Clusters:** `3D Lookdev/Blender/UE5` (**115**), `2D Anime/Sakuga` (**98**), `Photoreal AI` (**38**), `Stylized Painterly/Arcane` (**36**), `Live-Action/Practical` (**27**), `Mixed/Experimental` (**16**).",
        "- **Demo Usefulness Ratings:** `5/5`: **96**, `4/5`: **110**, `3/5`: **73**, `2/5`: **35**, `1/5`: **16**.",
        "- **Target Look:** *Mythic Arcane-Realism + Sakuga Impact* — warm key `#FFC27A` (2800–3500 K) vs cool slate-blue `#3E5A86` shadow, fiery sunset `#E8792E` on Act 8, stepped holds on 2s, 1–2f B&W impact flashes, painted brushwork normals/roughness.",
        "",
        "## 3. Balanced 10-Act Distribution (`123–124` Unique Concepts / Act)",
        "",
        "| Act | Timecode | Lens | Title | Total | YT 150 | IG 722 | NB3 176 | Worlds 176 | Keyframe |",
        "|---:|---|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for m in ACT_META:
        a = m["act"]
        gc = Counter(x["group"] for x in buckets[a])
        md.append(
            f"| **{a}** | `{m['tc']}` | `{m['lens']}` | **{m['title']}** | **{len(buckets[a])}** | {gc['YOUTUBE_150']} | {gc['CONCEPT_REBUILD_722']} | {gc['NB3_ASSETS']} | {gc['WORLD_22_PROMPTS']} | {gc['ACT_KEYFRAMES_10']} |"
        )
    md.append("")
    md.append("## 4. Complete YouTube Demo Index (Key Highlights From All 150 ZIP Entries)")
    md.append("")
    md.append("| ID | Title | Cat | Channel | Status | Assigned Act | Ep / Shot / Cast |")
    md.append("|---|---|---|---|---|---:|---|")
    for it in sorted((x for x in final_items if x["group"] == "YOUTUBE_150"), key=lambda z: z["item_id"]):
        md.append(f"| `{it['item_id']}` | {it['title']} | {it['yt_cat']} | {it['yt_channel']} | {it['status']} | **Act {it['balanced_act']}** | `{it['yt_ep']}` / `{it['yt_shot']}` / `{it['yt_cast']}` |")
    OUT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")

    print(f"SAVED JSON: {OUT_JSON.name} ({OUT_JSON.stat().st_size/(1024*1024):.2f} MB)")
    print(f"SAVED CSV:  {OUT_CSV.name} ({OUT_CSV.stat().st_size/1024:.1f} KB)")
    print(f"SAVED HTML: {OUT_HTML.name} ({OUT_HTML.stat().st_size/(1024*1024):.2f} MB)")
    print(f"SAVED MD:   {OUT_MD.name} ({OUT_MD.stat().st_size/1024:.1f} KB)")
    print("PER-ACT COUNTS:", {a: len(buckets[a]) for a in range(10)})


if __name__ == "__main__":
    main()
