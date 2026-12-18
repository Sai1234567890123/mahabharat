"""Study 099 demo: one reusable lighting system for every sc01 shot (Blender 5.x).
blender -b hermitage_set.blend -P beat_lights.py -- --beats beats.json [--save out.blend]
Stores each light's current energy as its base (custom prop d099_base) then keys base * beat value."""
import os, sys, json, argparse, bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument("--beats", required=True); ap.add_argument("--save")
a = ap.parse_args(argv)
cfg = json.load(open(a.beats)); fps = cfg["fps"]
scene = bpy.context.scene
scene.render.fps = fps

lights = []
for name in cfg["lights"]:
    ob = bpy.data.objects.get(name)
    if not ob or ob.type != "LIGHT":
        print(f"[D099] missing light {name}, skipped"); lights.append(None); continue
    if "d099_base" not in ob.data:
        ob.data["d099_base"] = ob.data.energy          # remember the hand-set level once
    if ob.data.animation_data:
        ob.data.animation_data_clear()                 # re-run safe: rebuild keys from beats.json
    lights.append(ob)

def key(ob, frame, mult, interp):
    ob.data.energy = ob.data["d099_base"] * mult
    ob.data.keyframe_insert("energy", frame=frame)
    for fc in ob.data.animation_data.action.fcurves if ob.data.animation_data.action else []:
        for kp in fc.keyframe_points:
            if int(kp.co.x) == frame:
                kp.interpolation = interp

for b in cfg["beats"]:
    f0, f1 = int(b["start_s"] * fps) + 1, int(b["end_s"] * fps)
    for ob, v, i in zip(lights, b["values"], range(4)):
        if not ob:
            continue
        if "ramp_from" in b:              # beat 6: world dims, lamp grows across the beat
            key(ob, f0, b["ramp_from"][i], "BEZIER"); key(ob, f1, v, "CONSTANT")
        elif "fade_frames" in b:          # beat 3: Brahma's gold fades out over N frames
            key(ob, f0, cfg["beats"][1]["values"][i], "LINEAR"); key(ob, f0 + b["fade_frames"], v, "CONSTANT")
        else:                             # hard cut: constant so the cut is clean
            key(ob, f0, v, "CONSTANT")
    print(f"[D099] {b['name']}: frames {f0}-{f1}")

scene.frame_start, scene.frame_end = 1, int(cfg["beats"][-1]["end_s"] * fps)
if a.save:
    bpy.ops.wm.save_as_mainfile(filepath=a.save if os.path.isabs(a.save) else os.path.abspath(a.save))
