"""Per-shot detail map (study 024). Read-only.
blender -b set.blend -P shot_detail_map.py -- --out map.csv --prefix CAM_S
"""
import bpy, csv, os, sys
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(k, d):
    return argv[argv.index(k) + 1] if k in argv else d
OUT = arg("--out", os.path.join(bpy.path.abspath("//"), "detail_map.csv"))
PREFIX = arg("--prefix", "CAM_")
TIER_A, TIER_B = 8.0, 2.0          # % of frame (in focus) for tier A / B

sc = bpy.context.scene
cams = sorted((o for o in sc.objects if o.type == "CAMERA" and o.name.startswith(PREFIX)), key=lambda o: o.name)
meshes = [o for o in sc.objects if o.type == "MESH" and not o.hide_render]


def dof_band(cam):
    d = cam.data.dof
    if not d.use_dof:
        return None
    if d.focus_object:
        f = (d.focus_object.matrix_world.translation - cam.matrix_world.translation).length
    else:
        f = d.focus_distance
    # rough depth of field: near/far from the hyperfocal formula, 0.03 mm circle on a 36 mm sensor
    fl, N, c = cam.data.lens / 1000.0, max(d.aperture_fstop, 0.1), 0.00003 * cam.data.sensor_width / 36.0
    H = fl * fl / (N * c) + fl
    near = H * f / (H + (f - fl))
    far = H * f / (H - (f - fl)) if H > f - fl else float("inf")
    return near, far


def coverage(cam, ob):
    pts = [world_to_camera_view(sc, cam, ob.matrix_world @ Vector(c)) for c in ob.bound_box]
    if all(p.z <= 0 for p in pts):
        return 0.0, 0.0
    pts = [p for p in pts if p.z > 0]
    xs = [min(max(p.x, 0), 1) for p in pts]
    ys = [min(max(p.y, 0), 1) for p in pts]
    area = (max(xs) - min(xs)) * (max(ys) - min(ys))
    dist = (ob.matrix_world.translation - cam.matrix_world.translation).length
    return area * 100.0, dist


rows, best = [], {}
for cam in cams:
    band = dof_band(cam)
    for ob in meshes:
        pct, dist = coverage(cam, ob)
        if pct < 0.05:
            continue
        focus = band is None or band[0] <= dist <= band[1]
        rows.append([cam.name, ob.name, round(pct, 2), round(dist, 2), int(focus)])
        b = best.setdefault(ob.name, {"pct": 0.0, "shot": "", "seen": 0})
        b["seen"] += 1
        if focus and pct > b["pct"]:
            b["pct"], b["shot"] = pct, cam.name

os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
with open(OUT, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["shot", "object", "coverage_pct", "distance_m", "in_focus"])
    w.writerows(rows)
rank = OUT.replace(".csv", "_rank.csv")
with open(rank, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["object", "best_shot", "best_pct", "shots_seen", "tier"])
    for name, b in sorted(best.items(), key=lambda kv: -kv[1]["pct"]):
        tier = "A" if b["pct"] >= TIER_A else "B" if b["pct"] >= TIER_B else "C"
        w.writerow([name, b["shot"], round(b["pct"], 2), b["seen"], tier])
unseen = [o.name for o in meshes if o.name not in best]
print(f"[detail] {len(cams)} cameras, {len(meshes)} meshes, {len(unseen)} never on screen")
print("[detail] csv ->", OUT, "and", rank)
