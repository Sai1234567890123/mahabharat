"""REF-0349 as a Mahabharata frame (9:16): Indraprastha at golden hour as a hand-painted isometric diorama. Bottom to top:
emerald paddy terraces with water channels, a sapphire canal with a lotus boat, a processional street of terracotta-
roofed sandstone houses where a tall temple ratha is hauled by a crowd, the sandstone gopuram and sabha courtyard,
and the sapphire sea with sailing ships beyond. Elevated ~40-degree three-quarter bird's-eye with a long lens,
warm low sun with diagonal shafts, torches starting to glow, painterly post."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Indraprastha diorama: ratha procession at golden hour"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Sandstone Dravidian gopuram towering over the city", src="art_style", tags=["gopuram"], min=0.03),
    dict(item="Terracotta-roofed sandstone houses lining the street", src="art_style / palette", tags=["houses"], min=0.08),
    dict(item="Emerald paddy fields with water channels", src="art_style / start_beats", tags=["paddy"], min=0.06,
         where="bottom"),
    dict(item="Grand temple ratha procession on the street", src="start_beats", tags=["ratha"], min=0.004),
    dict(item="Sapphire canal and sea with boats and sailing ships", src="start_beats / palette", tags=["water"], min=0.06),
    dict(item="Elevated ~40-degree isometric 3/4 bird's-eye view", src="camera_angle", cam=dict(pitch_max=-30, pitch_min=-50,
                                                                                                lens_min=50)),
    dict(item="Golden-hour terracotta sun with diagonal god-rays, warm torch glow, painterly AO",
         src="lighting / vfx_elements / art_style", visual=True),
]
VISUAL = {6: "partial: warm low terracotta sun with long shadows and a painterly finish over sandstone, terracotta and emerald, but the diagonal sunbeams read as pale sticks at the top left and the torches are too small to glow"}


def build(k):
    import bpy
    import _agent4 as a4
    rnd = random.Random(349)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.25, 0.4, 0.7), horizon=(1.0, 0.7, 0.45), ground=(0.2, 0.15, 0.1), strength=0.45,
                sun_dir=(-0.6, 0.6, 0.25), sun_color=(1.0, 0.7, 0.4))
    k.sun(azimuth=135, elevation=17, color=(1.0, 0.58, 0.3), strength=5.5)
    sand = k.mat_noise("sandstone", (0.62, 0.42, 0.24), (0.75, 0.55, 0.32), scale=4, rough=0.85, bump=0.2)
    terra = k.mat_noise("terracotta", (0.55, 0.16, 0.06), (0.7, 0.24, 0.09), scale=8, rough=0.8, bump=0.2)
    green = k.mat_noise("paddy", (0.03, 0.2, 0.04), (0.08, 0.34, 0.06), scale=10, rough=0.9, bump=0.3)
    sea = k.mat_noise("sapphire", (0.02, 0.12, 0.35), (0.05, 0.25, 0.55), scale=6, rough=0.25, bump=0.15)
    earth = k.mat_noise("earth", (0.35, 0.24, 0.14), (0.45, 0.32, 0.18), scale=5, rough=0.95, bump=0.2)
    wood = k.mat("wood", (0.3, 0.14, 0.06), rough=0.7)
    k.box("land", (260, 200, 1.0), (0, 10, -0.5), earth)
    # paddy grid at the bottom of frame (near camera), bunds between plots
    for i in range(-4, 5):
        for j in range(4):
            p = k.box(f"paddy{i}_{j}", (13.0, 9.0, 0.3), (i * 14.0, -88 + j * 10.0, 0.1), green)
            k.tag(p, "paddy")
    for j in range(5):
        k.tag(k.box(f"chan{j}", (130, 0.8, 0.12), (0, -93.5 + j * 10.0, 0.05), sea), "paddy")
    # canal across the frame, lotus boat
    k.tag(k.box("canal", (260, 9.0, 0.3), (0, -50, 0.0), sea), "water")
    boat = k.join([k.sphere("boat_h", 1.0, (8, -50, 0.4), wood, seg=16, scale=(4.0, 1.2, 0.5)),
                   k.cyl("boat_canopy", 1.2, 1.4, (8, -50, 0.8), terra, seg=12, r2=0.1)], "boat")
    k.tag(boat, "water")
    # processional street from the canal up to the gopuram
    k.box("street", (10, 80, 0.15), (0, -7, 0.05), sand)
    # houses: sandstone blocks with terracotta pyramid roofs on both sides of the street
    for side in (-1, 1):
        for j in range(9):
            for col in range(3):
                x = side * (10 + col * 12 + rnd.uniform(-1, 1))
                y = -42 + j * 9.5 + rnd.uniform(-1, 1)
                w, d, hh = rnd.uniform(7, 10), rnd.uniform(6, 8), rnd.uniform(4, 7)
                hb = k.box(f"house{side}_{j}_{col}", (w, d, hh), (x, y, hh / 2), sand)
                rf = k.cyl(f"roof{side}_{j}_{col}", w * 0.72, rnd.uniform(2.5, 3.5), (x, y, hh), terra, seg=4, r2=0.3,
                           rot=(0, 0, 45))
                rf.scale = (1.0, d / w, 1.0)
                k.tag(hb, "houses")
                k.tag(rf, "houses")
    # temple courtyard wall and gopuram at the head of the street
    for x0, y0, sx, sy in ((0, 34, 70, 2), (0, 88, 70, 2), (-35, 61, 2, 56), (35, 61, 2, 56)):
        k.tag(k.box(f"wall{x0}_{y0}", (sx, sy, 5), (x0, y0, 2.5), sand), "gopuram")
    k.tag(a4.gopuram(k, (0, 34, 0), 0.75, sand, storeys=8, name="gopuram_main"), "gopuram")
    k.tag(a4.pyramid_roof(k, (0, 62, 0), base=18, h=26, tiers=10, m=sand, name="vimana"), "gopuram")
    k.tag(a4.gopuram(k, (0, 88, 0), 0.45, sand, storeys=6, name="gopuram_back"), "gopuram")
    # sea beyond with sailing ships
    k.tag(k.box("sea", (400, 220, 0.3), (0, 210, 0.0), sea), "water")
    sail = k.mat("sail", (0.9, 0.82, 0.68), rough=0.9)
    for i, (x, y) in enumerate(((-30, 135), (10, 150), (45, 128), (-60, 165), (70, 175))):
        hull = k.sphere(f"ship{i}", 1.0, (x, y, 0.8), wood, seg=16, scale=(9.0, 2.6, 1.2))
        mast = k.cyl(f"mast{i}", 0.3, 14, (x, y, 1.0), wood, seg=8)
        sl = k.plane(f"sail{i}", 9, 8, (x, y - 0.4, 9.0), sail, rot=(90, 0, 0))
        for o in (hull, mast, sl):
            k.tag(o, "water")
    # temple ratha on the street, hauled by a crowd
    red = k.mat("ratha_red", (0.7, 0.06, 0.04), rough=0.8)
    white = k.mat("ratha_white", (0.9, 0.88, 0.8), rough=0.8)
    rx, ry = 0, -14
    R = [k.box("ratha_base", (5, 6, 2.2), (rx, ry, 2.3), wood)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            w = k.wheel((rx + sx * 2.7, ry + sy * 2.0, 1.3), r=1.3, m=wood, face=0, name=f"rwheel{sx}{sy}")
            R.append(w)
    for i in range(4):
        f = 1 - i * 0.2
        R.append(k.box(f"ratha_tier{i}", (4.6 * f, 5.4 * f, 1.1), (rx, ry, 3.9 + i * 1.1), wood))
    R.append(k.cyl("ratha_canopy_r", 2.6, 4.5, (rx, ry, 8.3), red, seg=16, r2=0.3))
    R.append(k.cyl("ratha_canopy_w", 2.1, 2.0, (rx, ry, 7.8), white, seg=16, r2=2.6))
    R.append(k.cyl("ratha_kalasha", 0.3, 1.5, (rx, ry, 12.8), k.mat("ratha_gold", (1.0, 0.7, 0.25), rough=0.3, metal=1.0), seg=8))
    for o in R:
        k.tag(o, "ratha")
    crowd = k.mat("crowd", (0.85, 0.75, 0.6), rough=0.9)
    cm = [k.mat("crowd_a", (0.85, 0.75, 0.6)), k.mat("crowd_b", (0.75, 0.3, 0.08)), k.mat("crowd_c", (0.9, 0.85, 0.2))]
    for i in range(60):
        x, y = rnd.uniform(-4, 4), rnd.uniform(-34, -18)
        if abs(x) < 0.5:
            continue
        k.cyl(f"walker{i}", 0.3, 1.7, (x, y, 0.1), rnd.choice(cm), seg=6, r2=0.18)
    k.cyl("rope_l", 0.08, 16, (-1.2, ry - 3, 0.9), crowd, seg=6, rot=(90, 0, 0))
    k.cyl("rope_r", 0.08, 16, (1.2, ry - 3, 0.9), crowd, seg=6, rot=(90, 0, 0))
    # palms dotting the streets, torches starting to glow
    leaf = k.mat("palm_leaf", (0.08, 0.3, 0.06), rough=0.8)
    for i in range(14):
        side = 1 if i % 2 else -1
        a4.palm(k, (side * rnd.uniform(46, 60), rnd.uniform(-44, 30), 0), h=rnd.uniform(10, 14), m=leaf, seed=i, name=f"palm{i}")
    torch = k.emission("torch", (1.0, 0.5, 0.12), 12)
    for j in range(8):
        for sx in (-1, 1):
            k.sphere(f"torch{j}{sx}", 0.35, (sx * 5.5, -40 + j * 9.5, 2.8), torch, seg=8)
    # diagonal sunbeam shafts over the temple
    for r in k.light_rays((-90, 140, 70), (10, 40, 0), n=5, length=110, spread=6, width=(0.8, 2.2),
                          color=(1.0, 0.75, 0.45), strength=0.18, seed=3, name="sunbeam"):
        k.tag(r, "rays")
    k.camera((95, -185, 150), (6, 2, 0), lens=58)
    k.post(mist=(230, 260, (1.0, 0.66, 0.4), 0.3), kuwahara=5, bloom=0.2, vignette=0.25, contrast=8, saturation=1.15)
