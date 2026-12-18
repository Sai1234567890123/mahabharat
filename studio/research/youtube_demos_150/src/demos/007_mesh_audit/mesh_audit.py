"""Audit meshes the way Blender Guru checked AI-made 3D. Blender 5.x, headless.
blender -b [file.blend] -P mesh_audit.py -- --out <dir> [--glb file.glb] [--tex 2048] [--min-texel 1024] [--checker] [--facing-blocks]
Not run here (no Blender in the study container)."""
import bpy, bmesh, sys, os, csv, argparse, math
from collections import Counter
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--out", default="//audit"); ap.add_argument("--glb", default="")
ap.add_argument("--tex", type=int, default=2048); ap.add_argument("--min-texel", type=float, default=1024)
ap.add_argument("--checker", action="store_true"); ap.add_argument("--facing-blocks", action="store_true")
a = ap.parse_args(argv)
out = bpy.path.abspath(a.out); os.makedirs(out, exist_ok=True)

if a.glb:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=a.glb)

def uv_stats(me, mw):
    """UV coverage (sum of UV triangle areas, ignores overlap, so stacked mirrors count twice) and
    texel density = sqrt(uv_area * tex^2 / world_area)."""
    if not me.uv_layers: return 0.0, 0.0
    bm = bmesh.new(); bm.from_mesh(me); bm.transform(mw)
    uv = bm.loops.layers.uv.active
    uv_area = world_area = 0.0
    for f in bm.faces:
        world_area += f.calc_area()
        pts = [l[uv].uv for l in f.loops]
        for i in range(1, len(pts) - 1):  # fan triangulation
            (x0, y0), (x1, y1), (x2, y2) = pts[0], pts[i], pts[i + 1]
            uv_area += abs((x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)) / 2
    bm.free()
    texel = math.sqrt(uv_area * a.tex * a.tex / world_area) if world_area > 0 else 0
    return min(uv_area, 1.0), texel

def inward_share(me, mw):
    """Share of faces whose normal points toward the object's bounding-box centre: a rough flipped-normal flag
    (works for closed, roughly convex props; read it as a hint for organic meshes)."""
    if not me.polygons: return 0.0
    centre = mw @ (sum((Vector(c) for c in ob.bound_box), Vector()) / 8)
    n3 = mw.to_3x3()
    inward = sum(1 for p in me.polygons if (n3 @ p.normal).dot((mw @ p.center) - centre) < 0)
    return inward / len(me.polygons)

users = Counter(o.data.name for o in bpy.data.objects if o.type == "MESH")
sigs = Counter((len(o.data.vertices), len(o.data.polygons)) for o in bpy.data.objects if o.type == "MESH")
rows = []
for ob in [o for o in bpy.data.objects if o.type == "MESH"]:
    me, mw = ob.data, ob.matrix_world
    cov, texel = uv_stats(me, mw)
    inward = inward_share(me, mw)
    bevel = max((m.segments for m in ob.modifiers if m.type == "BEVEL"), default=0)
    low_z = min((mw @ Vector(c)).z for c in ob.bound_box)
    flags = []
    if me.uv_layers and cov < 0.70: flags.append("LOW_UV")
    if me.uv_layers and texel < a.min_texel: flags.append("LOW_TEXEL")
    if inward > 0.10: flags.append("FLIPPED?")
    if bevel >= 3: flags.append("BEVEL_WASTE")
    if 0.02 < low_z < 0.5 and ob.dimensions.z < 2.0: flags.append("FLOATING?")
    if users[me.name] == 1 and sigs[(len(me.vertices), len(me.polygons))] > 1 and len(me.vertices) > 50:
        flags.append("NOT_INSTANCED")
    rows.append([ob.name, len(me.polygons), users[me.name], round(cov, 3), round(texel), round(inward, 3), bevel, round(low_z, 3), " ".join(flags)])

with open(os.path.join(out, "mesh_audit.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["object", "faces", "data_users", "uv_coverage", "texel_px_per_m", "inward_faces", "bevel_segments", "lowest_z", "flags"])
    w.writerows(rows)
print("audited", len(rows), "meshes ->", os.path.join(out, "mesh_audit.csv"))

if a.checker:  # UV checker on every mesh, like the 8K grid test in the video
    img = bpy.data.images.new("AUDIT_checker", a.tex, a.tex); img.generated_type = "COLOR_GRID"
    m = bpy.data.materials.new("AUDIT_checker"); m.use_nodes = True
    t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = img
    m.node_tree.links.new(t.outputs[0], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    for ob in [o for o in bpy.data.objects if o.type == "MESH"]:
        ob.data.materials.clear(); ob.data.materials.append(m)

if a.facing_blocks:  # 0.45 x 0.3 x 1.7 m stand-ins: front (-Y) red, left (-X) green, everything else black
    cols = {"red": (0.8, 0.05, 0.05, 1), "green": (0.2, 0.8, 0.1, 1), "black": (0.02, 0.02, 0.02, 1)}
    mats = {}
    for k, c in cols.items():
        mats[k] = bpy.data.materials.new(f"FACING_{k}"); mats[k].diffuse_color = c
    for i in range(3):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(i * 1.2 - 1.2, 0, 0.85)); b = bpy.context.object
        b.name = f"STANDIN_facing_{i+1}"; b.scale = (0.45, 0.3, 1.7)
        for k in ("red", "green", "black"): b.data.materials.append(mats[k])
        for p in b.data.polygons:
            p.material_index = 0 if p.normal.y < -0.9 else 1 if p.normal.x < -0.9 else 2

if a.checker or a.facing_blocks:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "audit_preview.blend"))
