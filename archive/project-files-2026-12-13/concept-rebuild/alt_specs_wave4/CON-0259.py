"""CON-0259 Day 18 / Stri Parva aftermath: lone cloaked warrior from behind over the fallen, broken carts, ruined citadel in fog."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "After the Eighteenth Day: The Lone Cloaked Warrior"
TARGET_CELL = (4, 4)
CHECKLIST = [
    dict(item="Lone cloaked warrior seen from behind, centred", src="description", tags=["arjuna", "cape"], min=0.02, where="center"),
    dict(item="Fallen corpses strewn across the field", src="description", tags=["fallen"], min=0.02),
    dict(item="Broken siege carts and chariot wrecks", src="description", tags=["wrecks"], min=0.02),
    dict(item="Planted weapons and spears", src="description", tags=["weapons"], min=0.002),
    dict(item="Distant ruined citadel on the horizon", src="description / camera", tags=["citadel"], min=0.03),
    dict(item="Low eye-level behind-the-shoulder view", src="camera", cam=dict(z_max=2.0, pitch_min=-6, pitch_max=10)),
    dict(item="Bleak overcast glow carving grim rim silhouettes", src="lighting", visual=True),
    dict(item="Ash-grey, weathered iron, mud umber, muted olive clay, chalky fog white", src="palette", visual=True),
]
VISUAL = {}


def build(k):
    rnd = random.Random(259)
    k.render_setup(samples=20, style="photoreal", exposure=0.4)
    k.world_sky(zenith=(0.55, 0.57, 0.58), horizon=(0.75, 0.76, 0.75), strength=1.2)
    k.ground(600, c1=(0.05, 0.045, 0.035), c2=(0.14, 0.12, 0.09), scale=1.5, bump=1.0)
    iron = k.mat("dark_iron", (0.04, 0.04, 0.04), rough=0.6, metal=0.4)
    k.hero("arjuna", (0, 0, 0), 180, "stand", 1.0, silhouette=iron)
    cape = k.mat_noise("ragged_cape", (0.02, 0.02, 0.02), (0.08, 0.075, 0.07), scale=8, rough=0.9, bump=0.6)
    k.tag(k.ribbon("cape", [(0, -0.12, 1.5), (0.05, -0.3, 0.9), (0.15, -0.5, 0.25)], [0.5, 0.75, 0.85], cape, up=(0, 1, 0)), "cape")
    dead = k.mat("fallen_m", (0.06, 0.055, 0.045), rough=0.8)
    F, W, Wp = [], [], []
    for i in range(22):
        kind = rnd.choice(["krk_kaurava_soldier", "krk_pandava_archer", "krk_kaurava_soldier_b"])
        x, y = rnd.uniform(-14, 14), rnd.uniform(-2, 30)
        if abs(x) < 1.2 and y < 3:
            continue
        r = k.kit(kind, (x, y, 0.25), rnd.uniform(0, 360), 1.0, m=dead)
        r.rotation_euler = (math.radians(rnd.choice((-85, 85))), 0, math.radians(rnd.uniform(0, 360)))
        F.append(r)
    for o in F:
        k.tag(o, "fallen")
    wood = k.mat("charred_wood", (0.05, 0.035, 0.025), rough=0.9)
    for i, (x, y, f, kind) in enumerate([(-5, 6, 30, "krk_chariot_wreck"), (6, 12, -50, "krk_war_drum_cart"),
                                          (-9, 18, 80, "krk_chariot_wreck"), (4, 26, 10, "krk_rank_chariot")]):
        r = k.kit(kind, (x, y, 0), f, 1.0, m=wood)
        if kind != "krk_chariot_wreck":
            r.rotation_euler = (math.radians(12), math.radians(-18), math.radians(f))
        W.append(r)
    W.append(k.wheel((2.5, 3.5, 0.3), r=0.9, spokes=10, m=wood, face=20, name="lost_wheel"))
    W[-1].rotation_euler = (math.radians(80), 0, math.radians(20))
    for o in W:
        k.tag(o, "wrecks")
    for i in range(30):
        x, y = rnd.uniform(-12, 12), rnd.uniform(1, 28)
        Wp.append(k.cyl(f"spear{i}", 0.02, rnd.uniform(1.6, 2.6), (x, y, 0), iron, seg=6,
                        rot=(rnd.uniform(-25, 25), rnd.uniform(-25, 25), 0)))
    k.tag(k.join(Wp, "weapons"), "weapons")
    stone = k.mat_noise("ruin_stone", (0.12, 0.12, 0.11), (0.28, 0.27, 0.25), scale=0.3, rough=0.9)
    C = [k.city_blocks((0, 220), (90, 25), n=60, h=(8, 30), m=stone, seed=3, name="ruin_blocks")]
    for j, (x, h) in enumerate([(-30, 60), (-5, 85), (18, 50), (40, 70)]):
        C.append(k.cyl(f"tower{j}", rnd.uniform(5, 8), h, (x, 230, 0), stone, seg=8, r2=rnd.uniform(2, 4)))
    for o in C:
        k.tag(o, "citadel")
    k.sun(azimuth=170, elevation=25, color=(0.85, 0.87, 0.9), strength=1.5, angle=15)
    k.camera((0.6, -4.2, 1.55), (0.2, 40, 4.5), lens=35)
    k.post(mist=(10, 200, (0.7, 0.72, 0.72), 0.75), vignette=0.3, contrast=10, saturation=0.35)
