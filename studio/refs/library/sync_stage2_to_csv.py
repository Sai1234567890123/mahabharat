"""Sync all completed Stage 2 Markdown analysis cards into library CSV files.

Idempotently parses TRIAGE_229_AND_TOP20.md, STAGE2_SCORE3_WAVE1.md, and
STAGE2_SCORE2_BATCH_*.md, updates 01_references.csv (adding missing references
from later triage waves and marking all Stage 2 cards as ANALYSED), and appends
unique rows to 02_analysis_cards.csv and 03_concepts.csv.
"""

import csv
import re
from pathlib import Path

LIB_DIR = Path(__file__).resolve().parent

TAG_TO_CATEGORY = {
    "LOOK": "ART_DIRECTION",
    "STORY": "SCENE_DIRECTION",
    "STAGING": "CINEMATOGRAPHY",
    "FX": "VFX",
    "RIGGING": "RIGGING",
    "TOOL": "PIPELINE_TOOL",
}

ASSET_KEYWORDS = [
    ("chariot", "krk_chariot_rig"),
    ("horse", "war_horse_rig"),
    ("arrow", "bow_arrow_vfx"),
    ("bow", "gandiva_bow_asset"),
    ("gandiva", "gandiva_bow_asset"),
    ("sword", "khanda_sword_asset"),
    ("spear", "astras_spear_asset"),
    ("forest", "ancient_forest_biome"),
    ("temple", "stone_temple_kit"),
    ("palace", "hastinapur_palace_kit"),
    ("crowd", "kurukshetra_army_crowd"),
    ("army", "kurukshetra_army_crowd"),
    ("fire", "fire_ember_niagara"),
    ("ember", "fire_ember_niagara"),
    ("dust", "battlefield_dust_sim"),
    ("smoke", "volumetric_smoke_sim"),
    ("water", "ocean_river_sim"),
    ("rain", "weather_rain_sim"),
]


def extract_shortcode(url_or_text: str) -> str:
    """Extract Instagram shortcode from a post or reel URL."""
    m = re.search(r"/(?:p|reel)/([A-Za-z0-9_-]+)", url_or_text or "")
    return m.group(1) if m else ""


