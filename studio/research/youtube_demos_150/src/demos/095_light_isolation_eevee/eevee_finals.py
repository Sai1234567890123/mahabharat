# Study 095 demo: blockers, probe volume, EEVEE shadow quality, DOF (Blender 5.x).
# blender -b set.blend -P eevee_finals.py -- [--steps 12] [--rays 1] [--sun Sun_DawnGoldRim] [--save out.blend]
import bpy, sys, os, json, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def opt(n, d): return type(d)(argv[argv.index(n) + 1]) if n in argv else d
sc = bpy.context.scene
here = os.path.dirname(os.path.abspath(__file__))

# 1 EEVEE shadow quality (video 4:03: default steps too low, use 12-16)
for attr, val in (("shadow_step_count", opt("--steps", 12)), ("shadow_ray_count", opt("--rays", 1)),
                  ("use_shadows", True), ("use_raytracing", True)):
    if hasattr(sc.eevee, attr):
        setattr(sc.eevee, attr, val)
    else:
        print("D095 cannot set eevee." + attr)

# 2 Off-screen blockers between sun and set (video 3:51): shadow-only planes
sun = bpy.data.objects.get(opt("--sun", "Sun_DawnGoldRim")) or next(o for o in sc.objects if o.type == "LIGHT" and o.data.type == "SUN")
sun_dir = sun.matrix_world.to_quaternion() @ Vector((0, 0, -1))   # direction light travels
centre = Vector((0.0, 0.5, 0.8))                                    # hut/altar area; adjust per set
col = bpy.data.collections.get("D095_Blockers") or bpy.data.collections.new("D095_Blockers")
if col.name not in sc.collection.children:
    sc.collection.children.link(col)
for i, (off, w) in enumerate(((-0.9, 1.4), (1.1, 2.0))):   # two planes leave a sliver gap
    bpy.ops.mesh.primitive_plane_add(size=1)
    p = bpy.context.active_object
    p.name = f"D095_Blocker_{i}"
    p.scale = (w, 3.0, 1)
    side = sun_dir.cross(Vector((0, 0, 1))).normalized()
    p.location = centre - sun_dir * 4.0 + side * off
    p.rotation_euler = sun_dir.to_track_quat("Z", "Y").to_euler()
    p.visible_camera = False      # casts shadow, never seen
    p.visible_glossy = False
    for c in list(p.users_collection):
        c.objects.unlink(p)
    col.objects.link(p)

# 3 Light probe volume around the main action, baked (video 4:06)
bpy.ops.object.lightprobe_add(type="VOLUME", location=centre)
probe = bpy.context.active_object
probe.name = "D095_ProbeVolume"
probe.scale = (4.0, 4.0, 1.6)
for attr, val in (("resolution_x", 6), ("resolution_y", 6), ("resolution_z", 4)):
    if hasattr(probe.data, attr):
        setattr(probe.data, attr, val)
try:
    bpy.ops.object.lightprobe_cache_bake(subset="ALL")
except Exception as e:
    print("D095 probe bake skipped:", e)

# 4 DOF per camera (video 4:09)
targets = json.load(open(os.path.join(here, "dof_targets.json")))
for cam_name, t in targets.items():
    cam = bpy.data.objects.get(cam_name)
    focus = bpy.data.objects.get(t["focus"])
    if not cam or not focus:
        print("D095 DOF skip", cam_name, t["focus"]); continue
    cam.data.dof.use_dof = True
    cam.data.dof.focus_object = focus
    cam.data.dof.aperture_fstop = t["fstop"]

print("D095 finals set")
if "--save" in argv:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(opt("--save", "out.blend")))
