"""Study 070 demo: frame-by-frame 2D FX in Blender Grease Pencil, set up the way the free apps work
(one drawing per frame, onion skin on, guide layer), for S1E01 sc01 S09: Ganesha snaps his tusk,
2-frame white-gold impact flash on ones, then a dust puff on twos (shots.md, bible two-tone impact frames).

The video's lesson for us: the free apps differ mostly in onion skin, undo and layer safety; drawing in five
apps made the character drift in size. So: one tool, one guide layer, onion skin always on, a saved copy per pass.

  blender -b -P gp_impact_fx.py -- --out C:\\Users\\dharm\\MahabharatBuild\\youtube-study\\demos\\070_gp_fx_on_twos\\out
  blender -b <S09 layout>.blend -P gp_impact_fx.py -- --camera CAM_S09_tusk --at 0.0,0.0,0.9 --out ...\\out

Writes gp_impact_fx.blend (copy) with object FX_S09_impact: layers GUIDE (locked), FLASH (frames 1-2), DUST (3,5,7,9,11).
The strokes are a procedural starting point; sai redraws over them in Draw mode with onion skin showing the keys.
"""
import argparse
import math
import pathlib
import random
import sys

import bpy
from mathutils import Vector

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--camera", default="")
ap.add_argument("--at", default="0,0,0.9", help="impact point in world space (tusk tip)")
ap.add_argument("--start", type=int, default=1)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
at = Vector(float(v) for v in a.at.split(","))
random.seed(9)
scene = bpy.context.scene
scene.render.fps = 24

# Grease Pencil v3 data block (Blender 4.3+: grease_pencils_v3; 5.x: grease_pencils)
gp_coll = bpy.data.grease_pencils_v3 if hasattr(bpy.data, "grease_pencils_v3") else bpy.data.grease_pencils
gp = gp_coll.new("FX_S09_impact")
ob = bpy.data.objects.new("FX_S09_impact", gp)
scene.collection.objects.link(ob)
ob.location = at
if a.camera and a.camera in bpy.data.objects:  # face the camera so strokes draw on the picture plane
    cam = bpy.data.objects[a.camera]
    ob.rotation_euler = cam.matrix_world.to_euler()
else:
    ob.rotation_euler = (math.radians(90), 0, 0)  # XZ plane, facing -Y

def gp_mat(name, rgb):  # bible.md: Ganesha / divine light white-gold, dust pale gold #E9CF9A
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not m.is_grease_pencil:
        bpy.data.materials.create_gpencil_data(m)
    m.grease_pencil.color = (*rgb, 1.0)
    gp.materials.append(m)
    return len(gp.materials) - 1

M_CORE = gp_mat("FX_white_core", (1.0, 0.95, 0.80))
M_GOLD = gp_mat("FX_gold_rim", (1.0, 0.69, 0.18))
M_DUST = gp_mat("FX_dust", (0.91, 0.81, 0.60))
M_GUIDE = gp_mat("FX_guide", (0.25, 0.55, 1.0))

def stroke(drawing, pts, mat, radius=0.01):
    drawing.add_strokes([len(pts)])
    s = drawing.strokes[-1]
    s.material_index = mat
    for p, (x, y) in zip(s.points, pts):
        p.position = (x, y, 0.0)  # local XY of the GP object = picture plane
        p.radius = radius
    return s

def circle(r, n=24, cx=0.0, cy=0.0, wobble=0.0):
    return [(cx + (r + random.uniform(-wobble, wobble)) * math.cos(t), cy + (r + random.uniform(-wobble, wobble)) * math.sin(t))
            for t in (i / n * math.tau for i in range(n + 1))]

# GUIDE: the size reference the video lacked (her character changed size between apps)
guide = gp.layers.new("GUIDE")
gdraw = guide.frames.new(a.start).drawing
stroke(gdraw, circle(0.35), M_GUIDE, 0.003)            # max reach of the flash
stroke(gdraw, [(-0.6, 0), (0.6, 0)], M_GUIDE, 0.002)   # horizon of the tusk tip
stroke(gdraw, [(0, -0.6), (0, 0.6)], M_GUIDE, 0.002)
guide.lock = True
guide.opacity = 0.4

# FLASH on ones: frame 1 = white starburst, frame 2 = gold rim ring, then nothing
flash = gp.layers.new("FLASH")
d1 = flash.frames.new(a.start).drawing
for i in range(12):
    t = i / 12 * math.tau + random.uniform(-0.1, 0.1)
    r = random.uniform(0.22, 0.35)
    stroke(d1, [(0, 0), (r * math.cos(t), r * math.sin(t))], M_CORE, 0.02)
d2 = flash.frames.new(a.start + 1).drawing
stroke(d2, circle(0.28, wobble=0.02), M_GOLD, 0.025)
flash.frames.new(a.start + 2)  # empty key ends the flash

# DUST on twos: expanding, thinning ring of puffs, drawn every second frame
dust = gp.layers.new("DUST")
for k, f in enumerate(range(a.start + 2, a.start + 12, 2)):
    dd = dust.frames.new(f).drawing
    r = 0.12 + 0.07 * k
    for j in range(7 - k):
        t = j / max(1, 7 - k) * math.tau + k * 0.3
        stroke(dd, circle(0.03 + 0.01 * k, 10, r * math.cos(t), r * math.sin(t) - 0.02 * k, 0.005), M_DUST, 0.008 - 0.001 * k)
dust.frames.new(a.start + 12)  # empty key: dust gone

# onion skin like the apps: one key before and after, coloured
for attr, val in (("onion_mode", "RELATIVE"), ("ghost_before_range", 1), ("ghost_after_range", 1), ("onion_factor", 0.5)):
    if hasattr(gp, attr):
        setattr(gp, attr, val)
scene.frame_start, scene.frame_end = a.start, a.start + 14
bpy.ops.wm.save_as_mainfile(filepath=str(out / "gp_impact_fx.blend"), copy=True)
print("FX_S09_impact written with layers", [l.name for l in gp.layers])
