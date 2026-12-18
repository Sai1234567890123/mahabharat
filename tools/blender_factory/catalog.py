"""Build the unified 722-target manifest (392 CON-* concepts + 330 REF-* reels) from library_cache."""

from __future__ import annotations

import csv
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
CACHE = ROOT / "work" / "library_cache"
SHEETS_DIR = ROOT / "work" / "contact_sheets"
OUT_MANIFEST = ROOT / "work" / "blender_factory_out" / "manifest.json"


def load_csv(path: pathlib.Path, key_col: str) -> dict[str, dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return {row[key_col].strip(): row for row in csv.DictReader(f) if row.get(key_col)}


def find_contact_sheets() -> dict[str, pathlib.Path]:
    mapping: dict[str, pathlib.Path] = {}
    if not SHEETS_DIR.exists():
        return mapping
    for p in sorted(SHEETS_DIR.glob("REF-*.jpg")):
        ref_id = p.name.split("_", 1)[0]
        mapping[ref_id] = p
    return mapping


def build_manifest() -> dict:
    concepts = load_csv(CACHE / "03_concepts.csv", "concept_id")
    cards = load_csv(CACHE / "02_analysis_cards.csv", "reference_id")
    matrix = load_csv(CACHE / "07_deep_style_matrix.csv", "reference_id")
    amap = load_csv(CACHE / "08_concept_to_real_asset_map.csv", "concept_id")
    sheets = find_contact_sheets()

    targets: list[dict] = []

    for ref_id in sorted(cards.keys()):
        c = cards[ref_id]
        m = matrix.get(ref_id, {})
        sheet_path = sheets.get(ref_id)
        targets.append({
            "target_id": ref_id,
            "kind": "REEL",
            "reference_id": ref_id,
            "contact_sheet": str(sheet_path.relative_to(ROOT)).replace("\\", "/") if sheet_path else "",
            "art_style_cluster": m.get("art_style_cluster", ""),
            "animation_cluster": m.get("animation_cluster", ""),
            "demo_usefulness": m.get("demo_usefulness_1_to_5", ""),
            "visible_action": c.get("visible_action", ""),
            "shot_scale": c.get("shot_scale", ""),
            "camera_angle": c.get("camera_angle", ""),
            "camera_movement": c.get("camera_movement", ""),
            "composition": c.get("composition", ""),
            "lighting": c.get("lighting", ""),
            "palette": c.get("palette", ""),
            "atmosphere": c.get("atmosphere", ""),
            "subject_motion": c.get("subject_motion", ""),
            "emotional_effect": c.get("emotional_effect", ""),
            "blender_tasks": c.get("blender_tasks", ""),
        })

    for con_id in sorted(concepts.keys()):
        c = concepts[con_id]
        src_refs = [s.strip() for s in c.get("source_reference_ids", "").split(",") if s.strip()]
        primary_ref = src_refs[0] if src_refs else ""
        sheet_path = sheets.get(primary_ref)
        a = amap.get(con_id, {})
        m = matrix.get(primary_ref, {})
        targets.append({
            "target_id": con_id,
            "kind": "CONCEPT",
            "concept_id": con_id,
            "source_reference_ids": src_refs,
            "primary_reference_id": primary_ref,
            "contact_sheet": str(sheet_path.relative_to(ROOT)).replace("\\", "/") if sheet_path else "",
            "concept_title": c.get("concept_title", ""),
            "episode": c.get("episode", ""),
            "scene": c.get("scene", ""),
            "original_shot_description": c.get("original_shot_description", ""),
            "story_purpose": c.get("story_purpose", ""),
            "camera_plan": c.get("camera_plan", ""),
            "animation_requirements": c.get("animation_requirements", ""),
            "lighting_plan": c.get("lighting_plan", ""),
            "vfx_requirements": c.get("vfx_requirements", ""),
            "required_assets": c.get("required_assets", ""),
            "art_style_cluster": a.get("art_style_cluster") or m.get("art_style_cluster", ""),
            "animation_cluster": a.get("animation_cluster") or m.get("animation_cluster", ""),
            "matched_ue5_world": a.get("matched_ue5_world", ""),
            "matched_ue5_real_meshes": a.get("matched_ue5_real_meshes", ""),
            "matched_blender_local_assets": a.get("matched_blender_local_assets", ""),
        })

    OUT_MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "counts": {
            "reels": len(cards),
            "concepts": len(concepts),
            "total": len(targets),
            "contact_sheets_found": len(sheets),
        },
        "targets": targets,
    }
    OUT_MANIFEST.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return payload


if __name__ == "__main__":
    data = build_manifest()
    print("Manifest built:", json.dumps(data["counts"]))
    if "--print-pilot" in sys.argv:
        pilot_ids = {f"CON-{i:04d}" for i in range(1, 6)} | {f"REF-{i:04d}" for i in range(1, 6)}
        for t in data["targets"]:
            if t["target_id"] in pilot_ids:
                print("\n---", t["target_id"], "---")
                print(json.dumps(t, indent=2, ensure_ascii=False))
