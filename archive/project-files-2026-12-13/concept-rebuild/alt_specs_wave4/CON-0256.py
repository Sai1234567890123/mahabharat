"""CON-0256 Monsoon omen weather reference: wind-whipped palms before Arunachala hill and gopuram silhouettes in rain."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Monsoon Omen: Palms, Gopurams and the Hill in Rain-Fog"
TARGET_CELL = (5, 8)
CHECKLIST = [
    dict(item="Wind-whipped coconut palms in near-silhouette foreground", src="description / lighting", tags=["palms"], min=0.1, where="bottom"),
    dict(item="Towering Arunachala hill washed by mist", src="description", tags=["hill"], min=0.1),
    dict(item="Dravidian gopuram temple silhouettes", src="description / assets", tags=["gopurams"], min=0.04),
    dict(item="Falling monsoon rain streaks", src="camera / assets", tags=["rain"], min=0.003),
    dict(item="Ground-level upward tilt", src="camera", cam=dict(z_max=3.0, pitch_min=1)),
    dict(item="Overcast monsoon dusk: sepia-mauve fog washing out the distance", src="lighting", visual=True),
    dict(item="Palm olive-black, taupe/sepia mist, muted mauve sky, faint wet speculars", src="palette", visual=True),
]
VISUAL = {
    5: "pass: flat overcast dusk, heavy sepia-mauve fog flattens the hill and gopurams into layered silhouettes",
    6: "partial: olive-black palms, taupe mist, mauve-grey sky match the reel; no wet speculars, rain streaks barely read, palm fronds droop like tentacles",
}


def gopuram(k, loc, w, d, h, m, tiers=9, name="gop"):
    """tapering stepped tower with barrel-vault crown"""
    x, y, z = loc
    P = [k.box(name + "_base", (w, d, h * 0.22), (x, y, z + h * 0.11), m)]
    zz = z + h * 0.22
    th = h * 0.7 / tiers
    for i in range(tiers):
        t = i / tiers
        ww, dd = w * (1 - 0.45 * t), d * (1 - 0.5 * t)
        P.append(k.box(f"{name}_t{i}", (ww, dd, th * 0.8), (x, y, zz + th * 0.4), m))
        P.append(k.box(f"{name}_c{i}", (ww * 1.04, dd * 1.06, th * 0.2), (x, y, zz + th * 0.9), m))
        zz += th
    P.append(k.cyl(name + "_vault", d * 0.22, w * 0.5, (x - w * 0.25, y, zz + d * 0.1), m, rot=(0, 90, 0), seg=16))
    return k.join(P, name)


def build(k):
    import _agent4 as a4
    rnd = random.Random(256)
    k.render_setup(samples=20, style="photoreal", exposure=0.2)
    k.world_sky(zenith=(0.32, 0.27, 0.3), horizon=(0.55, 0.45, 0.4), strength=1.0)
    k.ground(1200, c1=(0.05, 0.045, 0.03), c2=(0.12, 0.1, 0.07), scale=0.2)
    rock = k.mat_noise("hill_rock", (0.12, 0.1, 0.1), (0.25, 0.21, 0.2), scale=0.02, rough=0.9, bump=0.5)
    hill = k.cyl("hill", 360, 380, (40, 700, -5), rock, seg=9, r2=12, smooth=False)
    k.displace(hill, strength=45, size=50, seed=4)
    k.tag(hill, "hill")
    k.tag(k.mountains((-300, 750, 0), 700, 140, depth=30, m=rock, seed=2, peaks=5, name="ridge"), "hill")
    stone = k.mat_noise("gop_stone", (0.25, 0.2, 0.15), (0.5, 0.42, 0.32), scale=0.5, rough=0.7, bump=0.6)
    for j, (x, y, h) in enumerate([(-35, 180, 48), (8, 160, 58), (38, 210, 40), (-70, 260, 32), (70, 280, 30)]):
        k.tag(gopuram(k, (x, y, 0), h * 0.55, h * 0.35, h, stone, name=f"gop{j}"), "gopurams")
    # wet palms: foreground silhouettes, mid-ground grove
    leaf = k.mat("palm_dark", (0.02, 0.025, 0.012), rough=0.35)
    for j in range(45):
        y = rnd.uniform(5, 18)
        x = rnd.uniform(-0.6, 0.6) * y * 1.1
        k.tag(a4.palm(k, (x, y, -1.0), h=rnd.uniform(2.6, 3.4), m=leaf, lean=rnd.uniform(-20, 10),
                      seed=j, name=f"fpalm{j}"), "palms")
    for j in range(40):
        k.tag(a4.palm(k, (rnd.uniform(-120, 120), rnd.uniform(60, 130), 0), h=rnd.uniform(10, 16), m=leaf,
                      lean=rnd.uniform(-15, 0), seed=50 + j, name=f"gpalm{j}"), "palms")
    # rain streaks: thin translucent planes facing the camera
    rain = k.mat("rain_m", (0.8, 0.78, 0.8), rough=0.1, alpha=0.25, emit=(0.6, 0.55, 0.55), emit_strength=0.4)
    R = []
    for i in range(450):
        R.append(k.plane(f"r{i}", 0.012, rnd.uniform(1.2, 2.5), (rnd.uniform(-14, 14), rnd.uniform(6, 30), rnd.uniform(0, 14)),
                         rain, rot=(90, 0, -8)))
    k.tag(k.join(R, "rain"), "rain")
    k.sun(azimuth=200, elevation=12, color=(1.0, 0.78, 0.6), strength=1.2, angle=10)
    k.camera((0, -6, 1.6), (0, 200, 50), lens=32)
    k.post(mist=(25, 900, (0.5, 0.42, 0.4), 0.55), vignette=0.3, contrast=6, saturation=0.8)
