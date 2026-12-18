"""Non-destructive 'on twos' per camera cut, with the root on ones while the camera moves. Blender 5.x, headless.

Study 103 (Trevor Carlee on The VFX Process, 16:34-20:51): instead of baking keys to CONSTANT (what our A06 scripts do),
key with Bezier and add a Stepped Interpolation F-curve modifier (step 2) to every curve. Restrict each modifier to one
shot's frame range and set its offset to the shot's first frame, so the twos re-phase at every cut (no one-frame jump
where the camera cuts on an odd frame). During shots whose camera moves, the root/master bone stays on ones so the
character does not judder against the moving camera.

  blender -b <scene.blend> -P stepped_per_cut.py -- --shots <shots.json> --rig <armature name> [--fps 24]
          [--ones-bones root,torso] [--save out.blend]

shots.json: our S1E01 format (list "shots" with "id", "dur" seconds, "camera_move"). Shot n starts where n-1 ends.
"""
import json, sys
import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def opt(n, d=None):
    return argv[argv.index(n) + 1] if n in argv else d

SHOTS = json.load(open(opt("--shots")))["shots"]
RIG = bpy.data.objects[opt("--rig")]
FPS = int(opt("--fps", 24))
ONES = set(opt("--ones-bones", "root,torso").split(","))
SAVE = opt("--save")

# shot ranges in frames (scene starts at frame 1)
ranges, f = [], 1
for s in SHOTS:
    n = int(round(float(s["dur"]) * FPS))
    ranges.append((s["id"], f, f + n - 1, s.get("camera_move", "locked") != "locked"))
    f += n

act = RIG.animation_data.action if RIG.animation_data else None
if act is None:
    sys.exit(f"{RIG.name} has no action")

def bone_of(fc):
    p = fc.data_path
    return p.split('"')[1] if p.startswith("pose.bones[") else None

def curves(action):
    # Blender 5.x layered actions: channelbag per slot; older: action.fcurves
    if hasattr(action, "layers") and action.layers:
        for layer in action.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    yield from cb.fcurves
    else:
        yield from action.fcurves

n_mod = 0
for fc in curves(act):
    for m in [m for m in fc.modifiers if m.type == "STEPPED"]:
        fc.modifiers.remove(m)                       # idempotent: rebuild every run
    bone = bone_of(fc)
    for sid, a, b, cam_moves in ranges:
        if cam_moves and bone in ONES:
            continue                                 # root rides with the camera on ones (video 20:26)
        m = fc.modifiers.new("STEPPED")
        m.frame_step = 2.0
        m.frame_offset = float(a)                    # re-phase the twos at the cut
        m.use_frame_start = m.use_frame_end = True
        m.frame_start, m.frame_end = float(a), float(b)
        n_mod += 1

# markers at every cut so the animator sees the phase points
for sid, a, b, _ in ranges:
    if sid not in bpy.context.scene.timeline_markers:
        bpy.context.scene.timeline_markers.new(sid, frame=a)

print(f"stepped modifiers: {n_mod} on {RIG.name}; shots: " + ", ".join(f"{s}:{a}-{b}{' (root on ones)' if m else ''}" for s, a, b, m in ranges))
if SAVE:
    bpy.ops.wm.save_as_mainfile(filepath=SAVE)
