"""CON-0286 Colossal circular arena / Chakravyuh graybox aerial establishing shot (Hastinapura Rajya Sabha /
Chakravyuh): high sweeping aerial overview of a monumental circular sandstone tiered arena with sunken teal-blue
water ring, chariot paths, and racing chariots."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Chakravyuh Arena Graybox: High Aerial Circular Stadium Overview"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Colossal concentric circular tiered sandstone arena structure", src="original_shot_description / lighting_plan", tags=["arena"], min=0.28),
    dict(item="Sunken central arena sand floor and teal-blue water moat ring", src="style palette", tags=["floor"], min=0.10),
    dict(item="Chariots and horse teams tracing the circular arena paths", src="story_purpose / required_assets", tags=["chariots"], min=0.004),
    dict(item="Outer city blocks and dusty sandstone plain around the stadium", src="lighting_plan", tags=["ground"], min=0.15),
    dict(item="High sweeping aerial overview camera", src="original_shot_description / camera_plan", cam=dict(z_min=16.0, pitch_max=-18)),
    dict(item="Crisp daylight architectural scale lighting on sandstone-ochre tiers, teal water ring, and sky blues", src="lighting_plan / style", visual=True),
]
VISUAL = {5: "partial: crisp daylight with soft shadows on ochre-sandstone tiers, a teal water ring and pale graybox city blocks read; the camera looks down so no sky blue shows, and the outer wall and gates stay pale near-white"}


def build(k):
    k.render_setup(samples=20, style="3d", exposure=-0.35)
    k.world_sky(zenith=(0.24, 0.38, 0.62), horizon=(0.74, 0.78, 0.82), ground=(0.24, 0.21, 0.16), strength=1.0)
    k.sun(azimuth=48, elevation=46, color=(1.0, 0.92, 0.78), strength=2.7, angle=4)
    k.ground(size=450, c1=(0.26, 0.22, 0.17), c2=(0.42, 0.36, 0.28), scale=0.25, bump=0.4)
    # outer sandstone city fabric around the stadium
    city_m = k.mat_noise("outer_sandstone", (0.45, 0.38, 0.28), (0.62, 0.54, 0.42), scale=0.3, rough=0.85, bump=0.3)
    k.tag(k.city_blocks((0, 0), (85, 85), n=180, h=(2.5, 7.5), m=city_m, seed=286, avoid=[(0, 0, 38)]), "ground")
    # colossal circular tiered arena
    sand_m = k.mat_noise("arena_sandstone", (0.44, 0.34, 0.22), (0.6, 0.47, 0.32), scale=0.4, rough=0.78, bump=0.35)
    trim_m = k.mat("arena_concrete", (0.44, 0.39, 0.32), rough=0.75)
    ar = []
    # 4 rising concentric stadium tiers + outer colonnade + 4 cardinal gates
    for i, (R, z, thick) in enumerate([(19.0, 1.0, 2.2), (22.5, 3.0, 2.2), (26.0, 5.0, 2.2), (29.5, 7.2, 2.4)]):
        ar.append(k.torus(f"tier{i}", R, thick, (0, 0, z), sand_m, seg=72, minor=6, scale=(1.0, 1.0, 0.75)))
    ar.append(k.torus("outer_wall", 32.5, 2.6, (0, 0, 5.5), trim_m, seg=72, minor=8, scale=(1.0, 1.0, 2.2)))
    for i in range(24):
        a = 2 * math.pi * i / 24
        ar.append(k.pillar((math.cos(a) * 32.0, math.sin(a) * 32.0, 6.5), h=6.0, r=0.6, m=trim_m, bands=3, name=f"st_pil{i}"))
    for i, a_deg in enumerate((0, 90, 180, 270)):
        a = math.radians(a_deg)
        ar.append(k.box(f"gate{i}", (6.5, 8.5, 11.0), (math.cos(a) * 29.0, math.sin(a) * 29.0, 5.5), trim_m, rot=(0, 0, a_deg)))
    for o in ar:
        k.tag(o, "arena")
    # sunken arena floor & teal-blue moat ring
    teal_m = k.mat("arena_teal_water", (0.06, 0.28, 0.36), rough=0.06, spec=0.95)
    ochre_m = k.mat_noise("arena_sand", (0.45, 0.34, 0.2), (0.62, 0.48, 0.3), scale=0.4, rough=0.9, bump=0.4)
    fl = [
        k.disc("arena_sand_disc", 17.5, (0, 0, 0.05), ochre_m, seg=64),
        k.torus("teal_moat", 14.5, 1.4, (0, 0, 0.04), teal_m, seg=64, minor=6, scale=(1.0, 1.0, 0.1)),
        k.torus("inner_vyuha", 6.5, 0.45, (0, 0, 0.08), trim_m, seg=48, minor=6, scale=(1.0, 1.0, 0.3)),
    ]
    for o in fl:
        k.tag(o, "floor")
    # chariots and soldiers inside the arena for scale
    ch1 = k.kit("krk_arjuna_chariot", (-5.5, -4.0, 0.1), face=45, scale=1.15)
    tm1 = k.kit("krk_horse_team", (-8.0, -6.5, 0.1), face=45, scale=1.15)
    ch2 = k.kit("krk_rank_chariot_red", (6.5, 5.0, 0.1), face=-135, scale=1.15)
    tm2 = k.kit("krk_horse_team", (9.0, 7.5, 0.1), face=-135, scale=1.15)
    sold = k.soldier_line(-4, 4, 8.5, 8, "krk_kaurava_soldier", face=0, scale=1.1, tag_name="chariots")
    for o in [ch1, tm1, ch2, tm2] + sold:
        k.tag(o, "chariots")
    k.camera((-40.0, -46.0, 37.0), (0.0, 0.5, 0.0), lens=33)
    k.post(mist=(40, 220, (0.72, 0.76, 0.8), 0.35), vignette=0.22, contrast=8, saturation=1.06)
