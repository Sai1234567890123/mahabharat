"""Painterly set materials + compositor finish (study 015).
Blender 5.x:  blender -b <set.blend> -P painterly_set_post.py -- [--camera CAM] [--strokes img.png] [--amount 0.12] [--out dir/name]
Not run in the study container (no Blender there)."""
import bpy, sys, os, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--camera", default="")
ap.add_argument("--strokes", default="", help="greyscale brush-stroke PNG; empty = procedural Gabor stand-in")
ap.add_argument("--amount", type=float, default=0.12)
ap.add_argument("--scale", type=float, default=6.0)
ap.add_argument("--skip", default="cast,fx,FX,CAST", help="skip materials whose name contains any of these")
ap.add_argument("--out", default="//painterly/shot")
a = ap.parse_args(argv)
scene = bpy.context.scene

# 1. PaintStroke node group: Color in -> Color out, value nudged by a stroke pattern
g = bpy.data.node_groups.get("PaintStroke") or bpy.data.node_groups.new("PaintStroke", "ShaderNodeTree")
g.nodes.clear()
if hasattr(g, "interface"):
    g.interface.new_socket("Color", in_out="INPUT", socket_type="NodeSocketColor")
    g.interface.new_socket("Color", in_out="OUTPUT", socket_type="NodeSocketColor")
gi = g.nodes.new("NodeGroupInput"); go = g.nodes.new("NodeGroupOutput")
coord = g.nodes.new("ShaderNodeTexCoord")
mapn = g.nodes.new("ShaderNodeMapping"); mapn.inputs["Scale"].default_value = (a.scale,) * 3
g.links.new(coord.outputs["Object"], mapn.inputs["Vector"])
if a.strokes:
    tex = g.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(bpy.path.abspath(a.strokes), check_existing=True)
    tex.projection = "BOX"; tex.projection_blend = 0.3
    g.links.new(mapn.outputs["Vector"], tex.inputs["Vector"])
    pattern = tex.outputs["Color"]
else:
    gab = g.nodes.new("ShaderNodeTexGabor")                   # Blender 4.3+
    gab.inputs["Frequency"].default_value = 2.0
    gab.inputs["Anisotropy"].default_value = 0.8
    noi = g.nodes.new("ShaderNodeTexNoise"); noi.inputs["Scale"].default_value = 40.0
    g.links.new(mapn.outputs["Vector"], gab.inputs["Vector"])
    g.links.new(mapn.outputs["Vector"], noi.inputs["Vector"])
    mixp = g.nodes.new("ShaderNodeMix"); mixp.data_type = "FLOAT"; mixp.inputs["Factor"].default_value = 0.25
    g.links.new(gab.outputs["Value"], mixp.inputs["A"]); g.links.new(noi.outputs["Fac"], mixp.inputs["B"])
    pattern = mixp.outputs["Result"]
# s in 0..1 -> factor 1 + amount*(2s-1); multiply the colour (value only changes, hue stays)
m1 = g.nodes.new("ShaderNodeMath"); m1.operation = "MULTIPLY_ADD"
m1.inputs[1].default_value = 2.0 * a.amount; m1.inputs[2].default_value = 1.0 - a.amount
g.links.new(pattern, m1.inputs[0])
mul = g.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
mul.inputs["Factor"].default_value = 1.0
comb = g.nodes.new("ShaderNodeCombineColor")
for k in ("Red", "Green", "Blue"):
    g.links.new(m1.outputs[0], comb.inputs[k])
g.links.new(gi.outputs[0], mul.inputs["A"]); g.links.new(comb.outputs[0], mul.inputs["B"])
g.links.new(mul.outputs["Result"], go.inputs[0])

