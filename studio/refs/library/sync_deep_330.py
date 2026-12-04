"""Aggregate all 330 deep frame-by-frame analyses into library CSVs & style matrix.

Reads work/deep_analysis/batch_00..32.json (330 unique reels), maps style
clusters, writes studio/refs/library/07_deep_style_matrix.csv (330 rows),
upgrades/completes 01_references.csv, 02_analysis_cards.csv (330 unique rows),
and appends missing concepts into 03_concepts.csv (idempotently).
"""

from __future__ import annotations

import csv
import json
import re
from collections import Counter
from pathlib import Path

LIB_DIR = Path(__file__).resolve().parent
REPO_ROOT = LIB_DIR.parents[2]
DEEP_DIR = REPO_ROOT / "work" / "deep_analysis"

ART_STYLE_RULES = [
    ("2D Anime / Cel-Shaded Sakuga", ["anime", "cel-shad", "cel shad", "sakuga", "2d", "line art", "manga", "ghibli"]),
    ("3D Lookdev / Blender / UE5 Real-Time", ["unreal", "ue5", "blender", "3d", "zbrush", "sculpt", "houdini", "viewport", "turntable", "cgi", "octane", "lumen"]),
    ("Stylized Painterly / Arcane Hybrid", ["painterly", "arcane", "brush", "oil paint", "concept art", "illustration", "digital paint", "gouache", "2.5d"]),
    ("Photoreal AI Epic Cinema", ["ai-generated", "ai ", "photoreal", "photorealistic", "higgsfield", "midjourney", "kling", "runway", "veo", "trailer"]),
    ("Live-Action / Film & Practical Craft", ["live-action", "live action", "film", "documentary", "tv drama", "string-art", "sculpture", "park", "16mm", "cinematography"]),
]

ANIM_STYLE_RULES = [
    ("Impact-Frame & Smear Combat (2D/Hybrid)", ["impact frame", "smear", "sakuga", "1s/2s", "on 2s", "flash cut", "pose-to-pose"]),
    ("2.5D Parallax / Motion-Comic / Ken Burns", ["2.5d", "parallax", "ken burns", "motion-comic", "motion comic", "cutout", "zoom"]),
    ("3D Rigged / Turntable / Viewport Assembly", ["turntable", "viewport", "3d camera orbit", "rig", "control rig", "kitbash", "timelapse", "simulation", "sim"]),
    ("Kinetic Montage / Match-Cut / Trailer", ["montage", "match-cut", "match cut", "trailer", "rapid", "beat-synced", "rhythm"]),
    ("Continuous Epic Track / Slow-Motion Heroic", ["slow motion", "slow-motion", "gallop", "push-in", "pullback", "flyover", "handheld", "walkthrough", "continuous"]),
    ("Static / Slide Carousel", ["static", "carousel", "no temporal motion", "single-frame"]),
]


def classify_cluster(text: str, rules: list[tuple[str, list[str]]], fallback: str) -> str:
    low = (text or "").lower()
    for label, keywords in rules:
        if any(kw in low for kw in keywords):
            return label
    return fallback


def extract_shortcode(url: str) -> str:
    m = re.search(r"/(?:p|reel|tv)/([A-Za-z0-9_-]+)", url or "")
    return m.group(1) if m else ""


def next_numeric_id(ids: list[str], prefix: str) -> int:
    best = 0
    pat = re.compile(rf"^{re.escape(prefix)}(\d+)$")
    for s in ids:
        m = pat.match((s or "").strip())
        if m:
            best = max(best, int(m.group(1)))
    return best + 1


def read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        r = csv.DictReader(f)
        return list(r.fieldnames or []), list(r)


def write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\r\n")
        w.writeheader()
        w.writerows(rows)


def load_all_deep_items() -> dict[str, dict]:
    by_sc: dict[str, dict] = {}
    for p in sorted(DEEP_DIR.glob("batch_*.json")):
        obj = json.loads(p.read_text(encoding="utf-8"))
        for it in obj.get("items", []):
            sc = it["shortcode"].strip()
            by_sc[sc] = it
    return by_sc


