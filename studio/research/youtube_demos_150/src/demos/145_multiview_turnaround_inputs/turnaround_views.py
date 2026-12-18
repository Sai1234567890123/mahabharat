"""4-view turnaround at Pixal3D-multiview angles (0,180,90,-90; elev 0; FOV 20) with flat light.
Blender 5.x: blender -b <rig.blend> -P turnaround_views.py -- --target ALL|<collection>|<object> --out <dir>
Not run in the study container (no Blender there)."""
import bpy, sys, os, math, json, argparse
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--target", default="ALL")
ap.add_argument("--out", default="//mv_views")
ap.add_argument("--fov", type=float, default=20.0)
ap.add_argument("--res", type=int, default=1024)
a = ap.parse_args(argv)
sc = bpy.context.scene
OUT = bpy.path.abspath(a.out); os.makedirs(OUT, exist_ok=True)

if a.target == "ALL":
    objs = [o for o in sc.objects if o.type == "MESH" and o.visible_get()]
elif a.target in bpy.data.collections:
    objs = [o for o in bpy.data.collections[a.target].all_objects if o.type == "MESH"]
else:
    objs = [bpy.data.objects[a.target]]

# world-space bounds of everything we frame
pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
centre, size = (lo + hi) / 2, max(hi - lo)
dist = (size * 0.6) / math.tan(math.radians(a.fov) / 2)     # fits the tallest side with ~10% margin

# flat even light: white world, no lamps used, Standard view transform so values stay true
for o in sc.objects:
    if o.type == "LIGHT":
        o.hide_render = True
w = bpy.data.worlds.new("flat"); w.use_nodes = True; sc.world = w
w.node_tree.nodes["Background"].inputs["Color"].default_value = (1, 1, 1, 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
sc.view_settings.view_transform = "Standard"
sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = a.res
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        sc.render.engine = eng; break
    except TypeError:
        pass

AZ = [0, 180, 90, -90]          # VisualBruno Pixal3D MultiView Config default order
cam = bpy.data.objects.new("MV_CAM", bpy.data.cameras.new("MV_CAM")); sc.collection.objects.link(cam)
cam.data.lens_unit = "FOV"; cam.data.angle = math.radians(a.fov); sc.camera = cam
files = []
for i, az in enumerate(AZ):
    r = math.radians(az)
    # azimuth 0 = camera in front of the figure (Blender -Y is the rig's front)
    cam.location = centre + Vector((math.sin(r) * dist, -math.cos(r) * dist, 0))
    cam.rotation_euler = (math.radians(90), 0, r)
    f = os.path.join(OUT, f"view_{i}_az{az}.png"); sc.render.filepath = f
    bpy.ops.render.render(write_still=True); files.append(os.path.basename(f))

json.dump({"azimuths": ",".join(map(str, AZ)), "elevations": "0,0,0,0", "fov": a.fov, "fov_unit": "deg",
           "images_in_order": files, "note": "paint over these, then pack_views.py; keep the order"},
          open(os.path.join(OUT, "multiview_config.json"), "w"), indent=2)
print("wrote", files)
