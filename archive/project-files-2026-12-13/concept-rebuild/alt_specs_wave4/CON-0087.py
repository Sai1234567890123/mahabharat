"""CON-0087 Steep Canyon River Vertigo Tilt (REF-0029): steep 24 mm look down a sheer lavender canyon wall, a bright thin
river ribbon in the lower part of frame far below, forest at the cliff foot, cool mountain haze, tiny hero on the face."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Steep Canyon River Vertigo Tilt"
TARGET_CELL = (0, 6)
CHECKLIST = [
    dict(item="Huge sheer canyon stone dominates the frame", src="description / assets", tags=["cliff"], min=0.3),
    dict(item="Bright thin mountain river ribbon in the lower part of frame", src="description / assets", tags=["river"], min=0.008,
         where="lower_third"),
    dict(item="Forest-green foliage at the canyon foot / rim", src="palette", tags=["foliage"], min=0.05),
    dict(item="Tiny hero on the face for vertigo scale", src="animation", tags=["arjuna"], min=0.0001),
    dict(item="Steep 24 mm downward pan", src="camera", cam=dict(lens_max=26, pitch_max=-45)),
    dict(item="Cool mountain haze deepening toward the canyon floor", src="lighting", visual=True),
    dict(item="Lavender-slate rock / forest green / sky-blue river palette, flat anime daylight", src="palette / style", visual=True),
]
VISUAL = {
    5: "partial: cool lavender-blue haze thickens toward the canyon floor, but it greys the floor flat rather than reading as layered mountain mist",
    6: "partial: lavender rock, saturated blue river and green forest read in flat cel shading; no foliage band at the top of frame like the reel cell, and the tiny hero is only a dark speck",
}


def build(k):
    import math
    import random
    import _agent2 as A
    rnd = random.Random(87)
    k.render_setup(samples=20, style="anime", exposure=-0.4)
    k.world_sky(zenith=(0.3, 0.5, 0.9), horizon=(0.75, 0.82, 0.95), ground=(0.4, 0.45, 0.5), strength=0.9)
    k.sun(azimuth=-60, elevation=50, color=(1, 0.97, 0.92), strength=3.0, angle=0.8)

    rock = k.mat_noise("rock", (0.36, 0.33, 0.62), (0.24, 0.22, 0.48), scale=0.15, rough=0.9, bump=0.6)
    wall = A.cliff_wall((0, 4, -60), size=(160, 8, 130), m=rock, strength=3.0, noise=6.0)
    k.tag(wall, "cliff")
    crev = k.mat("crevice", (0.1, 0.1, 0.32), rough=0.9)
    for i in range(9):
        z0 = rnd.uniform(-110, -5)
        x0 = rnd.uniform(-60, 20)
        r = k.ribbon(f"crev{i}", [(x0, -2.6, z0), (x0 + rnd.uniform(15, 40), -2.6, z0 + rnd.uniform(-12, 6))],
                     [rnd.uniform(0.3, 0.8), 0.15], crev, up=(0, 1, 0))
        k.tag(r, "cliff")

    # canyon floor far below: scree, forest strip, river ribbon
    k.ground(c1=(0.45, 0.43, 0.62), c2=(0.55, 0.53, 0.7), scale=0.05, loc=(0, 0, -124))
    leaf = k.mat_noise("leaf", (0.15, 0.5, 0.12), (0.35, 0.75, 0.22), scale=0.4, rough=0.85, bump=0.5)
    bl = []
    for i in range(260):
        x, y = rnd.uniform(-90, 90), rnd.uniform(-80, -40)
        bl.append(k.sphere(f"tree{i}", rnd.uniform(2.5, 5.0), (x, y, -124 + 2), leaf, seg=10, scale=(1, 1, 0.8)))
    for i in range(90):   # rim bushes along the cliff foot
        bl.append(k.sphere(f"rim{i}", rnd.uniform(2.0, 3.5), (rnd.uniform(-90, 90), rnd.uniform(-8, -2), -124 + 1.5), leaf, seg=10))
    fol = k.join(bl, "foliage")
    k.displace(fol, 0.5, 1.0, 2)
    k.tag(fol, "foliage")
    water = k.emission("river", (0.3, 0.55, 1.0), 1.6)
    pts = [(x, -29 + 4 * math.sin(x / 23.0), -123.8) for x in range(-110, 111, 5)]
    rv = k.ribbon("river", pts, [3.0] * len(pts), water)
    k.tag(rv, "river")
    bank = k.mat("bank", (0.06, 0.12, 0.45), rough=0.6)
    k.ribbon("riverbank", [(x, y, z - 0.05) for x, y, z in pts], [8.0] * len(pts), bank)

    # tiny hero clinging / dropping on the face
    h = k.hero("arjuna", (6, -6.5, -58), face=180, pose_name="slide_drag", scale=1.0)
    h.rig.rotation_euler.x = math.radians(-20)

    k.camera((4, -40, 14), (0, -8, -118), lens=24, roll=0)
    k.post(mist=(70, 160, (0.62, 0.7, 0.95), 0.35), posterize=10, ink=0.8, saturation=1.1, contrast=6)
