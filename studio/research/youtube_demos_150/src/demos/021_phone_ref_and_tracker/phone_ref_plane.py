"""Phone reference video as a synced, non-rendering plane beside the rig or in the camera corner (study 021).
Blender 5.x (UI or -b):  -P phone_ref_plane.py -- --video clip.mp4 [--camera CAM] [--mode corner|beside] [--offset 0] [--every 6]
Not run in the study container (no Blender there)."""
import bpy, sys, os, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--video", required=True)
ap.add_argument("--camera", default="")
ap.add_argument("--mode", default="corner", choices=["corner", "beside"])
ap.add_argument("--beside", default="", help="object to stand beside (mode beside)")
ap.add_argument("--offset", type=int, default=0, help="timeline frame where the clip starts")
ap.add_argument("--speed", type=float, default=1.0)
ap.add_argument("--every", type=int, default=6, help="marker every N frames")
ap.add_argument("--save", default="")
a = ap.parse_args(argv)

scene = bpy.context.scene
scene.render.fps = 24
path = bpy.path.abspath(a.video)
img = bpy.data.images.load(path, check_existing=True)
img.source = "MOVIE"
n = img.frame_duration
aspect = img.size[0] / img.size[1] if img.size[1] else 9 / 16

# plane with an unlit movie material (emission, so set lighting does not change it)
bpy.ops.mesh.primitive_plane_add(size=1.0)
pl = bpy.context.active_object; pl.name = "REF_phone"
pl.scale = (aspect, 1, 1) if aspect >= 1 else (aspect, 1, 1)
pl.hide_render = True                                    # reference never reaches a render
m = bpy.data.materials.new("REF_phone"); m.use_nodes = True
nt = m.node_tree; nt.nodes.clear()
tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img
iu = tex.image_user
iu.frame_duration = int(n / a.speed); iu.frame_start = a.offset; iu.use_auto_refresh = True; iu.use_cyclic = False
em = nt.nodes.new("ShaderNodeEmission"); out = nt.nodes.new("ShaderNodeOutputMaterial")
nt.links.new(tex.outputs["Color"], em.inputs["Color"]); nt.links.new(em.outputs[0], out.inputs["Surface"])
pl.data.materials.append(m)

if a.mode == "corner":
    cam = bpy.data.objects[a.camera] if a.camera else scene.camera
    pl.parent = cam
    # 1 m in front of the lens, top-right quarter of a 16:9 frame at the camera's lens
    d = 1.0
    w = d * cam.data.sensor_width / cam.data.lens          # frame width at distance d
    h = w * scene.render.resolution_y / scene.render.resolution_x
    s = h * 0.45
    pl.scale = (s * aspect, s, 1)
    pl.location = (w / 2 - s * aspect / 2 - 0.02 * w, h / 2 - s / 2 - 0.02 * h, -d)
    pl.rotation_euler = (0, 0, 0)
else:
    tgt = bpy.data.objects.get(a.beside)
    base = tgt.matrix_world.translation if tgt else scene.cursor.location
    pl.location = (base.x + 1.2, base.y, base.z + 0.9)
    pl.rotation_euler = (1.5708, 0, 0)                   # stand it up facing -Y
    pl.scale = (0.9 * aspect, 0.9, 1)

# markers every N frames across the clip, to match key poses
for i, f in enumerate(range(a.offset, a.offset + int(n / a.speed), a.every)):
    scene.timeline_markers.new(f"REF_{i + 1:02d}", frame=f)
print(f"REF_phone: {n} frames from {os.path.basename(path)} at frame {a.offset}, mode {a.mode}")
if a.save:
    bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath(a.save), copy=True)
