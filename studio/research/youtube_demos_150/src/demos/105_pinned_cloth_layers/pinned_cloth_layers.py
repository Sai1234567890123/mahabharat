"""Study 105 demo: pinned cloth that follows a rig (Dynamic Mesh) + elements rendered at different quality (Blender 5.x).

blender -b <rig.blend> -P pinned_cloth_layers.py -- [--bone NAME] [--frames 1-48] [--out DIR/prefix_]
        [--no-render] [--save FILE.blend]
Never saves over the rig file.
"""
import sys, argparse
import bpy

def _comp_tree(sc, name):
    """Empty compositor tree + output node: Blender 5.x node group, else 4.x scene.node_tree."""
    if hasattr(sc, "compositing_node_group"):
        t = bpy.data.node_groups.new(name, "CompositorNodeTree")
        t.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        sc.compositing_node_group = t
        return t, t.nodes.new("NodeGroupOutput")
    sc.use_nodes = True; t = sc.node_tree; t.nodes.clear()
    return t, t.nodes.new("CompositorNodeComposite")


argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--bone", default="")
ap.add_argument("--frames", default="1-48")
ap.add_argument("--out", default="//demo105/arjuna_")
ap.add_argument("--no-render", action="store_true")
ap.add_argument("--save", default="")
a = ap.parse_args(argv)

scn = bpy.context.scene
f0, f1 = (int(x) for x in a.frames.split("-"))
scn.frame_start, scn.frame_end, scn.render.fps = f0, f1, 24

# --- 1. find the rig and its chest bone ------------------------------------------------------------
rig = next(o for o in scn.objects if o.type == "ARMATURE")
bone = a.bone or next((b.name for b in rig.data.bones if "chest" in b.name.lower()),
                      next(b.name for b in rig.data.bones if "spine" in b.name.lower()))
pb = rig.pose.bones[bone]
head = rig.matrix_world @ pb.head
print(f"[demo105] rig {rig.name}, pin bone {bone}")

# --- 2. uttariya strip, pinned along its top edge --------------------------------------------------
bpy.ops.mesh.primitive_plane_add(size=1, location=(head.x + 0.12, head.y + 0.05, head.z - 0.35))
cloth = bpy.context.active_object
cloth.name = "DEMO105_uttariya"
cloth.scale = (0.22, 1.0, 0.75)           # 22 cm wide, 75 cm long, hanging down the back of the shoulder
cloth.rotation_euler = (1.5708, 0, 0)
bpy.ops.object.transform_apply(scale=True, rotation=True)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.subdivide(number_cuts=18)
bpy.ops.object.mode_set(mode="OBJECT")
top = max(v.co.z for v in cloth.data.vertices)
vg = cloth.vertex_groups.new(name="PIN")
vg.add([v.index for v in cloth.data.vertices if v.co.z > top - 0.03], 1.0, "REPLACE")   # top row only
# follow the chest bone (video: cape pinned, body animated, Dynamic Mesh so the sim follows)
cloth.parent, cloth.parent_type, cloth.parent_bone = rig, "BONE", bone
cloth.matrix_parent_inverse = (rig.matrix_world @ pb.matrix).inverted()
mod = cloth.modifiers.new("Cloth", "CLOTH")
st = mod.settings
st.vertex_group_mass = "PIN"              # Shape > Pin Group
st.quality = 6
st.mass = 0.15                            # light cotton
if hasattr(st, "use_dynamic_mesh"):
    st.use_dynamic_mesh = True            # Shape > Dynamic Mesh: the video's key fix
mod.collision_settings.use_self_collision = True
mod.point_cache.frame_start, mod.point_cache.frame_end = f0, f1
for o in scn.objects:                     # body collides, so the cloth does not pass through the torso
    if o.type == "MESH" and o.parent == rig and o != cloth:
        o.modifiers.new("Collision", "COLLISION")

bpy.ops.object.effector_add(type="WIND", location=(head.x + 1.5, head.y, head.z))
wind = bpy.context.active_object
wind.rotation_euler = (0, -1.5708, 0)     # blow toward frame left (-X)
wind.field.strength, wind.field.noise = 2.5, 0.8

