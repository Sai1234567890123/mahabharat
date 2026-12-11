"""All 722 rebuild targets (392 concepts + 330 reels) with their research text and original image paths.

    python3 targets.py                 # writes targets.json next to this file and prints the agent split
    python3 targets.py --show CON-0007 # prints one target's research brief

Originals are NOT in git: concept frames (our own old EEVEE renders) and the reel contact sheets live on sai's PC
("claude projects/concept-rebuild-originals") and are staged into the cloud at ORIG. Reel frames are third-party:
never commit them, never publish them.
"""
from __future__ import annotations

import csv
import json
import os
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
LIB = HERE.parents[2] / "refs/library"
ORIG = pathlib.Path(os.environ.get("CONCEPT_ORIG", "/mnt/user-data/uploads/concept-rebuild-originals"))
AGENTS = 5


def _rows(name):
    return list(csv.DictReader(open(LIB / name, encoding="utf-8-sig")))


def build_targets():
    sheets = os.listdir(ORIG / "contact_sheets") if (ORIG / "contact_sheets").exists() else []
    matrix = {r["reference_id"]: r for r in _rows("07_deep_style_matrix.csv")}
    amap = {r["concept_id"]: r for r in _rows("08_concept_to_real_asset_map.csv")}
    idx = {r["concept_id"]: r for r in _rows("09_ue5_concept_frames_index.csv")}

    def sheet_for(ref):
        sc = matrix.get(ref, {}).get("shortcode", "")
        for f in sheets:
            if f.startswith(ref + "_") or (sc and (f.startswith("TRIAGE_" + sc + "_") or f.endswith("_" + sc + ".jpg"))):
                return str(ORIG / "contact_sheets" / f)
        return None

    out = []
    for r in _rows("03_concepts.csv"):
        cid = r["concept_id"]
        ref = re.findall(r"REF-\d+", r["source_reference_ids"])[0]
        out.append(dict(id=cid, kind="concept", title=r["concept_title"], ref=ref, aspect="16:9",
                        district=idx.get(cid, {}).get("ue5_district", ""), hero_focus=idx.get(cid, {}).get("hero_focus", ""),
                        art_style=amap.get(cid, {}).get("art_style_cluster", ""),
                        research={k: r[k] for k in ("original_shot_description", "story_purpose", "camera_plan",
                                                    "animation_requirements", "lighting_plan", "vfx_requirements", "required_assets")},
                        style={k: matrix.get(ref, {}).get(k, "") for k in ("art_style", "shot_scale", "camera_angle",
                                                                            "lighting", "palette", "atmosphere", "vfx_elements")},
                        old_frame=str(ORIG / "concept_frames" / f"{cid}.jpg"), ref_sheet=sheet_for(ref)))
    for ref, m in matrix.items():
        out.append(dict(id=ref, kind="reel", title=m.get("mahabharata_application", "")[:120], ref=ref, aspect="9:16",
                        art_style=m.get("art_style_cluster", ""),
                        research={k: m[k] for k in ("art_style", "animation_style", "start_beats", "middle_beats", "end_beats",
                                                    "shot_scale", "camera_angle", "camera_movement", "lighting", "palette",
                                                    "atmosphere", "vfx_elements", "blender_tasks", "mahabharata_application")},
                        ref_sheet=sheet_for(ref)))
    concepts = [t for t in out if t["kind"] == "concept"]
    reels = [t for t in out if t["kind"] == "reel"]
    for i, t in enumerate(concepts):
        t["agent"] = i * AGENTS // len(concepts) + 1
    for i, t in enumerate(reels):
        t["agent"] = i * AGENTS // len(reels) + 1
    return out


def load():
    p = HERE / "targets.json"
    if not p.exists():
        p.write_text(json.dumps(build_targets(), indent=1))
    return {t["id"]: t for t in json.loads(p.read_text())}


if __name__ == "__main__":
    if "--show" in sys.argv:
        print(json.dumps(load()[sys.argv[sys.argv.index("--show") + 1]], indent=1))
        sys.exit()
    ts = build_targets()
    (HERE / "targets.json").write_text(json.dumps(ts, indent=1))
    for a in range(1, AGENTS + 1):
        mine = [t["id"] for t in ts if t["agent"] == a]
        c = [i for i in mine if i.startswith("CON")]; r = [i for i in mine if i.startswith("REF")]
        print(f"agent {a}: {len(c)} concepts {c[0]}..{c[-1]}, {len(r)} reels {r[0]}..{r[-1]}")
    print("missing sheets:", [t["id"] for t in ts if not t["ref_sheet"]])
