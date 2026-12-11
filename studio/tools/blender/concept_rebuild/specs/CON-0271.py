"""CON-0271 2.5D projection-mapped hand-illustrated isometric game diorama (Barrow & Blade / Hades aesthetic):
elevated three-quarter tactical isometric camera over stepped parchment-tan, slate-grey, and moss-olive dungeon cliffs
with crisp black comic ink outlines, engraved stone circle, warm amber braziers, crimson banners, and cool teal chasm."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Isometric 2.5D Ink-Illustrated Vyuha Dungeon Diorama"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Isometric stepped low-poly dungeon courtyard, cliffs, and pillars", src="original_shot_description / camera_plan", tags=["diorama"], min=0.28),
    dict(item="Engraved stone ritual circle on the courtyard floor", src="camera_plan", tags=["stone_circle"], min=0.025),
    dict(item="Glowing amber torch braziers casting warm pools across the stone", src="style lighting", tags=["braziers"], min=0.004),
    dict(item="Tactical hero warrior standing inside the courtyard", src="story_purpose", tags=["warrior"], min=0.008),
    dict(item="Elevated three-quarter isometric telephoto game camera", src="camera_plan / style", cam=dict(z_min=8.0, pitch_max=-20, lens_min=45)),
    dict(item="Dusty parchment tan, slate-grey, moss-olive, bold black ink outlines, warm amber braziers, and cool teal abyssal mist", src="lighting_plan / style", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(271)
    k.render_setup(samples=18, style="anime", exposure=0.1)
    k.world_sky(zenith=(0.04, 0.13, 0.15), horizon=(0.08, 0.24, 0.26), ground=(0.02, 0.07, 0.09), strength=1.0)
    k.sun(azimuth=35, elevation=48, color=(0.95, 0.92, 0.85), strength=1.8, angle=10)
    # 2.5D painted palette materials (parchment tan, weathered slate-grey, muted moss-olive)
    tan_m = a4.palette_mat("parchment_tan", [(0.58, 0.5, 0.36), (0.48, 0.4, 0.28), (0.66, 0.58, 0.42)], scale=3.0, kind="voronoi", rough=0.85, bump=0.2, grime=0.3)
    slate_m = a4.palette_mat("weathered_slate", [(0.24, 0.26, 0.28), (0.32, 0.34, 0.36), (0.18, 0.2, 0.22)], scale=4.0, kind="voronoi", rough=0.8, bump=0.25, grime=0.35)
    moss_m = a4.palette_mat("moss_olive", [(0.22, 0.28, 0.14), (0.28, 0.34, 0.17), (0.15, 0.2, 0.1)], scale=4.5, kind="voronoi", rough=0.85, bump=0.2, grime=0.25)
    crim_m = k.mat("diorama_crimson", (0.52, 0.06, 0.06), rough=0.75)
    # teal chasm plane below
    chasm_m = k.mat("teal_chasm", (0.04, 0.16, 0.18), rough=0.9, emit=(0.04, 0.18, 0.2), emit_strength=0.45)
    k.plane("chasm_void", 120, 120, (0, 0, -4.5), chasm_m)
    # stepped low-poly courtyard, rocky cliff blocks, back walls & mossy ledges
    dio = [
        k.box("main_floor", (14.0, 14.0, 2.0), (0, 0, -1.0), tan_m),
        k.box("upper_dais", (12.0, 4.5, 1.4), (0, 5.2, 0.7), slate_m),
        k.box("step_mid", (6.0, 1.5, 0.7), (0, 2.4, 0.35), slate_m),
        k.box("cliff_l", (5.0, 16.0, 5.0), (-9.2, 1.0, -1.5), slate_m),
        k.box("cliff_r", (4.5, 14.0, 4.2), (8.8, 2.0, -1.6), moss_m),
        k.box("back_wall", (14.5, 1.2, 5.5), (0, 7.6, 2.75), slate_m),
        k.box("left_wall", (1.2, 12.0, 4.2), (-6.8, 1.2, 2.1), tan_m),
    ]
    for i, (px, py, pz) in enumerate([(-5.2, 5.5, 1.4), (5.2, 5.5, 1.4), (-5.2, -3.5, 0.0), (5.2, -3.5, 0.0)]):
        dio.append(k.pillar((px, py, pz), h=4.2, r=0.42, m=slate_m, bands=3, name=f"d_pil{i}"))
    # crimson banners & mossy bushes on cliff edges
    dio.append(a4.drape(k, -3.2, -1.8, 5.2, 3.2, 6.8, crim_m, folds=4, depth=0.05, name="d_ban_l"))
    dio.append(a4.drape(k, 1.8, 3.2, 5.2, 3.2, 6.8, crim_m, folds=4, depth=0.05, name="d_ban_r"))
    for i, (mx, my, mz) in enumerate([(-8.5, -2.0, 1.2), (-8.8, 4.0, 1.2), (8.4, -1.5, 0.6), (8.6, 5.5, 0.6)]):
        dio.append(k.sphere(f"moss_bush{i}", rnd.uniform(1.1, 1.7), (mx, my, mz), moss_m, seg=10, scale=(1.2, 1.0, 0.7)))
    for o in dio:
        k.tag(o, "diorama")
    # engraved stone ritual circle on the main floor
    circ = [
        k.disc("circle_slab", 3.6, (0, -1.2, 0.03), slate_m, seg=32),
        k.torus("circle_rim", 3.4, 0.14, (0, -1.2, 0.06), tan_m, seg=48, minor=6),
        k.torus("circle_inner", 2.0, 0.1, (0, -1.2, 0.06), tan_m, seg=36, minor=6),
    ]
    for o in circ:
        k.tag(o, "stone_circle")
    # 4 corner braziers with stylized amber flames + point lights
    amber_m = k.emission("brazier_flame", (1.0, 0.52, 0.08), 10.0)
    braz = []
    for i, (bx, by) in enumerate([(-3.8, -4.6), (3.8, -4.6), (-3.8, 2.0), (3.8, 2.0)]):
        braz.append(k.cyl(f"braz_ped{i}", 0.35, 0.85, (bx, by, 0.0), slate_m, seg=8, r2=0.48))
        braz.append(k.cyl(f"braz_flame{i}", 0.28, 0.72, (bx, by, 0.85), amber_m, seg=8, r2=0.02))
        k.light("POINT", (bx, by, 1.4), color=(1.0, 0.56, 0.12), energy=260, size=0.35)
    for o in braz:
        k.tag(o, "braziers")
    # tactical warrior hero inside the stone circle + 2 silhouetted guards on the upper dais
    k.hero("arjuna", (-0.8, -1.4, 0.05), -45, "sword_draw", scale=1.05, tag_name="warrior")
    sil = k.silhouette_mat("guard_sil", (0.04, 0.04, 0.05))
    for i, gx in enumerate((-2.2, 2.2)):
        k.tag(k.kit("krk_kaurava_soldier", (gx, 4.6, 1.4), face=15 * (-1 if i == 0 else 1), scale=1.0, m=sil), "diorama")
    k.camera((-13.5, -13.5, 12.8), (0.0, 0.2, 0.8), lens=54)
    k.post(posterize=9, ink=1.0, ink_color=(0.02, 0.02, 0.02), bloom=0.4, bloom_threshold=1.2,
           mist=(22, 68, (0.06, 0.19, 0.21), 0.5), vignette=0.28, contrast=12, saturation=1.08)
