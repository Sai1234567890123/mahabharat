"""REF-0303 middle beat as an original Mahabharata palace-duel look-dev frame (9:16): Arjuna in profile drawing a
blazing golden celestial bow in a dusty carved colonnade, volumetric-looking god-rays slicing through dust, crimson
backlit drapes between the pillars, a golden chakra-mandala ring flaring behind him, embers and dust motes. Low angle."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Celestial Bow in the Dusty Colonnade"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Warrior drawing a blazing golden bow (medium combat framing)", src="middle_beats", tags=["arjuna"], min=0.05),
    dict(item="Blazing golden celestial bow and arrow", src="vfx_elements", tags=["bow"], min=0.004),
    dict(item="Carved colossal temple-palace pillars (colonnade)", src="blender_tasks / end_beats", tags=["pillars"], min=0.08),
    dict(item="Crimson backlit drapes", src="lighting / palette", tags=["drapes"], min=0.04),
    dict(item="Glowing golden chakra / mandala ring", src="start_beats / vfx_elements", tags=["chakra"], min=0.01),
    dict(item="God-rays through dust, embers and dust motes", src="lighting / atmosphere", tags=["rays"], min=0.02),
    dict(item="Low heroic upward angle", src="camera_angle", cam=dict(z_max=1.2, pitch_min=3)),
    dict(item="Warm bronze-gold and dusty amber with deep shadow brown, crimson drapes, cool cyan rim, white-gold highlights", src="palette / lighting", visual=True),
]
VISUAL = {7: "partial: warm bronze-gold dusty hall, blazing golden bow and arrow at full draw, golden chakra ring and embers; crimson drapes now hang between the pillars (gate pass) but read only as dark red bands at the edges and top, the pillars are lost in the warm haze, cyan rim barely reads, archer is frontal not in profile"}


def _bone(r, side):
    for nm in (f"hand_fk.{side.upper()}", f"DEF-hand.{side.upper()}", f"hand.{side.upper()}"):
        if nm in r.pose.bones:
            return r.matrix_world @ r.pose.bones[nm].head
    for b in r.pose.bones:
        n = b.name.lower()
        if "hand" in n and (n.endswith("." + side) or n.endswith("_" + side) or n.endswith(side)):
            return r.matrix_world @ b.head
    return None


def build(k):
    import _agent4 as a4
    from mathutils import Vector
    rnd = random.Random(303)
    k.render_setup(samples=20, style="3d", exposure=0.2)
    k.world_sky(zenith=(0.02, 0.015, 0.012), horizon=(0.08, 0.05, 0.03), strength=0.5)
    floor = k.mat_noise("hall_floor", (0.04, 0.025, 0.015), (0.12, 0.08, 0.05), scale=2, rough=0.3, bump=0.2)
    k.plane("floor", 60, 60, (0, 10, 0), floor)
    stone = k.mat_noise("pillar_stone", (0.12, 0.07, 0.035), (0.32, 0.2, 0.1), scale=3, rough=0.7, bump=0.7)
    pi = []
    for x in (-7.5, -4.5, -1.5, 1.5, 4.5, 7.5):
        pi.append(k.pillar((x, 4.0, 0), h=11, r=0.75, m=stone, bands=9, name=f"pillar{x}"))
    for x in (-5.0, 5.2):
        pi.append(k.pillar((x, -0.5, 0), h=11, r=0.9, m=stone, bands=9, name=f"fpillar{x}"))
    pi.append(k.box("back_wall", (30, 0.5, 14), (0, 6.5, 7), stone))
    for o in pi:
        k.tag(o, "pillars")
    red = k.mat("crimson_drape", (0.45, 0.02, 0.02), rough=0.8)
    red.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = 0.0
    dr = []
    # drapes hung between the pillars, just in front of the pillar row, plus one behind the mandala
    for i, x in enumerate((-6.0, -3.0, 3.0, 6.0)):
        dr.append(a4.drape(k, x - 1.1, x + 1.1, 9.0, 8.8, 3.5, red, folds=6, depth=0.15, name=f"drape{i}"))
    dr.append(a4.drape(k, -1.3, 1.3, 9.0, 8.8, 4.5, red, folds=6, depth=0.15, name="drape_c"))
    for o in dr:
        k.tag(o, "drapes")
    k.light("AREA", (0, 5.8, 6), color=(1.0, 0.15, 0.08), energy=3500, size=10, target=(0, 3.5, 5))
    # Arjuna in profile at full draw, facing +X
    h = k.hero("arjuna", (0, 1.0, 0), 90, "bow_full_draw", tag_name="arjuna")
    import bpy
    L, R = _bone(h.rig, "l"), _bone(h.rig, "r")
    if L is not None and R is not None:
        # turn the archer so the draw line (bow hand -> string hand) runs along -X: a clean profile to the camera
        dd = R - L
        h.rig.rotation_euler[2] += math.pi - math.atan2(dd.y, dd.x)
        bpy.context.view_layer.update()
        L, R = _bone(h.rig, "l"), _bone(h.rig, "r")
    gold = k.emission("celestial_gold", (1.0, 0.72, 0.25), 20)
    if L is None or R is None:
        L, R = Vector((0.7, 1.0, 1.45)), Vector((-0.1, 1.0, 1.5))
    d = (R - L)
    d.z = 0
    yaw = math.degrees(math.atan2(d.y, d.x))
    bw = [k.bow(tuple(L), h=1.7, m=gold, rot=(0, 0, yaw), draw=max(0.1, (R - L).length - 0.1), name="celestial_bow")]
    ad = (L - R).normalized()
    bw.append(k.arrow(tuple(R), tuple(L + ad * 0.35), r=0.02, m=gold, head_m=gold, name="celestial_arrow"))
    bw.append(k.sphere("bow_flare", 0.15, tuple(L), k.emission("flare_w", (1.0, 0.9, 0.7), 40)))
    for o in bw:
        k.tag(o, "bow")
    ch = a4.chakra(k, (0.2, 3.0, 1.7), 1.35, (0.4, -2.9, 0.6), color=(1.0, 0.62, 0.2), strength=3, teeth=24, name="mandala")
    k.tag(ch, "chakra")
    ry = k.light_rays((-9, 2, 13), (1.5, 1.0, 0), n=8, length=18, spread=5, width=(0.3, 1.1), color=(1.0, 0.75, 0.4), strength=0.1,
                      seed=4, name="godray")
    ry.append(k.motes((0, 1.5, 3), (5, 2.5, 3), n=500, r=(0.008, 0.025), color=(1.0, 0.7, 0.35), strength=6, seed=2, name="dust_embers"))
    for o in ry:
        k.tag(o, "rays")
    k.light("AREA", (1.5, -2.0, 2.2), color=(1.0, 0.7, 0.4), energy=250, size=1.5, target=(0, 1, 1.3))
    k.sun(azimuth=-60, elevation=40, color=(1.0, 0.75, 0.45), strength=4.0, angle=3)
    k.light("SPOT", (3.5, 3.5, 3.5), color=(0.45, 0.8, 1.0), energy=600, size=0.2, target=(0, 1, 1.4), spot=30)
    k.camera((0.3, -2.5, 0.6), (0.15, 1.0, 1.4), lens=30, dof_target=(0, 1, 1.4), fstop=4)
    k.post(mist=(6, 30, (0.25, 0.14, 0.07), 0.3), bloom=0.6, bloom_threshold=1.0, vignette=0.35, contrast=10, saturation=1.1)
