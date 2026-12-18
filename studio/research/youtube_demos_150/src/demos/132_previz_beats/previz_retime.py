"""Speed-ramp an animated object's motion into a new action (study 132). Blender 5.x.
blender shot.blend -P previz_retime.py -- --object CAM_A06 --ramp 1-30:1.0,31-44:0.35,45-52:2.5,53-96:1.0"""
import bpy, sys, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument("--object", required=True); ap.add_argument("--ramp", required=True)
ap.add_argument("--save", default="")
a = ap.parse_args(argv)
sc = bpy.context.scene
ob = bpy.data.objects[a.object]
orig = ob.animation_data.action

segments = []
for part in a.ramp.split(","):
    rng, sp = part.split(":"); s, e = map(int, rng.split("-")); segments.append((s, e, float(sp)))


def sample(frame):
    """world matrix of the object at a fractional source frame"""
    sc.frame_set(int(frame), subframe=frame - int(frame))
    return ob.matrix_world.copy()


# walk the source timeline at each segment's speed: speed < 1 stretches (slow), > 1 compresses (fast)
samples, src, out = [], float(segments[0][0]), segments[0][0]
for s, e, sp in segments:
    while src < e + 1e-6:
        samples.append((out, sample(src)))
        src += sp; out += 1
    src = max(src, float(e))

new = bpy.data.actions.new(f"{ob.name}_ramped")
ob.animation_data.action = new
for f, mw in samples:
    ob.matrix_world = mw
    ob.keyframe_insert("location", frame=f); ob.keyframe_insert("rotation_euler", frame=f)
print(f"{ob.name}: source {segments[0][0]}-{segments[-1][1]} -> ramped {samples[0][0]}-{samples[-1][0]} "
      f"({len(samples)} frames); original action '{orig.name}' kept")
sc.frame_end = max(sc.frame_end, samples[-1][0])
if a.save:
    bpy.ops.wm.save_as_mainfile(filepath=a.save, copy=True)
