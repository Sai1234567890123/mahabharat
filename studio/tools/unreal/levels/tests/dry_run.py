"""Dry run of ue_build_levels.py with a stand-in `unreal` module (no Blender, no Unreal needed).

    python3 studio/tools/unreal/levels/tests/dry_run.py [<repo>]

1. Writes a fake export folder from the repo's own layouts and indices, with the same file and mesh names that
   export_kits_fbx.py writes (empty FBX files; only names matter here).
2. Runs ue_build_levels.py against tests/mock_unreal.py.
3. Checks: every world gets its level, every layout instance is placed once, transforms follow the
   Blender-to-Unreal rule, every India pack asset and game prop reaches the gallery, nothing failed.
"""
import json
import math
import os
import runpy
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.abspath(os.path.join(HERE, *[".."] * 5))
SCRIPT = os.path.join(HERE, "..", "ue_build_levels.py")
TITLE = {"exile_camps": "Exile", "hill_kingdoms": "Hill", "mathura": "Mathura", "panchala": "Panchala",
         "vishvarupa": "Vish", "hastinapur": "HST"}
# the committed Hastinapur kit/ has no fg_pier GLB (3 instances); export_kits_fbx.py rebuilds the kit to fill it
KNOWN_GAPS = {"hastinapur": {"fg_pier"}}
WORLDS = ["hastinapur", "mathura", "panchala", "hill_kingdoms", "exile_camps", "vishvarupa"]


def load(p):
    with open(p, encoding="utf8") as f:
        return json.load(f)


