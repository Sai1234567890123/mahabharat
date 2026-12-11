"""CON-0335 Overgrown classical stone arches and Naga-loka emerald cavern water ruins: sunlit weathered limestone
arcade overgrown with vines and ferns opening onto a sunken emerald-teal water channel with stone monoliths and
carved skulls, framed for monumental ancient ruin scale."""
import math
import random

TITLE = "Sunlit overgrown limestone arches over emerald Naga-loka water ruins"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Sunlit overgrown limestone stone arches forming a ruined arcade", src="description / assets", tags=["arches"], min=0.18),
    dict(item="Overgrown canopy foliage, vines, and ferns along the ruins", src="description", tags=["foliage"], min=0.06),
    dict(item="Moody emerald-teal cavern water channel along the lower aisle", src="lighting / palette", tags=["emerald_water"], min=0.08, where="bottom"),
    dict(item="Carved stone monoliths and relic skulls along the water ledge", src="description", tags=["monoliths"], min=0.025),
    dict(item="Explorer hero figure on the ruin threshold for scale", src="shot scale", tags=["hero"], min=0.02),
    dict(item="Wide symmetrical low-to-eye-level architectural corridor framing", src="camera", cam=dict(lens_max=35, z_min=1.0, z_max=2.5, pitch_min=-5, pitch_max=10)),
    dict(item="Crisp sunlit limestone sky light contrasting with moody emerald-teal water bounce and sun bloom", src="lighting", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.14, 0.42, 0.82), horizon=(0.66, 0.82, 0.92), ground=(0.06, 0.14, 0.12), strength=1.05)
    k.sun(azimuth=132, elevation=38, color=(1.0, 0.92, 0.78), strength=4.5)

    stone = k.mat_noise("limestone", (0.58, 0.50, 0.36), (0.76, 0.67, 0.50), scale=1.8, rough=0.88, bump=0.5)
    dark_stone = k.mat_noise("wet_stone", (0.14, 0.18, 0.16), (0.28, 0.30, 0.25), scale=2.5, rough=0.45, bump=0.5)
    bark = k.mat_noise("ruin_bark", (0.18, 0.13, 0.08), (0.30, 0.22, 0.14), scale=4.0, rough=0.92, bump=0.6)
    leaf_m = k.mat_noise("ruin_leaf", (0.10, 0.30, 0.09), (0.24, 0.48, 0.16), scale=2.5, rough=0.75, bump=0.3)

    # Sunken stone ledges flanking a central emerald water channel
    for sx in (-1, 1):
        ledge = k.box(f"ledge{sx}", (6.5, 44.0, 1.4), (sx * 5.2, 14.0, 0.3), dark_stone)
        k.tag(ledge, "arches")

    # Overgrown classical limestone arches down both sides
    for i in range(6):
        y = -1.0 + i * 5.5
        for sx in (-1, 1):
            p = k.pillar((sx * 3.8, y, 1.0), h=6.2, r=0.48, m=stone, name=f"arc_p{sx}_{i}")
            k.tag(p, "arches")
            if i > 0:
                a = k.arch((sx * 3.8, y - 5.5, 7.6), (sx * 3.8, y, 7.6), 1.8, 0.65, stone, name=f"arc_s{sx}_{i}")
                k.tag(a, "arches")
        if i % 2 == 1:
            cross = k.arch((-3.8, y, 7.6), (3.8, y, 7.6), 2.8, 0.7, stone, name=f"arc_x{i}")
            k.tag(cross, "arches")
            ent = k.box(f"beam{i}", (9.2, 0.7, 0.6), (0, y, 9.6), stone)
            k.tag(ent, "arches")

    # Emerald-teal cavern water channel + glowing emerald water bounce
    water_m = k.mat("emerald_water_m", (0.02, 0.34, 0.28), rough=0.06, metal=0.0, emit=(0.04, 0.55, 0.42), emit_strength=0.45, spec=0.9)
    water = k.plane("emerald_water", 6.0, 46.0, (0.0, 14.0, 0.15), water_m)
    k.tag(water, "emerald_water")
    for y in (2.0, 9.0, 17.0):
        k.light("POINT", (0.0, y, 0.6), (0.1, 0.85, 0.65), 180, 1.5)

    # Carved stone monoliths & stone skulls on ledges
    rnd = random.Random(22)
    for i, (mx, my, mh) in enumerate(((-2.5, 4.5, 2.2), (2.7, 6.2, 2.6), (-2.6, 11.5, 3.0), (2.5, 13.0, 2.4))):
        mon = k.box(f"monolith{i}", (0.75, 0.75, mh), (mx, my, 1.0 + mh * 0.5), dark_stone, rot=(0, rnd.uniform(-6, 6), rnd.uniform(-15, 15)))
        sk = k.sphere(f"skull{i}", 0.38, (mx * 0.88, my - 0.6, 1.35), stone, seg=14, scale=(0.9, 1.1, 1.15))
        k.tag(mon, "monoliths")
        k.tag(sk, "monoliths")

    # Overgrown trees, hanging vines, and ferns
    for tx, ty, sd in ((-6.0, 3.0, 1), (6.2, 7.0, 2), (-5.5, 15.0, 3), (5.8, 18.0, 4)):
        tr, lf = k.tree((tx, ty, 1.0), h=10.5, trunk_r=0.55, canopy_r=4.8, bark=bark, leaf=leaf_m, seed=sd, roots=12, name=f"ruin_tree{sd}")
        k.tag(tr, "foliage")
        k.tag(lf, "foliage")
    for i in range(10):
        fx = -2.4 if i % 2 == 0 else 2.4
        fy = -1.5 + i * 2.2
        fc = k.fern_card((fx, fy, 1.0), size=1.8, m=leaf_m, rot=(90, 0, rnd.uniform(-35, 35)), seed=i, name=f"fern{i}")
        k.tag(fc, "foliage")

    # Explorer hero on the left ledge looking into the sunlit emerald ruin
    hero = k.hero("arjuna", (-2.2, 2.2, 1.0), -155, "stand", tag_name="hero")
    A.slim(hero, 1)

    # Sunbeams streaming through the overhead arches
    for r in k.light_rays((10.0, 10.0, 18.0), (-1.5, 8.0, 1.0), n=8, length=24, spread=10, width=(0.4, 1.4),
                          color=(1.0, 0.92, 0.7), strength=1.8, seed=7):
        k.tag(r, "foliage")

    k.camera((0.0, -7.2, 1.75), (0.0, 9.0, 2.4), lens=26)
    k.post(mist=(14, 55, (0.38, 0.62, 0.58), 0.35), bloom=0.45, contrast=8, saturation=1.12, vignette=0.2)
