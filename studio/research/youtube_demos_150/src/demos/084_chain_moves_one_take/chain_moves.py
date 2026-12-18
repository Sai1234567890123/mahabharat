"""084 chain two captured moves into one continuous take (A14 head_hit_kneel -> A15 rise_hair_bow, Arjuna).

From study 084 (FxForge, "I try to remake avatar with free software", 8:35-9:08): record each action
separately, copy them onto one armature, line up the timing, parent the base bone to an empty and key the
empty so every action happens in one spot, bake the root motion, then smooth the seams in the graph editor
(Alt+O). Our moves pipeline (studio/tools/moves_automation) already plays ONE MOV_<folder> action per hero per
shot; this script is the missing step for a hero who plays two moves back to back without a cut.

What it does (Blender 5.x, rig + actions from the retarget's <hero>_moves_captured.blend, read only):
  1. appends <HERO>_rig and the MOV_ actions;
  2. puts move A on NLA track 1 and move B on track 2, B starting --overlap frames before A ends, with
     blend_in on B (the crossfade);
  3. measures the world position of the root bone (torso) at A's last frame and at B's first frame; the floor-plane
     difference is the offset B needs so it continues from where A ended (the video keys a parent empty for this;
     here the offset is added to B only, weighted by B's blend so A is not moved during the crossfade);
  4. bakes the result to one action CHAIN_<A>_<B> on the rig, every frame, offset folded into the root bone,
     so the render file needs no NLA;
  5. smooths the keys in a window around the seam (the scripted Alt+O: a few passes of neighbour averaging),
     and writes a small report: seam frame, root jump that was removed, largest rotation step left at the seam.

Run:
  blender -b -P chain_moves.py -- --captures <captures dir> --hero arjuna \
      --moves move05_head_hit_kneel,move06_rise_hair_bow --overlap 8 --smooth 6 --out chain_A14_A15.blend
"""
import argparse
import json
import os
import re
import sys

import bpy

ROOT_BONE = "torso"


def args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--captures", required=True)
    p.add_argument("--hero", default="arjuna")
    p.add_argument("--moves", default="move05_head_hit_kneel,move06_rise_hair_bow")
    p.add_argument("--overlap", type=int, default=8, help="crossfade frames")
    p.add_argument("--smooth", type=int, default=6, help="half width of the smoothing window at the seam")
    p.add_argument("--passes", type=int, default=3)
    p.add_argument("--fps", type=int, default=24)
    p.add_argument("--out", default="chain.blend")
    return p.parse_args(argv)


def fcurves(act):
    out = list(getattr(act, "fcurves", []) or [])
    for layer in getattr(act, "layers", []):
        for st in layer.strips:
            for bag in getattr(st, "channelbags", []):
                out += list(bag.fcurves)
    return out


def bones_of(act):
    names = []
    for fc in fcurves(act):
        m = re.match(r'pose\.bones\["(.+?)"\]', fc.data_path)
        if m and m.group(1) not in names:
            names.append(m.group(1))
    return names


def load(captures, hero, folders):
    path = os.path.join(captures, f"{hero}_moves_captured.blend")
    tag = hero.upper()
    want = [f"MOV_{f}" for f in folders]
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        missing = [w for w in want if w not in src.actions]
        if missing:
            raise SystemExit(f"missing actions in {path}: {missing}")
        dst.objects = [n for n in src.objects if n == f"{tag}_rig"]
        dst.actions = want
    rig = dst.objects[0]
    bpy.context.scene.collection.objects.link(rig)
    return rig, list(dst.actions)


def strip(track, act, start):
    s = track.strips.new(act.name, int(start), act)
    if hasattr(s, "action_slot") and s.action_slot is None and len(getattr(act, "slots", [])):
        s.action_slot = act.slots[0]
    s.extrapolation = "HOLD_FORWARD"
    s.blend_type = "REPLACE"
    return s


def root_world(rig, frame):
    bpy.context.scene.frame_set(frame)
    return (rig.matrix_world @ rig.pose.bones[ROOT_BONE].matrix).to_translation()


def smooth_window(act, centre, half, passes):
    """neighbour averaging of keys in [centre-half, centre+half], ends fixed: a scripted Alt+O"""
    for fc in fcurves(act):
        kps = fc.keyframe_points
        idx = [i for i, k in enumerate(kps) if abs(k.co.x - centre) <= half]
        if len(idx) < 3:
            continue
        for _ in range(passes):
            vals = [k.co.y for k in kps]
            for i in idx:
                if 0 < i < len(kps) - 1:
                    kps[i].co.y = 0.25 * vals[i - 1] + 0.5 * vals[i] + 0.25 * vals[i + 1]
        fc.update()


