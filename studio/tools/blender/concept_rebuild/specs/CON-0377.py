"""CON-0377 Bhima/Hanuman sunset battlefield entrance: crimson-dhoti & gold-armored hero crouched at the epicenter
of a huge circular golden dust shockwave ring as a comet-like golden gada streaks down from the fiery sky in front
of a colossal blazing orange sunset orb and silhouetted armies."""
import math
import random

TITLE = "Sunset battlefield entrance: falling golden gada & circular dust shockwave"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Gold-armored crimson-dhoti hero crouched at the shockwave center", src="description / palette", tags=["hero"], min=0.04, where="center"),
    dict(item="Blazing golden gada mace streaking down like a comet from the sky", src="description / vfx", tags=["falling_gada"], min=0.02),
    dict(item="Expanding circular golden dust shockwave ring flattening the field", src="vfx / description", tags=["dust_shockwave"], min=0.10, where="bottom"),
    dict(item="Silhouetted Kurukshetra armies and war banners along the horizon", src="description", tags=["army_silhouettes"], min=0.05),
    dict(item="Colossal blazing orange sunset orb behind the silhouettes", src="lighting / palette", tags=["sunset_orb"], min=0.08, where="top"),
    dict(item="Low-angle heroic upward sunset framing", src="camera", cam=dict(lens_max=30, z_max=1.8, pitch_min=1)),
    dict(item="Scorching sunset orange backlighting creating intense golden rim light and dusty amber haze", src="lighting", visual=True),
]
VISUAL = {6: "partial: a huge orange sun backlights dark army and banner silhouettes and a gold hero crouches in a golden shockwave ring; the frame is washed to pale amber with little rim contrast, the comet gada blooms to a pale white shape, and the crimson cloth is a flat slab behind the hero"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.24, 0.08, 0.03), horizon=(0.98, 0.42, 0.08), ground=(0.14, 0.07, 0.03),
                strength=1.0, sun_dir=(0.0, 0.98, 0.18), sun_color=(1.0, 0.52, 0.12), sun_glow=0.9, glow_size=0.4)
    k.sun(azimuth=180, elevation=12, color=(1.0, 0.56, 0.14), strength=5.0)

    k.ground(240, c1=(0.14, 0.08, 0.04), c2=(0.28, 0.16, 0.08), scale=1.2)

    # Colossal blazing orange sunset orb on horizon
    sun_orb = k.disc("sunset_orb", 13.0, (0.0, 68.0, 19.0), k.emission("sun_orange", (1.0, 0.48, 0.08), 6.0), rot=(90, 0, 0), seg=64)
    k.tag(sun_orb, "sunset_orb")

    # Silhouetted armies & war banners on the sunset horizon
    umber_sil = k.silhouette_mat("umber_army", (0.04, 0.02, 0.015))
    for s in k.soldier_line(-14.0, -3.5, 18.0, 6, kind="krk_kaurava_soldier", m=umber_sil, seed=1, tag_name="army_silhouettes"):
        pass
    for s in k.soldier_line(3.5, 14.0, 18.0, 6, kind="krk_pandava_archer", m=umber_sil, seed=2, tag_name="army_silhouettes"):
        pass
    for bx in (-11.0, -6.5, 6.5, 11.0):
        ban = k.kit("krk_ape_banner", (bx, 20.0, 0.0), 0, scale=1.2, m=umber_sil)
        k.tag(ban, "army_silhouettes")

    # Crimson-dhoti & burnished gold hero crouched at landing center
    gold_armor = k.mat("bhima_gold", (0.90, 0.64, 0.16), rough=0.25, metal=0.92)
    crimson = k.mat("bhima_crimson", (0.64, 0.05, 0.05), rough=0.62)
    hero = k.hero("karna", (0.0, 2.2, 0.0), 0, "kneel", tag_name="hero", silhouette=gold_armor)
    A.slim(hero, 1)
    k.tag(A.drape(k, "crimson_uttariya", 0.95, 1.15, (0.0, 2.35, 0.15), 0, crimson, folds=5, depth=0.07), "hero")

    # Blazing golden gada streaking down from the fiery sky above the hero
    gada_em = k.mat("sky_gada", (1.0, 0.72, 0.18), rough=0.22, metal=0.9, emit=(1.0, 0.68, 0.16), emit_strength=1.2)
    gada = k.kit("krk_gada", (0.75, 2.6, 2.1), 0, scale=1.9, m=gada_em)
    gada.rotation_euler = (math.radians(165), math.radians(18), 0)
    streak = k.ribbon("gada_comet", [(0.75, 2.6, 2.3), (1.3, 3.2, 5.5), (1.9, 4.0, 10.0)], [0.24, 0.55, 0.95],
                      k.glow_falloff("comet_g", (1.0, 0.72, 0.20), 2.0, 1.4), up=(0, 1, 0))
    streak.visible_shadow = False
    k.tag(gada, "falling_gada")
    k.tag(streak, "falling_gada")

    # Huge expanding circular golden dust shockwave ring flattening the field
    dust_m = k.mat("amber_dust", (0.68, 0.44, 0.18), rough=0.92)
    for sr in k.shock_rings((0.0, 2.2, 0.18), [2.0, 3.6], color=(1.0, 0.72, 0.22), strength=3.0, thick=0.09, name="gada_shock"):
        k.tag(sr, "dust_shockwave")
    for ang_i in range(18):
        ang = 2 * math.pi * ang_i / 18
        rx = math.cos(ang) * 2.9
        ry = 2.2 + math.sin(ang) * 2.9
        if math.sin(ang) < -0.25:
            continue   # keep the near side of the ring low and open so the puffs do not hide the hero
        puff = k.sphere(f"dpuff{ang_i}", 0.75, (rx, ry, 0.2), dust_m, seg=10, scale=(1.5, 1.2, 0.5))
        k.tag(puff, "dust_shockwave")

    k.light("AREA", (0.0, 10.0, 6.0), (1.0, 0.60, 0.16), 4500, 6.0, target=(0.0, 2.2, 1.2))
    k.camera((0.0, -2.0, 1.05), (0.0, 14.0, 1.5), lens=28)
    k.post(mist=(16, 68, (0.85, 0.42, 0.14), 0.38), bloom=0.65, bloom_threshold=0.9, contrast=10, saturation=1.18, vignette=0.22)
