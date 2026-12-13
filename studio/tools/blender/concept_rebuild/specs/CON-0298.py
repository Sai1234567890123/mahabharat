"""CON-0298 Nocturnal forest ashram two-shot (young Karna & bearded guru Parashurama): medium eye-level clearing shot
balancing cool cyan-indigo moonlight against warm golden campfire bounce light and rising embers, with Karna at left
and Parashurama raising bow/axe at right."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Forest Ashram Night Two-Shot: Karna & Guru Parashurama"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Young Karna standing at left in the nocturnal forest clearing", src="original_shot_description", tags=["karna"], min=0.05, where="left"),
    dict(item="Bearded guru Parashurama raising bow/axe at right", src="original_shot_description", tags=["guru"], min=0.04, where="right"),
    dict(item="Misty nocturnal forest trunks and dense canopy around the clearing", src="lighting_plan / required_assets", tags=["forest"], min=0.20),
    dict(item="Warm glowing ashram campfire casting amber bounce between them", src="story_purpose", tags=["campfire"], min=0.008),
    dict(item="Eye-level theatrical two-shot camera", src="camera_plan", cam=dict(z_max=1.8)),
    dict(item="Cool cyan-indigo forest moonlight balanced with warm campfire amber bounce on white dhotis and bronze skin", src="story_purpose / lighting_plan", visual=True),
]
VISUAL = {5: "partial: cool cyan-indigo night forest with blue haze between the trunks and a warm amber campfire with rising sparks lighting the guru's white dhoti read; Karna stays mostly in shadow with a red (not pale white) dhoti, and the guru's beard does not read from this angle"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(298)
    k.render_setup(samples=20, style="3d", exposure=0.1)
    k.world_sky(zenith=(0.02, 0.05, 0.14), horizon=(0.06, 0.14, 0.28), ground=(0.015, 0.025, 0.04), strength=1.0)
    k.sun(azimuth=160, elevation=28, color=(0.35, 0.65, 1.0), strength=2.2, angle=10)
    # forest floor and surrounding ancient trees
    bark_m = k.mat_noise("ashram_bark", (0.04, 0.03, 0.025), (0.09, 0.07, 0.05), scale=1.5, rough=0.88, bump=0.7)
    leaf_m = k.mat_noise("night_canopy", (0.02, 0.06, 0.08), (0.05, 0.12, 0.14), scale=1.8, rough=0.8)
    forest = [k.ground(size=180, c1=(0.02, 0.03, 0.04), c2=(0.06, 0.07, 0.06), scale=0.6, bump=0.6)]
    for i, (tx, ty, h) in enumerate([(-5.2, 4.5, 12), (5.5, 4.8, 12), (-3.8, 10.5, 14), (3.8, 11.0, 14), (0.0, 15.0, 15)]):
        tr, ca = k.tree((tx, ty, 0), h=h, trunk_r=0.7, canopy_r=5.5, bark=bark_m, leaf=leaf_m, seed=298 + i, roots=10, name=f"ash_t{i}")
        forest += [tr, ca]
    for o in forest:
        k.tag(o, "forest")
    # young Karna at left facing toward Parashurama
    k.hero("karna", (-1.15, 1.0, 0.0), -65, "stand", scale=1.0, tag_name="karna")
    # bearded guru Parashurama at right holding bow & axe
    white_cloth = k.mat("ashram_dhoti", (0.86, 0.84, 0.78), rough=0.75)
    guru = a4.sage(k, (1.15, 1.15, 0.0), face=65, seated=False, cloth=white_cloth, beard=True, look_up=0, palms=False, scale=1.05, name="parashurama")
    gold_m = k.mat("guru_gold", (0.9, 0.65, 0.18), rough=0.25, metal=0.9)
    bw = k.bow((0.82, 0.9, 1.48), h=1.55, m=gold_m, rot=(12, 0, 65), string_m=white_cloth, name="guru_bow")
    axe = k.cyl("parashu_shaft", 0.025, 1.45, (1.42, 0.95, 0.85), bark_m, seg=8, rot=(-25, -20, 0))
    import bpy
    from mathutils import Vector
    bpy.context.view_layer.update()
    top = axe.matrix_world @ Vector((0.0, 0.0, 1.45))          # blade sits on the shaft's top end, not floating
    axe_h = k.box("parashu_blade", (0.28, 0.04, 0.22), tuple(top - axe.matrix_world.to_3x3() @ Vector((0.0, 0.0, 0.1))),
                  k.mat("axe_steel", (0.7, 0.72, 0.75), rough=0.25, metal=0.95), rot=(-25, -20, 0))
    for o in (guru, bw, axe, axe_h):
        k.tag(o, "guru")
    # warm glowing campfire between them + rising embers
    fire_m = k.emission("campfire_flame", (1.0, 0.36, 0.04), 4.5)
    core_m = k.emission("campfire_core", (1.0, 0.7, 0.25), 6.0)
    cf = [
        k.torus("fire_stones", 0.42, 0.09, (0.0, 0.95, 0.06), k.mat("stone_ring", (0.08, 0.08, 0.09), rough=0.9), seg=14, minor=6),
        k.cyl("fire_core", 0.13, 0.32, (0.0, 0.95, 0.05), core_m, seg=10, r2=0.02),
        k.cyl("fire_tongue0", 0.1, 0.52, (-0.1, 0.93, 0.05), fire_m, seg=8, r2=0.01, rot=(0, -12, 0)),
        k.cyl("fire_tongue1", 0.09, 0.44, (0.11, 0.97, 0.05), fire_m, seg=8, r2=0.01, rot=(8, 14, 0)),
        k.cyl("fire_tongue2", 0.08, 0.38, (0.02, 1.08, 0.05), fire_m, seg=8, r2=0.01, rot=(-14, 4, 0)),
        k.motes((0.0, 0.95, 1.1), (0.7, 0.5, 0.9), n=90, r=(0.008, 0.02), color=(1.0, 0.5, 0.1), strength=6.0, seed=298),
    ]
    for o in cf:
        k.tag(o, "campfire")
    k.light("POINT", (0.0, 0.95, 0.55), color=(1.0, 0.56, 0.16), energy=260, size=0.35)
    k.light("AREA", (0.0, 6.5, 4.5), color=(0.3, 0.65, 1.0), energy=650, size=4.0, target=(0.0, 1.0, 1.3))
    k.camera((0.0, -3.2, 1.35), (0.0, 1.2, 1.25), lens=35)
    k.post(mist=(8, 42, (0.06, 0.14, 0.28), 0.5), bloom=0.5, bloom_threshold=1.1, vignette=0.32, contrast=10, saturation=1.12)
