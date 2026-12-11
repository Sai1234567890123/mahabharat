"""CON-0189 Wide master action shot: still hero anchored left vs tangled pile of armored guards flung skyward right."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Still Hero Left vs Airborne Guard Pile Right"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Motionless hero anchored cleanly on the left third", src="description / animation", tags=["hero"], min=0.02, where="left"),
    dict(item="Tangled group of armored guards catapulted airborne on right two-thirds", src="description / animation", tags=["guards"], min=0.03, where="right"),
    dict(item="Warm sandstone courtyard and sage-jade palace eaves behind", src="lighting / palette", tags=["courtyard"], min=0.30),
    dict(item="Billowing dust puffs and graphic gold-white diagonal strike smear", src="story_purpose / lighting", tags=["smear"], min=0.008),
    dict(item="Steady eye-level wide staging exposing stillness-vs-chaos contrast", src="camera", cam=dict(lens_max=34, z_max=2.0)),
    dict(item="Warm late-afternoon diagonal sunlight across pale courtyard stone and jade roofs", src="lighting", visual=True),
    dict(item="Classic Studio Mir / Avatar 2D cel-shaded action look", src="style / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render", 6: "pending: ready for L4 render"}


def build(k):
    import bpy
    import _agent3
    rnd = random.Random(71)
    k.render_setup(samples=20, style="anime", exposure=-0.05)
    k.world_sky(zenith=(0.25, 0.42, 0.56), horizon=(0.86, 0.74, 0.52), ground=(0.42, 0.34, 0.24), strength=0.82)

    # Sandstone courtyard + sage/jade palace pavilion walls and tiered eaves
    stone = k.mat_noise("courtyard_stone", (0.58, 0.48, 0.35), (0.72, 0.62, 0.46), scale=1.8, rough=0.85, bump=0.15)
    jade = k.mat_noise("jade_eaves", (0.14, 0.34, 0.26), (0.24, 0.46, 0.35), scale=2.5, rough=0.65, bump=0.1)
    wall_m = k.mat("sage_wall", (0.34, 0.44, 0.36), rough=0.8)

    ct_objs = [
        k.plane("courtyard_floor", 60, 60, (0, 12, 0), stone),
        k.box("palace_wall", (36, 1.5, 4.5), (0, 12.0, 2.25), wall_m),
        k.box("eave_lower", (38, 3.6, 0.45), (0, 11.4, 4.6), jade, rot=(12, 0, 0)),
        k.box("pav_body", (14, 5.0, 3.8), (0.5, 14.0, 6.2), wall_m),
        k.box("eave_upper", (17, 6.6, 0.6), (0.5, 13.6, 8.3), jade, rot=(14, 0, 0)),
    ]
    for px in (-10, -5, 0, 5, 10):
        ct_objs.append(k.pillar((px, 10.6, 0.0), h=4.0, r=0.35, m=stone, name=f"ct_pil_{px}"))
    for o in ct_objs:
        k.tag(o, "courtyard")

    # Motionless hero anchored cleanly on left third
    arj = k.hero("arjuna", (-3.4, 0.6, 0.0), face=-22, pose_name="stand", tag_name="hero")
    arj.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Tangled chaotic airborne pile of armored guards catapulted on right two-thirds
    guard_m = k.mat("guard_charcoal", (0.12, 0.14, 0.16), rough=0.55, metal=0.6)
    g_src = k.kit("krk_kaurava_soldier", (1.6, 1.8, 1.4), face=-40, scale=1.05, m=guard_m)
    g_src.rotation_euler = (math.radians(65), math.radians(-35), math.radians(40))
    k.tag(g_src, "guards")
    guard_spots = [
        (2.2, 2.0, 2.3, (125, 40, -25)),
        (2.8, 1.6, 1.5, (-55, 80, 110)),
        (3.4, 2.4, 2.7, (160, -25, 65)),
        (3.8, 1.9, 1.8, (40, 115, -70)),
        (4.3, 2.6, 1.2, (-85, -45, 30)),
        (2.5, 2.8, 3.1, (95, 60, 140)),
        (1.8, 2.5, 0.9, (-35, 110, -15)),
        (4.6, 2.1, 2.4, (140, -70, 50)),
    ]
    for gx, gy, gz, grot in guard_spots:
        gi = k.instance(g_src, (gx, gy, gz), scale=rnd.uniform(0.95, 1.1))
        gi.rotation_euler = [math.radians(a) for a in grot]
        k.tag(gi, "guards")

    # Billowing stylized dust puffs & graphic diagonal gold-white strike smear
    dust_m = k.mat("cel_dust", (0.72, 0.68, 0.60), rough=0.9)
    for i in range(12):
        dp = (1.5 + rnd.uniform(-0.8, 3.4), 1.8 + rnd.uniform(-0.6, 1.4), 0.4 + rnd.uniform(0, 1.6))
        d = k.sphere(f"dust_{i}", rnd.uniform(0.42, 0.95), dp, dust_m, seg=12, scale=(1.2, 0.85, 0.9))
        k.tag(d, "smear")
    strike = k.smear((-0.5, 1.0, 1.45), 2.8, -12, 36, width=0.28, color=(1.0, 0.94, 0.68), strength=8.0,
                     plane_rot=(82, 18, -12), name="strike_line")
    k.tag(strike, "smear")

    # Warm late-afternoon sunlight streaming diagonally from upper-left
    k.sun(azimuth=-55, elevation=32, color=(1.0, 0.86, 0.64), strength=3.8, angle=2.0)
    k.light("AREA", (-4.0, -5.0, 4.5), color=(1.0, 0.88, 0.70), energy=650, size=5.0, target=(1.0, 1.5, 1.4))

    k.camera((0.2, -9.5, 1.55), (0.3, 1.5, 1.55), lens=28)
    k.post(bloom=0.45, bloom_threshold=0.9, posterize=12, ink=0.95, ink_color=(0.04, 0.04, 0.05), contrast=6, vignette=0.2)
