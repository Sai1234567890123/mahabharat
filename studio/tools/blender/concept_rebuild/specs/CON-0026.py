"""CON-0026 Curse Crack Propagation on Stone: steep ~60 deg static overhead danger reveal as dark spiderwebbing shadow
fissures race across pale sandstone tiles beneath young Krishna's standing feet on the Yamuna causeway; golden-hour
light, subtle dusty wisps. Stylised 3D feature-animation look."""
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Curse Crack Propagation on Stone"
CHECKLIST = [
    dict(item="Standing figure (young Krishna) whose feet the cracks run under", src="description", tags=["krishna"], min=0.03),
    dict(item="Dark spiderwebbing shadow fissures", src="description / assets", tags=["cracks"], min=0.02),
    dict(item="Pale sandstone floor tiles", src="description / assets", tags=["tiles"], min=0.3),
    dict(item="Subtle dusty wisps", src="lighting", tags=["dust"], min=0.0005),
    dict(item="Steep ~60 deg overhead static view", src="description / camera", cam=dict(pitch_max=-55)),
    dict(item="Warm golden-hour stone vs pitch-black ink cracks", src="style lighting / palette", visual=True),
    dict(item="Serenity shattered by creeping dark curse", src="vfx / story", visual=True),
]
TARGET_CELL = None
VISUAL = {5: "partial: pitch-black ink fissures read crisply on the tiles, but the sandstone renders pale grey-cream rather than golden, and the river below is flat brown", 6: "pass: spiderweb cracks radiate from under Krishna's feet as he braces, clear danger reveal from above"}


def build(k):
    from mathutils import Vector
    import _agent1 as A
    k.render_setup(samples=20, style="3d", exposure=-0.2)
    k.world_sky(zenith=(0.6, 0.45, 0.45), horizon=(1.0, 0.6, 0.3), ground=(0.3, 0.15, 0.1), strength=1.0)
    k.sun(azimuth=120, elevation=16, color=(1.0, 0.62, 0.3), strength=3.2)
    k.light("AREA", (0, -6, 10), color=(0.6, 0.55, 0.8), energy=400, size=8, target=(0, 0, 0))
    water = k.mat("river", (0.16, 0.09, 0.05), 0.12, spec=0.6)
    k.plane("river", 400, 400, (0, 0, -0.35), water)
    rnd = random.Random(2)
    sand = [k.mat_noise(f"sandstone{i}", c1, c2, scale=4, rough=0.85, bump=0.35) for i, (c1, c2) in
            enumerate((((0.62, 0.5, 0.36), (0.78, 0.66, 0.5)), ((0.68, 0.55, 0.4), (0.84, 0.72, 0.56)),
                       ((0.58, 0.46, 0.33), (0.72, 0.6, 0.45))))]
    T = []
    for ix in range(-3, 3):
        for iy in range(-5, 7):
            T.append(k.box(f"tile{ix}_{iy}", (0.58, 0.58, 0.2), (ix * 0.6 + 0.3, iy * 0.6 + 0.3, -0.1 + rnd.uniform(-0.01, 0.01)),
                           sand[rnd.randrange(3)], rot=(rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), rnd.uniform(-1, 1))))
    for o in T:
        k.tag(o, "tiles")
    ink = k.mat("ink_crack", (0.005, 0.004, 0.006), 0.4)
    C = [A.cracks(k, (0.05, 0.05, 0), n=11, r=1.8, m=ink, z=0.004, seed=3, width=0.07, gen=3),
         A.cracks(k, (-0.9, 1.6, 0), n=6, r=1.0, m=ink, z=0.004, seed=8, width=0.04, gen=2, name="cracks_b")]
    for o in C:
        k.tag(o, "cracks")
    k.hero("krishna", (0, 0, 0), face=15, pose_name="braced", scale=0.9, tag_name="krishna")
    k.tag(k.motes((0, 0.5, 0.25), (1.5, 2.0, 0.25), n=90, r=(0.006, 0.014), color=(0.9, 0.75, 0.55), strength=3, seed=4,
                  name="dust_wisps"), "dust")
    k.camera((0.2, -1.7, 3.7), (0.0, 0.35, 0.35), lens=28)
    k.post(bloom=0.5, bloom_threshold=1.0, vignette=0.4, saturation=1.1, contrast=8)
