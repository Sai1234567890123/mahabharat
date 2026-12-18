"""Scene render-budget audit (study 022). Read-only: reports, never edits.
Run: blender -b <file.blend> -P scene_budget_audit.py -- --out budget.csv
"""
import bpy, csv, sys, os

MAX_TRIS = 300_000
MAX_TEX = 4096
MAX_SUN = 6.0
MAX_LAMP_W = 2000.0
BIG_AREA_M2 = 4.0

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = argv[argv.index("--out") + 1] if "--out" in argv else os.path.join(bpy.path.abspath("//"), "scene_budget.csv")
warns = []
dg = bpy.context.evaluated_depsgraph_get()


def tri_count(ob):
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    try:
        me.calc_loop_triangles()
        return len(me.loop_triangles), sum(p.area for p in me.polygons) * max(ob.scale) ** 2
    finally:
        ev.to_mesh_clear()


def mat_textures(mat):
    if not mat or not mat.use_nodes:
        return []
    return [n.image for n in mat.node_tree.nodes if n.type == "TEX_IMAGE" and n.image]


def emission(mat):
    if not mat or not mat.use_nodes:
        return 0.0
    best = 0.0
    for n in mat.node_tree.nodes:
        if n.type == "EMISSION":
            best = max(best, n.inputs["Strength"].default_value)
        elif n.type == "BSDF_PRINCIPLED" and "Emission Strength" in n.inputs:
            col = n.inputs["Emission Color"].default_value
            if max(col[:3]) > 0:
                best = max(best, n.inputs["Emission Strength"].default_value)
    return best


rows, total = [], 0
for ob in bpy.context.scene.objects:
    if ob.type != "MESH" or ob.hide_render:
        continue
    tris, area = tri_count(ob)
    total += tris
    mats = [s.material for s in ob.material_slots]
    texs = [im for m in mats for im in mat_textures(m)]
    big = max((max(im.size) for im in texs), default=0)
    em = max((emission(m) for m in mats), default=0.0)
    coll = ob.users_collection[0].name if ob.users_collection else ""
    rows.append([ob.name, coll, tris, len(mats), big, round(em, 2), round(area, 2)])
    if tris > MAX_TRIS:
        warns.append(f"HEAVY {ob.name}: {tris:,} tris (decimate or card)")
    if big > MAX_TEX:
        warns.append(f"TEX {ob.name}: {big}px texture (2k for background)")
    if em > 0 and area > BIG_AREA_M2:
        warns.append(f"EMIT {ob.name}: emission {em} on {area:.1f} m2 (meant?)")

for ob in bpy.context.scene.objects:
    if ob.type != "LIGHT" or ob.hide_render:
        continue
    L = ob.data
    if L.type == "SUN" and L.energy > MAX_SUN:
        warns.append(f"LIGHT {ob.name}: sun strength {L.energy} > {MAX_SUN}")
    elif L.type != "SUN" and L.energy > MAX_LAMP_W:
        warns.append(f"LIGHT {ob.name}: {L.type} {L.energy} W > {MAX_LAMP_W}")

sc = bpy.context.scene
if sc.render.engine == "CYCLES":
    prefs = bpy.context.preferences.addons.get("cycles")
    gpu = prefs and prefs.preferences.compute_device_type not in ("NONE", "")
    if sc.cycles.device == "CPU" and gpu:
        warns.append("CYCLES: scene device is CPU while a GPU backend is set; use GPU")
    warns.append(f"CYCLES: samples {sc.cycles.samples}, denoise {sc.cycles.use_denoising}")
cams = sorted(o.name for o in sc.objects if o.type == "CAMERA")

os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
with open(out, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["object", "collection", "tris", "materials", "max_tex_px", "emission", "area_m2"])
    w.writerows(sorted(rows, key=lambda r: -r[2]))
print(f"[audit] {len(rows)} meshes, {total:,} tris, engine {sc.render.engine}, cameras {len(cams)}")
for x in warns:
    print("[audit] WARN", x)
print("[audit] csv ->", out)
