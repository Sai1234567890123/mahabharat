"""Export two key poses + a deform-only BVH from a Rigify hero rig, or import an AI in-between back (study 124).
blender -b <rig.blend> -P pose_bridge.py -- --export --start 1 --end 24 --out <dir>
blender <rig.blend> -P pose_bridge.py -- --import <file.bvh> --frame 1"""
import bpy, json, os, sys, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--export", action="store_true"); ap.add_argument("--import", dest="bvh")
ap.add_argument("--start", type=int, default=1); ap.add_argument("--end", type=int, default=24)
ap.add_argument("--frame", type=int, default=1); ap.add_argument("--out", default="unimate_out")
a = ap.parse_args(argv)

rig = next(o for o in bpy.data.objects if o.type == "ARMATURE" and "DEF-spine" in o.data.bones)
scene = bpy.context.scene

# DEF bone -> FK control on our Rigify rigs (names from studio/tools/blender/hero_rig.py)
RETARGET = {"DEF-spine": "hips", "DEF-spine.003": "chest", "DEF-spine.005": "neck", "DEF-spine.006": "head"}
for s in ("L", "R"):
    RETARGET.update({f"DEF-upper_arm.{s}": f"upper_arm_fk.{s}", f"DEF-forearm.{s}": f"forearm_fk.{s}",
                     f"DEF-hand.{s}": f"hand_fk.{s}", f"DEF-thigh.{s}": f"thigh_fk.{s}",
                     f"DEF-shin.{s}": f"shin_fk.{s}", f"DEF-foot.{s}": f"foot_fk.{s}"})


def deform_copy():
    """plain armature with only DEF bones, each constrained to its twin on the rig, so BVH export is clean"""
    bpy.ops.object.select_all(action="DESELECT"); rig.select_set(True); bpy.context.view_layer.objects.active = rig
    bpy.ops.object.duplicate(); dup = bpy.context.object; dup.name = rig.name + "_deform"
    dup.animation_data_clear()
    bpy.ops.object.mode_set(mode="EDIT")
    for eb in list(dup.data.edit_bones):
        if not eb.name.startswith("DEF-"):
            dup.data.edit_bones.remove(eb)
    bpy.ops.object.mode_set(mode="POSE")
    for pb in dup.pose.bones:
        for c in list(pb.constraints):
            pb.constraints.remove(c)
        c = pb.constraints.new("COPY_TRANSFORMS"); c.target = rig; c.subtarget = pb.name
    bpy.ops.nla.bake(frame_start=a.start, frame_end=a.end, only_selected=False, visual_keying=True,
                     clear_constraints=True, bake_types={"POSE"})
    bpy.ops.object.mode_set(mode="OBJECT")
    return dup


def pose_at(arm, f):
    scene.frame_set(f)
    return {pb.name: list(pb.rotation_quaternion) for pb in arm.pose.bones}


if a.export:
    os.makedirs(a.out, exist_ok=True)
    dup = deform_copy()
    for tag, f in (("start", a.start), ("end", a.end)):
        json.dump({"rig": rig.name, "frame": f, "rot_quat": pose_at(dup, f)},
                  open(os.path.join(a.out, f"{tag}_pose.json"), "w"), indent=1)
    bpy.ops.object.select_all(action="DESELECT"); dup.select_set(True); bpy.context.view_layer.objects.active = dup
    bpy.ops.export_anim.bvh(filepath=os.path.join(a.out, f"{rig.name}_deform.bvh"),
                            frame_start=a.start, frame_end=a.end, root_transform_only=True)
    print("exported", a.out)

elif a.bvh:
    bpy.ops.import_anim.bvh(filepath=a.bvh, frame_start=a.frame, update_scene_duration=True)
    src = bpy.context.object
    n = int(src.animation_data.action.frame_range[1]) if src.animation_data else a.frame + 24
    bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="POSE")
    if rig.animation_data and rig.animation_data.action:
        rig.animation_data.action = rig.animation_data.action.copy()   # keep the original action untouched
    for d, ctrl in RETARGET.items():
        if d in src.pose.bones and ctrl in rig.pose.bones:
            c = rig.pose.bones[ctrl].constraints.new("COPY_ROTATION"); c.name = "AI_retarget"
            c.target = src; c.subtarget = d; c.target_space = c.owner_space = "LOCAL"
    bpy.ops.pose.select_all(action="SELECT")
    bpy.ops.nla.bake(frame_start=a.frame, frame_end=n, only_selected=True, visual_keying=True, bake_types={"POSE"})
    for pb in rig.pose.bones:
        for c in [c for c in pb.constraints if c.name.startswith("AI_retarget")]:
            pb.constraints.remove(c)
    rig.animation_data.action.name = "AI_inbetween_" + os.path.splitext(os.path.basename(a.bvh))[0]
    bpy.ops.object.mode_set(mode="OBJECT"); bpy.data.objects.remove(src)
    print("imported into action", rig.animation_data.action.name)
