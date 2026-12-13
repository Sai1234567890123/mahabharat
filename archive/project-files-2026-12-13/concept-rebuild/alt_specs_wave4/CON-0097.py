"""CON-0097 Hermitage forest light + arrow trajectory staging (REF-0209): Arjuna at full draw in profile in a sunlit
clearing of a teal-green hermitage forest, trunks receding, sun-dappled god rays and dust motes, arrow about to fly."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Hermitage Forest Archer Draw"
TARGET_CELL = (1, 6)
CHECKLIST = [
    dict(item="Archer at full draw, medium framing", src="description / animation", tags=["arjuna"], min=0.06),
    dict(item="Bow and nocked arrow aimed down the trunk line", src="assets (bow_arrow_vfx)", tags=["bow"], min=0.004),
    dict(item="Ancient forest: rows of trunks and canopy behind", src="assets (ancient_forest_biome)", tags=["forest"], min=0.25),
    dict(item="Sunlit sandy clearing floor", src="palette", tags=["ground"], min=0.08),
    dict(item="Crisp god rays and dust motes in the sunbeams", src="lighting / vfx", tags=["rays", "motes"], min=0.01),
    dict(item="Eye-level camera", src="camera", cam=dict(z_min=1.0, z_max=2.0, lens_min=35, lens_max=60)),
    dict(item="Cool teal-green canopy shade vs warm sunlit clearing, sharp rim highlights", src="lighting / style", visual=True),
    dict(item="Emerald / pine green, sunlit gold, bark brown palette, flat cel look", src="palette / style", visual=True),
]
VISUAL = {}


def build(k):
    import math
    import random
    from mathutils import Vector
    import _agent2 as A
    rnd = random.Random(97)
    k.render_setup(samples=20, style="anime", exposure=0.5)
    k.world_sky(zenith=(0.35, 0.55, 0.6), horizon=(0.7, 0.8, 0.78), ground=(0.5, 0.45, 0.35), strength=1.6)
    k.sun(azimuth=200, elevation=35, color=(1.0, 0.88, 0.65), strength=5.0, angle=1.0)
    g = k.ground(c1=(0.72, 0.56, 0.36), c2=(0.82, 0.66, 0.44), scale=0.3)
    k.tag(g, "ground")

    # forest: rows of tall trunks receding into teal haze, canopy masses above
    bark = k.mat_noise("bark", (0.32, 0.24, 0.17), (0.46, 0.35, 0.24), scale=3, rough=0.9, bump=0.4)
    leaf = k.mat_noise("canopy", (0.08, 0.25, 0.22), (0.16, 0.36, 0.3), scale=0.6, rough=0.9)
    F = []
    for i in range(130):
        x = rnd.uniform(-40, 40)
        y = rnd.uniform(4, 45)
        if abs(x) < 3 and y < 10:
            continue
        r = rnd.uniform(0.3, 0.75)
        F.append(k.cyl(f"trunk{i}", r, 16, (x, y, 0), bark, seg=10, r2=r * 0.7, rot=(rnd.uniform(-3, 3), rnd.uniform(-3, 3), 0)))
        for j in range(3):
            F.append(k.sphere(f"can{i}_{j}", rnd.uniform(2.5, 4.5), (x + rnd.uniform(-2, 2), y + rnd.uniform(-2, 2),
                                                                 15 + rnd.uniform(-1, 3)), leaf, seg=10, scale=(1.3, 1.3, 0.6)))
    k.tag(k.join(F, "forest"), "forest")

    # Arjuna in profile at full draw, aiming camera-right
    face = 0
    h = k.hero("arjuna", (0, 0, 0), face=face, pose_name="bow_full_draw", scale=1.0)
    lp, _ = A.hand_pos(h, "L")
    rp, _ = A.hand_pos(h, "R")
    bow_m = k.mat("bow_m", (0.42, 0.2, 0.07), rough=0.4)
    b = k.bow(tuple(lp), h=1.5, m=bow_m, rot=(0, 0, 180 + face), string_m=k.mat("string_m", (0.9, 0.85, 0.7)),
              draw=(lp - rp).length - 0.09)
    d = (lp - rp).normalized()
    ar = k.arrow(tuple(rp + d * 0.02), tuple(lp + d * 0.25), r=0.008, m=k.mat("shaft", (0.45, 0.3, 0.15)),
                 head_m=k.mat("tip", (0.2, 0.45, 0.4), metal=0.6, rough=0.3))
    k.tag(b, "bow"); k.tag(ar, "bow")

    # sun-dappled god rays slanting through the canopy, dust motes in the beams
    rays = k.light_rays((-14, 22, 22), (4, 0, 0), n=7, length=34, spread=10, width=(0.45, 1.0), color=(1.0, 0.9, 0.6),
                        strength=0.45, seed=4)
    for r in rays:
        k.tag(r, "rays")
    mo = k.motes((0.5, 1.5, 2.0), (4, 3, 1.6), n=600, r=(0.008, 0.016), color=(1.0, 0.9, 0.6), strength=6, seed=7)
    k.tag(mo, "motes")
    k.light("AREA", (2.5, 2.5, 2.5), (0.8, 0.95, 1.0), 120, 2.0, target=(0, 0, 1.3))     # cool rim from the canopy side

    k.camera((0.6, -3.4, 1.45), (0.5, 0, 1.25), lens=40)
    k.post(mist=(15, 60, (0.6, 0.75, 0.74), 0.45), posterize=10, ink=0.8, saturation=1.1, contrast=6)
