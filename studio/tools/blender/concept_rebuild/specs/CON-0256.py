"""CON-0256 monsoon omen at a forested hill-temple approach: ground-level upward tilt through wind-whipped coconut palms
in near-silhouette, the towering bald hill and a Dravidian gopuram silhouette washed out by sepia-mauve monsoon fog,
diagonal rain streaks, faint wet specular on the path. Overcast dusk."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Monsoon Omen: Palms before the Hill Temple"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Wind-whipped coconut palms in the foreground, near-silhouette", src="description / lighting", tags=["palms"], min=0.08),
    dict(item="Towering hill rising behind, washed out by fog", src="description", tags=["hill"], min=0.1),
    dict(item="Dravidian temple gopuram silhouettes", src="description / assets (stone_temple_kit)", tags=["temple"], min=0.02),
    dict(item="Diagonal falling monsoon rain streaks", src="camera_plan / vfx", tags=["rain"], min=0.004),
    dict(item="Wet ground / temple approach path", src="lighting (wet specular)", tags=["ground"], min=0.05),
    dict(item="Ground-level upward tilt", src="camera_plan", cam=dict(z_max=1.8, pitch_min=4)),
    dict(item="Overcast monsoon dusk: sepia-mauve fog, olive-black palms, muted mauve sky, faint wet highlights", src="lighting / palette", visual=True),
]
VISUAL = {6: "partial: olive-black palm silhouettes, gopuram and bald hill dissolving in monsoon fog with diagonal rain and a wet reflective path; the fog reads neutral grey rather than sepia-mauve, palm crowns are sparse, the hill is broad rather than towering"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(256)
    k.render_setup(samples=20, style="photoreal", exposure=0.3)
    k.world_sky(zenith=(0.32, 0.27, 0.32), horizon=(0.62, 0.5, 0.42), ground=(0.2, 0.16, 0.12), strength=1.4)
    k.sun(azimuth=170, elevation=8, color=(1.0, 0.75, 0.5), strength=0.8, angle=20)
    wet = k.mat_noise("wet_earth", (0.04, 0.035, 0.03), (0.12, 0.1, 0.08), scale=1.5, rough=0.2, bump=0.3)
    k.tag(k.plane("ground", 400, 400, (0, 100, 0), wet), "ground")
    path = k.mat_noise("wet_path", (0.1, 0.09, 0.08), (0.2, 0.17, 0.14), scale=3, rough=0.12, bump=0.2)
    k.tag(k.plane("path", 6, 120, (0, 60, 0.02), path), "ground")
    # the hill: a broad bald dome rising behind the temple
    rock = k.mat_noise("hill_rock", (0.18, 0.15, 0.14), (0.3, 0.25, 0.22), scale=0.05, rough=0.9, bump=0.4)
    hill = k.sphere("hill", 160, (20, 420, -40), rock, seg=48, scale=(1.4, 0.8, 1.0))
    k.displace(hill, strength=10, size=40, seed=3)
    k.tag(hill, "hill")
    k.tag(k.mountains((0, 520, 0), 900, 120, depth=40, m=rock, seed=5, name="far_ridges", peaks=9), "hill")
    # Dravidian gopuram: tapering stack of storeys with a barrel-vault crown
    st = k.mat_noise("gopuram_stone", (0.12, 0.1, 0.09), (0.22, 0.19, 0.16), scale=1.0, rough=0.85, bump=0.5)
    for gi, (gx, gy, s) in enumerate(((-6, 110, 1.0), (40, 160, 0.7))):
        P = [k.box(f"gop{gi}_base", (24 * s, 12 * s, 10 * s), (0, 0, 5 * s), st)]
        z = 10 * s
        for i in range(8):
            f = 1 - i / 10
            h = 4.2 * s
            P.append(k.box(f"gop{gi}_t{i}", (22 * s * f, 10 * s * f, h), (0, 0, z + h / 2), st))
            P.append(k.box(f"gop{gi}_c{i}", (23 * s * f, 11 * s * f, 0.5 * s), (0, 0, z + h), st))
            z += h
        P.append(k.cyl(f"gop{gi}_vault", 2.6 * s, 10 * s, (-5 * s, 0, z + 1.6 * s), st, rot=(0, 90, 0)))
        for j in range(5):
            P.append(k.cyl(f"gop{gi}_kal{j}", 0.35 * s, 2.4 * s, (-4 * s + j * 2 * s, 0, z + 3.6 * s), st, r2=0.05))
        g = k.join(P, f"gopuram{gi}")
        g.location = (gx, gy, 0)
        k.tag(g, "temple")
    # wind-whipped coconut palms near the camera (olive-black), all leaning the same way
    pm = k.mat_noise("palm_olive", (0.012, 0.014, 0.006), (0.04, 0.045, 0.02), scale=4, rough=0.5, bump=0.2)
    pa = []
    for i, (x, y, h, lean) in enumerate(((-7.5, 9, 15, 14), (-11, 16, 17, 18), (6.5, 7, 14, 22), (12, 14, 18, 16), (-3.8, 26, 12, 20),
                                         (17, 24, 16, 19), (-16, 28, 15, 15))):
        o = a4.palm(k, (x, y, 0), h=h, m=pm, lean=lean, seed=i, name=f"palm{i}")
        o.rotation_euler[2] = math.radians(rnd.uniform(-15, 15))
        pa.append(o)
    for i in range(40):
        pa.append(k.fern_card((rnd.uniform(-14, 14), rnd.uniform(4, 30), 0), size=rnd.uniform(1.2, 2.5), m=pm,
                              rot=(90, 0, rnd.uniform(0, 180)), seed=i, name=f"undergrowth{i}"))
    for o in pa:
        k.tag(o, "palms")
    # rain: thin pale diagonal streaks between the camera and the temple
    rain_m = k.emission("rain", (0.75, 0.7, 0.68), 0.9)
    R = []
    for i in range(900):
        x, y, z = rnd.uniform(-10, 10), rnd.uniform(3, 30), rnd.uniform(0, 16)
        R.append(k.cyl(f"rain{i}", 0.008, rnd.uniform(0.5, 1.0), (x, y, z), rain_m, seg=4, rot=(0, -14, 0), smooth=False))
    rj = k.join(R, "rain")
    rj.visible_shadow = False
    k.tag(rj, "rain")
    k.camera((0.5, -3.0, 0.7), (1, 60, 16), lens=24, dof_target=(0, 10, 3), fstop=8)
    k.post(mist=(12, 140, (0.52, 0.43, 0.4), 0.75), bloom=0.15, bloom_threshold=1.2, vignette=0.35, contrast=6, saturation=0.85)
