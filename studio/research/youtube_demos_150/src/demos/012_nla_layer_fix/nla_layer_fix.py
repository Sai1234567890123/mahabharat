"""NLA layer fix: base clips stitched in the NLA plus a non-destructive Combine fix layer (study 012).
Blender 5.x:  blender -b <hero_rig.blend> -P nla_layer_fix.py -- [--bake] [options]
Not run in the study container (no Blender there)."""
import bpy, sys, os, math, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--rig", default="", help="armature object name (default: first armature)")
ap.add_argument("--bake", action="store_true", help="bake moves.bow_draw and moves.bow_release into two actions")
ap.add_argument("--tools", default=r"C:\Users\dharm\MahabharatBuild\studio\tools\blender")
ap.add_argument("--clips", default="", help="existing action names, comma separated, used when not baking")
ap.add_argument("--stitch", type=int, default=40, help="frame where clip 2 starts")
ap.add_argument("--blend", type=int, default=6, help="blend-in frames on clip 2")
ap.add_argument("--fix-bone", default="hand_ik.L")
ap.add_argument("--fix-loc", default="0,0,0.06")
ap.add_argument("--fix-rot", default="0,0,8", help="degrees XYZ")
ap.add_argument("--fix-frames", default="20,24,40,48", help="hold, offset, offset, hold")
ap.add_argument("--decimate", default="", help="bone:start:end, e.g. hand_fk.R:30:44")
ap.add_argument("--render", action="store_true")
ap.add_argument("--out", default="//nla_demo/hero")
a = ap.parse_args(argv)

scene = bpy.context.scene
scene.render.fps = 24
rig = bpy.data.objects.get(a.rig) or next(o for o in bpy.data.objects if o.type == "ARMATURE")
rig.animation_data_create()
ad = rig.animation_data


def bake_moves():
    """bake two library moves into their own actions (frames on twos, as pipeline step 8)"""
    sys.path.insert(0, a.tools)
    import anim_lib, moves
    kids = [o for o in bpy.data.objects if o.type == "MESH" and o.parent == rig]   # Hero(rig, body, head, visemes)
    body = max(kids, key=lambda o: len(o.data.vertices)) if kids else None
    head = next((o for o in kids if o.data.shape_keys), body)
    h = anim_lib.Hero(rig, body, head, {})
    out = []
    for name, fn, secs in (("bow_draw", moves.bow_draw, 1.6), ("bow_release", moves.bow_release, 0.8)):
        act = bpy.data.actions.new("CLIP_" + name)
        ad.action = act                                  # Blender 5.x assigns a slot automatically
        for f in range(0, int(secs * scene.render.fps) + 1, 2):
            h.reset(); fn(h, f / scene.render.fps); h.key_all(f + 1)
        out.append(act)
    ad.action = None
    return out


clips = bake_moves() if a.bake else [bpy.data.actions[n] for n in a.clips.split(",") if n]
if not clips and ad.action:
    clips = [ad.action]; ad.action = None

# 1-2. one track per clip, stitched with blend-in, extrapolation Nothing
for t in list(ad.nla_tracks):
    ad.nla_tracks.remove(t)
start = 1
for i, act in enumerate(clips):
    tr = ad.nla_tracks.new(); tr.name = act.name if act.name.startswith("CLIP_") else "CLIP_" + act.name
    s = tr.strips.new(act.name, a.stitch if i else start, act)
    s.extrapolation = "NOTHING"
    s.blend_type = "REPLACE"
    if i:
        s.blend_in = a.blend
    # root offset key at the join would go here for travelling moves (video 11:17); the archery clips stay in place

# 3. FIX layer: a new action on top in Combine mode, four keys on one bone
pb = rig.pose.bones.get(a.fix_bone)
if pb is None:
    raise SystemExit(f"bone {a.fix_bone} not on {rig.name}; try hand_fk.L")
fix = bpy.data.actions.new("FIX_" + a.fix_bone)
ad.action = fix
ad.action_blend_type = "COMBINE"
pb.rotation_mode = "QUATERNION"
loc = [float(v) for v in a.fix_loc.split(",")]
rot = [math.radians(float(v)) for v in a.fix_rot.split(",")]
f_hold, f_in, f_out, f_back = (int(v) for v in a.fix_frames.split(","))
from mathutils import Euler
for f, on in ((f_hold, 0), (f_in, 1), (f_out, 1), (f_back, 0)):
    pb.location = [v * on for v in loc]                 # Combine: these are offsets on top of the clips
    pb.rotation_quaternion = Euler([v * on for v in rot]).to_quaternion()
    pb.keyframe_insert("location", frame=f)
    pb.keyframe_insert("rotation_quaternion", frame=f)
# push the fix into its own track so the stack reads: clips below, FIX on top
tr = ad.nla_tracks.new(); tr.name = "FIX"
st = tr.strips.new(fix.name, f_hold, fix)
st.blend_type = "COMBINE"; st.extrapolation = "NOTHING"
ad.action = None
pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0)

def fcurves_of(act):
    """F-curves of an action: Blender 5.x layered actions keep them in channelbags"""
    if hasattr(act, "layers") and act.layers:
        for lay in act.layers:
            for strip in lay.strips:
                for bag in strip.channelbags:
                    yield from bag.fcurves
    elif hasattr(act, "fcurves"):
        yield from act.fcurves


# 4. optional decimate on a glitchy range of one bone's curves (the video's mocap clean-up)
if a.decimate:
    bone, f0, f1 = a.decimate.split(":"); f0, f1 = int(f0), int(f1)
    for act in clips:
        for fc in fcurves_of(act):
            if f'pose.bones["{bone}"]' not in fc.data_path:
                continue
            inner = [k for k in fc.keyframe_points if f0 < k.co.x < f1]
            for k in reversed(inner):                   # keep the ends, drop the jitter between them
                fc.keyframe_points.remove(k)
            fc.update()

# 5. save, optional render
out = bpy.path.abspath(a.out)
os.makedirs(os.path.dirname(out), exist_ok=True)
scene.frame_start, scene.frame_end = 1, max(f_back, a.stitch + 24) + 8
bpy.ops.wm.save_as_mainfile(filepath=out + "_nla.blend", copy=True)
if a.render:
    scene.render.resolution_x, scene.render.resolution_y = 960, 540
    try:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    except TypeError:
        scene.render.engine = "BLENDER_EEVEE"
    scene.render.filepath = out + "_####"
    bpy.ops.render.render(animation=True)
print("NLA tracks:", [t.name for t in ad.nla_tracks])
