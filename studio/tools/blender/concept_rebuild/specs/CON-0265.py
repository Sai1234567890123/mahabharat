"""CON-0265 Commanding antagonist framing (Duryodhana / Karna / Jarasandha / Ravana): full-body armored warrior gripping
a massive sword atop a ridge above a vast smoke-filled battlefield plain, backlit sepia storm clouds carving crisp
specular highlights onto antique bronze armor and dark crimson drapery."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Armored Antagonist Towering Above Smoke-Filled Battlefield"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Full-body armored antagonist towering at center with crimson drapery", src="original_shot_description / lighting_plan", tags=["antagonist"], min=0.07, where="center"),
    dict(item="Massive sword gripped in the antagonist's hand", src="camera_plan", tags=["sword"], min=0.005),
    dict(item="Vast arrayed army silhouettes across the battlefield plain below", src="story_purpose", tags=["army"], min=0.02),
    dict(item="Scorched battlefield terrain and ridge", src="original_shot_description", tags=["ground"], min=0.08),
    dict(item="Rising dark ash-sepia smoke plumes", src="lighting_plan", tags=["smoke"], min=0.03),
    dict(item="Monumental low-angle hero framing looking up", src="camera_plan", cam=dict(z_max=1.2, pitch_min=6)),
    dict(item="Antique bronze-gold armor, dark crimson drapery, ash-sepia smoke, and dusty ochre backlit sky", src="lighting_plan", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(265)
    k.render_setup(samples=20, style="3d", exposure=0.1)
    k.world_sky(zenith=(0.14, 0.1, 0.07), horizon=(0.56, 0.39, 0.22), ground=(0.08, 0.06, 0.04), strength=1.25,
                sun_dir=(0.22, 0.9, 0.32), sun_color=(1.0, 0.72, 0.36), sun_glow=1.5, glow_size=0.4)
    k.sun(azimuth=165, elevation=20, color=(1.0, 0.72, 0.36), strength=4.5, angle=5)
    k.ground(size=350, c1=(0.09, 0.065, 0.04), c2=(0.24, 0.17, 0.1), scale=0.35, bump=0.6)
    # rocky ridge mound under the antagonist
    ridge_m = k.mat_noise("ridge_earth", (0.08, 0.06, 0.04), (0.2, 0.14, 0.08), scale=0.8, rough=0.9, bump=0.7)
    ridge = k.cyl("ridge", 3.6, 0.75, (0, 0.6, -0.35), ridge_m, seg=24, r2=2.2)
    k.displace(ridge, strength=0.2, size=0.8, seed=265)
    k.tag(ridge, "ground")
    # commanding armored antagonist (Karna rig + bronze pauldrons + crimson cape)
    k.hero("karna", (0.0, 0.5, 0.38), -12, "sword_draw", scale=1.12, tag_name="antagonist")
    bronze_m = k.mat_noise("antique_bronze", (0.45, 0.28, 0.1), (0.78, 0.55, 0.22), scale=12.0, rough=0.25, metal=0.92, bump=0.25)
    crim_m = k.mat_noise("crimson_drape", (0.22, 0.015, 0.015), (0.42, 0.04, 0.03), scale=5.0, rough=0.75, bump=0.3)
    armor = []
    for sx in (-1, 1):
        armor.append(k.sphere(f"pauldron{sx}", 0.2, (sx * 0.28, 0.52, 1.98), bronze_m, seg=14, scale=(1.2, 0.95, 0.65)))
    armor.append(k.torus("collar_plate", 0.21, 0.045, (0.0, 0.5, 1.96), bronze_m, rot=(18, 0, 0), seg=24, minor=8))
    armor.append(a4.drape(k, -0.42, 0.42, 1.92, 1.55, 0.76, crim_m, folds=6, depth=0.07, name="crimson_cape"))
    for o in armor:
        k.tag(o, "antagonist")
    # massive embossed bronze-steel sword gripped in right hand
    steel_m = k.mat("sword_steel", (0.65, 0.62, 0.58), rough=0.2, metal=0.95)
    sw = k.sword((0.46, 0.08, 1.02), length=1.68, m=steel_m, rot=(-28, -22, 12), name="great_sword")
    guard = k.box("great_guard", (0.34, 0.05, 0.045), (0.46, 0.08, 1.12), bronze_m, rot=(-28, -22, 12))
    for o in (sw, guard):
        k.tag(o, "sword")
    # vast akshauhini silhouettes arrayed on the dusty plain below
    sil = k.silhouette_mat("army_sil", (0.06, 0.045, 0.035))
    army = []
    army += k.soldier_line(-14, 14, 18, 16, "krk_kaurava_soldier", m=sil, seed=1, face=0, tag_name="army")
    army += k.soldier_line(-18, 18, 28, 18, "krk_pandava_archer", m=sil, seed=2, face=0, tag_name="army")
    army.append(k.kit("krk_war_elephant", (-7.5, 24, 0), face=25, scale=1.4, m=sil))
    army.append(k.kit("krk_war_elephant", (8.5, 26, 0), face=-20, scale=1.4, m=sil))
    army.append(k.kit("krk_rank_chariot", (4.5, 20, 0), face=-15, m=sil))
    army.append(k.kit("krk_ape_banner", (-4.0, 21, 0), face=10, scale=1.4, m=sil))
    for o in army:
        k.tag(o, "army")
    # dark ash-sepia smoke plumes rising behind him
    sm_m = k.glow_falloff("sepia_smoke", (0.12, 0.09, 0.07), 0.7, 1.6)
    smoke = []
    for i in range(10):
        x = rnd.uniform(-9, 9)
        y = rnd.uniform(9, 22)
        z = rnd.uniform(1.5, 5.5)
        r = rnd.uniform(2.2, 4.2)
        s = k.disc(f"smoke_plume{i}", r, (x, y, z), sm_m, rot=(90, 0, rnd.uniform(-20, 20)), seg=24)
        s.visible_shadow = False
        smoke.append(s)
    smoke.append(k.motes((0, 4, 2.0), (5, 5, 2.5), n=140, r=(0.01, 0.025), color=(1.0, 0.55, 0.18), strength=8.0, seed=6))
    for o in smoke:
        k.tag(o, "smoke")
    k.light("AREA", (1.8, -2.5, 2.8), color=(1.0, 0.82, 0.55), energy=320, size=2.0, target=(0, 0.5, 1.6))
    k.light("AREA", (-1.5, 4.0, 4.2), color=(1.0, 0.68, 0.32), energy=900, size=3.5, target=(0, 0.5, 1.6))
    k.camera((-0.38, -3.2, 0.72), (0.05, 0.5, 1.52), lens=34, dof_target=(0.0, 0.5, 1.6), fstop=4.0)
    k.post(mist=(14, 70, (0.46, 0.33, 0.2), 0.62), bloom=0.45, bloom_threshold=1.1, vignette=0.35, contrast=12, saturation=1.05)
