"""REF-0308 Varnavata Lakshagriha / Maya Sabha dark timber interior (9:16 vertical adaptation of REF-0308): elevated
oblique wide view into a colossal dark carved espresso-teak wooden palace hall with sweeping curved wooden
balustrades, diagonal timber struts, monumental carved columns, warm grazing spotlights, and tiny white-clad
visitors providing scale."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Dark Timber Palace Gallery: Carved Columns & Sweeping Balustrades"
TARGET_CELL = (5, 4)
CHECKLIST = [
    dict(item="Colossal carved espresso-teak wooden columns and tiered relief galleries", src="start_beats / blender_tasks", tags=["columns"], min=0.25),
    dict(item="Sweeping curved wooden balustrade walkways and staircases diagonally across frame", src="middle_beats / end_beats", tags=["balustrade"], min=0.14),
    dict(item="Dark recessed wooden background arches and timber trusses", src="start_beats / lighting", tags=["hall"], min=0.18),
    dict(item="Tiny crisp white-clad palace visitors on the walkway for monumental scale", src="middle_beats / palette", tags=["visitors"], min=0.004),
    dict(item="Elevated oblique wide architectural perspective", src="camera_angle", cam=dict(z_min=6.0, pitch_max=-10)),
    dict(item="Warm directional spotlighting grazing burnished umber carvings against deep near-black timber shadows", src="lighting / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import _agent4 as a4
    k.render_setup(samples=22, style="photoreal", exposure=0.15)
    k.world_sky(zenith=(0.008, 0.005, 0.004), horizon=(0.02, 0.012, 0.008), ground=(0.005, 0.003, 0.002), strength=0.6)
    teak_m = k.mat_noise("espresso_teak", (0.035, 0.016, 0.008), (0.14, 0.07, 0.03), scale=2.2, rough=0.45, bump=0.6)
    umber_m = k.mat_noise("burnished_umber", (0.06, 0.03, 0.015), (0.22, 0.11, 0.045), scale=3.5, rough=0.38, bump=0.55)
    # recessed timber hall walls, tiered galleries & diagonal struts
    hall = [
        k.plane("timber_floor", 30, 30, (0, 10, 0), teak_m),
        k.box("back_timber_wall", (24, 0.8, 22), (0, 18.0, 11.0), teak_m),
        k.box("gallery_tier2", (20, 4.5, 0.8), (0, 13.0, 7.2), teak_m),
        k.box("gallery_tier3", (20, 4.5, 0.8), (0, 14.5, 13.5), teak_m),
        k.cyl("diag_strut1", 0.25, 11.0, (-3.5, 10.5, 1.5), teak_m, seg=10, rot=(18, 35, 0)),
        k.cyl("diag_strut2", 0.25, 11.0, (4.5, 11.5, 2.0), teak_m, seg=10, rot=(-15, -32, 0)),
    ]
    for o in hall:
        k.tag(o, "hall")
    # colossal carved wooden columns & relief brackets
    cols = []
    for i, (cx, cy, h) in enumerate([(-4.2, 4.5, 18), (4.6, 5.2, 18), (-2.2, 9.5, 18), (2.6, 10.0, 18), (-5.2, 14.5, 18), (5.2, 14.5, 18)]):
        cols.append(k.pillar((cx, cy, 0), h=h, r=0.58, m=umber_m, bands=8, name=f"teak_col{i}"))
    for o in cols:
        k.tag(o, "columns")
    # sweeping curved wooden balustrade walkway & diagonal staircase
    bal_pts = [(-6.5, 7.5, 5.2), (-2.5, 6.5, 5.6), (1.5, 7.8, 6.2), (5.5, 9.5, 7.0)]
    bal = [
        a4.tube(k, bal_pts, 0.35, 0.35, umber_m, name="walkway_deck"),
        a4.tube(k, [(x, y, z + 0.95) for x, y, z in bal_pts], 0.14, 0.14, umber_m, name="walkway_rail"),
        k.box("diag_stair", (2.2, 9.5, 0.45), (-1.2, 7.2, 3.0), umber_m, rot=(-28, 0, -32)),
    ]
    for i in range(12):
        t = i / 11
        bx = -6.0 + t * 11.0
        by = 7.4 - math.sin(t * math.pi) * 1.1 + t * 2.0
        bz = 5.2 + t * 1.8
        bal.append(k.cyl(f"baluster{i}", 0.08, 0.95, (bx, by, bz), umber_m, seg=8))
    for o in bal:
        k.tag(o, "balustrade")
    # tiny crisp white-clad palace visitors on the sweeping walkway for scale
    w_cloth = k.mat("visitor_white", (0.94, 0.93, 0.9), rough=0.6)
    vis = []
    for i, (vx, vy, vz) in enumerate([(-2.2, 6.5, 5.85), (0.8, 7.4, 6.25), (3.4, 8.6, 6.75)]):
        vis.append(a4.sage(k, (vx, vy, vz), face=-15 + i * 25, seated=False, cloth=w_cloth, beard=False, look_up=10, palms=False, scale=0.85, name=f"visitor{i}"))
    for o in vis:
        k.tag(o, "visitors")
    # warm grazing tungsten spotlights picking out carvings against near-black cavities
    k.light("SPOT", (-3.5, 1.5, 14.5), color=(1.0, 0.72, 0.36), energy=7500, size=0.8, target=(0.5, 8.0, 6.5), spot=42)
    k.light("SPOT", (4.5, 3.0, 12.0), color=(1.0, 0.68, 0.32), energy=5500, size=1.0, target=(-1.5, 10.0, 9.5), spot=45)
    k.camera((2.8, -5.5, 9.8), (-0.4, 9.5, 6.8), lens=26)
    k.post(mist=(8, 42, (0.04, 0.025, 0.015), 0.42), bloom=0.35, bloom_threshold=1.2, vignette=0.42, contrast=12, saturation=1.05)
