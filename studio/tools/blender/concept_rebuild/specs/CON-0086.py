"""CON-0086 Aerial Town-to-Farmland Scale Layering (Hastinapur). Anime aerial freefall over a walled town, REF-0029."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Aerial Town-to-Farmland Scale Layering"
TARGET_CELL = (7, 8)
CHECKLIST = [
    dict(item="Densely packed settlement of terracotta/sandstone roofs fills the lower frame", src="description / palette",
         tags=["town"], min=0.3),
    dict(item="Patchwork green fields surrounding the town", src="description / palette", tags=["fields"], min=0.08),
    dict(item="Town wall ring reads (walled settlement)", src="description", tags=["wall"], min=0.005),
    dict(item="Hero in freefall above the town (distant airborne parallax)", src="animation", tags=["arjuna"], min=0.02),
    dict(item="High aerial 24 mm looking steeply down", src="camera", cam=dict(lens_max=26, lens_min=22, pitch_max=-30, z_min=60)),
    dict(item="Bright flat daylight with atmospheric haze planes", src="lighting", visual=True),
    dict(item="Dizzying altitude / grounded city scale", src="vfx", visual=True),
]
VISUAL = {
    5: "partial: bright flat daylight, but haze is light and the outer fields read saturated toy-green rather than hazy",
    6: "partial: walled town over patchwork fields reads at altitude with the freefalling hero; tree canopies are oversized vs. the tiny houses",
}


def build(k):
    import math
    import random
    import bpy
    from mathutils import Vector
    import _agent2 as A
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.3, 0.55, 0.95), horizon=(0.75, 0.85, 0.95), ground=(0.4, 0.5, 0.3), strength=0.8)
    k.sun(azimuth=-40, elevation=55, color=(1, 0.96, 0.88), strength=2.6, angle=1.0)
    rnd = random.Random(4)

    # patchwork fields
    greens = [(0.06, 0.18, 0.04), (0.1, 0.24, 0.05), (0.16, 0.28, 0.07), (0.08, 0.15, 0.04), (0.2, 0.26, 0.08)]
    fm = [k.mat_noise(f"field{i}", c, tuple(x * 0.8 for x in c), scale=0.3, rough=0.95, bump=0.1) for i, c in enumerate(greens)]
    F = []
    for ix in range(-12, 13):
        for iy in range(-6, 16):
            x, y = ix * 32, iy * 32
            if x * x + (y - 40) ** 2 < 80 ** 2:
                continue
            F.append(k.plane(f"fld{ix}_{iy}", 31 + rnd.uniform(-1, 0), 31 + rnd.uniform(-1, 0), (x, y, 0), rnd.choice(fm),
                             rot=(0, 0, rnd.uniform(-3, 3))))
    k.tag(k.join(F, "fields"), "fields")
    k.ground(c1=(0.45, 0.38, 0.22), c2=(0.38, 0.33, 0.2), scale=0.05, loc=(0, 0, -0.05))

    # walled town
    roofs = k.mat_noise("roofs", (0.55, 0.22, 0.08), (0.75, 0.5, 0.22), scale=1.2, rough=0.85, bump=0.2)
    B = []
    for i in range(3200):
        r, a = 76 * rnd.random() ** 0.5, rnd.uniform(0, 6.283)
        w, dd, hh = rnd.uniform(2, 5), rnd.uniform(2, 5), rnd.uniform(2, 5)
        B.append(k.box(f"hs{i}", (w, dd, hh), (math.cos(a) * r, 40 + math.sin(a) * r, hh / 2), roofs,
                       rot=(0, 0, rnd.choice((0, 90)) + rnd.uniform(-5, 5))))
    k.tag(k.join(B, "town"), "town")
    street = k.mat("street", (0.18, 0.13, 0.08), rough=0.95)
    k.tag(k.disc("street", 80, (0, 40, 0.02), street), "town")
    wallm = k.mat_noise("wall", (0.8, 0.68, 0.48), (0.65, 0.55, 0.38), scale=0.5)
    k.tag(k.torus("wall", 80, 1.6, (0, 40, 2.0), wallm, seg=128, minor=4, scale=(1, 1, 2.2)), "wall")
    leaf = k.mat_noise("leaf", (0.15, 0.4, 0.12), (0.25, 0.55, 0.18), scale=2.0, bump=0.4)
    T = []
    for i in range(420):
        a, r = rnd.uniform(0, 6.283), rnd.uniform(0, 78) ** 0.5 * 78 ** 0.5
        T.append(k.sphere(f"tr{i}", rnd.uniform(2, 4.5), (math.cos(a) * r, 40 + math.sin(a) * r, 3), leaf, seg=8, scale=(1, 1, 0.6)))
    for i in range(200):
        T.append(k.sphere(f"trf{i}", rnd.uniform(3, 6), (rnd.uniform(-300, 300), rnd.uniform(-150, 480), 2), leaf, seg=8,
                          scale=(1, 1, 0.6)))
    k.tag(k.join(T, "trees"), "fields")

    # freefall hero, belly down, head away from camera, diagonal across frame
    cam = Vector((0, -35, 95))
    look = Vector((0, 55, 0))
    d = (look - cam).normalized()
    hp = cam + d * 4.6 + Vector((0.3, 0, -0.6))
    h = k.hero("arjuna", tuple(hp), face=0, pose_name="levitate", scale=1.1)
    h.rig.rotation_euler = (math.radians(90 - 35), 0, math.radians(180 + 35))
    sl = A.speed_lines(tuple(hp + d * -3), n=18, spread=(3, 3), length=(2, 5), dirn=tuple(-d), strength=1.2, seed=3)
    k.tag(sl, "arjuna")
    k.camera(tuple(cam), tuple(look), lens=24)
    k.post(mist=(60, 400, (0.7, 0.8, 0.9), 0.2), posterize=10, ink=0.7, saturation=1.15, contrast=5)
