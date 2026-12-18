"""Sculpt repair bench for a hero mesh: remeshed copy, symmetry, palette colour attribute (study 013).
Blender 5.x:  blender -b <file.blend> -P sculpt_prep.py -- --object <mesh> [--voxel 0.004] [--out dir/name]
Not run in the study container (no Blender there)."""
import bpy, sys, os, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--object", default="")
ap.add_argument("--voxel", type=float, default=0.004, help="voxel size in metres")
ap.add_argument("--list", action="store_true")
ap.add_argument("--out", default="//repair/hero")
a = ap.parse_args(argv)

meshes = [o for o in bpy.data.objects if o.type == "MESH"]
if a.list or not a.object:
    for o in sorted(meshes, key=lambda o: -len(o.data.vertices)):
        print(f"{o.name:40s} {len(o.data.vertices):>9,d} verts")
    raise SystemExit

GOLD = (0.86, 0.62, 0.25, 1.0)        # bible: gold key
BLUE = (0.22, 0.30, 0.52, 1.0)        # bible: blue shadow

src = bpy.data.objects[a.object]
coll = bpy.data.collections.get("SCULPT_REPAIR") or bpy.data.collections.new("SCULPT_REPAIR")
if coll.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(coll)

# 1. copy with modifiers applied (evaluated mesh), parent and armature dropped
dg = bpy.context.evaluated_depsgraph_get()
me = bpy.data.meshes.new_from_object(src.evaluated_get(dg), depsgraph=dg)
ob = bpy.data.objects.new(src.name + "_SCULPT", me)
ob.matrix_world = src.matrix_world.copy()
coll.objects.link(ob)
src.hide_set(True); src.hide_render = True

# 2. voxel remesh on the copy (even faces for the brushes)
me.remesh_voxel_size = a.voxel
me.remesh_voxel_adaptivity = 0.0
me.use_remesh_fix_poles = True
me.use_remesh_preserve_volume = True
bpy.context.view_layer.objects.active = ob
for o in bpy.context.view_layer.objects:
    o.select_set(o == ob)
bpy.ops.object.voxel_remesh()
bpy.ops.object.shade_smooth()

# 3. sculpt settings: X symmetry on the mesh, Dyntopo relative detail ready (left off)
me.use_mirror_x = True
ts = bpy.context.scene.tool_settings
ts.sculpt.detail_type_method = "RELATIVE"
ts.sculpt.detail_size = 8.0

# 4. palette colour attribute: warm where the surface faces up (key), cool where it faces down (shadow)
attr = me.color_attributes.new("paint", "FLOAT_COLOR", "POINT")
me.color_attributes.active_color = attr
nrm = [v.normal for v in me.vertices]
rot = ob.matrix_world.to_3x3()
for i, n in enumerate(nrm):
    up = max(0.0, min(1.0, ((rot @ n).z + 1.0) * 0.5))
    attr.data[i].color = tuple(BLUE[c] + (GOLD[c] - BLUE[c]) * up for c in range(4))

mat = bpy.data.materials.new(ob.name + "_paint")
mat.use_nodes = True
nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
ca = nt.nodes.new("ShaderNodeVertexColor"); ca.layer_name = "paint"; ca.location = (-300, 200)
nt.links.new(ca.outputs["Color"], bsdf.inputs["Base Color"])
bsdf.inputs["Roughness"].default_value = 0.7
me.materials.clear(); me.materials.append(mat)

# 5. empty mask group for the Shrinkwrap transfer back onto the rigged mesh
if "REPAIR_MASK" not in src.vertex_groups:
    src.vertex_groups.new(name="REPAIR_MASK")

out = bpy.path.abspath(a.out)
os.makedirs(os.path.dirname(out), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=out + "_sculpt.blend", copy=True)
print(f"{ob.name}: {len(me.vertices):,d} verts at {a.voxel*1000:.1f} mm voxels -> {out}_sculpt.blend")
