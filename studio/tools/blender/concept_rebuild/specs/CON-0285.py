"""CON-0285 Kurukshetra / Swayamvara layered ensemble tableau: wide eye-level theatrical stage shot with 8+ warriors,
a white mount, war banners, and elevated cliff ledges cleanly staggered across Z-planes against a painterly desert
ochre canyon backlit by a luminous golden central vanishing point and diagonal golden slash beams."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Layered Ensemble Sabha Tableau with Golden Canyon Backlight"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Staggered ensemble of 8+ warriors across foreground, midground, and elevated ledges", src="original_shot_description", tags=["ensemble"], min=0.08),
    dict(item="Stark white mount centered in the midground formation", src="original_shot_description / lighting_plan", tags=["mount"], min=0.015),
    dict(item="Desert ochre and burnt sienna canyon rock walls framing the glowing horizon", src="original_shot_description / lighting_plan", tags=["canyon"], min=0.18),
    dict(item="Diagonal golden energy slash beams across the luminous sky", src="camera_plan / style vfx_elements", tags=["beams"], min=0.015),
    dict(item="Dusty ochre desert canyon floor", src="lighting_plan", tags=["ground"], min=0.14),
    dict(item="Wide theatrical stage framing looking toward central vanishing point", src="camera_plan / style", cam=dict(lens_max=32)),
    dict(item="Warm golden-amber central backlight separating tiered dark silhouettes against burnt sienna and desert ochre", src="lighting_plan", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(285)
    k.render_setup(samples=18, style="painterly", exposure=0.05)
    k.world_sky(zenith=(0.22, 0.11, 0.06), horizon=(0.94, 0.64, 0.24), ground=(0.24, 0.14, 0.07), strength=1.35,
                sun_dir=(0, 0.96, 0.22), sun_color=(1.0, 0.84, 0.36), sun_glow=2.2, glow_size=0.45)
    k.sun(azimuth=180, elevation=15, color=(1.0, 0.82, 0.36), strength=4.2, angle=8)
    k.ground(size=350, c1=(0.24, 0.14, 0.07), c2=(0.48, 0.3, 0.15), scale=0.35, bump=0.5)
    # painterly desert canyon rock walls & elevated flanking ledges
    canyon_m = k.mat_noise("desert_ochre", (0.28, 0.13, 0.06), (0.62, 0.34, 0.14), scale=0.12, rough=0.88, bump=0.7)
    can = [
        k.mountains((-18, 28, 0), width=28, height=20, depth=22, m=canyon_m, seed=285, peaks=6),
        k.mountains((18, 28, 0), width=28, height=20, depth=22, m=canyon_m, seed=85, peaks=6),
        k.box("ledge_l", (5.5, 4.5, 3.5), (-5.8, 12.0, 1.75), canyon_m),
        k.box("ledge_r", (5.5, 4.5, 3.8), (6.0, 12.5, 1.9), canyon_m),
    ]
    for o in can:
        k.tag(o, "canyon")
    # Z-layered ensemble (FG silhouettes, MG staggered heroes, elevated ledge sentries)
    fg_sil = k.silhouette_mat("fg_slate", (0.025, 0.02, 0.022))
    mg_dark = k.mat("mg_charcoal", (0.08, 0.06, 0.055), rough=0.6, metal=0.4)
    crim_m = k.mat("ens_crimson", (0.58, 0.06, 0.06), rough=0.6)
    ens = []
    # FG plane (y=1.2..2.2): 3 clean dark silhouettes framing left/right
    k.hero("arjuna", (-2.2, 1.4, 0.0), 18, "braced", scale=1.02, tag_name="ensemble", silhouette=fg_sil)
    ens.append(k.kit("krk_kaurava_soldier", (2.3, 1.6, 0.0), face=-20, scale=1.05, m=fg_sil))
    ens.append(k.kit("krk_pandava_archer", (3.6, 2.4, 0.0), face=-15, scale=1.0, m=fg_sil))
    # MG plane (y=5.2..7.5): staggered warriors + crimson banner
    for x, y, kind, f in [(-3.8, 5.4, "krk_pandava_archer", 12), (-1.4, 6.2, "krk_kaurava_soldier", 5),
                          (1.6, 6.0, "krk_pandava_archer_b", -10), (3.9, 5.6, "krk_kaurava_soldier_b", -15)]:
        ens.append(k.kit(kind, (x, y, 0.0), face=f, scale=1.0, m=mg_dark))
    ens.append(k.kit("krk_ape_banner", (-2.4, 7.2, 0.0), face=10, scale=1.2, m=crim_m))
    # Elevated ledges (y=11.5..12.5, z=3.5..3.8): 2 perched watchers
    ens.append(k.kit("krk_pandava_archer", (-5.2, 11.5, 3.5), face=25, scale=1.0, m=fg_sil))
    ens.append(k.kit("krk_kaurava_soldier", (5.4, 12.0, 3.8), face=-25, scale=1.0, m=fg_sil))
    for o in ens:
        k.tag(o, "ensemble")
    # stark white mount centered in the midground
    white_m = k.mat("white_mount", (0.92, 0.92, 0.9), rough=0.35)
    mt = k.kit("krk_horse_white", (0.1, 6.8, 0.0), face=-12, scale=1.18, m=white_m)
    k.tag(mt, "mount")
    # diagonal golden energy slash beams + sunlit dust haze
    slash_m = k.emission("gold_slash", (1.0, 0.85, 0.35), 10.0)
    beams = k.light_rays((0.0, 36.0, 12.0), (0.0, 4.0, 1.0), n=10, length=34, spread=26, width=(0.8, 2.6),
                         color=(1.0, 0.82, 0.36), strength=1.5, seed=285)
    beams.append(k.ribbon("diag_slash1", [(-8.0, 16.0, 9.2), (0.0, 16.0, 5.8), (8.5, 16.0, 2.2)], [0.1, 0.45, 0.08], slash_m, up=(0, 1, 0)))
    beams.append(k.ribbon("diag_slash2", [(-7.0, 17.0, 4.2), (1.0, 17.0, 6.5), (9.0, 17.0, 8.8)], [0.08, 0.32, 0.06], slash_m, up=(0, 1, 0)))
    for o in beams:
        o.visible_shadow = False
        k.tag(o, "beams")
    k.light("AREA", (0.0, 22.0, 7.0), color=(1.0, 0.82, 0.38), energy=12000, size=10.0, target=(0, 5.0, 1.5))
    k.camera((0.0, -5.2, 1.48), (0.0, 10.0, 2.25), lens=26)
    k.post(kuwahara=4, mist=(10, 75, (0.85, 0.58, 0.28), 0.52), bloom=0.6, bloom_threshold=1.1,
           vignette=0.35, contrast=12, saturation=1.15)
