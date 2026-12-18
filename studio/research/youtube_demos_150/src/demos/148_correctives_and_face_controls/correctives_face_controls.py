"""Study 148 demo: ROM test action, driven corrective shape keys, face control bones (Blender 5.x, Rigify hero rig).

blender arjuna_hero_v4.blend -b -P correctives_face_controls.py -- --stage rom --stage correctives --stage face --save out.blend
"""
import math
import os
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
STAGES = [argv[i + 1] for i, a in enumerate(argv) if a == "--stage"] or ["rom"]
SAVE = argv[argv.index("--save") + 1] if "--save" in argv else None
if SAVE and os.path.abspath(SAVE) == os.path.abspath(bpy.data.filepath):
    sys.exit("refusing to overwrite the input file (folder law 1)")

rig = next(o for o in bpy.data.objects if o.type == "ARMATURE" and "DEF-spine" in o.data.bones)
meshes = [o for o in bpy.data.objects if o.type == "MESH" and any(m.type == "ARMATURE" and m.object == rig for m in o.modifiers)]
body = max(meshes, key=lambda o: len(o.data.vertices))           # the welded TRELLIS body
head = next((o for o in meshes if o.data.shape_keys and "smile_L" in o.data.shape_keys.key_blocks), None)


def pose_key(frame, rots):
    """rots: {pose bone: (x, y, z) degrees}; everything else stays at rest."""
    for name, r in rots.items():
        pb = rig.pose.bones.get(name)
        if pb is None:
            continue
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = [math.radians(a) for a in r]
        pb.keyframe_insert("rotation_euler", frame=frame)


def stage_rom():
    """Ten-frame holds of extreme poses (course ch6: paint against poses, not the rest pose)."""
    rig.animation_data_create()
    act = bpy.data.actions.new("ROM_test")
    rig.animation_data.action = act
    rest = {n: (0, 0, 0) for n in ("upper_arm_fk.L", "upper_arm_fk.R", "forearm_fk.L", "forearm_fk.R",
                                   "thigh_fk.L", "thigh_fk.R", "shin_fk.L", "shin_fk.R", "torso", "head")}
    poses = [
        (1, {}),
        (10, {"upper_arm_fk.L": (0, 0, 80), "upper_arm_fk.R": (0, 0, -80)}),       # arms up
        (20, {"upper_arm_fk.L": (-80, 0, 0), "upper_arm_fk.R": (-80, 0, 0)}),      # arms forward
        (30, {"forearm_fk.L": (140, 0, 0), "forearm_fk.R": (140, 0, 0)}),          # elbows bent: fix_elbow
        (40, {"thigh_fk.L": (-90, 0, 0), "thigh_fk.R": (-30, 0, 0)}),              # high knee / split
        (50, {"shin_fk.L": (120, 0, 0), "shin_fk.R": (120, 0, 0)}),                # knees bent: fix_knee
        (60, {"torso": (0, 0, 35)}),                                               # spine twist
        (70, {"head": (20, 0, 50)}),                                               # head turn + nod
        (80, {}),
    ]
    for f, p in poses:
        pose_key(f, {**rest, **p})
        pose_key(f + 9, {**rest, **p})
    # make the arm and leg chains use FK while testing
    for side in "LR":
        for parent in (f"upper_arm_parent.{side}", f"thigh_parent.{side}"):
            if parent in rig.pose.bones and "IK_FK" in rig.pose.bones[parent]:
                rig.pose.bones[parent]["IK_FK"] = 1.0
    bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, 89
    print("[d148] ROM_test action: 1-89")


def add_corrective(obj, key, bone, lo_deg=90.0, hi_deg=140.0):
    if not obj.data.shape_keys:
        obj.shape_key_add(name="Basis", from_mix=False)
    kb = obj.data.shape_keys.key_blocks.get(key) or obj.shape_key_add(name=key, from_mix=False)
    kb.slider_min, kb.slider_max = 0.0, 1.0
    fc = kb.driver_add("value")
    drv = fc.driver
    drv.type = "SCRIPTED"
    var = drv.variables.new()
    var.name = "bend"
    var.type = "TRANSFORMS"
    t = var.targets[0]
    t.id = rig
    t.bone_target = bone
    t.transform_type = "ROT_X"
    t.transform_space = "LOCAL_SPACE"
    t.rotation_mode = "SWING_TWIST_Y"     # bend only, ignore forearm twist
    lo, hi = math.radians(lo_deg), math.radians(hi_deg)
    drv.expression = f"min(max((abs(bend) - {lo:.4f}) / {hi - lo:.4f}, 0), 1)"
    print(f"[d148] {obj.name}:{key} <- {bone} {lo_deg}-{hi_deg} deg")


