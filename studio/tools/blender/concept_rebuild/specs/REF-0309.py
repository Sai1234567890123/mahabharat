"""REF-0309 Ancient Bharata dark stone Sabha hall with jali light shafts (9:16 vertical adaptation of REF-0309):
dim Hoysala dark chloritic soapstone hypostyle hall with lathe-turned bell pillars, concentric carved lotus ceiling,
and bright daylight shafts punching through pierced jali stone windows."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Dark Stone Sabha Hall: Lathe Pillars & Jali Daylight Shafts"
TARGET_CELL = (6, 4)
CHECKLIST = [
    dict(item="Lathe-turned dark soapstone bell pillars flanking the dim hall", src="start_beats / blender_tasks", tags=["pillars"], min=0.22),
    dict(item="Pierced stone jali screen windows admitting bright daylight", src="middle_beats / blender_tasks", tags=["jali"], min=0.05),
    dict(item="Bright daylight shafts punching through the jali windows into dark interior", src="lighting / vfx_elements", tags=["rays"], min=0.02),
    dict(item="Dark charcoal stone hall floor, beams, and carved lotus ceiling", src="start_beats / palette", tags=["hall"], min=0.25),
    dict(item="Eye-level interior colonnade perspective", src="camera_angle", cam=dict(z_max=2.2, lens_max=34)),
    dict(item="Stark dark charcoal soapstone interior vs. crisp white daylight beams punching through jali screens", src="lighting / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import _agent4 as a4
    k.render_setup(samples=22, style="photoreal", exposure=0.15)
    k.world_sky(zenith=(0.65, 0.72, 0.8), horizon=(0.96, 0.96, 0.94), ground=(0.2, 0.2, 0.2), strength=1.5)
    k.sun(azimuth=175, elevation=24, color=(1.0, 0.96, 0.9), strength=5.0, angle=3)
    schist_m = a4.schist_mat("hoysala_schist", dark=(0.025, 0.026, 0.03), light=(0.09, 0.09, 0.095),
                             patina=(0.22, 0.16, 0.1), rough=0.28, scale=5.0, patina_amt=0.65)
    dark_m = k.mat_noise("basalt_dark", (0.018, 0.018, 0.02), (0.055, 0.055, 0.06), scale=2.0, rough=0.45, bump=0.4)
    # dark stone hall floor, ceiling beams & lotus ceiling coffer
    hall = [
        k.plane("hall_floor", 18, 32, (0, 10, 0), schist_m),
        k.box("hall_roof", (14, 26, 0.8), (0, 10, 6.2), dark_m),
        k.box("wall_l", (0.6, 26, 6.5), (-5.2, 10, 3.25), dark_m),
        k.box("wall_r", (0.6, 26, 6.5), (5.2, 10, 3.25), dark_m),
        k.torus("lotus_ceil", 1.8, 0.15, (0, 6.5, 5.75), schist_m, seg=32, minor=8),
        k.torus("lotus_ceil2", 1.1, 0.12, (0, 6.5, 5.7), schist_m, seg=24, minor=6),
    ]
    for o in hall:
        k.tag(o, "hall")
    # lathe-turned Hoysala bell pillars
    pils = []
    for y in (2.0, 5.8, 9.6, 13.4):
        for sx in (-1, 1):
            p = k.pillar((sx * 2.1, y, 0.0), h=5.0, r=0.38, m=schist_m, bands=7, name=f"lathe_p_{sx}_{y}")
            pils.append(p)
    for o in pils:
        k.tag(o, "pillars")
    # pierced jali stone windows along the back wall admitting bright daylight
    jali_m = a4.jali_mat("sabha_jali", color=(0.12, 0.12, 0.13), scale=7.5, hole=0.38, rough=0.7)
    back_light = k.emission("jali_daylight", (0.95, 0.97, 1.0), 6.0)
    jalis = [k.box("jali_screen", (7.5, 0.18, 4.2), (0, 15.6, 2.5), jali_m),
             k.plane("outside_sky_card", 9.0, 5.5, (0, 17.5, 2.5), back_light, rot=(90, 0, 0))]
    for o in jalis:
        k.tag(o, "jali")
    # daylight shafts punching through the jali screens
    rays = k.light_rays((0.0, 15.4, 3.4), (0.0, 1.5, 0.2), n=10, length=15, spread=18, width=(0.3, 0.9),
                        color=(0.95, 0.97, 1.0), strength=1.6, seed=309)
    for o in rays:
        k.tag(o, "rays")
    k.light("AREA", (0.0, 16.5, 3.2), color=(0.95, 0.97, 1.0), energy=3500, size=5.0, target=(0, 3.0, 1.2))
    k.camera((0.0, -3.5, 1.65), (0.0, 10.0, 2.35), lens=26)
    k.post(mist=(6, 28, (0.75, 0.78, 0.82), 0.35), bloom=0.55, bloom_threshold=1.1, vignette=0.38, contrast=12, saturation=0.85)
