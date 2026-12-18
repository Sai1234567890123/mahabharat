"""Three-layer rig audit (skeleton, skin, controls) for our Rigify hero rigs. Blender 5.x, headless.

Study 102 (Doodley, "3D Rigging is Beautiful"): a rig is skeleton -> skin -> controls. This script checks each layer
on a hero .blend and, with --pose, renders a range-of-motion check (elbow 90, knee 90, head turn) so the skin bend at
the elbow / knee can be judged (the video's 50/50 elbow band, 5:00).

  blender -b <hero_rig.blend> -P rig_audit.py -- [--report out.json] [--pose out.png]

Read-only on the .blend: nothing is saved.
"""
import json, math, sys
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def opt(name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default

REPORT = opt("--report", "rig_audit.json")
POSE = opt("--pose")
MAX_INFL = 4          # Unreal skin cache and EEVEE both prefer <= 4 influences per vertex
SUM_TOL = 0.02

rig = next((o for o in bpy.data.objects if o.type == "ARMATURE" and "rig" in o.name.lower()), None) \
      or next(o for o in bpy.data.objects if o.type == "ARMATURE")
meshes = [o for o in bpy.data.objects if o.type == "MESH" and any(m.type == "ARMATURE" and m.object == rig for m in o.modifiers)]
out = {"rig": rig.name, "meshes": [m.name for m in meshes], "skeleton": {}, "skin": {}, "controls": {}}

# ---- 1. skeleton: hierarchy and joint orientation (video 1:39-3:16) ----------------------------------------------------
deform = [b for b in rig.data.bones if b.use_deform]
orphans = [b.name for b in deform if b.parent is None and not b.name.lower().startswith(("root", "def-spine", "spine"))]
mirror_roll = []
for b in deform:
    if b.name.endswith(".L"):
        o = rig.data.bones.get(b.name[:-2] + ".R")
        if o:
            # mirrored bones should have mirrored roll axes: z axes equal in Z, opposite in X
            za, zb = b.z_axis, o.z_axis
            if abs(za.x + zb.x) > 0.05 or abs(za.z - zb.z) > 0.05:
                mirror_roll.append(b.name)
out["skeleton"] = {"deform_bones": len(deform), "unparented_deform": orphans, "roll_not_mirrored": mirror_roll[:40]}

# ---- 2. skin: weights add to 1, <= 4 influences, nothing unweighted (video 4:13-6:50) -----------------------------------
for m in meshes:
    names = {g.index: g.name for g in m.vertex_groups}
    deform_names = {b.name for b in deform}
    bad_sum = over = none = 0
    for v in m.data.vertices:
        ws = [g.weight for g in v.groups if names.get(g.group) in deform_names and g.weight > 1e-4]
        if not ws:
            none += 1; continue
        if abs(sum(ws) - 1.0) > SUM_TOL: bad_sum += 1
        if len(ws) > MAX_INFL: over += 1
    out["skin"][m.name] = {"verts": len(m.data.vertices), "unweighted": none, "sum_not_1": bad_sum, f"over_{MAX_INFL}_influences": over}

# ---- 3. controls: Rigify IK/FK switches and control count (video 7:13-11:56) -------------------------------------------
pb = rig.pose.bones
switches = {p.name: round(float(p["IK_FK"]), 2) for p in pb if "IK_FK" in p.keys()}
ctrls = [p.name for p in pb if not p.bone.use_deform and p.custom_shape is not None]
out["controls"] = {"ik_fk_switches": switches, "control_count": len(ctrls),
                   "limbs_missing_switch": [s for s in ("upper_arm_parent.L", "upper_arm_parent.R", "thigh_parent.L", "thigh_parent.R") if s in pb and s not in switches]}

with open(bpy.path.abspath(REPORT) if REPORT.startswith("//") else REPORT, "w") as f:
    json.dump(out, f, indent=2)
print(json.dumps(out, indent=2)[:3000])

# ---- range-of-motion check pose ------------------------------------------------------------------------------------
if POSE:
    def rot(name, axis, deg):
        p = pb.get(name)
        if p:
            p.rotation_mode = "XYZ"; setattr(p.rotation_euler, axis, math.radians(deg))
    for side in ("L", "R"):
        if f"upper_arm_parent.{side}" in pb: pb[f"upper_arm_parent.{side}"]["IK_FK"] = 1.0   # FK so rotations apply
        if f"thigh_parent.{side}" in pb: pb[f"thigh_parent.{side}"]["IK_FK"] = 1.0
    rot("forearm_fk.L", "x", 90); rot("upper_arm_fk.L", "z", -60)      # elbow 90: the 50/50 band should curve, not crease
    rot("shin_fk.R", "x", 90); rot("thigh_fk.R", "x", -45)            # knee 90
    rot("head", "z", 35)
    bpy.context.view_layer.update()
    sc = bpy.context.scene
    cam = bpy.data.objects.new("AUDIT_CAM", bpy.data.cameras.new("AUDIT_CAM")); sc.collection.objects.link(cam)
    h = max((rig.matrix_world @ b.head_local).z for b in rig.data.bones)
    cam.location = Vector((h * 0.9, -h * 2.2, h * 0.6)); cam.rotation_euler = (math.radians(80), 0, math.radians(22))
    sun = bpy.data.objects.new("AUDIT_KEY", bpy.data.lights.new("AUDIT_KEY", "SUN")); sc.collection.objects.link(sun)
    sun.data.color = (1.0, 0.82, 0.55); sun.rotation_euler = (math.radians(50), 0, math.radians(-30))   # bible gold key
    sc.camera = cam; sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items} else "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    sc.render.filepath = POSE
    bpy.ops.render.render(write_still=True)
    print("pose check ->", POSE)
