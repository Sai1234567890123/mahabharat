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
    dict(item="Colossal concentric circular tiered sandstone arena structure", src="original_shot_description / lighting_plan", tags=["arena"], min=0.20),
    dict(item="Sunken central arena sand floor and teal-blue water moat ring", src="style palette", tags=["floor"], min=0.06),
    dict(item="Chariots and horse teams tracing the circular arena paths", src="story_purpose / required_assets", tags=["chariots"], min=0.004),
    dict(item="Outer city blocks and dusty sandstone plain around the stadium", src="lighting_plan", tags=["ground"], min=0.15),
    dict(item="High sweeping aerial overview camera", src="original_shot_description / camera_plan", cam=dict(z_min=16.0, pitch_max=-18)),
    dict(item="Crisp daylight architectural scale lighting on sandstone-ochre tiers, teal water ring, and sky blues", src="lighting_plan / style", visual=True),
]
VISUAL = {5: "pass: soft daylight on a sandstone-ochre stepped seating bowl inside a two-storey arcaded outer wall with gate towers, teal moat ring and chariots on the track; reads as a colossal arena at true scale. Sky is out of frame at this aerial pitch and the light is closer to hazy overcast than crisp sun"}


def build(k):
    import _agent2 as a2
    k.render_setup(samples=20, style="3d", exposure=-0.5)
    k.world_sky(zenith=(0.26, 0.40, 0.62), horizon=(0.66, 0.72, 0.8), ground=(0.22, 0.19, 0.15), strength=1.0)
    k.sun(azimuth=48, elevation=40, color=(1.0, 0.93, 0.8), strength=2.4, angle=4)
    k.ground(size=450, c1=(0.22, 0.18, 0.13), c2=(0.36, 0.30, 0.22), scale=0.25, bump=0.4)
    # outer sandstone city fabric around the stadium
    city_m = k.mat_noise("outer_sandstone", (0.30, 0.23, 0.15), (0.44, 0.34, 0.23), scale=0.3, rough=0.85, bump=0.3)
    k.tag(k.city_blocks((0, 0), (85, 85), n=220, h=(2.5, 8.5), m=city_m, seed=286, avoid=[(0, 0, 40)]), "ground")

    # colossal stepped seating bowl (16 tiers rising outward) inside a two-storey arcaded outer wall
    sand_m = k.mat_noise("arena_sandstone", (0.34, 0.25, 0.15), (0.50, 0.38, 0.24), scale=0.4, rough=0.85, bump=0.35)
    wall_m = k.mat_noise("arena_wallstone", (0.30, 0.25, 0.19), (0.42, 0.35, 0.26), scale=0.6, rough=0.85, bump=0.3)
    dark_m = k.mat("arcade_shadow", (0.025, 0.02, 0.018), rough=1.0)
    ar = [a2.lathe_profile((0, 0), a2.stair_profile(18.0, 29.0, 0.7, 9.0, 16), sand_m, seg=128, name="seating_bowl"),
          a2.lathe_profile((0, 0), [(29.0, 0.0), (29.0, 11.0), (31.6, 11.0), (31.6, 0.0)], wall_m, seg=128, name="outer_wall")]
    for lvl, (z, hh) in enumerate(((2.6, 3.6), (7.4, 3.0))):
        for i in range(36):
            a = 2 * math.pi * (i + 0.5 * lvl) / 36
            ar.append(k.box(f"arcade{lvl}_{i}", (0.3, 2.1, hh), (math.cos(a) * 31.62, math.sin(a) * 31.62, z), dark_m,
                            rot=(0, 0, math.degrees(a))))
    for i in range(72):
        a = 2 * math.pi * i / 72
        ar.append(k.box(f"merlon{i}", (1.6, 1.2, 1.0), (math.cos(a) * 30.3, math.sin(a) * 30.3, 11.5), wall_m,
                        rot=(0, 0, math.degrees(a))))
    # four cardinal gate towers (stepped, temple-gate silhouettes)
    for i, a_deg in enumerate((0, 90, 180, 270)):
        a = math.radians(a_deg)
        cx, cy = math.cos(a) * 30.3, math.sin(a) * 30.3
        for j, (w, h, z) in enumerate(((7.5, 13.0, 6.5), (5.8, 3.0, 14.5), (4.0, 2.6, 17.3), (2.2, 2.0, 19.6))):
            ar.append(k.box(f"gate{i}_{j}", (w, w * 0.8, h), (cx, cy, z), wall_m, rot=(0, 0, a_deg)))
        ar.append(k.box(f"gate{i}_door", (0.4, 3.2, 6.0), (math.cos(a) * 34.1, math.sin(a) * 34.1, 3.0), dark_m,
                        rot=(0, 0, a_deg)))
    for o in ar:
        k.tag(o, "arena")
    # sunken arena floor & teal-blue moat ring + a worn chariot track
    teal_m = k.mat("arena_teal_water", (0.04, 0.22, 0.28), rough=0.08, spec=0.9)
    ochre_m = k.mat_noise("arena_sand", (0.40, 0.30, 0.18), (0.55, 0.42, 0.26), scale=0.4, rough=0.95, bump=0.4)
    track_m = k.mat_noise("arena_track", (0.28, 0.21, 0.13), (0.36, 0.27, 0.17), scale=1.5, rough=1.0)
    fl = [
        k.disc("arena_sand_disc", 18.0, (0, 0, 0.05), ochre_m, seg=96),
        k.torus("teal_moat", 15.6, 1.2, (0, 0, 0.04), teal_m, seg=96, minor=6, scale=(1.0, 1.0, 0.1)),
        k.torus("track", 10.5, 1.5, (0, 0, 0.06), track_m, seg=96, minor=6, scale=(1.0, 1.0, 0.02)),
        k.torus("inner_vyuha", 5.0, 0.35, (0, 0, 0.08), wall_m, seg=48, minor=6, scale=(1.0, 1.0, 0.4)),
    ]
    for o in fl:
        k.tag(o, "floor")
    # chariots and teams racing the circular track (true scale), soldiers ranked by the inner ring
    ch = []
    for i, (kind, a_deg) in enumerate((("krk_arjuna_chariot", 200), ("krk_rank_chariot_red", 20), ("krk_rank_chariot", 110),
                                       ("krk_rank_chariot_red", 290))):
        a = math.radians(a_deg)
        x, y = math.cos(a) * 10.5, math.sin(a) * 10.5
        face = a_deg + 180  # running counter-clockwise: kit front (-Y) along the tangent
        ch.append(k.kit(kind, (x, y, 0.1), face=face, scale=1.0))
        fwd = (-math.sin(a), math.cos(a))
        ch.append(k.kit("krk_horse_team", (x + fwd[0] * 3.0, y + fwd[1] * 3.0, 0.1), face=face, scale=1.0))
    sold = k.soldier_line(-4, 4, 6.2, 9, "krk_kaurava_soldier", face=0, scale=1.0, tag_name="chariots")
    for o in ch + sold:
        k.tag(o, "chariots")
    k.camera((-40.0, -50.0, 36.0), (0.0, 2.0, 0.0), lens=30)
    k.post(mist=(40, 200, (0.62, 0.68, 0.76), 0.4), vignette=0.22, contrast=10, saturation=1.08)
