"""Build the upgraded Mahabharat 15:00 Master Trailer v4 in TRUE 4K (3840x2160, 24 fps)
PLUS an interactive visual storyboard HTML showing BOTH Concept Art v2 AND
native 3840x2160 Colab L4 Cycles OptiX renders side-by-side for all 10 Acts.

Uses:
  - 10/10 native 3840x2160 Colab L4 Cycles v2 renders (renders_10acts_4k/)
  - 10/10 Nano Banana 3 Concept Art v2 keyframes (concept_art_v2/, Lanczos 4K + mild unsharp)
  - 29 existing 4K hero/prop renders (renders_4k/ + renders_4k_batch3/)
  - 10 REF-0300 style gold-serif Act Title Cards (native 3840x2160)
  - Balanced 1,234-concept metadata (BALANCED_1234_10ACTS_STORYBOARD.json)
  - Score bed: studio/episodes/trailer_3min/music.wav (looped/faded to 900s)
"""
from __future__ import annotations

import html
import json
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO = Path(__file__).resolve().parents[2]
TDIR = REPO / "studio" / "episodes" / "trailer_15min"
SB_JSON = TDIR / "BALANCED_1234_10ACTS_STORYBOARD.json"
CA_V2 = TDIR / "concept_art_v2"
CA_V1 = TDIR / "concept_art"
R_10 = TDIR / "renders_10acts_4k"
R_4K = TDIR / "renders_4k"
R_B3 = TDIR / "renders_4k_batch3"
MUSIC = REPO / "studio" / "episodes" / "trailer_3min" / "music.wav"

OUT_MP4 = TDIR / "mahabharat_15min_master_trailer_v4_4k.mp4"
OUT_HTML = TDIR / "mahabharat_15min_storyboard_with_images.html"
TMP_DIR = TDIR / "_v4_4k_build"
TMP_DIR.mkdir(parents=True, exist_ok=True)

W, H, FPS = 3840, 2160, 24

ACT_DEFS = [
    (0, 75, "Cold Open: Chariots at Dawn", "act00_v2_cold_open_chariots.jpg", "act00_cold_open_chariots_4k.png",
     [R_4K / "02_karna_ratha_4k.png", R_4K / "03_arjuna_ratha_4k.png", R_4K / "10_epic_showdown_4k.png"]),
    (1, 90, "Hastinapur & Oath of Bhishma", "act01_v2_hastinapur_oath.jpg", "act01_hastinapur_oath_bhishma_4k.png",
     [R_B3 / "11_bhishma_4k.png", R_B3 / "19_kunti_4k.png", R_B3 / "20_dhritarashtra_4k.png", R_B3 / "21_gandhari_4k.png"]),
    (2, 90, "Maya Sabha Hall of Illusions", "act02_v2_maya_sabha.jpg", "act02_maya_sabha_indraprastha_4k.png",
     [R_B3 / "15_yudhishthira_4k.png", R_B3 / "13_draupadi_4k.png", R_B3 / "18_nakula_4k.png", R_4K / "04_sahadeva_4k.png"]),
    (3, 90, "The Game of Dice (Chiaroscuro)", "act03_v2_dice_hall.jpg", "act03_dice_hall_chiaroscuro_4k.png",
     [R_B3 / "16_shakuni_4k.png", R_B3 / "12_duryodhana_4k.png", R_B3 / "24_duhshasana_4k.png"]),
    (4, 90, "Exile Forest & Hermitage", "act04_v2_exile_forest.jpg", "act04_exile_forest_hermitage_4k.png",
     [R_B3 / "26_hermitage_4k.png", R_4K / "09_gandiva_4k.png", R_B3 / "17_drona_4k.png"]),
    (5, 90, "Vishvarupa Cosmic Revelation", "act05_v2_vishvarupa.jpg", "act05_vishvarupa_cosmic_form_4k.png",
     [R_4K / "01_krishna_crown_4k.png", R_B3 / "25_subhadra_4k.png"]),
    (6, 90, "The Bhagavad Gita Dialogue", "act06_v2_bhagavad_gita.jpg", "act06_bhagavad_gita_chariot_4k.png",
     [R_4K / "06_arjuna_styleB_nomustache_4k.png", R_4K / "01_krishna_crown_4k.png", R_4K / "03_arjuna_ratha_4k.png"]),
    (7, 90, "War Unleashed & Night Battle", "act07_v2_night_battle.jpg", "act07_war_unleashed_night_battle_4k.png",
     [R_B3 / "14_bhima_4k.png", R_4K / "08_bhima_gada_4k.png", R_B3 / "22_ashvatthama_4k.png", R_B3 / "23_abhimanyu_4k.png"]),
    (8, 120, "Arjuna vs Karna Sunset Climax", "act08_v1fallback_arjuna_vs_karna.jpg", "act08_arjuna_vs_karna_sunset_4k.png",
     [R_4K / "06_arjuna_styleB_nomustache_4k.png", R_4K / "07_karna_styleB_nomustache_4k.png", R_4K / "10_epic_showdown_4k.png", R_B3 / "27_epic_showdown_v2_4k.png"]),
    (9, 75, "Aftermath & Panchajanya Title", "act09_v2_aftermath_title.jpg", "act09_aftermath_panchajanya_title_4k.png",
     []),
]


