"""REF-0378 Draupadi Swayamvaram arena and Surya-tejas bloom (9:16 vertical broadcast drama): saffron-and-gold
robed Karna stepping beside the blue Matsya Yantra reflection pool inside a sandstone-and-gold royal courtyard as
blinding solar-orange flares wash across the arena."""
import math

TITLE = "Swayamvara arena: Karna at the Matsya Yantra pool in blazing solar bloom"
TARGET_CELL = (7, 3)
CHECKLIST = [
    dict(item="Saffron-and-gold robed Karna standing by the Swayamvar pool", src="middle_beats / palette", tags=["karna"], min=0.05, where="center"),
    dict(item="Sapphire-blue circular Swayamvar water pool and golden Matsya Yantra center", src="start_beats / blender_tasks", tags=["matsya_pool"], min=0.10, where="bottom"),
    dict(item="Ornate sandstone and gold royal Swayamvar courtyard colonnade", src="blender_tasks / palette", tags=["arena_arches"], min=0.16),
    dict(item="Blinding golden-orange solar orb and Surya-tejas bloom washing over the frame", src="end_beats / vfx_elements", tags=["solar_bloom"], min=0.08, where="top"),
    dict(item="High-angle to eye-level Swayamvar arena framing", src="camera_angle", cam=dict(lens_max=34, z_min=1.0, z_max=2.4, pitch_min=-4, pitch_max=10)),
    dict(item="Intense warm golden-orange solar glow washing over saffron robes and sapphire pool", src="lighting / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="photoreal", exposure=0.05)
    k.world_sky(zenith=(0.24, 0.34, 0.56), horizon=(0.98, 0.68, 0.24), ground=(0.22, 0.16, 0.10),
                strength=1.0, sun_dir=(0.0, 0.94, 0.32), sun_color=(1.0, 0.72, 0.20), sun_glow=0.85, glow_size=0.35)
    k.sun(azimuth=175, elevation=20, color=(1.0, 0.72, 0.22), strength=4.8)

    sand = k.mat_noise("sway_sand", (0.58, 0.44, 0.28), (0.76, 0.60, 0.38), scale=1.8, rough=0.72)
    gold = k.mat("sway_gold", (0.94, 0.70, 0.18), rough=0.22, metal=0.92)
    saffron = k.mat("sway_saffron", (0.98, 0.46, 0.06), rough=0.55)
    pool_blue = k.mat("matsya_blue", (0.04, 0.28, 0.68), rough=0.05, spec=0.94)

    # Courtyard floor & sapphire-blue Swayamvar water pool + golden Matsya Yantra ring
    fl = k.plane("sway_floor", 60.0, 60.0, (0.0, 10.0, 0.0), sand)
    k.tag(fl, "arena_arches")
    pool_rim = k.torus("pool_rim", 2.4, 0.22, (0.0, 0.6, 0.15), gold, seg=48, minor=10)
    pool_water = k.disc("matsya_pool", 2.3, (0.0, 0.6, 0.12), pool_blue, seg=48)
    yantra_hub = k.torus("matsya_yantra", 0.55, 0.06, (0.0, 0.6, 0.18), gold, seg=32, minor=8)
    for o in (pool_rim, pool_water, yantra_hub):
        k.tag(o, "matsya_pool")

    # Ornate sandstone & gold royal Swayamvar colonnade
    dais = k.box("karna_dais", (3.2, 2.2, 0.45), (0.0, 3.6, 0.225), sand)
    k.tag(dais, "arena_arches")
    for sx in (-1, 1):
        for y in (5.0, 8.5):
            p = k.pillar((sx * 2.2, y, 0.0), h=5.5, r=0.36, m=sand, name=f"swp_{sx}_{y}")
            k.tag(p, "arena_arches")
        if True:
            a = k.arch((sx * 2.2, 5.0, 5.8), (sx * 2.2, 8.5, 5.8), 1.4, 0.45, gold, name=f"swa_{sx}")
            k.tag(a, "arena_arches")
    cross = k.arch((-2.2, 8.5, 5.8), (2.2, 8.5, 5.8), 1.8, 0.5, gold, name="sw_cross", pointed=0.8)
    k.tag(cross, "arena_arches")

    # Saffron-and-gold robed Karna standing on dais holding bow
    ka = k.hero("karna", (0.0, 3.2, 0.45), 0, "bow_full_draw", tag_name="karna", silhouette=gold)
    A.slim(ka, 1)
    k.tag(A.drape(k, "sw_dhoti", 0.85, 0.95, (0.0, 3.28, 0.50), 0, saffron, folds=5, depth=0.06), "karna")

    # Blinding solar-orange Surya-tejas bloom behind Karna
    sol = k.halo((0.0, 11.0, 5.2), 3.4, (1.0, 0.78, 0.22), 16.0, face_to=(0.0, -6.2, 1.6), rings=2, rays=14, name="surya_bloom")
    sol_c = k.disc("sol_core", 1.5, (0.0, 11.5, 5.2), k.emission("sol_w", (1.0, 0.92, 0.56), 14.0), rot=(90, 0, 0), seg=48)
    sol_c.visible_shadow = False
    k.tag(sol, "solar_bloom")
    k.tag(sol_c, "solar_bloom")

    k.light("AREA", (0.0, 8.0, 5.5), (1.0, 0.72, 0.22), 4500, 4.0, target=(0.0, 2.5, 1.5))
    k.camera((0.0, -6.2, 1.6), (0.0, 4.0, 2.0), lens=28)
    k.post(mist=(12, 48, (0.94, 0.64, 0.24), 0.35), bloom=0.78, bloom_threshold=0.85, contrast=8, saturation=1.18, vignette=0.18)
