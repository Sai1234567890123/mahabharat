"""CON-0259 Day 18 aftermath: Yudhishthira, a lone cloaked figure seen from behind, stands over the corpse-strewn
Kurukshetra plain (fallen warriors, scattered weapons, broken war carts) under an ash-grey overcast sky, a ruined
citadel silhouetted on the far horizon in chalky fog. Low eye-level behind-the-shoulder, gritty dark-fantasy 3D."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Stri Parva Aftermath: The Lone Survivor Surveys Kurukshetra"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Lone cloaked warrior seen from behind (medium-wide hero back-shot)", src="original_shot_description", tags=["warrior"], min=0.04),
    dict(item="Fallen warriors strewn on the ground", src="original_shot_description / story_purpose", tags=["corpses"], min=0.02),
    dict(item="Broken siege / war carts and scattered weapons", src="original_shot_description", tags=["wreckage"], min=0.02),
    dict(item="Distant ruined citadel on the horizon", src="original_shot_description / camera_plan", tags=["citadel"], min=0.01),
    dict(item="Low eye-level behind-the-shoulder camera", src="camera_plan", cam=dict(z_max=1.8)),
    dict(item="Bleak overcast diffuse sky glow rimming the ragged cape; desaturated ash-grey, iron, mud umber, olive clay, chalky fog white", src="lighting_plan", visual=True),
    dict(item="Somber post-battle quiet dread", src="story_purpose", visual=True),
]
VISUAL = {}


def build(k):
    import _agent4 as a4
    rnd = random.Random(259)
    k.render_setup(samples=20, style="3d", exposure=0.3)
    k.world_sky(zenith=(0.28, 0.29, 0.3), horizon=(0.62, 0.62, 0.6), ground=(0.12, 0.1, 0.08), strength=1.3)
    k.sun(azimuth=170, elevation=25, color=(0.85, 0.86, 0.9), strength=1.2, angle=20)
    k.ground(size=400, c1=(0.08, 0.065, 0.045), c2=(0.2, 0.17, 0.12), scale=0.35, bump=0.6)
    # the lone survivor, back to camera, ragged cloak
    h = k.hero("arjuna", (-0.6, 0, 0), 180, "stand", tag_name="warrior")
    cape_m = k.mat_noise("cape", (0.05, 0.05, 0.045), (0.14, 0.13, 0.11), scale=6, rough=0.95, bump=0.5)
    cape = a4.drape(k, -0.88, -0.32, 1.55, 1.35, -0.2, cape_m, folds=5, depth=0.05, name="cape")
    k.tag(cape, "warrior")
    # fallen warriors
    dead = k.mat_noise("dead_mud", (0.06, 0.05, 0.04), (0.2, 0.16, 0.11), scale=5, rough=0.9, bump=0.4)
    src = k.kit("krk_kaurava_soldier", (1.5, 4, 0.18), 0, m=dead)
    src.rotation_euler = (math.radians(-90), 0, math.radians(30))
    co = [src]
    for i in range(16):
        x, y = rnd.uniform(-9, 9), rnd.uniform(2.5, 28)
        o = k.instance(src, (x, y, 0.18), face=0)
        o.rotation_euler = (math.radians(rnd.choice((-90, 90))), 0, math.radians(rnd.uniform(0, 360)))
        co.append(o)
    for o in co:
        k.tag(o, "corpses")
    # broken carts and weapons
    wr = [k.kit("krk_chariot_wreck", (4.5, 9, 0), face=-30), k.kit("krk_chariot_wreck", (-6, 15, 0), face=40, scale=1.1)]
    iron = k.mat("iron", (0.12, 0.12, 0.12), rough=0.5, metal=0.8)
    wr.append(k.wheel((2.4, 5.5, 0.12), r=1.0, m=dead, rim_m=iron, face=10, name="fallen_wheel"))
    wr[-1].rotation_euler[0] = math.radians(85)
    for i in range(14):
        x, y = rnd.uniform(-7, 7), rnd.uniform(2, 20)
        wr.append(k.cyl(f"spear{i}", 0.025, 2.4, (x, y, 0), iron, seg=6, rot=(rnd.uniform(15, 50), 0, rnd.uniform(0, 360))))
    wr.append(k.kit("krk_gada", (0.8, 2.6, 0.1), face=60))
    for o in wr:
        k.tag(o, "wreckage")
    # ruined citadel on the horizon
    cm = k.mat("citadel", (0.18, 0.18, 0.18), rough=0.9)
    ci = [k.box("cit_wall", (60, 4, 10), (-8, 140, 5), cm)]
    for i, x in enumerate((-34, -20, -6, 8, 20)):
        hh = rnd.uniform(14, 26)
        ci.append(k.box(f"cit_tower{i}", (6, 6, hh), (x, 140, hh / 2), cm, rot=(0, rnd.uniform(-4, 4), 0)))
    ci.append(k.spire((-12, 145, 10), h=30, r=7, m=cm, tiers=8, name="cit_spire"))
    for o in ci:
        k.displace(o, strength=0.8, size=2.0, seed=3)
        k.tag(o, "citadel")
    # cool overcast rim from behind and fill
    k.light("AREA", (0, 12, 6), color=(0.8, 0.85, 0.95), energy=1500, size=6, target=(-0.6, 0, 1.4))
    k.camera((0.4, -3.2, 1.45), (-1.4, 40, 3.5), lens=32, dof_target=(-0.6, 0, 1.4), fstop=5.6)
    k.post(mist=(10, 120, (0.62, 0.62, 0.6), 0.7), vignette=0.35, contrast=8, saturation=0.55, grain=0.03)
