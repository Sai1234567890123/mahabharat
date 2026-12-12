"""CON-0352 Samudra Manthan: churning dark cosmic ocean around Mount Mandara erupting with electric-blue Halahala
poison, swirling down toward a serene blue-skinned Shiva standing on the rocky shore beneath golden rim-lit storm
clouds and cold cyan moonlight."""
import math
import random

TITLE = "Samudra Manthan: Mount Mandara Halahala eruption absorbed by Shiva"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Blue-skinned Shiva hero standing calmly on the foreground rocky shore", src="description / palette", tags=["shiva"], min=0.04),
    dict(item="Towering Mount Mandara ocean peak erupting in the distance", src="description / assets", tags=["mandara"], min=0.08),
    dict(item="Dark churning ocean waves surrounding Mount Mandara", src="description / lighting", tags=["ocean"], min=0.16, where="bottom"),
    dict(item="Dark rocky foreground shore ledge", src="description", tags=["shore"], min=0.06, where="bottom"),
    dict(item="Electric-blue Halahala summit eruption and swirling poison stream toward Shiva", src="vfx / palette", tags=["halahala"], min=0.03),
    dict(item="Golden rim-lit storm clouds over the dark ocean horizon", src="lighting / vfx", tags=["storm_clouds"], min=0.08, where="top"),
    dict(item="Moody dark seascape with golden storm-cloud rim, cold cyan moonlight, and electric-blue Halahala glow", src="lighting", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="photoreal", exposure=-0.05)
    k.world_sky(zenith=(0.015, 0.025, 0.05), horizon=(0.12, 0.14, 0.18), ground=(0.01, 0.015, 0.02),
                strength=0.7, sun_dir=(0.4, 0.9, 0.25), sun_color=(1.0, 0.68, 0.26), sun_glow=0.5, glow_size=0.3)
    k.sun(azimuth=155, elevation=18, color=(1.0, 0.72, 0.34), strength=3.2)

    # Dark churning ocean waves
    sea_m = k.mat_noise("churning_sea", (0.015, 0.035, 0.055), (0.04, 0.12, 0.18), scale=0.6, rough=0.18, bump=0.65)
    sea = k.plane("cosmic_ocean", 260.0, 260.0, (0.0, 45.0, 0.0), sea_m)
    k.tag(sea, "ocean")

    # Dark rocky foreground shore ledge
    shore_m = k.mat_noise("shore_rock", (0.04, 0.04, 0.05), (0.11, 0.11, 0.13), scale=1.5, rough=0.82, bump=0.55)
    shore = k.box("shore_ledge", (10.0, 7.0, 1.4), (-1.2, 0.5, 0.45), shore_m, rot=(0, 4, -8))
    k.tag(shore, "shore")

    # Distant Mount Mandara peak rising out of the ocean
    mandara = k.mountains((4.5, 42.0, -1.0), width=22.0, height=19.0, depth=8.0, m=shore_m, seed=52, peaks=5, name="mandara")
    k.tag(mandara, "mandara")

    # Serene blue/ash-lavender Shiva standing on the shore facing Mount Mandara
    shiva_m = k.mat("shiva_blue", (0.34, 0.52, 0.76), rough=0.52)
    shiva = k.hero("krishna", (-1.1, 1.6, 1.15), -155, "arms_raised", tag_name="shiva", silhouette=shiva_m)
    A.slim(shiva, 1)
    # Trident & crescent moon crown
    trid = k.cyl("trishul", 0.025, 2.3, (-1.65, 1.5, 1.15), k.mat("tr_steel", (0.65, 0.72, 0.8), 0.25, metal=0.9), seg=10)
    cres = k.torus("shiva_moon", 0.14, 0.02, (-1.1, 1.6, 3.0), k.emission("moon_em", (0.85, 0.96, 1.0), 6.0), rot=(90, 0, 0), seg=24, minor=6)
    k.tag(trid, "shiva")
    k.tag(cres, "shiva")

    # Electric-blue Halahala summit eruption + swirling poison ribbon stream into Shiva
    hala_em = k.emission("halahala_blue", (0.12, 0.62, 1.0), 14.0)
    hala_soft = k.glow_falloff("hala_soft", (0.15, 0.72, 1.0), 8.0, 1.5)
    erupt = k.halo((4.5, 41.0, 18.2), 4.2, (0.18, 0.72, 1.0), 14.0, face_to=(-1.4, -7.2, 1.55), rings=2, rays=12, name="hala_burst")
    k.tag(erupt, "halahala")
    pts = []
    for i in range(18):
        t = i / 17.0
        px = 4.5 * (1 - t) + (-1.0) * t + math.sin(t * 9.0) * (1.8 * (1 - t) + 0.2)
        py = 40.0 * (1 - t) + 1.8 * t
        pz = 17.5 * (1 - t) + 2.5 * t + math.cos(t * 7.0) * 1.2 * (1 - t)
        pts.append((px, py, pz))
    stream = k.ribbon("hala_stream", pts, [1.4 * (1 - i / 20.0) + 0.18 for i in range(18)], hala_soft, up=(0, 0, 1))
    stream.visible_shadow = False
    core_bolt = A.bolt(k, (4.5, 40.5, 17.8), (-0.8, 2.2, 2.6), 12, 0.9, hala_em, 7, "hala_arc", w=0.18)
    k.tag(stream, "halahala")
    k.tag(core_bolt, "halahala")
    k.tag(k.motes((1.5, 18.0, 7.0), (5.0, 16.0, 5.0), 80, (0.04, 0.12), (0.25, 0.82, 1.0), 10.0, seed=5, name="hala_motes"), "halahala")

    # Golden rim-lit storm clouds overhead
    cld_dark = k.mat("storm_cld", (0.06, 0.06, 0.08), 0.95)
    cld_rim = k.mat("storm_rim", (0.35, 0.24, 0.14), 0.92)
    k.tag(A.blobs(k, "storm_c_l", (-14.0, 40.0, 22.0), (10.0, 6.0, 4.0), 10, (4.0, 7.5), cld_dark, seed=1), "storm_clouds")
    k.tag(A.blobs(k, "storm_c_r", (14.0, 40.0, 21.0), (10.0, 6.0, 4.0), 10, (4.0, 7.5), cld_rim, seed=2), "storm_clouds")

    k.light("POINT", (4.5, 38.0, 18.0), (0.2, 0.65, 1.0), 14000, 3.0)
    k.light("AREA", (-4.0, -3.0, 5.0), (0.35, 0.72, 1.0), 650, 4.0, target=(-1.1, 1.6, 2.0))

    k.camera((-1.4, -7.2, 1.55), (0.4, 24.0, 5.2), lens=26)
    k.post(mist=(18, 75, (0.06, 0.10, 0.16), 0.42), bloom=0.65, contrast=10, saturation=1.15, vignette=0.28)
