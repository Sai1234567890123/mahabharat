"""CON-0294 Vanaparva exile / Dwaraka-Indraprastha sunset arrival: wide heroic back-three-quarter cliffside
establishing shot with a cloaked staff-bearer in right-midground overlooking a sprawling riverine Nagara/Dravida
temple spire city against a blazing low-horizon sunset."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Sunset Cliff Arrival: Cloaked Traveler Overlooking Riverine Temple City"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Cloaked staff-bearer standing on the cliff in the right midground", src="original_shot_description", tags=["traveler"], min=0.03, where="right"),
    dict(item="Sprawling Nagara and Dravida temple spire city across the valley", src="original_shot_description", tags=["city"], min=0.10),
    dict(item="Sunlit river winding beside the temple city", src="original_shot_description", tags=["river"], min=0.05),
    dict(item="Foreground rocky cliff ledge anchoring the traveler", src="camera_plan", tags=["cliff"], min=0.12, where="bottom"),
    dict(item="Wide heroic over-the-cliff establishing lens", src="camera_plan", cam=dict(lens_max=32)),
    dict(item="Blazing low-horizon solar-gold sunset wrapping fluttering saffron-crimson cloak and misty bronze city silhouettes", src="lighting_plan", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(294)
    k.render_setup(samples=20, style="painterly", exposure=0.05)
    k.world_sky(zenith=(0.14, 0.12, 0.2), horizon=(0.98, 0.6, 0.18), ground=(0.16, 0.1, 0.06), strength=1.35,
                sun_dir=(0.0, 0.96, 0.14), sun_color=(1.0, 0.78, 0.32), sun_glow=2.4, glow_size=0.45)
    k.sun(azimuth=180, elevation=9, color=(1.0, 0.72, 0.26), strength=4.5, angle=5)
    # foreground rocky cliff ledge (right & bottom)
    cliff_m = k.mat_noise("cliff_rock", (0.08, 0.055, 0.04), (0.2, 0.14, 0.09), scale=0.4, rough=0.88, bump=0.7)
    cliffs = [
        k.box("fg_ledge", (16.0, 9.0, 4.0), (2.0, 0.5, -1.6), cliff_m),
        k.box("cliff_drop", (14.0, 8.0, 8.0), (3.5, 4.5, -4.2), cliff_m),
    ]
    for o in cliffs:
        k.displace(o, strength=0.4, size=1.2, seed=294)
        k.tag(o, "cliff")
    # winding river below in the valley
    river_m = k.mat("sunset_river", (0.18, 0.14, 0.12), rough=0.08, spec=0.95)
    k.tag(k.plane("valley_river", 260, 260, (0, 65, -7.5), river_m), "river")
    # sprawling riverine temple spire city across the valley (y=36..75)
    city_m = k.mat_noise("city_bronze", (0.14, 0.09, 0.06), (0.34, 0.22, 0.13), scale=0.35, rough=0.75, bump=0.4)
    city = [
        k.box("city_terrace", (68, 36, 4.0), (-4, 52, -5.8), city_m),
        k.city_blocks((-6, 52), (28, 16), n=120, h=(2.0, 5.5), m=city_m, seed=294),
    ]
    for i, (sx, sy, h, r) in enumerate([(-16, 46, 18, 3.2), (-6, 50, 24, 4.2), (4, 48, 16, 2.8), (-11, 56, 20, 3.5), (10, 54, 15, 2.6)]):
        city.append(k.spire((sx, sy, -3.8), h=h, r=r, m=city_m, tiers=8, name=f"city_spire{i}"))
    city.append(a4.pyramid_roof(k, (-1, 44, -3.8), base=8.5, h=11.0, tiers=8, m=city_m, name="dravida_mandapa"))
    for o in city:
        k.tag(o, "city")
    # cloaked staff-bearer in right-midground overlooking the city
    tr = k.hero("arjuna", (2.1, 1.8, 0.4), 155, "stand", scale=1.04, tag_name="traveler")
    cloak_m = k.mat("saffron_crimson_cloak", (0.72, 0.14, 0.04), rough=0.65)
    cloak = k.ribbon("flutter_cloak", [(2.1, 1.9, 1.85), (1.35, 2.4, 1.65), (0.55, 2.9, 1.35)], [0.35, 0.55, 0.18], cloak_m, up=(0, 0, 1))
    staff = k.cyl("travel_staff", 0.025, 2.15, (2.48, 1.55, 0.4), k.mat("staff_wood", (0.18, 0.1, 0.05)), seg=8, rot=(6, -8, 0))
    for o in (cloak, staff):
        k.tag(o, "traveler")
    k.light("AREA", (0.0, 24.0, 10.0), color=(1.0, 0.72, 0.28), energy=15000, size=12.0, target=(2.1, 1.8, 1.5))
    k.camera((-1.4, -3.2, 2.25), (0.0, 42.0, 3.0), lens=26)
    k.post(kuwahara=4, mist=(18, 110, (0.88, 0.52, 0.22), 0.55), bloom=0.65, bloom_threshold=1.0,
           vignette=0.32, contrast=10, saturation=1.15)
