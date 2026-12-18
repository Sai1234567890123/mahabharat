"""Hybrid-split camera test: fly-in (S01) and orbit (S10) cameras on the hermitage set, figure stand-in cards,
EEVEE preview on twos.  Blender 5.x:  blender -b hermitage_set.blend -P orbit_flythrough.py -- --out <dir>
Not run in the study container (no Blender there). Coordinates from sc01/set_cameras.md."""
import bpy, sys, os, math, argparse
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--out", default="//hybrid_test")
ap.add_argument("--only", choices=["fly", "orbit"], default=None)
ap.add_argument("--res", default="960x540")
ap.add_argument("--step", type=int, default=2, help="frame step; 2 = preview on twos")
a = ap.parse_args(argv)

sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in {e.identifier for e in
    bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items} else "BLENDER_EEVEE"
w, h = (int(v) for v in a.res.split("x"))
sc.render.resolution_x, sc.render.resolution_y = w, h
sc.render.fps = 24
sc.frame_start, sc.frame_end, sc.frame_step = 1, 144, a.step
OUT = bpy.path.abspath(a.out)

VYASA, GANESHA, ALTAR = Vector((-1.45, 0.08, 0.03)), Vector((1.45, 0.08, 0.03)), Vector((0.0, 0.35, 0.0))

def coll(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in sc.collection.children:
        sc.collection.children.link(c)
    return c

def aim(obj, target):
    c = obj.constraints.new("TRACK_TO"); c.target = target
    c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"

def empty(name, loc, col):
    e = bpy.data.objects.new(name, None); e.location = loc; col.objects.link(e); return e

def camera(name, lens, col):
    cam = bpy.data.objects.new(name, bpy.data.cameras.new(name)); cam.data.lens = lens
    cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 4.0
    col.objects.link(cam); return cam

col = coll("HYBRID_TEST")
cards = coll("FIGURE_CARDS")
# Figure stand-ins: upright 1 m planes facing -Y, i.e. where painted figure layers would composite.
grey = bpy.data.materials.get("figure_card") or bpy.data.materials.new("figure_card")
grey.diffuse_color = (0.55, 0.55, 0.58, 1)
for name, p in (("CARD_vyasa", VYASA), ("CARD_ganesha", GANESHA)):
    if name in bpy.data.objects:
        continue
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=p + Vector((0, 0, 0.5)), rotation=(math.radians(90), 0, 0))
    ob = bpy.context.active_object; ob.name = name; ob.data.materials.append(grey)
    for c in ob.users_collection: c.objects.unlink(ob)
    cards.objects.link(ob)

def fly():
    # S01: low glide from the path near the hut toward the altar; keyframed spline, eased.
    cam = camera("CAM_FLY_S01", 24, col)
    tgt = empty("FLY_TARGET", ALTAR + Vector((0.3, 1.5, 0.8)), col); aim(cam, tgt)
    keys = [(1, (-3.0, -9.0, 1.9)), (72, (-1.6, -6.0, 1.5)), (144, (-0.6, -3.6, 1.15))]
    for f, p in keys:
        cam.location = p; cam.keyframe_insert("location", frame=f)
    return cam

def orbit():
    # S10: camera parented to a pivot between the mats; pivot turns 40 degrees over 6 s (slow, sacred).
    mid = (VYASA + GANESHA) / 2 + Vector((0, 0, 0.5))
    pivot = empty("ORBIT_PIVOT", mid, col)
    cam = camera("CAM_ORBIT_S10", 48, col); cam.parent = pivot
    cam.location = (0.0, -3.9, 0.6)   # eye height ~1.1 m relative to the 0.5 m pivot
    aim(cam, pivot)
    for f, deg in ((1, -20), (144, 20)):
        pivot.rotation_euler = (0, 0, math.radians(deg)); pivot.keyframe_insert("rotation_euler", frame=f)
    return cam

jobs = {"fly": fly, "orbit": orbit}
for key, make in jobs.items():
    if a.only and a.only != key:
        continue
    sc.camera = make()
    sc.render.filepath = os.path.join(OUT, key, "f_")
    bpy.ops.render.render(animation=True)
    print("rendered", key, "->", os.path.join(OUT, key))
# The file is not saved; add bpy.ops.wm.save_as_mainfile(filepath=...) to keep the cameras.
