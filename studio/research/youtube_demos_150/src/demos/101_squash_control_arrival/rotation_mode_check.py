# Study 101 demo: list (and optionally fix) quaternion pose bones before flip shots (Blender 5.x).
# blender -b rig.blend -P rotation_mode_check.py -- [--to-euler XYZ] [--only torso,root] [--save out.blend]
import bpy, sys, os
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def opt(n, d): return argv[argv.index(n) + 1] if n in argv else d
only = [s for s in opt("--only", "").split(",") if s]
for rig in [o for o in bpy.data.objects if o.type == "ARMATURE"]:
    quat = [b for b in rig.pose.bones if b.rotation_mode == "QUATERNION" and (not only or b.name in only)]
    print(f"D101 {rig.name}: {len(quat)} quaternion bones:", ", ".join(b.name for b in quat[:40]))
    order = opt("--to-euler", "")
    if order:
        for b in quat:
            b.rotation_mode = order   # Blender converts the current rotation
        print(f"D101 switched {len(quat)} bones to {order}")
if opt("--save", ""):
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(opt("--save", "")))
