# Study 100 demo: pin a Rigify hand IK to a prop that writes along a line (Blender 5.x).
# blender -b hero.blend -P ik_pin_to_prop.py -- [--side R] [--prop NAME] [--pole-angle 0] [--save out.blend]
import bpy, sys, os, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def opt(n, d): return type(d)(argv[argv.index(n) + 1]) if n in argv else d
SIDE = opt("--side", "R")
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE" and f"hand_ik.{SIDE}" in o.pose.bones)
pb = rig.pose.bones
ik = pb[f"hand_ik.{SIDE}"]

# 1 switch the arm to IK (Rigify property lives on the upper_arm_parent bone)
par = pb.get(f"upper_arm_parent.{SIDE}")
if par and "IK_FK" in par:
    par["IK_FK"] = 0.0

# 2 the prop: an empty where the hand currently is (world space)
prop = bpy.data.objects.get(opt("--prop", "")) if opt("--prop", "") else None
if not prop:
    prop = bpy.data.objects.new("D100_Stylus", None)
    prop.empty_display_type, prop.empty_display_size = "SINGLE_ARROW", 0.08
    bpy.context.scene.collection.objects.link(prop)
    prop.location = rig.matrix_world @ ik.head
start = prop.location.copy()

# 3 Child Of on the IK control: the hand follows the prop, keeping its current offset
con = ik.constraints.new("CHILD_OF")
con.name, con.target = "D100_PinToProp", prop
con.inverse_matrix = prop.matrix_world.inverted()

# 4 optional pole angle tweak on the IK constraint Rigify put on the forearm
for b in (pb.get(f"MCH-forearm_ik.{SIDE}"), pb.get(f"forearm_ik.{SIDE}")):
    if b:
        for c in b.constraints:
            if c.type == "IK":
                c.pole_angle = math.radians(opt("--pole-angle", 0.0))

# 5 animate the prop: 12 cm stroke over 48 frames, lift 1 cm at each 12-frame word gap
for f in range(1, 49, 2):                 # keys on twos, our blocking rule
    t = (f - 1) / 47
    lift = 0.01 if (f - 1) % 12 in (10, 11, 0) and f > 1 else 0.0
    prop.location = start + Vector((0.12 * t, 0.0, lift))
    prop.keyframe_insert("location", frame=f)
bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, 48
print("D100 pinned", ik.name, "to", prop.name)
if "--save" in argv:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(opt("--save", "out.blend")))
