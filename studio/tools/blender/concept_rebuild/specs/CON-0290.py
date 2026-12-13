"""CON-0290 Cosmic scale-contrast tableau (Bhishma / Krishna / Arjuna Pashupatastra / Kapidhwaja): extreme wide
coastal cliff & battlefield vista where tiny foreground archers and a bannered army are dwarfed by a colossal
sky-filling warrior silhouette rising beyond churning ocean waves and golden storm god-rays. No Hanuman rig exists:
a colossal Karna rig silhouette stands in."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Cosmic Scale Tableau: Tiny Archers vs. Sky-Filling Silhouette"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Colossal sky-filling warrior silhouette towering behind storm clouds", src="original_shot_description / style", tags=["giant"], min=0.14, where="upper_half"),
    dict(item="Tiny foreground archers on the cliff overlooking the battlefield", src="original_shot_description", tags=["archers"], min=0.012, where="bottom"),
    dict(item="Saturated saffron-crimson battle pennants and banners", src="lighting_plan", tags=["banners"], min=0.003),
    dict(item="Churning stormy slate-teal ocean waves between cliff and horizon", src="camera_plan / lighting_plan", tags=["ocean"], min=0.08),
    dict(item="Blazing golden sunbreaks and god-rays piercing charcoal storm clouds", src="lighting_plan", tags=["rays"], min=0.012),
    dict(item="Low-to-mid coastal cliff wide perspective", src="camera_plan", cam=dict(z_max=2.5, pitch_min=6, lens_max=28)),
    dict(item="Dramatic chiaroscuro: golden storm god-rays, slate-teal ocean, charcoal clouds, and saffron-crimson banners", src="lighting_plan", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(290)
    k.render_setup(samples=18, style="3d", exposure=0.05)
    k.world_sky(zenith=(0.04, 0.06, 0.09), horizon=(0.72, 0.52, 0.24), ground=(0.03, 0.08, 0.1), strength=1.25,
                sun_dir=(0.0, 0.92, 0.36), sun_color=(1.0, 0.8, 0.36), sun_glow=1.8, glow_size=0.45)
    k.sun(azimuth=180, elevation=24, color=(1.0, 0.82, 0.42), strength=3.8, angle=8)
    # foreground rocky cliff shelf & churning slate-teal ocean
    cliff_m = k.mat_noise("coastal_cliff", (0.04, 0.04, 0.045), (0.12, 0.11, 0.1), scale=0.35, rough=0.88, bump=0.7)
    ocean_m = k.mat_noise("storm_ocean", (0.02, 0.07, 0.1), (0.06, 0.18, 0.22), scale=0.6, rough=0.16, bump=0.55)
    k.box("fg_cliff", (32, 12, 3.0), (0, 2.0, -0.5), cliff_m)
    oc = k.plane("storm_ocean", 360, 360, (0, 120, -2.2), ocean_m)
    k.displace(oc, strength=0.45, size=2.5, seed=290)
    k.tag(oc, "ocean")
    # colossal sky-filling warrior silhouette rising at y=72 (Karna rig stands in; Hanuman rig unavailable)
    giant_sil = k.silhouette_mat("giant_obsidian", (0.015, 0.016, 0.022))
    g = k.hero("karna", (0.0, 72.0, -2.0), -10, "arms_raised", scale=19.5, tag_name="giant", silhouette=giant_sil)
    # rolling charcoal storm cloud banks around his waist/shoulders
    cl_m = k.mat_noise("storm_cloud_m", (0.03, 0.035, 0.045), (0.16, 0.14, 0.12), scale=0.08, rough=0.95, bump=0.5)
    for i, (cx, cy, cz, cr) in enumerate([(-22, 62, 14, 11), (24, 64, 16, 12), (-14, 58, 7, 9), (16, 58, 8, 9), (0, 68, 4, 10)]):
        cl = k.sphere(f"st_cloud{i}", cr, (cx, cy, cz), cl_m, seg=18, scale=(1.7, 0.8, 0.7))
        k.displace(cl, strength=2.0, size=3.5, seed=i)
        k.tag(cl, "ocean")
    # tiny foreground archers & marching bannered army on the coastal ridge
    fg_sil = k.silhouette_mat("fg_archer_sil", (0.012, 0.012, 0.014))
    ar = [
        k.kit("krk_pandava_archer", (-1.8, 2.8, 1.0), face=155, scale=1.0, m=fg_sil),
        k.kit("krk_pandava_archer_b", (0.6, 3.2, 1.0), face=175, scale=1.0, m=fg_sil),
        k.kit("krk_kaurava_soldier", (2.4, 3.6, 1.0), face=-165, scale=1.0, m=fg_sil),
    ]
    ar += k.soldier_line(-7, 7, 6.2, 10, "krk_kaurava_soldier", m=fg_sil, seed=3, face=180, tag_name="archers")
    for o in ar:
        k.tag(o, "archers")
    # saturated saffron-crimson battle pennants fluttering in the wind
    ban_m = k.mat("saffron_crimson", (0.92, 0.22, 0.03), rough=0.5, emit=(0.6, 0.14, 0.02), emit_strength=0.3)
    pole_m = k.mat("pole_dark", (0.04, 0.03, 0.02), rough=0.7)
    bans = []
    for i, (bx, by, h) in enumerate([(-4.2, 4.5, 4.0), (-0.8, 5.4, 4.5), (3.8, 4.8, 4.2), (6.0, 6.0, 4.4)]):
        bans.append(k.cyl(f"bpole{i}", 0.035, h, (bx, by, 1.0), pole_m, seg=8))
        bans.append(a4.drape(k, bx, bx + 1.4, 1.0 + h, 0.85, by, ban_m, folds=3, depth=0.1, name=f"pennant{i}"))
    for o in bans:
        k.tag(o, "banners")
    # blazing golden sunbreaks / god-rays piercing storm clouds
    rays = k.light_rays((0.0, 78.0, 36.0), (0.0, 4.0, 2.0), n=12, length=74, spread=28, width=(1.5, 4.5),
                        color=(1.0, 0.82, 0.38), strength=1.6, seed=290)
    for o in rays:
        k.tag(o, "rays")
    k.light("AREA", (0.0, 50.0, 28.0), color=(1.0, 0.8, 0.36), energy=45000, size=18.0, target=(0, 3.0, 2.0))
    k.camera((-0.4, -3.5, 1.95), (0.0, 40.0, 12.0), lens=22)
    k.post(mist=(20, 130, (0.58, 0.44, 0.26), 0.48), bloom=0.6, bloom_threshold=1.1, vignette=0.35, contrast=12, saturation=1.15)