# 2. insert in front of Base Color on set materials
skip = [s for s in a.skip.split(",") if s]
done = 0
for mat in bpy.data.materials:
    if not mat.use_nodes or any(s in mat.name for s in skip):
        continue
    nt = mat.node_tree
    for bsdf in [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]:
        sock = bsdf.inputs["Base Color"]
        grp = nt.nodes.new("ShaderNodeGroup"); grp.node_tree = g
        grp.location = bsdf.location.x - 220, bsdf.location.y
        if sock.is_linked:
            nt.links.new(sock.links[0].from_socket, grp.inputs[0])
        else:
            grp.inputs[0].default_value = sock.default_value
        nt.links.new(grp.outputs[0], sock)
        done += 1
print("PaintStroke inserted on", done, "BSDFs")

# 3. compositor: Blender 5.x uses a compositing node group; 4.x uses scene.node_tree
if hasattr(scene, "compositing_node_group"):
    ct = bpy.data.node_groups.new("painterly_post", "CompositorNodeTree")
    scene.compositing_node_group = ct
    ct.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    out_node = ct.nodes.new("NodeGroupOutput")
else:
    scene.use_nodes = True
    ct = scene.node_tree; ct.nodes.clear()
    out_node = ct.nodes.new("CompositorNodeComposite")
N = ct.nodes.new
rl = N("CompositorNodeRLayers")
glare = N("CompositorNodeGlare")
for k, v in (("glare_type", "BLOOM"), ("threshold", 0.9), ("size", 6)):
    if hasattr(glare, k):
        setattr(glare, k, v)                                  # 4.x properties; 5.x has the same names as inputs
for k, v in (("Threshold", 0.9), ("Size", 0.6)):
    if k in glare.inputs:
        glare.inputs[k].default_value = v
kuw = N("CompositorNodeKuwahara")
for k, v in (("variation", "ANISOTROPIC"), ("size", 4), ("uniformity", 4), ("sharpness", 0.5)):
    if hasattr(kuw, k):
        setattr(kuw, k, v)
if "Size" in kuw.inputs:
    kuw.inputs["Size"].default_value = 4
grain_tex = N("CompositorNodeTexture") if "CompositorNodeTexture" in dir(bpy.types) else None
try:
    mixg = N("CompositorNodeMixRGB"); mixg.blend_type = "MULTIPLY"; mixg.inputs[0].default_value = 0.04
    MIX_A, MIX_B, MIX_OUT = mixg.inputs[1], mixg.inputs[2], mixg.outputs["Image"]
except RuntimeError:                                           # 5.x compositor: generic Mix node
    mixg = N("ShaderNodeMix"); mixg.data_type = "RGBA"; mixg.blend_type = "MULTIPLY"; mixg.inputs[0].default_value = 0.04
    MIX_A, MIX_B, MIX_OUT = mixg.inputs[6], mixg.inputs[7], mixg.outputs[2]
lens = N("CompositorNodeLensdist")
if "Dispersion" in lens.inputs:
    lens.inputs["Dispersion"].default_value = 0.01
L = ct.links.new
L(rl.outputs["Image"], glare.inputs["Image"])
L(glare.outputs["Image"], kuw.inputs["Image"])
L(kuw.outputs["Image"], MIX_A)
if grain_tex is not None:
    tex = bpy.data.textures.new("grain", "NOISE"); grain_tex.texture = tex
    L(grain_tex.outputs["Color"], MIX_B)
else:
    MIX_B.default_value = (1, 1, 1, 1)               # no texture node in this build: grain skipped
L(MIX_OUT, lens.inputs["Image"])
L(lens.outputs["Image"], out_node.inputs[0])

# 4. render a still
if a.camera:
    scene.camera = bpy.data.objects[a.camera]
try:
    scene.render.engine = "BLENDER_EEVEE_NEXT"
except TypeError:
    scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x, scene.render.resolution_y = 960, 540
out = bpy.path.abspath(a.out)
os.makedirs(os.path.dirname(out), exist_ok=True)
scene.render.filepath = out + ".png"
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=out + "_painterly.blend", copy=True)
print("wrote", out + ".png")
