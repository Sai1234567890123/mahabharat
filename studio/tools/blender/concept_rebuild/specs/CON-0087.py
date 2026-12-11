"""CON-0087 Steep Canyon River Vertigo Tilt (Kurukshetra, ChariotDuel). Top-down canyon drop with river ribbon, REF-0029."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Steep Canyon River Vertigo Tilt"
TARGET_CELL = (0, 5)
CHECKLIST = [
    dict(item="Huge sheer lavender-slate canyon stone dominates the upper frame", src="description / palette",
         tags=["cliff"], min=0.35, where="upper_half"),
    dict(item="Bright thin river ribbon low in the frame, far below", src="description / assets", tags=["river"], min=0.02,
         where="lower_third"),
    dict(item="Forest-green foliage on the rim and valley floor", src="palette", tags=["foliage"], min=0.08),
    dict(item="Steep 24 mm downward view", src="camera", cam=dict(lens_max=26, lens_min=22, pitch_max=-60)),
    dict(item="Cool mountain haze, bright flat anime daylight with crisp crevice shadows", src="lighting / style", visual=True),
    dict(item="Dizzying vertical altitude reads", src="vfx", visual=True),
]
VISUAL = {
    4: "pass: bright flat daylight, lavender rock with crisp crevice lines; haze is mild, cool palette reads",
    5: "partial: the drop reads as a rim over a pale riverbed far below, but a top-down view flattens depth; no figure for scale (a rim hero rendered too small to register, removed)",
}


def build(k):
    import random
    from mathutils import Vector
    import _agent2 as A
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.3, 0.5, 0.9), horizon=(0.75, 0.82, 0.95), ground=(0.5, 0.55, 0.6), strength=1.0)
    k.sun(azimuth=-30, elevation=60, color=(1, 0.97, 0.92), strength=2.6, angle=0.5)
    rnd = random.Random(7)

    rock = k.mat_noise("rock", (0.3, 0.3, 0.62), (0.17, 0.17, 0.4), scale=0.45, rough=0.9, bump=1.0)
    wall = A.cliff_wall((0, 60, 30), size=(300, 120, 60), m=rock, strength=2.5, noise=6.0)
    k.tag(wall, "cliff")
    crev = k.mat("crevice", (0.1, 0.1, 0.3), rough=0.8)
    C = []
    for i in range(40):
        x0, y0 = rnd.uniform(-60, 60), rnd.uniform(4, 40)
        pts = [Vector((x0, y0, 62.6))]
        for j in range(5):
            pts.append(pts[-1] + Vector((rnd.uniform(2, 6), rnd.uniform(-2.5, 2.5), 0)))
        C.append(k.ribbon(f"crev{i}", pts, [0.6, 0.5, 0.45, 0.35, 0.25, 0.0], crev))
    k.tag(k.join(C, "crevices"), "cliff")

    leaf = k.mat_noise("leaf", (0.1, 0.36, 0.1), (0.22, 0.55, 0.16), scale=0.6, rough=0.8, bump=0.5)
    B = []
    for i in range(160):    # far rim forest at the top of frame
        B.append(k.sphere(f"far{i}", rnd.uniform(2.0, 4.0), (rnd.uniform(-80, 80), rnd.uniform(36, 60), 62), leaf, seg=8,
                          scale=(1.2, 1, 0.7)))
    for i in range(25):     # a few bushes on the near rim
        B.append(k.sphere(f"rim{i}", rnd.uniform(0.8, 1.6), (rnd.uniform(-70, 70), rnd.uniform(0, 2), 61.5), leaf, seg=8,
                          scale=(1.3, 1, 0.7)))
    for i in range(200):    # valley forest at the very bottom
        B.append(k.sphere(f"tr{i}", rnd.uniform(2.5, 5), (rnd.uniform(-90, 90), rnd.uniform(-90, -36), 2), leaf, seg=8,
                          scale=(1, 1, 0.7)))
    fol = k.join(B, "foliage")
    k.displace(fol, 0.5, 1.0, 1)
    k.tag(fol, "foliage")
    k.ground(c1=(0.12, 0.3, 0.1), c2=(0.18, 0.4, 0.14), scale=0.08)
    bed = k.mat_noise("riverbed", (0.72, 0.72, 0.88), (0.6, 0.6, 0.8), scale=0.3, rough=0.9, bump=0.3)
    k.tag(k.plane("riverbed", 300, 40, (0, -18, 0.05), bed), "cliff")

    water = k.mat("water", (0.2, 0.4, 0.9), rough=0.05, emit=(0.3, 0.5, 1.0), emit_strength=0.3)
    riv = k.plane("river", 300, 3.5, (0, -20, 0.1), water, rot=(0, 0, 6))
    k.tag(riv, "river")
    shine = k.emission("river_shine", (0.95, 0.98, 1.0), 2.0)
    k.tag(k.plane("river_shine", 300, 0.5, (0, -19.2, 0.15), shine, rot=(0, 0, 6)), "river")

    k.camera((0, -2, 140), (0, 8, 0), lens=24, roll=0)
    k.post(mist=(70, 200, (0.75, 0.82, 0.95), 0.35), posterize=10, ink=0.8, saturation=1.15, contrast=5)
