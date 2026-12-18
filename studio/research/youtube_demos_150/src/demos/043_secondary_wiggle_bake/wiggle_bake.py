"""Bake "wiggle" secondary motion onto bone chains as an extra NLA layer (study 043, FilmCore: after mocap and
retargeting, wiggle on spines and thighs made the monsters feel heavy; tails got a physics asset in Unreal whose
motion was recorded back into the shot). Same settings as the Wiggle Bone panel in the video (3:29).

Blender 5.x, inside a shot or rig .blend that already has the body animation:
  blender -b <shot.blend> -P wiggle_bake.py -- --rig arjuna_hero_v4 --chain "sash.001>sash.002>sash.003" \
        --chain "dhoti_back.001>dhoti_back.002" --stiffness 0.2 --damping 0.2 --amp 30 --gravity 0.5 [--save]
For each chain, a damped spring follows each bone's animated tail; the lag is turned into a rotation offset
(clamped to --amp degrees) and keyed on a NEW action in an NLA track 'WIGGLE' with blend type Combine, so the
original animation is untouched: mute the track to compare. Use for: sash and dhoti ends, hair locks, the
uttariya scarf, chariot banners and flag cloth, Ganesha's trunk tip, bow strings after release.
Not run in the study container (no Blender there)."""
import bpy, sys, math, argparse
from mathutils import Vector, Quaternion

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--rig", required=True)
ap.add_argument("--chain", action="append", required=True, help='bones root to tip, joined by ">"')
ap.add_argument("--stiffness", type=float, default=0.2)
ap.add_argument("--damping", type=float, default=0.2)
ap.add_argument("--amp", type=float, default=30.0, help="max rotation offset in degrees")
ap.add_argument("--gravity", type=float, default=0.5, help="metres/s^2 scale x 9.81 pull on the spring tip")
ap.add_argument("--twos", action="store_true", help="key the offsets on twos (bible: animation on twos)")
ap.add_argument("--save", action="store_true")
a = ap.parse_args(argv)

sc = bpy.context.scene
rig = bpy.data.objects[a.rig]
fps = sc.render.fps / sc.render.fps_base
dt = 1.0 / fps
f0, f1 = sc.frame_start, sc.frame_end
chains = [c.split(">") for c in a.chain]
for c in chains:
    for b in c:
        assert b in rig.pose.bones, "no bone " + b

ad = rig.animation_data or rig.animation_data_create()
old = ad.nla_tracks.get("WIGGLE")
if old:
    ad.nla_tracks.remove(old)                    # re-bake from the clean animation

# 1 simulate: spring tip p chases the animated tail t of each bone
k = a.stiffness * 60.0                           # panel units -> per-second spring constant (tuned by eye)
c = a.damping * 12.0
g = Vector((0, 0, -9.81 * a.gravity))
amp = math.radians(a.amp)
state = {}
offsets = {b: {} for ch in chains for b in ch}
for f in range(f0, f1 + 1):
    sc.frame_set(f)
    for ch in chains:
        for b in ch:
            pb = rig.pose.bones[b]
            h = rig.matrix_world @ pb.head
            t = rig.matrix_world @ pb.tail
            p, v = state.get(b, (t.copy(), Vector()))
            acc = k * (t - p) - c * v + g
            v = v + acc * dt
            p = p + v * dt
            L = (t - h).length                    # keep bone length: project the tip back onto the sphere
            p = h + (p - h).normalized() * L
            state[b] = (p, v)
            q = (t - h).rotation_difference(p - h)          # world-space lag rotation
            ang = q.angle
            if ang > amp:
                q = Quaternion(q.axis, amp)
            bq = (rig.matrix_world @ pb.matrix).to_quaternion()
            offsets[b][f] = bq.inverted() @ q @ bq           # into the bone's own space

# 2 write offsets to a new action on a Combine NLA track
act = bpy.data.actions.new("WIGGLE_" + rig.name)

def fcurve(path, i):
    if hasattr(act, "fcurve_ensure_for_datablock"):          # Blender 4.4+/5.x layered actions
        ad = rig.animation_data or rig.animation_data_create()
        prev = ad.action; ad.action = act                     # 5.x wants the action assigned first
        try:
            return act.fcurve_ensure_for_datablock(rig, path, index=i)
        finally:
            ad.action = prev
    return act.fcurves.find(path, index=i) or act.fcurves.new(path, index=i)

step = 2 if a.twos else 1
for b, per in offsets.items():
    rig.pose.bones[b].rotation_mode = "QUATERNION"
    path = 'pose.bones["%s"].rotation_quaternion' % b
    fcs = [fcurve(path, i) for i in range(4)]
    for f in range(f0, f1 + 1, step):
        q = per[f]
        for i in range(4):
            kp = fcs[i].keyframe_points.insert(f, q[i])
            kp.interpolation = "CONSTANT" if a.twos else "BEZIER"

tr = ad.nla_tracks.new()
tr.name = "WIGGLE"
strip = tr.strips.new("WIGGLE", f0, act)
strip.blend_type = "COMBINE"
strip.influence = 1.0
print("[043] baked %d bones over %d frames into NLA track WIGGLE" % (len(offsets), f1 - f0 + 1))
if a.save:
    bpy.ops.wm.save_mainfile()
