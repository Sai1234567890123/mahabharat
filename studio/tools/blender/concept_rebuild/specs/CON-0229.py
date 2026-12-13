"""CON-0229 High-angle aerial village: terracotta rooftops, winding cliff road, palm trees, and sheer basalt cliffs."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Aerial Cliffside Terracotta Village & Basalt Cliffs"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Clustered terracotta-roofed village houses in foreground and midground", src="description / lighting_plan", tags=["village"], min=0.06, where="bottom"),
    dict(item="Winding pale cliff road curving down the hillside", src="description / style", tags=["road"], min=0.02),
    dict(item="Tropical palm trees dotting the village slopes", src="description", tags=["palms"], min=0.015),
    dict(item="Sheer towering moss-emerald and grey basalt cliffs behind", src="description / lighting_plan", tags=["cliffs"], min=0.35),
    dict(item="Elevated drone-like downward-tilted aerial establishing framing", src="camera_plan", cam=dict(lens_max=34, z_min=6.0, pitch_max=-12)),
    dict(item="Late-afternoon raking directional sun casting deep valley canyon shadows", src="lighting_plan", visual=True),
    dict(item="Photorealistic Blender + Nuke aerial perspective depth haze", src="style / palette", visual=True),
]
VISUAL = {5: "partial: low raking sun from screen left throws the left cliff and the palms into long shadows, but the light is neutral midday-white, not warm late-afternoon",
          6: "partial: mist softens the back cliff wall, but the green slopes are flat untextured planes and the cliffs read as smooth blobs rather than photoreal basalt"}


def _village_house(k, loc, yaw, wall_m, roof_m, s=1.0, idx=0):
    parts = [
        k.box(f"vh_w_{idx}", (2.8 * s, 2.2 * s, 1.6 * s), (0, 0, 0.8 * s), wall_m),
        k.box(f"vh_rL_{idx}", (3.2 * s, 1.45 * s, 0.16 * s), (0, -0.58 * s, 1.85 * s), roof_m, rot=(28, 0, 0)),
        k.box(f"vh_rR_{idx}", (3.2 * s, 1.45 * s, 0.16 * s), (0, 0.58 * s, 1.85 * s), roof_m, rot=(-28, 0, 0)),
    ]
    h = k.join(parts, f"house_{idx}")
    h.location = loc
    h.rotation_euler = (0, 0, math.radians(yaw))
    return h


def _palm(k, loc, h, bark_m, leaf_m, idx=0):
    parts = [k.cyl(f"pm_tr_{idx}", 0.12, h, (0, 0, 0), bark_m, seg=8, r2=0.07, rot=(4, -3, 0))]
    for j in range(6):
        a = 2 * math.pi * j / 6
        parts.append(k.ribbon(f"pm_fr_{idx}_{j}", [(0, 0, h), (math.cos(a) * 0.8, math.sin(a) * 0.8, h + 0.25),
                                                   (math.cos(a) * 1.45, math.sin(a) * 1.45, h - 0.35)],
                              [0.14, 0.24, 0.03], leaf_m, up=(0, 0, 1)))
    p = k.join(parts, f"palm_{idx}")
    p.location = loc
    return p


def build(k):
    import bpy
    rnd = random.Random(229)
    k.render_setup(samples=20, style="photoreal", exposure=-0.1)
    k.world_sky(zenith=(0.24, 0.36, 0.52), horizon=(0.74, 0.72, 0.66), ground=(0.06, 0.09, 0.05), strength=0.85)

    # Sheer basalt & moss-emerald valley cliffs behind
    cliff_m = k.mat_noise("basalt_cliff", (0.12, 0.13, 0.14), (0.28, 0.27, 0.25), scale=0.18, rough=0.88, bump=0.7)
    moss_m = k.mat_noise("hill_emerald", (0.04, 0.14, 0.04), (0.14, 0.26, 0.07), scale=0.14, rough=0.86, bump=0.5)
    k.tag(k.plane("valley_floor", 320, 320, (0, 40, 0), moss_m), "cliffs")
    # k.mountains cones rendered as hanging facets from this high camera: use displaced rock masses as sheer walls
    import _agent4 as B
    for cx, cy, sc, sd in ((-30, 30, (15, 16, 34), 1), (31, 34, (15, 16, 38), 2), (0, 62, (52, 14, 42), 3)):
        mt = B.rock_mass(k, f"vcliff_{sd}", (cx, cy, 0), sc, cliff_m if sd != 2 else moss_m, disp=3.0, size=7.0, seed=sd)
        k.tag(mt, "cliffs")

    # Winding pale sunlit cliff road curving through the settlement
    road_m = k.mat_noise("cliff_road", (0.58, 0.50, 0.38), (0.72, 0.64, 0.50), scale=2.0, rough=0.85)
    road = k.ribbon("winding_road", [(-7.0, 1, 0.08), (3.5, 7, 0.08), (-3.5, 13, 0.08), (5.0, 19, 0.08), (-2.5, 27, 0.08), (4.5, 35, 0.08)],
                    [3.6, 3.4, 3.2, 3.0, 2.8, 2.6], road_m, up=(0, 0, 1))
    k.tag(road, "road")

    # Terracotta-roofed village houses in foreground & midground
    wall_m = k.mat("village_wall", (0.64, 0.56, 0.44), rough=0.82)
    roof_m = k.mat_noise("terracotta_tile", (0.52, 0.16, 0.08), (0.72, 0.24, 0.12), scale=6.0, rough=0.72, bump=0.3)
    houses = [
        (-4.5, -2.5, 18, 1.15), (-0.5, -3.2, -12, 1.1), (3.8, -1.8, 25, 1.05),
        (-5.2, 3.2, -20, 1.0), (1.2, 2.8, 15, 1.05), (5.2, 4.2, -28, 1.0),
        (-2.5, 7.8, 8, 0.95), (2.8, 9.5, -15, 0.95), (-4.0, 12.0, 22, 0.9),
    ]
    for i, (hx, hy, hyaw, hs) in enumerate(houses):
        k.tag(_village_house(k, (hx, hy, 0.0), hyaw, wall_m, roof_m, s=hs, idx=i), "village")

    # Tropical palm trees dotting the slope
    bark = k.mat("palm_bark", (0.18, 0.14, 0.10), rough=0.9)
    frond = k.mat("palm_frond", (0.08, 0.28, 0.06), rough=0.65)
    for i in range(14):
        px, py = rnd.uniform(-8.5, 8.5), rnd.uniform(-3.0, 16.0)
        k.tag(_palm(k, (px, py, 0.0), rnd.uniform(3.2, 4.8), bark, frond, idx=i), "palms")

    # Late-afternoon raking sun carving deep valley shadows
    k.sun(azimuth=-65, elevation=22, color=(1.0, 0.86, 0.60), strength=4.6, angle=2.5)
    k.light("AREA", (0.0, -10.0, 14.0), color=(0.68, 0.78, 0.92), energy=800, size=10.0, target=(0, 8, 1))

    k.camera((-3.5, -14.0, 11.5), (1.0, 10.0, 5.8), lens=28)
    k.post(mist=(22, 130, (0.64, 0.66, 0.68), 0.52), bloom=0.35, bloom_threshold=0.9, contrast=8, vignette=0.2)
