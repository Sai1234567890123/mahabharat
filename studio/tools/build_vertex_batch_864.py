"""Build the exact Vertex AI Batch Prediction JSONL (−50% cost, zero QPM 429s)
for ALL remaining YouTube (150) + Instagram (722 = 392 CON + 330 REF) concepts.

Total YT + IG  : 872 unique concepts
Already done   : checks studio/episodes/trailer_15min/concept_art_1234/*.png
Remaining      : ~864 unique concepts (~$14.69 / ~Rs 1,290 at 1K batch pricing)

Tightened Style Lock (fixes the minor text-label / light-beard issues seen in YT002.png):
  - NO panel labels, NO captions, NO words, NO letters, NO comic borders
  - Clean-shaven, mustache-free, beard-free Arjuna and Karna
  - Single unified 16:9 widescreen cinematic frame

Output:
  studio/episodes/trailer_15min/concept_art_1234/batch_yt_ig.jsonl
  studio/episodes/trailer_15min/concept_art_1234/batch_yt_ig_index.json
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
TDIR = REPO / "studio" / "episodes" / "trailer_15min"
SB_JSON = TDIR / "BALANCED_1234_10ACTS_STORYBOARD.json"
LIB_DIR = REPO / "studio" / "refs" / "library"
OUT_DIR = TDIR / "concept_art_1234"
OUT_DIR.mkdir(parents=True, exist_ok=True)

OUT_JSONL = OUT_DIR / "batch_yt_ig.jsonl"
OUT_INDEX = OUT_DIR / "batch_yt_ig_index.json"

STRICT_STYLE = (
    "Single unified 16:9 widescreen painterly 3D animated film frame (Mythic Arcane-Realism), "
    "visible soft brushwork, broad value shapes, crisp silhouettes, warm low-sun key light (#FFC27A) "
    "against cool slate-blue shadow (#3E5A86), ancient India only. "
    "Arjuna and Karna are completely clean-shaven with NO mustache and NO beard. "
    "ZERO text, ZERO labels, ZERO words, ZERO letters, ZERO panels, ZERO borders, "
    "ZERO gore, ZERO modern objects, ZERO Mughal domes/minarets, ZERO Western armor, ZERO watermarks."
)


def load_csv(name: str, id_col: str) -> dict[str, dict[str, str]]:
    p = LIB_DIR / name
    out: dict[str, dict[str, str]] = {}
    if not p.exists():
        return out
    with p.open("r", encoding="utf-8-sig", errors="replace") as f:
        for r in csv.DictReader(f):
            k = (r.get(id_col) or "").strip()
            if k:
                out[k] = {ck.strip(): (cv or "").strip() for ck, cv in r.items()}
    return out


def build_prompt(it: dict, act_title: str, act_lens: str, act_pal: str, cons: dict, deep: dict, cards: dict) -> str:
    iid = it["item_id"]
    grp = it["group"]
    if grp == "YOUTUBE_150":
        return (
            f"Cinematic keyframe applying Blender/film technique '{it['title']}' "
            f"in Mahabharata Trailer Act {it['balanced_act']} ({act_title}, {act_lens}, palette {act_pal}). "
            f"Action: {it.get('yt_action') or it.get('yt_demo') or it.get('reason')}. "
            f"Cast: {it.get('yt_cast') or 'Mahabharata warriors'}. "
            f"Technical look cue: {it.get('yt_concepts', '')[:220]}. {STRICT_STYLE}"
        )
    # CONCEPT_REBUILD_722 (392 CON + 330 REF)
    c = cons.get(iid, {})
    d = deep.get(iid, {})
    card = cards.get(iid, {})
    if c:
        return (
            f"Cinematic keyframe: {c.get('concept_title') or it['title']} "
            f"(Act {it['balanced_act']} — {act_title}). "
            f"Shot: {c.get('original_shot_description','')}. "
            f"Camera: {c.get('camera_plan','')}. Lighting: {c.get('lighting_plan','')}. "
            f"VFX: {c.get('vfx_requirements','')}. {STRICT_STYLE}"
        )
    return (
        f"Original Mahabharata adaptation of reel study {iid} "
        f"(Act {it['balanced_act']} — {act_title}, {act_lens}, palette {act_pal}). "
        f"Action: {card.get('visible_action') or it.get('reason')}. "
        f"Camera: {d.get('shot_scale','')} {d.get('camera_angle','')} {d.get('camera_movement','')}. "
        f"Lighting: {d.get('lighting','')}. Palette: {d.get('palette','')}. {STRICT_STYLE}"
    )


def main() -> None:
    sb = json.loads(SB_JSON.read_text(encoding="utf-8"))
    cons = load_csv("03_concepts.csv", "concept_id")
    deep = load_csv("07_deep_style_matrix.csv", "reference_id")
    cards = load_csv("02_analysis_cards.csv", "reference_id")

    total_yt_ig = 0
    already_done = 0
    yt_rem = ig_rem = 0
    index_rows = []

    with OUT_JSONL.open("w", encoding="utf-8") as fout:
        for act_obj in sb["acts"]:
            for it in act_obj["items"]:
                grp = it["group"]
                if grp not in ("YOUTUBE_150", "CONCEPT_REBUILD_722"):
                    continue
                total_yt_ig += 1
                iid = it["item_id"]
                if (OUT_DIR / f"{iid}.png").exists() or (OUT_DIR / f"{iid}.jpg").exists():
                    already_done += 1
                    continue
                prompt = build_prompt(it, act_obj["title"], act_obj["lens"], act_obj["palette"], cons, deep, cards)
                req_obj = {
                    "request": {
                        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
                        "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]},
                    },
                    "item_id": iid,
                }
                fout.write(json.dumps(req_obj, ensure_ascii=False) + "\n")
                index_rows.append({"item_id": iid, "group": grp, "act": it["balanced_act"], "title": it["title"]})
                if grp == "YOUTUBE_150":
                    yt_rem += 1
                else:
                    ig_rem += 1

    OUT_INDEX.write_text(json.dumps({
        "total_yt_ig": total_yt_ig,
        "already_done": already_done,
        "remaining": len(index_rows),
        "remaining_yt": yt_rem,
        "remaining_ig": ig_rem,
        "est_batch_cost_1k_nb3_usd": round(len(index_rows) * 0.017, 2),
        "est_batch_cost_1k_25flash_usd": round(len(index_rows) * 0.0195, 2),
        "items": index_rows,
    }, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"TOTAL YT + IG       : {total_yt_ig}")
    print(f"ALREADY GENERATED   : {already_done}")
    print(f"REMAINING IN BATCH  : {len(index_rows)} (YT={yt_rem}, IG={ig_rem})")
    print(f"EST BATCH COST (-50%): ~${len(index_rows)*0.017:.2f} (NB3 1K) | ~${len(index_rows)*0.0195:.2f} (2.5-flash 1K)")
    print(f"WROTE JSONL         : {OUT_JSONL} ({OUT_JSONL.stat().st_size/1024:.1f} KB)")


if __name__ == "__main__":
    main()
