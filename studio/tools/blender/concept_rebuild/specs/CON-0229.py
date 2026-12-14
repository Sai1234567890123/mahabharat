"""CON-0229 High-angle aerial village: terracotta rooftops, winding cliff road, palm trees, and sheer basalt cliffs."""
import math
import pathlib
import random
import sys
from mathutils import Vector
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Aerial Cliffside Terracotta Village & Basalt Cliffs"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Clustered terracotta-roofed village houses in foreground and midground", src="description / lighting_plan", tags=["village"], min=0.03, where="bottom"),
    dict(item="Winding pale cliff road curving down the hillside", src="description / style", tags=["road"], min=0.008),
    dict(item="Tropical palm trees dotting the village slopes", src="description", tags=["palms"], min=0.008),
    dict(item="Sheer towering moss-emerald and grey basalt cliffs behind", src="description / lighting_plan", tags=["cliffs"], min=0.30),
    dict(item="Elevated drone-like downward-tilted aerial establishing framing", src="camera_plan", cam=dict(lens_max=34, z_min=6.0, pitch_max=-12)),
    dict(item="Late-afternoon raking directional sun casting deep valley canyon shadows", src="lighting_plan", visual=True),
    dict(item="Photorealistic Blender + Nuke aerial perspective depth haze", src="style / palette", visual=True),
]
VISUAL = {}



def _xc(y):
    """meandering valley floor centre line"""
    return 22.0 * math.sin(y / 85.0) + 8.0 * math.sin(y / 31.0)


def _z(x, y):
    """V-shaped valley: a narrow green floor, terraced foothills, then sheer basalt walls up to wooded rims, the far
    valley head rising into a hazy ridge"""
    d = abs(x - _xc(y))
    side = 1.0 if x > _xc(y) else -1.0
    sm = lambda a, b, v: 0.0 if v <= a else 1.0 if v >= b else ((v - a) / (b - a)) ** 2 * (3 - 2 * ((v - a) / (b - a)))
    wall0 = 135.0 + 18.0 * math.sin(y / 47.0 + side) + 10.0 * math.sin(y / 13.0 + 2 * side)
    z = 0.10 * max(0.0, d - 18.0) ** 1.25                       # floor -> foothill slope
    z += 135.0 * sm(wall0, wall0 + 45.0, d)                      # sheer basalt wall
    z += 0.30 * max(0.0, d - wall0 - 45.0)                       # plateau above the rim
    z += 0.25 * max(0.0, y - 420.0)                              # valley head rises
    z += 3.5 * math.sin(x / 9.0 + y / 23.0) * math.sin(y / 17.0 - x / 29.0) * min(1.0, d / 40.0)
    return z


