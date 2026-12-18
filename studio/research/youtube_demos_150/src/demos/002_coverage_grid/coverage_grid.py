"""Coverage grid: 12 labelled camera angles around one subject, tiled into a contact sheet.
Blender 5.x, headless:  blender -b <file.blend> -P coverage_grid.py -- --target x,y,z --out <dir>
Not run in the study container (no Blender there)."""
import bpy, sys, os, math, argparse
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--target", default="-1.45,0.08,0.55", help="x,y,z or object name")
ap.add_argument("--height", type=float, default=1.0, help="subject height in m (seated ~1.0)")
ap.add_argument("--out", default="//coverage")
ap.add_argument("--res", default="480x270")
a = ap.parse_args(argv)

scene = bpy.context.scene
if a.target in bpy.data.objects:
    ob = bpy.data.objects[a.target]
    tgt = ob.matrix_world.translation.copy() + Vector((0, 0, a.height * 0.75))
else:
    tgt = Vector(tuple(float(v) for v in a.target.split(",")))
H = a.height
out = bpy.path.abspath(a.out)
os.makedirs(out, exist_ok=True)

# name, distance (x subject height), azimuth deg (0 = from -Y, front), elevation deg, lens mm, aim offset z
SHOTS = [
    ("KF1 | ELS",            9.0,   0,  12, 24, 0.0),
    ("KF2 | LS",             5.0,  20,   8, 28, 0.0),
    ("KF3 | MS",             2.6,   0,   4, 35, 0.1),
    ("KF4 | MCU",            1.6, -15,   2, 50, 0.2),
    ("KF5 | MS low angle",   2.4,  10, -18, 30, 0.1),
    ("KF6 | CU",             1.0,   5,   2, 85, 0.3),
    ("KF7 | ECU eyes",       0.55,  0,   0, 100, 0.33),
    ("KF8 | MS high angle",  2.6, -25,  40, 35, 0.0),
    ("KF9 | OTS left",       1.8, 150,  10, 50, 0.2),
    ("KF10 | OTS right",     1.8, 210,  10, 50, 0.2),
    ("KF11 | profile",       2.0,  90,   3, 50, 0.15),
    ("KF12 | top-down",      3.5,   0,  85, 28, 0.0),
]

coll = bpy.data.collections.get("COVERAGE") or bpy.data.collections.new("COVERAGE")
if coll.name not in scene.collection.children:
    scene.collection.children.link(coll)

w, h = (int(v) for v in a.res.split("x"))
scene.render.resolution_x, scene.render.resolution_y = w, h
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
# EEVEE (Blender 5.x engine id); fall back quietly if the name differs
try:
    scene.render.engine = "BLENDER_EEVEE_NEXT"
except TypeError:
    scene.render.engine = "BLENDER_EEVEE"

paths = []
for i, (label, dist, az, el, lens, zoff) in enumerate(SHOTS):
    aim = tgt + Vector((0, 0, zoff * H))
    r = dist * H
    az_r, el_r = math.radians(az), math.radians(el)
    pos = aim + Vector((r * math.cos(el_r) * math.sin(az_r),
                        -r * math.cos(el_r) * math.cos(az_r),
                        r * math.sin(el_r)))
    cam_data = bpy.data.cameras.new(f"COV_{i+1:02d}")
    cam_data.lens = lens
    cam = bpy.data.objects.new(f"COV_{i+1:02d}", cam_data)
    coll.objects.link(cam)
    cam.location = pos
    cam.rotation_euler = (aim - pos).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam
    p = os.path.join(out, f"kf{i+1:02d}.png")
    scene.render.filepath = p
    bpy.ops.render.render(write_still=True)
    paths.append((label, p))
    print("rendered", label, "->", p)

# Tile 4 x 3 into one sheet with a dark label strip under each tile (labels go in the file names
# and the printed legend; drawing text needs no extra add-on if you add it later in Krita).
cols, rows, strip = 4, 3, 0
sheet = bpy.data.images.new("coverage_sheet", cols * w, rows * h)
px = [0.0] * (cols * w * rows * h * 4)
for idx, (label, p) in enumerate(paths):
    img = bpy.data.images.load(p)
    src = list(img.pixels)
    c, rr = idx % cols, rows - 1 - idx // cols  # row 0 at the bottom in Blender images
    for y in range(h):
        s = y * w * 4
        d = ((rr * h + y) * cols * w + c * w) * 4
        px[d:d + w * 4] = src[s:s + w * 4]
    bpy.data.images.remove(img)
sheet.pixels = px
sheet.filepath_raw = os.path.join(out, "coverage_sheet.png")
sheet.file_format = "PNG"
sheet.save()
with open(os.path.join(out, "legend.txt"), "w") as f:
    for idx, (label, p) in enumerate(paths):
        f.write(f"tile {idx // cols + 1},{idx % cols + 1}: {label}  ({os.path.basename(p)})\n")
print("sheet ->", sheet.filepath_raw)
