"""REF-0257 (reel, middle beats): Kurukshetra siege beat. A saffron-dhoti warrior (Arjuna rig standing in for the
mace brawler, no Bhima rig) swings a gada up at a colossal horned, tusked demon brute lunging in from the right,
among burning temple pillars and a ruined rampart, under an overcast slate sky choked with bronze war dust; fireball
streaks, embers and flying debris. Dynamic tilted low angle. Our hero and kit only. 9:16."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Siege: Gada Against the Horned Brute"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Saffron-dhoti warrior swinging a mace", src="middle_beats", tags=["hero"], min=0.03),
    dict(item="Colossal horned demon brute looming over him", src="start_beats / shot_scale", tags=["demon"], min=0.08),
    dict(item="Burning temple pillars and ruined rampart", src="start_beats / blender_tasks", tags=["ruins"], min=0.06),
    dict(item="Streaking fireballs, embers and flying debris", src="vfx", tags=["fx"], min=0.004),
    dict(item="Dynamic tilted low angle with giant-monster looming perspective", src="camera_angle",
         cam=dict(z_max=1.2, pitch_min=4)),
    dict(item="Overcast stormy daylight through golden-brown war dust, punched by orange fire", src="lighting",
         visual=True),
    dict(item="Dusty bronze-ochre, smoky charcoal, slate sky, saffron accents, ember orange", src="palette",
         visual=True),
]
VISUAL = {
    5: "partial: bronze war-dust haze and orange fire on the pillars read; the sky is dusty tan, not stormy slate, and there is no real smoke volume (kept cheap)",
    6: "partial: bronze-ochre, charcoal brute and ember orange dominate; saffron dhoti accent is small and the slate sky tone is missing",
}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as A1
    import _agent3 as A3
    import _agent4 as A4
    rnd = random.Random(257)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.22, 0.24, 0.27), horizon=(0.62, 0.48, 0.3), ground=(0.2, 0.15, 0.1), strength=0.9)
    k.ground(size=300, c1=(0.24, 0.17, 0.1), c2=(0.38, 0.28, 0.17), scale=0.5, bump=0.5)
    # ruins: burning temple pillars and a broken rampart behind the fight
    stone = k.mat_noise("stone", (0.28, 0.22, 0.16), (0.42, 0.34, 0.24), scale=2.5, rough=0.9, bump=0.4)
    R = []
    for i, (x, y, hh) in enumerate([(-4.5, 7, 7.0), (-1.5, 9, 4.2), (2.0, 8, 8.0), (5.5, 10, 3.0), (-7.5, 11, 6.0)]):
        R.append(k.pillar((x, y, 0), h=hh, r=0.55, m=stone, name=f"pillar{i}"))
    R.append(k.box("rampart", (22, 1.6, 4.0), (0, 15, 2.0), stone))
    for i in range(7):
        R.append(k.box(f"merlon{i}", (1.4, 1.6, 1.2), (-9 + i * 3, 15, 4.6), stone))
    R += [o for o in A3.rocks(k, (0, 4, 0), (7, 3), 10, r=(0.3, 0.9), m=stone, seed=3, name="rubble")]
    for o in R:
        k.tag(o, "ruins")
    fire = k.emission("fire", (1.0, 0.45, 0.08), 10)
    core = k.emission("fire_core", (1.0, 0.8, 0.35), 12)
    for j, (x, y, z) in enumerate([(-4.5, 6.6, 7.0), (2.0, 7.6, 8.0), (-6, 14.1, 5.2), (3, 14.1, 5.2), (7.5, 14.1, 5.2)]):
        for i in range(4):
            o = A3.flame_shape(k, f"fl{j}_{i}", (x - 0.45 + i * 0.3, z), rnd.uniform(1.2, 2.2), 0.6, fire, sway=0.35,
                               phase=i, y=y)
            k.tag(o, "ruins")
        k.tag(A3.flame_shape(k, f"flc{j}", (x, z), 0.8, 0.4, core, y=y - 0.05), "ruins")
        k.light("POINT", (x, y - 1.0, z + 0.8), color=(1.0, 0.45, 0.12), energy=1500, size=1.0)
    # distant battle line in the dust
    k.soldier_line(-14, 14, 22, 26, kind="krk_kaurava_soldier", m=k.silhouette_mat(), seed=4, tag_name="crowd")
    # colossal horned, tusked demon brute lunging in from the right toward the hero
    dm = k.mat_noise("brute", (0.08, 0.06, 0.05), (0.18, 0.13, 0.09), scale=3.0, rough=0.7, bump=0.5)
    eye = k.emission("brute_eye", (1.0, 0.35, 0.05), 20)
    d = A4.titan(k, dm, eye, name="brute")
    d.rotation_euler = (0, math.radians(-12), math.radians(200))
    d.scale = (1.35, 1.35, 1.35)
    d.location = (5.2, 7.0, 4.2)
    tusk_m = k.mat("tusk", (0.75, 0.68, 0.55), 0.5)
    k.tag(d, "demon")
    bpy.context.view_layer.update()
    hp = d.matrix_world @ Vector((2.5, 0, 0.8))
    for s in (-1, 1):
        k.tag(A4.tusk(k, (hp.x, hp.y + s * 0.4, hp.z - 0.3), 1.2, tusk_m, curl=0.5, side=s, r=0.18, name=f"tusk{s}"), "demon")
    # the warrior: saffron dhoti hero, mace raised high across the body
    h = k.hero("arjuna", (-1.0, 0, 0), face=-60, pose_name="sword_draw", tag_name="hero")
    A3.no_hero_subsurf()
    bpy.context.view_layer.update()
    hand = A1.bone_pt(h, ["hand_fk.R", "hand_ik.R"], "tail") or Vector((-1.2, -0.2, 1.9))
    gold = k.mat("gada_gold", (0.8, 0.55, 0.2), 0.3, metal=1.0)
    wood = k.mat("gada_haft", (0.25, 0.14, 0.06), 0.6)
    top = hand + Vector((0.35, 0.1, 0.75))
    k.tag(A4.tube(k, [tuple(hand - (top - hand) * 0.2), tuple(top)], 0.035, 0.04, wood, name="haft"), "hero")
    k.tag(k.sphere("gada_head", 0.22, tuple(top), gold, seg=24, scale=(1, 1, 1.25)), "hero")
    # fireballs streaking across, embers and flying debris
    fb = k.emission("fireball", (1.0, 0.55, 0.12), 25)
    tail = k.emission("fb_tail", (1.0, 0.35, 0.05), 6)
    X = []
    for i, (p, dv) in enumerate([((-3.5, 5, 5.5), (-1, 0, 0.35)), ((1.0, 6, 7.0), (-1, 0, 0.2)), ((-5.5, 3, 3.2), (-1, 0, 0.5))]):
        X.append(k.sphere(f"fb{i}", 0.28, p, fb, seg=16))
        X.append(k.ribbon(f"fbt{i}", [p, (p[0] - dv[0] * 1.5, p[1], p[2] - dv[2] * 1.5), (p[0] - dv[0] * 3.5, p[1], p[2] - dv[2] * 3.5)],
                          [0.4, 0.22, 0.02], tail, up=(0, 1, 0)))
    X.append(A1.embers(k, (0, 3, 2.5), (6, 4, 3), n=60, seed=5, name="embers"))
    X.append(A1.ash_splinters(k, (1.5, 1.5, 2.0), (3, 2, 2), n=40, seed=6, name="debris"))
    for o in X:
        if isinstance(o, (list, tuple)):
            for q in o:
                k.tag(q, "fx")
        elif o is not None:
            k.tag(o, "fx")
    # overcast key + warm fire bounce
    k.sun(azimuth=200, elevation=35, color=(0.95, 0.85, 0.7), strength=2.0)
    k.light("POINT", (0, -1.5, 1.5), color=(1.0, 0.55, 0.2), energy=300, size=1.0)
    k.camera((-2.2, -3.9, 0.65), (0.4, 2.0, 2.3), lens=24, roll=9)
    k.post(mist=(5.0, 35.0, (0.6, 0.45, 0.28), 0.55), bloom=0.3, vignette=0.3, saturation=0.95, contrast=12,
           tint=(1.0, 0.85, 0.65, 0.12))
