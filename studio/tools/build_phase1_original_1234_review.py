"""Phase 1 (Fresh Original Rebuild) — Complete 1,234-Concept Master Review Book
& Interactive Approval Console showing EXACTLY which YouTube video, channel,
link, concepts, tools, cast, assets, Instagram reel (CON/REF), NB3 prompt,
and World W1-W8 prompt drives EVERY single one of the 1,234 unique concepts.

Nothing is generated as concept art until sai reviews & approves here.

Outputs:
  - studio/episodes/trailer_15min/PHASE1_1234_APPROVAL_CONSOLE.html
  - docs/PHASE1_1234_MASTER_REVIEW_BOOK.md
"""
from __future__ import annotations

import csv
import html
import json
import re
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
TDIR = REPO / "studio" / "episodes" / "trailer_15min"
SB_JSON = TDIR / "BALANCED_1234_10ACTS_STORYBOARD.json"
LIB_DIR = REPO / "studio" / "refs" / "library"
ZIP_PATH = Path(r"C:\Users\dharm\Downloads\Mahabharat Blender demos.zip")

OUT_HTML = TDIR / "PHASE1_1234_APPROVAL_CONSOLE.html"
OUT_MD = REPO / "docs" / "PHASE1_1234_MASTER_REVIEW_BOOK.md"


def load_csv_by_id(filename: str, id_col: str) -> dict[str, dict[str, str]]:
    p = LIB_DIR / filename
    out: dict[str, dict[str, str]] = {}
    if not p.exists():
        return out
    with p.open("r", encoding="utf-8-sig", errors="replace") as f:
        for row in csv.DictReader(f):
            key = (row.get(id_col) or "").strip()
            if key:
                out[key] = {k.strip(): (v or "").strip() for k, v in row.items()}
    return out


def load_real_reel_library() -> tuple[dict, dict, dict, dict, dict]:
    refs = load_csv_by_id("01_references.csv", "reference_id")
    cards = load_csv_by_id("02_analysis_cards.csv", "reference_id")
    cons = load_csv_by_id("03_concepts.csv", "concept_id")
    deep = load_csv_by_id("07_deep_style_matrix.csv", "reference_id")
    # Reverse index: REF-xxxx -> list of CON-xxxx IDs derived from that reel
    ref_to_cons: dict[str, list[str]] = defaultdict(list)
    for cid, c in cons.items():
        for rid in re.findall(r"REF-\d{4}", c.get("source_reference_ids", "")):
            ref_to_cons[rid].append(cid)
    return refs, cards, cons, deep, ref_to_cons


