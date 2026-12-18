"""Depth-band view layers + per-band blur compositor: fake, keyable DOF that also works for Grease Pencil (study 017).
Blender 5.x:  blender -b <shot.blend> -P depth_layer_passes.py -- --camera CAM [--split 12,4] [--frames 1,144] [--out dir/name]
Not run in the study container (no Blender there)."""
import bpy, sys, os, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--camera", default="")
ap.add_argument("--split", default="12,4", help="FAR beyond a metres, NEAR closer than b metres")
ap.add_argument("--layers", default="", help="optional BAND:obj1,obj2;BAND:... overrides the auto sort")
ap.add_argument("--blur-start", default="4,0,0,0", help="FAR,MID,NEAR,FX px")
ap.add_argument("--blur-end", default="4,0,0,0")
ap.add_argument("--frames", default="1,1")
ap.add_argument("--res", default="960x540")
ap.add_argument("--still", action="store_true")
ap.add_argument("--out", default="//passes/shot")
a = ap.parse_args(argv)

scene = bpy.context.scene
cam = bpy.data.objects[a.camera] if a.camera else scene.camera
scene.camera = cam
f0, f1 = (int(v) for v in a.frames.split(","))
scene.frame_start, scene.frame_end = f0, (f0 if a.still else f1)
scene.frame_set(f0)
far_d, near_d = (float(v) for v in a.split.split(","))
BANDS = ["FAR", "MID", "NEAR", "FX"]                       # back to front

# 1. sort objects into band collections
root = bpy.data.collections.new("DEPTH_BANDS"); scene.collection.children.link(root)
band_coll = {}
for b in BANDS:
    c = bpy.data.collections.new("BAND_" + b); root.children.link(c); band_coll[b] = c
manual = {}
for part in filter(None, a.layers.split(";")):
    b, names = part.split(":")
    for n in names.split(","):
        manual[n] = b
cpos = cam.matrix_world.translation
for ob in list(scene.objects):
    if ob.type not in {"MESH", "GREASEPENCIL", "GPENCIL", "CURVE", "SURFACE", "META"} or not ob.visible_get():
        continue
    if ob.name in manual:
        b = manual[ob.name]
    elif ob.type in {"GREASEPENCIL", "GPENCIL"} and "fx" in ob.name.lower():
        b = "FX"
    else:
        # distance to the object's bounding-box centre, not its origin (big set pieces)
        from mathutils import Vector
        c = sum((ob.matrix_world @ Vector(v) for v in ob.bound_box), Vector()) / 8
        d = (c - cpos).length
        b = "FAR" if d > far_d else ("NEAR" if d < near_d else "MID")
    band_coll[b].objects.link(ob)                          # linked in addition to its own collection
print({b: len(c.objects) for b, c in band_coll.items()})

# 2. one view layer per band; the other bands are holdout so occlusion between bands stays correct
scene.render.film_transparent = True
layers = {}
base = scene.view_layers[0]
for b in BANDS:
    vl = scene.view_layers.new("VL_" + b)
    layers[b] = vl
    lc_root = vl.layer_collection.children["DEPTH_BANDS"]
    for other in BANDS:
        lc = lc_root.children["BAND_" + other]
        lc.holdout = other != b
base.use = False                                           # the original layer is not rendered

# 3. compositor: Render Layers > Blur > Alpha Over chain (FAR at the back)
if hasattr(scene, "compositing_node_group"):
    ct = bpy.data.node_groups.new("depth_layers", "CompositorNodeTree")
    scene.compositing_node_group = ct
    ct.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    out_node = ct.nodes.new("NodeGroupOutput")
else:
    scene.use_nodes = True
    ct = scene.node_tree; ct.nodes.clear()
    out_node = ct.nodes.new("CompositorNodeComposite")
bs = [float(v) for v in a.blur_start.split(",")]
be = [float(v) for v in a.blur_end.split(",")]
prev = None
for i, b in enumerate(BANDS):
    rl = ct.nodes.new("CompositorNodeRLayers"); rl.layer = "VL_" + b; rl.location = (0, -300 * i)
    bl = ct.nodes.new("CompositorNodeBlur"); bl.location = (250, -300 * i); bl.name = "BLUR_" + b
    size_sock = bl.inputs.get("Size")
    for f, val in ((f0, bs[i]), (f1, be[i])):
        scene.frame_set(f)
        if size_sock is not None and hasattr(size_sock, "default_value"):   # 5.x: Size is an input (vector)
            try:
                size_sock.default_value = (val, val)
            except TypeError:
                size_sock.default_value = val
            size_sock.keyframe_insert("default_value", frame=f)
        else:                                              # 4.x: size_x / size_y properties
            bl.size_x = bl.size_y = int(val)
            bl.keyframe_insert("size_x", frame=f); bl.keyframe_insert("size_y", frame=f)
    ct.links.new(rl.outputs["Image"], bl.inputs["Image"])
    if prev is None:
        prev = bl.outputs["Image"]
    else:
        ao = ct.nodes.new("CompositorNodeAlphaOver"); ao.location = (500, -300 * i)
        if hasattr(ao, "use_premultiply"):
            ao.use_premultiply = True                      # clean edges, as he drags the slider in the video
        ins = [s for s in ao.inputs if s.type == "RGBA"]
        ct.links.new(prev, ins[0]); ct.links.new(bl.outputs["Image"], ins[1])
        prev = ao.outputs["Image"]
ct.links.new(prev, out_node.inputs[0])
scene.frame_set(f0)

# 4. render
try:
    scene.render.engine = "BLENDER_EEVEE_NEXT"
except TypeError:
    scene.render.engine = "BLENDER_EEVEE"
w, h = (int(v) for v in a.res.split("x"))
scene.render.resolution_x, scene.render.resolution_y = w, h
scene.render.image_settings.file_format = "PNG"
out = bpy.path.abspath(a.out)
os.makedirs(os.path.dirname(out), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=out + "_layers.blend", copy=True)
scene.render.filepath = out + "_####"
bpy.ops.render.render(animation=True)
print("rendered", scene.frame_start, "to", scene.frame_end, "->", out)
