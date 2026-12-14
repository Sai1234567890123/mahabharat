"""CON-0373 Devotional mixed-media temple courtyard montage: emerald-saree devotee beside an overflowing basket of
pink lotuses and glowing brass diya oil lamps inside a carved temple courtyard looking toward a red-sun backlit
Gopuram tower."""
import math
import random

TITLE = "Devotional courtyard: pink lotus basket, brass diyas & red-sun backlit gopuram"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Emerald-and-crimson draped devotee standing beside the lotus pedestal", src="description / palette", tags=["devotee"], min=0.04),
    dict(item="Overflowing basket of bright pink lotuses in the foreground", src="description / palette", tags=["lotus_basket"], min=0.025),
    dict(item="Glowing brass diya oil lamps casting warm golden light", src="lighting / required_assets", tags=["diya_lamps"], min=0.008),
    dict(item="Temple Gopuram tower silhouetted against the setting sun", src="description / required_assets", tags=["gopuram"], min=0.10),
    dict(item="Glowing crimson-saffron sunset disc backlighting the Gopuram", src="lighting / palette", tags=["sunset_disc"], min=0.04, where="top"),
    dict(item="Warm sepia sandstone temple courtyard floor and colonnade", src="description", tags=["courtyard"], min=0.20),
    dict(item="Warm golden-amber diya glow against deep crimson-saffron sunset backlight and emerald saree", src="lighting", visual=True),
]
VISUAL = {6: "partial: deep crimson-saffron sun disc backlights the dark gopuram and warm diya glow lights the pink lotus basket; the devotee is a flat emerald silhouette with a slab-like crimson pallu, not a draped saree, and the halo rays read as thin graphic lines"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    A.register_poses2(k)

    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.08, 0.24), horizon=(0.88, 0.34, 0.14), ground=(0.14, 0.06, 0.04),
                strength=0.9, sun_dir=(0.0, 0.96, 0.25), sun_color=(1.0, 0.35, 0.10), sun_glow=0.85, glow_size=0.35)
    k.sun(azimuth=178, elevation=14, color=(1.0, 0.42, 0.14), strength=3.8)

    sand = k.mat_noise("court_sandstone", (0.28, 0.18, 0.12), (0.46, 0.30, 0.18), scale=2.0, rough=0.78, bump=0.4)
    dark_gop = k.mat("gop_sil", (0.06, 0.03, 0.03), rough=0.85)
    brass = k.mat("diya_brass", (0.90, 0.65, 0.16), rough=0.25, metal=0.92)

    # Sandstone courtyard floor & flanking colonnade
    court = [
        k.plane("c_floor", 60.0, 60.0, (0.0, 12.0, 0.0), sand),
        k.pillar((-3.8, 4.5, 0.0), h=5.5, r=0.42, m=sand, name="cp_l1"),
        k.pillar((3.8, 4.5, 0.0), h=5.5, r=0.42, m=sand, name="cp_r1"),
        k.pillar((-4.2, 9.5, 0.0), h=5.5, r=0.42, m=sand, name="cp_l2"),
        k.pillar((4.2, 9.5, 0.0), h=5.5, r=0.42, m=sand, name="cp_r2"),
    ]
    for o in court:
        k.tag(o, "courtyard")

    # Backlit temple Gopuram tower + glowing crimson-saffron setting sun disc behind it
    gop = k.spire((0.2, 18.5, 0.0), h=13.5, r=3.4, m=dark_gop, tiers=8, name="gopuram_tower")
    k.tag(gop, "gopuram")
    sun_disc = k.disc("sunset_disc", 5.5, (0.2, 26.0, 7.2), k.emission("red_sun", (1.0, 0.28, 0.08), 8.0), rot=(90, 0, 0), seg=64)
    sun_halo = k.halo((0.2, 25.8, 7.2), 7.5, (1.0, 0.45, 0.12), 8.0, face_to=(0.2, -3.6, 1.4), rings=1, rays=12, name="sun_h")
    k.tag(sun_disc, "sunset_disc")
    k.tag(sun_halo, "sunset_disc")

    # Devotee in emerald green & deep crimson saree-like drapes
    emerald_m = k.mat("emerald_saree", (0.04, 0.42, 0.18), rough=0.58)
    crimson_m = k.mat("crimson_silk", (0.68, 0.06, 0.08), rough=0.55)
    dev = k.hero("krishna", (-1.05, 1.0, 0.0), -35, "cupped_water", tag_name="devotee", silhouette=emerald_m)
    A.slim(dev, 1)
    k.tag(A.drape(k, "saree_pallu", 0.75, 1.25, (-1.05, 1.1, 0.45), -35, crimson_m, folds=5, depth=0.06), "devotee")

    # Overflowing pink lotus basket on foreground carved stone pedestal
    ped = k.box("lotus_ped", (1.3, 1.0, 0.65), (0.65, 1.2, 0.325), sand)
    basket = k.cyl("lotus_basket_w", 0.55, 0.35, (0.65, 1.2, 0.65), k.mat("wicker", (0.45, 0.28, 0.14), 0.85), seg=18, r2=0.68)
    lotus_p = k.mat("lotus_pink_b", (0.94, 0.30, 0.54), rough=0.45)
    lotus_in = k.mat("lotus_light", (0.98, 0.62, 0.74), rough=0.42)
    b_parts = [ped, basket]
    rnd = random.Random(73)
    for li in range(14):
        lx = 0.65 + rnd.uniform(-0.42, 0.42)
        ly = 1.2 + rnd.uniform(-0.36, 0.36)
        lz = 1.02 + rnd.uniform(0.0, 0.22)
        b_parts.append(k.sphere(f"b_lotus{li}", 0.14, (lx, ly, lz), lotus_p if li % 2 == 0 else lotus_in, seg=10, scale=(1.2, 1.2, 0.75)))
    for o in b_parts:
        k.tag(o, "lotus_basket")

    # Brass diya oil lamps
    fl_em = k.emission("diya_flame", (1.0, 0.58, 0.10), 14.0)
    for di, (dx, dy, dz) in enumerate(((1.55, 0.9, 0.0), (-0.15, 1.1, 0.65), (1.3, 1.4, 0.65))):
        stand = k.cyl(f"diya_st{di}", 0.15, 0.25, (dx, dy, dz), brass, seg=14, r2=0.22)
        fl = k.sphere(f"diya_fl{di}", 0.06, (dx, dy, dz + 0.32), fl_em, seg=8, scale=(0.8, 0.8, 1.6))
        k.tag(stand, "diya_lamps")
        k.tag(fl, "diya_lamps")
        k.light("POINT", (dx, dy, dz + 0.38), (1.0, 0.55, 0.12), 260, 0.3)

    k.camera((0.2, -3.6, 1.4), (0.0, 12.0, 3.2), lens=30)
    k.post(mist=(14, 52, (0.58, 0.22, 0.14), 0.30), kuwahara=4, bloom=0.55, contrast=10, saturation=1.18, vignette=0.25)
