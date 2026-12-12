"""CON-0275 Western Ghats / Himalayan cliffside stone fortress set extension (Girivraja / Indraprastha): extreme wide
aerial establishing view of a massive carved slate-grey stone citadel anchored into a sage-green mountain ridge,
surrounded by heavy overcast mountain fog and tiny crimson flag accents."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Cliffside Stone Citadel: Overcast Mountain Ridge Set Extension"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Massive carved slate-grey stone fortress anchored into the cliffside", src="original_shot_description / lighting_plan", tags=["fortress"], min=0.14, where="upper_half"),
    dict(item="Craggy sage-green and slate mountain ridge terrain", src="original_shot_description / lighting_plan", tags=["ridge"], min=0.18),
    dict(item="Tiny crimson flags along the fortress battlements", src="lighting_plan", tags=["flags"], min=0.002),
    dict(item="Low-lying white mountain fog banks drifting across the gorge", src="style atmosphere", tags=["fog_banks"], min=0.03),
    dict(item="Wide aerial establishing angle looking up at the ridge citadel", src="camera_plan / style", cam=dict(z_min=8.0, lens_max=32)),
    dict(item="Cool overcast misty mountain daylight with desaturated slate-grey stone, sage-green slopes, misty cloud white, and crimson accents", src="lighting_plan", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(275)
    k.render_setup(samples=20, style="photoreal", exposure=0.05)
    k.world_sky(zenith=(0.24, 0.3, 0.38), horizon=(0.64, 0.68, 0.72), ground=(0.12, 0.14, 0.12), strength=1.3)
    k.sun(azimuth=55, elevation=42, color=(0.88, 0.92, 0.96), strength=2.6, angle=25)
    # sage-green mountain ridge and slate cliffs
    sage_m = k.mat_noise("mountain_sage", (0.11, 0.16, 0.1), (0.24, 0.28, 0.18), scale=0.06, rough=0.88, bump=0.7)
    cliff_m = k.mat_noise("cliff_slate", (0.1, 0.11, 0.12), (0.22, 0.23, 0.24), scale=0.12, rough=0.85, bump=0.85)
    ridge = [
        k.plane("valley_floor", 320, 320, (0, 40, -2.0), sage_m),
        k.mountains((0, 44, 0), width=120, height=26, depth=18, m=sage_m, seed=275, peaks=9),
        k.mountains((-26, 26, 0), width=55, height=18, depth=16, m=cliff_m, seed=12, peaks=6),
        k.mountains((28, 28, 0), width=55, height=19, depth=16, m=cliff_m, seed=34, peaks=6),
        k.box("cliff_shelf", (44, 22, 14), (0, 34, 7.0), cliff_m),
    ]
    k.displace(ridge[-1], strength=1.6, size=3.0, seed=7)
    for o in ridge:
        k.tag(o, "ridge")
    # massive carved slate-grey stone fortress built into the cliff shelf (z=13..34)
    stone_m = k.mat_noise("fort_slate", (0.14, 0.15, 0.16), (0.28, 0.29, 0.31), scale=0.45, rough=0.8, bump=0.6)
    fort = [
        k.box("bastion_main", (30, 12, 11), (0, 32, 18.5), stone_m),
        k.box("upper_keep", (18, 9, 9), (-1, 34, 27.5), stone_m),
        k.spire((-9, 27, 14), h=18, r=2.6, m=stone_m, tiers=7, name="tower_l"),
        k.spire((9, 27, 14), h=19, r=2.8, m=stone_m, tiers=7, name="tower_r"),
        k.spire((-1, 34, 31), h=14, r=3.2, m=stone_m, tiers=8, name="citadel_spire"),
        k.box("grand_stair", (5.0, 18, 3.0), (0, 20, 9.5), stone_m, rot=(-28, 0, 0)),
    ]
    for i in range(-3, 4):
        x0, x1 = i * 3.6 - 1.6, i * 3.6 + 1.6
        fort.append(k.pillar((x0, 26.0, 14.0), h=4.5, r=0.35, m=stone_m, bands=3, name=f"f_pil{i}"))
        fort.append(k.arch((x0, 26.0, 18.8), (x1, 26.0, 18.8), 1.4, 0.45, stone_m, name=f"f_arch{i}", pointed=1.0))
    for o in fort:
        k.tag(o, "fortress")
    # tiny crimson flag accents along the battlements
    crim_m = k.mat("flag_crimson", (0.72, 0.04, 0.04), rough=0.6)
    pole_m = k.mat("flag_pole", (0.12, 0.1, 0.08), rough=0.5, metal=0.6)
    flags = []
    for i, (fx, fy, fz) in enumerate([(-13, 26.5, 24), (-6, 26.5, 24), (0, 29.8, 32), (6, 26.5, 24), (13, 26.5, 24)]):
        flags.append(k.cyl(f"fpole{i}", 0.08, 4.2, (fx, fy, fz), pole_m, seg=8))
        flags.append(a4.drape(k, fx, fx + 2.4, fz + 4.1, 1.3, fy, crim_m, folds=3, depth=0.12, name=f"flag{i}"))
    for o in flags:
        k.tag(o, "flags")
    # low-lying misty mountain fog banks
    fog_m = k.glow_falloff("mtn_fog", (0.78, 0.82, 0.86), 0.7, 1.5)
    fogs = []
    for i in range(12):
        fx = rnd.uniform(-24, 24)
        fy = rnd.uniform(8, 36)
        fz = rnd.uniform(3.5, 11.5)
        f = k.disc(f"fog{i}", rnd.uniform(5.5, 10.5), (fx, fy, fz), fog_m, rot=(90, 0, 0), seg=24)
        f.visible_shadow = False
        fogs.append(f)
    for o in fogs:
        k.tag(o, "fog_banks")
    k.camera((-14.0, -18.0, 11.5), (0.0, 32.0, 18.0), lens=26)
    k.post(mist=(18, 110, (0.64, 0.68, 0.72), 0.58), bloom=0.25, bloom_threshold=1.3, vignette=0.28, contrast=8, saturation=0.88)
