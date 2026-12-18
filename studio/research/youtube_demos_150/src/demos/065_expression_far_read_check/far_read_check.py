"""Study 065 demo: does a face expression still read when it is small?

Renders every shape key (expression) of a head mesh twice: a close-up at 85 mm and the same frame shrunk to
phone-thumbnail size, under our gold key / blue fill light, then writes one contact sheet. In the video the
beginner's sculpt "looks good up close but not from far"; this makes that check routine for our heroes.

Run on the render PC (Blender 5.x), on a COPY of the hero file:
  blender -b C:\\Users\\dharm\\MahabharatBuild\\<copy of karna face rig>.blend -P far_read_check.py -- ^
      --object KARNA_body --zmin 1.52 --zmax 1.75 --keys "smile=smile_L+smile_R,frown,brow_angry,brow_sad,blink=blink_L+blink_R" --out C:\\Users\\dharm\\MahabharatBuild\\youtube-study\\demos\\065_expression_far_read_check\\out

Options: --keys "smile=smile_L+smile_R,frown,brow_angry" (default: every shape key alone), --zmin/--zmax (frame a height band), --small 96 (thumbnail px), --size 512 (close-up px),
--clay (grey override material to judge forms only, as the pro did before painting).
Never saves the .blend. Writes PNGs and far_read_sheet.png into --out.
"""
import argparse
import math
import pathlib
import sys

import bpy
import numpy as np
from mathutils import Vector

ap = argparse.ArgumentParser()
ap.add_argument("--object", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--keys", default="")
ap.add_argument("--small", type=int, default=96)
ap.add_argument("--size", type=int, default=512)
ap.add_argument("--clay", action="store_true")
ap.add_argument("--zmin", type=float, help="frame only this height band (world m), e.g. Karna face 1.52")
ap.add_argument("--zmax", type=float, help="e.g. Karna face 1.75")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

out = pathlib.Path(a.out)
out.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
head = bpy.data.objects[a.object]
keys = head.data.shape_keys.key_blocks if head.data.shape_keys else []
have = {k.name for k in keys}
# an expression is a label plus the keys it switches on: "smile=smile_L+smile_R" or just "frown"
exprs = [(k.name, [k.name]) for k in keys if k.name != "Basis"]
if a.keys:
    exprs = []
    for item in a.keys.split(","):
        label, _, parts = item.partition("=")
        parts = (parts or label).split("+")
        if all(p in have for p in parts):
            exprs.append((label, parts))
        else:
            print("skip, missing key:", item)
exprs = [("rest", [])] + exprs

# frame the head: world bounding box of the evaluated mesh
corners = [head.matrix_world @ Vector(c) for c in head.bound_box]
lo = Vector([min(c[i] for c in corners) for i in range(3)])
hi = Vector([max(c[i] for c in corners) for i in range(3)])
if a.zmin is not None and a.zmax is not None:
    # body meshes (KARNA_body carries the face keys): frame the face band only, centred on x=0
    lo.z, hi.z = a.zmin, a.zmax
    lo.x, hi.x = -(a.zmax - a.zmin) / 2, (a.zmax - a.zmin) / 2
centre = (lo + hi) / 2
height = hi.z - lo.z

# camera: 85 mm, slight low angle, in front (-Y is front in our assets)
cam_data = bpy.data.cameras.new("FRC_cam")
cam_data.lens = 85
cam = bpy.data.objects.new("FRC_cam", cam_data)
scene.collection.objects.link(cam)
dist = height * 85 / 36 * 1.3
cam.location = centre + Vector((0, -dist, -height * 0.08))
cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam


def light(name, kind, energy, colour, rot):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = colour
    ob = bpy.data.objects.new(name, ld)
    ob.rotation_euler = [math.radians(r) for r in rot]
    scene.collection.objects.link(ob)
    return ob


# our look: warm gold key from camera-left above, cool blue fill from the right, gold rim from behind
light("FRC_key", "SUN", 3.0, (1.0, 0.78, 0.45), (55, 0, -35))
light("FRC_fill", "SUN", 0.6, (0.45, 0.6, 1.0), (75, 0, 50))
light("FRC_rim", "SUN", 2.0, (1.0, 0.7, 0.35), (60, 0, 170))
if scene.world:
    scene.world.color = (0.02, 0.025, 0.04)

if a.clay:
    clay = bpy.data.materials.new("FRC_clay")
    clay.diffuse_color = (0.6, 0.6, 0.6, 1)
    bpy.context.view_layer.material_override = clay

for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try:
        scene.render.engine = engine
        break
    except TypeError:
        continue
scene.render.resolution_x = scene.render.resolution_y = a.size
scene.render.resolution_percentage = 100
scene.render.film_transparent = False
scene.render.image_settings.file_format = "PNG"

files = []
for n, parts in exprs:
    for k in keys:
        if k.name != "Basis":
            k.value = 1.0 if k.name in parts else 0.0
    path = out / f"close_{n}.png"
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    files.append((n, path))
for k in keys:
    if k.name != "Basis":
        k.value = 0.0


def pixels(path):
    img = bpy.data.images.load(str(path))
    w, h = img.size
    arr = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)
    bpy.data.images.remove(img)
    return arr


def shrink_then_grow(arr, small, size):
    # box-downsample to the thumbnail, then nearest-neighbour back up so the sheet shows what a phone shows
    step = arr.shape[0] // small
    tiny = arr[: step * small, : step * small].reshape(small, step, small, step, 4).mean(axis=(1, 3))
    rep = size // small
    big = tiny.repeat(rep, axis=0).repeat(rep, axis=1)
    padded = np.zeros((size, size, 4), np.float32)
    padded[: big.shape[0], : big.shape[1]] = big
    return padded


cols = len(files)
sheet = np.zeros((a.size * 2, a.size * cols, 4), np.float32)
for i, (n, path) in enumerate(files):
    arr = pixels(path)
    sheet[a.size:, i * a.size:(i + 1) * a.size] = arr            # top row (Blender images are bottom-up)
    sheet[: a.size, i * a.size:(i + 1) * a.size] = shrink_then_grow(arr, a.small, a.size)
img = bpy.data.images.new("far_read_sheet", sheet.shape[1], sheet.shape[0], alpha=True)
img.pixels = sheet.ravel()
img.filepath_raw = str(out / "far_read_sheet.png")
img.file_format = "PNG"
img.save()
print("expressions:", ", ".join(n for n, _ in files))
print("sheet:", out / "far_read_sheet.png", "(top row close-up, bottom row as a", a.small, "px thumbnail)")
