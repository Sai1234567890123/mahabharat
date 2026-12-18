"""Camera move library for our shot cameras (study 048, StudioBinder: every move has a story job; plan the moves in
the shot list and make each one intentional).

  blender -b hermitage_set.blend -P camera_moves.py -- --shots S01,S08,S10,S11 [--variants] [--save out.blend] [--render out_dir]
Works on the CAM_Sxx_* cameras that world/hermitage/build_hermitage.py placed. Keys location / rotation / lens with
Bezier ease. Saves to --save (never overwrites the opened set file). Not run here (no Blender in the container)."""
import bpy, sys, os, argparse, math, random
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--shots", default="S01,S08,S10,S11")
ap.add_argument("--variants", action="store_true")
ap.add_argument("--save", default="")
ap.add_argument("--render", default="")
ap.add_argument("--fps", type=int, default=24)
a = ap.parse_args(argv)
sc = bpy.context.scene
sc.render.fps = a.fps

def cam(shot):
    for o in bpy.data.objects:
        if o.type == "CAMERA" and o.name.startswith(f"CAM_{shot}"):
            return o
    raise SystemExit(f"no camera for {shot}")

def fwd(o):   return (o.matrix_world.to_quaternion() @ Vector((0, 0, -1))).normalized()
def right(o): return (o.matrix_world.to_quaternion() @ Vector((1, 0, 0))).normalized()
def up(o):    return (o.matrix_world.to_quaternion() @ Vector((0, 1, 0))).normalized()

def key(o, f, loc=True, rot=True, lens=False):
    if loc: o.keyframe_insert("location", frame=f)
    if rot: o.keyframe_insert("rotation_euler", frame=f)
    if lens: o.data.keyframe_insert("lens", frame=f)

def ease(o):  # Bezier auto-clamped = gentle ease in/out, the "slow push" feel
    ad = o.animation_data
    for fc in (ad.action.fcurves if ad and ad.action and hasattr(ad.action, "fcurves") else []):
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"; kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"

def _start(o, f0):
    o.rotation_mode = "XYZ"; key(o, f0, lens=True)

# ---- the moves (story job from the video in each comment) -----------------------------------------------------
def static(o, f0, f1): _start(o, f0); key(o, f1, lens=True)                      # trap / let the performance play
def push_in(o, f0, f1, dist=1.0):                                                 # "this matters": thought, decision
    _start(o, f0); o.location += fwd(o) * dist; key(o, f1)
def pull_out(o, f0, f1, dist=1.0):                                                # reveal context, or abandon
    _start(o, f0); o.location -= fwd(o) * dist; key(o, f1)
def pan(o, f0, f1, deg=20):                                                       # follow or reveal sideways
    _start(o, f0); o.rotation_euler.z += math.radians(deg); key(o, f1)
def tilt(o, f0, f1, deg=12):                                                      # verticality, scale, awe
    _start(o, f0); o.rotation_euler.rotate(Matrix.Rotation(math.radians(deg), 3, right(o)).to_euler()); key(o, f1)
def zoom(o, f0, f1, factor=1.5):                                                  # authored, uneasy; crash = fast
    _start(o, f0); o.data.lens *= factor; key(o, f1, loc=False, rot=False, lens=True)
def dolly_zoom(o, f0, f1, target_dist, dist=-0.8):                                # psychological shift, use once
    """keeps the subject size: lens scales with distance (lens1 = lens0 * d1 / d0)"""
    _start(o, f0); l0 = o.data.lens
    o.location += fwd(o) * dist; d1 = target_dist - dist
    o.data.lens = l0 * d1 / target_dist; key(o, f1, lens=True)
def roll(o, f0, f1, deg=8):                                                       # disorientation, power reversal
    _start(o, f0); o.rotation_euler.rotate(Matrix.Rotation(math.radians(deg), 3, fwd(o)).to_euler()); key(o, f1)
def truck(o, f0, f1, dist=0.3):                                                   # lateral, storybook world tour
    _start(o, f0); o.location += right(o) * dist; key(o, f1)
