"""REF-0197 Vanavasa forest glade diorama: elevated three-quarter look down into a dark pine clearing around a
turquoise pool and a sunlit mossy rock shrine, a resting figure on the bank, golden-hour beams slanting through the
pines, tiny crimson flowers (stylized-painterly 3D environment)."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Vanavasa Glade: Turquoise Pool and Mossy Rock Shrine"
TARGET_CELL = (7, 4)
CHECKLIST = [
    dict(item="Clear teal-blue pool in the clearing", src="end_beats / palette", tags=["pool"], min=0.06, where="center"),
    dict(item="Sunlit mossy rock shrine by the pool", src="end_beats", tags=["rocks"], min=0.04),
    dict(item="Dark pine canopy ringing the clearing", src="middle_beats", tags=["pines"], min=0.25),
    dict(item="Resting figure by the rock shrine", src="end_beats", tags=["figure"], min=0.0005),
    dict(item="Elevated three-quarter diorama angle", src="camera_angle", cam=dict(pitch_max=-35)),
    dict(item="Warm golden sunbeams cutting diagonally through dark pines", src="lighting / vfx", visual=True),
    dict(item="Deep emerald, gold light, teal water, crimson flower pops, light mist", src="palette / atmosphere", visual=True),
]
VISUAL = {5: "partial: diagonal shafts read but look like dull solid tan cones, and the sunlit clearing is not much brighter than the pines", 6: "partial: emerald pines, teal pool, crimson flower specks, mossy rocks; pines are smooth toy cones, the resting figure is a speck and no mist over the water"}


def build(k):
    import _s4 as s
    rnd = random.Random(197)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.3, 0.38, 0.3), horizon=(0.6, 0.58, 0.4), strength=0.5)
    k.ground(size=200, c1=(0.025, 0.045, 0.015), c2=(0.06, 0.08, 0.03), scale=0.5)
    pool = k.disc("pool", 4.6, (0, 1, 0.05), k.mat("water", (0.03, 0.28, 0.3), rough=0.08, spec=0.8), seg=40)
    pool.scale = (1.0, 1.25, 1)
    bed = k.disc("pool_bed", 5.5, (0, 1, -0.4), k.mat("pool_bed", (0.1, 0.35, 0.3), rough=0.8))
    for o in (pool,):
        k.tag(o, "pool")
    # bank: mossy rock shrine island and boulders
    moss = s.mossy_stone(k, stone=(0.42, 0.38, 0.3), moss=(0.16, 0.26, 0.06), scale=2.0)
    R = [s.rocks(k, "shrine_rock", (0.3, 1.2, 0.6), (1.0, 0.9, 0.6), 7, (0.6, 1.1), moss, seed=1),
         s.rocks(k, "bank_l", (-4.5, 0, 0.3), (1.2, 4, 0.3), 12, (0.4, 0.9), moss, seed=2),
         s.rocks(k, "bank_r", (4.3, 2, 0.3), (1.2, 4, 0.3), 12, (0.4, 0.9), moss, seed=3)]
    for o in R:
        k.tag(o, "rocks")
    # pines: dark cones ringing the clearing + trunks
    pine_m = k.mat_noise("pine", (0.02, 0.06, 0.02), (0.07, 0.16, 0.05), scale=5, rough=0.8, bump=0.6)
    P = []
    for i in range(130):
        a = rnd.uniform(0, 6.283)
        rr = rnd.uniform(6.5, 20)
        x, y = rr * __import__("math").cos(a), 1 + rr * __import__("math").sin(a)
        hh = rnd.uniform(6, 13)
        P.append(k.cyl(f"pine{i}", rnd.uniform(1.0, 1.8), hh, (x, y, rnd.uniform(0, 2)), pine_m, seg=8, r2=0.05))
    pines = k.join(P, "pines")
    k.displace(pines, 0.3, 0.5, 1)
    k.tag(pines, "pines")
    bush = s.blobs(k, "bush_fg", (-2, -6, 0.5), (5, 2, 0.6), 30, (0.5, 1.2), pine_m, seed=4)
    k.tag(bush, "pines")
    # resting figure sitting on the bank
    fig = s.figure(k, (1.2, -3.2, 0.0), k.mat("fig_cloth", (0.85, 0.6, 0.3), rough=0.8), h=1.7, face=200, arms="fwd", name="figure")
    k.tag(fig, "figure")
    flowers = k.motes((0, 1, 0.3), (6, 6, 0.1), n=120, r=(0.04, 0.07), color=(0.8, 0.05, 0.05), strength=1.5, seed=6, name="flowers")
    k.tag(flowers, "flowers")
    for o in k.light_rays((-12, 14, 20), (0.5, 1, 0), n=6, length=30, spread=5, width=(0.2, 0.7), color=(1.0, 0.8, 0.45), strength=0.18, seed=3):
        k.tag(o, "rays")
    k.sun(azimuth=140, elevation=40, color=(1.0, 0.8, 0.5), strength=5.0, angle=1.0)
    k.camera((0, -14, 18), (0, 2, 0), lens=30)
    k.post(mist=(15, 40, (0.55, 0.6, 0.4), 0.3), bloom=0.4, kuwahara=4, vignette=0.4, saturation=1.1)