# --- 3. breathing loop on the chest bone (2 s) -----------------------------------------------------
for f, s in ((f0, 1.0), (f0 + 24, 1.015), (f1, 1.0)):
    pb.scale = (s, s, s)
    pb.keyframe_insert("scale", frame=f)

# --- 4. layers: CHAR, HAZE (cheap), BG -------------------------------------------------------------
haze_coll = bpy.data.collections.new("HAZE"); scn.collection.children.link(haze_coll)
bpy.ops.mesh.primitive_cube_add(size=1, location=(head.x, head.y + 6, head.z))
haze = bpy.context.active_object; haze.name = "DEMO105_haze"; haze.scale = (12, 2, 4)
for c in haze.users_collection: c.objects.unlink(haze)
haze_coll.objects.link(haze)
mat = bpy.data.materials.new("DEMO105_haze_mat"); mat.use_nodes = True
nt = mat.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"])
vol = nt.nodes.new("ShaderNodeVolumePrincipled")
vol.inputs["Density"].default_value = 0.06
vol.inputs["Color"].default_value = (0.85, 0.72, 0.5, 1)      # battle haze, gold-grey
nt.links.new(vol.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
haze.data.materials.append(mat)
bg_coll = bpy.data.collections.get("BG")

base = scn.view_layers[0]; base.name = "CHAR"
haze_layer = scn.view_layers.new("HAZE")
bg_layer = scn.view_layers.new("BG") if bg_coll else None
def exclude(layer, keep):
    for lc in layer.layer_collection.children:
        lc.exclude = lc.name not in keep
exclude(haze_layer, {"HAZE"})
for lc in base.layer_collection.children:
    if lc.name in {"HAZE", "BG"}: lc.exclude = True
if bg_layer: exclude(bg_layer, {"BG"})
for layer in scn.view_layers:
    layer.use_pass_combined = True
if hasattr(scn.eevee, "taa_render_samples"):
    scn.eevee.taa_render_samples = 32     # character quality; the haze is soft so blur hides its noise

# --- 5. compositor: BG blur -> + haze -> + char -> grade --------------------------------------------
tree, out = _comp_tree(scn, "D105_comp")
N = tree.nodes; L = tree.links
def rl(name):
    n = N.new("CompositorNodeRLayers"); n.layer = name; return n
char, hz = rl("CHAR"), rl("HAZE")
blur_h = N.new("CompositorNodeBlur"); blur_h.size_x = blur_h.size_y = 12    # soft smoke, like his denoised VDB
L.new(hz.outputs["Image"], blur_h.inputs["Image"])
under = blur_h
if bg_layer:
    bgn = rl("BG")
    blur_bg = N.new("CompositorNodeBlur"); blur_bg.size_x = blur_bg.size_y = 6  # out-of-focus city/plate
    L.new(bgn.outputs["Image"], blur_bg.inputs["Image"])
    ov0 = N.new("CompositorNodeAlphaOver")
    L.new(blur_bg.outputs[0], ov0.inputs[1]); L.new(blur_h.outputs[0], ov0.inputs[2])
    under = ov0
ov = N.new("CompositorNodeAlphaOver")
L.new(under.outputs[0], ov.inputs[1]); L.new(char.outputs["Image"], ov.inputs[2])
grade = N.new("CompositorNodeColorBalance")    # gold key, blue shadow (bible look)
grade.correction_method = "LIFT_GAMMA_GAIN"
grade.lift = (0.92, 0.96, 1.08); grade.gain = (1.08, 1.0, 0.88)
L.new(ov.outputs[0], grade.inputs["Image"]); L.new(grade.outputs[0], out.inputs["Image"])

# --- 6. bake + render -------------------------------------------------------------------------------
with bpy.context.temp_override(scene=scn, point_cache=mod.point_cache):
    bpy.ops.ptcache.bake(bake=True)
if not a.no_render:
    scn.render.resolution_x, scn.render.resolution_y = 960, 540
    scn.render.image_settings.file_format = "PNG"
    scn.render.filepath = a.out
    bpy.ops.render.render(animation=True)
if a.save:
    bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath(a.save), copy=True)
print("[demo105] done")
