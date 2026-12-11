"""CON-0254 dusk camp after Abhimanyu's fall: Arjuna cradles his son, Krishna kneels beside, torch-lit warriors behind."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Chakravyuha Dusk: Krishna Comforts Arjuna over Abhimanyu"
TARGET_CELL = (2, 6)
CHECKLIST = [
    dict(item="Arjuna kneeling, cradling the fallen Abhimanyu", src="description", tags=["arjuna"], min=0.05),
    dict(item="Krishna kneeling beside him in tender devotion", src="description", tags=["krishna"], min=0.03),
    dict(item="Fallen Abhimanyu laid on the battlefield ground", src="description", tags=["abhimanyu"], min=0.02),
    dict(item="Torch-lit warriors and camp tents behind", src="description", tags=["crowd", "tents", "torches"], min=0.04),
    dict(item="Eye-level / slightly low filmic two-shot", src="camera", cam=dict(z_max=1.4, lens_min=35, lens_max=85)),
    dict(item="Warm torch/campfire key and sunset rim against cool slate twilight sky", src="lighting", visual=True),
    dict(item="Saffron-amber, burnished bronze, skin terracotta, cool dusk slate-blue", src="palette", visual=True),
]
VISUAL = {}


def cradle(h):
    from moves import arm
    h.move("torso", (0, -0.05, -0.55))
    h.move("foot_ik.R", (0, 0.45, 0)); h.move("foot_ik.L", (0, -0.25, 0))
    h.turn("chest", "X", 25, keep=True)
    arm(h, "L", (0.3, -0.5, -0.8), (0.1, -0.8, -0.5), (-0.2, -0.8, -0.4))
    arm(h, "R", (0.3, -0.5, -0.8), (-0.2, -0.9, -0.3), (-0.5, -0.7, -0.2))
    h.turn("head", "X", 30)


def build(k):
    rnd = random.Random(254)
    k.POSES["cradle"] = cradle
    k.render_setup(samples=20, style="photoreal", exposure=0.2)
    k.world_sky(zenith=(0.05, 0.08, 0.14), horizon=(0.35, 0.36, 0.42), strength=1.0,
                sun_dir=(0.3, 1.0, 0.05), sun_color=(1.0, 0.5, 0.2), sun_glow=2.0, glow_size=0.25)
    k.ground(400, c1=(0.08, 0.06, 0.045), c2=(0.16, 0.12, 0.085), scale=0.8, bump=0.6)
    # heroes
    # Abhimanyu: simple draped body (2 rigged heroes only: 3 OOM the shared container)
    skin = k.mat("ab_skin", (0.45, 0.2, 0.1), rough=0.45)
    cloth = k.mat("ab_cloth", (0.55, 0.32, 0.05), rough=0.7, metal=0.1)
    armour = k.mat("ab_armour", (0.5, 0.33, 0.12), rough=0.3, metal=0.9)
    parts = [k.cyl("ab_legs", 0.13, 0.95, (0, 0, 0), cloth, r2=0.09, rot=(0, 90, 0)),
             k.cyl("ab_torso", 0.17, 0.62, (0.95, 0, 0), armour, r2=0.2, rot=(0, 90, 0)),
             k.sphere("ab_head", 0.11, (1.68, 0, 0.04), skin, scale=(1.1, 0.95, 1.0)),
             k.sphere("ab_hair", 0.115, (1.73, 0.02, 0.05), k.mat("ab_hairm", (0.02, 0.015, 0.01)), scale=(1.0, 1.0, 1.0)),
             k.cyl("ab_arm", 0.05, 0.6, (1.45, -0.22, 0.05), skin, r2=0.04, rot=(0, 90, 160)),
             k.box("ab_shawl", (0.9, 0.5, 0.04), (0.55, 0.0, 0.14), k.mat("ab_shawl", (0.7, 0.25, 0.03), rough=0.8), rot=(0, 0, 5))]
    ab = k.join(parts, "abhimanyu")
    ab.location = (-1.25, -0.05, 0.13)
    ab.rotation_euler = (0, math.radians(-6), 0)
    k.tag(ab, "abhimanyu")
    k.hero("arjuna", (0.35, 0.6, 0), 15, "cradle", 1.0)
    k.hero("krishna", (-0.95, 1.0, 0), -25, "kneel", 1.0)
    # camp: tents, torch-bearing warriors
    sil = k.mat("dusk_soldier", (0.05, 0.035, 0.025), rough=0.7, metal=0.3)
    k.soldier_line(-9, 8, 7.5, 12, "krk_pandava_archer", m=sil, seed=1, face=10, jitter=0.8)
    k.soldier_line(-12, 10, 11, 14, "krk_pandava_archer_b", m=sil, seed=2, face=-10, jitter=1.0)
    for i, (x, y) in enumerate([(-14, 22), (-3, 26), (9, 21), (18, 30)]):
        k.tag(k.kit("krk_war_tent", (x, y, 0), rnd.uniform(-30, 30), 1.0), "tents")
    flame = k.emission("torch_flame", (1.0, 0.45, 0.1), 40.0)
    pole = k.mat("torch_pole", (0.04, 0.025, 0.015))
    for i in range(9):
        x, y = -8 + i * 2.0 + rnd.uniform(-0.5, 0.5), rnd.choice([7.0, 10.5]) + rnd.uniform(-0.3, 0.3)
        k.cyl(f"pole{i}", 0.03, 2.3, (x, y, 0), pole)
        k.tag(k.sphere(f"flame{i}", 0.13, (x, y, 2.4), flame, scale=(1, 1, 1.6)), "torches")
        k.light("POINT", (x, y, 2.6), (1.0, 0.5, 0.15), 120, 0.3)
    # light: warm fire key from front-left, sunset rim from behind-right, cool sky fill
    k.light("POINT", (-2.2, -1.6, 0.6), (1.0, 0.5, 0.18), 260, 0.5)
    k.tag(k.sphere("campfire", 0.25, (-2.2, -1.6, 0.15), flame, scale=(1.2, 1.2, 0.8)), "torches")
    k.sun(azimuth=200, elevation=6, color=(1.0, 0.55, 0.25), strength=3.0)
    k.light("AREA", (2.5, -3, 3), (0.5, 0.6, 0.85), 80, 3.0, target=(0, 0.5, 0.6))
    k.camera((0.9, -4.2, 0.95), (-0.15, 0.6, 0.65), lens=45, dof_target=(0, 0.5, 0.7), fstop=2.8)
    k.post(mist=(6, 40, (0.32, 0.34, 0.42), 0.5), bloom=0.4, vignette=0.3, contrast=8, saturation=1.1)
