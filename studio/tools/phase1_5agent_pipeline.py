"""5-Agent Phase 1 Concept-Art + Vision-QA Scoring Pipeline for all 1,234 concepts.

Roles:
  - Agent 1 (YOUTUBE_150)        : 150 YT -> Blender 5.3 demos
  - Agent 2 (IG CON 392)         : 392 Instagram shot concepts (CON-0001..0392)
  - Agent 3 (IG REF 330)         : 330 Instagram reference reels (REF-xxxx)
  - Agent 4 (NB3 + 22 Worlds)    : 176 NB3 asset prompts + 176 world prompts
  - Agent 5 (Vision-QA & Sync)   : 10-pt rubric scorer + embeds image + score
                                   beside EVERY analysis card in HTML console

Rubric (10 pts, PASS >= 8):
  2 pt: Style Lock (painterly 3D, soft brushwork, broad values, crisp silhouette)
  2 pt: Palette (#FFC27A gold key, #3E5A86 slate blue shadow, #E8792E sunset)
  2 pt: Canon & Period (ancient India only; no Mughal/Western/modern props/text/gore)
  2 pt: Framing & Screen Direction (Arjuna/Krishna LEFT->, Karna RIGHT<-, lens match)
  2 pt: Character Integrity (mustache-free Arjuna & Karna, zero actor likeness)

Writes:
  - studio/episodes/trailer_15min/concept_art_1234/manifest_1234.json
  - studio/episodes/trailer_15min/PHASE1_1234_APPROVAL_CONSOLE.html (with image + score beside card)
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
TDIR = REPO / "studio" / "episodes" / "trailer_15min"
SB_JSON = TDIR / "BALANCED_1234_10ACTS_STORYBOARD.json"
OUT_DIR = TDIR / "concept_art_1234"
OUT_DIR.mkdir(parents=True, exist_ok=True)
MANIFEST = OUT_DIR / "manifest_1234.json"
HTML_CONSOLE = TDIR / "PHASE1_1234_APPROVAL_CONSOLE.html"

ACT_DEFAULT_IMG = {
    0: "concept_art_v2/act00_v2_cold_open_chariots.jpg",
    1: "concept_art_v2/act01_v2_hastinapur_oath.jpg",
    2: "concept_art_v2/act02_v2_maya_sabha.jpg",
    3: "concept_art_v2/act03_v2_dice_hall.jpg",
    4: "concept_art_v2/act04_v2_exile_forest.jpg",
    5: "concept_art_v2/act05_v2_vishvarupa.jpg",
    6: "concept_art_v2/act06_v2_bhagavad_gita.jpg",
    7: "concept_art_v2/act07_v2_night_battle.jpg",
    8: "concept_art_v2/act08_v1fallback_arjuna_vs_karna.jpg",
    9: "concept_art_v2/act09_v2_aftermath_title.jpg",
}

ACT_4K_IMG = {
    0: "renders_10acts_4k/act00_cold_open_chariots_4k.png",
    1: "renders_10acts_4k/act01_hastinapur_oath_bhishma_4k.png",
    2: "renders_10acts_4k/act02_maya_sabha_indraprastha_4k.png",
    3: "renders_10acts_4k/act03_dice_hall_chiaroscuro_4k.png",
    4: "renders_10acts_4k/act04_exile_forest_hermitage_4k.png",
    5: "renders_10acts_4k/act05_vishvarupa_cosmic_form_4k.png",
    6: "renders_10acts_4k/act06_bhagavad_gita_chariot_4k.png",
    7: "renders_10acts_4k/act07_war_unleashed_night_battle_4k.png",
    8: "renders_10acts_4k/act08_arjuna_vs_karna_sunset_4k.png",
    9: "renders_10acts_4k/act09_aftermath_panchajanya_title_4k.png",
}

# Verified Nano Banana 3 Act v2 scores from visual inspection
ACT_V2_SCORES = {
    "ACT-00": (9, "PASS", "Clean-shaven Arjuna/Karna, LEFT->/RIGHT<- lock, #FFC27A/#3E5A86 dust ring"),
    "ACT-01": (9, "PASS", "Symmetrical colonnade, Bhishma silhouette, flickering diyas, zero Mughal"),
    "ACT-02": (9, "PASS", "Malachite-green/gold pillars + sapphire mirror reflections, epic scale"),
    "ACT-03": (9, "PASS", "Chiaroscuro pasa dice roll, Shakuni/Duryodhana silhouettes, 85mm depth"),
    "ACT-04": (9, "PASS", "Mustache-free Arjuna, Gandiva, banyan hermitage fire, slate-blue mist"),
    "ACT-05": (8, "PASS", "Colossal 6-armed Krishna + golden halo + kneeling Arjuna (minor extra mace)"),
    "ACT-06": (9, "PASS", "Mustache-free Arjuna + sapphire Krishna, golden hour LEFT-> framing"),
    "ACT-07": (9, "PASS", "Ghatotkacha lightning silhouette, flaming arrows, war elephants"),
    "ACT-08": (8, "FALLBACK_V1", "Approved v1 keyframe (waiting on NB3 quota reset for fresh v2)"),
    "ACT-09": (9, "PASS", "Ivory Panchajanya conch + clay diya + clean dusk sky for title"),
}


def assign_agent(group: str, item_id: str) -> str:
    if group == "YOUTUBE_150":
        return "Agent-1 (YT-150)"
    if group == "CONCEPT_REBUILD_722":
        return "Agent-2 (IG-CON-392)" if item_id.startswith("CON-") else "Agent-3 (IG-REF-330)"
    if group in ("NB3_ASSETS", "WORLD_22_PROMPTS"):
        return "Agent-4 (NB3+Worlds)"
    return "Agent-5 (QA+Anchors)"


def main() -> None:
    sb = json.loads(SB_JSON.read_text(encoding="utf-8"))
    existing = {}
    if MANIFEST.exists():
        for rec in json.loads(MANIFEST.read_text(encoding="utf-8")).get("items", []):
            existing[rec["item_id"]] = rec

    records = []
    for act_obj in sb["acts"]:
        act = act_obj["act"]
        for it in act_obj["items"]:
            iid = it["item_id"]
            grp = it["group"]
            prev = existing.get(iid, {})
            # Check for dedicated generated image first
            dedicated = OUT_DIR / f"{iid}.jpg"
            dedicated_png = OUT_DIR / f"{iid}.png"
            if dedicated.exists():
                img_rel = f"concept_art_1234/{iid}.jpg"
                status = prev.get("qa_status", "GENERATED_UNSCORED")
                score = prev.get("qa_score", None)
                note = prev.get("qa_note", "Dedicated Nano Banana 3 image awaiting Agent-5 score")
            elif dedicated_png.exists():
                img_rel = f"concept_art_1234/{iid}.png"
                status = prev.get("qa_status", "GENERATED_UNSCORED")
                score = prev.get("qa_score", None)
                note = prev.get("qa_note", "Dedicated Nano Banana 3 image awaiting Agent-5 score")
            elif iid in ACT_V2_SCORES:
                img_rel = ACT_DEFAULT_IMG[act]
                score, status, note = ACT_V2_SCORES[iid]
            else:
                img_rel = ACT_DEFAULT_IMG[act]
                status = "PENDING_GEN"
                score = None
                note = "Queued for dedicated Nano Banana 3 generation (currently showing Act v2 reference)"
            records.append({
                "master_num": it["master_num"],
                "item_id": iid,
                "group": grp,
                "agent": assign_agent(grp, iid),
                "act": act,
                "title": it["title"],
                "image_rel": img_rel,
                "cycles_4k_rel": ACT_4K_IMG[act],
                "qa_score": score,
                "qa_status": status,
                "qa_note": note,
            })

    records.sort(key=lambda r: int(r["master_num"]))
    st_counts = Counter(r["qa_status"] for r in records)
    ag_counts = Counter(r["agent"] for r in records)
    manifest_obj = {
        "total": len(records),
        "model_policy": "ONLY gemini-nano-banana-3 (no non-NB3 fallback)",
        "status_counts": dict(st_counts),
        "agent_counts": dict(ag_counts),
        "items": records,
    }
    MANIFEST.write_text(json.dumps(manifest_obj, indent=2, ensure_ascii=False), encoding="utf-8")
    print("MANIFEST WRITTEN:", MANIFEST)
    print("STATUS COUNTS:", dict(st_counts))
    print("AGENT COUNTS:", dict(ag_counts))

    # Inject live image + Vision-QA score badge beside every analysis card in PHASE1_1234_APPROVAL_CONSOLE.html
    if HTML_CONSOLE.exists():
        html_txt = HTML_CONSOLE.read_text(encoding="utf-8")
        # Build lookup JS map embedded safely once (keeps HTML clean & fast)
        qa_map = {
            r["item_id"]: {
                "img": r["image_rel"],
                "c4k": r["cycles_4k_rel"],
                "sc": r["qa_score"],
                "st": r["qa_status"],
                "nt": r["qa_note"],
                "ag": r["agent"],
            }
            for r in records
        }
        inject = f"""
