# Study 101 demo: squash/stretch arrival on a contact-pivot control (Blender 5.x).
# blender -b set.blend -P arrival_pop.py -- [--target NAME] [--start 1] [--render CAM] [--save out.blend]
import bpy, sys, os, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def opt(n, d): return type(d)(argv[argv.index(n) + 1]) if n in argv else d
sc = bpy.context.scene
tgt = bpy.data.objects.get(opt("--target", "")) or bpy.context.view_layer.objects.active
S = opt("--start", 1)

# control empty at the bottom centre of the target's world bounding box (video 17:09: pivot at contact)
corners = [tgt.matrix_world @ Vector(c) for c in tgt.bound_box]
bottom = Vector((sum(c.x for c in corners) / 8, sum(c.y for c in corners) / 8, min(c.z for c in corners)))
ctrl = bpy.data.objects.new("D101_ArrivalCtrl", None)
ctrl.empty_display_type, ctrl.empty_display_size = "CIRCLE", 0.4
sc.collection.objects.link(ctrl)
ctrl.location = bottom
mw = tgt.matrix_world.copy()
tgt.parent = ctrl
tgt.matrix_parent_inverse = ctrl.matrix_world.inverted()
tgt.matrix_world = mw

def vol(z):  # keep volume: x = y = 1/sqrt(z)
    xy = 1 / math.sqrt(max(z, 1e-3)); return (xy, xy, z)

# (frame offset, scale) ; impact on ones at +6/+7, the rest on twos
KEYS = [(0, (0.001, 0.001, 0.001)), (4, vol(1.25)), (6, vol(1.0)), (7, vol(0.82)), (9, vol(0.95)),
        (11, vol(1.06)), (13, vol(0.98)), (15, (1.0, 1.0, 1.0))]
for off, s in KEYS:
    ctrl.scale = s
    ctrl.keyframe_insert("scale", frame=S + off)
# hold invisible before the arrival
ctrl.scale = (0.001, 0.001, 0.001); ctrl.keyframe_insert("scale", frame=S - 1)

act = ctrl.animation_data.action
fcurves = act.fcurves if hasattr(act, "fcurves") else [fc for l in act.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
for fc in fcurves:
    for kp in fc.keyframe_points:
        rel = kp.co.x - S
        if rel in (6, 7):                       # impact: sharp, no easing (video 16:10)
            kp.handle_left_type = kp.handle_right_type = "VECTOR"
        else:
            kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
        if rel < 0:
            kp.interpolation = "CONSTANT"

print(f"D101 arrival on {tgt.name} at frame {S}")
cam = bpy.data.objects.get(opt("--render", ""))
if cam:
    sc.camera = cam
    sc.frame_start, sc.frame_end = S - 2, S + 18
    sc.render.filepath = bpy.path.abspath(f"//d101_{cam.name}_")
    bpy.ops.render.render(animation=True)
if "--save" in argv:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(opt("--save", "out.blend")))