def load_triage_lookup() -> dict[str, dict[str, str]]:
    out: dict[str, dict[str, str]] = {}
    for fn in ["triage_229.csv", "triage_266_566.csv", "triage_567_944.csv"]:
        p = LIB_DIR / fn
        if not p.exists():
            continue
        with p.open(encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                sc = (r.get("shortcode") or extract_shortcode(r.get("instagram_url", ""))).strip()
                if sc and sc not in out:
                    out[sc] = r
    return out


def extract_ep_scene_title(app_text: str) -> tuple[str, str, str]:
    if not app_text:
        return "SERIES_BANK", "Frame-by-Frame Study", "Deep Visual Reference"
    m_ep = re.search(r"\b(S\d+E\d+|EP\d+|Day\s+\d+)\b", app_text, re.IGNORECASE)
    ep = m_ep.group(1).upper().replace(" ", "_") if m_ep else "SERIES_BANK"
    clean = re.sub(r"\s+", " ", app_text).strip().rstrip(".")
    parts = re.split(r"\s+[—–:]\s+|\.\s+", clean, maxsplit=1)
    title = (parts[0] if parts else clean)[:85]
    scene = (parts[1] if len(parts) > 1 else clean)[:95]
    return ep, scene, title


def main() -> None:
    deep_by_sc = load_all_deep_items()
    triage = load_triage_lookup()
    manifest = json.loads((DEEP_DIR / "batches_manifest.json").read_text(encoding="utf-8"))
    flat_manifest = [it for batch in manifest for it in batch]

    print(f"Loaded deep items: {len(deep_by_sc)} | Manifest items: {len(flat_manifest)}")

    ref_fields, ref_rows = read_csv(LIB_DIR / "01_references.csv")
    card_fields, card_rows = read_csv(LIB_DIR / "02_analysis_cards.csv")
    con_fields, con_rows = read_csv(LIB_DIR / "03_concepts.csv")

    refs_by_sc = {extract_shortcode(r.get("instagram_url", "")): r for r in ref_rows if extract_shortcode(r.get("instagram_url", ""))}
    cards_by_id = {r["reference_id"]: r for r in card_rows if r.get("reference_id")}
    con_ref_ids = {r["source_reference_ids"] for r in con_rows if r.get("source_reference_ids")}

    next_ref_num = next_numeric_id([r["reference_id"] for r in ref_rows], "REF-")
    next_con_num = next_numeric_id([r["concept_id"] for r in con_rows], "CON-")

    deep_matrix_rows: list[dict[str, str]] = []
    art_counts: Counter[str] = Counter()
    anim_counts: Counter[str] = Counter()

    refs_added = 0
    refs_updated = 0
    cards_added = 0
    cards_enriched = 0
    cons_added = 0

    for meta in flat_manifest:
        sc = meta["shortcode"]
        it = deep_by_sc.get(sc)
        if not it:
            raise RuntimeError(f"Missing deep analysis for {meta['ref_id']} ({sc})")

        tr = triage.get(sc, {})
        score = str(meta.get("score") or tr.get("score") or "1")
        tag = (meta.get("tag") or tr.get("tag") or "LOOK").strip()
        url = tr.get("instagram_url") or f"https://www.instagram.com/p/{sc}/"

        # 1. Ensure 01_references.csv has this item marked ANALYSED
        ref_row = refs_by_sc.get(sc)
        if ref_row is None:
            ref_id = f"REF-{next_ref_num:04d}"
            next_ref_num += 1
            ref_row = {k: "" for k in ref_fields}
            ref_row.update({
                "reference_id": ref_id,
                "instagram_url": url,
                "creator_username": "",
                "saved_collection": "All posts (Deep 100-frame pass)",
                "date_added": "2026-12-02",
                "access_status": "ACCESSIBLE",
                "primary_category": tag or "SCENE_DIRECTION",
                "secondary_tags": f"{tag}, DEEP_100F",
                "subject": f"{it['art_style'][:90]} | {it['animation_style'][:60]}",
                "timestamps_reviewed": "100 frames (start 001 -> mid 050 -> end 100)",
                "analysis_status": "ANALYSED",
                "priority_score": f"{it['demo_usefulness_1_to_5']:.2f}",
                "mahabharata_scene_idea": it["mahabharata_application"],
                "notes": f"[100-frame deep pass] Demo score={it['demo_usefulness_1_to_5']}/5 | {meta['hint']}",
                "rights_notes": "Deep frame-by-frame visual study — principles only, do not copy IP.",
                "triage_status": "TRIAGED",
                "tag": tag,
                "score": score,
            })
            ref_rows.append(ref_row)
            refs_by_sc[sc] = ref_row
            refs_added += 1
        else:
            ref_id = ref_row["reference_id"]
            if ref_row.get("analysis_status") != "ANALYSED":
                ref_row["analysis_status"] = "ANALYSED"
                ref_row["timestamps_reviewed"] = "100 frames (start 001 -> mid 050 -> end 100)"
                if not ref_row.get("mahabharata_scene_idea"):
                    ref_row["mahabharata_scene_idea"] = it["mahabharata_application"]
                if not ref_row.get("subject") or len(ref_row["subject"]) < 25:
                    ref_row["subject"] = f"{it['art_style'][:90]} | {it['animation_style'][:60]}"
                if not ref_row.get("priority_score"):
                    ref_row["priority_score"] = f"{it['demo_usefulness_1_to_5']:.2f}"
                if not ref_row.get("tag"):
                    ref_row["tag"] = tag
                if not ref_row.get("score"):
                    ref_row["score"] = score
                if not ref_row.get("triage_status"):
                    ref_row["triage_status"] = "TRIAGED"
                refs_updated += 1

        # 2. Ensure 02_analysis_cards.csv has complete 330 rows, preserving Batch 1 (REF-0001..REF-0031)
        beat_summary = f"START: {it['start_beats']} || MID: {it['middle_beats']} || END: {it['end_beats']}"
        card_payload = {
            "reference_id": ref_id,
            "visible_action": beat_summary,
            "shot_scale": it["shot_scale"],
            "camera_angle": it["camera_angle"],
            "camera_movement": it["camera_movement"],
            "composition": f"Art Style: {it['art_style']} | Framing: {it['shot_scale']}",
            "lighting": it["lighting"],
            "palette": it["palette"],
            "atmosphere": it["atmosphere"],
            "subject_motion": f"Anim Style: {it['animation_style']} | VFX: {it['vfx_elements']}",
            "emotional_effect": it["emotional_effect"],
            "blender_tasks": it["blender_tasks"],
            "unreal_tasks": it["unreal_tasks"],
            "three_original_scene_uses": it["mahabharata_application"],
            "difficulty_1_to_5": "4" if any(w in it["blender_tasks"].lower() for w in ["vdb", "sim", "rig", "crowd"]) else "3",
            "reusability_1_to_5": str(it["demo_usefulness_1_to_5"]),
            "feasibility_1_to_5": "4",
            "originality_cautions": "100-frame deep study — principles only; do not copy third-party IP, text, or watermarks.",
            "reviewer": "Antigravity (Deep 100-Frame Pass)",
            "review_date": "2026-12-02",
        }

        if ref_id not in cards_by_id:
            card_rows.append(card_payload)
            cards_by_id[ref_id] = card_payload
            cards_added += 1
        elif not re.match(r"^REF-00(?:0[1-9]|[12]\d|3[01])$", ref_id):
            # Upgrade Stage 2 summary cards (REF-0032+) with exact 100-frame beat breakdowns
            cards_by_id[ref_id].update(card_payload)
            cards_enriched += 1

        # 3. Ensure 03_concepts.csv has >= 1 concept per reference
        if ref_id not in con_ref_ids:
            con_id = f"CON-{next_con_num:04d}"
            next_con_num += 1
            ep, scene, title = extract_ep_scene_title(it["mahabharata_application"])
            con_rows.append({
                "concept_id": con_id,
                "source_reference_ids": ref_id,
                "concept_title": title,
                "episode": ep,
                "scene": scene,
                "original_shot_description": beat_summary[:350],
                "story_purpose": f"{it['emotional_effect']} — {it['mahabharata_application']}",
                "camera_plan": f"{it['camera_angle']} | {it['camera_movement']}",
                "animation_requirements": it["animation_style"],
                "lighting_plan": f"{it['lighting']} | Palette: {it['palette']}",
                "vfx_requirements": it["vfx_elements"],
                "required_assets": f"{it['blender_tasks'][:120]} || UE5: {it['unreal_tasks'][:120]}",
                "originality_review": "APPROVED_PRINCIPLES_ONLY",
                "approval_status": "DRAFT",
            })
            con_ref_ids.add(ref_id)
            cons_added += 1

        # 4. Add row to 07_deep_style_matrix.csv (always 330 rows, canonical ref_id)
        art_cluster = classify_cluster(it["art_style"], ART_STYLE_RULES, "Mixed / Experimental Visual Art")
        anim_cluster = classify_cluster(it["animation_style"], ANIM_STYLE_RULES, "Hybrid Dynamic Choreography")
        art_counts[art_cluster] += 1
        anim_counts[anim_cluster] += 1

        deep_matrix_rows.append({
            "reference_id": ref_id,
            "shortcode": sc,
            "instagram_url": url,
            "triage_score": score,
            "triage_tag": tag,
            "demo_usefulness_1_to_5": str(it["demo_usefulness_1_to_5"]),
            "art_style_cluster": art_cluster,
            "art_style": it["art_style"],
            "animation_cluster": anim_cluster,
            "animation_style": it["animation_style"],
            "start_beats": it["start_beats"],
            "middle_beats": it["middle_beats"],
            "end_beats": it["end_beats"],
            "shot_scale": it["shot_scale"],
            "camera_angle": it["camera_angle"],
            "camera_movement": it["camera_movement"],
            "lighting": it["lighting"],
            "palette": it["palette"],
            "atmosphere": it["atmosphere"],
            "vfx_elements": it["vfx_elements"],
            "emotional_effect": it["emotional_effect"],
            "blender_tasks": it["blender_tasks"],
            "unreal_tasks": it["unreal_tasks"],
            "mahabharata_application": it["mahabharata_application"],
        })

    # Sort deep_matrix_rows cleanly by reference_id
    deep_matrix_rows.sort(key=lambda r: r["reference_id"])
    matrix_fields = list(deep_matrix_rows[0].keys())

    write_csv(LIB_DIR / "01_references.csv", ref_fields, ref_rows)
    write_csv(LIB_DIR / "02_analysis_cards.csv", card_fields, card_rows)
    write_csv(LIB_DIR / "03_concepts.csv", con_fields, con_rows)
    write_csv(LIB_DIR / "07_deep_style_matrix.csv", matrix_fields, deep_matrix_rows)

    print(
        f"SYNC COMPLETE:\n"
        f"  01_references.csv: +{refs_added} added, {refs_updated} updated -> {len(ref_rows)} total rows\n"
        f"  02_analysis_cards.csv: +{cards_added} added, {cards_enriched} enriched -> {len(card_rows)} total rows\n"
        f"  03_concepts.csv: +{cons_added} added -> {len(con_rows)} total rows\n"
        f"  07_deep_style_matrix.csv: {len(deep_matrix_rows)} rows written\n"
        f"Art Clusters: {dict(art_counts)}\n"
        f"Animation Clusters: {dict(anim_counts)}"
    )


if __name__ == "__main__":
    main()
