"""CON-0281 Quiet palace-chamber musical interlude (Gandhari / Kunti chambers, Indraprastha court): full-body seated
musician cradling a wooden lute in a dark walnut hall lit by warm paper lanterns and candlelight pools against cool
midnight-blue lattice shadows. No female rig exists: the sculpted seated figure in peach-saffron silk stands in."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Palace Chamber Interlude: Seated Musician with Lute in Lantern Light"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Seated figure in peach-saffron silk and crimson collar/obi inside the chamber", src="original_shot_description / lighting_plan", tags=["musician"], min=0.06, where="center"),
    dict(item="Wooden biwa/veena lute cradled across the musician's lap", src="original_shot_description", tags=["lute"], min=0.015),
    dict(item="Warm glowing paper lanterns and candle pools", src="lighting_plan", tags=["lanterns"], min=0.012),
    dict(item="Dark walnut wooden palace hall with floorboards and lattice screens", src="original_shot_description / lighting_plan", tags=["hall"], min=0.30),
    dict(item="Gentle meditative eye-level camera", src="camera_plan", cam=dict(z_max=1.4)),
    dict(item="Warm paper-lantern amber illuminating peach-saffron silk against dark walnut timber and cool midnight-blue shadows", src="lighting_plan", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import _agent4 as a4
    k.render_setup(samples=24, style="photoreal", exposure=0.15)
    k.world_sky(zenith=(0.015, 0.03, 0.08), horizon=(0.04, 0.08, 0.2), ground=(0.01, 0.02, 0.05), strength=1.0)
    # dark walnut hall: floorboards, pillars, rear screen with lattice & cool midnight indigo behind
    walnut_m = k.mat_noise("dark_walnut", (0.045, 0.022, 0.012), (0.09, 0.048, 0.025), scale=2.5, rough=0.32, bump=0.25)
    floor_m = k.mat_noise("walnut_floor", (0.055, 0.028, 0.015), (0.11, 0.058, 0.03), scale=1.8, rough=0.22, bump=0.2)
    lattice_m = a4.jali_mat("chamber_lattice", color=(0.08, 0.045, 0.025), scale=5.0, hole=0.35, rough=0.7)
    shoji_m = k.mat("paper_screen", (0.75, 0.62, 0.44), rough=0.8, emit=(0.08, 0.14, 0.32), emit_strength=0.45)
    hall = [
        k.plane("chamber_floor", 14, 14, (0, 2, 0), floor_m),
        k.box("back_screen", (9.5, 0.1, 4.5), (0, 3.4, 2.25), shoji_m),
        k.box("lattice_frame", (6.5, 0.15, 4.2), (0, 3.2, 2.1), lattice_m),
        k.box("side_wall_l", (0.4, 10.0, 4.8), (-4.2, 1.5, 2.4), walnut_m),
        k.box("side_wall_r", (0.4, 10.0, 4.8), (4.2, 1.5, 2.4), walnut_m),
        k.box("ceiling_beam", (10.0, 1.2, 0.5), (0, 2.2, 4.3), walnut_m),
        k.pillar((-2.6, 2.8, 0), h=4.2, r=0.22, m=walnut_m, bands=3, name="ch_pil_l"),
        k.pillar((2.6, 2.8, 0), h=4.2, r=0.22, m=walnut_m, bands=3, name="ch_pil_r"),
    ]
    for o in hall:
        k.tag(o, "hall")
    # warm glowing paper lanterns
    lan_m = k.emission("lantern_paper", (1.0, 0.64, 0.24), 5.5)
    rim_m = k.mat("lantern_wood", (0.05, 0.025, 0.015), rough=0.6)
    lans = [
        k.sphere("lantern_l", 0.26, (-1.65, 0.8, 0.38), lan_m, seg=20, scale=(1.0, 1.0, 1.35)),
        k.torus("lan_cap_l", 0.16, 0.025, (-1.65, 0.8, 0.72), rim_m, seg=20, minor=6),
        k.sphere("lantern_hang", 0.22, (1.55, 1.6, 2.05), lan_m, seg=20, scale=(1.0, 1.0, 1.25)),
        k.cyl("lan_cord", 0.008, 1.9, (1.55, 1.6, 2.3), rim_m, seg=6),
    ]
    for o in lans:
        k.tag(o, "lanterns")
    # seated palace musician in peach-saffron silk & crimson collar/obi (sage builder adapted for seated silk figure)
    skin_m = k.mat("warm_skin", (0.58, 0.34, 0.22), rough=0.45)
    silk_m = k.mat_noise("peach_saffron", (0.85, 0.45, 0.22), (0.98, 0.62, 0.34), scale=4.0, rough=0.55)
    crim_m = k.mat("crimson_obi", (0.48, 0.04, 0.05), rough=0.6)
    mus = a4.sage(k, (0.0, 0.45, 0.0), face=-10, seated=True, skin=skin_m, cloth=silk_m, beard=False, look_up=-6, palms=False, scale=1.08, name="musician")
    # add crimson silk collar, obi sash & flowing sleeves
    obi = k.torus("crimson_obi", 0.22, 0.048, (0.0, 0.45, 0.46), crim_m, seg=24, minor=8, scale=(1.05, 0.9, 1.4))
    slv_l = k.cyl("sleeve_l", 0.09, 0.46, (-0.24, 0.4, 0.82), silk_m, seg=12, r2=0.14, rot=(38, 18, 0))
    slv_r = k.cyl("sleeve_r", 0.09, 0.46, (0.24, 0.4, 0.82), silk_m, seg=12, r2=0.14, rot=(42, -26, 0))
    for o in (mus, obi, slv_l, slv_r):
        k.tag(o, "musician")
    # wooden biwa / veena lute cradled across lap
    lute_m = k.mat_noise("lute_wood", (0.28, 0.13, 0.05), (0.48, 0.24, 0.09), scale=6.0, rough=0.3, bump=0.2)
    str_m = k.mat("lute_strings", (0.88, 0.78, 0.55), rough=0.3, metal=0.8)
    lute = [
        k.sphere("lute_body", 0.24, (0.14, 0.16, 0.56), lute_m, seg=20, scale=(1.25, 0.45, 0.95)),
        k.cyl("lute_neck", 0.032, 0.62, (0.02, 0.16, 0.64), lute_m, seg=10, r2=0.022, rot=(0, 62, -12)),
        k.box("lute_pegbox", (0.06, 0.04, 0.14), (-0.52, 0.05, 0.94), lute_m, rot=(0, 48, -12)),
        k.ribbon("lute_str", [(0.24, 0.05, 0.54), (-0.48, 0.04, 0.91)], [0.045, 0.025], str_m, up=(0, 1, 0)),
    ]
    for o in lute:
        k.tag(o, "lute")
    k.light("POINT", (-1.55, 0.65, 0.42), color=(1.0, 0.65, 0.24), energy=260, size=0.35)
    k.light("POINT", (1.45, 1.5, 2.0), color=(1.0, 0.68, 0.28), energy=220, size=0.4)
    k.light("AREA", (0.0, 3.0, 2.8), color=(0.22, 0.42, 0.85), energy=140, size=4.0, target=(0.0, 0.45, 0.75))
    k.camera((0.18, -3.05, 0.96), (0.0, 0.55, 0.74), lens=42, dof_target=(0.0, 0.45, 0.78), fstop=4.0)
    k.post(mist=(6, 28, (0.04, 0.06, 0.14), 0.35), bloom=0.45, bloom_threshold=1.1, vignette=0.35, contrast=10, saturation=1.12)