def dump(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf8") as f:
        json.dump(d, f)


def touch(p):
    open(p, "wb").close()


def fake_world(out, world):
    src = os.path.join(REPO, "world", "unbuilt_worlds", world)
    lay = load(os.path.join(src, "layout.json"))
    idx = load(os.path.join(src, "world_index.json"))
    kit = os.path.join(out, world, "kit")
    os.makedirs(kit, exist_ok=True)
    sizes = {}
    for p in idx.get("pieces", []):
        sizes[p["name"]] = p.get("size_m", [1, 1, 1])
        sizes["SM_" + p["name"]] = p.get("size_m", [1, 1, 1])
    rows = []
    if world == "hastinapur":
        for r in load(os.path.join(src, "kit", "kit_manifest.json")):
            name = f"SM_HST_{r['piece']}"
            touch(os.path.join(kit, name + ".fbx"))
            rows.append({"name": name, "fbx": name + ".fbx", "piece": r["piece"], "size_m": r["size_m"], "materials": []})
    else:
        for piece in sorted({p["piece"] for p in lay["placements"]}):
            bare = piece[3:] if piece.startswith("SM_") else piece
            name = f"SM_{bare}" if bare.startswith(TITLE[world] + "_") else f"SM_{TITLE[world]}_{bare}"
            touch(os.path.join(kit, name + ".fbx"))
            rows.append({"name": name, "fbx": name + ".fbx", "piece": piece, "size_m": sizes.get(piece, [1, 1, 1]),
                         "materials": ["MAT_Sandstone"]})
    dump(os.path.join(kit, "manifest.json"), {"world": world, "assets": rows,
                                               "materials": {"MAT_Sandstone": {"rgb": [0.7, 0.55, 0.35]}}})
    dump(os.path.join(out, world, "layout.json"), lay)
    dump(os.path.join(out, world, "world_index.json"), idx)
    return lay.get("placements") or lay.get("instances")


def fake_kits(out):
    root = os.path.join(REPO, "studio", "assets", "india_pack")
    kit = os.path.join(out, "india_pack", "kit")
    os.makedirs(kit, exist_ok=True)
    rows = []
    for cat in sorted(os.listdir(root)):
        p = os.path.join(root, cat, "kit_index.json")
        if os.path.exists(p):
            for r in load(p):
                touch(os.path.join(kit, f"SM_{r['name']}.fbx"))
                rows.append({"name": "SM_" + r["name"], "fbx": f"SM_{r['name']}.fbx", "piece": r["name"],
                             "category": cat, "size_m": r["size_m"], "materials": r.get("materials", [])})
    dump(os.path.join(kit, "manifest.json"), {"world": "india_pack", "assets": rows, "materials": {}})
    gp = os.path.join(REPO, "world", "kurukshetra", "game_props")
    kit2 = os.path.join(out, "game_props", "kit")
    os.makedirs(kit2, exist_ok=True)
    props = []
    for d in sorted(os.listdir(gp)):
        if os.path.exists(os.path.join(gp, d, f"SM_{d}.fbx")):
            touch(os.path.join(kit2, f"SM_{d}.fbx"))
            for k in ("BC", "N", "ORM"):
                touch(os.path.join(kit2, f"T_{d}_{k}.png"))
            props.append({"name": f"SM_{d}", "fbx": f"SM_{d}.fbx", "piece": d, "category": "game_props",
                          "size_m": [2, 2, 2], "textures": {k: f"T_{d}_{k}.png" for k in ("BC", "N", "ORM")}})
    dump(os.path.join(kit2, "manifest.json"), {"world": "game_props", "assets": props, "materials": {}})
    return len(rows), len(props)


def main():
    out = tempfile.mkdtemp(prefix="mbl_dry_")
    layouts = {w: fake_world(out, w) for w in WORLDS}
    n_ipk, n_props = fake_kits(out)
    sys.path.insert(0, HERE)
    import mock_unreal
    sys.modules["unreal"] = mock_unreal
    sys.argv = [SCRIPT, out]
    runpy.run_path(SCRIPT, run_name="__main__")
    S = mock_unreal.STATE
    report = load(os.path.join(out, "ue_build_report.json"))
    errors = []
    titles = {"hastinapur": "Hastinapur", "mathura": "Mathura", "panchala": "Panchala", "hill_kingdoms": "HillKingdoms",
              "exile_camps": "ExileCamps", "vishvarupa": "Vishvarupa"}
    for w in WORLDS:
        lvl = f"/Game/Mahabharata/{titles[w]}/L_{titles[w]}"
        if lvl not in S["levels"]:
            errors.append(f"{w}: level not created")
        actors = [a for a in S["actors"] if a.level == lvl]
        inst = sum(len(c.instances) for a in actors for c in a.comps)
        known = KNOWN_GAPS.get(w, set())
        expected = len([p for p in layouts[w] if p["piece"] not in known])
        if inst != expected:
            errors.append(f"{w}: placed {inst} of {expected} instances")
        # transform rule on the first placement of the first piece
        p0 = layouts[w][0]
        a0 = next(a for a in actors if a.comps and a.label.endswith("_" + p0["piece"]))
        t0 = a0.comps[0].instances[0]
        exp = (p0["x"] * 100, -p0["y"] * 100, p0["z"] * 100, -p0.get("yaw", 0.0))
        got = (t0.translation.x, t0.translation.y, t0.translation.z, t0.rotation.rotator().yaw)
        if any(abs(a - b) > 1e-6 for a, b in zip(exp, got)):
            errors.append(f"{w}: transform {got} != {exp}")
        cams = [a for a in actors if "_CAM_" in a.label]
        print(f"{w:14s} level ok, {inst:5d} instances, {len([a for a in actors if a.comps]):3d} piece actors, "
              f"{len(cams)} cameras")
    gal = [a for a in S["actors"] if a.level == "/Game/Mahabharata/Kit/L_KitGallery" and a.mesh is not None]
    if len(gal) != n_ipk + n_props:
        errors.append(f"gallery has {len(gal)} of {n_ipk + n_props}")
    print(f"gallery        {len(gal)} assets ({n_ipk} India pack + {n_props} game props)")
    fails = [r for r in report if r.get("failed") or r.get("error") or
             set(r.get("missing_pieces") or []) - KNOWN_GAPS.get(r.get("world"), set())]
    if fails:
        errors.append(f"report has failures: {fails[:3]}")
    print(f"imports        {len(S['imports'])} (FBX and textures); warnings {len(S['warnings'])}; errors {len(S['errors'])}")
    if S["errors"]:
        errors.extend(S["errors"][:5])
    # re-run must replace, not duplicate, MBL_ actors
    before = len(S["actors"])
    runpy.run_path(SCRIPT, run_name="__main__")
    if len(S["actors"]) != before:
        errors.append(f"re-run changed actor count {before} -> {len(S['actors'])}")
    else:
        print(f"re-run         same {before} actors (old MBL_ actors replaced)")
    print("DRY_RUN", "FAIL" if errors else "PASS")
    for e in errors:
        print("  -", e)
    sys.exit(1 if errors else 0)


main()
