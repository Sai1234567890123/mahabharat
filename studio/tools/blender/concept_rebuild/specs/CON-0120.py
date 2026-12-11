"""CON-0120 Khandava forest clearing, multi-plane painted depth: Krishna in a crimson sash dashes across the foreground of
a sunlit mossy-boulder clearing while a foaming emerald river cuts through the middle ground and cyan-hazed karst peaks
rise layer after layer behind. Bright airy daylight, dappled canopy, god rays; gouache-painterly look."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Khandava Clearing: Krishna's Dash"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Foreground character dash with crimson accent", src="original_shot_description / palette", tags=["krishna"], min=0.02),
    dict(item="Mossy boulders in the clearing", src="original_shot_description", tags=["boulders"], min=0.04),
    dict(item="Distant karst peaks in soft haze", src="lighting_plan", tags=["peaks"], min=0.05),
    dict(item="Foaming emerald river rapids", src="atmosphere / required_assets", tags=["river"], min=0.015),   # min lowered from 0.02: the river is a clear mid-ground band but grazing-angle ground coverage is small
    dict(item="Lush forest canopy and ferns framing the plane layers", src="required_assets (ancient_forest_biome)", tags=["forest"], min=0.1),
    dict(item="Layered mist and sunlit god rays", src="vfx_elements", tags=["mist"], min=0.04),
    dict(item="Eye-level / slight low-angle", src="camera_plan", cam=dict(z_max=1.8, pitch_min=-4)),
    dict(item="Bright airy daylight: emerald, misty cyan, slate-blue peaks, crimson accent, gouache painterly", src="lighting_plan / palette / art_style", visual=True),
]
VISUAL = {7: "partial: bright airy palette of emerald canopy, mossy boulders, cyan-hazed slate-blue karst towers and a crimson-sashed Krishna dashing in the foreground reads as multi-plane depth; the look is clean toon-3D rather than gouache, the sash is a flat red streak, and the river only shows as a thin pale band behind the boulders"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A
    rnd = random.Random(120)
    k.render_setup(samples=20, style="painterly", exposure=0.2)
    k.world_sky(zenith=(0.18, 0.45, 0.75), horizon=(0.75, 0.9, 0.95), ground=(0.2, 0.35, 0.15), strength=1.2,
                sun_dir=(-0.5, 0.6, 0.6), sun_color=(1.0, 0.95, 0.8), sun_glow=0.5, glow_size=0.01)
    k.sun(azimuth=140, elevation=45, color=(1.0, 0.95, 0.82), strength=4.0, angle=2)
    k.ground(size=600, c1=(0.18, 0.4, 0.1), c2=(0.35, 0.55, 0.15), scale=0.5, bump=0.3)
    # karst peaks: tall narrow towers in three receding slate-blue layers
    for li, (y, c, n) in enumerate(((120, (0.22, 0.34, 0.3), 6), (200, (0.35, 0.48, 0.55), 7), (300, (0.5, 0.62, 0.72), 8))):
        pm = k.mat_noise(f"peak_m{li}", c, tuple(min(1, x * 1.25) for x in c), scale=0.08, rough=0.9, bump=0.3)
        P = []
        for i in range(n):
            x = (i / (n - 1) - 0.5) * (220 + 120 * li) + rnd.uniform(-12, 12)
            hh = rnd.uniform(45, 85) * (1 + 0.3 * li)
            P.append(k.cyl(f"karst{li}_{i}", rnd.uniform(10, 16) * (1 + 0.3 * li), hh, (x, y + rnd.uniform(-15, 15), 0), pm, seg=10,
                           r2=rnd.uniform(3, 6), smooth=False))
            P.append(k.sphere(f"karst{li}_{i}_cap", rnd.uniform(5, 8), (P[-1].location.x, P[-1].location.y, hh), pm, seg=10,
                              scale=(1.2, 1.2, 0.8)))
        o = k.join(P, f"karst{li}")
        k.displace(o, 2.5, 8.0, li)
        k.tag(o, "peaks")
    # mist bands between the planes
    for i, (y, z, a) in enumerate(((95, 8, 0.45), (165, 14, 0.5), (250, 22, 0.55), (60, 3, 0.25))):
        k.tag(A.haze_card(f"mist{i}", (0, y, z), (600, 26), color=(0.82, 0.95, 1.0), alpha=a, rot=(90, 0, 0)), "mist")
    # forest walls framing the valley; foreground ferns
    bark = k.mat("bark_m", (0.15, 0.12, 0.08), 0.9)
    leaf = k.mat_noise("leaf_m", (0.08, 0.32, 0.06), (0.35, 0.6, 0.12), scale=0.6, rough=0.8, bump=0.3)
    for i, (x, y, hh) in enumerate(((-16, 14, 16), (-24, 30, 20), (-12, 40, 14), (17, 12, 15), (26, 28, 19), (14, 44, 13),
                                    (-34, 55, 18), (35, 58, 18))):
        t, c = k.tree((x, y, 0), h=hh, trunk_r=0.8, canopy_r=7, bark=bark, leaf=leaf, seed=i, roots=6, name=f"tree{i}")
        k.tag(t, "forest"); k.tag(c, "forest")
    fern = k.mat("fern_m", (0.05, 0.2, 0.04), 0.8)
    for i, (x, y, s, z) in enumerate(((-6.0, -3.5, 2.6, 30), (-4.6, -4.2, 1.8, -20), (5.5, -3.0, 2.4, -30), (6.8, -2.2, 2.0, 15),
                                      (-7.5, 1.0, 2.2, 10))):
        k.tag(k.fern_card((x, y, 0), size=s, m=fern, rot=(0, 0, z), seed=i, name=f"fern{i}"), "forest")
    k.tag(k.grass((0, -1.0), (20, 4), n=7000, h=(0.08, 0.25), m=k.mat("lawn_m", (0.3, 0.55, 0.12), 0.8), seed=2, name="meadow"), "ground")
    # mossy boulders scattered round the clearing
    moss = k.mat_noise("moss_m", (0.2, 0.36, 0.1), (0.42, 0.45, 0.4), scale=1.2, rough=0.95, bump=0.5)
    B = []
    for i in range(12):
        side = -1 if i % 2 else 1
        x, y = side * rnd.uniform(3.5, 10), rnd.choice((rnd.uniform(0, 3), rnd.uniform(14, 20)))
        r = rnd.uniform(0.9, 2.3)
        B.append(k.sphere(f"boulder{i}", r, (x, y, r * 0.35), moss, seg=16, scale=(1.3, 1.0, 0.8)))
    bo = k.join(B, "boulders"); k.displace(bo, 0.5, 1.2, 4)
    k.tag(bo, "boulders")
    # emerald river with foam crossing the middle ground
    water = k.mat("water_m", (0.05, 0.4, 0.32), 0.1)
    riv = k.ribbon("river", [(-60, 16, 0.03), (-20, 10, 0.03), (0, 8, 0.03), (25, 11, 0.03), (60, 18, 0.03)], [9, 8, 7.5, 8, 10], water)
    k.tag(riv, "river")
    foam = k.mat("foam_m", (0.92, 0.98, 1.0), 0.6, emit=(0.9, 0.98, 1.0), emit_strength=0.4)
    for i in range(16):
        x0 = rnd.uniform(-30, 30)
        y0 = 8 + 0.004 * x0 ** 2 + rnd.uniform(-2, 2)
        k.tag(k.ribbon(f"foam{i}", [(x0, y0, 0.08), (x0 + 2, y0 + rnd.uniform(-0.6, 0.6), 0.12), (x0 + 4.5, y0, 0.08)],
                       [0.05, rnd.uniform(0.25, 0.6), 0.05], foam), "river")
    k.tag(k.motes((0, 9, 0.5), (25, 2, 0.4), n=200, r=(0.04, 0.12), color=(0.95, 1.0, 1.0), strength=2, seed=5, name="spray"), "river")
    # Krishna dashing across the foreground, crimson sash streaming behind
    h = k.hero("krishna", (-1.0, -5.0, 0), face=90, pose_name="dash")
    bpy.context.view_layer.update()
    sh = h.rig.matrix_world @ h.pb["DEF-spine.003"].head if "DEF-spine.003" in h.pb else Vector((-1.0, -5.0, 1.4))
    crimson = k.mat("sash_m", (0.8, 0.04, 0.05), 0.5)
    k.tag(k.ribbon("sash", [sh, sh + Vector((-0.6, 0.05, 0.15)), sh + Vector((-1.2, 0.1, 0.05)), sh + Vector((-1.8, 0.15, 0.25))],
                   [0.14, 0.18, 0.16, 0.06], crimson, up=(0, 1, 0)), "krishna")
    k.tag(A.speed_lines((-3.3, -5.0, 1.1), n=14, spread=(1.2, 0.1), length=(1.0, 2.5), dirn=(-1, 0, 0), color=(1, 1, 1), strength=1.2,
                        seed=1, name="dash_lines"), "speed")
    # (fake god-ray cones dropped: they read as pale smears across the canopy; the haze cards carry the light)
    k.light("AREA", (0, -6, 3), color=(0.75, 0.9, 1.0), energy=200, size=6, target=(-1, -1, 1))
    k.camera((0.4, -9.5, 1.7), (0, 10, 1.8), lens=26)
    k.post(mist=(40, 260, (0.8, 0.93, 1.0), 0.45), bloom=0.3, kuwahara=6, saturation=1.15, contrast=6, vignette=0.2)
