"""Growing asymmetry bands and a mirror-difference heat map for a hero head sculpt. Blender 5.x, headless.

Study 107 (PolyParty orc timelapse; tip in the video description): sculpt with X symmetry for the big shapes, but turn
symmetry off near the centre line and widen that asymmetric zone pass by pass. Faces that are perfectly mirrored look
dead (TRELLIS heads come out nearly mirrored). This script prepares the passes and measures the result:

  1. vertex groups ASYM_1..ASYM_4: bands around the centre line, 6 / 15 / 30 / 55 % of the head half-width. In Sculpt
     mode use "Mask > from vertex group" (or Ctrl-click the group) and invert, so symmetry-off strokes stay in the band.
  2. colour attribute "asym_heat": per-vertex distance to the mirrored surface (0 = perfect mirror, red = >= --max mm).
  3. prints the asymmetry score (median and 95th percentile mm) so a pass can be compared to the last.

  blender -b <head.blend> -P asymmetry_bands.py -- --obj <head mesh> [--max 4] [--save out.blend] [--render heat.png]
The character faces -Y with +X its left, as in face_rig.py. Never overwrites the input file.
"""
import math, pathlib, sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def opt(n, d=None):
    return argv[argv.index(n) + 1] if n in argv else d

ob = bpy.data.objects[opt("--obj")]
MAXMM = float(opt("--max", 4))
SAVE, RENDER = opt("--save"), opt("--render")
if SAVE and pathlib.Path(SAVE).resolve() == pathlib.Path(bpy.data.filepath).resolve():
    sys.exit("refusing to overwrite the input .blend")

me = ob.data
n = len(me.vertices)
co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(n, 3)
W = ob.matrix_world
wco = np.array([tuple(W @ Vector(c)) for c in co])
cx = float(np.median(wco[:, 0]))                       # centre line (head may not sit at x = 0)
half = float(np.percentile(np.abs(wco[:, 0] - cx), 98))

# 1. bands
for i, frac in enumerate((0.06, 0.15, 0.30, 0.55), 1):
    name = f"ASYM_{i}"
    if name in ob.vertex_groups: ob.vertex_groups.remove(ob.vertex_groups[name])
    g = ob.vertex_groups.new(name=name)
    d = np.abs(wco[:, 0] - cx) / (frac * half)
    w = np.clip(1.5 - d, 0.0, 1.0)                       # soft edge: full inside, fades over half a band
    for v in np.nonzero(w > 0)[0]:
        g.add([int(v)], float(w[v]), "REPLACE")

# 2. mirror distance heat
kd = KDTree(n)
for i, p in enumerate(wco): kd.insert(Vector(p), i)
kd.balance()
dist = np.empty(n)
for i, p in enumerate(wco):
    m = Vector((2 * cx - p[0], p[1], p[2]))
    dist[i] = kd.find(m)[2] * 1000.0                    # mm
attr = me.color_attributes.get("asym_heat") or me.color_attributes.new("asym_heat", "FLOAT_COLOR", "POINT")
t = np.clip(dist / MAXMM, 0, 1)
cols = np.stack([t, 0.25 * (1 - t), 1 - t, np.ones(n)], 1).astype(np.float32)   # blue (mirror) -> red (asymmetric)
attr.data.foreach_set("color", cols.ravel())
me.color_attributes.active_color = attr

print(f"{ob.name}: half-width {half*100:.1f} cm; asymmetry median {np.median(dist):.2f} mm, p95 {np.percentile(dist,95):.2f} mm")
print("target for a lived-in face (Vyasa, Karna): p95 roughly 1.5-4 mm in the ASYM_2 band; below 0.5 mm reads as a mirror")

if RENDER:
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.color_type = "VERTEX"; sc.display.shading.light = "FLAT"
    cam = bpy.data.objects.new("HEAT_CAM", bpy.data.cameras.new("HEAT_CAM")); sc.collection.objects.link(cam)
    c = Vector((cx, float(np.median(wco[:, 1])), float(np.median(wco[:, 2]))))
    cam.location = c + Vector((0, -half * 7, 0)); cam.rotation_euler = (math.radians(90), 0, 0)
    sc.camera = cam; sc.render.resolution_x = sc.render.resolution_y = 800; sc.render.filepath = RENDER
    bpy.ops.render.render(write_still=True)
if SAVE:
    bpy.ops.wm.save_as_mainfile(filepath=SAVE)
