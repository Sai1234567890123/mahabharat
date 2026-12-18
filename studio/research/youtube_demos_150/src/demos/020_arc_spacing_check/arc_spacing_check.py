"""Arc / spacing / balance report for an animated rig (study 020).
Blender 5.x:  blender -b <anim.blend> -P arc_spacing_check.py -- --frames 1,72 [--bones head,torso,...] [--out dir/name] [--save]
Not run in the study container (no Blender there)."""
import bpy, sys, os, math, argparse
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--rig", default="")
ap.add_argument("--bones", default="head,torso,hand_ik.L,hand_ik.R,foot_ik.L,foot_ik.R")
ap.add_argument("--frames", default="")
ap.add_argument("--kink", type=float, default=45.0, help="degrees between successive steps")
ap.add_argument("--jerk", type=float, default=2.5, help="speed ratio vs running average")
ap.add_argument("--balance", type=float, default=8.0, help="cm outside the feet line")
ap.add_argument("--out", default="//arcs/move")
ap.add_argument("--save", action="store_true")
a = ap.parse_args(argv)

scene = bpy.context.scene
rig = bpy.data.objects.get(a.rig) or next(o for o in bpy.data.objects if o.type == "ARMATURE")
f0, f1 = (int(v) for v in a.frames.split(",")) if a.frames else (scene.frame_start, scene.frame_end)
names = [n for n in a.bones.split(",") if n in rig.pose.bones]
missing = [n for n in a.bones.split(",") if n not in rig.pose.bones]

# 1. sample world positions
paths = {n: [] for n in names}
for f in range(f0, f1 + 1):
    scene.frame_set(f)
    for n in names:
        pb = rig.pose.bones[n]
        paths[n].append((rig.matrix_world @ pb.head).copy())

report = [f"# Arc / spacing check: {rig.name}, frames {f0}-{f1}\n"]
if missing:
    report.append(f"- note: bones not on this rig, skipped: {', '.join(missing)}")
flags = {n: [] for n in names}
for n, P in paths.items():
    steps = [P[i + 1] - P[i] for i in range(len(P) - 1)]
    speeds = [s.length for s in steps]
    kinks, pops = [], []
    # 2. arcs: turn angle between successive moving steps
    for i in range(1, len(steps)):
        if speeds[i] < 0.02 or speeds[i - 1] < 0.02:
            continue
        ang = math.degrees(steps[i - 1].angle(steps[i]))
        if ang > a.kink:
            kinks.append((f0 + i, ang))
    # 3. spacing: speed vs a 5-frame running average
    for i in range(2, len(speeds)):
        avg = sum(speeds[max(0, i - 5):i]) / len(speeds[max(0, i - 5):i])
        if avg > 0.005 and (speeds[i] > a.jerk * avg or speeds[i] < avg / a.jerk):
            pops.append((f0 + i, speeds[i] / avg))
    flags[n] = [f for f, _ in kinks] + [f for f, _ in pops]
    k = "; ".join(f"f{f} ({ang:.0f} deg)" for f, ang in kinks[:6]) or "none"
    p = "; ".join(f"f{f} ({r:.1f}x)" for f, r in pops[:6]) or "none"
    report.append(f"- {'OK  ' if not kinks else 'WARN'} {n}: kinks {k}")
    report.append(f"- {'OK  ' if not pops else 'WARN'} {n}: spacing pops {p}")

# 4. balance on frames with both feet planted
fl, fr = next((x for x in ("foot_ik.L", "DEF-foot.L") if x in paths), None), next((x for x in ("foot_ik.R", "DEF-foot.R") if x in paths), None)
hip = next((x for x in ("torso", "hips", "DEF-spine") if x in paths), None)
if fl and fr and hip:
    bad = []
    for i in range(1, len(paths[hip])):
        L, R, H = paths[fl][i], paths[fr][i], paths[hip][i]
        planted = L.z < 0.08 and R.z < 0.08 and (L - paths[fl][i - 1]).length < 0.005 and (R - paths[fr][i - 1]).length < 0.005
        if not planted:
            continue
        lo, hi = sorted((L.x, R.x))
        out = max(lo - H.x, H.x - hi, 0) * 100
        if out > a.balance:
            bad.append((f0 + i, out))
    report.append(f"- {'OK  ' if not bad else 'WARN'} balance (front view): "
                  + ("; ".join(f"f{f} hips {cm:.0f} cm outside the feet" for f, cm in bad[:6]) or "hips between the feet on planted frames"))

# 5. outputs: report, csv, optional curves
out = bpy.path.abspath(a.out)
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out + "_report.md", "w") as fh:
    fh.write("\n".join(report) + "\n")
with open(out + "_paths.csv", "w") as fh:
    fh.write("bone,frame,x,y,z\n")
    for n, P in paths.items():
        for i, p in enumerate(P):
            fh.write(f"{n},{f0 + i},{p.x:.4f},{p.y:.4f},{p.z:.4f}\n")
if a.save:
    gold = bpy.data.materials.new("ARC_gold"); gold.diffuse_color = (0.86, 0.62, 0.25, 1)
    red = bpy.data.materials.new("ARC_flag"); red.diffuse_color = (0.8, 0.1, 0.08, 1)
    for n, P in paths.items():
        cu = bpy.data.curves.new(f"ARC_{n}", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.004
        sp = cu.splines.new("POLY"); sp.points.add(len(P) - 1)
        for i, p in enumerate(P):
            sp.points[i].co = (p.x, p.y, p.z, 1)
        ob = bpy.data.objects.new(f"ARC_{n}", cu); ob.data.materials.append(gold)
        scene.collection.objects.link(ob)
        for f in flags[n]:
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.015, location=P[f - f0])
            m = bpy.context.active_object; m.name = f"ARC_{n}_f{f}"; m.data.materials.append(red)
    bpy.ops.wm.save_as_mainfile(filepath=out + "_arcs.blend", copy=True)
print("\n".join(report))
