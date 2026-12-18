"""Example output of the shot-camera-from-brief skill: S1E01 sc01 S01 (6 s extreme wide, slow push-in toward the
thatched hut, Vyasa still before the fire). Constant-speed move, no figures created (study 120, Dan Kieft).

Run on sai's PC:
  blender -b C:\\Users\\dharm\\MahabharatBuild\\hermitage\\hermitage_set.blend -P camera_move.py -- --draft
or paste into Claude with the Blender MCP add-on running (Preferences > Add-ons > MCP, localhost:9876).
"""
import bpy, sys, os

SHOT, FPS = "S01", 24
# Plan, readable by a human. Start = CAM_S01_hermitage_dawn (set_cameras.md): loc (-1.5,-7.8,2.35), target (0.6,2.5,0.85), 24mm
KEYS = [  # (seconds, location, target, lens, note)
    (0.0, (-1.50, -7.80, 2.35), (0.60, 2.50, 0.85), 24, "establish: hermitage at dawn, hut and fire in frame"),
    (6.0, (-0.95, -4.60, 1.70), (0.20, 1.20, 0.75), 24, "end: Vyasa and the altar fill the lower third"),
]
HOLDS = []  # (start_s, end_s) for dialogue; S01 has none (sound: river, birds, fire)

draft = "--draft" in sys.argv
sc = bpy.context.scene
cam = bpy.data.objects.new(f"CAMMOVE_{SHOT}", bpy.data.cameras.new(f"CAMMOVE_{SHOT}"))
sc.collection.objects.link(cam)
tgt = bpy.data.objects.new(f"CAMMOVE_{SHOT}_tgt", None); sc.collection.objects.link(tgt)
c = cam.constraints.new("TRACK_TO"); c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"

def key(sec, loc, look, lens):
    f = 1 + round(sec * FPS)
    cam.location = loc; cam.keyframe_insert("location", frame=f)
    tgt.location = look; tgt.keyframe_insert("location", frame=f)
    cam.data.lens = lens; cam.data.keyframe_insert("lens", frame=f)

for sec, loc, look, lens, _ in KEYS:
    key(sec, loc, look, lens)
def pose_at(sec):
    """Linear pose between the two KEYS around sec (used to freeze the camera during a dialogue hold)."""
    for (s0, l0, t0, f0, _), (s1, l1, t1, f1, _) in zip(KEYS, KEYS[1:]):
        if s0 <= sec <= s1:
            u = (sec - s0) / (s1 - s0)
            mix = lambda a, b: tuple(x + (y - x) * u for x, y in zip(a, b))
            return mix(l0, l1), mix(t0, t1), f0 + (f1 - f0) * u
    return KEYS[-1][1], KEYS[-1][2], KEYS[-1][3]

for h0, h1 in HOLDS:  # same pose at both ends of a hold, so the camera rests on the speaker during the line
    loc, look, lens = pose_at(h0)
    key(h0, loc, look, lens); key(h1, loc, look, lens)

# Constant speed: linear interpolation on every camera/target key (Blender 4.4+/5.x layered actions or legacy).
for ob in (cam, tgt, cam.data):
    ad = ob.animation_data
    if not ad or not ad.action:
        continue
    curves = getattr(ad.action, "fcurves", None)
    if curves is None:  # layered action API
        curves = [fc for layer in ad.action.layers for strip in layer.strips
                  for bag in strip.channelbags for fc in bag.fcurves]
    for fc in curves:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"

sc.camera = cam
sc.frame_start, sc.frame_end = 1, 1 + round(KEYS[-1][0] * FPS)
if draft:
    sc.render.resolution_x, sc.render.resolution_y = 480, 270
    sc.render.filepath = os.path.join(os.path.dirname(bpy.data.filepath) or os.getcwd(), f"cammove_{SHOT}", "f_")
    bpy.ops.render.render(animation=True)
for k in KEYS:
    print(f"[cam] {SHOT} t={k[0]:>4}s loc={k[1]} look={k[2]} {k[3]}mm  {k[4]}")
