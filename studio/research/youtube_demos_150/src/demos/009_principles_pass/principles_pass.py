"""Principles pass for armature actions: report (linear keys, twinning, ones/twos), overlap offset, step on twos.
blender -b <shot.blend> -P principles_pass.py -- [--report] [--overlap N] [--twos] [--ones a-b,c-d] --out <dir>
Blender 5.x (falls back to action.fcurves on older files). Not run here (no Blender in the study container)."""
import bpy, sys, os, csv, re, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--report", action="store_true"); ap.add_argument("--overlap", type=int, default=0)
ap.add_argument("--twos", action="store_true"); ap.add_argument("--ones", default="")
ap.add_argument("--out", default="//principles")
a = ap.parse_args(argv)
out = bpy.path.abspath(a.out); os.makedirs(out, exist_ok=True)
ONES = [tuple(int(x) for x in r.split("-")) for r in a.ones.split(",") if "-" in r]
on_ones = lambda f: any(lo <= f <= hi for lo, hi in ONES)

def fcurves(action, ob=None):
    """Blender 5.x layered actions keep curves in channelbags; older files keep action.fcurves."""
    if hasattr(action, "layers") and action.layers:
        curves = []
        for layer in action.layers:
            for strip in layer.strips:
                for bag in getattr(strip, "channelbags", []):
                    curves.extend(bag.fcurves)
        if curves: return curves
    return list(getattr(action, "fcurves", []))

def bone_of(fc):
    m = re.match(r'pose\.bones\["(.+?)"\]', fc.data_path); return m.group(1) if m else None

# chains, parent first: each later bone gets +N frames of delay per step
CHAINS = [["upper_arm_fk", "forearm_fk", "hand_fk"], ["spine_fk.002", "spine_fk.003", "neck", "head"],
          ["thumb.01", "thumb.02", "thumb.03"], ["f_index.01", "f_index.02", "f_index.03"],
          ["f_middle.01", "f_middle.02", "f_middle.03"], ["sash.01", "sash.02", "sash.03"], ["hair.01", "hair.02", "hair.03"]]

rows = []
for rig in [o for o in bpy.data.objects if o.type == "ARMATURE" and o.animation_data and o.animation_data.action]:
    act = rig.animation_data.action; fcs = fcurves(act, rig)
    by_bone = {}
    for fc in fcs:
        b = bone_of(fc)
        if b: by_bone.setdefault(b, []).append(fc)

    if a.report:
        for b, curves in sorted(by_bone.items()):  # slow in/out: linear keys
            lin = sum(1 for fc in curves for k in fc.keyframe_points if k.interpolation == "LINEAR")
            odd = sum(1 for fc in curves for k in fc.keyframe_points if int(k.co.x) % 2 and not on_ones(int(k.co.x)))
            if lin or odd: rows.append([rig.name, b, "linear_keys" if lin else "odd_frame_keys", lin or odd])
        f0, f1 = (int(x) for x in act.frame_range)
        for b in by_bone:  # twinning: compare .L and .R rotation curves, mirrored (x kept, y/z sign flipped)
            if not b.endswith(".L") or b[:-2] + ".R" not in by_bone: continue
            L = {(fc.data_path.split(".")[-1], fc.array_index): fc for fc in by_bone[b] if "rotation" in fc.data_path}
            R = {(fc.data_path.split(".")[-1], fc.array_index): fc for fc in by_bone[b[:-2] + ".R"] if "rotation" in fc.data_path}
            common = set(L) & set(R)
            if not common: continue
            diff = n = 0.0
            for key in common:
                sign = 1 if key[1] in (0, 1) else -1  # quaternion w,x kept; y,z flipped (rough mirror)
                for f in range(f0, f1 + 1, 2):
                    diff += abs(L[key].evaluate(f) - sign * R[key].evaluate(f)); n += 1
            score = max(0.0, 1.0 - diff / max(n, 1) / 0.5)  # 1 = identical motion
            rows.append([rig.name, f"{b}/{b[:-2]}.R", "twinning", round(score, 2)])

    if a.overlap:  # follow-through: shift child keys later
        for chain in CHAINS:
            for side in (".L", ".R", ""):
                for depth, base in enumerate(chain):
                    for fc in by_bone.get(base + side, []):
                        for k in fc.keyframe_points:
                            shift = depth * a.overlap
                            if shift: k.co.x += shift; k.handle_left.x += shift; k.handle_right.x += shift
                        fc.update()

    if a.twos:  # bake on twos, ones inside --ones ranges, held (CONSTANT) between samples
        f0, f1 = (int(x) for x in act.frame_range)
        for fc in fcs:
            samples = [(f, fc.evaluate(f)) for f in range(f0, f1 + 1) if f % 2 == f0 % 2 or on_ones(f)]
            fc.keyframe_points.clear()
            for f, v in samples:
                k = fc.keyframe_points.insert(f, v, options={"FAST"}); k.interpolation = "CONSTANT"
            fc.update()

if a.report:
    with open(os.path.join(out, "principles_report.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["rig", "bone", "check", "value"]); w.writerows(rows)
    print("report rows:", len(rows))
if a.overlap or a.twos:
    src = bpy.data.filepath or os.path.join(out, "untitled.blend")
    dst = os.path.join(out, os.path.splitext(os.path.basename(src))[0] + "_principles.blend")
    bpy.ops.wm.save_as_mainfile(filepath=dst, copy=True); print("saved", dst)
