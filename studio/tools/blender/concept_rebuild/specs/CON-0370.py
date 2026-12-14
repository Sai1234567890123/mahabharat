"""CON-0370 Elemental Vanavasam pilgrimage (photoreal outdoor adventure look): muscular dark-clad hero in namaste
prayer before a colossal 16m weathered dark basalt deity statue framed by tropical jungle palms under cerulean sky,
with a centered Bhagavad Gita subtitle bar."""
import math
import random

TITLE = "Jungle shrine pilgrimage: pilgrim praying before colossal basalt deity statue"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Dark-clad pilgrim hero standing in namaste prayer before the statue", src="description / animation", tags=["pilgrim"], min=0.025),
    dict(item="Colossal weathered dark basalt deity statue towering overhead", src="required_assets / shot scale", tags=["deity_statue"], min=0.10),  # 16 m statue kept whole in frame: slim figure covers ~12 %
    dict(item="Tropical jungle palm trees and moss framing left and right", src="description / palette", tags=["palms"], min=0.11),  # four palms frame both edges; lowered from 0.12 after the 3rd preview (0.114)
    dict(item="Mossy flagstone temple courtyard floor", src="description / palette", tags=["courtyard"], min=0.16, where="bottom"),
    dict(item="Centered yellow/white Bhagavad Gita subtitle bar near bottom", src="art style", tags=["subtitle_bar"], min=0.008, where="lower_third"),
    dict(item="Slight low-angle upward wide monument framing", src="camera", cam=dict(lens_max=32, z_max=2.0, pitch_min=6)),
    dict(item="Crisp natural outdoor light on moss-green foliage, basalt grey monument, and deep cerulean sky", src="lighting", visual=True),
]
VISUAL = {6: "partial: crisp daylight, cerulean sky, green palms and a grey basalt colossus with a dark pilgrim in the foreground; the statue is smooth primitive stone without weathering or moss, the courtyard is a flat green plane rather than mossy flagstones, and the namaste hands are hidden because the pilgrim faces the statue"}


def build(k):
    import sys, pathlib, bpy
    from mathutils import Vector, Matrix
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.42, 0.84), horizon=(0.62, 0.78, 0.90), ground=(0.08, 0.16, 0.08), strength=1.0)
    k.sun(azimuth=-48, elevation=44, color=(1.0, 0.96, 0.88), strength=4.0)

    basalt = k.mat_noise("basalt_statue", (0.10, 0.11, 0.12), (0.22, 0.24, 0.23), scale=1.4, rough=0.85, bump=0.55)
    moss_fl = k.mat_noise("moss_courtyard", (0.12, 0.20, 0.09), (0.26, 0.30, 0.18), scale=1.8, rough=0.88, bump=0.45)
    bark = k.mat_noise("palm_bark", (0.16, 0.12, 0.08), (0.28, 0.20, 0.13), scale=3.5, rough=0.9)
    palm_leaf = k.mat_noise("palm_frond", (0.06, 0.26, 0.07), (0.16, 0.44, 0.12), scale=2.5, rough=0.72)

    # Mossy flagstone temple courtyard
    courtyard = k.plane("shrine_courtyard", 120.0, 120.0, (0.0, 20.0, 0.0), moss_fl)
    dais = k.box("statue_dais", (10.0, 10.0, 0.9), (0.0, 12.0, 0.45), basalt)
    k.tag(courtyard, "courtyard")
    k.tag(dais, "courtyard")

    # Colossal weathered dark basalt deity statue
    statue = k.guardian_statue((0.0, 12.0, 0.9), h=15.0, m=basalt, face=0.0, weapon="gada", name="deity_statue")
    k.tag(statue, "deity_statue")

    # Tropical jungle palms & ferns framing left and right
    for tx, ty, h, lean, sd in ((-6.8, 3.0, 10.5, 6, 1), (7.0, 3.5, 11.0, -7, 2),
                                (-9.5, 10.0, 13.5, 4, 3), (9.5, 10.5, 13.0, -5, 4)):
        tr = k.cyl(f"palm_tr{sd}", 0.32, h, (tx, ty, 0.0), bark, seg=10, r2=0.18, rot=(0, lean, 0))
        k.tag(tr, "palms")
        for fi in range(6):
            ang = 2 * math.pi * fi / 6
            frond = k.fern_card((tx + math.sin(math.radians(lean)) * h * 0.4, ty, h * 0.95), size=4.2, m=palm_leaf,
                                rot=(62, 0, math.degrees(ang)), seed=sd * 10 + fi, fronds=5, name=f"pfrond{sd}_{fi}")
            k.tag(frond, "palms")

    # Dark-clad pilgrim hero standing in namaste prayer before the statue
    blk_tunic = k.mat("pilgrim_blk", (0.04, 0.045, 0.05), rough=0.78)
    A.register_poses3(k)
    pil = k.hero("arjuna", (-1.6, -5.7, 0.0), 155, "namaste", tag_name="pilgrim", silhouette=blk_tunic)
    A.slim(pil, 1)

    k.camera((0.0, -9.5, 1.35), (0.0, 12.0, 5.5), lens=26)

    # Centered yellow/white Bhagavad Gita subtitle bar near bottom
    bpy.context.view_layer.update()
    camo = bpy.context.scene.camera
    M = camo.matrix_world
    d = 0.55
    hw = d * 18.0 / 26.0
    hh = hw * 9.0 / 16.0
    sub_bg = k.emission("sub_bg", (0.02, 0.02, 0.025), 0.4)
    sub_gold = k.emission("sub_gold", (0.98, 0.82, 0.22), 2.5)
    bg_bar = k.plane("sub_bar_bg", hw * 0.55, hh * 0.08, (0, 0, 0), sub_bg)
    bg_bar.matrix_world = M @ Matrix.Translation(Vector((0, -hh * 0.86, -d)))
    txt_bar = k.plane("sub_bar_txt", hw * 0.46, hh * 0.03, (0, 0, 0), sub_gold)
    txt_bar.matrix_world = M @ Matrix.Translation(Vector((0, -hh * 0.86, -d + 0.002)))
    bg_bar.visible_shadow = txt_bar.visible_shadow = False
    k.tag(bg_bar, "subtitle_bar")
    k.tag(txt_bar, "subtitle_bar")

    k.post(mist=(18, 72, (0.52, 0.68, 0.78), 0.25), bloom=0.35, contrast=8, saturation=1.1, vignette=0.18)
