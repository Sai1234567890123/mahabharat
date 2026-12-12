"""REF-0239 Chalukyan rock-cut sandstone cave hermitage: symmetrical carved bracket colonnade leading to distant shrine."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Chalukyan Rock-Cut Cave Hermitage Colonnade"
TARGET_CELL = (3, 5)
TARGET_ROWS = 10
CHECKLIST = [
    dict(item="Symmetrical row of carved sandstone cave pillars and brackets", src="middle_beats / blender_tasks", tags=["pillars"], min=0.18),
    dict(item="Rock-cut Badami terracotta sandstone cave walls, floor, and ceiling", src="art_style / palette", tags=["cave"], min=0.35),
    dict(item="Recessed Vishnu/Shiva sanctum shrine at end of cave corridor", src="middle_beats", tags=["shrine"], min=0.025, where="center"),
    dict(item="Meditative sage figure seated/standing in cave sanctuary", src="mahabharata_application", tags=["sage"], min=0.015),
    dict(item="Eye-level symmetrical shrine corridor framing", src="shot_scale / camera_angle", cam=dict(lens_max=34)),
    dict(item="Deep cool-warm bounced cave darkness lit by sunlit veranda spill", src="lighting / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import bpy
    import _agent3
    k.render_setup(samples=20, style="photoreal", exposure=-0.05)
    k.world_sky(zenith=(0.24, 0.42, 0.65), horizon=(0.76, 0.56, 0.38), ground=(0.22, 0.10, 0.05), strength=0.75)

    # Badami terracotta-rust sandstone rock-cut cave interior
    terracotta = k.mat_noise("badami_sand", (0.28, 0.11, 0.055), (0.52, 0.22, 0.10), scale=2.2, rough=0.82, bump=0.55)
    cave_dark = k.mat_noise("cave_umber", (0.10, 0.045, 0.025), (0.22, 0.10, 0.05), scale=1.8, rough=0.9, bump=0.45)

    cave_objs = [
        k.plane("cave_floor", 18, 30, (0, 8, 0), terracotta),
        k.box("cave_roof", (14, 24, 1.5), (0, 8, 4.9), cave_dark),
        k.box("cave_wall_L", (1.2, 24, 5.5), (-4.4, 8, 2.5), cave_dark),
        k.box("cave_wall_R", (1.2, 24, 5.5), (4.4, 8, 2.5), cave_dark),
        k.box("cave_back", (12, 1.2, 5.5), (0, 15.5, 2.5), cave_dark),
    ]
    for o in cave_objs:
        k.tag(o, "cave")

    # Symmetrical rock-cut pillars with carved bracket capitals
    for side in (-1, 1):
        for i, y in enumerate((-1.0, 2.2, 5.4, 8.6, 11.8)):
            x = side * 2.15
            pil = k.pillar((x, y, 0.0), h=3.4, r=0.34, m=terracotta, bands=4, name=f"cave_pil_{side}_{i}")
            br = k.box(f"bracket_{side}_{i}", (1.1, 0.45, 0.38), (x - side * 0.25, y, 3.85), terracotta)
            k.tag(pil, "pillars"); k.tag(br, "pillars")
        for y in (0.6, 3.8, 7.0, 10.2):
            k.tag(k.box(f"beam_{side}_{y}", (0.55, 3.2, 0.45), (side * 2.15, y, 4.15), cave_dark), "pillars")

    # Recessed shrine niche at end of cave corridor
    shrine = k.guardian_statue((0.0, 14.0, 0.0), h=2.6, m=terracotta, face=0.0, weapon="none", name="cave_shrine")
    k.tag(shrine, "shrine")

    # Meditative Rishi / Sage in cave sanctuary
    sage = k.hero("krishna", (-0.85, 7.2, 0.0), face=-22, pose_name="kneel", scale=0.95, tag_name="sage")
    sage.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Warm sunlit veranda spill from front-left & subtle shrine diya glow
    k.sun(azimuth=-58, elevation=28, color=(1.0, 0.80, 0.52), strength=4.2, angle=4.0)
    k.light("AREA", (-4.5, -3.5, 2.4), color=(1.0, 0.78, 0.48), energy=1400, size=3.0, target=(0.0, 5.0, 1.5))
    k.light("POINT", (0.0, 12.8, 1.2), color=(1.0, 0.58, 0.18), energy=320, size=0.3)

    k.camera((0.0, -4.5, 1.4), (0.0, 10.0, 1.6), lens=28)
    k.post(mist=(6, 32, (0.14, 0.07, 0.04), 0.38), bloom=0.3, bloom_threshold=0.92, contrast=10, vignette=0.35)