def build(k):
    import bpy
    import _agent1 as a1
    rnd = random.Random(229)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.30, 0.42, 0.62), horizon=(0.92, 0.84, 0.70), ground=(0.2, 0.2, 0.18), strength=0.9,
                sun_dir=(-0.64, -0.58, 0.5), sun_color=(1.0, 0.78, 0.5), sun_glow=0.6, glow_size=0.012)

    # the valley: one smooth terrain, green where gentle, streaked banded basalt where sheer
    terr_m = a1.slope_mat("valley", flat=((0.035, 0.11, 0.025), (0.15, 0.27, 0.06)),
                          steep=((0.06, 0.06, 0.065), (0.27, 0.25, 0.22)), lo=0.5, hi=0.78, scale=0.03, strata=0.55)
    k.tag(a1.height_mesh(k, "valley", _z, -420, 420, -160, 1100, 220, 300, terr_m), "cliffs")

    # forest scatter on the gentle slopes and rims (not on the cliffs, not in the village)
    tree_pts = []
    for _ in range(2600):
        x, y = rnd.uniform(-380, 380), rnd.uniform(-60, 520)
        z = _z(x, y)
        gx = (_z(x + 2, y) - _z(x - 2, y)) / 4
        gy = (_z(x, y + 2) - _z(x, y - 2)) / 4
        if gx * gx + gy * gy > 0.5:
            continue
        if abs(x - _xc(y)) < 30 and y < 150:
            continue
        tree_pts.append((x, y, z - 0.5))
    k.tag(a1.blob_trees(k, tree_pts, r=(2.0, 3.6), m=k.mat_noise("canopy", (0.04, 0.12, 0.03), (0.12, 0.26, 0.05),
                                                                       scale=0.8, rough=0.9, bump=0.6), seed=3), "cliffs")

    # pale road: winds along the floor through the village, then switchbacks up the right foothill
    road_m = k.mat_noise("road", (0.62, 0.55, 0.42), (0.78, 0.70, 0.55), scale=1.5, rough=0.9, bump=0.1)
    rp = [(_xc(y) + 4.0 * math.sin(y / 19.0), y) for y in range(-20, 260, 6)]
    rp += [(_xc(260) + 8 + i * 6, 262 + i * 2.5) for i in range(1, 7)]
    k.tag(k.ribbon("road", [(x, y, _z(x, y) + 0.35) for x, y in rp], [5.0] * len(rp), road_m, up=(0, 0, 1)), "road")

    # terracotta-roofed village clustered along the road and up the lower terraces
    walls = [k.mat("lime_wall", (0.80, 0.74, 0.62), rough=0.85), k.mat("ochre_wall", (0.72, 0.56, 0.36), rough=0.85)]
    tiles = [k.mat_noise(f"tile{i}", c1, c2, scale=3.0, rough=0.7, bump=0.4) for i, (c1, c2) in enumerate(
        [((0.42, 0.10, 0.04), (0.62, 0.20, 0.08)), ((0.50, 0.15, 0.06), (0.70, 0.28, 0.12))])]
    n = 0
    for _ in range(400):
        if n >= 64:
            break
        y = rnd.uniform(10, 180)
        off = rnd.choice((-1, 1)) * rnd.uniform(6.0, 34.0)
        x = _xc(y) + 4.0 * math.sin(y / 19.0) + off
        z = _z(x, y)
        if (_z(x + 3, y) - _z(x - 3, y)) ** 2 > 9:
            continue
        w, d = rnd.uniform(6, 10), rnd.uniform(5, 7.5)
        hs = a1.hip_roof(k, (x, y, z - 0.6), w, d, rnd.uniform(3.2, 4.5), rnd.uniform(2.2, 3.2), walls[n % 2], tiles[n % 2],
                         face=rnd.uniform(-20, 20) + (90 if n % 5 == 0 else 0), name=f"house{n}", eave=0.8)
        k.tag(hs, "village")
        n += 1
    # palms dotting the village slopes
    bark = k.mat("palm_bark", (0.22, 0.18, 0.13), rough=0.9)
    frond = k.mat("palm_frond", (0.10, 0.26, 0.05), rough=0.7)
    for i in range(40):
        y = rnd.uniform(15, 190)
        x = _xc(y) + rnd.choice((-1, 1)) * rnd.uniform(4, 40)
        k.tag(a1.palm_tree(k, (x, y, _z(x, y) - 0.3), rnd.uniform(11, 17), bark, frond, seed=i, name=f"palm{i}",
                           lean=(rnd.uniform(-0.15, 0.15), rnd.uniform(-0.15, 0.15))), "palms")

    # late-afternoon sun low from screen left: the left wall falls into deep shadow, roofs and right wall lit
    k.sun(azimuth=-48, elevation=30, color=(1.0, 0.74, 0.46), strength=4.2, angle=1.0)

    k.camera((-20.0, -140.0, 150.0), (5.0, 200.0, 0.0), lens=30, clip_end=4000)
    k.post(mist=(140, 1100, (0.86, 0.80, 0.68), 0.55), bloom=0.25, bloom_threshold=1.0, contrast=6, saturation=1.05,
           vignette=0.18)
