"""Study 057 (a misunderstood physics concept, off-topic): real projectile physics for Arjuna's arrows. Integrates
an arrow with gravity and quadratic drag (Euler steps at 240 Hz), keys it at 24 fps with the shaft pointing along
its velocity, and draws the no-drag parabola beside it, so the shot shows why real arrows fall short and nose down.
blender -b --factory-startup -P arrow_ballistics.py -- --out <dir> [--speed 60] [--angle 12]"""
import bpy, os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_common"))
import scene_kit as K
A = K.args(); OUT = bpy.path.abspath(A.get("out", "//out")); os.makedirs(OUT, exist_ok=True)
K.clear(); sc = bpy.context.scene; v0 = float(A.get("speed", 60)); ang = math.radians(float(A.get("angle", 12)))
g, k = 9.81, 0.0022                                       # drag constant per metre for a ~30 g arrow
def path(drag):
    x, z, vx, vz, t, pts = 0.0, 1.5, v0 * math.cos(ang), v0 * math.sin(ang), 0.0, []
    while z > 0 and t < 8:
        if abs(t * 24 - round(t * 24)) < 1e-6 or not pts or t * 24 >= len(pts): pts.append((x, z, vx, vz))
        s = math.hypot(vx, vz); ax = -k * s * vx * drag; az = -g - k * s * vz * drag
        vx += ax / 240; vz += az / 240; x += vx / 240; z += vz / 240; t += 1 / 240
    return pts
real, ideal = path(1), path(0)
for name, pts, col in (("TRAIL_drag", real, (1, 0.76, 0.48)), ("TRAIL_vacuum", ideal, (0.24, 0.35, 0.86))):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.06; sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (q[0], 0, q[1], 1)
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o); o.data.materials.append(K.mat("M_" + name, col, e=2))
arrow = K.box("ARROW", (0, 0, 1.5), (0.9, 0.02, 0.02), K.mat("M_shaft", (0.5, 0.35, 0.2)))
for f, (x, z, vx, vz) in enumerate(real, 1):
    arrow.location = (x, 0, z); arrow.rotation_euler = (0, -math.atan2(vz, vx), 0)
    arrow.keyframe_insert("location", frame=f); arrow.keyframe_insert("rotation_euler", frame=f)
sc.frame_start, sc.frame_end = 1, len(real)
bpy.ops.mesh.primitive_plane_add(size=400, location=(150, 0, 0)); bpy.context.object.data.materials.append(K.mat("M_field", (0.4, 0.28, 0.15)))
K.look((real[-1][0] * 0.45, -70, 9), (real[-1][0] * 0.45, 0, 6), lens=24)
arrow.scale = (2.5, 0.12, 0.12)                          # exaggerated so it reads at this distance; K.bible_light()
msg = f"range with drag {real[-1][0]:.1f} m, vacuum {ideal[-1][0]:.1f} m, flight {len(real) / 24:.2f} s"
print("[057]", msg); open(os.path.join(OUT, "ballistics.txt"), "w").write(msg + "\n")
K.render(os.path.join(OUT, "arrow_ballistics.png"), frame=len(real) // 2)
