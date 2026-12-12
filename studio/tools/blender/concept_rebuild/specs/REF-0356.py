"""REF-0356 rebuilt as an original Hastinapura Sabha plinth frieze (9:16, live-action look): a straight-on, eye-level
medium-close view of a carved golden-tan granite palace plinth in hard raking morning sun. Upper ornate cornice,
a main figurative frieze of the Ashvamedha procession (the sacrificial horse led by mounted riders), a smaller
elephant-procession band and the lower plinth course above a sun-baked terracotta floor. Moldings run perfectly
parallel to the frame; every chisel undercut throws a crisp umber shadow. Reliefs are our kit horses, riders and
elephants re-skinned in granite and set half into the wall (no copy of any real temple's carvings)."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Ashvamedha frieze on the Hastinapura Sabha plinth in raking sun"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Carved horse reliefs in the main frieze", src="middle_beats / mahabharata_application", tags=["horses"], min=0.06),
    dict(item="Rider / attendant figures beside the horses", src="middle_beats / end_beats", tags=["riders"], min=0.015),
    dict(item="Upper ornate molding and lower plinth course framing the frieze", src="shot_scale", tags=["moldings"], min=0.15),
    dict(item="Smaller procession band (elephants) on the lower course", src="blender_tasks", tags=["elephants"], min=0.02),
    dict(item="Weathered stone floor at the base", src="end_beats / palette", tags=["floor"], min=0.03),
    dict(item="Straight-on eye-level perpendicular framing", src="camera_angle", cam=dict(pitch_min=-5, pitch_max=5, lens_min=30)),
    dict(item="Bright raking outdoor sun carving crisp shadows in every undercut", src="lighting", visual=True),
    dict(item="Warm sun-baked ochre, golden-tan granite, umber shadows, flecks of olive moss and terracotta",
         src="palette / atmosphere", visual=True),
]
VISUAL = {6: "partial: sun rakes from upper right and the cornice, dentils and relief figures throw umber shadows, but the shadows are softer and the wall brighter-flat than hard noon raking light; no chisel-level undercut detail (kit meshes as reliefs)",
          7: "pass: warm sun-baked ochre and golden-tan granite with umber shadows, olive-moss tinted plinth and drip course, terracotta floor; three parallel courses read straight-on"}


def build(k):
    rnd = random.Random(356)
    k.render_setup(samples=16, style="photoreal", exposure=0.2)
    cam = (0.0, -4.4, 1.55)
    k.world_sky(zenith=(0.25, 0.42, 0.75), horizon=(0.75, 0.7, 0.6), ground=(0.4, 0.3, 0.2), strength=0.22)
    k.sun(azimuth=62, elevation=46, color=(1.0, 0.86, 0.66), strength=9.0, angle=1.0)
    granite = k.mat_noise("granite_tan", (0.4, 0.28, 0.15), (0.62, 0.47, 0.28), scale=14.0, rough=0.85, bump=0.5, detail=8)
    moss = k.mat_noise("granite_moss", (0.22, 0.2, 0.08), (0.45, 0.35, 0.18), scale=10.0, rough=0.9, bump=0.5)
    floor_m = k.mat_noise("floor_terracotta", (0.36, 0.2, 0.1), (0.52, 0.34, 0.2), scale=3.0, rough=0.95, bump=0.4)
    # weathered floor slabs
    k.tag(k.box("floor", (14, 4, 0.1), (0, -1.5, -0.05), floor_m), "floor")
    # wall body (the relief ground) set back at y=0.15
    k.box("wall", (14, 0.4, 3.6), (0, 0.35, 1.8), granite)
    M = []
    # lower plinth course: projecting base, roll molding, elephant band, fillet
    M.append(k.box("plinth_base", (14, 0.6, 0.32), (0, 0.0, 0.16), moss))
    M.append(k.cyl("plinth_roll", 0.09, 14, (-7, -0.28, 0.42), granite, seg=16, rot=(0, 90, 0)))
    M.append(k.box("plinth_fillet", (14, 0.45, 0.08), (0, 0.05, 1.02), granite))
    M.append(k.cyl("frieze_roll_lo", 0.07, 14, (-7, -0.18, 1.12), granite, seg=16, rot=(0, 90, 0)))
    # upper cornice: fillet, roll, dentil row, overhanging drip, kapota
    M.append(k.cyl("frieze_roll_hi", 0.07, 14, (-7, -0.18, 2.32), granite, seg=16, rot=(0, 90, 0)))
    M.append(k.box("cornice_fillet", (14, 0.5, 0.1), (0, 0.0, 2.45), granite))
    for i in range(70):
        M.append(k.box(f"dentil{i}", (0.1, 0.16, 0.14), (-7 + i * 0.2, -0.3, 2.58), granite))
    M.append(k.box("cornice_drip", (14, 0.8, 0.12), (0, -0.05, 2.72), moss))
    M.append(k.cyl("kapota", 0.16, 14, (-7, -0.2, 2.86), granite, seg=20, rot=(0, 90, 0)))
    M.append(k.box("cornice_top", (14, 0.6, 0.4), (0, 0.1, 3.18), granite))
    for o in M:
        k.tag(o, "moldings")
    # main frieze (z 1.15 - 2.25): Ashvamedha horse led by riders, horses in profile walking left to right
    H, R = [], []
    for i, x in enumerate((-2.1, -0.6, 0.9, 2.4)):
        H.append(k.kit("krk_horse_white", (x, 0.05, 1.18), face=-90, scale=0.42, m=granite))
        R.append(k.kit("krk_pandava_archer" if i % 2 else "krk_kaurava_soldier", (x + 0.55, 0.0, 1.18), face=-90, scale=0.56,
                       m=granite))
    for o in H:
        k.tag(o, "horses")
    for o in R:
        k.tag(o, "riders")
    # little rosettes between the figures
    for i in range(9):
        k.tag(k.cyl(f"rosette{i}", 0.06, 0.05, (-3.1 + i * 0.75, -0.02, 2.12), granite, seg=12, rot=(90, 0, 0)), "moldings")
    # lower band (z 0.5 - 1.0): small elephant procession
    E = []
    for i in range(6):
        E.append(k.kit("krk_war_elephant", (-2.6 + i * 1.05, 0.08, 0.5), face=-90, scale=0.13, m=moss if i % 3 == 0 else granite))
    for o in E:
        k.tag(o, "elephants")
    # warm bounce off the terracotta floor
    k.light("AREA", (0, -3.0, 0.3), color=(1.0, 0.62, 0.35), energy=60, size=6, target=(0, 0, 1.4))
    k.camera(cam, (0, 0, 1.55), lens=40)
    k.post(vignette=0.15, contrast=10, saturation=1.05, grain=0.02)
