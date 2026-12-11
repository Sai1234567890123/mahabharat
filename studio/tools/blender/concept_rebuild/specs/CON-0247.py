"""CON-0247 Hastinapura palace exterior establishing angle: low Dutch tilt up a tiered sandstone facade of niches,
pierced jali screens and deep overhanging eaves, golden-hour sun raking horizontally, a wedge of azure sky."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Tiered Palace Facade of Hastinapura in Raking Golden Light"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Ornate tiered sandstone palace wall rising out of frame", src="description / camera", tags=["facade"], min=0.06),  # wall core between deep eaves/niches/balconies; whole facade ~0.68 of frame
    dict(item="Deep overhanging eaves (chhajjas) on brackets casting shadow bands", src="description", tags=["eaves"], min=0.04),
    dict(item="Pierced jali screens", src="description", tags=["jali"], min=0.015),
    dict(item="Carved deity pavilions / niches with figures", src="description / lighting", tags=["niches"], min=0.02),
    dict(item="Multi-storey royal balconies", src="story", tags=["balconies"], min=0.01),
    dict(item="Dramatic low-angle Dutch/diagonal tilt looking up the wall", src="camera", cam=dict(z_max=3.0, pitch_min=20)),
    dict(item="Golden-hour sun raking horizontally across carvings; warm stone vs cool slate eave shadows; pale azure sky wedge", src="lighting / palette", visual=True),
]
VISUAL = {6: "partial: warm low raking light on tiered sandstone with eave shadow bands and an azure sky wedge; shadows read warm-grey not cool slate, stone is fairly flat beige"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(3)
    k.render_setup(samples=20, style="photoreal", exposure=0.2)
    k.world_sky(zenith=(0.12, 0.35, 0.8), horizon=(0.55, 0.7, 0.9), strength=1.3)
    k.sun(azimuth=-78, elevation=14, color=(1.0, 0.72, 0.42), strength=6.0, angle=1.5)
    k.ground(c1=(0.4, 0.3, 0.18), c2=(0.55, 0.42, 0.26), scale=1.0)
    sand = k.mat_noise("gold_sandstone", (0.5, 0.32, 0.14), (0.72, 0.5, 0.26), scale=1.5, rough=0.85, bump=0.6)
    terra = k.mat_noise("terracotta", (0.38, 0.17, 0.08), (0.5, 0.26, 0.12), scale=2.0, rough=0.9, bump=0.4)
    jali = a4.jali_mat("jali", (0.68, 0.47, 0.24), scale=5.0, hole=0.3)
    dark = k.mat("niche_dark", (0.05, 0.035, 0.025), 0.9)
    facade, eaves, jalis, niches, balc = [], [], [], [], []
    facade.append(k.box("core_wall", (30, 1.0, 34), (0, 1.1, 17), terra))
    W = 2.6
    for t in range(7):
        z0 = t * 4.4
        facade.append(k.box(f"plinth_band{t}", (30, 0.9, 0.5), (0, 0.15, z0 + 0.25), sand))
        facade.append(k.box(f"mould{t}", (30, 0.7, 0.25), (0, 0.05, z0 + 0.65), sand))
        for i in range(-6, 7):
            x = i * W
            facade.append(k.box(f"pil{t}_{i}", (0.55, 0.6, 3.3), (x, 0.1, z0 + 2.3), sand))
            mid = x + W / 2
            if (i + t) % 3 == 0:
                jalis.append(k.plane(f"jali{t}_{i}", W - 0.6, 2.8, (mid, 0.3, z0 + 2.3), jali, rot=(90, 0, 0)))
                jalis.append(k.box(f"jali_back{t}_{i}", (W - 0.6, 0.05, 2.8), (mid, 0.6, z0 + 2.3), dark))
            elif (i + t) % 3 == 1:
                niches.append(k.box(f"niche_back{t}_{i}", (W - 0.7, 0.05, 2.6), (mid, 0.55, z0 + 2.2), dark))
                fig = a4.figurine(k, (mid, 0.35, z0 + 1.0), 1.9, sand, rnd, name=f"deity{t}_{i}")
                niches.append(k.join(fig, f"deity{t}_{i}"))
                niches.append(k.box(f"canopy{t}_{i}", (W - 0.4, 0.8, 0.25), (mid, 0.0, z0 + 3.6), sand))
                niches.append(k.spire((mid, 0.0, z0 + 3.7), h=0.7, r=0.35, m=sand, tiers=4, name=f"canopy_sp{t}_{i}"))
            else:
                # projecting balcony (jharokha): ledge, short pillars, little domed roof
                balc.append(k.box(f"bal_floor{t}_{i}", (W - 0.5, 1.4, 0.25), (mid, -0.5, z0 + 1.2), sand))
                for sx in (-1, 1):
                    balc.append(k.cyl(f"bal_col{t}_{i}{sx}", 0.09, 1.6, (mid + sx * (W / 2 - 0.45), -1.0, z0 + 1.3), sand, seg=10))
                balc.append(k.box(f"bal_roof{t}_{i}", (W - 0.3, 1.6, 0.18), (mid, -0.55, z0 + 2.7), sand))
                balc.append(k.sphere(f"bal_dome{t}_{i}", 0.55, (mid, -0.55, z0 + 2.8), sand, seg=16, scale=(1, 1, 0.8)))
                balc.append(k.cyl(f"bal_fin{t}_{i}", 0.05, 0.45, (mid, -0.55, z0 + 3.2), sand, seg=8))
                balc.append(k.box(f"bal_back{t}_{i}", (W - 0.6, 0.05, 2.2), (mid, 0.55, z0 + 2.2), dark))
        # chhajja: deep sloping eave on brackets
        e = k.box(f"eave{t}", (30, 1.8, 0.22), (0, -0.7, z0 + 4.1), sand, rot=(-12, 0, 0))
        eaves.append(e)
        for i in range(-12, 13):
            eaves.append(k.box(f"bracket{t}_{i}", (0.18, 0.9, 0.35), (i * 1.25, -0.35, z0 + 3.75), sand, rot=(35, 0, 0)))
    facade.append(k.spire((0, 4, 30.8), h=10, r=6, m=sand, tiers=8, name="crown_spire"))
    for lst, tg in ((facade, "facade"), (eaves, "eaves"), (jalis, "jali"), (niches, "niches"), (balc, "balconies")):
        for o in lst:
            k.tag(o, tg)
    # cool skylight fill for the slate-blue eave shadows
    k.light("AREA", (4, -14, 6), color=(0.55, 0.65, 1.0), energy=1800, size=12, target=(0, 0, 10))
    k.camera((-7.5, -5.5, 1.6), (1.5, 0.0, 13.0), lens=22, roll=-16)
    k.post(bloom=0.25, bloom_threshold=1.2, vignette=0.3, contrast=12, saturation=1.1)
