"""REF-0314 Mahabharata Sabha / temple interior chiaroscuro (9:16 vertical adaptation of REF-0314): dramatic low-angle
upward tilt on a monumental carved lathe-turned dark stone pillar pierced by diagonal white-gold dust-lit sunbeams
and drifting dust motes against deep umber shadows."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Sabha Temple Pillar: Diagonal Sunbeams in Chiaroscuro Hall"
TARGET_CELL = (2, 2)
CHECKLIST = [
    dict(item="Monumental carved lathe-turned dark stone pillar dominating the frame", src="start_beats / blender_tasks", tags=["pillar"], min=0.25, where="center"),
    dict(item="Diagonal white-gold sunbeam shafts piercing the dim hall", src="start_beats / lighting", tags=["rays"], min=0.04),
    dict(item="Drifting dust motes illuminated inside the sunbeams", src="vfx_elements", tags=["motes"], min=0.002),
    dict(item="Dark carved stone hall ceiling, lintels, and flanking arches", src="start_beats / palette", tags=["hall"], min=0.22),
    dict(item="Dramatic low-angle upward architectural tilt", src="camera_angle", cam=dict(z_max=1.5, pitch_min=15)),
    dict(item="High-contrast directional golden sunlight slicing across deep umber stone shadows and cool slate undersides", src="lighting / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import _agent4 as a4
    k.render_setup(samples=22, style="photoreal", exposure=0.1)
    k.world_sky(zenith=(0.015, 0.012, 0.01), horizon=(0.04, 0.03, 0.02), ground=(0.01, 0.008, 0.006), strength=0.7)
    k.sun(azimuth=115, elevation=36, color=(1.0, 0.9, 0.68), strength=5.0, angle=2)
    schist_m = a4.schist_mat("temple_umber", dark=(0.025, 0.02, 0.018), light=(0.12, 0.095, 0.07),
                             patina=(0.35, 0.24, 0.12), rough=0.3, scale=6.0, patina_amt=0.7)
    dark_m = k.mat_noise("deep_umber", (0.015, 0.012, 0.01), (0.045, 0.035, 0.028), scale=2.0, rough=0.7, bump=0.5)
    # dark stone hall floor, carved ceiling beams & flanking pillars
    hall = [
        k.plane("hall_floor", 24, 24, (0, 6, 0), dark_m),
        k.box("hall_ceiling", (16, 16, 0.8), (0, 6, 8.2), dark_m),
        k.box("back_wall", (16, 0.8, 9.0), (0, 11.5, 4.5), dark_m),
        k.pillar((-2.8, 5.2, 0), h=7.2, r=0.45, m=dark_m, bands=6, name="side_p_l"),
        k.pillar((3.0, 5.8, 0), h=7.2, r=0.45, m=dark_m, bands=6, name="side_p_r"),
        k.torus("ceil_mandala", 2.2, 0.18, (0, 3.8, 7.7), schist_m, seg=36, minor=8),
    ]
    for o in hall:
        k.tag(o, "hall")
    # monumental central lathe-turned carved pillar dominating the vertical frame
    main_p = k.pillar((0.0, 2.2, 0.0), h=7.2, r=0.68, m=schist_m, bands=9, name="hero_pillar")
    k.tag(main_p, "pillar")
    # diagonal white-gold sunbeams slicing from upper right across the pillar + illuminated motes
    rays = k.light_rays((4.8, 2.4, 7.6), (-3.5, 1.8, 0.2), n=10, length=12, spread=12, width=(0.35, 1.2),
                        color=(1.0, 0.92, 0.7), strength=2.2, seed=314)
    for o in rays:
        k.tag(o, "rays")
    mt = k.motes((0.0, 2.0, 3.6), (2.2, 1.8, 2.5), n=180, r=(0.008, 0.02), color=(1.0, 0.9, 0.68), strength=10.0, seed=314)
    k.tag(mt, "motes")
    k.light("SPOT", (4.8, 1.2, 7.2), color=(1.0, 0.88, 0.62), energy=6500, size=0.5, target=(0.0, 2.2, 3.8), spot=38)
    k.light("AREA", (-3.5, -1.5, 2.5), color=(0.35, 0.42, 0.55), energy=95, size=3.0, target=(0.0, 2.2, 3.5))
    k.camera((-0.45, -2.6, 1.15), (0.0, 2.2, 4.2), lens=26)
    k.post(mist=(5, 24, (0.05, 0.04, 0.03), 0.4), bloom=0.55, bloom_threshold=1.0, vignette=0.4, contrast=12, saturation=1.08)
