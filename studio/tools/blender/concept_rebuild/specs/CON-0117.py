"""CON-0117 Swargarohini / Pandava Himalayan Exile Establishing Shot: Extreme wide aerial top-down nadir view of
a luminous teal-emerald glacial Himalayan river winding through dark slate gorges beside a stone Nagara temple ghat,
silt-amber sandbar, saffron-robed exile figures, and drifting valley mist."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Aerial Top-Down Himalayan Glacial River and Temple Ghat"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Stone Nagara temple spire and stepped ghat platform on riverbank", src="original_shot_description / required_assets", tags=["temple"], min=0.03),
    dict(item="Luminous emerald-teal glacial river winding across the gorge", src="lighting_plan / palette", tags=["river"], min=0.14),
    dict(item="Dark slate Himalayan rock gorge slopes with snow and moss accents", src="palette / style", tags=["gorge"], min=0.15),
    dict(item="River boulders with white water foam ripples", src="style vfx_elements", tags=["boulders"], min=0.008),
    dict(item="Low-lying valley mist drifting across slopes", src="style vfx_elements", tags=["mist"], min=0.015),
    dict(item="Extreme wide top-down nadir aerial drone framing", src="camera_plan / style", cam=dict(lens_max=35, z_min=35.0, pitch_max=-70.0)),
    dict(item="Cool high-altitude overcast daylight with luminous teal-emerald water and saffron accents", src="lighting_plan / palette", visual=True),
]
VISUAL = {
    6: "pending: ready for L4 render",
}


def build(k):
    import random
    import _agent2 as A

    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.35, 0.48, 0.62), horizon=(0.6, 0.68, 0.74), ground=(0.2, 0.25, 0.28), strength=1.0)
    k.sun(azimuth=45, elevation=58, color=(0.88, 0.94, 1.0), strength=3.2, angle=14.0)

    # Gorge terrain base: dark slate rock with moss-green & silt-amber banks
    k.ground(size=300, c1=(0.12, 0.14, 0.16), c2=(0.22, 0.25, 0.22), scale=0.35, rough=0.9, bump=0.6)
    slate_m = k.mat_noise("slate_gorge", (0.11, 0.13, 0.16), (0.24, 0.26, 0.28), scale=0.4, rough=0.88, bump=0.7)
    moss_m = k.mat_noise("moss_slope", (0.1, 0.18, 0.1), (0.2, 0.28, 0.14), scale=0.6, rough=0.9, bump=0.5)
    snow_m = k.mat_noise("snow_patch", (0.82, 0.88, 0.94), (0.96, 0.98, 1.0), scale=0.8, rough=0.6, bump=0.2)
    silt_m = k.mat_noise("silt_amber", (0.48, 0.36, 0.2), (0.62, 0.46, 0.26), scale=0.8, rough=0.85, bump=0.3)

    GR = [
        A.cliff_wall((-28.0, 4.0, 12.0), size=(24, 80, 24), m=slate_m, seed=1, name="gorgeL", strength=3.5, noise=5.0),
        A.cliff_wall((28.0, 4.0, 13.0), size=(24, 80, 26), m=slate_m, seed=2, name="gorgeR", strength=3.8, noise=5.0),
        k.box("moss_bankL", (14.0, 70.0, 1.4), (-16.0, 4.0, 0.6), moss_m, rot=(0, 8, 0)),
        k.box("moss_bankR", (14.0, 70.0, 1.4), (17.0, 4.0, 0.7), moss_m, rot=(0, -10, 0)),
        k.box("snow_ridgeL", (12.0, 45.0, 2.0), (-26.0, 8.0, 23.0), snow_m, rot=(0, 12, 0)),
        k.box("snow_ridgeR", (12.0, 45.0, 2.0), (26.0, 0.0, 24.5), snow_m, rot=(0, -12, 0)),
        k.box("silt_bar", (7.5, 22.0, 0.35), (8.5, -5.0, 0.18), silt_m, rot=(0, 0, -14)),
    ]
    for o in GR:
        k.tag(o, "gorge")

    # Luminous emerald-teal glacial river winding S-curve along Y
    river_m = k.mat_noise("glacial_teal", (0.04, 0.36, 0.38), (0.09, 0.56, 0.5), scale=0.65, rough=0.08, bump=0.14)
    river_pts = [(math.sin(y * 0.08) * 3.8, y, 0.15) for y in range(-45, 55, 5)]
    rv = k.ribbon("glacial_river", river_pts, [17.0] * len(river_pts), river_m, up=(0, 0, 1))
    k.tag(rv, "river")

    # Stone Nagara temple ghat complex on left riverbank (large enough to read from 52m nadir)
    stone_m = k.mat_noise("temple_stone", (0.28, 0.27, 0.25), (0.42, 0.4, 0.36), scale=1.0, rough=0.82, bump=0.4)
    terracotta = k.mat("terracotta_roof", (0.68, 0.26, 0.12), rough=0.65)
    saffron_m = k.mat("saffron_exile", (0.95, 0.46, 0.06), rough=0.6)
    TM = [
        k.box("ghat_courtyard", (16.0, 18.0, 1.4), (-11.5, 2.0, 0.7), stone_m),
        k.spire((-13.5, 4.0, 1.4), h=14.0, r=3.6, m=stone_m, tiers=8, name="nagara_spire"),
        k.box("mandapa_roof", (6.5, 6.5, 1.2), (-9.0, 4.0, 5.2), terracotta),
        k.pillar((-6.5, 1.5, 1.4), h=3.6, r=0.35, m=stone_m, bands=4, name="gp1"),
        k.pillar((-6.5, 6.5, 1.4), h=3.6, r=0.35, m=stone_m, bands=4, name="gp2"),
    ]
    for s in range(6):
        TM.append(k.box(f"ghat_step{s}", (2.4, 15.0, 0.24), (-4.0 + s * 0.85, 2.0, 1.2 - s * 0.19), stone_m))
    # Tiny saffron-robed Pandava exile figures on the ghat steps
    for i, (px, py, pz) in enumerate([(-6.0, 1.2, 1.5), (-5.2, 2.1, 1.45), (-6.3, 3.0, 1.5), (-3.2, 2.5, 0.9)]):
        TM.append(k.cyl(f"pilgrim{i}", 0.38, 1.7, (px, py, pz), saffron_m, seg=10, r2=0.26))
    for o in TM:
        k.tag(o, "temple")

    # River boulders & white foam rings
    rnd = random.Random(117)
    foam_m = k.mat("river_foam", (0.86, 0.94, 0.94), rough=0.45, emit=(0.8, 0.92, 0.92), emit_strength=0.4)
    BL = []
    for i in range(18):
        bx = math.sin(i * 0.7) * 5.2 + rnd.uniform(-2.5, 2.5)
        by = -20.0 + i * 2.6 + rnd.uniform(-1.0, 1.0)
        br = rnd.uniform(0.65, 1.5)
        BL.append(k.sphere(f"boulder{i}", br, (bx, by, 0.25), slate_m, seg=10, scale=(1.2, 0.9, 0.6)))
        BL.append(k.torus(f"foam{i}", br * 1.25, 0.14, (bx, by, 0.18), foam_m, seg=20, minor=4))
    bj = k.join(BL, "boulders")
    k.tag(bj, "boulders")

    # Drifting low-lying Himalayan valley mist cards
    M = [
        A.haze_card("mist1", (-12.0, -8.0, 6.5), (22.0, 16.0), color=(0.78, 0.86, 0.9), alpha=0.22, rot=(0, 0, 12), strength=0.8),
        A.haze_card("mist2", (11.0, 10.0, 7.5), (24.0, 18.0), color=(0.76, 0.85, 0.9), alpha=0.22, rot=(0, 0, -10), strength=0.8),
        A.haze_card("mist3", (2.0, 20.0, 5.0), (26.0, 14.0), color=(0.8, 0.88, 0.92), alpha=0.18, rot=(0, 0, 5), strength=0.8),
    ]
    for o in M:
        k.tag(o, "mist")

    k.camera((0.0, -4.0, 52.0), (0.0, 2.0, 0.0), lens=28)
    k.post(mist=(30, 140, (0.56, 0.68, 0.75), 0.32), contrast=8, saturation=1.12, vignette=0.18)
