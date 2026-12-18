"""Apply an uneven timing chart (ones / twos / threes / holds) to a shot's animation, non-destructively
(study 044, StudioBinder: anime and Ghibli spread drawings unevenly: hold one drawing for many frames and spend
the rest gliding through the key motion; US features run on ones or twos).

Blender 5.x:
  blender -b <shot.blend> -P step_chart.py -- --rig ganesha_standin --shot S09 --chart timing_charts.json [--save]
  blender -b <shot.blend> -P step_chart.py -- --rig arjuna_hero_v4 --ranges "1-30:2,31-38:hold,39-44:1,45-96:2"
Adds one 'Stepped Interpolation' F-curve modifier per range to every F-curve of the rig's action (and of any other
objects listed with --also, e.g. the camera stays smooth by default). Remove the modifiers to get the smooth
animation back; nothing is baked. Prints how many "drawings" (distinct poses) the shot now has per second.
Not run in the study container (no Blender there)."""
import bpy, sys, os, json, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--rig", required=True)
ap.add_argument("--shot", default="")
ap.add_argument("--chart", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "timing_charts.json"))
ap.add_argument("--ranges", default="", help='"start-end:step" list; step 1/2/3/4 or "hold"')
ap.add_argument("--also", default="", help="comma list of extra objects to step (props, FX empties)")
ap.add_argument("--save", action="store_true")
a = ap.parse_args(argv)

if a.ranges:
    spec = a.ranges
else:
    spec = json.load(open(a.chart))[a.shot]["ranges"]
ranges = []
for part in spec.split(","):
    fr, step = part.strip().split(":")
    s, e = (int(x) for x in fr.split("-"))
    ranges.append((s, e, step))


def fcurves_of(action, ob):
    if hasattr(action, "layers") and len(action.layers):        # 4.4+ / 5.x layered action
        slot = ob.animation_data.action_slot
        for layer in action.layers:
            for strip in layer.strips:
                cb = strip.channelbag(slot) if slot else None
                if cb:
                    yield from cb.fcurves
    else:
        yield from action.fcurves


objs = [bpy.data.objects[a.rig]] + [bpy.data.objects[n] for n in a.also.split(",") if n]
drawings = set()
for ob in objs:
    act = ob.animation_data and ob.animation_data.action
    if not act:
        print("[044] no action on", ob.name); continue
    n = 0
    for fc in fcurves_of(act, ob):
        for m in [m for m in fc.modifiers if m.type == "STEPPED"]:
            fc.modifiers.remove(m)                                  # re-apply cleanly
        for s, e, step in ranges:
            m = fc.modifiers.new("STEPPED")
            m.frame_step = (e - s + 1) if step == "hold" else int(step)
            m.frame_offset = s                                      # poses land on the range's first frame
            m.use_frame_start, m.frame_start = True, s
            m.use_frame_end, m.frame_end = True, e
            if step != "hold":
                drawings.update(range(s, e + 1, int(step)))
            else:
                drawings.add(s)
        n += 1
    print("[044] %s: stepped %d F-curves" % (ob.name, n))

sc = bpy.context.scene
secs = (sc.frame_end - sc.frame_start + 1) / (sc.render.fps / sc.render.fps_base)
print("[044] %s: %d drawings in %.1f s = %.1f per second (ones = %d)" % (a.shot or "custom", len(drawings), secs, len(drawings) / secs, sc.render.fps))
if a.save:
    bpy.ops.wm.save_mainfile()