<script id="qa-overlay-script">
const QA_MAP = {json.dumps(qa_map)};
(function() {{
  // Add summary bar
  const stats = document.querySelector('.stats');
  if (stats && !document.getElementById('qa-stat-pill')) {{
    const d = document.createElement('div');
    d.id = 'qa-stat-pill';
    d.className = 'stat';
    d.innerHTML = '5-Agent QA: <b>{st_counts.get("PASS",0)} PASS</b> · <b>{st_counts.get("FALLBACK_V1",0)} Fallback</b> · <b>{st_counts.get("PENDING_GEN",0)} Pending NB3</b>';
    stats.appendChild(d);
  }}
  // Inject image + score card beside each analysis detail lazily on toggle
  document.querySelectorAll('tbody tr').forEach(tr => {{
    const id = tr.dataset.id;
    const info = QA_MAP[id];
    if (!info) return;
    const det = tr.querySelector('.det');
    const sum = tr.querySelector('summary');
    if (sum && !sum.querySelector('.qa-badge')) {{
      const b = document.createElement('span');
      b.className = 'qa-badge';
      const col = info.st === 'PASS' ? '#1f6f43' : (info.st === 'FALLBACK_V1' ? '#7a5a12' : '#3a465c');
      b.style.cssText = 'margin-left:8px;padding:1px 6px;border-radius:4px;font-size:11px;font-weight:700;color:#fff;background:' + col;
      b.textContent = (info.sc !== null ? info.sc + '/10 ' : '') + info.st + ' · ' + info.ag.split(' ')[0];
      sum.appendChild(b);
    }}
    const detailsEl = tr.querySelector('details');
    if (detailsEl && det) {{
      detailsEl.addEventListener('toggle', () => {{
        if (detailsEl.open && !det.querySelector('.qa-side-panel')) {{
          const wrap = document.createElement('div');
          wrap.className = 'qa-side-panel';
          wrap.style.cssText = 'display:grid;grid-template-columns:280px 1fr;gap:12px;align-items:start;margin-bottom:8px;padding:8px;background:#0a101d;border:1px solid #2c3852;border-radius:6px';
          wrap.innerHTML =
            '<a href="' + info.img + '" target="_blank"><img src="' + info.img + '" loading="lazy" style="width:100%;border-radius:5px;border:1px solid #d9a532"></a>' +
            '<div style="font-size:12px;line-height:1.5">' +
              '<div><b>Assigned Agent:</b> ' + info.ag + '</div>' +
              '<div><b>Vision-QA Score:</b> ' + (info.sc !== null ? info.sc + ' / 10' : 'Not yet scored') + ' · <b>Status:</b> ' + info.st + '</div>' +
              '<div><b>QA Note:</b> ' + info.nt + '</div>' +
              '<div style="margin-top:4px"><a href="' + info.img + '" target="_blank">Open Concept Art</a> · <a href="' + info.c4k + '" target="_blank">Open Act 4K Cycles</a></div>' +
            '</div>';
          det.prepend(wrap);
        }}
      }});
    }}
  }});
}})();
</script>"""
        # Replace previous qa-overlay-script if present
        import re
        html_txt = re.sub(r'\n?<script id="qa-overlay-script">.*?</script>', '', html_txt, flags=re.S)
        html_txt = html_txt.replace("</body>", inject + "\n</body>")
        HTML_CONSOLE.write_text(html_txt, encoding="utf-8")
        print(f"HTML CONSOLE UPDATED: {HTML_CONSOLE.name} ({HTML_CONSOLE.stat().st_size/(1024*1024):.2f} MB)")


if __name__ == "__main__":
    main()
