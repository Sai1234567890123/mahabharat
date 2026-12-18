"""Step 11 'photography' comp as a fixed template (like the video's Nuke template + Resolve power grade). Blender 5.x.

Reads the beauty EXR from pass_outputs.py, and builds one node chain in a fixed order so every shot gets the same look:
  unpremultiply -> grade (lift blacks toward the bible's blue shadow, as the video lifts CG blacks to the plate's)
  -> glare on the emission pass (lamps, Agni, divine light) -> light Kuwahara paint filter -> premultiply
  -> paper grain -> output. Values are starting points to match the step 3 key frames, not final.

  blender -b -P photography_comp.py -- --beauty <renders/S02/beauty/S02_beauty_0001.exr> --out <selects/S02/S02_> [--frames 1-120]
"""
import os, sys
import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def opt(n, d=None):
    return argv[argv.index(n) + 1] if n in argv else d

sc = bpy.context.scene
img = bpy.data.images.load(os.path.abspath(opt("--beauty"))); img.source = "SEQUENCE"
a, b = (int(x) for x in opt("--frames", "1-1").split("-")); sc.frame_start, sc.frame_end = a, b
sc.render.resolution_x, sc.render.resolution_y = img.size[0] or 1920, img.size[1] or 1080

if hasattr(sc, "compositing_node_group"):
    nt = bpy.data.node_groups.new("photography_v1", "CompositorNodeTree"); sc.compositing_node_group = nt
    nt.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor"); out = nt.nodes.new("NodeGroupOutput")
else:
    sc.use_nodes = True; nt = sc.node_tree; nt.nodes.clear(); out = nt.nodes.new("CompositorNodeComposite")
N, L = nt.nodes.new, nt.links.new

src = N("CompositorNodeImage"); src.image = img; src.frame_duration = b - a + 1; src.frame_start = a
unp = N("CompositorNodePremulKey"); unp.mapping = "PREMUL_TO_STRAIGHT"
grade = N("CompositorNodeColorBalance"); grade.correction_method = "OFFSET_POWER_SLOPE"
grade.offset = (0.010, 0.014, 0.030)            # lift blacks toward blue (bible: blue shadow side)
grade.slope = (1.04, 1.00, 0.94)                # warm the highs (bible: gold key)
glare = N("CompositorNodeGlare"); glare.glare_type = "FOG_GLOW"
for attr, v in (("quality", "MEDIUM"), ("size", 7), ("threshold", 0.9)):
    if hasattr(glare, attr): setattr(glare, attr, v)
addg = N("CompositorNodeMixRGB"); addg.blend_type = "ADD"; addg.inputs[0].default_value = 0.35
kuw = N("CompositorNodeKuwahara")
for attr, v in (("variation", "ANISOTROPIC"), ("size", 4), ("uniformity", 4), ("sharpness", 0.6)):
    if hasattr(kuw, attr): setattr(kuw, attr, v)
pre = N("CompositorNodePremulKey"); pre.mapping = "STRAIGHT_TO_PREMUL"
# paper grain: a fixed-seed noise texture overlaid at low strength
tex = bpy.data.textures.new("paper_grain", "NOISE")
tx = N("CompositorNodeTexture"); tx.texture = tex
grain = N("CompositorNodeMixRGB"); grain.blend_type = "OVERLAY"; grain.inputs[0].default_value = 0.06

L(src.outputs["Image"], unp.inputs[0]); L(unp.outputs[0], grade.inputs["Image"])
emit = src.outputs.get("Emit") or src.outputs.get("Emission") or src.outputs["Image"]
L(emit, glare.inputs["Image"]); L(grade.outputs[0], addg.inputs[1]); L(glare.outputs[0], addg.inputs[2])
L(addg.outputs[0], kuw.inputs["Image"]); L(kuw.outputs[0], pre.inputs[0])
L(pre.outputs[0], grain.inputs[1]); L(tx.outputs["Color"], grain.inputs[2]); L(grain.outputs[0], out.inputs[0])

sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
sc.render.filepath = opt("--out")
bpy.ops.render.render(animation=True)
print("photography_v1 applied ->", opt("--out"))
