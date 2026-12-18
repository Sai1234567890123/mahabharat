"""Render the driving first frame + normalised depth for an allowed `route: ai` shot.
Blender 5.x: blender -b <set.blend> -P ai_drive_frames.py -- --camera CAM_X --out <dir> [--mist start,depth] [--res 832x480]
Not run in the study container (no Blender here)."""
import bpy, sys, os, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--camera", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--mist", default="5,400", help="mist start,depth in metres")
ap.add_argument("--res", default="832x480")
ap.add_argument("--frame", type=int, default=0)
a = ap.parse_args(argv)
out = os.path.abspath(a.out); os.makedirs(out, exist_ok=True)
sc = bpy.context.scene
cam = bpy.data.objects.get(a.camera)
if not cam or cam.type != "CAMERA":
    sys.exit(f"ai_drive_frames: camera {a.camera} not found; cameras: {[o.name for o in bpy.data.objects if o.type == 'CAMERA']}")
sc.camera = cam
if a.frame: sc.frame_set(a.frame)
sc.render.resolution_x, sc.render.resolution_y = (int(v) for v in a.res.split("x"))
sc.render.resolution_percentage = 100

# mist pass = depth, normalised by start/depth, linear falloff
vl = bpy.context.view_layer; vl.use_pass_mist = True
w = sc.world or bpy.data.worlds.new("World"); sc.world = w
w.mist_settings.start, w.mist_settings.depth = (float(v) for v in a.mist.split(","))
w.mist_settings.falloff = "LINEAR"

# compositor: image -> first_frame.png, inverted mist -> depth.png (white near, black far)
sc.use_nodes = True
tree = sc.node_tree if hasattr(sc, "node_tree") and sc.node_tree else None
if tree is None:  # Blender 5.x compositor uses a node group
    tree = bpy.data.node_groups.new("AIDrive", "CompositorNodeTree"); sc.compositing_node_group = tree
N, L = tree.nodes, tree.links
for n in list(N): N.remove(n)
rl = N.new("CompositorNodeRLayers")
inv = N.new("CompositorNodeInvert"); L.new(rl.outputs["Mist"], inv.inputs["Color"])
fo = N.new("CompositorNodeOutputFile")
fo.base_path = out
setattr(fo.format, "media_type", "IMAGE") if hasattr(fo.format, "media_type") else None; fo.format.file_format = "PNG"; fo.format.color_mode = "RGB"
if hasattr(fo, "file_slots"):
    fo.file_slots.clear(); fo.file_slots.new("first_frame"); fo.file_slots.new("depth")
    L.new(rl.outputs["Image"], fo.inputs["first_frame"]); L.new(inv.outputs["Color"], fo.inputs["depth"])
else:  # newer API: items
    fo.file_output_items.clear()
    fo.file_output_items.new("RGBA", "first_frame"); fo.file_output_items.new("RGBA", "depth")
    L.new(rl.outputs["Image"], fo.inputs["first_frame"]); L.new(inv.outputs["Color"], fo.inputs["depth"])
sc.render.filepath = os.path.join(out, "_render")
bpy.ops.render.render(write_still=True)
print("ai_drive_frames: wrote first_frame + depth to", out, "(frame number is appended by Blender)")