def main():
    a = args()
    folders = [f.strip() for f in a.moves.split(",") if f.strip()]
    if len(folders) < 2:
        raise SystemExit("give at least two moves")
    sc = bpy.context.scene
    sc.render.fps = a.fps
    rig, acts = load(a.captures, a.hero, folders)

    ad = rig.animation_data or rig.animation_data_create()
    ad.action = None
    for t in list(ad.nla_tracks):
        ad.nla_tracks.remove(t)

    report = {"hero": a.hero, "moves": folders, "seams": []}
    start = 1
    prev = None
    offsets = []                               # (crossfade start, length, world offset) per later move
    total = None
    for act in acts:
        tr = ad.nla_tracks.new()
        tr.name = act.name
        if prev is not None:
            start = int(prev.frame_end) - a.overlap
        s = strip(tr, act, start)
        if prev is not None:
            seam = int(prev.frame_end)
            # where A leaves the root vs where B would start it, measured with B soloed and with A soloed
            tr.mute = True
            end_a = root_world(rig, seam)
            tr.mute = False
            for t in ad.nla_tracks:
                if t is not tr:
                    t.mute = True
            start_b = root_world(rig, start)
            for t in ad.nla_tracks:
                t.mute = False
            shift = end_a - start_b
            shift.z = 0.0                      # keep feet on the ground; only slide in the floor plane
            s.blend_in = a.overlap             # set after measuring: at blend_in 0 B is not visible
            total = shift if total is None else total + shift
            offsets.append((start, a.overlap, total.copy()))
            report["seams"].append({"frame": seam, "crossfade_from": start,
                                    "root_jump_m_before": round(shift.length, 3)})
        prev = s
    end = int(prev.frame_end)
    sc.frame_start, sc.frame_end = 1, end

    def offset_at(f):
        # lerp(A, B + d, w) = lerp(A, B, w) + w * d for a linear crossfade
        out = None
        for st, ln, d in offsets:
            w = min(1.0, max(0.0, (f - st) / max(1, ln)))
            if w > 0:
                out = d * w if out is None else out.lerp(d, w)
        return out

    # bake: NLA -> one action on the rig, B's offset folded into the root bone
    names = []
    for act in acts:
        names += [b for b in bones_of(act) if b not in names]
    pbs = [rig.pose.bones[b] for b in names if b in rig.pose.bones]
    frames = list(range(1, end + 1))
    poses = []
    for f in frames:
        sc.frame_set(f)
        poses.append([(pb.rotation_mode, pb.rotation_quaternion.copy(), pb.rotation_euler.copy(), pb.location.copy())
                      for pb in pbs])
    for t in ad.nla_tracks:
        t.mute = True
    chain = bpy.data.actions.new("CHAIN_" + "_".join(f.split("_")[0] for f in folders))
    ad.action = chain
    rb = rig.pose.bones.get(ROOT_BONE)
    to_rest = (rig.matrix_world.to_3x3() @ rb.bone.matrix_local.to_3x3()).inverted() if rb else None
    for f, pose in zip(frames, poses):
        off = offset_at(f)
        for pb, (mode, q, e, loc) in zip(pbs, pose):
            pb.location = loc
            if pb is rb and off is not None:
                pb.location = loc + to_rest @ off   # world offset in the root bone's rest space
            if mode == "QUATERNION":
                pb.rotation_quaternion = q
                pb.keyframe_insert("rotation_quaternion", frame=f)
            else:
                pb.rotation_euler = e
                pb.keyframe_insert("rotation_euler", frame=f)
            pb.keyframe_insert("location", frame=f)

    for s in report["seams"]:
        smooth_window(chain, s["frame"], a.smooth, a.passes)
        # what is left at the seam: largest per-frame change of any rotation channel
        worst = 0.0
        for fc in fcurves(chain):
            if "rotation" in fc.data_path:
                v0 = fc.evaluate(s["frame"] - 1)
                v1 = fc.evaluate(s["frame"])
                worst = max(worst, abs(v1 - v0))
        s["max_rot_step_at_seam"] = round(worst, 4)

    out = os.path.abspath(a.out)
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
    with open(out + ".chain.json", "w") as fh:
        json.dump(report, fh, indent=2)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
