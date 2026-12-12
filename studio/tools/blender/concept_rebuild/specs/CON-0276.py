"""CON-0276 Donghua / Black-Myth nocturnal forest martial-arts duel: low-to-ground sweeping action camera framing a
low lunging warrior in saffron-gold dhoti and crimson sash against an armored opponent flipping mid-air above wet
dark charcoal stone, lit by moonlit cyan-blue backlight and warm golden armor rim."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Nocturnal Forest Duel: Low Lunging Warrior vs. Flipping Armored Rival"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Foreground warrior lunging low in saffron-gold dhoti and crimson sash", src="original_shot_description / lighting_plan", tags=["warrior"], min=0.04),
    dict(item="Armored opponent flipping mid-air above the wet stone", src="original_shot_description", tags=["rival"], min=0.03),
    dict(item="Electric-cyan spin-blur arcs and armor impact sparks", src="style vfx_elements", tags=["vfx"], min=0.004),
    dict(item="Wet dark charcoal stone clearing reflecting the duel lights", src="original_shot_description / lighting_plan", tags=["ground"], min=0.14),
    dict(item="Giant nocturnal forest trunks and roots framing the duel", src="style atmosphere", tags=["forest"], min=0.08),
    dict(item="Low-to-ground sweeping action camera", src="camera_plan", cam=dict(z_max=1.0, lens_max=35)),
    dict(item="Cool moonlit cyan-blue forest backlight vs. warm golden rim highlights on saffron silk and burnished bronze", src="lighting_plan", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(276)
    k.render_setup(samples=20, style="3d", exposure=0.1)
    k.world_sky(zenith=(0.015, 0.035, 0.06), horizon=(0.06, 0.14, 0.18), ground=(0.015, 0.02, 0.025), strength=1.0,
                sun_dir=(0.15, 0.9, 0.35), sun_color=(0.35, 0.8, 1.0), sun_glow=1.2, glow_size=0.35)
    k.sun(azimuth=170, elevation=24, color=(0.35, 0.78, 1.0), strength=2.4, angle=8)
    # wet dark charcoal stone ground
    wet_m = k.mat_noise("wet_charcoal", (0.015, 0.018, 0.02), (0.05, 0.055, 0.06), scale=1.2, rough=0.16, bump=0.45)
    k.tag(k.plane("wet_stone", 160, 160, (0, 15, 0), wet_m), "ground")
    # giant nocturnal forest trunks & roots
    bark_m = k.mat_noise("night_bark", (0.02, 0.025, 0.022), (0.05, 0.06, 0.05), scale=1.5, rough=0.85, bump=0.7)
    leaf_m = k.mat("night_leaf", (0.02, 0.05, 0.04), rough=0.8)
    forest = []
    for i, (tx, ty, h) in enumerate([(-6.5, 6.5, 16), (7.0, 7.5, 16), (-9.0, 14.0, 18), (9.5, 15.0, 18)]):
        tr, ca = k.tree((tx, ty, 0), h=h, trunk_r=1.1, canopy_r=7.0, bark=bark_m, leaf=leaf_m, seed=276 + i, roots=16, name=f"nf_tree{i}")
        forest += [tr, ca]
    for o in forest:
        k.tag(o, "forest")
    # low lunging warrior in saffron-gold cloth & crimson sash
    k.hero("karna", (-0.85, 1.0, 0.0), -35, "braced", scale=1.04, tag_name="warrior")
    saff_m = k.mat("saffron_dhoti", (0.95, 0.52, 0.05), rough=0.4)
    crim_m = k.mat("crimson_sash", (0.58, 0.03, 0.04), rough=0.55)
    sash = k.ribbon("fly_sash", [(-0.8, 1.1, 1.05), (-1.45, 1.5, 1.15), (-2.1, 1.9, 0.9)], [0.18, 0.26, 0.06], crim_m, up=(0, 0, 1))
    dhoti_hem = a4.drape(k, -1.15, -0.55, 0.95, 0.65, 1.15, saff_m, folds=4, depth=0.05, name="saff_hem")
    for o in (sash, dhoti_hem):
        k.tag(o, "warrior")
    # flipping mid-air armored rival
    bronze_m = k.mat_noise("rival_bronze", (0.45, 0.28, 0.1), (0.82, 0.56, 0.2), scale=6.0, rough=0.25, metal=0.9, bump=0.2)
    rival = k.kit("krk_kaurava_soldier", (1.1, 1.75, 2.25), face=130, scale=1.08, m=bronze_m)
    rival.rotation_euler = (math.radians(135), math.radians(22), math.radians(130))
    k.tag(rival, "rival")
    # radial spin-blur arcs and electric cyan sparks
    vfx = [
        k.smear((1.1, 1.75, 2.05), 1.05, -20, 210, width=0.22, color=(0.25, 0.9, 1.0), strength=8.0, plane_rot=(75, 20, -15), name="flip_smear"),
        k.motes((0.3, 1.35, 1.4), (1.8, 1.2, 1.2), n=120, r=(0.01, 0.025), color=(0.3, 0.92, 1.0), strength=14.0, seed=276, name="cyan_sparks"),
    ]
    vfx += k.light_rays((0.5, 14.0, 10.0), (0.0, 1.2, 0.0), n=6, length=18, spread=18, width=(0.5, 1.6), color=(0.3, 0.82, 1.0), strength=1.2, seed=4)
    for o in vfx:
        o.visible_shadow = False
        k.tag(o, "vfx")
    k.light("AREA", (0.2, 4.5, 3.8), color=(0.3, 0.85, 1.0), energy=1400, size=3.0, target=(0.1, 1.3, 1.4))
    k.light("SPOT", (-2.6, 2.2, 2.6), color=(1.0, 0.72, 0.28), energy=750, size=0.4, target=(-0.5, 1.1, 1.2), spot=45)
    k.camera((-0.65, -3.6, 0.55), (0.15, 1.4, 1.32), lens=28, roll=-6)
    k.post(mist=(6, 45, (0.05, 0.12, 0.16), 0.55), bloom=0.55, bloom_threshold=1.1, vignette=0.35, contrast=12, saturation=1.15)
