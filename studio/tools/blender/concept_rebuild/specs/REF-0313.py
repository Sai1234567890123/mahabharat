"""REF-0313 Hastinapura / Indraprastha temple complex courtyard (9:16 vertical adaptation of REF-0313): wide courtyard
contrasting dark polished chloritic stone mandapa walls, yali/elephant plinth reliefs, and miniature-towered pillars
in the foreground against a tall golden-ochre stepped Gopuram rising beneath overcast sky."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Temple Courtyard Contrast: Dark Carved Mandapa & Golden Gopuram"
TARGET_CELL = (4, 4)
CHECKLIST = [
    dict(item="Dark carved chloritic soapstone mandapa walls and lathe-turned pillars in foreground", src="middle_beats / mahabharata_application", tags=["mandapa"], min=0.24),
    dict(item="Tall golden-ochre #C9A24D stepped gopuram tower rising behind the dark temple", src="middle_beats / palette", tags=["gopuram"], min=0.12, where="upper_half"),
    dict(item="Carved yali/scroll frieze reliefs along the dark stone plinth", src="start_beats / blender_tasks", tags=["frieze"], min=0.05),
    dict(item="Weathered stone courtyard paving and visitor figure for scale", src="end_beats", tags=["courtyard"], min=0.14, where="bottom"),
    dict(item="Eye-level courtyard wide perspective", src="camera_angle", cam=dict(z_max=2.4, lens_max=34)),
    dict(item="Crisp daylight contrast between dark polished charcoal stone mandapa and warm golden-ochre gopuram tower", src="lighting / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(313)
    k.render_setup(samples=20, style="photoreal", exposure=0.1)
    k.world_sky(zenith=(0.35, 0.44, 0.54), horizon=(0.78, 0.8, 0.78), ground=(0.2, 0.18, 0.14), strength=1.35)
    k.sun(azimuth=52, elevation=42, color=(1.0, 0.94, 0.82), strength=3.6, angle=6)
    # weathered stone courtyard paving & scale visitor
    pave_m = k.mat_noise("courtyard_pave", (0.24, 0.22, 0.19), (0.4, 0.36, 0.31), scale=0.8, rough=0.8)
    cy = [
        k.plane("temple_paving", 160, 160, (0, 20, 0), pave_m),
        k.kit("krk_pandava_archer", (-0.8, 3.5, 0.0), face=165, scale=0.95, m=k.mat("visitor_c", (0.78, 0.76, 0.7), rough=0.7)),
    ]
    for o in cy:
        k.tag(o, "courtyard")
    # dark polished charcoal stone mandapa walls, kapota eaves & lathe-turned pillars
    schist_m = a4.schist_mat("mandapa_schist", dark=(0.03, 0.032, 0.036), light=(0.11, 0.11, 0.115),
                             patina=(0.24, 0.18, 0.12), rough=0.3, scale=5.0, patina_amt=0.6)
    man = [
        k.box("mandapa_left", (6.5, 10.0, 5.2), (-4.5, 12.0, 2.6), schist_m),
        k.box("mandapa_right", (6.5, 10.0, 5.2), (4.5, 12.0, 2.6), schist_m),
        k.box("eave_l", (7.2, 10.6, 0.4), (-4.4, 11.8, 5.2), schist_m),
        k.box("eave_r", (7.2, 10.6, 0.4), (4.4, 11.8, 5.2), schist_m),
        k.pillar((-1.6, 7.2, 0.0), h=4.8, r=0.34, m=schist_m, bands=6, name="mp_pil_l"),
        k.pillar((1.6, 7.2, 0.0), h=4.8, r=0.34, m=schist_m, bands=6, name="mp_pil_r"),
    ]
    for o in man:
        k.tag(o, "mandapa")
    # carved yali & scroll frieze reliefs on the dark plinth
    fr = [
        a4.scroll_band(k, -7.2, -1.6, 6.9, 1.2, 0.75, schist_m, name="frieze_l"),
        a4.scroll_band(k, 1.6, 7.2, 6.9, 1.2, 0.75, schist_m, name="frieze_r"),
        a4.yali(k, (-2.2, 6.7, 1.6), 0.75, schist_m, name="yali_fl"),
        a4.yali(k, (2.2, 6.7, 1.6), 0.75, schist_m, name="yali_fr"),
    ]
    for o in fr:
        k.tag(o, "frieze")
    # tall golden-ochre #C9A24D stepped Gopuram tower rising in the center background
    gop_m = k.mat_noise("gopuram_ochre", (0.58, 0.42, 0.14), (0.82, 0.64, 0.24), scale=0.8, rough=0.65, bump=0.45)
    gop = [
        a4.pyramid_roof(k, (0.0, 26.0, 0.0), base=11.0, h=22.0, tiers=11, m=gop_m, name="golden_gopuram"),
        k.spire((0.0, 26.0, 18.0), h=7.5, r=2.6, m=gop_m, tiers=5, name="gop_kalasha"),
    ]
    for o in gop:
        k.tag(o, "gopuram")
    k.camera((0.0, -3.5, 1.65), (0.0, 16.0, 8.2), lens=26)
    k.post(mist=(22, 120, (0.76, 0.78, 0.78), 0.28), vignette=0.24, contrast=10, saturation=1.08)
