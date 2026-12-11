"""CON-0249 Vanaparva river gorge: boat-level view up sheer limestone walls rising straight out of a dark emerald
river, a slender waterfall plunging from the rim, moss and ferns on the strata, soft even overcast sky."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "River Gorge of the Vanaparva: Boat-Level View up the Cliffs"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Towering vertical limestone rock walls rising straight out of the water", src="description / animation", tags=["cliffs"], min=0.3),
    dict(item="Dark mirror-emerald river water at the bottom of the frame", src="description / palette", tags=["water"], min=0.04),
    dict(item="Slender plunging waterfall from the cliff edge", src="camera_plan", tags=["waterfall"], min=0.004),
    dict(item="Moss, ferns and jungle green clinging to the strata and the rim", src="lighting / assets (ancient_forest_biome)", tags=["moss"], min=0.01),
    dict(item="Prow of the gliding boat (water-level POV)", src="camera_plan", tags=["boat"], min=0.01),
    dict(item="Water-level camera tilted up toward the sky-scraping rim", src="camera_plan", cam=dict(z_max=2.0, pitch_min=12)),
    dict(item="Soft even overcast skylight: dark emerald water, mossy green, tan-grey limestone, pale blue-white sky", src="lighting / palette", visual=True),
]
VISUAL = {6: "partial: soft even overcast skylight, dark emerald water, tan-grey strata and pale sky slot; strata striping is too fine and regular, ferns read as dark tufts, the rim and sky are mostly cropped"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(49)
    k.render_setup(samples=20, style="photoreal", exposure=0.9)
    k.world_sky(zenith=(0.62, 0.7, 0.8), horizon=(0.85, 0.88, 0.9), strength=2.6)
    k.sun(azimuth=20, elevation=78, color=(0.9, 0.93, 1.0), strength=2.2, angle=35)
    lime = a4.palette_mat("strata", [(0.42, 0.39, 0.33), (0.5, 0.46, 0.38), (0.36, 0.35, 0.32), (0.2, 0.26, 0.12),
                                     (0.46, 0.43, 0.36), (0.3, 0.33, 0.2)], scale=0.9, kind="stripes", direction="Z",
                          rough=0.85, bump=0.5, grime=0.45)
    moss_m = k.mat_noise("moss", (0.03, 0.08, 0.02), (0.1, 0.2, 0.05), scale=3.0, rough=0.9, bump=0.4)
    # the two walls: segments along the river, each a finely subdivided, displaced slab
    cl = []
    for side in (-1, 1):
        for i in range(9):
            y = -6 + i * 11
            w = 11.0 + rnd.uniform(-1.0, 2.0)
            hgt = rnd.uniform(95, 135)
            sx = 14
            o = k.box(f"cliff{side}_{i}", (sx, 12.5, hgt), (side * (w + sx / 2), y, hgt / 2 - 3), lime)
            k.displace(o, strength=2.2, size=3.0, seed=i * 7 + side)
            o.modifiers["sub"].levels = o.modifiers["sub"].render_levels = 5
            o.modifiers["sub"].subdivision_type = "SIMPLE"
            cl.append(o)
    # far end wall closing the bend
    fe = k.box("cliff_end", (40, 12, 120), (3, 98, 57), lime)
    k.displace(fe, strength=2.5, size=4.0, seed=99)
    fe.modifiers["sub"].levels = fe.modifiers["sub"].render_levels = 5
    fe.modifiers["sub"].subdivision_type = "SIMPLE"
    cl.append(fe)
    for o in cl:
        k.tag(o, "cliffs")
    # river: dark glossy emerald, gently rippled
    water = k.mat_noise("river", (0.003, 0.02, 0.014), (0.01, 0.05, 0.035), scale=6.0, rough=0.04, bump=0.08)
    k.tag(k.plane("water", 40, 220, (0, 60, 0), water), "water")
    # waterfall: slender pale ribbon down the right wall at the bend, mist at its foot
    fall_m = k.mat_noise("fall", (0.55, 0.6, 0.62), (0.9, 0.93, 0.95), scale=12, rough=0.3, bump=0.1)
    x0 = 3.5
    pts = [(x0, 91.0, 116 - t * 118 / 8) for t in range(9)]
    wf = [k.ribbon("waterfall", pts, [1.4 + 0.35 * t for t in range(9)], fall_m, up=(0, 1, 0))]
    wf.append(k.motes((x0, 89, 2.0), (3.5, 3.0, 2.0), n=300, r=(0.03, 0.09), color=(0.85, 0.9, 0.95), strength=1.2, seed=2,
                      name="fall_mist"))
    for o in wf:
        k.tag(o, "waterfall")
    # moss: ferns and hanging tufts on the lower walls, shrub crowns along the rim
    mo = []
    for i in range(70):
        side = rnd.choice((-1, 1))
        y = rnd.uniform(4, 90)
        z = rnd.uniform(0.5, 30) if i < 50 else rnd.uniform(30, 90)
        rot = (90 + rnd.uniform(-20, 20), 0, 90 if side < 0 else -90)
        mo.append(k.fern_card((side * 10.3, y, z), size=rnd.uniform(1.5, 4.0), m=moss_m, rot=rot, seed=i, name=f"fern{i}"))
    for i in range(36):
        side = rnd.choice((-1, 1))
        y = rnd.uniform(0, 95)
        mo.append(k.sphere(f"rimbush{i}", rnd.uniform(2.0, 4.0), (side * rnd.uniform(11, 16), y, rnd.uniform(100, 128)), moss_m,
                           seg=12, scale=(1.0, 1.3, 0.6)))
    for o in mo:
        k.tag(o, "moss")
    # boat prow in the lower foreground (teak planks, rope)
    teak = k.mat_noise("teak", (0.12, 0.06, 0.03), (0.25, 0.14, 0.07), scale=8, rough=0.6, bump=0.2)
    bo = [k.box("prow_deck", (1.3, 3.6, 0.12), (0, 1.4, 0.5), teak),
          k.box("prow_l", (0.1, 3.8, 0.55), (-0.45, 1.5, 0.35), teak, rot=(0, 0, -9)),
          k.box("prow_r", (0.1, 3.8, 0.55), (0.45, 1.5, 0.35), teak, rot=(0, 0, 9)),
          k.cyl("prow_post", 0.08, 1.0, (0, 3.4, 0.35), teak, r2=0.04, rot=(-25, 0, 0))]
    for o in bo:
        k.tag(o, "boat")
    k.camera((0.0, -2.5, 1.4), (0.8, 40, 13), lens=16, dof_target=(0, 40, 20), fstop=11)
    k.post(mist=(25, 160, (0.72, 0.78, 0.82), 0.35), bloom=0.2, bloom_threshold=1.3, vignette=0.2, contrast=6, saturation=1.0)
