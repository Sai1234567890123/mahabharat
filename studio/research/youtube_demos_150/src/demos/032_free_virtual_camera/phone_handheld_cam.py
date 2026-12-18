"""Real handheld camera motion from a phone, for free (study 032's virtual camera idea without a VR rig).
Record: hold the phone like a camera and act the move while a free sensor-logging app records the gyroscope
(columns: time in s or ns, x, y, z in rad/s; e.g. a "Gyroscope.csv" export). Then in Blender 5.x:
  blender -b <shot.blend> -P phone_handheld_cam.py -- --csv gyro.csv --cam CAM_S01_hermitage_dawn [--start 1] [--gain 1.0] [--save]
Integrates angular velocity to angles, high-passes it (keeps the human wobble, drops slow drift), and keys it on an
empty 'HANDHELD_<cam>' that the camera is parented to, so the authored camera move stays untouched underneath.
Not run in the study container (no Blender there)."""
import bpy, sys, csv, math, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--csv", required=True)
ap.add_argument("--cam", required=True)
ap.add_argument("--start", type=int, default=1)
ap.add_argument("--gain", type=float, default=1.0, help="0.5 = calmer operator, 2 = A07 hit shake")
ap.add_argument("--hp", type=float, default=1.5, help="high-pass seconds: drift slower than this is removed")
ap.add_argument("--save", action="store_true")
a = ap.parse_args(argv)
sc = bpy.context.scene
fps = sc.render.fps / sc.render.fps_base

rows = []
with open(a.csv, newline="") as f:
    rd = csv.reader(f)
    for r in rd:
        try:
            vals = [float(v) for v in r[:4]]
        except ValueError:
            continue                          # header line
        rows.append(vals)
if not rows:
    raise SystemExit("[032] no numeric rows in CSV")
t0 = rows[0][0]
scale_t = 1e-9 if rows[-1][0] - t0 > 1e6 else 1.0   # nanoseconds or seconds
samples = [((r[0] - t0) * scale_t, r[1], r[2], r[3]) for r in rows]

# integrate gyro (rad/s) to angles; phone axes -> camera: x = tilt (pitch), y = pan (yaw), z = roll
ang = [0.0, 0.0, 0.0]; out = []; prev_t = 0.0
for t, gx, gy, gz in samples:
    dt = t - prev_t; prev_t = t
    ang = [ang[0] + gx * dt, ang[1] + gy * dt, ang[2] + gz * dt]
    out.append((t, *ang))

# high-pass: subtract a moving average of hp seconds
def moving_avg(i, k):
    lo = max(0, i - k); hi = min(len(out), i + k + 1)
    return [sum(o[c] for o in out[lo:hi]) / (hi - lo) for c in (1, 2, 3)]
rate = len(out) / max(out[-1][0], 1e-3)
k = max(1, int(a.hp * rate / 2))

cam = bpy.data.objects[a.cam]
rig = bpy.data.objects.get("HANDHELD_" + cam.name) or bpy.data.objects.new("HANDHELD_" + cam.name, None)
if rig.name not in sc.collection.objects:
    sc.collection.objects.link(rig)
if cam.parent is not rig:
    rig.matrix_world = cam.matrix_world.copy()
    mw = cam.matrix_world.copy(); cam.parent = rig; cam.matrix_world = mw
rig.rotation_mode = "XYZ"
base = rig.rotation_euler.copy()

frame, idx = a.start, 0
end_t = out[-1][0]
while True:
    t = (frame - a.start) / fps
    if t > end_t: break
    while idx < len(out) - 1 and out[idx + 1][0] <= t: idx += 1
    m = moving_avg(idx, k)
    d = [(out[idx][c + 1] - m[c]) * a.gain for c in range(3)]
    rig.rotation_euler = (base.x + d[0], base.y + d[2], base.z + d[1])   # tilt, roll, pan
    rig.keyframe_insert("rotation_euler", frame=frame)
    frame += 1
print(f"[032] keyed {frame - a.start} frames of handheld motion on {rig.name} (gain {a.gain})")
if a.save:
    bpy.ops.wm.save_mainfile()
