"""CON-0296 South Indian temple courtyard & peaceful market life (Hastinapura / Virata Nagara): wide heritage-sepia
courtyard shot with a towering stepped Dravidian vimana filling the upper two-thirds, two seated market figures and
brass/wicker baskets in lower foreground, lit by dappled late-afternoon sunlight through courtyard banyan trees."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Dravidian Temple Courtyard: Towering Vimana & Foreground Market"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Towering stepped Dravidian stone vimana filling the upper frame", src="original_shot_description", tags=["vimana"], min=0.16, where="upper_half"),
    dict(item="Two seated market figures with brass vessels and wicker baskets in foreground", src="original_shot_description", tags=["market"], min=0.04, where="bottom"),
    dict(item="Courtyard banyan trees casting dappled late-afternoon shadows", src="lighting_plan", tags=["trees"], min=0.08),
    dict(item="Sun-baked sandstone courtyard floor", src="lighting_plan", tags=["ground"], min=0.12),
    dict(item="Grounded eye-level human perspective looking up at the vimana", src="camera_plan", cam=dict(z_max=2.0, pitch_min=5)),
    dict(item="Warm heritage-sepia afternoon sunlight, sun-baked sandstone, turmeric ochre, bronze, and dappled olive shadows", src="lighting_plan", visual=True),
]
VISUAL = {5: "partial: warm sepia sandstone, turmeric and bronze vessels and olive canopies read; light is soft and fairly flat with no clear dappled leaf shadows, and the vimana is a plain stepped mass without carved detail"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(296)
    k.render_setup(samples=20, style="photoreal", exposure=0.1)
    k.world_sky(zenith=(0.3, 0.42, 0.56), horizon=(0.86, 0.76, 0.58), ground=(0.24, 0.18, 0.11), strength=1.3)
    k.sun(azimuth=65, elevation=28, color=(1.0, 0.84, 0.54), strength=4.2, angle=4)
    k.ground(size=240, c1=(0.26, 0.19, 0.12), c2=(0.44, 0.34, 0.22), scale=0.45, bump=0.5)
    # towering stepped Dravidian vimana + courtyard walls
    sand_m = k.mat_noise("chola_sandstone", (0.36, 0.26, 0.16), (0.58, 0.44, 0.28), scale=0.6, rough=0.82, bump=0.6)
    vim = [
        a4.pyramid_roof(k, (0.0, 26.0, 0.0), base=14.0, h=19.0, tiers=11, m=sand_m, name="chola_vimana"),
        k.box("courtyard_wall_l", (1.2, 26.0, 4.2), (-11.0, 16.0, 2.1), sand_m),
        k.box("courtyard_wall_r", (1.2, 26.0, 4.2), (11.0, 16.0, 2.1), sand_m),
        k.pillar((-4.5, 17.0, 0), h=4.2, r=0.35, m=sand_m, bands=4, name="cp_l"),
        k.pillar((4.5, 17.0, 0), h=4.2, r=0.35, m=sand_m, bands=4, name="cp_r"),
    ]
    for o in vim:
        k.tag(o, "vimana")
    # courtyard banyan trees casting dappled shade across the sandstone
    bark_m = k.mat_noise("banyan_bark", (0.14, 0.09, 0.05), (0.24, 0.16, 0.09), scale=2.0, rough=0.9)
    leaf_m = k.mat_noise("olive_foliage", (0.1, 0.18, 0.06), (0.2, 0.28, 0.1), scale=2.0, rough=0.75)
    t1, c1 = k.tree((-8.5, 9.0, 0), h=9.0, trunk_r=0.7, canopy_r=5.0, bark=bark_m, leaf=leaf_m, seed=296, roots=0, name="cy_tree_l")
    t2, c2 = k.tree((9.0, 11.0, 0), h=9.5, trunk_r=0.75, canopy_r=5.2, bark=bark_m, leaf=leaf_m, seed=96, roots=0, name="cy_tree_r")
    for o in (t1, c1, t2, c2):
        k.tag(o, "trees")
    # two seated market figures + brass & wicker baskets in lower foreground
    skin_m = k.mat("market_skin", (0.34, 0.16, 0.08), rough=0.55)
    sari_a = k.mat("sari_turmeric", (0.88, 0.56, 0.12), rough=0.75)
    sari_b = k.mat("sari_crimson", (0.58, 0.1, 0.08), rough=0.75)
    wicker_m = k.mat_noise("wicker", (0.48, 0.34, 0.16), (0.68, 0.5, 0.25), scale=12.0, rough=0.85, bump=0.4)
    brass_m = k.mat("market_brass", (0.82, 0.6, 0.2), rough=0.25, metal=0.92)
    mkt = [
        a4.sage(k, (-1.05, 1.0, 0.0), face=-25, seated=True, skin=skin_m, cloth=sari_a, beard=False, look_up=5, palms=False, scale=1.1, name="vendor_a"),
        a4.sage(k, (1.0, 1.2, 0.0), face=25, seated=True, skin=skin_m, cloth=sari_b, beard=False, look_up=5, palms=False, scale=1.1, name="vendor_b"),
    ]
    for i, (bx, by, br, is_brass) in enumerate([(-0.15, 0.7, 0.3, False), (0.3, 1.5, 0.3, False),
                                                (-1.75, 0.8, 0.26, True), (1.7, 0.9, 0.24, True)]):
        mkt.append(k.cyl(f"basket{i}", br * 0.8, br * 1.1, (bx, by, 0.0), brass_m if is_brass else wicker_m, seg=14, r2=br * 1.15))
    for o in mkt:
        k.tag(o, "market")
    k.camera((0.0, -3.6, 1.3), (0.0, 26.0, 4.15), lens=24)
    k.post(mist=(18, 95, (0.78, 0.66, 0.48), 0.42), vignette=0.28, contrast=10, saturation=0.88,
           tint=(1.0, 0.9, 0.74, 0.16))
