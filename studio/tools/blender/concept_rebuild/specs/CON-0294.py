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
VISUAL = {5: "partial: blazing low gold sun sits behind the spires and the city reads as misty bronze silhouettes; the saffron cloak renders as a thin rim-lit streak rather than a full fluttering cloak, and the river is only a faint gleam"}


def build(k):
    import bpy
    import _agent4 as a4
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.16, 0.1, 0.16), horizon=(1.0, 0.5, 0.14), ground=(0.16, 0.08, 0.05), strength=1.1,
                sun_dir=(0.0, 0.98, 0.06), sun_color=(1.0, 0.72, 0.3), sun_glow=3.0, glow_size=0.012)
    k.sun(azimuth=180, elevation=6, color=(1.0, 0.62, 0.22), strength=4.0, angle=4)
    # foreground rocky cliff ledge (bottom + right), dense displaced rock mass, top at z ~0
    cliff_m = k.mat_noise("cliff_rock", (0.09, 0.05, 0.035), (0.24, 0.13, 0.08), scale=0.4, rough=0.9, bump=0.7)
    ledge = a4.rock_mass(k, "fg_ledge", (2.5, 1.0, -3.0), (7.5, 5.0, 3.2), cliff_m, disp=0.5, size=1.5, seed=294, flat_top=0.9)
    crag = a4.rock_mass(k, "cliff_crag", (6.5, 4.0, -2.0), (3.0, 3.0, 3.0), cliff_m, disp=0.7, size=1.2, seed=295)
    for o in (ledge, crag):
        k.tag(o, "cliff")
    # river in the valley far below
    river_m = k.mat("sunset_river", (0.3, 0.2, 0.12), rough=0.06, spec=0.95)
    k.tag(k.plane("valley_river", 300, 16, (0, 57, -23.9), river_m, rot=(0, 0, -5)), "river")
    k.tag(k.plane("valley_river2", 14, 200, (-62, 90, -23.9), river_m, rot=(0, 0, 25)), "river")
    k.box("valley_floor", (400, 400, 1.0), (0, 150, -25.0), k.mat("valley", (0.12, 0.07, 0.04), rough=0.9))
    # sprawling temple spire city across the valley
    city_m = k.mat_noise("city_bronze", (0.14, 0.08, 0.05), (0.32, 0.19, 0.11), scale=0.35, rough=0.75, bump=0.4)
    city = [k.box("city_terrace", (150, 70, 6.0), (-10, 100, -22.0), city_m),
            k.city_blocks((-10, 100), (60, 28), n=260, h=(3.0, 9.0), m=city_m, seed=294)]
    city[1].location.z = -19.0
    spires = [(-40, 92, 22, 4.5), (-22, 100, 32, 6), (-6, 88, 25, 5), (8, 104, 38, 7), (24, 94, 26, 5), (40, 110, 22, 4.5),
              (-30, 120, 20, 4.5), (16, 124, 24, 4.5), (-55, 112, 16, 3.5)]
    for i, (sx, sy, h, r) in enumerate(spires):
        city.append(k.spire((sx, sy, -19.0), h=h, r=r, m=city_m, tiers=8, name=f"city_spire{i}"))
    city.append(a4.pyramid_roof(k, (-14, 84, -19.0), base=12, h=15.0, tiers=8, m=city_m, name="dravida_mandapa"))
    city.append(a4.gopuram(k, (30, 82, -19.0), 0.6, city_m, storeys=6, name="dravida_gopuram"))
    for o in city:
        k.tag(o, "city")
    # cloaked staff-bearer, back three-quarter, right midground on the ledge
    tr = k.hero("arjuna", (2.3, 1.8, -0.1), 165, "stand", scale=1.0, tag_name="traveler")
    cloak_m = k.mat("saffron_crimson_cloak", (0.75, 0.13, 0.03), rough=0.6)
    cloak = k.ribbon("flutter_cloak", [(2.3, 1.92, 1.5), (1.85, 2.2, 1.05), (1.3, 2.5, 0.6)], [0.5, 0.6, 0.35], cloak_m, up=(0, 0, 1))
    staff = k.cyl("travel_staff", 0.03, 2.1, (2.72, 1.65, -0.1), k.mat("staff_wood", (0.18, 0.1, 0.05)), seg=8, rot=(6, -8, 0))
    for o in (cloak, staff):
        k.tag(o, "traveler")
    # warm rim on the traveler from the sun side
    k.light("SPOT", (3.0, 9.0, 3.0), color=(1.0, 0.6, 0.25), energy=3000, size=1.0, target=(2.3, 1.8, 1.0), spot=40)
    k.camera((0.4, -3.4, 2.5), (0.0, 60.0, -14.0), lens=28)
    k.post(kuwahara=4, mist=(25, 160, (0.9, 0.5, 0.2), 0.5), bloom=0.6, bloom_threshold=1.0,
           vignette=0.3, contrast=10, saturation=1.15)
