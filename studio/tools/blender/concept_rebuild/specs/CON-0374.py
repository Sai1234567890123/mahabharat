"""CON-0374 Nocturnal war-camp Astra invocation (moonlit coastline look): saffron-dhoti warrior drawing a great bow
on a wet rocky shoreline under cool silver-blue moonlight, loosing a blazing golden divine arrow over crashing
ocean waves while a torch-lit army gathers along the coast behind."""
import math
import random

TITLE = "Moonlit coastal Astra invocation: saffron bowman, golden arrow & torch-lit army"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Saffron-dhoti warrior drawing a bow toward the moonlit sea", src="description / palette", tags=["bowman"], min=0.04, where="left"),
    dict(item="Blazing golden divine arrow and luminous energy trail streaking over waves", src="vfx / description", tags=["golden_arrow"], min=0.015),
    dict(item="Torch-lit warrior army silhouettes along the rocky shoreline", src="lighting / description", tags=["torch_army"], min=0.05),
    dict(item="Wet dark rocky shoreline outcrop in the foreground", src="required_assets / description", tags=["rocky_shore"], min=0.14, where="bottom"),
    dict(item="Moonlit midnight-blue ocean waves and white seafoam", src="lighting / palette", tags=["moonlit_sea"], min=0.14),
    dict(item="Low-angle coastal hero framing looking across the waves", src="camera", cam=dict(lens_max=34, z_max=2.0, pitch_min=0)),
    dict(item="Dual-temperature night lighting: cool silver-blue moonlight on sea vs warm orange torchlight", src="lighting", visual=True),
]
VISUAL = {6: "partial: cool navy moonlit sea and blue key on the bowman against warm orange torches on the army reads as dual-temperature night; the golden bow floats in front of the hero rather than in his hands, and the foam reads as flat white pebbles"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="photoreal", exposure=-0.05)
    k.world_sky(zenith=(0.015, 0.03, 0.08), horizon=(0.06, 0.14, 0.28), ground=(0.01, 0.02, 0.04),
                strength=0.75, stars=0.8)
    k.sun(azimuth=135, elevation=28, color=(0.55, 0.78, 1.0), strength=2.8)

    # Full moon disc in upper-right night sky
    moon = k.disc("full_moon", 2.8, (14.0, 62.0, 20.0), k.emission("moon_m", (0.88, 0.94, 1.0), 6.0), rot=(90, 0, 0), seg=48)
    k.tag(moon, "moonlit_sea")

    # Midnight-blue ocean waves & white seafoam
    sea_m = k.mat_noise("night_sea", (0.015, 0.045, 0.12), (0.04, 0.12, 0.28), scale=0.6, rough=0.12, bump=0.55)
    sea = k.plane("moonlit_sea", 240.0, 240.0, (25.0, 40.0, 0.0), sea_m)
    foam = A.blobs(k, "sea_foam", (5.0, 12.0, 0.05), (3.0, 9.0, 0.05), 16, (0.35, 0.85), k.mat("foam_w", (0.86, 0.92, 0.98), 0.7), seed=74, squash=(1.8, 2.2, 0.12))
    k.tag(sea, "moonlit_sea")
    k.tag(foam, "moonlit_sea")

    # Wet rocky shoreline outcrop
    wet_rock = k.mat_noise("wet_coast", (0.04, 0.045, 0.06), (0.10, 0.11, 0.13), scale=1.5, rough=0.28, bump=0.55)
    shore = k.box("rocky_shore", (12.0, 32.0, 1.6), (-5.2, 7.0, 0.4), wet_rock, rot=(0, 8, -10))
    for ri, (rx, ry, rr) in enumerate(((-7.0, 1.0, 0.55), (-5.6, 4.5, 0.8), (-6.0, 8.5, 1.3), (-6.2, 13.0, 1.4))):
        k.tag(k.sphere(f"crock{ri}", rr, (rx, ry, 0.7), wet_rock, seg=12, scale=(1.3, 1.1, 0.65)), "rocky_shore")
    k.tag(shore, "rocky_shore")

    # Saffron-dhoti bowman drawing a great bow toward the sea
    saffron = k.mat("saffron_cloth", (0.98, 0.48, 0.06), rough=0.58)
    ar = k.hero("arjuna", (-1.15, 0.2, 0.88), -68, "bow_full_draw", tag_name="bowman")
    A.slim(ar, 1)
    k.tag(A.drape(k, "saffron_dhoti", 0.85, 1.0, (-1.15, 0.25, 0.90), -68, saffron, folds=5, depth=0.06), "bowman")
    bow = k.bow((-0.45, 0.45, 2.2), h=1.75, m=k.mat("bow_gold", (0.90, 0.68, 0.20), 0.3, metal=0.9),
                rot=(0, 0, -68), string_m=k.emission("bstr", (1.0, 0.82, 0.35), 4.0), draw=0.45)
    k.tag(bow, "bowman")

    # Blazing golden divine arrow & energy trail streaking out over the waves
    gold_em = k.emission("astra_arrow", (1.0, 0.78, 0.22), 16.0)
    arr = k.arrow((-0.3, 0.5, 2.25), (3.8, 3.2, 2.85), r=0.032, m=gold_em, head_m=gold_em, name="divine_arrow")
    trail = k.ribbon("arrow_trail", [(-0.4, 0.45, 2.23), (3.6, 3.1, 2.82), (9.5, 6.8, 3.6), (16.0, 10.5, 4.4)], [0.16, 0.55, 1.0, 1.4],
                     k.glow_falloff("arr_glow", (1.0, 0.72, 0.18), 2.5, 1.5), up=(0, 0, 1))
    trail.visible_shadow = False
    motes = k.motes((4.5, 3.6, 2.8), (4.0, 2.5, 1.0), 140, (0.03, 0.08), (1.0, 0.80, 0.25), 12.0, seed=7, name="arr_sparks")
    for o in (arr, trail, motes):
        k.tag(o, "golden_arrow")

    # Torch-lit army silhouettes along the rocky coast behind
    torch_fl = k.emission("torch_fire", (1.0, 0.45, 0.06), 14.0)
    for ai, (ax, ay) in enumerate(((-2.1, 3.0), (-3.3, 3.4), (-2.8, 4.5), (-3.7, 6.0), (-2.6, 7.6), (-4.2, 9.0), (-3.2, 10.8), (-4.6, 12.6), (-3.6, 14.4))):
        sol = k.kit("krk_pandava_archer", (ax, ay, 0.8), -50, scale=1.1)
        pole = k.cyl(f"t_pole{ai}", 0.03, 2.2, (ax + 0.35, ay - 0.2, 0.8), wet_rock, seg=8)
        fl = k.sphere(f"t_fl{ai}", 0.14, (ax + 0.35, ay - 0.2, 3.05), torch_fl, seg=10, scale=(0.8, 0.8, 1.5))
        for o in (sol, pole, fl):
            k.tag(o, "torch_army")
        if ai in (0, 3, 5, 7):
            k.light("POINT", (ax + 0.35, ay - 0.2, 3.1), (1.0, 0.46, 0.08), 550, 0.4)

    k.light("POINT", (0.2, 0.8, 2.3), (1.0, 0.76, 0.24), 850, 0.5)
    k.camera((-1.0, -3.6, 1.3), (1.5, 12.0, 2.8), lens=28)
    k.post(mist=(16, 68, (0.04, 0.10, 0.22), 0.35), bloom=0.65, bloom_threshold=0.9, contrast=10, saturation=1.15, vignette=0.25)