def arc(o, f0, f1, pivot, deg=25, steps=4):                                       # hero shot / intimacy / panic
    _start(o, f0); p = Vector(pivot)
    for i in range(1, steps + 1):
        R = Matrix.Rotation(math.radians(deg / steps), 3, "Z")
        o.location = p + R @ (o.location - p); o.rotation_euler.z += math.radians(deg / steps)
        key(o, round(f0 + (f1 - f0) * i / steps))
def boom(o, f0, f1, height=1.0, tilt_deg=0):                                      # up = hope / revelation
    _start(o, f0); o.location.z += height
    if tilt_deg: o.rotation_euler.rotate(Matrix.Rotation(math.radians(tilt_deg), 3, right(o)).to_euler())
    key(o, f1)
def handheld(o, f0, f1, amp=0.006, seed=7):                                       # documentary chaos, on top of a move
    _start(o, f0); rnd = random.Random(seed); base = o.location.copy()
    for f in range(f0 + 3, f1, 3):                                                # on threes keeps it painterly, not jittery
        o.location = base + Vector((rnd.uniform(-amp, amp), 0, rnd.uniform(-amp, amp))); key(o, f, rot=False)
    o.location = base; key(o, f1, rot=False)

# ---- sc01 plan: from shots.json camera_move + grade (C locked, B one slow move, A/S may use bigger moves) ------
VYASA, GANESHA, ALTAR = (-1.45, 0.08, 0.6), (1.45, 0.08, 0.6), (0.0, 0.35, 0.5)
PLAN = {
    "S01": (6, lambda o, f0, f1: push_in(o, f0, f1, 1.2), "push_in"),            # B: slow push toward the hut
    "S02": (5, static, "static"),                                                   # C
    "S03": (7, static, "static"),                                                   # A: locked symmetry
    "S08": (5, lambda o, f0, f1: truck(o, f0, f1, 0.12), "truck"),                  # A: macro, along the writing line
    "S09": (6, static, "static"),                                                   # S: impact carries it
    "S10": (6, lambda o, f0, f1: push_in(o, f0, f1, 0.4), "push_in"),               # A: gentle push on the pause
    "S11": (6, lambda o, f0, f1: boom(o, f0, f1, 1.2, tilt_deg=10), "boom_up"),     # S: crane up into radiance
    "S12": (6, static, "static"),                                                   # C: hold to the last frame
}
VARIANTS = {
    "S03": (7, lambda o, f0, f1: tilt(o, f0, f1, 10), "tilt_up"),                   # test: awe by scale
    "S09": (6, lambda o, f0, f1: dolly_zoom(o, f0, f1, target_dist=3.1, dist=0.6), "dolly_zoom"),
}

shots = [s.strip() for s in a.shots.split(",") if s.strip()]
jobs = [(s, *PLAN[s]) for s in shots if s in PLAN]
if a.variants:
    jobs += [(s, *VARIANTS[s]) for s in VARIANTS]
for shot, secs, move, name in jobs:
    src = cam(shot)
    o = src if name == PLAN.get(shot, (0, 0, ""))[2] else src.copy()
    if o is not src:
        o.data = src.data.copy(); o.name = f"{src.name}_{name}"; sc.collection.objects.link(o)
    o.animation_data_clear(); o.data.animation_data_clear()
    f0, f1 = 1, 1 + secs * a.fps
    move(o, f0, f1); ease(o); ease(o.data)
    m = sc.timeline_markers.new(f"{shot}_{name}", frame=f0); m.camera = o
    print(f"{shot} {name}: {secs}s on {o.name}")
    if a.render:
        sc.camera = o; sc.frame_start, sc.frame_end = f0, f1
        sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1280, 720, 50
        setattr(sc.render.image_settings, "media_type", "VIDEO") if hasattr(sc.render.image_settings, "media_type") else None; sc.render.image_settings.file_format = "FFMPEG"; sc.render.ffmpeg.format = "MPEG4"; sc.render.ffmpeg.codec = "H264"
        sc.render.filepath = os.path.join(os.path.abspath(a.render), f"{shot}_{name}.mp4")
        bpy.ops.render.render(animation=True)

if a.save:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.save), copy=True)
    print("saved", a.save)
