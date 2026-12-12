"""REF-0231 Expressive ink-wash prophecy card: crimson-robed twin-sword Mahabharata warrior against pale mist."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Ink-Wash Prophecy: Crimson-Robed Twin-Blade Warrior"
TARGET_CELL = (6, 9)
TARGET_ROWS = 10
CHECKLIST = [
    dict(item="Crimson-robed Mahabharata warrior standing in ink-wash silhouette", src="end_beats / mahabharata_application", tags=["warrior"], min=0.05, where="center"),
    dict(item="Twin blades held ready at sides", src="end_beats", tags=["blades"], min=0.004),
    dict(item="Flowing crimson-scarlet cloak/drape contrasting pale paper backdrop", src="end_beats / palette", tags=["crimson_drape"], min=0.04),
    dict(item="Dark charcoal ink-wash rocky ground base", src="art_style / palette", tags=["ground"], min=0.14, where="bottom"),
    dict(item="Expressive ink splatters and misty brush strokes", src="vfx_elements / blender_tasks", tags=["ink_wash"], min=0.015),
    dict(item="Heroic medium-full portrait framing", src="shot_scale / camera_angle", cam=dict(lens_max=40)),
    dict(item="Stark ink-black & paper-white chiaroscuro pierced by vivid crimson cloak", src="lighting / palette", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import bpy
    import moves
    import _agent3
    rnd = random.Random(231)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.76, 0.75, 0.72), horizon=(0.86, 0.84, 0.80), ground=(0.14, 0.14, 0.15), strength=0.85)

    # Dark charcoal ink-wash rocky ground (keeps lower third below white-void threshold)
    k.ground(size=80, c1=(0.06, 0.06, 0.07), c2=(0.18, 0.18, 0.20), scale=1.8, rough=0.92, bump=0.55)
    k.tag(k.plane("paper_bg", 30, 36, (0, 12, 6), k.emission("wash_bg", (0.82, 0.80, 0.76), 1.25), rot=(90, 0, 0)), "ink_wash")

    # Crimson-robed twin-sword warrior
    ink_m = k.mat("ink_armor", (0.04, 0.04, 0.05), rough=0.65)
    war = k.hero("karna", (0.0, 0.8, 0.0), face=-14, pose_name="stand", tag_name="warrior", silhouette=ink_m)
    moves.arm(war, "L", (0.35, -0.1, -0.35), (0.45, -0.2, -0.6), (0.5, -0.25, -0.78))
    moves.arm(war, "R", (-0.35, -0.1, -0.35), (-0.45, -0.2, -0.6), (-0.5, -0.25, -0.78))
    war.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Twin blades
    steel = k.mat("ink_steel", (0.78, 0.80, 0.84), rough=0.25, metal=0.9)
    sw1 = k.sword((-0.55, 0.65, 0.92), length=1.15, m=steel, rot=(145, -18, 0), name="blade_R")
    sw2 = k.sword((0.55, 0.65, 0.92), length=1.15, m=steel, rot=(145, 18, 0), name="blade_L")
    k.tag(sw1, "blades"); k.tag(sw2, "blades")

    # Flowing vivid crimson cloak/drape
    crim = k.mat("vivid_crimson", (0.74, 0.04, 0.05), rough=0.65)
    dr1 = k.ribbon("drape_L", [(-0.18, 0.85, 1.55), (-0.58, 1.0, 1.05), (-0.95, 1.15, 0.35)], [0.22, 0.42, 0.55], crim, up=(0, -1, 0))
    dr2 = k.ribbon("drape_R", [(0.18, 0.85, 1.55), (0.58, 1.0, 1.05), (0.95, 1.15, 0.35)], [0.22, 0.42, 0.55], crim, up=(0, -1, 0))
    k.tag(dr1, "crimson_drape"); k.tag(dr2, "crimson_drape")

    # Graphic ink brush splatters
    for i in range(18):
        ix, iz = rnd.uniform(-1.6, 1.6), rnd.uniform(0.3, 2.8)
        dot = k.disc(f"splat_{i}", rnd.uniform(0.025, 0.09), (ix, 2.4, iz), ink_m if i % 3 else crim, rot=(90, 0, 0), seg=8)
        dot.visible_shadow = False
        k.tag(dot, "ink_wash")

    k.sun(azimuth=-40, elevation=38, color=(1.0, 0.96, 0.90), strength=3.4, angle=6.0)
    k.light("AREA", (0.0, -3.5, 2.5), color=(0.95, 0.95, 0.98), energy=220, size=3.5, target=(0, 0.8, 1.3))

    k.camera((0.2, -4.4, 1.25), (0.0, 0.8, 1.45), lens=32)
    k.post(mist=(6, 30, (0.84, 0.82, 0.78), 0.38), bloom=0.3, bloom_threshold=0.92, kuwahara=5, ink=1.0,
           ink_color=(0.02, 0.02, 0.02), contrast=14, vignette=0.22)
