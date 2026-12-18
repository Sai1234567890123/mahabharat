"""Subject vs background brightness per shot camera (study 027 rule: background never brighter than subject).
Blender 5.x, headless:
  blender -b world/hermitage/hermitage_set.blend -P separation_check.py -- [--out separation] [--res 320x180]
Renders each CAM_S01..S12 small in EEVEE, measures mean luminance inside a box around the shot's subject
(targets from sc01/set_cameras.md) and outside it, writes separation.csv and flags shots with ratio < 1.15.
Not run in the study container (no Blender there)."""
import bpy, sys, os, csv, argparse
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--out", default="//separation")
ap.add_argument("--res", default="320x180")
ap.add_argument("--min_ratio", type=float, default=1.15)
a = ap.parse_args(argv)

# subject point and half-size of the subject (m) per shot, from set_cameras.md targets
SUBJECT = {
    "S01": ((0.0, 0.35, 0.6), 1.2), "S02": ((-1.42, 0.08, 0.36), 0.45), "S03": ((0.0, 1.8, 1.58), 0.9),
    "S04": ((0.30, 1.4, 1.25), 0.9), "S05": ((0.0, 1.5, 1.48), 0.8), "S06": ((0.0, 0.4, 0.86), 1.6),
    "S07": ((1.10, -0.05, 0.42), 0.6), "S08": ((0.98, -0.22, 0.055), 0.12), "S09": ((1.30, -0.08, 0.36), 0.5),
    "S10": ((0.0, 0.15, 0.50), 1.6), "S11": ((-0.15, 0.65, 1.15), 0.8), "S12": ((0.50, -0.74, 0.145), 0.1),
}
scene = bpy.context.scene
w, h = (int(v) for v in a.res.split("x"))
scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = w, h, 100
scene.render.image_settings.file_format = "PNG"
out = bpy.path.abspath(a.out); os.makedirs(out, exist_ok=True)

def lum(p):
    return 0.2126 * p[0] + 0.7152 * p[1] + 0.0722 * p[2]

rows = []
for cam in sorted(o for o in bpy.data.objects if o.type == "CAMERA" and o.name.startswith("CAM_S")), key=lambda o: o.name):
    shot = cam.name[4:7]
    if shot not in SUBJECT:
        continue
    pt, half = SUBJECT[shot]
    scene.camera = cam
    path = os.path.join(out, f"{shot}.png")
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    # subject box in normalised frame coords: project the point +- half on camera X and Z axes
    c = Vector(pt)
    right = cam.matrix_world.to_quaternion() @ Vector((1, 0, 0))
    up = cam.matrix_world.to_quaternion() @ Vector((0, 1, 0))
    pts = [world_to_camera_view(scene, cam, c + sx * half * right + sy * half * up)
           for sx in (-1, 1) for sy in (-1, 1)]
    x0, x1 = max(0, min(p.x for p in pts)), min(1, max(p.x for p in pts))
    y0, y1 = max(0, min(p.y for p in pts)), min(1, max(p.y for p in pts))
    img = bpy.data.images.load(path)
    px = list(img.pixels)
    sin = sout = nin = nout = 0
    for j in range(0, h, 2):
        for i in range(0, w, 2):
            k = (j * w + i) * 4
            L = lum(px[k:k + 3])
            if x0 <= i / w <= x1 and y0 <= j / h <= y1:
                sin += L; nin += 1
            else:
                sout += L; nout += 1
    bpy.data.images.remove(img)
    si, so = sin / max(nin, 1), sout / max(nout, 1)
    ratio = si / max(so, 1e-4)
    rows.append([shot, cam.name, round(si, 3), round(so, 3), round(ratio, 2),
                 "OK" if ratio >= a.min_ratio else "FIX: rim light or darken background"])
    print(f"[027] {shot} subject {si:.3f} bg {so:.3f} ratio {ratio:.2f}")

with open(os.path.join(out, "separation.csv"), "w", newline="") as f:
    wr = csv.writer(f)
    wr.writerow(["shot", "camera", "subject_lum", "background_lum", "ratio", "verdict"])
    wr.writerows(rows)
print("[027] wrote", os.path.join(out, "separation.csv"))