def main() -> None:
    sb = json.loads(SB_JSON.read_text(encoding="utf-8"))
    refs, cards, cons, deep, ref_to_cons = load_real_reel_library()

    yt_zip: dict[str, dict] = {}
    if ZIP_PATH.exists():
        with zipfile.ZipFile(ZIP_PATH) as zf:
            for d in json.loads(zf.read("demos.json").decode("utf-8")):
                yt_zip[f"YT{str(d.get('id', '')).zfill(3)}"] = d

    all_items: list[dict] = []
    for act_obj in sb["acts"]:
        for it in act_obj["items"]:
            it = dict(it)
            it["act_title"] = act_obj["title"]
            it["act_tc"] = act_obj["tc"]
            it["act_lens"] = act_obj["lens"]
            it["act_palette"] = act_obj["palette"]
            iid = it["item_id"]
            if iid in yt_zip:
                z = yt_zip[iid]
                for k in ("video", "link", "channel", "cat", "concepts", "demo", "tools", "ep", "shot", "cast", "action", "where", "assets", "status"):
                    it[f"yt_{k}"] = str(z.get(k) or "")
            # Attach real Instagram CON / REF database records
            if iid.startswith("CON-") and iid in cons:
                it["con_obj"] = cons[iid]
                it["ref_ids"] = re.findall(r"REF-\d{4}", cons[iid].get("source_reference_ids", ""))
            elif iid.startswith("REF-"):
                it["con_obj"] = None
                it["ref_ids"] = [iid]
            else:
                it["con_obj"] = None
                it["ref_ids"] = []
            all_items.append(it)

    all_items.sort(key=lambda x: int(x["master_num"]))
    assert len(all_items) == 1234, f"Expected 1234, got {len(all_items)}"

    g_counts = Counter(x["group"] for x in all_items)
    act_counts = Counter(x["balanced_act"] for x in all_items)

    # ---------- 1. Interactive HTML Approval Console ----------
    rows_html = []
    for it in all_items:
        g = it["group"]
        aid = html.escape(it["item_id"])
        num = it["master_num"]
        act = it["balanced_act"]
        title = html.escape(it["title"])
        st = html.escape(it.get("yt_status") or it["status"])

        if g == "YOUTUBE_150":
            link = it.get("yt_link", "")
            link_tag = f"<a href='{html.escape(link)}' target='_blank'>{html.escape(it.get('yt_video') or link)}</a>" if link else html.escape(it.get("yt_video", ""))
            detail = (
                f"<div><b>Video:</b> {link_tag} · <b>Channel:</b> {html.escape(it.get('yt_channel',''))} · <b>Cat:</b> {html.escape(it.get('yt_cat',''))}</div>"
                f"<div><b>Key Concepts:</b> {html.escape(it.get('yt_concepts',''))}</div>"
                f"<div><b>Demo:</b> {html.escape(it.get('yt_demo',''))}</div>"
                f"<div><b>Tools:</b> {html.escape(it.get('yt_tools',''))}</div>"
                f"<div><b>Series Slot:</b> Ep <code>{html.escape(it.get('yt_ep',''))}</code> · Shot <code>{html.escape(it.get('yt_shot',''))}</code> · Cast <code>{html.escape(it.get('yt_cast',''))}</code></div>"
                f"<div><b>Action:</b> {html.escape(it.get('yt_action',''))}</div>"
                f"<div><b>Assets:</b> {html.escape(it.get('yt_assets',''))}</div>"
            )
            src_col = f"YT · {html.escape(it.get('yt_channel','—'))}"
        elif g == "CONCEPT_REBUILD_722":
            con = it.get("con_obj")
            rids = it.get("ref_ids", [])
            # Build clickable Instagram reel links + creator + rating
            reel_links = []
            analysis_blocks = []
            best_rating = ""
            for rid in rids:
                r_obj = refs.get(rid, {})
                d_obj = deep.get(rid, {})
                c_obj = cards.get(rid, {})
                url = d_obj.get("instagram_url") or r_obj.get("instagram_url") or ""
                creator = r_obj.get("creator_username") or ""
                rating = d_obj.get("demo_usefulness_1_to_5") or r_obj.get("score") or ""
                if rating and not best_rating:
                    best_rating = f"{rating}/5"
                if url:
                    reel_links.append(f"<a href='{html.escape(url)}' target='_blank'>{rid} (@{html.escape(creator or 'reel')})</a>")
                else:
                    reel_links.append(f"{rid}")
                if d_obj or c_obj:
                    derived = ref_to_cons.get(rid, [])
                    derived_html = ", ".join(f"<code>{cid}</code>" for cid in derived[:12]) if derived else "—"
                    analysis_blocks.append(
                        f"<div style='margin-top:6px;padding:6px 8px;background:#101a2e;border-radius:4px'>"
                        f"<b>Source Reel {rid}</b> · <b>Style:</b> {html.escape(d_obj.get('art_style_cluster',''))} / {html.escape(d_obj.get('animation_cluster',''))} · <b>Usefulness:</b> {html.escape(rating or '—')}/5<br>"
                        f"<b>Concepts Derived From This Reel:</b> {derived_html}<br>"
                        f"<b>Visible Action:</b> {html.escape((c_obj.get('visible_action') or r_obj.get('subject') or '')[:260])}<br>"
                        f"<b>Camera / Angle / Move:</b> {html.escape(d_obj.get('shot_scale') or c_obj.get('shot_scale',''))} · {html.escape(d_obj.get('camera_angle') or c_obj.get('camera_angle',''))} · {html.escape(d_obj.get('camera_movement') or c_obj.get('camera_movement',''))}<br>"
                        f"<b>Lighting & Palette:</b> {html.escape(d_obj.get('lighting') or c_obj.get('lighting',''))} | {html.escape(d_obj.get('palette') or c_obj.get('palette',''))}<br>"
                        f"<b>VFX / Atmosphere:</b> {html.escape(d_obj.get('vfx_elements',''))} | {html.escape(d_obj.get('atmosphere') or c_obj.get('atmosphere',''))}<br>"
                        f"<b>Blender Tasks:</b> {html.escape(d_obj.get('blender_tasks') or c_obj.get('blender_tasks',''))}<br>"
                        f"<b>Unreal Tasks:</b> {html.escape(d_obj.get('unreal_tasks') or c_obj.get('unreal_tasks',''))}</div>"
                    )
            con_block = ""
            if con:
                con_block = (
                    f"<div><b>Original Shot Concept:</b> {html.escape(con.get('concept_title',''))} (<code>{html.escape(con.get('episode',''))}</code> / <code>{html.escape(con.get('scene',''))}</code>)</div>"
                    f"<div><b>Description:</b> {html.escape(con.get('original_shot_description',''))}</div>"
                    f"<div><b>Story Purpose:</b> {html.escape(con.get('story_purpose',''))}</div>"
                    f"<div><b>Camera Plan:</b> {html.escape(con.get('camera_plan',''))} · <b>Anim:</b> {html.escape(con.get('animation_requirements',''))}</div>"
                    f"<div><b>Lighting / VFX:</b> {html.escape(con.get('lighting_plan',''))} · {html.escape(con.get('vfx_requirements',''))}</div>"
                    f"<div><b>Required Assets:</b> {html.escape(con.get('required_assets',''))}</div>"
                )
            detail = (
                f"<div><b>Instagram Reel Link(s):</b> {' · '.join(reel_links) if reel_links else '—'}</div>"
                f"<div><b>Trailer Mapping:</b> Act {act} ({html.escape(it['act_title'])}) · Orig Shot <code>{html.escape(it.get('orig_shot',''))}</code> · Weight: <code>{html.escape(it.get('weight',''))}</code></div>"
                f"{con_block}"
                + "".join(analysis_blocks)
            )
            src_col = f"IG · {best_rating or it['status']}"
        elif g == "NB3_ASSETS":
            detail = (
                f"<div><b>Nano Banana 3 Isolated 3D Asset Prompt (1:1, 2K, TRELLIS.2)</b></div>"
                f"<div class='prompt'>{html.escape(it.get('prompt',''))}</div>"
                f"<div><b>Assigned Trailer Act:</b> Act {act} ({html.escape(it['act_title'])})</div>"
            )
            src_col = "NB3 Asset Prompt"
        elif g == "WORLD_22_PROMPTS":
            detail = (
                f"<div><b>World Environment Prompt (W1–W8)</b> · {html.escape(it.get('reason',''))}</div>"
                f"<div class='prompt'>{html.escape(it.get('prompt',''))}</div>"
                f"<div><b>Assigned Trailer Act:</b> Act {act} ({html.escape(it['act_title'])})</div>"
            )
            src_col = f"World · {html.escape(it.get('orig_shot',''))}"
        else:
            detail = (
                f"<div><b>Approved Act Keyframe Anchor</b> — {html.escape(it.get('reason',''))}</div>"
                f"<div><b>Timecode:</b> {html.escape(it['act_tc'])} · <b>Lens:</b> {html.escape(it['act_lens'])} · <b>Palette:</b> {html.escape(it['act_palette'])}</div>"
            )
            src_col = "Act Keyframe"

        rows_html.append(
            f"<tr class='row {g}' data-id='{aid}' data-g='{g}' data-act='{act}' data-st='{st}'>"
            f"<td class='ck'><input type='checkbox' class='apv' checked></td>"
            f"<td class='num'>#{num}</td>"
            f"<td class='id'>{aid}</td>"
            f"<td><span class='badge {g}'>{src_col}</span></td>"
            f"<td class='actc'>A{act}</td>"
            f"<td class='main'><details><summary><b>{title}</b> <span class='st'>[{st}]</span></summary><div class='det'>{detail}</div></details></td>"
            f"</tr>"
        )

    html_doc = f"""<!doctype html><html lang='en'><head><meta charset='utf-8'>
<title>Phase 1 Original 1,234-Concept Master Review & Approval Console</title>
<style>
body{{margin:0;background:#0a0d14;color:#f0ece2;font-family:'Segoe UI',system-ui,sans-serif;padding:20px}}
h1{{color:#ffc27a;margin:0 0 6px}} .sub{{color:#9fb0cc;margin-bottom:14px;font-size:14px}}
.stats{{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:14px}}
.stat{{background:#121826;border:1px solid #303a52;border-radius:8px;padding:8px 14px;font-size:13px}}
.stat b{{color:#ffc27a}}
.bar{{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px;align-items:center;position:sticky;top:0;background:#0a0d14;padding:10px 0;z-index:10;border-bottom:1px solid #232c40}}
input,select,button{{background:#121826;color:#f0ece2;border:1px solid #48526c;border-radius:6px;padding:7px 10px;font-size:13px}}
button{{cursor:pointer;background:#1e3a5f;border-color:#5b82b8;font-weight:600}}
button:hover{{background:#284d7d}}
table{{width:100%;border-collapse:collapse;font-size:13px}}
th,td{{border-bottom:1px solid #1e2638;padding:6px 8px;vertical-align:top;text-align:left}}
th{{background:#121826;color:#ffc27a;position:sticky;top:56px;z-index:9}}
tr:hover{{background:#111829}}
.ck{{width:28px}} .num{{color:#ffc27a;font-weight:700;width:54px}} .id{{font-family:Consolas,monospace;width:130px;color:#e2e8f0}} .actc{{width:42px;color:#ffc27a;font-weight:700}}
.badge{{display:inline-block;padding:2px 7px;border-radius:4px;font-size:11px;font-weight:600;white-space:nowrap}}
.badge.YOUTUBE_150{{background:#7a3812;color:#ffd3a8}}
.badge.CONCEPT_REBUILD_722{{background:#1f3557;color:#b8d4ff}}
.badge.NB3_ASSETS{{background:#194932;color:#a8f0c8}}
.badge.WORLD_22_PROMPTS{{background:#3c225e;color:#dcc0ff}}
.badge.ACT_KEYFRAMES_10{{background:#6b4e10;color:#ffe69b}}
summary{{cursor:pointer}} .st{{color:#8da0bd;font-size:11px}}
.det{{margin-top:6px;padding:8px 10px;background:#0e1422;border-left:3px solid #d9a532;border-radius:4px;line-height:1.5;color:#dbe4f3}}
.det a{{color:#ffc27a}} .prompt{{background:#090d16;padding:6px;border-radius:4px;font-family:Consolas,monospace;font-size:12px;color:#bfe0ff;margin:4px 0}}
code{{background:#182135;padding:1px 4px;border-radius:3px;color:#ffd8a6}}
</style></head><body>
<h1>Phase 1 — Original 1,234-Concept Master Review & Approval Console</h1>
<div class='sub'>Review every single YouTube video, channel, link, tool, Instagram reel (CON/REF), NB3 asset prompt, and 22-world W1–W8 prompt BEFORE generating new concept art. Click any row to expand full research details.</div>
<div class='stats'>
  <div class='stat'>Total Unique: <b>1,234</b></div>
  <div class='stat'>YouTube 150: <b>{g_counts['YOUTUBE_150']}</b></div>
  <div class='stat'>IG 722 (392 CON + 330 REF): <b>{g_counts['CONCEPT_REBUILD_722']}</b></div>
  <div class='stat'>NB3 Assets: <b>{g_counts['NB3_ASSETS']}</b></div>
  <div class='stat'>22 Worlds (W1–W8): <b>{g_counts['WORLD_22_PROMPTS']}</b></div>
  <div class='stat'>Act Anchors: <b>{g_counts['ACT_KEYFRAMES_10']}</b></div>
  <div class='stat'>Approved: <b id='apvCount'>1234</b> / 1234</div>
</div>
<div class='bar'>
  <input id='q' placeholder='Search video, channel, reel, asset, prompt, ID...' style='min-width:290px'>
  <select id='g'><option value=''>All groups (1,234)</option><option value='YOUTUBE_150'>YouTube 150</option><option value='CONCEPT_REBUILD_722'>IG 722 (CON+REF)</option><option value='NB3_ASSETS'>NB3 Assets (176)</option><option value='WORLD_22_PROMPTS'>22 Worlds (176)</option><option value='ACT_KEYFRAMES_10'>Act Anchors (10)</option></select>
  <select id='a'><option value=''>All Acts (0–9)</option>{''.join(f"<option value='{i}'>Act {i} ({act_counts[i]})</option>" for i in range(10))}</select>
  <button onclick='toggleAll(true)'>Expand Visible</button>
  <button onclick='toggleAll(false)'>Collapse All</button>
  <button onclick='exportApproved()'>Export Approved JSON</button>
</div>
<table><thead><tr><th>✓</th><th>#</th><th>ID</th><th>Source</th><th>Act</th><th>Concept / Video / Reel / Prompt (Click to Expand Full Research)</th></tr></thead>
<tbody>{''.join(rows_html)}</tbody></table>
<script>
const q=document.getElementById('q'),g=document.getElementById('g'),a=document.getElementById('a'),trs=[...document.querySelectorAll('tbody tr')],cnt=document.getElementById('apvCount');
function upd(){{cnt.textContent=trs.filter(r=>r.querySelector('.apv').checked).length;}}
function filt(){{const qv=q.value.toLowerCase(),gv=g.value,av=a.value;trs.forEach(r=>{{const ok=(!gv||r.dataset.g===gv)&&(!av||r.dataset.act===av)&&(!qv||r.textContent.toLowerCase().includes(qv));r.style.display=ok?'':'none';}});}}
function toggleAll(open){{trs.forEach(r=>{{if(r.style.display!=='none'||!open)r.querySelector('details').open=open;}});}}
function exportApproved(){{const ids=trs.filter(r=>r.querySelector('.apv').checked).map(r=>r.dataset.id);const b=new Blob([JSON.stringify({{approved_count:ids.length,approved_ids:ids}},null,2)],{{type:'application/json'}});const u=URL.createObjectURL(b);const l=document.createElement('a');l.href=u;l.download='phase1_approved_1234.json';l.click();}}
q.oninput=filt;g.onchange=filt;a.onchange=filt;trs.forEach(r=>r.querySelector('.apv').onchange=upd);
</script></body></html>"""
    OUT_HTML.write_text(html_doc, encoding="utf-8")

    # ---------- 2. Markdown Master Review Book ----------
    md = [
        "# Phase 1 (Fresh Original Rebuild) — Full 1,234-Concept Master Review Book",
        "",
        "> **STOP GATE:** Inspect and approve every video, reel, asset prompt, and world prompt here **before** generating new concept art or building in Unreal/Blender.  ",
        "> **Interactive Approval Console:** [PHASE1_1234_APPROVAL_CONSOLE.html](../studio/episodes/trailer_15min/PHASE1_1234_APPROVAL_CONSOLE.html)",
        "",
        "## 1. Exact Unique Count Breakdown (`1,234` Zero-Overlap Concepts)",
        "",
        "| Group | Count | Original Source File |",
        "|---|---:|---|",
        f"| **`YOUTUBE_150`** | **{g_counts['YOUTUBE_150']}** | `Mahabharat Blender demos.zip` (`demos.json`, all 16 fields) |",
        f"| **`CONCEPT_REBUILD_722`** | **{g_counts['CONCEPT_REBUILD_722']}** | `392` `CON` + `330` `REF` reels (`08_style_reference_330_reels.md` + `study_and_722_mapping.csv`) |",
        f"| **`NB3_ASSETS`** | **{g_counts['NB3_ASSETS']}** | `03_nano_banana_3_prompts.md` (`A001–A200`, 1:1 2K TRELLIS.2 prompts) |",
        f"| **`WORLD_22_PROMPTS`** | **{g_counts['WORLD_22_PROMPTS']}** | `09_world_concept_prompts_22_worlds.md` (`22` worlds × `W1–W8`) |",
        f"| **`ACT_KEYFRAMES_10`** | **{g_counts['ACT_KEYFRAMES_10']}** | 10 approved Act palette/framing anchors (`Acts 0–9`) |",
        "| **Total Unique** | **`1,234`** | Balanced **123–124 / Act** (`4×124 + 6×123`) |",
        "",
        "## 2. All 150 YouTube Videos & Blender Demos (Full Source Attribution)",
        "",
        "| # | ID | Act | Demo Title | Video / Link | Channel | Cat | Status | Ep / Shot / Cast |",
        "|---:|---|---:|---|---|---|---|---|---|",
    ]
    for it in all_items:
        if it["group"] == "YOUTUBE_150":
            vid = it.get("yt_video", "").replace("|", "/")
            lnk = it.get("yt_link", "")
            vcell = f"[{vid}]({lnk})" if lnk else vid
            md.append(
                f"| `{it['master_num']}` | `{it['item_id']}` | **A{it['balanced_act']}** | {it['title'].replace('|','/')} | {vcell} | {it.get('yt_channel','')} | {it.get('yt_cat','')} | {it.get('yt_status','')} | `{it.get('yt_ep','')}` / `{it.get('yt_shot','')}` / `{it.get('yt_cast','')}` |"
            )

    md += [
        "",
        "## 3. All 722 Instagram Reel / Rebuild Concepts (`392 CON + 330 REF` — With Real Reel URLs & Concepts Used)",
        "",
        "| # | ID | Act | Source Reel Link(s) | Rating | Derived Concepts / Title |",
        "|---:|---|---:|---|---|---|",
    ]
    for it in all_items:
        if it["group"] == "CONCEPT_REBUILD_722":
            rids = it.get("ref_ids", [])
            rlinks = []
            rating_str = "—"
            derived_str = ""
            for rid in rids:
                url = deep.get(rid, {}).get("instagram_url") or refs.get(rid, {}).get("instagram_url") or ""
                rlinks.append(f"[{rid}]({url})" if url else f"`{rid}`")
                if rating_str == "—":
                    rt = deep.get(rid, {}).get("demo_usefulness_1_to_5") or refs.get(rid, {}).get("score") or ""
                    if rt:
                        rating_str = f"{rt}/5"
                if it["item_id"].startswith("REF-"):
                    dc = ref_to_cons.get(rid, [])
                    if dc:
                        derived_str = "Concepts: " + ", ".join(dc[:8]) + (" · " if it["title"] else "")
            con_t = (it.get("con_obj") or {}).get("concept_title") or it["title"]
            md.append(
                f"| `{it['master_num']}` | `{it['item_id']}` | **A{it['balanced_act']}** | {', '.join(rlinks) or '—'} | {rating_str} | {derived_str}{con_t.replace('|','/')[:100]} |"
            )

    md += [
        "",
        "## 4. All 176 Nano Banana 3 Asset Prompts (`A001–A200`)",
        "",
        "| # | ID | Act | Asset Title | Prompt Preview |",
        "|---:|---|---:|---|---|",
    ]
    for it in all_items:
        if it["group"] == "NB3_ASSETS":
            md.append(f"| `{it['master_num']}` | `{it['item_id']}` | **A{it['balanced_act']}** | {it['title'].replace('|','/')} | {it.get('prompt','').replace('|','/')[:95]}… |")

    md += [
        "",
        "## 5. All 176 World Concept Prompts (`22 Worlds × W1–W8`)",
        "",
        "| # | ID | Act | World Prompt | Context |",
        "|---:|---|---:|---|---|",
    ]
    for it in all_items:
        if it["group"] == "WORLD_22_PROMPTS":
            md.append(f"| `{it['master_num']}` | `{it['item_id']}` | **A{it['balanced_act']}** | {it['title'].replace('|','/')} | {it.get('reason','').replace('|','/')} |")

    OUT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"WROTE HTML: {OUT_HTML} ({OUT_HTML.stat().st_size/(1024*1024):.2f} MB)")
    print(f"WROTE MD:   {OUT_MD} ({OUT_MD.stat().st_size/1024:.1f} KB)")


if __name__ == "__main__":
    main()
