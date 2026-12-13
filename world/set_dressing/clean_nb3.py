"""Clean NB3 TRELLIS.2 GLBs for Unreal (Blender 5.3, run headless).

For every id in sizes.csv that has a GLB and is not marked skip:
  import -> join meshes -> merge doubles -> decimate to the triangle budget ->
  scale to real-world size (height or longest side) -> pivot at bottom centre ->
  tidy the material (opaque, no backface cull, textures capped at 2048) ->
  export <out>/<id>.glb and a line in report.json.

blender -b --factory-startup -P clean_nb3.py -- <glb_dir> <sizes.csv> <out_dir> [ids,comma,separated] [--force]
"""
import csv
import json
import os
import sys
import time

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
FORCE = "--force" in argv
argv = [a for a in argv if not a.startswith("--")]
GLB_DIR, SIZES, OUT = argv[0], argv[1], argv[2]
ONLY = set(argv[3].split(",")) if len(argv) > 3 and argv[3] else None
MAX_TEX = 2048
os.makedirs(OUT, exist_ok=True)
REPORT = os.path.join(OUT, "report.json")
report = json.load(open(REPORT)) if os.path.exists(REPORT) else {}


def tri_count(obj):
    return sum(len(p.vertices) - 2 for p in obj.data.polygons)


def clean_one(row, src):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=src)
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if not meshes:
        raise RuntimeError("no mesh in GLB")
    for o in bpy.context.scene.objects:
        o.select_set(o.type == "MESH")
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    # drop empties / parents so the transform can be applied cleanly
    obj.parent = None
    for o in list(bpy.context.scene.objects):
        if o is not obj:
            bpy.data.objects.remove(o, do_unlink=True)
    obj.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    obj.name = obj.data.name = row["id"]

    before = tri_count(obj)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.remove_doubles(threshold=0.0001)
    bpy.ops.object.mode_set(mode="OBJECT")
    budget = int(row["tris"])
    cur = tri_count(obj)
    if cur > budget:
        mod = obj.modifiers.new("dec", "DECIMATE")
        mod.ratio = budget / cur
        mod.use_collapse_triangulate = True
        bpy.ops.object.modifier_apply(modifier=mod.name)
    after = tri_count(obj)

    # real-world size
    bpy.context.view_layer.update()
    dims = obj.dimensions.copy()
    ref = dims.z if row["axis"] == "height" else max(dims)
    s = float(row["size_m"]) / max(ref, 1e-6)
    obj.scale = (s, s, s)
    bpy.ops.object.transform_apply(scale=True)
    # pivot at bottom centre, object at the origin
    vs = [v.co for v in obj.data.vertices]
    mn = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    mx = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
    pivot = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))
    for v in obj.data.vertices:
        v.co -= pivot
    obj.location = (0, 0, 0)
    bpy.ops.object.shade_smooth()

    # materials
    for i, slot in enumerate(obj.material_slots):
        m = slot.material
        if m is None:
            continue
        m.name = f"M_{row['id']}" + (f"_{i}" if i else "")
        try:
            m.surface_render_method = "DITHERED"
        except (AttributeError, TypeError):
            pass
        m.use_backface_culling = False
        if m.node_tree:
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    a = n.inputs.get("Alpha")
                    if a and not a.is_linked:
                        a.default_value = 1.0
                    elif a and a.is_linked:  # TRELLIS alpha is noise on solid props
                        for link in list(a.links):
                            m.node_tree.links.remove(link)
                        a.default_value = 1.0
                if n.type == "TEX_IMAGE" and n.image and max(n.image.size) > MAX_TEX:
                    w, h = n.image.size
                    f = MAX_TEX / max(w, h)
                    n.image.scale(int(w * f), int(h * f))
    dst = os.path.join(OUT, f"{row['id']}.glb")
    bpy.ops.export_scene.gltf(filepath=dst, export_format="GLB", use_selection=False,
                              export_image_format="JPEG", export_jpeg_quality=90,
                              export_yup=True, export_apply=True)
    d = obj.dimensions
    return {"name": row["name"], "sets": row["sets"], "tris_in": before, "tris_out": after,
            "dims_m": [round(d.x, 3), round(d.y, 3), round(d.z, 3)], "mb": round(os.path.getsize(dst) / 1e6, 2)}


rows = list(csv.DictReader(open(SIZES, encoding="utf-8")))
for row in rows:
    rid = row["id"]
    if ONLY and rid not in ONLY:
        continue
    if row["sets"] == "skip" and not ONLY:
        continue
    src = os.path.join(GLB_DIR, f"{rid}_1024.glb")
    if not os.path.exists(src):
        continue
    if rid in report and report[rid].get("ok") and not FORCE:
        continue
    t = time.time()
    try:
        r = clean_one(row, src)
        r["ok"] = True
    except Exception as e:  # keep going; failures are listed in the report
        r = {"ok": False, "error": str(e), "name": row["name"], "sets": row["sets"]}
    r["sec"] = round(time.time() - t, 1)
    report[rid] = r
    json.dump(report, open(REPORT, "w"), indent=1)
    print(f"[NB3] {rid} {r}", flush=True)
print("[NB3] done", flush=True)
