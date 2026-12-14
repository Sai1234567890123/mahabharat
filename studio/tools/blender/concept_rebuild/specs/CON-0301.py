"""CON-0301 Quiet strategic orchard close-up (Shakuni / Krishna quiet psychological menace): tight medium close-up
profile of face edge, dark slate wool shawl shoulder, and hands whittling/holding a small dagger blade in a soft
flat overcast Himalayan orchard with razor-shallow DOF isolating hands from blurred olive-apple branches."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Orchard Strategist Profile: Overcast Shallow-DOF Hand & Blade Study"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Strategist profile in muted slate wool shawl and natural skin tones", src="original_shot_description / style", tags=["strategist"], min=0.14),
    dict(item="Small steel dagger/whittling blade held sharply in focus", src="original_shot_description / camera_plan", tags=["blade"], min=0.003),
    dict(item="Soft-focus overcast olive-green orchard foliage behind", src="original_shot_description / lighting_plan", tags=["orchard"], min=0.25),
    dict(item="Eye-level observational profile with razor-shallow depth of field", src="camera_plan", cam=dict(lens_min=55, dof=True)),
    dict(item="Flat overcast Himalayan daylight with desaturated slate-grey, muted olive foliage, pale mist, and earthy tones", src="lighting_plan", visual=True),
]
VISUAL = {
    4: "partial: flat overcast light, pale misty background and desaturated grey slab match, but there is no olive foliage and the figure's orange hair and purple costume break the muted palette; the blade and hand are soft and pale",
}


def build(k):
    import _agent4 as a4
    rnd = random.Random(301)
    k.render_setup(samples=24, style="photoreal", exposure=0.15)
    k.world_sky(zenith=(0.45, 0.48, 0.5), horizon=(0.72, 0.74, 0.72), ground=(0.18, 0.22, 0.14), strength=1.35)
    k.sun(azimuth=30, elevation=62, color=(0.94, 0.96, 0.95), strength=1.8, angle=45)
    # overcast orchard trees and muted olive-green foliage behind
    bark_m = k.mat_noise("orchard_bark", (0.14, 0.12, 0.1), (0.24, 0.2, 0.16), scale=2.0, rough=0.9)
    leaf_m = k.mat_noise("olive_orchard", (0.14, 0.22, 0.1), (0.26, 0.34, 0.16), scale=2.0, rough=0.8)
    apple_m = k.mat("pale_apple", (0.58, 0.68, 0.32), rough=0.45)
    orch = [k.ground(size=120, c1=(0.14, 0.18, 0.1), c2=(0.22, 0.25, 0.15), scale=0.8, bump=0.5)]
    for i, (tx, ty) in enumerate([(-1.8, 3.6), (1.9, 4.0), (-0.4, 5.8), (2.8, 6.2)]):
        tr, ca = k.tree((tx, ty, 0), h=6.5, trunk_r=0.35, canopy_r=3.2, bark=bark_m, leaf=leaf_m, seed=301 + i, roots=0, name=f"orch_t{i}")
        orch += [tr, ca]
    for i in range(16):
        orch.append(k.sphere(f"apple{i}", 0.075, (rnd.uniform(-2.0, 2.2), rnd.uniform(2.6, 5.0), rnd.uniform(1.1, 2.4)), apple_m, seg=10))
    for o in orch:
        k.tag(o, "orchard")
    # strategist in profile (dark slate wool shawl over shoulders)
    shawl_m = k.mat_noise("slate_wool", (0.12, 0.13, 0.15), (0.2, 0.22, 0.24), scale=12.0, rough=0.92, bump=0.4)
    h = k.hero("krishna", (0.28, 0.25, 0.0), 65, "mudra", scale=1.0, tag_name="strategist")
    shawl = a4.drape(k, 0.0, 0.58, 1.48, 0.72, 0.22, shawl_m, folds=5, depth=0.06, name="wool_shawl")
    k.tag(shawl, "strategist")
    # small steel whittling knife & carved wood stick held forward in sharp focus
    blade_pos = (-0.08, -0.18, 1.34)
    steel_m = k.mat("knife_steel", (0.68, 0.7, 0.72), rough=0.22, metal=0.95)
    wood_m = k.mat("whittle_wood", (0.45, 0.34, 0.2), rough=0.7)
    bl = [
        k.sword(blade_pos, length=0.28, m=steel_m, rot=(68, -22, 15), name="small_knife"),
        k.cyl("wood_piece", 0.022, 0.24, (-0.16, -0.15, 1.26), wood_m, seg=8, rot=(75, 18, -10)),
    ]
    for o in bl:
        k.tag(o, "blade")
    k.light("AREA", (-1.5, -1.5, 2.4), color=(0.9, 0.94, 0.96), energy=110, size=3.5, target=(0.0, 0.0, 1.4))
    k.camera((-0.65, -1.15, 1.42), (0.12, 0.12, 1.42), lens=65, dof_target=blade_pos, fstop=1.8)
    k.post(mist=(5, 28, (0.68, 0.7, 0.68), 0.38), vignette=0.22, contrast=6, saturation=0.78)
