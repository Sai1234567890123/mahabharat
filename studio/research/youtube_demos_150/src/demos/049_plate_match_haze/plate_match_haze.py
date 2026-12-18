"""Plate-match haze for our painted 3D shots (study 049, FilmCore: render at the plate's resolution, depth pass into
haze, one-light overhead mask, static overscan + camera move in comp).

  blender -b <shot or set .blend> -P plate_match_haze.py -- --camera CAM_S01_hermitage_dawn --out <dir>
      [--mist-start 2 --mist-depth 14] [--haze 7F93B8] [--overscan 0.1] [--push-frames 144] [--draft] [--render]
Never saves over the opened file (writes <out>_platematch.blend). Not run here (no Blender in the container)."""
import bpy, sys, os, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--camera", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--mist-start", type=float, default=2.0); ap.add_argument("--mist-depth", type=float, default=14.0)
ap.add_argument("--haze", default="7F93B8", help="S01 colour script mist")
ap.add_argument("--haze-max", type=float, default=0.65, help="how far the farthest plane fades to haze")
ap.add_argument("--overscan", type=float, default=0.1); ap.add_argument("--push-frames", type=int, default=144)
ap.add_argument("--draft", action="store_true"); ap.add_argument("--render", action="store_true")
a = ap.parse_args(argv)
sc = bpy.context.scene
cam = bpy.data.objects[a.camera]; sc.camera = cam
srgb = lambda h: tuple(((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (0, 2, 4)) + (1.0,)

# ---- 1 resolution = the plate's, plus overscan ------------------------------------------------------------------
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080          # plate resolution; never render sharper
sc.render.resolution_percentage = 50 if a.draft else 100
cam.data.sensor_fit = "HORIZONTAL"
cam.data.sensor_width *= (1 + a.overscan)                             # wider view, same lens: spare frame for the comp push
sc.render.resolution_x = int(1920 * (1 + a.overscan)); sc.render.resolution_y = int(1080 * (1 + a.overscan))

# ---- 2 passes: mist + a one-light top mask layer --------------------------------------------------------------
vl = sc.view_layers[0]; vl.use_pass_mist = True; vl.use_pass_z = True
sc.world.mist_settings.start, sc.world.mist_settings.depth = a.mist_start, a.mist_depth
sc.world.mist_settings.falloff = "QUADRATIC"
top = sc.view_layers.get("TOPMASK") or sc.view_layers.new("TOPMASK")
white = bpy.data.materials.get("MASK_white") or bpy.data.materials.new("MASK_white")
white.use_nodes = True
bsdf = white.node_tree.nodes.get("Principled BSDF")
bsdf.inputs["Base Color"].default_value = (1, 1, 1, 1); bsdf.inputs["Roughness"].default_value = 1.0
top.material_override = white
sun = bpy.data.lights.get("TOPMASK_sun") or bpy.data.lights.new("TOPMASK_sun", "SUN"); sun.energy = 8.0; sun.angle = 0.05
so = bpy.data.objects.get("TOPMASK_sun") or bpy.data.objects.new("TOPMASK_sun", sun)
if so.name not in sc.collection.objects: sc.collection.objects.link(so)
so.rotation_euler = (0, 0, 0)                                          # straight down
# the mask sun lives in its own collection, enabled only in the TOPMASK layer
mask_col = bpy.data.collections.get("TOPMASK_only") or bpy.data.collections.new("TOPMASK_only")
if mask_col.name not in sc.collection.children: sc.collection.children.link(mask_col)
if so.name not in mask_col.objects: mask_col.objects.link(so); sc.collection.objects.unlink(so)
for layer in sc.view_layers:                                          # sun only in TOPMASK; other lights only elsewhere
    for lc in layer.layer_collection.children:
        if lc.collection == mask_col: lc.exclude = layer.name != "TOPMASK"
print("note: TOPMASK also sees the set's own lights; for a pure mask set world strength 0 and light energies 0 in that"
      " layer via Light Linking (Blender 4.0+): select TOPMASK_sun > Object > Light Linking.")

# ---- 3 compositor: depth haze, blur, overscan push ----------------------------------------------------------------
if hasattr(sc, "compositing_node_group"):
    tree = bpy.data.node_groups.new("PLATEMATCH_049", "CompositorNodeTree"); sc.compositing_node_group = tree
else:
    sc.use_nodes = True; tree = sc.node_tree; tree.nodes.clear()
N, L = tree.nodes, tree.links
rl = N.new("CompositorNodeRLayers"); rl.layer = vl.name
ramp = N.new("ShaderNodeValToRGB" if not hasattr(bpy.types, "CompositorNodeValToRGB") else "CompositorNodeValToRGB")                                 # mist 0..1 -> haze amount 0..haze_max
ramp.color_ramp.elements[0].color = (0, 0, 0, 1)
ramp.color_ramp.elements[1].color = (a.haze_max,) * 3 + (1,)
L.new(rl.outputs["Mist"], ramp.inputs[0])
if hasattr(bpy.types, "CompositorNodeMixRGB"):
    haze = N.new("CompositorNodeMixRGB"); haze.blend_type = "MIX"; H_A, H_B, H_OUT = haze.inputs[1], haze.inputs[2], haze.outputs[0]
else:                                                                  # 5.x: generic Mix node, colour sockets 6/7, result 2
    haze = N.new("ShaderNodeMix"); haze.data_type = "RGBA"; haze.blend_type = "MIX"; H_A, H_B, H_OUT = haze.inputs[6], haze.inputs[7], haze.outputs[2]
H_B.default_value = srgb(a.haze)
L.new(ramp.outputs[0], haze.inputs[0]); L.new(rl.outputs["Image"], H_A)
blur = N.new("CompositorNodeBlur")                                    # depth-weighted soften
blur.size_x = blur.size_y = 6
if "Size" in blur.inputs: L.new(ramp.outputs[0], blur.inputs["Size"])
L.new(H_OUT, blur.inputs[0])
# overscan push: scale up from 1.0 to 1+overscan over push-frames, then crop back to 16:9 1920x1080
scale = N.new("CompositorNodeScale"); scale.space = "RELATIVE"
L.new(blur.outputs[0], scale.inputs[0])
for f, s in ((sc.frame_start, 1.0), (sc.frame_start + a.push_frames, 1.0 + a.overscan * 0.9)):
    scale.inputs["X"].default_value = scale.inputs["Y"].default_value = s
    scale.inputs["X"].keyframe_insert("default_value", frame=f); scale.inputs["Y"].keyframe_insert("default_value", frame=f)
crop = N.new("CompositorNodeCrop"); crop.use_crop_size = True; crop.relative = True
m = a.overscan / (2 * (1 + a.overscan))
crop.rel_min_x, crop.rel_max_x, crop.rel_min_y, crop.rel_max_y = m, 1 - m, m, 1 - m
L.new(scale.outputs[0], crop.inputs[0])
outn = N.new("CompositorNodeComposite") if hasattr(bpy.types, "CompositorNodeComposite") else N.new("NodeGroupOutput")
L.new(crop.outputs[0], outn.inputs[0])
fo = N.new("CompositorNodeOutputFile"); fo.base_path = os.path.join(os.path.abspath(a.out), "topmask_")
rl2 = N.new("CompositorNodeRLayers"); rl2.layer = "TOPMASK"; L.new(rl2.outputs["Image"], fo.inputs[0])

sc.render.filepath = os.path.join(os.path.abspath(a.out), "shot_####")
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.out.rstrip("\\/")) + "_platematch.blend", copy=True)
if a.render:
    bpy.ops.render.render(animation=True)
print("done", a.camera)
