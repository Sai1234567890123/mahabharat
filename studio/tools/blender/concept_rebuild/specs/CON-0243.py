"""CON-0243 Maximalist living heritage: Krishna in a Hastinapura sabha corridor whose every surface is painted:
Ajanta-style fresco walls, figural friezes, banded pillars, patterned drapes, gulal powder in warm daylight."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Maximalist Painted Sabha: Murals, Drapes and Jewelled Krishna"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Painted palace wall covered in Ajanta-style fresco panels and figural friezes", src="description / story", tags=["murals"], min=0.25),
    dict(item="Patterned drapes and swags hanging between the pillars", src="story (patterned drapes)", tags=["drapes"], min=0.04),
    dict(item="Polychrome painted pillars of the palace (hastinapur_palace_kit)", src="assets / style", tags=["pillars"], min=0.03),
    dict(item="Krishna with layered jewelry in the bustling sabha", src="story / hero focus", tags=["krishna"], min=0.02),
    dict(item="Crimson gulal powder and warm floating sparks in the air", src="style vfx", tags=["gulal"], min=0.002),
    dict(item="Eye-level wide cultural frame", src="camera / style camera_angle", cam=dict(z_min=1.2, z_max=2.2)),
    dict(item="Natural warm daylight with fresco ambient bounce across richly pigmented surfaces", src="lighting", visual=True),
    dict(item="Ochre, terracotta vermilion, malachite, umber, maroon, turmeric gold, peacock cyan palette", src="palette", visual=True),
]
VISUAL = {6: "pass: warm side daylight and bounce, every surface pigmented and evenly lit; no hard sun pools, lamps add small warm accents",
          7: "partial: ochre, vermilion, malachite, maroon, gold, peacock all present but saturated and toy-bright; wall pigment patches read more like mosaic/stained glass than soft weathered fresco"}

OCHRE = (0.62, 0.38, 0.08)
VERM = (0.62, 0.08, 0.03)
MALA = (0.05, 0.32, 0.2)
UMBER = (0.2, 0.11, 0.05)
LIME = (0.5, 0.47, 0.42)
CREAM = (0.78, 0.68, 0.5)
MAROON = (0.22, 0.02, 0.025)
GOLD = (0.85, 0.55, 0.12)
PEACOCK = (0.02, 0.35, 0.42)


def build(k):
    import _agent4 as a4
    rnd = random.Random(5)
    k.render_setup(samples=20, style="3d", exposure=0.15)
    k.world_sky(zenith=(0.35, 0.45, 0.6), horizon=(0.9, 0.75, 0.55), strength=0.8)
    k.sun(azimuth=-65, elevation=32, color=(1.0, 0.82, 0.58), strength=4.0, angle=3)
    # floor: inlaid stone in umber, cream and maroon
    floor = k.plane("floor", 40, 30, (0, 2, 0), a4.palette_mat("floor_inlay", [UMBER, CREAM, MAROON, LIME, OCHRE], scale=0.9,
                                                                kind="voronoi", rough=0.3, bump=0.05, grime=0.3))
    k.tag(floor, "floor")
    # back wall: dense fresco mosaic panels framed by gold and maroon bands, with painted relief friezes
    wall_m = a4.palette_mat("mural", [OCHRE, VERM, MALA, UMBER, LIME, CREAM, MAROON, OCHRE], scale=2.2, rough=0.8, bump=0.15)
    murals = [k.box("wall", (18, 0.5, 9), (0, 6.25, 4.5), wall_m)]
    band_m = k.mat("gold_band", GOLD, rough=0.35, metal=0.7)
    maroon_m = k.mat("maroon_band", MAROON, rough=0.6)
    for z in (0.35, 2.9, 5.4, 7.9):
        murals.append(k.box(f"band{z}", (18, 0.2, 0.22), (0, 5.95, z), band_m))
        murals.append(k.box(f"mband{z}", (18, 0.18, 0.12), (0, 5.93, z + 0.2), maroon_m))
    for x in (-7.5, -4.75, -1.6, 1.6, 4.75, 7.5):
        murals.append(k.box(f"vband{x}", (0.18, 0.2, 7.6), (x, 5.95, 4.2), band_m))
    # painted figural friezes (dancers, deities) in the panels, each figure its own pigment
    for row, (z0, s) in enumerate(((0.75, 1.3), (3.2, 1.3), (5.75, 1.3))):
        x = -8.4 + row * 0.3
        i = 0
        while x < 8.4:
            c = rnd.choice([VERM, MALA, OCHRE, PEACOCK, CREAM, GOLD, UMBER])
            fm = k.mat_noise(f"fig{row}_{i}", tuple(v * 0.45 for v in c), tuple(v * 0.85 for v in c), scale=8, rough=0.75, bump=0.2)
            P = a4.figurine(k, (x, 5.9, z0), s, fm, rnd, name=f"fig{row}_{i}")
            murals.append(k.join(P, f"fig{row}_{i}"))
            x += rnd.uniform(1.0, 1.6)
            i += 1
    for o in murals:
        k.tag(o, "murals")
    # pillars, banded vermilion / malachite / gold
    pil_m = a4.palette_mat("pillar_paint", [VERM, GOLD, MALA, MAROON, PEACOCK], scale=0.6, kind="stripes", direction="Z", rough=0.5, bump=0.1, grime=0.2)
    pil = []
    for x in (-6.2, -2.4, 2.4, 6.2):
        pil.append(k.pillar((x, 3.2, 0), h=6.0, r=0.32, m=pil_m, bands=6, name=f"pillar{x}"))
    pil.append(k.box("lintel", (16, 0.7, 0.6), (0, 3.2, 7.3), pil_m))
    for o in pil:
        k.tag(o, "pillars")
    # patterned drapes: swags between pillars and side curtains tied at each pillar
    dr1 = a4.palette_mat("drape_a", [MAROON, GOLD, VERM, PEACOCK, GOLD], scale=7.0, kind="checker", rough=0.75, bump=0.05, grime=0.15)
    dr2 = a4.palette_mat("drape_b", [VERM, GOLD, MALA, CREAM, MAROON], scale=0.45, kind="stripes", direction="Z", rough=0.75, bump=0.05, grime=0.15)
    dr = []
    for i, (x0, x1) in enumerate(((-6.0, -2.6), (-2.2, 2.2), (2.6, 6.0))):
        dr.append(a4.drape(k, x0, x1, 6.95, 1.0, 2.75, dr1, folds=7, depth=0.08, sag=0.55, name=f"swag{i}"))
    for i, x in enumerate((-6.2, -2.4, 2.4, 6.2)):
        for sd in (-1, 1):
            if (x < 0 and x == -6.2 and sd < 0) or (x == 6.2 and sd > 0):
                w = 1.1
            else:
                w = 0.55
            xa, xb = (x + sd * 0.35, x + sd * (0.35 + w))
            dr.append(a4.drape(k, min(xa, xb), max(xa, xb), 6.9, 6.0, 2.7, dr2, folds=4, depth=0.07, name=f"curtain{i}{sd}"))
    for o in dr:
        k.tag(o, "drapes")
    # brass lamps on the floor line and hanging bells for clutter
    brass = k.mat("brass", (0.8, 0.5, 0.15), rough=0.3, metal=0.9)
    for x in (-4.3, 4.3):
        k.tag(k.join([k.cyl(f"lampst{x}", 0.06, 1.3, (x, 2.4, 0), brass, r2=0.03),
                      k.cyl(f"lampb{x}", 0.25, 0.1, (x, 2.4, 1.3), brass, r2=0.3),
                      k.sphere(f"flame{x}", 0.06, (x, 2.4, 1.48), k.emission(f"fl{x}", (1, 0.6, 0.2), 30), scale=(0.7, 0.7, 1.4))],
                     f"lamp{x}"), "pillars")
        k.light("POINT", (x, 2.4, 1.6), color=(1, 0.6, 0.3), energy=40, size=0.1)
    # Krishna centre, jewelled, facing camera
    kr = k.hero("krishna", (0, 0.6, 0), 0, "mudra")
    # gulal and sparks
    k.tag(k.motes((0.8, 0.6, 2.2), (2.8, 1.2, 1.4), n=600, r=(0.006, 0.02), color=(1.0, 0.12, 0.25), strength=2.5, seed=3,
                  name="gulal_pink"), "gulal")
    k.tag(k.motes((-1.5, 1.0, 2.0), (3.0, 1.5, 1.8), n=120, r=(0.008, 0.02), color=(1.0, 0.65, 0.25), strength=12, seed=9,
                  name="gulal_sparks"), "gulal")
    # warm bounce fill from the floor / fresco walls
    k.light("AREA", (0, -3.5, 3.0), color=(1.0, 0.78, 0.55), energy=400, size=6, target=(0, 2, 2))
    k.light("AREA", (5.5, 1.5, 4.5), color=(1.0, 0.7, 0.45), energy=300, size=3, target=(0, 6, 3.5))
    k.camera((0.5, -4.4, 1.45), (0, 3.0, 1.78), lens=28, dof_target=(0, 0.6, 1.5), fstop=8.0)
    k.post(mist=(10, 30, (0.95, 0.75, 0.5), 0.15), bloom=0.4, bloom_threshold=1.2, vignette=0.25, saturation=1.15, contrast=8,
           tint=(1.0, 0.9, 0.75, 0.08))