def load_triage_lookup() -> dict[str, dict[str, str]]:
    """Load triage metadata keyed by Instagram shortcode across all triage CSVs."""
    lookup: dict[str, dict[str, str]] = {}
    for fn in ["triage_229.csv", "triage_266_566.csv", "triage_567_944.csv"]:
        path = LIB_DIR / fn
        if not path.exists():
            continue
        with path.open(encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                sc = (row.get("shortcode") or extract_shortcode(row.get("instagram_url", ""))).strip()
                if sc and sc not in lookup:
                    lookup[sc] = row
    return lookup


def parse_stage2_markdown() -> list[dict[str, str]]:
    """Parse all Stage 2 Markdown files into ordered, deduplicated card dicts."""
    files = [LIB_DIR / "TRIAGE_229_AND_TOP20.md", LIB_DIR / "STAGE2_SCORE3_WAVE1.md"]
    files.extend(sorted(LIB_DIR.glob("STAGE2_SCORE2_BATCH_*.md")))

    triage = load_triage_lookup()
    cards: list[dict[str, str]] = []
    seen_codes: set[str] = set()

    for md_path in files:
        if not md_path.exists():
            continue
        text = md_path.read_text(encoding="utf-8")
        default_score = "3" if ("TOP20" in md_path.name or "SCORE3" in md_path.name) else "2"

        for sec in re.split(r"(?=^###\s+\d+\.)", text, flags=re.MULTILINE):
            m_head = re.match(r"^###\s+(\d+)\.\s+(.+)$", sec, re.MULTILINE)
            if not m_head:
                continue
            head_line = m_head.group(2).strip()
            sc = extract_shortcode(sec)
            if not sc:
                m_code = re.search(r"`([A-Za-z0-9_-]{6,})`", head_line)
                sc = m_code.group(1) if m_code else ""
            if not sc or sc in seen_codes:
                continue
            seen_codes.add(sc)

            bullets: dict[str, str] = {}
            for k, v in re.findall(r"^\s*-\s*\*\*([^*:]+):?\*\*:?\s*(.*)$", sec, re.MULTILINE):
                bullets[k.strip().lower()] = v.strip()

            creator_raw = (
                bullets.get("creator + specs")
                or bullets.get("creator & specs")
                or bullets.get("creator")
                or ""
            )
            creator_match = re.search(r"@([A-Za-z0-9_.]+)", creator_raw)
            creator = creator_match.group(1) if creator_match else ""

            t_row = triage.get(sc, {})
            tag = (t_row.get("tag") or "").strip().upper()
            if not tag:
                m_tag = re.search(r"`(LOOK|STORY|STAGING|FX|RIGGING|TOOL)`", head_line)
                tag = m_tag.group(1) if m_tag else "LOOK"

            score = (t_row.get("score") or default_score).strip()
            url = (t_row.get("instagram_url") or "").strip()
            if not url:
                m_url = re.search(r"(https://www\.instagram\.com/(?:p|reel)/[A-Za-z0-9_-]+/?)", sec)
                url = m_url.group(1) if m_url else f"https://www.instagram.com/p/{sc}/"

            cards.append(
                {
                    "shortcode": sc,
                    "instagram_url": url,
                    "source_file": md_path.name,
                    "creator": creator,
                    "creator_specs": creator_raw,
                    "tag": tag,
                    "score": score,
                    "triage_reason": (t_row.get("reason") or "").strip(),
                    "shot_scale": bullets.get("shot scale", ""),
                    "camera_motion": bullets.get("camera angle & motion", ""),
                    "lighting": bullets.get("lighting", ""),
                    "palette": bullets.get("palette", ""),
                    "atmosphere": bullets.get("atmosphere", ""),
                    "visual_style": bullets.get("visual style", ""),
                    "mahabharata_app": bullets.get("mahabharata application", ""),
                }
            )
    return cards


def split_camera(camera_motion: str) -> tuple[str, str]:
    """Derive camera_angle and camera_movement fields cleanly."""
    if not camera_motion:
        return "", ""
    parts = re.split(r"[;,|]", camera_motion, maxsplit=1)
    if len(parts) == 2:
        return parts[0].strip(), parts[1].strip()
    return camera_motion, camera_motion


def derive_pipeline_tasks(tag: str, card: dict[str, str]) -> tuple[str, str]:
    """Generate concise Blender and Unreal lookdev/layout tasks from card metadata."""
    scale = card["shot_scale"][:70]
    light = card["lighting"][:70]
    if tag == "FX":
        blender = f"Build compositor/shader/VFX test matching: {card['visual_style'][:80]}"
        unreal = f"Prototype Niagara/post-process pass with lighting: {light}"
    elif tag in {"STAGING", "STORY"}:
        blender = f"Block camera rig ({card['camera_motion'][:65]}) and scale ({scale})"
        unreal = f"Set Sequencer camera rail + key/rim lighting ({light})"
    elif tag == "RIGGING":
        blender = f"Prototype rig/constraint behavior: {card['visual_style'][:80]}"
        unreal = f"Verify Control Rig deformation and playback in Sequencer"
    elif tag == "TOOL":
        blender = f"Evaluate Blender add-on / geometry pipeline: {card['visual_style'][:75]}"
        unreal = f"Assess UE5 interchange / USD export compatibility"
    else:
        blender = f"Match lookdev shader & atmosphere ({card['palette'][:65]})"
        unreal = f"Tune Lumen exposure, fog, and LUT ({light})"
    return blender, unreal


def extract_episode_scene(app_text: str) -> tuple[str, str, str]:
    """Extract episode code, scene beat, and concise title from Mahabharata Application."""
    if not app_text:
        return "SERIES_BANK", "Reference Study", "Stage 2 Visual Reference"
    m_ep = re.search(r"\b(S\d+E\d+|EP\d+|Day\s+\d+)\b", app_text, re.IGNORECASE)
    episode = m_ep.group(1).upper().replace(" ", "_") if m_ep else "SERIES_BANK"
    clean = re.sub(r"\s+", " ", app_text).strip().rstrip(".")
    head_split = re.split(r"\s+[—–-]\s+|\.\s+", clean, maxsplit=1)
    title_raw = head_split[0] if head_split else clean
    scene = head_split[1][:90] if len(head_split) > 1 else clean[:90]
    title = title_raw[:85]
    return episode, scene, title


def infer_required_assets(card: dict[str, str]) -> str:
    """Infer required 3D/VFX asset tags from card text."""
    blob = " ".join(
        [
            card["shot_scale"],
            card["atmosphere"],
            card["visual_style"],
            card["mahabharata_app"],
        ]
    ).lower()
    found: list[str] = []
    for kw, asset in ASSET_KEYWORDS:
        if kw in blob and asset not in found:
            found.append(asset)
    if not found:
        found.append(f"{TAG_TO_CATEGORY.get(card['tag'], 'SCENE_DIRECTION').lower()}_ref_kit")
    return ", ".join(found[:5])


def next_numeric_id(existing_ids: list[str], prefix: str) -> int:
    """Return the next integer suffix after the highest existing prefix-NNNN ID."""
    best = 0
    pat = re.compile(rf"^{re.escape(prefix)}(\d+)$")
    for item in existing_ids:
        m = pat.match((item or "").strip())
        if m:
            best = max(best, int(m.group(1)))
    return best + 1


def read_csv_rows(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    """Read a UTF-8-SIG CSV preserving exact column order."""
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = list(reader.fieldnames or [])
        rows = list(reader)
    return fieldnames, rows


def write_csv_rows(path: Path, fieldnames: list[str], rows: list[dict[str, str]]) -> None:
    """Write rows back as UTF-8 with BOM and CRLF line endings."""
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\r\n")
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    ref_path = LIB_DIR / "01_references.csv"
    card_path = LIB_DIR / "02_analysis_cards.csv"
    con_path = LIB_DIR / "03_concepts.csv"

    ref_fields, ref_rows = read_csv_rows(ref_path)
    card_fields, card_rows = read_csv_rows(card_path)
    con_fields, con_rows = read_csv_rows(con_path)

    refs_by_code: dict[str, dict[str, str]] = {}
    for r in ref_rows:
        sc = extract_shortcode(r.get("instagram_url", ""))
        if sc and sc not in refs_by_code:
            refs_by_code[sc] = r

    existing_card_ids = {r["reference_id"] for r in card_rows if r.get("reference_id")}
    next_ref_num = next_numeric_id([r.get("reference_id", "") for r in ref_rows], "REF-")
    next_con_num = next_numeric_id([r.get("concept_id", "") for r in con_rows], "CON-")

    md_cards = parse_stage2_markdown()
    refs_added = 0
    refs_updated = 0
    cards_added = 0
    concepts_added = 0

    for card in md_cards:
        sc = card["shortcode"]
        ref_row = refs_by_code.get(sc)

        if ref_row is None:
            ref_id = f"REF-{next_ref_num:04d}"
            next_ref_num += 1
            ref_row = {k: "" for k in ref_fields}
            ref_row.update(
                {
                    "reference_id": ref_id,
                    "instagram_url": card["instagram_url"],
                    "creator_username": card["creator"],
                    "saved_collection": "All posts (Stage 2 triage)",
                    "date_added": "2026-11-29",
                    "access_status": "ACCESSIBLE",
                    "primary_category": TAG_TO_CATEGORY.get(card["tag"], "SCENE_DIRECTION"),
                    "secondary_tags": card["tag"],
                    "subject": card["shot_scale"][:140] or card["triage_reason"][:140],
                    "timestamps_reviewed": "Full reel (Stage 2 visual pass)",
                    "analysis_status": "ANALYSED",
                    "priority_score": "4.50" if card["score"] == "3" else "3.50",
                    "mahabharata_scene_idea": card["mahabharata_app"],
                    "notes": f"[{card['source_file']}] {card['creator_specs']} | {card['triage_reason']}".strip(" |"),
                    "rights_notes": "Stage 2 visual cinematography reference — principles only, do not copy IP.",
                    "triage_status": "TRIAGED",
                    "tag": card["tag"],
                    "score": card["score"],
                }
            )
            ref_rows.append(ref_row)
            refs_by_code[sc] = ref_row
            refs_added += 1
        else:
            ref_id = ref_row["reference_id"]
            if ref_id not in existing_card_ids:
                changed = False
                if ref_row.get("analysis_status") != "ANALYSED":
                    ref_row["analysis_status"] = "ANALYSED"
                    changed = True
                if not ref_row.get("creator_username") and card["creator"]:
                    ref_row["creator_username"] = card["creator"]
                    changed = True
                if not ref_row.get("priority_score"):
                    ref_row["priority_score"] = "4.50" if card["score"] == "3" else "3.50"
                    changed = True
                if card["mahabharata_app"] and (
                    not ref_row.get("mahabharata_scene_idea")
                    or ref_row.get("mahabharata_scene_idea") == "Kurukshetra & Hastinapur UE5 / Blender pipeline"
                ):
                    ref_row["mahabharata_scene_idea"] = card["mahabharata_app"]
                    changed = True
                if card["shot_scale"] and (
                    not ref_row.get("subject")
                    or ref_row.get("subject") == "3D environment / tool pipeline study"
                ):
                    ref_row["subject"] = card["shot_scale"][:140]
                    changed = True
                if not ref_row.get("tag"):
                    ref_row["tag"] = card["tag"]
                    changed = True
                if not ref_row.get("score"):
                    ref_row["score"] = card["score"]
                    changed = True
                if not ref_row.get("triage_status"):
                    ref_row["triage_status"] = "TRIAGED"
                    changed = True
                if changed:
                    refs_updated += 1

        if ref_id in existing_card_ids:
            continue

        cam_angle, cam_move = split_camera(card["camera_motion"])
        blender_tasks, unreal_tasks = derive_pipeline_tasks(card["tag"], card)
        visible_action = f"{card['shot_scale']} — {card['visual_style']}".strip(" —")

        card_rows.append(
            {
                "reference_id": ref_id,
                "visible_action": visible_action,
                "shot_scale": card["shot_scale"],
                "camera_angle": cam_angle,
                "camera_movement": cam_move,
                "composition": f"{card['shot_scale']}; {card['visual_style']}".strip("; "),
                "lighting": card["lighting"],
                "palette": card["palette"],
                "atmosphere": card["atmosphere"],
                "subject_motion": card["camera_motion"],
                "emotional_effect": card["atmosphere"],
                "blender_tasks": blender_tasks,
                "unreal_tasks": unreal_tasks,
                "three_original_scene_uses": card["mahabharata_app"],
                "difficulty_1_to_5": "4" if card["tag"] in {"FX", "RIGGING"} else "3",
                "reusability_1_to_5": "5" if card["score"] == "3" else "4",
                "feasibility_1_to_5": "4",
                "originality_cautions": "Principles only (Stage 2 reference study); do not copy third-party IP, watermarks, or exact likenesses.",
                "reviewer": f"Antigravity ({card['source_file']})",
                "review_date": "2026-11-29",
            }
        )
        existing_card_ids.add(ref_id)
        cards_added += 1

        con_id = f"CON-{next_con_num:04d}"
        next_con_num += 1
        episode, scene, title = extract_episode_scene(card["mahabharata_app"])
        con_rows.append(
            {
                "concept_id": con_id,
                "source_reference_ids": ref_id,
                "concept_title": title,
                "episode": episode,
                "scene": scene,
                "original_shot_description": visible_action,
                "story_purpose": f"{card['atmosphere']} — {card['mahabharata_app']}".strip(" —"),
                "camera_plan": card["camera_motion"],
                "animation_requirements": f"[{card['tag']}] {card['shot_scale']}",
                "lighting_plan": f"{card['lighting']} | Palette: {card['palette']}".strip(" |"),
                "vfx_requirements": f"{card['atmosphere']} | Style: {card['visual_style']}".strip(" |"),
                "required_assets": infer_required_assets(card),
                "originality_review": "APPROVED_PRINCIPLES_ONLY",
                "approval_status": "DRAFT",
            }
        )
        concepts_added += 1

    write_csv_rows(ref_path, ref_fields, ref_rows)
    write_csv_rows(card_path, card_fields, card_rows)
    write_csv_rows(con_path, con_fields, con_rows)

    print(
        f"Parsed MD cards: {len(md_cards)} | "
        f"01_references (+{refs_added} added, {refs_updated} updated, total={len(ref_rows)}) | "
        f"02_analysis_cards (+{cards_added} added, total={len(card_rows)}) | "
        f"03_concepts (+{concepts_added} added, total={len(con_rows)})"
    )


if __name__ == "__main__":
    main()
