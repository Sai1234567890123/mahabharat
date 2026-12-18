"""Study 063 demo: headless asset check for agent loops (size, tris, manifold, UVs, transforms) + 3-view sheet.
blender -b file.blend -P asset_check.py -- --object NAME --expect-height 0.22 --tri-budget 8000 --out DIR"""
import bpy, bmesh, sys, os, json, math, argparse
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--object", required=True)
ap.add_argument("--expect-height", type=float, default=0.0)
ap.add_argument("--tolerance", type=float, default=0.15)       # 15 % size tolerance
ap.add_argument("--tri-budget", type=int, default=10000)
ap.add_argument("--out", default="asset_check")
a = ap.parse_args(argv)
os.makedirs(a.out, exist_ok=True)
sc = bpy.context.scene
root = bpy.data.objects[a.object]
objs = [root] + [c for c in root.children_recursive if c.type == "MESH"]
meshes = [o for o in objs if o.type == "MESH"]
dg = bpy.context.evaluated_depsgraph_get()

rep = {"object": a.object}
pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
rep["height_m"] = round(hi.z - lo.z, 4)
rep["footprint_m"] = [round(hi.x - lo.x, 4), round(hi.y - lo.y, 4)]
if a.expect_height:
    rep["height_ok"] = abs(rep["height_m"] - a.expect_height) <= a.expect_height * a.tolerance
tris = nm = 0
no_uv, untextured = [], []
for o in meshes:
    me = o.evaluated_get(dg).to_mesh()
    bm = bmesh.new(); bm.from_mesh(me)
    tris += sum(len(f.verts) - 2 for f in bm.faces)
    nm += sum(1 for e in bm.edges if not e.is_manifold)
    bm.free(); o.evaluated_get(dg).to_mesh_clear()
    if not o.data.uv_layers:
        no_uv.append(o.name)
    for s in o.material_slots:
        m = s.material
        if m and m.use_nodes and not any(n.type == "TEX_IMAGE" for n in m.node_tree.nodes):
            untextured.append(m.name)
rep.update(tris=tris, tris_ok=tris <= a.tri_budget, non_manifold=nm, no_uv=no_uv,
           untextured_materials=sorted(set(untextured)))
rep["transforms_applied"] = all(
    all(abs(v - 1) < 1e-4 for v in o.scale) and all(abs(v) < 1e-4 for v in o.rotation_euler) for o in meshes)
rep["origin_on_ground"] = abs(root.matrix_world.translation.z - lo.z) < 0.01
rep["pass"] = all([rep.get("height_ok", True), rep["tris_ok"], nm == 0, not no_uv, rep["transforms_applied"]])

# 3-view sheet: isolate the asset in a temporary scene, gold key + blue world
tmp = bpy.data.scenes.new("ASSET_CHECK")
for o in objs:
    tmp.collection.objects.link(o)
sun = bpy.data.objects.new("chk_key", bpy.data.lights.new("chk_key", "SUN"))
sun.data.energy, sun.data.color = 4.0, (1.0, 0.82, 0.55)
sun.rotation_euler = (math.radians(50), 0, math.radians(-35))
tmp.collection.objects.link(sun)
w = bpy.data.worlds.new("chk_world"); w.use_nodes = True; tmp.world = w
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.2, 0.26, 0.48, 1)
cam = bpy.data.objects.new("chk_cam", bpy.data.cameras.new("chk_cam")); tmp.collection.objects.link(cam)
cam.data.type = "ORTHO"; size = max((hi - lo).length, 0.01); cam.data.ortho_scale = size * 1.1
tmp.camera = cam
engines = {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
tmp.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
tmp.render.resolution_x = tmp.render.resolution_y = 512
centre = (lo + hi) / 2
views = {"front": Vector((0, -1, 0.15)), "three_quarter": Vector((0.7, -0.7, 0.45)), "top": Vector((0, -0.01, 1))}
paths = []
for name, d in views.items():
    cam.location = centre + d.normalized() * size * 3
    cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()
    p = os.path.join(a.out, f"view_{name}.png"); tmp.render.filepath = p
    bpy.context.window_manager  # keep context alive in background
    bpy.ops.render.render(write_still=True, scene=tmp.name)
    paths.append(p)
sheet = bpy.data.images.new("check_sheet", 512 * 3, 512)
px = [0.0] * (512 * 3 * 512 * 4)
for i, p in enumerate(paths):
    src = list(bpy.data.images.load(p).pixels)
    for y in range(512):
        s = (y * 512 * 3 + i * 512) * 4
        px[s:s + 512 * 4] = src[y * 512 * 4:(y + 1) * 512 * 4]
sheet.pixels = px
sheet.filepath_raw = os.path.join(a.out, "check_sheet.png"); sheet.file_format = "PNG"; sheet.save()
json.dump(rep, open(os.path.join(a.out, "report.json"), "w"), indent=2)
print(json.dumps(rep, indent=2))
