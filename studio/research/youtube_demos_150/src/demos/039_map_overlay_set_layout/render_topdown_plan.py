"""Render a top-down orthographic plan of a Blender set, to use as the map overlay in Unreal (study 039: FilmCore
laid a top-down map into his UE level, scaled it to size, and built everything on top of it).
Blender 5.x:  blender -b world/hermitage/hermitage_set.blend -P render_topdown_plan.py -- --size 24 --out C:/tmp/hermitage_plan.png
Writes the PNG plus <out>.json with the world extent (metres) so the Unreal script can scale the plane exactly.
Not run in the study container (no Blender there)."""
import bpy, sys, json, argparse
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--size", type=float, default=24.0, help="plan width/height in metres, centred on --centre")
ap.add_argument("--centre", default="0,1.5")
ap.add_argument("--px", type=int, default=2048)
ap.add_argument("--out", default="//hermitage_plan.png")
a = ap.parse_args(argv)
cx, cy = (float(v) for v in a.centre.split(","))
sc = bpy.context.scene
cam_data = bpy.data.cameras.new("PLAN_CAM")
cam_data.type = "ORTHO"
cam_data.ortho_scale = a.size
cam = bpy.data.objects.new("PLAN_CAM", cam_data)
sc.collection.objects.link(cam)
cam.location = (cx, cy, 50.0)
cam.rotation_euler = (0, 0, 0)               # looking straight down, +Y up in the image
cam_data.clip_end = 200
sc.camera = cam
sc.render.resolution_x = sc.render.resolution_y = a.px
sc.render.resolution_percentage = 100
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items} else "BLENDER_EEVEE"
sc.render.filepath = bpy.path.abspath(a.out)
bpy.ops.render.render(write_still=True)
meta = {"centre_m": [cx, cy], "size_m": a.size, "px": a.px, "note": "Blender +X right, +Y up in image"}
json.dump(meta, open(bpy.path.abspath(a.out) + ".json", "w"), indent=1)
print("[039] plan", sc.render.filepath, meta)
