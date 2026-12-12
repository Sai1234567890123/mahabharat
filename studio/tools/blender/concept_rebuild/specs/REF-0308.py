"""REF-0308 as a Mahabharata frame (9:16): the timber galleries of the Lakshagriha at Varnavata before the fire. Elevated
oblique wide look across multi-level dark carved teak balconies, a sweeping curved railing, colossal carved columns and
diagonal bracing, a curved stair below, with tiny white-clad Pandava-household figures crossing a bridge for scale.
Warm tungsten-like lamp shafts grazing the carvings against near-black recesses, faint dust haze."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Timber Galleries of the Lakshagriha"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Multi-tier carved dark-wood balconies", src="start_beats / blender_tasks", tags=["balconies"], min=0.15),
    dict(item="Colossal carved wooden columns", src="middle_beats / blender_tasks", tags=["columns"], min=0.08),
    dict(item="Sweeping curved wooden railing", src="middle_beats", tags=["railing"], min=0.01),
    dict(item="Diagonal timber bracing struts", src="end_beats", tags=["struts"], min=0.005),
    dict(item="Curved staircase on the lower level", src="end_beats", tags=["stairs"], min=0.01),
    dict(item="Tiny white-clad figures crossing the bridge for scale", src="middle_beats / end_beats", tags=["visitors"], min=0.0008),
    dict(item="Elevated oblique wide angle", src="camera_angle", cam=dict(z_min=6, pitch_max=-5, lens_max=28)),
    dict(item="Warm grazing spotlights on carvings against near-black recesses, faint dust haze", src="lighting / vfx", visual=True),
    dict(item="Espresso teak, burnished umber, spotlight ochre, shadow black, crisp white figures", src="palette", visual=True),
]
VISUAL = {7: "partial: warm pools and near-black recesses read, columns catch grazing light; the carving bump does not show (surfaces read smooth), dust haze is barely visible",
          8: "partial: umber/ochre and deep black dominate but the lit wood reads tan rather than espresso teak; white figures are tiny specks (bridge figures hidden at the top)"}


def build(k):
    import bpy
    import _agent4 as a4
    from mathutils import Vector
    rnd = random.Random(308)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.02, 0.012, 0.006), horizon=(0.02, 0.012, 0.006), strength=1.0)
    k.light("AREA", (2, -6, 20), color=(1.0, 0.7, 0.4), energy=20000, size=10, target=(-3, 12, 6))
    teak = k.mat_noise("teak_dark", (0.015, 0.008, 0.004), (0.07, 0.035, 0.015), scale=14, rough=0.5, bump=1.0, detail=10)
    carve = k.mat_noise("teak_carved", (0.02, 0.01, 0.005), (0.14, 0.07, 0.03), scale=40, rough=0.45, bump=1.5, detail=12)
    white = k.mat("white_cloth", (0.85, 0.83, 0.78), 0.7)
    shell = [k.box("floor", (30, 40, 0.3), (0, 8, -0.15), teak), k.box("backwall", (30, 0.5, 24), (0, 22, 12), carve),
             k.box("leftwall", (0.5, 40, 24), (-13, 8, 12), carve), k.box("ceiling", (30, 40, 0.5), (0, 8, 24), teak)]
    for o in shell:
        k.tag(o, "balconies")
    # three gallery levels wrapping the back and left walls, with carved fascia bands and balusters
    B, R = [], []
    for lvl, z in enumerate((6.0, 11.5, 17.0)):
        B.append(k.box(f"gal_back{lvl}", (26, 4.0, 0.5), (0, 19.5, z), teak))
        B.append(k.box(f"gal_left{lvl}", (4.0, 32, 0.5), (-10.5, 6, z), teak))
        B.append(k.box(f"fascia_back{lvl}", (26, 0.4, 1.1), (0, 17.4, z - 0.6), carve))
        B.append(k.box(f"fascia_left{lvl}", (0.4, 32, 1.1), (-8.4, 6, z - 0.6), carve))
        for i in range(26):
            B.append(k.cyl(f"bal_b{lvl}_{i}", 0.06, 1.0, (-12.5 + i, 17.5, z + 0.25), carve, seg=6))
        R.append(k.box(f"rail_b{lvl}", (26, 0.15, 0.15), (0, 17.5, z + 1.25), teak))
    for o in B:
        k.tag(o, "balconies")
    # sweeping curved railing on a projecting middle-level balcony
    arc = [(math.cos(a) * 6.5 - 2, 12 + math.sin(a) * 4.0, 11.5 + 1.25) for a in [math.radians(200 + t * 7) for t in range(21)]]
    R.append(a4.tube(k, arc, 0.22, 0.22, teak, name="curved_rail"))
    R.append(a4.tube(k, [(x, y, z - 0.6) for x, y, z in arc], 0.12, 0.12, teak, name="curved_rail2"))
    R.append(k.join([k.cyl(f"cbal{i}", 0.05, 1.0, (p[0], p[1], p[2] - 1.25), carve, seg=6) for i, p in enumerate(arc)], "curved_bal"))
    plat = k.cyl("curved_platform", 6.5, 0.5, (-2, 12, 11.0), teak, seg=48)
    plat.scale = (1.0, 0.62, 1.0)
    B.append(plat); k.tag(plat, "balconies")
    for o in R:
        k.tag(o, "railing")
    # colossal carved columns
    C = []
    for i, (x, y) in enumerate(((-6, 4), (4, 4), (-6, 14), (4, 14), (9, 9))):
        C.append(k.pillar((x, y, 0), h=24, r=0.9, m=carve, bands=16, name=f"column{i}"))
    for o in C:
        k.tag(o, "columns")
    # diagonal bracing struts from the columns to the gallery beams
    S = []
    for i, (x, y) in enumerate(((-6, 4), (4, 4), (-6, 14), (4, 14))):
        for z in (6.0, 11.5, 17.0):
            s = k.box(f"strut{i}_{z}", (0.35, 0.35, 4.2), (x + 1.3, y, z - 1.6), teak, rot=(0, 40, 0))
            S.append(s)
    for o in S:
        k.tag(o, "struts")
    # curved stair sweeping down to the floor
    st = []
    for i in range(16):
        a = math.radians(-30 + i * 9)
        st.append(k.box(f"step{i}", (2.6, 0.7, 0.35), (math.cos(a) * 5 + 2, math.sin(a) * 5 + 6, 6.0 - i * 0.37), carve,
                        rot=(0, 0, math.degrees(a))))
    for o in st:
        k.tag(o, "stairs")
    # bridge between galleries with tiny white-clad figures
    br = k.box("bridge", (16, 1.6, 0.4), (0, 9, 17.0), teak)
    k.tag(br, "balconies")
    V = []
    for i, x in enumerate((-4.5, -3.6, 1.0, 2.2, 5.5)):
        V.append(a4.sage(k, (x, 9 + rnd.uniform(-0.3, 0.3), 17.2), face=rnd.choice((90, -90)), seated=False, cloth=white,
                         beard=False, look_up=0, palms=False, name=f"visitor{i}", seed=i))
    for i, (x, y) in enumerate(((3, 2), (-2, 0), (6.5, 6))):
        V.append(a4.sage(k, (x, y, 0), face=rnd.uniform(0, 360), seated=False, cloth=white, beard=False, look_up=0, palms=False,
                         name=f"floorvisitor{i}", seed=10 + i))
    for o in V:
        k.tag(o, "visitors")
    # warm grazing spotlights from high on the walls, plus faint dust shafts
    for i, (p, t) in enumerate((((10, -6, 22), (-8, 16, 10)), ((-12, -4, 22), (-8.4, 6, 11)), ((8, 2, 23), (0, 17.4, 16)),
                                ((-2, -8, 20), (-6, 14, 4)), ((12, 10, 21), (4, 4, 8)))):
        k.light("SPOT", p, color=(1.0, 0.62, 0.3), energy=250000, size=0.3, target=t, spot=22, blend=0.4)
        for o in k.light_rays(p, t, n=2, length=26, spread=2, width=(0.4, 1.0), color=(1.0, 0.7, 0.4), strength=0.06, seed=i,
                              name=f"shaft{i}"):
            o.visible_shadow = False
    k.motes((0, 8, 10), (10, 10, 8), n=200, r=(0.01, 0.03), color=(1.0, 0.75, 0.45), strength=2, seed=3, name="dust")
    k.camera((11, -10, 15), (-3, 12, 7), lens=22)
    k.post(bloom=0.4, bloom_threshold=0.9, vignette=0.35, contrast=10)
