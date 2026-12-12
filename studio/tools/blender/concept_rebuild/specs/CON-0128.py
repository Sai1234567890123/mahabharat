"""CON-0128 Volumetric fog & overgrown stone-staircase depth for Vanaparva ashram / Indrakila Shiva shrine.
Wide symmetrical establishing shot looking up mossy stone temple stairs through guardian dvarapala statues and an
ornate stone gate toward a tiered Nagara temple spire framed by gnarled forest trees and misty god-rays."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Overgrown Forest Shrine Staircase and Misty Temple Gate"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Mossy stone temple staircase ascending symmetrically up the center", src="original_shot_description", tags=["stairs"], min=0.06, where="lower_third"),
    dict(item="Colossal stone guardian dvarapala statues flanking the stairs", src="camera_plan", tags=["guardians"], min=0.04),
    dict(item="Carved stone temple gate pillars and pointed arch", src="original_shot_description / required_assets", tags=["gate"], min=0.05),
    dict(item="Tiered Nagara pagoda spire rising beyond the gate", src="original_shot_description / required_assets", tags=["temple"], min=0.03),
    dict(item="Overgrown banyan trees, roots, and ferns framing cliffs", src="required_assets / style", tags=["forest"], min=0.12),
    dict(item="Misty volumetric-look god-rays and sage-grey atmospheric fog", src="lighting_plan / vfx_elements", tags=["fog"], min=0.03),
    dict(item="Low-angle symmetrical establishing push-in up the staircase", src="camera_plan", cam=dict(lens_max=32, z_max=1.8, pitch_min=6)),
    dict(item="Sage green moss, weathered stone, and misty pale overcast backlight", src="lighting_plan / palette", visual=True),
]
VISUAL = {
    7: "pending: ready for L4 render",
}


def build(k):
    import _agent2 as A

    k.render_setup(samples=20, style="3d", exposure=0.05)
    k.world_sky(zenith=(0.45, 0.54, 0.56), horizon=(0.74, 0.8, 0.78), ground=(0.14, 0.18, 0.14), strength=1.1,
                sun_dir=(0.0, 1.0, 0.35), sun_color=(0.95, 0.98, 0.92), sun_glow=1.8, glow_size=0.22)
    k.sun(azimuth=180, elevation=32, color=(0.96, 0.98, 0.9), strength=3.6, angle=6.0)

    k.ground(size=300, c1=(0.12, 0.18, 0.1), c2=(0.24, 0.32, 0.18), scale=0.5, rough=0.9, bump=0.5)

    moss_st = k.mat_noise("mossy_stone", (0.22, 0.25, 0.2), (0.34, 0.4, 0.26), scale=0.8, rough=0.85, bump=0.6)
    weathered = k.mat_noise("weathered_stone", (0.26, 0.26, 0.25), (0.42, 0.41, 0.38), scale=1.0, rough=0.8, bump=0.5)

    # Mossy stone staircase rising along +Y
    ST = []
    for i in range(18):
        y = -1.5 + i * 0.85
        z = i * 0.24
        ST.append(k.box(f"step{i}", (6.8, 1.0, 0.32), (0.0, y, z), moss_st))
    ST.append(k.box("courtyard", (16.0, 18.0, 0.6), (0.0, 19.0, 4.1), moss_st))
    for side in (-1, 1):
        ST.append(k.box(f"balustrade{side}", (0.7, 15.5, 1.6), (side * 3.7, 5.5, 2.2), moss_st, rot=(-15.5, 0, 0)))
    for o in ST:
        k.tag(o, "stairs")

    # Guardian dvarapala statues flanking the stairs
    gL = k.guardian_statue((-4.6, 4.5, 1.2), h=7.5, m=weathered, face=-25, weapon="gada", name="guardL")
    gR = k.guardian_statue((4.6, 4.5, 1.2), h=7.5, m=weathered, face=25, weapon="gada", name="guardR")
    for o in (gL, gR):
        k.tag(o, "guardians")

    # Temple gateway pillars & pointed arch at top of stairs
    GT = [
        k.pillar((-3.2, 12.0, 4.0), h=7.0, r=0.55, m=weathered, bands=5, name="gate_pL"),
        k.pillar((3.2, 12.0, 4.0), h=7.0, r=0.55, m=weathered, bands=5, name="gate_pR"),
        k.arch((-3.2, 12.0, 11.4), (3.2, 12.0, 11.4), rise=2.6, thick=0.75, m=weathered, name="gate_arch", pointed=0.8),
        k.box("gate_lintel", (8.8, 1.4, 1.2), (0.0, 12.0, 14.2), weathered),
    ]
    for o in GT:
        k.tag(o, "gate")

    # Tiered Nagara temple spire rising beyond the gate
    sp = k.spire((0.0, 22.0, 4.4), h=18.0, r=3.8, m=weathered, tiers=9, name="shrine_spire")
    k.tag(sp, "temple")

    # Overgrown banyan trees, cliffs, and foreground ferns
    bark = k.mat_noise("old_bark", (0.18, 0.14, 0.1), (0.28, 0.22, 0.15), scale=1.2, rough=0.9, bump=0.6)
    sage_leaf = k.mat_noise("sage_canopy", (0.14, 0.28, 0.14), (0.28, 0.44, 0.22), scale=0.8, rough=0.8, bump=0.4)
    FR = [
        A.cliff_wall((-13.0, 12.0, 8.0), size=(9, 26, 20), m=moss_st, seed=1, name="cliffL", strength=2.2, noise=3.5),
        A.cliff_wall((13.0, 12.0, 8.0), size=(9, 26, 20), m=moss_st, seed=2, name="cliffR", strength=2.2, noise=3.5),
    ]
    for loc, sd in [((-6.5, 1.5, 0), 1), ((6.5, 1.5, 0), 2), ((-7.2, 14.0, 3.8), 3), ((7.2, 14.0, 3.8), 4)]:
        t, c = k.tree(loc, h=12.5, trunk_r=0.85, canopy_r=6.8, bark=bark, leaf=sage_leaf, seed=sd, roots=18, name=f"ft_{sd}")
        FR += [t, c]
    FR.append(k.fern_card((-3.6, -4.5, 0.0), size=2.4, m=sage_leaf, rot=(82, 0, 22), seed=3, name="ff_l"))
    FR.append(k.fern_card((3.6, -4.5, 0.0), size=2.4, m=sage_leaf, rot=(82, 0, -22), seed=4, name="ff_r"))
    for o in FR:
        k.tag(o, "forest")

    # Misty god-rays and fog cards
    rays = k.light_rays((0.0, 24.0, 22.0), (0.0, 2.0, 1.5), n=10, length=28, spread=8.0, width=(0.8, 2.4),
                        color=(0.88, 0.95, 0.92), strength=2.8, seed=128)
    hz1 = A.haze_card("fog1", (0.0, 9.5, 5.5), (22.0, 12.0), color=(0.7, 0.78, 0.76), alpha=0.22, rot=(90, 0, 0), strength=0.85)
    hz2 = A.haze_card("fog2", (0.0, 17.5, 7.5), (28.0, 16.0), color=(0.74, 0.82, 0.8), alpha=0.28, rot=(90, 0, 0), strength=0.9)
    for o in rays + [hz1, hz2]:
        k.tag(o, "fog")

    k.light("AREA", (0.0, -5.0, 3.5), color=(0.7, 0.82, 0.78), energy=140, size=4.0, target=(0, 6.0, 3.5))
    k.camera((0.0, -8.4, 1.35), (0.0, 14.0, 5.4), lens=26)
    k.post(mist=(8, 65, (0.6, 0.68, 0.66), 0.58), bloom=0.5, contrast=8, saturation=0.95, vignette=0.22)
