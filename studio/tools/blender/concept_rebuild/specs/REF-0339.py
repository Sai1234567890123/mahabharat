"""REF-0339 slide 5 as a Mahabharata frame (9:16, classical academic oil-painting look): arrow-pierced Bhishma stands
tall in silver armour on his chariot on the tenth day at Kurukshetra, white-bearded, arrows bristling from his chest
and arms, gold-trimmed chariot wheel beside him, horses rearing ahead, dusty field and distant ranks fading into
golden-hour haze under sunlit clouds. Heroic low-angle chariot portrait, warm chiaroscuro.
(The arjuna rig is hue-tinted silver over its whole baked texture; beard and arrows are primitives.)"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Bhishma Stands Pierced on His Chariot"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Bhishma in silver armour, white-bearded, standing tall, centre frame", src="middle_beats", tags=["bhishma"], min=0.04, where="center"),
    dict(item="Arrows piercing his body", src="middle_beats", tags=["arrows"], min=0.002),
    dict(item="Ornate gold-trimmed chariot with a big wheel", src="middle_beats / blender_tasks", tags=["chariot"], min=0.04),
    dict(item="Dusty battlefield in golden haze", src="shot_scale / atmosphere", tags=["field"], min=0.01),
    dict(item="Sunlit sky clouds", src="vfx_elements", tags=["clouds"], min=0.03, where="top"),
    dict(item="Heroic low-angle chariot portrait", src="camera_angle", cam=dict(z_max=1.6, pitch_min=5)),
    dict(item="Warm golden-hour sheen with deep umber chiaroscuro; burnished gold, silver, ivory, crimson accents; painterly oil look", src="lighting / palette / art_style", visual=True),
]
# VISUAL judged on preview 2 (same camera as the final spec); the current preview PNG is stale (horse-heavy camera 3)
VISUAL = {6: "partial: warm golden-hour haze, burnished gold wheel and rails, crimson drape, silvery Bhishma bristling with arrows against sunlit clouds read; the kuwahara oil look is weak, chiaroscuro is shallow, the near wheel and deck crowd the lower half, and the horses sit out of frame (kept in the scene)"}


def build(k):
    import bpy
    import _agent1 as a1
    import _agent2 as A
    rnd = random.Random(339)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.2, 0.3, 0.5), horizon=(1.0, 0.72, 0.42), ground=(0.2, 0.14, 0.08), strength=1.0,
                sun_dir=(-0.8, 0.5, 0.25), sun_color=(1.0, 0.75, 0.45), sun_glow=1.5, glow_size=0.01)
    k.sun(azimuth=120, elevation=16, color=(1.0, 0.72, 0.42), strength=4.0)
    k.ground(size=600, c1=(0.3, 0.2, 0.11), c2=(0.45, 0.32, 0.18), scale=0.5, bump=0.5)
    k.tag(k.box("field_patch", (40, 40, 0.02), (0, 15, 0.01), k.mat_noise("dust_field", (0.32, 0.22, 0.12), (0.5, 0.36, 0.2), scale=0.4, rough=0.95, bump=0.4)), "field")
    cam = Vector((-2.4, -4.6, 1.0))
    # chariot: deck, low gold-trimmed rails, one big near wheel, pole to the horses
    wood = k.mat("ch_wood", (0.28, 0.12, 0.05), 0.6)
    gold = k.mat("ch_gold", (0.85, 0.6, 0.22), 0.3, metal=1.0)
    red = k.mat("ch_red", (0.5, 0.05, 0.03), 0.7)
    C = [k.box("deck", (2.8, 1.8, 0.2), (0, 0, 1.0), wood),
         k.box("rail_front", (0.12, 1.8, 0.45), (-1.35, 0, 1.32), gold),
         k.box("rail_side", (2.8, 0.08, 0.35), (0, -0.88, 1.28), gold),
         k.box("drape", (2.4, 0.04, 0.55), (0.1, -0.92, 0.85), red),
         k.box("pole", (5.0, 0.12, 0.12), (-3.6, 0, 1.0), wood),
         k.cyl("flagpole", 0.04, 6.0, (1.3, 0.7, 1.1), wood, seg=8),
         k.box("flag", (1.2, 0.03, 0.7), (1.9, 0.7, 6.6), k.mat("flag_m", (0.9, 0.88, 0.8), 0.7))]
    C.append(k.wheel((0.8, -1.05, 1.15), r=1.15, spokes=12, m=wood, rim_m=gold, face=90, name="wheel_n"))
    C.append(k.wheel((0.8, 1.05, 1.15), r=1.15, spokes=12, m=wood, rim_m=gold, face=90, name="wheel_f"))
    for o in C:
        k.tag(o, "chariot")
    # horses ahead (kit team) facing -X
    k.tag(k.kit("krk_horse_team", (-6.6, 0, 0), 90, 1.0), "horses")
    # Bhishma: arjuna rig tinted silver, white beard and hair, arrows
    h = k.hero("arjuna", (-0.3, -0.1, 1.1), face=-20, pose_name="braced", tag_name="bhishma")
    a1.tint_hero(h, (0.78, 0.8, 0.86), fac=0.6)
    bpy.context.view_layer.update()
    hd = (h.rig.matrix_world @ h.pb["head"].matrix).translation
    white = k.mat("beard_white", (0.92, 0.9, 0.86), 0.7)
    beard = k.cyl("beard", 0.08, 0.24, tuple(hd + Vector((0, -0.11, -0.2))), white, seg=12, r2=0.02, rot=(180, 0, 0))
    beard.location = hd + Vector((0.0, -0.12, 0.02))
    k.tag(beard, "bhishma")
    k.tag(k.sphere("hair_white", 0.11, tuple(hd + Vector((0, 0.02, 0.17))), white, seg=12, scale=(1, 1.1, 0.6)), "bhishma")
    shaft = k.mat("arrow_shaft", (0.55, 0.42, 0.25), 0.6)
    fl = k.mat("arrow_head", (0.1, 0.1, 0.1), 0.4, metal=0.8)
    for i in range(12):
        tgt = Vector((-0.3 + rnd.uniform(-0.18, 0.18), -0.1 + rnd.uniform(-0.08, 0.08), 1.1 + rnd.uniform(0.85, 1.55)))
        d = Vector((rnd.uniform(-1.0, -0.4), rnd.uniform(-0.9, -0.3), rnd.uniform(-0.1, 0.3))).normalized()
        k.tag(k.arrow(tuple(tgt + d * 0.85), tuple(tgt + d * 0.05), r=0.012, m=shaft, head_m=fl, name=f"arrow{i}"), "arrows")
    # distant ranks in haze
    sil = k.silhouette_mat("rank_sil", (0.2, 0.14, 0.1))
    k.soldier_line(-30, 25, 28, 40, kind="krk_kaurava_soldier", m=sil, seed=2, tag_name="army")
    # sunlit clouds
    cm = k.mat_noise("cloud_m", (0.85, 0.7, 0.55), (1.0, 0.9, 0.75), scale=0.05, rough=1.0, bump=0.2)
    A.cloud_bank((0, 220, 95), (110, 20, 18), n=12, r=(14, 24), m=cm, seed=5, name="clouds", disp=5)
    for o in bpy.data.objects:
        if o.name.startswith("clouds"):
            k.tag(o, "clouds")
    # warm key + umber fill
    k.light("SPOT", (-5, -5, 5), color=(1.0, 0.78, 0.5), energy=2500, size=0.6, target=(-0.3, 0, 2.3), spot=25)
    k.light("AREA", (6, -6, 3), color=(0.5, 0.4, 0.35), energy=300, size=4, target=(0, 0, 2))
    k.camera(tuple(cam), (-0.2, 0, 2.5), lens=42)
    k.post(mist=(20, 120, (0.9, 0.68, 0.42), 0.35), bloom=0.3, kuwahara=6, vignette=0.4, contrast=12, saturation=1.05)
