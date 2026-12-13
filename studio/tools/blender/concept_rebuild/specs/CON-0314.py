"""CON-0314 Elder Rishi portrait (Parashurama / Vyasa / Vasishtha): tight eye-level close-up portrait (crown to
upper chest) of a stern silver-haired sage with flowing white beard, saffron-cream ashram robes, and bold
vermilion-red U-tilak illuminated by soft dappled forest daylight against lush green foliage bokeh."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Elder Rishi Portrait: Silver Beard & Bold Red Tilak in Forest Daylight"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Tight close-up portrait of silver-haired bearded elder Rishi in saffron-cream robes", src="original_shot_description / lighting_plan", tags=["sage"], min=0.22, where="center"),
    dict(item="Bold vermilion-red U-tilak on the sage's forehead", src="story_purpose / lighting_plan", tags=["tilak"], min=0.003),
    dict(item="Lush deep forest-green foliage bokeh behind the sage", src="lighting_plan", tags=["forest"], min=0.25),
    dict(item="Tight eye-level dialogue close-up portrait with shallow DOF", src="camera_plan", cam=dict(lens_min=55, dof=True)),
    dict(item="Soft dappled outdoor forest daylight on silver hair, vermilion tilak, saffron-cream robe, and forest green bokeh", src="lighting_plan", visual=True),
]
VISUAL = {4: "partial: soft daylight, bold vermilion U-tilak, cream-saffron robe and deep green forest bokeh read clearly; the sage is a primitive bust (no elder rig), so the hair is flat white and there is no dappling or facial lines"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(314)
    k.render_setup(samples=24, style="photoreal", exposure=-0.25)
    k.world_sky(zenith=(0.18, 0.34, 0.16), horizon=(0.45, 0.6, 0.36), ground=(0.06, 0.14, 0.05), strength=1.3)
    k.sun(azimuth=48, elevation=44, color=(1.0, 0.94, 0.8), strength=3.2, angle=18)
    # lush deep forest-green foliage bokeh behind
    bark_m = k.mat_noise("rishi_bark", (0.12, 0.08, 0.05), (0.2, 0.14, 0.08), scale=2.0, rough=0.9)
    leaf_m = k.mat_noise("deep_forest_green", (0.015, 0.07, 0.015), (0.05, 0.17, 0.035), scale=2.2, rough=0.75)
    forest = [k.ground(size=100, c1=(0.04, 0.12, 0.04), c2=(0.1, 0.22, 0.08), scale=0.8)]
    for i, (tx, ty) in enumerate([(-2.2, 3.8), (2.4, 4.2), (-0.6, 6.2), (1.4, 6.8)]):
        tr, ca = k.tree((tx, ty, 0), h=8.0, trunk_r=0.45, canopy_r=4.0, bark=bark_m, leaf=leaf_m, seed=314 + i, roots=4, name=f"rf_t{i}")
        forest += [tr, ca]
    for o in forest:
        k.tag(o, "forest")
    # extra foliage wall behind the sage so the bokeh reads as lush deep green (trees alone show sky between trunks)
    for i in range(14):
        bx, by, bz = rnd.uniform(-4.5, 4.5), rnd.uniform(3.0, 6.5), rnd.uniform(0.4, 3.4)
        forest.append(k.sphere(f"rf_bush{i}", rnd.uniform(0.9, 1.6), (bx, by, bz), leaf_m, seg=16,
                               scale=(1.3, 0.8, 1.0)))
    for i in range(10):
        forest.append(k.fern_card((rnd.uniform(-3.5, 3.5), rnd.uniform(2.2, 3.0), 0.0), size=rnd.uniform(1.6, 2.6),
                                  m=leaf_m, rot=(0, 0, rnd.uniform(-30, 30)), seed=314 + i, name=f"rf_fern{i}"))
    for o in forest:
        k.tag(o, "forest")
    # elder Rishi bust built from primitives (no elder-sage rig exists): silver hair + beard, saffron-cream robe
    skin_m = k.mat_noise("rishi_skin", (0.44, 0.24, 0.13), (0.58, 0.34, 0.19), scale=14.0, rough=0.45, bump=0.25)
    robe_m = k.mat_noise("saffron_cream", (0.88, 0.78, 0.56), (0.96, 0.62, 0.22), scale=6.0, rough=0.75)
    silver_m = k.mat_noise("silver_hair", (0.5, 0.52, 0.55), (0.82, 0.83, 0.85), scale=22.0, rough=0.55, bump=0.35)
    eye_m = k.mat("rishi_eye", (0.02, 0.015, 0.01), rough=0.2)
    mala_m = k.mat("rudraksha", (0.18, 0.07, 0.03), rough=0.6)
    H = 1.70
    sage = [
        k.cyl("rishi_chest", 0.2, 0.45, (0, 0.02, 0.95), robe_m, r2=0.21),
        k.sphere("rishi_shoulders", 0.25, (0, 0.02, 1.40), robe_m, scale=(1.0, 0.55, 0.42)),
        k.cyl("rishi_neck", 0.055, 0.2, (0, 0.0, 1.42), skin_m),
        k.sphere("rishi_head", 0.11, (0, 0, H), skin_m, seg=32, scale=(0.85, 0.95, 1.15)),
        k.sphere("rishi_nose", 0.018, (0, -0.105, H - 0.015), skin_m, scale=(0.7, 1.0, 1.4)),
        k.sphere("rishi_ear_l", 0.025, (-0.093, 0.0, H), skin_m, scale=(0.5, 0.8, 1.3)),
        k.sphere("rishi_ear_r", 0.025, (0.093, 0.0, H), skin_m, scale=(0.5, 0.8, 1.3)),
        k.sphere("silver_cap", 0.118, (0, 0.03, H + 0.03), silver_m, seg=24, scale=(0.92, 0.95, 1.08)),
        k.sphere("silver_knot", 0.05, (0, 0.04, H + 0.16), silver_m, seg=16),
        k.sphere("silver_locks_l", 0.07, (-0.09, 0.05, H - 0.1), silver_m, seg=12, scale=(0.45, 0.8, 2.0)),
        k.sphere("silver_locks_r", 0.07, (0.09, 0.05, H - 0.1), silver_m, seg=12, scale=(0.45, 0.8, 2.0)),
        k.cyl("silver_beard", 0.085, 0.34, (0, -0.06, H - 0.07), silver_m, seg=16, r2=0.015, rot=(172, 0, 0)),
        k.sphere("silver_mous_l", 0.022, (-0.026, -0.1, H - 0.062), silver_m, scale=(1.6, 0.6, 0.6)),
        k.sphere("silver_mous_r", 0.022, (0.026, -0.1, H - 0.062), silver_m, scale=(1.6, 0.6, 0.6)),
        k.box("silver_brow_l", (0.042, 0.012, 0.012), (-0.036, -0.098, H + 0.035), silver_m, rot=(0, 14, 0)),
        k.box("silver_brow_r", (0.042, 0.012, 0.012), (0.036, -0.098, H + 0.035), silver_m, rot=(0, -14, 0)),
        k.sphere("rishi_eye_l", 0.011, (-0.034, -0.098, H + 0.016), eye_m, seg=12),
        k.sphere("rishi_eye_r", 0.011, (0.034, -0.098, H + 0.016), eye_m, seg=12),
        k.torus("rishi_mala", 0.15, 0.014, (0, -0.06, 1.44), mala_m, rot=(55, 0, 0), seg=40, minor=6),
        k.cyl("rishi_shawl", 0.215, 0.36, (0.0, 0.0, 1.0), robe_m, r2=0.23, rot=(0, 14, 0)),
    ]
    for o in sage:
        k.tag(o, "sage")
    # bold vermilion-red U-tilak on the forehead (sits just proud of the head surface)
    ver_m = k.emission("vermilion_tilak", (0.85, 0.03, 0.01), 1.6)
    tl = [
        k.box("u_til_l", (0.013, 0.012, 0.06), (-0.019, -0.088, H + 0.085), ver_m),
        k.box("u_til_r", (0.013, 0.012, 0.06), (0.019, -0.088, H + 0.085), ver_m),
        k.box("u_til_b", (0.051, 0.012, 0.013), (0.0, -0.093, H + 0.058), ver_m),
    ]
    for o in tl:
        k.tag(o, "tilak")
    k.light("AREA", (-0.9, -1.3, 2.2), color=(1.0, 0.95, 0.85), energy=70, size=1.1, target=(0, 0, H))
    k.light("AREA", (1.0, -0.9, 1.6), color=(0.55, 0.78, 0.45), energy=35, size=1.4, target=(0, 0, H))
    k.camera((0.0, -1.95, H + 0.02), (0.0, 0.0, H - 0.08), lens=70, dof_target=(0.0, -0.1, H), fstop=2.0)
    k.post(mist=(3.0, 12.0, (0.14, 0.26, 0.12), 0.38), vignette=0.28, contrast=8, saturation=1.08)
