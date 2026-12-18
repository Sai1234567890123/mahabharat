"""Study 151 demo: painted ring halo cards for Brahma (sc01 S03 appear, S05 vanish), spin on twos (Blender 5.x).

blender hermitage_set.blend -b -P halo_fx.py -- --tex halo_rings.png --cam CAM_S03_brahma_appears --save out.blend
"""
import math
import os
import sys

import bpy
from mathutils import Vector

def _comp_tree(sc, name):
    """Empty compositor tree + output node: Blender 5.x node group, else 4.x scene.node_tree."""
    if hasattr(sc, "compositing_node_group"):
        t = bpy.data.node_groups.new(name, "CompositorNodeTree")
        t.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        sc.compositing_node_group = t
        return t, t.nodes.new("NodeGroupOutput")
    sc.use_nodes = True; t = sc.node_tree; t.nodes.clear()
    return t, t.nodes.new("CompositorNodeComposite")


a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
arg = lambda n, d=None: a[a.index(n) + 1] if n in a else d
TEX = arg("--tex", "halo_rings.png")
CAM = arg("--cam", "CAM_S03_brahma_appears")
SEAT = arg("--seat", "Brahma_LotusSeat")
SIZE = float(arg("--size", 2.2))                # halo diameter in metres
TURN_S = float(arg("--turn", 8.0))              # seconds per full turn
SAVE = arg("--save")
if SAVE and os.path.abspath(SAVE) == os.path.abspath(bpy.data.filepath):
    sys.exit("refusing to overwrite the input (folder law 1)")

sc = bpy.context.scene
fps = sc.render.fps
deg_per_frame = 360.0 / (TURN_S * fps)

mat = bpy.data.materials.new("M_FX_halo")
mat.use_nodes = True
nt = mat.node_tree
nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial")
tex = nt.nodes.new("ShaderNodeTexImage")
tex.image = bpy.data.images.load(os.path.abspath(TEX), check_existing=True)
emit = nt.nodes.new("ShaderNodeEmission")
emit.inputs["Strength"].default_value = 3.0
transp = nt.nodes.new("ShaderNodeBsdfTransparent")
mix = nt.nodes.new("ShaderNodeMixShader")
fade = nt.nodes.new("ShaderNodeMath")          # alpha x fade value (keyed below)
fade.operation = "MULTIPLY"
fade.name = "fade"
nt.links.new(tex.outputs["Color"], emit.inputs["Color"])
nt.links.new(tex.outputs["Alpha"], fade.inputs[0])
nt.links.new(fade.outputs[0], mix.inputs["Fac"])
nt.links.new(transp.outputs[0], mix.inputs[1])
nt.links.new(emit.outputs[0], mix.inputs[2])
nt.links.new(mix.outputs[0], out.inputs["Surface"])
mat.surface_render_method = "BLENDED"

seat = bpy.data.objects.get(SEAT)
centre = (seat.matrix_world.translation if seat else sc.cursor.location.copy()) + Vector((0, 0.35, SIZE * 0.55))
root = bpy.data.objects.new("FX_halo", None)
sc.collection.objects.link(root)
root.location = centre
cam = bpy.data.objects.get(CAM)
if cam:  # point the root's +Z (the cards' normal) at the shot camera
    root.rotation_euler = (cam.matrix_world.translation - centre).to_track_quat("Z", "Y").to_euler()

for name, tilt, direction in (("FX_halo_front", 0.0, 1), ("FX_halo_tilt", 70.0, -1)):
    bpy.ops.mesh.primitive_circle_add(vertices=48, radius=SIZE / 2, fill_type="TRIFAN")
    card = bpy.context.active_object
    card.name = name
    # planar UVs from local XY so the square texture maps onto the disc
    uv = card.data.uv_layers.new(name="UVMap")
    for loop in card.data.loops:
        co = card.data.vertices[loop.vertex_index].co
        uv.data[loop.index].uv = (co.x / SIZE + 0.5, co.y / SIZE + 0.5)
    card.data.materials.append(mat)
    card.parent = root
    card.location = (0, 0, 0)
    card.rotation_euler = (math.radians(tilt), 0, 0)
    card.visible_shadow = False
    # spin about the card's own Z from the frame number, held for 2 frames (on twos)
    fc = card.driver_add("rotation_euler", 2)
    fc.driver.type = "SCRIPTED"
    fc.driver.expression = f"radians({direction} * (frame // 2) * 2 * {deg_per_frame:.5f})"

# S03 bloom in (12 frames) from frame 1; S05 flare then gone, as separate markers sai can slide
fade_in = nt.nodes["fade"].inputs[1]
for f, v in ((1, 0.0), (13, 1.0)):
    fade_in.default_value = v
    fade_in.keyframe_insert("default_value", frame=f)
emit_s = emit.inputs["Strength"]
end = sc.frame_end
for f, v, e in ((end - 10, 1.0, 3.0), (end - 5, 1.0, 8.0), (end, 0.0, 0.0)):
    fade_in.default_value, emit_s.default_value = v, e
    fade_in.keyframe_insert("default_value", frame=f)
    emit_s.keyframe_insert("default_value", frame=f)
sc.timeline_markers.new("S05_vanish_flare", frame=end - 5)

# compositor glow (his "add a glow later"); keep it gentle
ct, comp = _comp_tree(sc, "D151_glow")
rl = ct.nodes.new("CompositorNodeRLayers")
glare = ct.nodes.new("CompositorNodeGlare")
glare.glare_type = "FOG_GLOW"
glare.threshold = 0.9
ct.links.new(rl.outputs["Image"], glare.inputs["Image"])
ct.links.new(glare.outputs["Image"], comp.inputs["Image"])
print(f"[d151] halo at {tuple(round(c, 2) for c in centre)}, {deg_per_frame:.3f} deg/frame on twos")
if SAVE:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(SAVE))
