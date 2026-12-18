"""Semantic labels + validation report for a set .blend, the 'agent-ready scene' idea from study 031 (NVIDIA demo).
Blender 5.x, headless:
  blender -b world/hermitage/hermitage_set.blend -P semantic_labels.py -- [--out //scene_manifest.json] [--usd //hermitage_labelled.usda] [--save]
1 Labels every object with custom properties: sem_class, sem_zone, shots (which CAM_Sxx see it), licence_hint.
2 Validates like the agent in the video: unlabelled objects, no material, unapplied scale, repeated meshes that
  are not instanced (same vertex count + name stem), lights without a 'motivation' note, cameras missing from shots.json.
3 Writes a JSON manifest an agent (Claude crew) can read instead of opening Blender; optional USD export keeps the
  labels as custom properties. --save writes the labels back into the .blend (default: do not save).
Not run in the study container (no Blender there)."""
import bpy, sys, os, re, json, argparse
from collections import defaultdict
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--out", default="//scene_manifest.json")
ap.add_argument("--usd", default="")
ap.add_argument("--save", action="store_true")
a = ap.parse_args(argv)
sc = bpy.context.scene

# name keyword -> class; order matters (first hit wins). Extend as sets grow.
RULES = [
    (r"^CAM_", "camera"), (r"flame|smoke|agni|fx_", "fx"), (r"diya|lamp", "prop_light"),
    (r"banyan|tree|root|grass|bush|fern|kusa(?!.*hut)", "vegetation"), (r"deer|chital", "animal"),
    (r"hut|thatch|wall|altar|kunda|plinth", "set_structure"), (r"river|water|bank|terrain|ground|rock", "terrain"),
    (r"talapatra|palm|bhurja|birch|stylus|bowl|kamandalu|board|mat", "prop_hero"),
    (r"standin|mannequin|vyasa|ganesha|brahma", "character"),
]
ZONES = {"vyasa_mat": (-1.45, 0.08), "altar": (0.0, 0.35), "ganesha_mat": (1.45, 0.08), "hut": (-4.9, -2.0),
         "banyan": (-5.2, 5.2)}   # sc01/set_cameras.md

def classify(o):
    if o.type == "LIGHT": return "light"
    if o.type == "CAMERA": return "camera"
    n = o.name.lower()
    for pat, cls in RULES:
        if re.search(pat, n): return cls
    return ""

def zone(o):
    x, y = o.matrix_world.translation.x, o.matrix_world.translation.y
    name, d = min(((k, (x - v[0]) ** 2 + (y - v[1]) ** 2) for k, v in ZONES.items()), key=lambda t: t[1])
    return name if d < 2.5 ** 2 else ("far" if d > 15 ** 2 else "mid")

cams = sorted(o for o in sc.objects if o.type == "CAMERA" and o.name.startswith("CAM_S")), key=lambda o: o.name)
def seen_by(o):
    p = o.matrix_world.translation
    hits = []
    for c in cams:
        v = world_to_camera_view(sc, c, p)
        if 0 <= v.x <= 1 and 0 <= v.y <= 1 and v.z > 0:
            hits.append(c.name[4:7])
    return hits

issues = defaultdict(list)
objs = []
stems = defaultdict(list)
for o in sc.objects:
    cls = classify(o)
    rec = {"name": o.name, "type": o.type, "class": cls or "UNLABELLED", "zone": zone(o),
           "shots": seen_by(o) if o.type in {"MESH", "CURVE", "EMPTY"} else []}
    if o.type == "MESH":
        rec["verts"] = len(o.data.vertices)
        rec["licence_hint"] = "CC0 Poly Haven" if re.search(r"_\d{2}$|polyhaven", o.name.lower()) else "procedural/own (check LICENSES.md)"
        if not o.data.materials or all(m is None for m in o.data.materials):
            issues["no_material"].append(o.name)
        if any(abs(s - 1) > 1e-3 for s in o.scale) and o.data.users == 1:
            issues["unapplied_scale"].append(o.name)
        stems[(re.sub(r"[._]\d+$", "", o.name), len(o.data.vertices))].append(o)
    if o.type == "LIGHT" and not o.get("motivation"):
        issues["light_without_motivation"].append(o.name)
    if not cls:
        issues["unlabelled"].append(o.name)
    # write labels as custom properties (USD export keeps them)
    o["sem_class"] = rec["class"]; o["sem_zone"] = rec["zone"]; o["shots"] = ",".join(rec["shots"])
    objs.append(rec)

for (stem, nv), group in stems.items():
    datas = {g.data.name for g in group}
    if len(group) > 2 and len(datas) == len(group):
        issues["repeated_not_instanced"].append(f"{stem} x{len(group)} ({nv} verts each)")

# cameras vs shots.json, if the repo copy sits next to the .blend's project
shots_json = bpy.path.abspath("//../../studio/episodes/s1e01_the_scribe/sc01/shots.json")
if os.path.exists(shots_json):
    data = json.load(open(shots_json, encoding="utf-8"))
    ids = {s.get("shot") or s.get("id") for s in (data.get("shots", data) if isinstance(data, dict) else data)}
    have = {c.name[4:7] for c in cams}
    for missing in sorted(i for i in ids if i and i not in have):
        issues["shot_without_camera"].append(missing)

report = {"file": bpy.data.filepath, "objects": len(objs), "by_class": {}, "issues": issues, "items": objs}
for r in objs:
    report["by_class"][r["class"]] = report["by_class"].get(r["class"], 0) + 1
out = bpy.path.abspath(a.out)
with open(out, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=1)
print(f"[031] {len(objs)} objects labelled; issues:", {k: len(v) for k, v in issues.items()})
print("[031] manifest", out)

if a.usd:
    bpy.ops.wm.usd_export(filepath=bpy.path.abspath(a.usd), export_custom_properties=True, selected_objects_only=False)
    print("[031] USD with labels", a.usd)
if a.save:
    bpy.ops.wm.save_mainfile()
