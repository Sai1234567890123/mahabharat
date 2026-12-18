"""Give crowd rigs staggered, varied NLA loops (study 128). Blender 5.x.
blender -b shot.blend -P crowd_variety.py -- --clips march:3,idle_shift:2 [--match soldier] [--seed 21] [--still 8] [--save out.blend]"""
import bpy, csv, os, random, sys, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--clips", required=True, help="action:weight,...")
ap.add_argument("--match", default="soldier"); ap.add_argument("--seed", type=int, default=21)
ap.add_argument("--still", type=float, default=8.0, help="metres from camera where only the idle clip is used")
ap.add_argument("--save", default="")
a = ap.parse_args(argv)

rng = random.Random(a.seed)
sc = bpy.context.scene; f0, f1 = sc.frame_start, sc.frame_end
pool = []
for item in a.clips.split(","):
    name, _, w = item.partition(":")
    act = bpy.data.actions.get(name)
    if act is None:
        print("MISSING action", name); continue
    pool += [act] * max(1, int(w or 1))
idle = next((p for p in pool if "idle" in p.name.lower()), pool[0])
cam = sc.camera
rows = []

for rig in sorted((o for o in sc.objects if o.type == "ARMATURE" and a.match in o.name.lower()), key=lambda o: o.name):
    near = cam and (rig.matrix_world.translation - cam.matrix_world.translation).length < a.still
    act = idle if near else rng.choice(pool)
    ad = rig.animation_data or rig.animation_data_create()
    ad.action = None
    for t in list(ad.nla_tracks):
        if t.name.startswith("CROWD"):
            ad.nla_tracks.remove(t)
    track = ad.nla_tracks.new(); track.name = "CROWD_loop"
    length = act.frame_range[1] - act.frame_range[0]
    speed = rng.uniform(0.85, 1.15)
    offset = rng.uniform(0, length)                      # no two neighbours in step
    start = int(f0 - offset)
    strip = track.strips.new(act.name, start, act)
    strip.scale = 1.0 / speed
    strip.repeat = max(1.0, (f1 - start) / (length * strip.scale) + 1)
    strip.blend_in = rng.randint(2, 6)
    mirror = bpy.data.actions.get(act.name + ".mirror")
    if mirror and rng.random() < 0.5:                    # half the ranks use the mirrored clip if one exists
        strip.action = mirror
    rows.append((rig.name, strip.action.name, round(offset, 1), round(speed, 3)))

out = bpy.path.abspath("//crowd_variety.csv") if bpy.data.filepath else "crowd_variety.csv"
with open(out, "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["rig", "clip", "offset_frames", "speed"]); w.writerows(rows)
print("crowd variety:", len(rows), "rigs ->", out)
if a.save:
    bpy.ops.wm.save_as_mainfile(filepath=a.save, copy=True)
