"""Add weight to a light-prop capture, and lay library grips on top (study 037: plastic props make arms move too
fast, so teams taped weights to them or re-injected heft by hand; hands come from a library, not capture).
Blender 5.x, inside a shot or rig .blend:
  blender -b <shot.blend> -P prop_weight_layer.py -- --rig arjuna_hero_v4 --hand hand_ik.L --mass 1.8 \
        [--grip bow_grip_L --grip-frames 1-60] [--save]
1 Reads the hand control's world path from the current action, low-pass filters it with a mass-dependent lag
  (heavier = slower to start and stop) and a small sag, and writes the difference into a NEW action on an additive
  NLA track 'WEIGHT_<hand>' (influence 1). The original capture is untouched; mute the track to compare.
2 Optional --grip: keys the named pose from grip_library.json on the fingers in another additive track 'GRIP_<name>'
  using the same finger convention as studio/tools/blender/anim_lib.py (Hero.fingers).
Not run in the study container (no Blender there)."""
import bpy, sys, os, json, math, argparse
from mathutils import Vector, Quaternion

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--rig", required=True)
ap.add_argument("--hand", required=True, help="IK hand control bone, e.g. hand_ik.L")
ap.add_argument("--mass", type=float, default=1.5, help="kg of the real prop (Gandiva-size bow ~1.5-2)")
ap.add_argument("--grip", default="")
ap.add_argument("--grip-frames", default="")
ap.add_argument("--save", action="store_true")
a = ap.parse_args(argv)
sc = bpy.context.scene
rig = bpy.data.objects[a.rig]
pb = rig.pose.bones[a.hand]
ad = rig.animation_data or rig.animation_data_create()
f0, f1 = sc.frame_start, sc.frame_end

# ---- 1 sample the captured hand path (pose space) --------------------------------------------------------
path = []
for f in range(f0, f1 + 1):
    sc.frame_set(f)
    path.append(pb.matrix.translation.copy())

# critically damped follower: time constant grows with mass (0.03 s per kg, at least 1 frame)
fps = sc.render.fps / sc.render.fps_base
tau = max(1.0 / fps, 0.03 * a.mass)
k = 1.0 - math.exp(-1.0 / (fps * tau))
sag = 0.004 * a.mass                       # metres of droop per kg, in pose space -Z
follow = [path[0].copy()]
vel = Vector((0, 0, 0))
for p in path[1:]:
    # second-order lag: accelerate toward the captured point, damped
    acc = (p - follow[-1]) * k * k * fps * fps - vel * 2 * k * fps
    vel = vel + acc / fps
    follow.append(follow[-1] + vel / fps)
deltas = [(fo - p) + Vector((0, 0, -sag)) for fo, p in zip(follow, path)]

# ---- write an additive action on its own NLA track --------------------------------------------------------
act = bpy.data.actions.new(f"WEIGHT_{a.hand}_{a.mass:.1f}kg")
prev = ad.action
ad.action = act
for i, f in enumerate(range(f0, f1 + 1)):
    rest_loc = pb.location.copy()
    pb.location = deltas[i]
    pb.keyframe_insert("location", frame=f, group="weight")
    pb.location = rest_loc
ad.action = prev
tr = ad.nla_tracks.new(); tr.name = f"WEIGHT_{a.hand}"
st = tr.strips.new(act.name, f0, act); st.blend_type = "ADD"; st.influence = 1.0
mx = max(d.length for d in deltas)
print(f"[037] {act.name}: tau {tau*1000:.0f} ms, sag {sag*100:.1f} cm, max offset {mx*100:.1f} cm on {a.hand}")

# ---- 2 grip from the library -----------------------------------------------------------------------------
if a.grip:
    lib = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "grip_library.json")))
    g = lib[a.grip]
    g0, g1 = (int(v) for v in a.grip_frames.split("-")) if a.grip_frames else (f0, f1)
    gact = bpy.data.actions.new(f"GRIP_{a.grip}")
    prev = ad.action; ad.action = gact
    th = g["curl"] * 0.55 if g.get("thumb") is None else g["thumb"]
    for i, fn in enumerate(["f_index", "f_middle", "f_ring", "f_pinky", "thumb"]):
        c = 0.0 if (g["point"] and fn == "f_index") else (th if fn == "thumb" else g["curl"])
        for kk in ("01", "02", "03"):
            n = f"{fn}.{kk}.{g['side']}"
            if n not in rig.pose.bones: continue
            b = rig.pose.bones[n]; b.rotation_mode = "QUATERNION"
            for fr in (g0, g1):
                b.rotation_quaternion = Quaternion((1, 0, 0), math.radians(c))
                b.keyframe_insert("rotation_quaternion", frame=fr, group="grip")
            b.rotation_quaternion = Quaternion()
        m = f"{fn}.01_master.{g['side']}"
        if m in rig.pose.bones and fn != "thumb":
            b = rig.pose.bones[m]; b.rotation_mode = "QUATERNION"
            for fr in (g0, g1):
                b.rotation_quaternion = Quaternion((0, 0, 1), math.radians(g["spread"] * (i - 1.5)))
                b.keyframe_insert("rotation_quaternion", frame=fr, group="grip")
            b.rotation_quaternion = Quaternion()
    ad.action = prev
    gt = ad.nla_tracks.new(); gt.name = f"GRIP_{a.grip}"
    gs = gt.strips.new(gact.name, g0, gact); gs.blend_type = "COMBINE"
    gs.blend_in = gs.blend_out = 3
    print(f"[037] grip {a.grip} on frames {g0}-{g1} ({g['use']})")

if a.save:
    bpy.ops.wm.save_mainfile()
