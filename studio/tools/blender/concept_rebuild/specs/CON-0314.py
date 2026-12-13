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
VISUAL = {4: "pending: ready for L4 render"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(314)
    k.render_setup(samples=24, style="photoreal", exposure=0.15)
    k.world_sky(zenith=(0.18, 0.34, 0.16), horizon=(0.45, 0.6, 0.36), ground=(0.06, 0.14, 0.05), strength=1.3)
    k.sun(azimuth=48, elevation=44, color=(1.0, 0.94, 0.8), strength=3.2, angle=18)
    # lush deep forest-green foliage bokeh behind
    bark_m = k.mat_noise("rishi_bark", (0.12, 0.08, 0.05), (0.2, 0.14, 0.08), scale=2.0, rough=0.9)
    leaf_m = k.mat_noise("deep_forest_green", (0.04, 0.14, 0.04), (0.12, 0.3, 0.08), scale=2.2, rough=0.75)
    forest = [k.ground(size=100, c1=(0.04, 0.12, 0.04), c2=(0.1, 0.22, 0.08), scale=0.8)]
    for i, (tx, ty) in enumerate([(-2.2, 3.8), (2.4, 4.2), (-0.6, 6.2), (1.4, 6.8)]):
        tr, ca = k.tree((tx, ty, 0), h=8.0, trunk_r=0.45, canopy_r=4.0, bark=bark_m, leaf=leaf_m, seed=314 + i, roots=4, name=f"rf_t{i}")
        forest += [tr, ca]
    for o in forest:
        k.tag(o, "forest")
    # elder Rishi with silver-white hair, flowing beard & saffron-cream ashram robes
    skin_m = k.mat_noise("rishi_skin", (0.44, 0.24, 0.13), (0.58, 0.34, 0.19), scale=14.0, rough=0.45, bump=0.25)
    robe_m = k.mat_noise("saffron_cream", (0.88, 0.78, 0.56), (0.96, 0.62, 0.22), scale=6.0, rough=0.75)
    silver_m = k.mat_noise("silver_hair", (0.76, 0.78, 0.8), (0.95, 0.96, 0.98), scale=22.0, rough=0.55, bump=0.35)
    sg = a4.sage(k, (0.0, 0.0, 0.2), face=0, seated=False, skin=skin_m, cloth=robe_m, beard=True, look_up=0, palms=False, scale=1.18, name="elder_rishi")
    shawl = a4.drape(k, -0.35, 0.35, 1.58, 0.65, -0.18, robe_m, folds=5, depth=0.05, name="rishi_shawl")
    hair_flow = [
        k.cyl("silver_beard", 0.115, 0.32, (0.0, -0.09, 1.52), silver_m, seg=14, r2=0.02, rot=(-164, 0, 0)),
        k.sphere("silver_locks_l", 0.09, (-0.12, -0.02, 1.84), silver_m, seg=12, scale=(0.6, 0.9, 1.8)),
        k.sphere("silver_locks_r", 0.09, (0.12, -0.02, 1.84), silver_m, seg=12, scale=(0.6, 0.9, 1.8)),
    ]
    for o in [sg, shawl] + hair_flow:
        k.tag(o, "sage")
    # bold vermilion-red U-tilak on forehead
    ver_m = k.mat("vermilion_tilak", (0.9, 0.04, 0.02), rough=0.35, emit=(0.7, 0.03, 0.01), emit_strength=0.6)
    tl = [
        k.box("u_til_l", (0.008, 0.02, 0.068), (-0.014, -0.132, 1.94), ver_m),
        k.box("u_til_r", (0.008, 0.02, 0.068), (0.014, -0.132, 1.94), ver_m),
        k.box("u_til_b", (0.036, 0.02, 0.01), (0.0, -0.132, 1.908), ver_m),
    ]
    for o in tl:
        k.tag(o, "tilak")
    k.light("AREA", (-0.8, -1.2, 2.1), color=(1.0, 0.95, 0.85), energy=85, size=1.1, target=(0, 0, 1.82))
    k.light("AREA", (0.9, -0.8, 1.7), color=(0.55, 0.78, 0.45), energy=45, size=1.4, target=(0, 0, 1.82))
    k.camera((0.0, -0.96, 1.80), (0.0, 0.0, 1.78), lens=70, dof_target=(0.0, -0.1, 1.82), fstop=2.0)
    k.post(mist=(3.5, 16.0, (0.14, 0.26, 0.12), 0.38), vignette=0.28, contrast=8, saturation=1.08)
