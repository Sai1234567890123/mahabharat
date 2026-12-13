"""CON-0026 Curse Crack Propagation on Stone. Steep ~60 degree overhead: black spider-web fissures race across pale
sandstone tiles from beneath Krishna's feet, warm sunset light and faint dust wisps. REF-0009 cell (1,5): a small
figure standing at the centre of dark radiating cracks on a stone causeway (this landscape sheet stacks several
frames per cell, so the score is rough)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Curse Crack Propagation on Stone"
TARGET_CELL = (1, 5)
CHECKLIST = [
    dict(item="Standing figure whose feet the cracks run beneath", src="description", tags=["hero"], min=0.015,
         where="center"),
    dict(item="Dark spider-webbing shadow fissures", src="description / assets", tags=["cracks"], min=0.02),
    dict(item="Pale sandstone floor tiles", src="description / assets", tags=["tiles"], min=0.3),
    dict(item="Subtle dusty wisps", src="lighting / vfx", tags=["dust"], min=0.005),
    dict(item="Static steep ~60 degree overhead camera", src="camera", cam=dict(pitch_max=-45)),
    dict(item="Warm sunset light turned eerie by the creeping dark curse", src="story / lighting", visual=True),
    dict(item="Sunset amber-gold vs pitch-black fissures", src="palette", visual=True),
]
VISUAL = {}


def build(k):
    import random
    from mathutils import Vector
    import _agent1 as A
    k.render_setup(samples=20, style="3d", exposure=-0.4)
    k.world_sky(zenith=(0.2, 0.15, 0.35), horizon=(1.0, 0.5, 0.22), ground=(0.12, 0.09, 0.08), strength=0.7)
    k.sun(azimuth=160, elevation=18, color=(1.0, 0.6, 0.3), strength=3.0)
    k.ground(c1=(0.05, 0.04, 0.05), c2=(0.1, 0.07, 0.07), scale=0.5)
    rnd = random.Random(2)
    T = []
    for ix in range(-6, 7):
        for iy in range(-6, 9):
            T.append((ix, iy))
    mats = [k.mat_noise(f"sandstone{i}", (0.4 + 0.04 * i, 0.34 + 0.03 * i, 0.27), (0.62, 0.55, 0.45), scale=4 + i,
                        rough=0.85, bump=0.6) for i in range(3)]
    tiles = []
    for ix, iy in T:
        tiles.append(k.box(f"tile{ix}_{iy}", (0.96, 0.96, 0.12), (ix + rnd.uniform(-0.01, 0.01), iy, 0.06 + rnd.uniform(-0.01, 0.01)),
                           mats[rnd.randrange(3)], rot=(0, 0, rnd.uniform(-1, 1))))
    for o in tiles:
        k.tag(o, "tiles")
    crack_m = k.mat("crack_black", (0.004, 0.003, 0.004), rough=1.0)
    cr = A.ground_cracks(k, (0, 0.1), n=12, length=(3.0, 7.0), m=crack_m, seed=6, z=0.125, width=0.2)
    k.tag(cr, "cracks")
    cr2 = A.ground_cracks(k, (0.1, 0.0), n=9, length=(1.0, 2.5), m=crack_m, seed=9, z=0.126, width=0.14, name="cracks_b")
    k.tag(cr2, "cracks")
    k.hero("krishna", (0, 0, 0.12), face=15, pose_name="stand", scale=1.0, tag_name="hero")
    d = k.dust_kick((0, 0.5, 0.25), (2.5, 2.5, 0.2), n=12, color=(0.8, 0.62, 0.45), density=0.5, seed=3)
    for o in d:
        k.tag(o, "dust")
    k.camera((0.3, -3.3, 5.3), (0, 0.3, 0.4), lens=28)
    k.post(bloom=0.4, bloom_threshold=1.0, vignette=0.55, contrast=10, saturation=1.05)