def stage_correctives():
    for side in "LR":
        add_corrective(body, f"fix_elbow_{side}", f"DEF-forearm.{side}")
        add_corrective(body, f"fix_knee_{side}", f"DEF-shin.{side}", 60.0, 120.0)


# control bone -> list of (shape key, local axis index, gain); 1 cm of travel = key value 1
FACE_MAP = {
    "CTL-mouth_corner.L": [("smile_L", 2, 100.0), ("frown", 2, -50.0)],
    "CTL-mouth_corner.R": [("smile_R", 2, 100.0), ("frown", 2, -50.0)],
    "CTL-brow.L": [("brow_up", 2, 50.0), ("brow_sad", 2, -50.0)],
    "CTL-brow.R": [("brow_up", 2, 50.0), ("brow_angry", 2, -50.0)],
    "CTL-jaw": [("jaw_open", 2, -100.0)],
}
# rest positions as offsets from the head bone head, in metres (front is -Y); tune per hero
FACE_POS = {
    "CTL-mouth_corner.L": (0.028, -0.11, -0.055), "CTL-mouth_corner.R": (-0.028, -0.11, -0.055),
    "CTL-brow.L": (0.035, -0.11, 0.045), "CTL-brow.R": (-0.035, -0.11, 0.045), "CTL-jaw": (0.0, -0.12, -0.09),
}


def stage_face():
    if head is None:
        print("[d148] no face_rig head with smile_L found; skip face stage")
        return
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    eb = rig.data.edit_bones
    hb = eb.get("head") or eb.get("ORG-spine.006")
    coll = rig.data.collections.get("Face controls") or rig.data.collections.new("Face controls")
    for name, off in FACE_POS.items():
        b = eb.get(name) or eb.new(name)
        b.head = hb.head + Vector(off)
        b.tail = b.head + Vector((0, -0.01, 0))
        b.parent = hb
        b.use_deform = False
        coll.assign(b)
    bpy.ops.object.mode_set(mode="POSE")
    for name in FACE_POS:
        pb = rig.pose.bones[name]
        pb.lock_location = (True, True, False)       # one axis only, as in the course
        pb.lock_rotation = (True, True, True)
        pb.lock_scale = (True, True, True)
        lim = pb.constraints.new("LIMIT_LOCATION")
        lim.use_min_z = lim.use_max_z = True
        lim.min_z, lim.max_z = -0.01, 0.01
        lim.owner_space = "LOCAL"
    bpy.ops.object.mode_set(mode="OBJECT")
    keys = head.data.shape_keys.key_blocks
    for name, targets in FACE_MAP.items():
        for key, axis, gain in targets:
            if key not in keys:
                continue
            fc = keys[key].driver_add("value")
            d = fc.driver
            v = d.variables.get(name.replace(".", "_")) or d.variables.new()
            v.name = name.replace("-", "_").replace(".", "_")
            v.type = "TRANSFORMS"
            v.targets[0].id = rig
            v.targets[0].bone_target = name
            v.targets[0].transform_type = "LOC_" + "XYZ"[axis]
            v.targets[0].transform_space = "LOCAL_SPACE"
            # several controls may feed one key (frown): sum their clamped contributions
            terms = [t for t in d.expression.split(" + ") if t and t != "0"] if d.type == "SCRIPTED" else []
            terms.append(f"max({v.name} * {gain}, 0)")
            d.type = "SCRIPTED"
            d.expression = " + ".join(terms)
    print("[d148] face controls ->", ", ".join(FACE_MAP))


for s in STAGES:
    {"rom": stage_rom, "correctives": stage_correctives, "face": stage_face}[s]()
if SAVE:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(SAVE))
    print("[d148] saved", SAVE)
