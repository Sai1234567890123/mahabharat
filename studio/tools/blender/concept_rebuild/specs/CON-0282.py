"""CON-0282 Dwaraka stone harbor quay & maritime world-building: elevated isometric overview of a bustling sandstone-grey
harbor quay with thatched market stalls, terracotta amphorae, coiled ropes, dockworkers, and a honey-oak merchant ship
moored on cool cerulean-teal coastal waters under warm golden sunlight."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Dwaraka Harbor Quay: Isometric Port, Merchant Ship & Cargo"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Cut-stone harbor quay with arched storehouses and thatched awnings", src="original_shot_description / lighting_plan", tags=["quay"], min=0.22),
    dict(item="Honey-oak wooden merchant ship moored alongside the quay", src="original_shot_description / lighting_plan", tags=["ship"], min=0.06),
    dict(item="Cool cerulean-teal coastal harbor waters", src="lighting_plan", tags=["water"], min=0.18),
    dict(item="Terracotta amphorae, cargo crates, and coiled ropes along the quay", src="camera_plan / lighting_plan", tags=["cargo"], min=0.015),
    dict(item="Dockworkers bustling across the stone quay and gangplank", src="original_shot_description", tags=["workers"], min=0.008),
    dict(item="Elevated isometric wide harbor camera", src="original_shot_description / camera_plan", cam=dict(z_min=8.0, pitch_max=-20)),
    dict(item="Warm golden coastal sunlight over sandstone-grey stone, honey-oak ship, terracotta pots, and cerulean-indigo water", src="lighting_plan", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(282)
    k.render_setup(samples=20, style="painterly", exposure=0.1)
    k.world_sky(zenith=(0.24, 0.48, 0.78), horizon=(0.78, 0.8, 0.72), ground=(0.05, 0.22, 0.34), strength=1.3)
    k.sun(azimuth=55, elevation=32, color=(1.0, 0.88, 0.66), strength=4.2, angle=4)
    # cool cerulean-teal harbor water
    water_m = k.mat_noise("cerulean_harbor", (0.04, 0.2, 0.36), (0.08, 0.34, 0.48), scale=1.2, rough=0.08, bump=0.2)
    k.tag(k.plane("harbor_water", 240, 240, (0, 0, 0.0), water_m), "water")
    # sandstone-grey stone quay, steps, seawall, warehouse arcade & thatched straw canopies
    quay_m = k.mat_noise("quay_stone", (0.36, 0.33, 0.28), (0.56, 0.51, 0.44), scale=0.6, rough=0.82, bump=0.45)
    straw_m = k.mat_noise("thatch_gold", (0.58, 0.44, 0.16), (0.78, 0.62, 0.26), scale=3.0, rough=0.9, bump=0.5)
    oak_m = k.mat_noise("honey_oak", (0.36, 0.2, 0.08), (0.54, 0.34, 0.14), scale=3.0, rough=0.55, bump=0.3)
    quay = [
        k.box("main_quay", (16.0, 28.0, 2.2), (-5.0, 2.0, 0.2), quay_m),
        k.box("pier_arm", (9.0, 4.5, 2.0), (5.5, -5.5, 0.1), quay_m),
        k.box("warehouse", (6.5, 16.0, 5.2), (-9.5, 4.0, 3.8), quay_m),
        k.box("thatch_roof1", (4.5, 6.0, 0.4), (-5.2, -4.0, 3.8), straw_m, rot=(0, 12, 0)),
        k.box("thatch_roof2", (4.5, 6.0, 0.4), (-5.2, 5.0, 3.8), straw_m, rot=(0, 12, 0)),
    ]
    for y in (-6.5, -1.5, 3.5, 8.5):
        quay.append(k.pillar((-3.4, y, 1.3), h=2.4, r=0.18, m=oak_m, bands=2, name=f"stall_p{y}"))
        quay.append(k.cyl(f"bollard{y}", 0.22, 0.7, (2.2, y, 1.3), quay_m, seg=10, r2=0.18))
    for i in range(4):
        y0, y1 = -3.0 + i * 4.0, 1.0 + i * 4.0
        quay.append(k.arch((-6.2, y0, 4.8), (-6.2, y1, 4.8), 1.4, 0.45, quay_m, name=f"wh_arch{i}", pointed=1.0))
    for o in quay:
        k.tag(o, "quay")
    # honey-oak wooden merchant ship moored beside the quay
    sail_m = k.mat("ship_sail", (0.88, 0.84, 0.74), rough=0.7)
    ship = [
        k.sphere("ship_hull", 3.8, (6.4, 3.5, 0.55), oak_m, seg=24, scale=(0.68, 2.35, 0.45)),
        k.box("ship_deck", (3.8, 12.5, 0.35), (6.4, 3.5, 1.25), oak_m),
        k.box("aft_castle", (3.6, 3.5, 1.8), (6.4, 8.2, 2.2), oak_m),
        k.cyl("main_mast", 0.2, 9.5, (6.4, 3.2, 1.3), oak_m, seg=10, r2=0.12),
        k.cyl("yard_arm", 0.1, 6.2, (3.3, 3.0, 7.6), oak_m, seg=8, rot=(0, 90, 0)),
        a4.drape(k, 3.6, 9.2, 7.6, 4.8, 2.85, sail_m, folds=4, depth=0.35, name="ship_sail", sag=0.4),
        k.box("gangplank", (1.2, 4.5, 0.14), (3.6, 2.5, 1.38), oak_m, rot=(0, 0, 75)),
    ]
    for o in ship:
        k.tag(o, "ship")
    # terracotta amphorae, cargo crates, coiled ropes
    terra_m = k.mat("terracotta", (0.68, 0.28, 0.14), rough=0.65)
    rope_m = k.mat("hemp_rope", (0.62, 0.5, 0.28), rough=0.9)
    cargo = []
    for i in range(18):
        px, py = rnd.uniform(-2.6, 1.6), rnd.uniform(-6.5, 10.5)
        if i % 3 == 0:
            cargo.append(k.box(f"crate{i}", (0.75, 0.75, 0.65), (px, py, 1.62), oak_m, rot=(0, 0, rnd.uniform(0, 45))))
        elif i % 3 == 1:
            cargo.append(k.sphere(f"amphora{i}", 0.28, (px, py, 1.62), terra_m, seg=12, scale=(0.85, 0.85, 1.35)))
        else:
            cargo.append(k.torus(f"rope{i}", 0.32, 0.08, (px, py, 1.38), rope_m, seg=20, minor=6))
    for o in cargo:
        k.tag(o, "cargo")
    # dockworkers along quay and gangplank
    w_skin = k.mat("worker_skin", (0.42, 0.22, 0.12), rough=0.55)
    w_cloth = k.mat("worker_cloth", (0.85, 0.8, 0.68), rough=0.75)
    workers = []
    for i, (wx, wy, f) in enumerate([(-1.2, -3.2, -40), (0.8, 0.2, -80), (2.2, 2.4, -90), (-0.5, 4.6, 20),
                                     (1.4, 6.2, 130), (-2.4, -0.5, 60), (5.5, 3.5, 80), (0.2, -5.4, 10)]):
        workers.append(a4.sage(k, (wx, wy, 1.3), face=f, seated=False, skin=w_skin, cloth=w_cloth, beard=False, look_up=0, palms=False, scale=0.9, name=f"dockworker{i}", seed=i))
    for o in workers:
        k.tag(o, "workers")
    k.camera((-13.5, -14.5, 12.8), (1.0, 2.2, 1.2), lens=44)
    k.post(kuwahara=4, mist=(25, 110, (0.76, 0.78, 0.72), 0.35), vignette=0.22, contrast=8, saturation=1.12)
