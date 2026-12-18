"""Study 149 demo: AI high-poly -> low-poly + baked normal / AO / base colour (Blender 5.x, Cycles, headless).

blender hero.blend -b -P bake_high_to_low.py -- --obj ARJUNA_body --faces 12000 --size 2048 --out bake --save low.blend
"""
import os
import sys

import bpy

a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def opt(name, default):
    return type(default)(a[a.index(name) + 1]) if name in a else default


OBJ = opt("--obj", "")
FACES = opt("--faces", 12000)
SIZE = opt("--size", 2048)
EXTRUSION = opt("--extrusion", 0.06)
OUT = opt("--out", "bake")
SAVE = opt("--save", "")
if SAVE and os.path.abspath(SAVE) == os.path.abspath(bpy.data.filepath):
    sys.exit("refusing to overwrite the input (folder law 1)")
os.makedirs(OUT, exist_ok=True)

sc = bpy.context.scene
high = bpy.data.objects[OBJ] if OBJ else max((o for o in sc.objects if o.type == "MESH"), key=lambda o: len(o.data.vertices))
base = high.name
high.name = base + "_high"


def activate(o):
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o


# 1 low poly copy, no armature (bake in rest pose)
low = high.copy()
low.data = high.data.copy()
low.name = base + "_low"
sc.collection.objects.link(low)
for m in list(low.modifiers):
    low.modifiers.remove(m)
if low.data.shape_keys:
    activate(low)
    bpy.ops.object.shape_key_remove(all=True)
activate(low)
n0 = len(low.data.polygons)
try:
    bpy.ops.object.quadriflow_remesh(target_faces=FACES, use_preserve_sharp=True, use_mesh_symmetry=True)
except RuntimeError as e:                     # Quadriflow fails on non-manifold TRELLIS meshes: fall back
    print("[d149] quadriflow failed, decimating:", e)
if len(low.data.polygons) > FACES * 1.5:      # it can also cancel without raising (seen in 5.3): decimate then
    print("[d149] quadriflow left", len(low.data.polygons), "faces, decimating")
    dec = low.modifiers.new("dec", "DECIMATE")
    dec.ratio = min(1.0, FACES / max(1, len(low.data.polygons)))
    bpy.ops.object.modifier_apply(modifier=dec.name)
print(f"[d149] low: {len(low.data.polygons)} faces (high {len(high.data.polygons)})")

# 2 UVs
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.004)
bpy.ops.uv.pack_islands(margin=0.004)
bpy.ops.object.mode_set(mode="OBJECT")
low.data.uv_layers.active.name = "UVMap"

# 3 material with three bake targets
mat = bpy.data.materials.new(base + "_low_mat")
mat.use_nodes = True
nt = mat.node_tree
bsdf = nt.nodes["Principled BSDF"]
low.data.materials.clear()
low.data.materials.append(mat)
imgs = {}
for i, kind in enumerate(("normal", "ao", "color")):
    img = bpy.data.images.new(f"{base}_{kind}", SIZE, SIZE, alpha=False, float_buffer=(kind == "normal"))
    if kind != "color":
        img.colorspace_settings.name = "Non-Color"
    n = nt.nodes.new("ShaderNodeTexImage")
    n.image, n.location = img, (-700, 300 - 300 * i)
    imgs[kind] = (img, n)

# 4 bake, selected (high) to active (low)
sc.render.engine = "CYCLES"
sc.cycles.samples = 64
bk = sc.render.bake
bk.use_selected_to_active = True
bk.cage_extrusion = EXTRUSION
bk.max_ray_distance = 0.1
bk.margin = 8
high.hide_render = False
high.hide_set(False)
bpy.ops.object.select_all(action="DESELECT")
high.select_set(True)
low.select_set(True)
bpy.context.view_layer.objects.active = low
for kind, btype in (("normal", "NORMAL"), ("ao", "AO"), ("color", "DIFFUSE")):
    img, node = imgs[kind]
    nt.nodes.active = node
    if btype == "DIFFUSE":
        bk.use_pass_direct = bk.use_pass_indirect = False
        bk.use_pass_color = True
    if btype == "NORMAL":
        bpy.ops.object.bake(type=btype, normal_space="TANGENT")
    else:
        bpy.ops.object.bake(type=btype)
    img.filepath_raw = os.path.abspath(os.path.join(OUT, f"{base}_{kind}.png"))
    img.file_format = "PNG"
    img.save()
    print("[d149] baked", img.filepath_raw)

# 5 wire maps: colour x AO into base colour, normal through a Normal Map node
mul = nt.nodes.new("ShaderNodeMix")
mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
mul.inputs["Factor"].default_value = 0.6
nt.links.new(imgs["color"][1].outputs["Color"], mul.inputs["A"])
nt.links.new(imgs["ao"][1].outputs["Color"], mul.inputs["B"])
nt.links.new(mul.outputs["Result"], bsdf.inputs["Base Color"])
nm = nt.nodes.new("ShaderNodeNormalMap")
nt.links.new(imgs["normal"][1].outputs["Color"], nm.inputs["Color"])
nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
high.hide_set(True)
high.hide_render = True

if SAVE:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(SAVE))
    print("[d149] saved", SAVE)
