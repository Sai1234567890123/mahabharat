"""Wrap a dense TRELLIS head onto our shared base-head topology, keep base keys, bake albedo to base UV (study 129). Blender 5.x.
blender -b -P wrap_to_base.py -- --dense head.glb --base BASE_head.blend --landmarks lm.json --out out_prefix"""
import bpy, json, os, sys, argparse
import numpy as np
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--dense", required=True); ap.add_argument("--base", required=True)
ap.add_argument("--landmarks", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--res", type=int, default=2048)
a = ap.parse_args(argv)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# load the dense head
if a.dense.lower().endswith((".glb", ".gltf")):
    bpy.ops.import_scene.gltf(filepath=a.dense)
    dense = max((o for o in sc.objects if o.type == "MESH"), key=lambda o: len(o.data.vertices))
else:
    with bpy.data.libraries.load(a.dense) as (src, dst):
        dst.objects = src.objects
    dense = max((o for o in dst.objects if o and o.type == "MESH"), key=lambda o: len(o.data.vertices))
    sc.collection.objects.link(dense)
dense.name = "DENSE_head"

# load the base head (never modified on disk)
with bpy.data.libraries.load(a.base) as (src, dst):
    dst.objects = [n for n in src.objects if n == "BASE_head"]
base = dst.objects[0].copy(); base.data = base.data.copy(); sc.collection.objects.link(base)
hero = os.path.basename(a.out); base.name = hero + "_wrapped"

# 1 landmark similarity fit (Umeyama) on 4 points
L = json.load(open(a.landmarks)); s = L.get("scale", 1.0)
e, m = L["eyes"], L["mouth"]
target = np.array([[e["x"], e["y"], e["z"]], [-e["x"], e["y"], e["z"]], [0, m["y"], m["z"]],
                   [0, m["y"] + 0.01, L["face_box"]["zmin"]]], dtype=float)


def group_centre(ob, name):
    g = ob.vertex_groups[name].index
    pts = [ob.matrix_world @ v.co for v in ob.data.vertices if any(x.group == g and x.weight > 0.5 for x in v.groups)]
    return np.array(sum(pts, Vector()) / len(pts))


source = np.array([group_centre(base, n) for n in ("lm_eye_L", "lm_eye_R", "lm_mouth", "lm_chin")])
mu_s, mu_t = source.mean(0), target.mean(0)
S, T = source - mu_s, target - mu_t
U, D, Vt = np.linalg.svd(T.T @ S)
R = U @ np.diag([1, 1, np.sign(np.linalg.det(U @ Vt))]) @ Vt
k = D.sum() / (S ** 2).sum()
t = mu_t - k * R @ mu_s
M = Matrix.Translation(Vector(t)) @ Matrix(np.vstack([np.hstack([k * R, [[0], [0], [0]]]), [0, 0, 0, 1]]).tolist())
base.matrix_world = M @ base.matrix_world

# 2 wrap: shrinkwrap with weaker pull on lip/eye loops, then corrective smooth, applied
sw = base.modifiers.new("wrap", "SHRINKWRAP"); sw.target = dense; sw.wrap_method = "NEAREST_SURFACEPOINT"; sw.offset = 0.0005
if "pin_loops" in base.vertex_groups:
    sw.vertex_group = "pin_loops"; sw.invert_vertex_group = True     # loops pulled less, so lips/eyes stay open
cs = base.modifiers.new("keep_flow", "CORRECTIVE_SMOOTH"); cs.smooth_type = "SIMPLE"; cs.iterations = 6; cs.use_only_smooth = True
bpy.context.view_layer.objects.active = base
keys = base.data.shape_keys
if keys:
    # applying with keys: store each key as a delta, apply on the basis, rebuild keys (shapes stay base-relative)
    deltas = {kb.name: [(kb.data[i].co - keys.reference_key.data[i].co) for i in range(len(kb.data))]
              for kb in keys.key_blocks[1:]}
    base.shape_key_clear()
for mod in ("wrap", "keep_flow"):
    bpy.ops.object.modifier_apply(modifier=mod)
if keys:
    base.shape_key_add(name="Basis")
    for name, d in deltas.items():
        kb = base.shape_key_add(name=name, from_mix=False)
        for i, dv in enumerate(d):
            kb.data[i].co = base.data.vertices[i].co + dv * k   # deltas scale with the fit
print("wrapped:", base.name, len(base.data.vertices), "verts; keys kept:", len(deltas) if keys else 0)

# 3 bake dense colour onto the base UV
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 16
img = bpy.data.images.new(hero + "_albedo", a.res, a.res)
mat = bpy.data.materials.new(hero + "_wrapped"); mat.use_nodes = True
node = mat.node_tree.nodes.new("ShaderNodeTexImage"); node.image = img; mat.node_tree.nodes.active = node
base.data.materials.clear(); base.data.materials.append(mat)
bpy.ops.object.select_all(action="DESELECT"); dense.select_set(True); base.select_set(True)
bpy.context.view_layer.objects.active = base
bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"}, use_selected_to_active=True, cage_extrusion=0.003)
img.filepath_raw = os.path.abspath(a.out + "_albedo_2k.png"); img.file_format = "PNG"; img.save()

os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
bpy.data.objects.remove(dense)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.out + ".blend"))
print("saved", a.out + ".blend")