def load_font(size: int, bold: bool = False):
    candidates = [
        r"C:\Windows\Fonts\georgiab.ttf" if bold else r"C:\Windows\Fonts\georgia.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
    ]
    for c in candidates:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def prep_4k_frame(src: Path, dst: Path, label: str = "") -> None:
    im = Image.open(src).convert("RGB")
    if im.size != (W, H):
        sc = max(W / im.width, H / im.height)
        im = im.resize((int(round(im.width * sc)), int(round(im.height * sc))), Image.Resampling.LANCZOS)
        cx, cy = (im.width - W) // 2, (im.height - H) // 2
        im = im.crop((cx, cy, cx + W, cy + H))
        im = im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=65, threshold=2))
    if label:
        draw = ImageDraw.Draw(im)
        f = load_font(34, True)
        draw.rectangle([0, H - 84, W, H], fill=(10, 12, 20))
        draw.text((54, H - 62), label, fill=(255, 194, 122), font=f)
    im.save(dst, format="PNG")


def make_title_card(act: int, title: str, concept_count: int, dst: Path, is_finale: bool = False) -> None:
    im = Image.new("RGB", (W, H), (8, 10, 16))
    draw = ImageDraw.Draw(im)
    # Subtle warm gold frame lines (REF-0300 inspired)
    draw.rectangle([140, 120, W - 140, H - 120], outline=(160, 118, 42), width=3)
    draw.rectangle([156, 136, W - 156, H - 136], outline=(90, 68, 28), width=1)
    if is_finale:
        f_big = load_font(156, True)
        f_sub = load_font(48, False)
        draw.text((W // 2, H // 2 - 90), "MAHABHARATA", fill=(255, 202, 118), font=f_big, anchor="mm")
        draw.text((W // 2, H // 2 + 55), "THE 15-MINUTE MASTER TRAILER · 4K EDITION", fill=(210, 198, 175), font=f_sub, anchor="mm")
        draw.text((W // 2, H // 2 + 130), "1,234 Concepts · 10 Acts · Blender 5.3 Cycles OPTIX", fill=(160, 170, 190), font=load_font(32, False), anchor="mm")
    else:
        f_kicker = load_font(42, True)
        f_title = load_font(104, True)
        f_meta = load_font(34, False)
        draw.text((W // 2, H // 2 - 120), f"ACT {act}", fill=(232, 121, 46), font=f_kicker, anchor="mm")
        draw.text((W // 2, H // 2), title.upper(), fill=(255, 194, 122), font=f_title, anchor="mm")
        draw.text((W // 2, H // 2 + 118), f"{concept_count} Unique Mapped Concepts · Native 4K 3840×2160", fill=(170, 180, 200), font=f_meta, anchor="mm")
    im.save(dst, format="PNG")


def encode_still_clip(png_path: Path, dur_s: float, out_mp4: Path, fade_in: float = 0.6, fade_out: float = 0.6) -> None:
    vf = (
        f"scale={W}:{H},format=yuv420p,"
        f"fade=t=in:st=0:d={fade_in:.2f},fade=t=out:st={max(dur_s - fade_out, 0.1):.2f}:d={fade_out:.2f}"
    )
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-loop", "1", "-framerate", str(FPS), "-i", str(png_path),
        "-t", f"{dur_s:.3f}",
        "-vf", vf,
        "-c:v", "libx264", "-preset", "superfast", "-crf", "20",
        "-pix_fmt", "yuv420p", "-r", str(FPS), "-an",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True)


def write_visual_storyboard_html(sb_data: dict) -> None:
    sections = []
    acts_by_num = {a["act"]: a for a in sb_data.get("acts", [])}
    for act, dur, title, ca_name, r_name, extras in ACT_DEFS:
        a = acts_by_num.get(act, {})
        items = a.get("items", [])
        extra_imgs = [
            f"<figure><img src='{p.relative_to(TDIR).as_posix()}'><figcaption>{html.escape(p.name)}</figcaption></figure>"
            for p in extras if p.exists()
        ]
        sample_rows = "".join(
            f"<li><b>#{html.escape(it['master_num'])} {html.escape(it['item_id'])}</b> — {html.escape(it['title'])} <span>({html.escape(it['group'])})</span></li>"
            for it in items[:24]
        )
        sections.append(f"""
<section class="act">
  <h2>ACT {act}: {html.escape(title)} <span>({dur}s · {len(items)} concepts)</span></h2>
  <div class="pair">
    <figure><img src="concept_art_v2/{html.escape(ca_name)}"><figcaption>Concept Art v2 — Nano Banana 3 (1344×756 upscaled in 4K trailer)</figcaption></figure>
    <figure><img src="renders_10acts_4k/{html.escape(r_name)}"><figcaption>Native 4K 3D Render — Blender 5.3 Cycles OPTIX (3840×2160 @ 96 spp)</figcaption></figure>
  </div>
  <div class="extras">{''.join(extra_imgs)}</div>
  <details><summary>Show top mapped concepts ({len(items)} total in Act {act})</summary><ul>{sample_rows}</ul></details>
</section>""")
    doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>Mahabharat 15-Min Visual Storyboard (Concept Art + Native 4K Cycles)</title>
<style>
body{{margin:0;background:#0b0e16;color:#f0ece2;font-family:'Segoe UI',system-ui,sans-serif;padding:24px}}
h1{{color:#ffc27a;margin:0 0 6px}} .sub{{color:#a0aabe;margin-bottom:20px}}
.act{{background:#121826;border:1px solid #3c4660;border-radius:10px;padding:16px;margin-bottom:22px}}
.act h2{{color:#ffc27a;margin:0 0 12px}} .act h2 span{{color:#9fb0cc;font-weight:400;font-size:15px}}
.pair{{display:grid;grid-template-columns:1fr 1fr;gap:14px}}
.extras{{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:10px;margin-top:12px}}
figure{{margin:0;background:#0c111d;border:1px solid #2b3348;border-radius:8px;overflow:hidden}}
img{{width:100%;display:block}}
figcaption{{padding:6px 10px;font-size:12px;color:#cbd5e1}}
details{{margin-top:10px;background:#0c111d;padding:8px 12px;border-radius:6px;border:1px solid #2b3348}}
summary{{cursor:pointer;color:#ffc27a;font-weight:600}}
ul{{columns:2;font-size:12px;line-height:1.6}} li span{{color:#94a3b8}}
</style></head><body>
<h1>Mahabharat 15:00 Master Trailer — Visual Storyboard (Concept Art + Native 4K Cycles)</h1>
<div class="sub">Side-by-side Nano Banana 3 Concept Art v2 + Blender 5.3 Cycles OPTIX 4K (3840×2160) + 1,234 balanced concepts (123–124 / Act).</div>
{''.join(sections)}</body></html>"""
    OUT_HTML.write_text(doc, encoding="utf-8")
    print(f"WROTE VISUAL STORYBOARD: {OUT_HTML} ({OUT_HTML.stat().st_size/1024:.1f} KB)")


def main() -> None:
    sb_data = json.loads(SB_JSON.read_text(encoding="utf-8"))
    write_visual_storyboard_html(sb_data)

    acts_by_num = {a["act"]: a for a in sb_data.get("acts", [])}
    clip_paths: list[Path] = []
    seg_idx = 0

    for act, dur, title, ca_name, r_name, extras in ACT_DEFS:
        n_concepts = len(acts_by_num.get(act, {}).get("items", []))
        shots: list[tuple[Path, str]] = []

        # Title card (5s)
        tc_png = TMP_DIR / f"seg_{seg_idx:03d}_title.png"
        make_title_card(act, title, n_concepts, tc_png, is_finale=False)
        shots.append((tc_png, "__CARD__"))

        # Concept art v2 (fallback v1)
        ca_src = CA_V2 / ca_name
        if not ca_src.exists():
            ca_src = CA_V1 / ca_name
        if ca_src.exists():
            shots.append((ca_src, f"ACT {act} · {title}  |  Concept Art (Nano Banana 3)"))

        # Native 4K Colab L4 Cycles OptiX render
        r_src = R_10 / r_name
        if r_src.exists():
            shots.append((r_src, f"ACT {act} · {title}  |  Native 4K Cycles OPTIX (3840×2160)"))

        # Existing 4K hero/prop stills
        for ex in extras:
            if ex.exists():
                shots.append((ex, f"ACT {act} · {title}  |  4K Hero Asset Render"))

        # Allocate exact act duration (5s title card, rest split evenly across visuals)
        title_dur = 5.0
        finale_dur = 8.0 if act == 9 else 0.0
        rem_dur = dur - title_dur - finale_dur
        n_vis = max(len(shots) - 1, 1)
        vis_dur = rem_dur / n_vis

        for i, (src, lbl) in enumerate(shots):
            d = title_dur if i == 0 else vis_dur
            png_ready = src if lbl == "__CARD__" else (TMP_DIR / f"seg_{seg_idx:03d}.png")
            if lbl != "__CARD__":
                prep_4k_frame(src, png_ready, lbl)
            out_seg = TMP_DIR / f"seg_{seg_idx:03d}.mp4"
            encode_still_clip(png_ready, d, out_seg)
            clip_paths.append(out_seg)
            print(f"  Act {act} seg {seg_idx:02d} ({d:5.1f}s) -> {src.name}")
            seg_idx += 1

        if act == 9:
            fin_png = TMP_DIR / f"seg_{seg_idx:03d}_finale.png"
            make_title_card(act, title, n_concepts, fin_png, is_finale=True)
            out_fin = TMP_DIR / f"seg_{seg_idx:03d}.mp4"
            encode_still_clip(fin_png, finale_dur, out_fin, fade_in=1.0, fade_out=1.5)
            clip_paths.append(out_fin)
            print(f"  Act 9 FINALE ({finale_dur:5.1f}s)")
            seg_idx += 1

    # Write concat list
    concat_txt = TMP_DIR / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in clip_paths) + "\n", encoding="utf-8")

    # Concat video + looped music.wav bed -> final 4K 15:00 master MP4
    print(f"\nMuxing {len(clip_paths)} 4K segments + music bed -> {OUT_MP4.name} ...")
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-stream_loop", "-1", "-i", str(MUSIC),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-af", "afade=t=in:st=0:d=2.5,afade=t=out:st=894:d=6",
        "-t", "900",
        "-movflags", "+faststart",
        str(OUT_MP4),
    ]
    subprocess.run(cmd, check=True)
    size_mb = OUT_MP4.stat().st_size / (1024 * 1024)
    print(f"DONE! {OUT_MP4} ({size_mb:.2f} MB, 3840x2160 @ {FPS}fps, 900s = 15:00)")


if __name__ == "__main__":
    main()
