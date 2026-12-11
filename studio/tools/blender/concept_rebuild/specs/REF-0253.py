"""REF-0253 Ashwatthama's night raid: the Agneyastra charge (reel rebuild, original Mahabharata scene). Low-angle
9:16 frame from behind the warrior (Arjuna rig as Ashwatthama stand-in, tattered dark cloak): his right fist raised
and wreathed in molten orange fire, a long blade in his left hand trailing pale violet light, wet black flagstones
of a ruined camp courtyard catching the glow. High in the icy cyan fog a winged rakshasa descends, kept small in
the negative space. A low wall of fire smoulders on the far side. Cold cyan-indigo moonlight vs hot orange fire.
Gritty realistic PBR look."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Ashwatthama Charges the Agneyastra"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Warrior seen from behind, cloaked, ground-planted stance", src="camera_angle / blender_tasks", tags=["hero"],
         min=0.05),
    dict(item="Glowing orange fire gauntlet charging in his raised fist, embers", src="middle_beats / vfx_elements",
         tags=["fire"], min=0.006),
    dict(item="Winged foe descending from the fog, high in negative space", src="middle_beats / camera_angle",
         tags=["boss"], min=0.02, where="upper_half"),
    dict(item="Dark misty arena of wet stone", src="start_beats / art_style", tags=["arena"], min=0.15),
    dict(item="Pale violet sword glow", src="lighting / vfx_elements", tags=["sword"], min=0.002),
    dict(item="Low-angle behind-hero framing", src="camera_angle", cam=dict(z_max=1.3, pitch_min=5)),
    dict(item="Cold cyan-indigo moonlight and violet steel glow overtaken by molten orange firelight", src="lighting / palette",
         visual=True),
    dict(item="Gritty dark-fantasy PBR: wet stone speculars, dense fog, oppressive midnight mood", src="art_style / atmosphere",
         visual=True),
]
VISUAL = {6: "pass: icy cyan-teal fog and moonlit ruins with a cyan rim on the cloaked warrior, a pale violet blade, and a hot orange fire fist plus a low orange fire wall reflecting in the wet floor",
          7: "partial: wet flagstone reflections, dense cyan haze and a winged foe hanging high in the negative space give the oppressive midnight mood, but the fog is a smooth glow dome rather than volumetric, the fire fist reads as a soft orange disc, and the warrior is near-solid black (little PBR detail)"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent3 as A3
    import _agent4 as A4
    rnd = random.Random(13)
    cam = Vector((0.9, -3.2, 0.75))
    k.render_setup(samples=20, style="photoreal", exposure=0.3)
    k.world_sky(zenith=(0.005, 0.01, 0.03), horizon=(0.05, 0.2, 0.26), ground=(0.01, 0.01, 0.02), strength=0.8)
    k.sun(azimuth=170, elevation=35, color=(0.45, 0.7, 1.0), strength=1.2)
    # wet black flagstones and ruined stone around the courtyard
    wet = k.mat_noise("wet_stone", (0.01, 0.012, 0.018), (0.05, 0.055, 0.07), scale=3.0, rough=0.12, bump=0.6)
    fl = k.plane("floor", 120, 120, (0, 30, 0), wet)
    k.tag(fl, "arena")
    stone = k.mat_noise("ruin_stone", (0.03, 0.035, 0.045), (0.1, 0.1, 0.12), scale=2.0, rough=0.7, bump=0.7)
    for i, (x, y, hh) in enumerate([(-4.5, 6, 6), (4.8, 8, 4.5), (-6, 14, 7), (6.5, 16, 3), (-2.5, 22, 5), (3, 26, 6.5)]):
        k.tag(A3.rockcut_pillar(k, (x, y, 0), h=hh, w=0.9, m=stone, name=f"ruin{i}"), "arena")
    for o in A3.rocks(k, (0, 10, 0), (7, 8), 10, r=(0.3, 0.9), m=stone, seed=4):
        k.tag(o, "arena")
    # icy cyan fog: big soft glow shells behind the foe and low mist sheets
    k.tag(k.sphere("fog_far", 30, (0, 70, 12), k.glow_falloff("fog_far_m", (0.2, 0.75, 0.9), 0.8, 1.5), seg=32), "fog")
    # winged rakshasa descending high in the fog
    foe = k.mat("foe", (0.01, 0.012, 0.02), 0.6)
    bc = Vector((-0.8, 16.0, 11.0))
    B = [k.sphere("foe_body", 0.9, tuple(bc), foe, seg=16, scale=(0.8, 0.6, 1.4)),
         k.sphere("foe_head", 0.4, tuple(bc + Vector((0, -0.2, 1.6))), foe, seg=12),
         A4.tube(k, [bc + Vector((0.4, 0, -0.9)), bc + Vector((0.6, -0.2, -2.2)), bc + Vector((0.5, 0.1, -3.2))], 0.25, 0.12,
                 foe, name="foe_legR"),
         A4.tube(k, [bc + Vector((-0.4, 0, -0.9)), bc + Vector((-0.7, -0.3, -2.0)), bc + Vector((-0.6, 0.0, -3.0))], 0.25,
                 0.12, foe, name="foe_legL")]
    for sd in (-1, 1):
        B.append(A3.feather_wing(k, tuple(bc + Vector((sd * 0.5, 0.1, 0.8))), sd, span=6.0, m=foe, n=12, seed=sd + 7,
                                 tatter=0.45, name="foe_wing", a0=-10, a1=70))
        B.append(k.sphere(f"foe_eye{sd}", 0.06, tuple(bc + Vector((sd * 0.14, -0.55, 1.65))),
                          k.emission("foe_eye_m", (0.4, 1.0, 1.0), 30), seg=8))
    for o in B:
        k.tag(o, "boss")
    # the warrior from behind: right fist raised forward-up, blade low in the left hand
    h = k.hero("arjuna", (0, 0, 0), face=180, pose_name="stand", tag_name="hero")
    from moves import arm
    h.move("torso", (0, 0, -0.12))
    h.move("foot_ik.L", (0.25, 0.15, 0)); h.move("foot_ik.R", (-0.25, -0.25, 0))
    arm(h, "R", (0.3, -0.7, 0.45), (0.15, -0.75, 0.65), (0.1, -0.6, 0.8))
    arm(h, "L", (0.35, -0.2, -0.9), (0.3, -0.5, -0.8), (0.3, -0.6, -0.75))
    h.fingers("R", 90); h.fingers("L", 90)
    h.turn("head", "X", -12)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    A3.no_hero_subsurf()
    fist = h.rig.matrix_world @ h.rig.pose.bones["hand_fk.R"].tail
    lh = h.rig.matrix_world @ h.rig.pose.bones["hand_fk.L"].tail
    # tattered dark cloak hanging from his shoulders, swept by wind
    cloak = k.mat("cloak", (0.02, 0.02, 0.025), 0.8)
    C = []
    for i in range(7):
        x = -0.27 + i * 0.09
        L = rnd.uniform(0.7, 1.05)
        C.append(k.ribbon(f"cloak{i}", [(x, 0.12, 1.5), (x * 1.3 + 0.05, 0.28, 1.0), (x * 1.5 + 0.15, 0.45 + 0.1 * L, 1.5 - L)],
                          [0.07, 0.08, 0.03], cloak, up=(0, 1, 0)))
    for o in C:
        k.tag(o, "hero")
    # pale violet long blade in his left hand, point toward the ground
    tip = lh + Vector((0.35, 0.6, -0.75))
    k.tag(A4.tube(k, [lh, tip], 0.025, 0.012, k.emission("violet_blade", (0.7, 0.5, 1.0), 6), name="blade"), "sword")
    k.tag(A3.streak(k, "blade_trail", [lh + Vector((0.1, 0.2, 0.1)), tip + Vector((0.2, 0.2, 0.15)),
                                          tip + Vector((0.5, -0.2, 0.0))], [0.02, 0.08, 0.01],
                    k.glow_falloff("violet_trail", (0.6, 0.4, 1.0), 1.2, 1.5), tuple(cam)), "sword")
    # the fire gauntlet: flame tongues around the fist, a hot core, embers, strong orange light
    fo = k.emission("fist_fire", (1.0, 0.38, 0.05), 8)
    fy = k.emission("fist_core", (1.0, 0.85, 0.5), 20)
    F = [k.sphere("fire_core", 0.12, tuple(fist), fy, seg=12),
         k.sphere("fire_glow", 0.45, tuple(fist), k.glow_falloff("fire_glow_m", (1.0, 0.45, 0.1), 1.5, 2.0), seg=24)]
    for i in range(6):
        a = i * math.pi / 3
        fl_ = A3.flame_shape(k, f"fist_flame{i}", (0, 0), rnd.uniform(0.35, 0.6), 0.16, fo, phase=i, y=0)
        fl_.location = fist + Vector((math.cos(a) * 0.06, math.sin(a) * 0.06, -0.08))
        fl_.rotation_euler = (0, 0, a)
        F.append(fl_)
    for o in F:
        k.tag(o, "fire")
    k.motes(tuple(fist + Vector((0, 0.3, 0.4))), (0.6, 0.6, 0.8), n=90, r=(0.005, 0.015), color=(1.0, 0.5, 0.1),
            strength=15, seed=3, name="embers")
    k.light("POINT", tuple(fist + Vector((0, -0.05, 0))), color=(1.0, 0.42, 0.1), energy=350, size=0.15)
    # low wall of fire smouldering across the far side of the courtyard
    W = []
    for i in range(16):
        W.append(A3.flame_shape(k, f"wall{i}", (-9 + i * 1.2, 0), rnd.uniform(0.8, 2.0), 1.2, fo, phase=i * 0.7, y=30))
    for o in W:
        k.tag(o, "firewall")
    k.light("POINT", (0, 28, 1.0), color=(1.0, 0.4, 0.1), energy=4000, size=3)
    k.light("SPOT", (2.6, 1.8, 2.6), color=(0.3, 0.85, 1.0), energy=1500, size=0.3, target=(0, 0, 1.2), spot=30)
    k.light("SPOT", (-2.4, 1.2, 2.4), color=(0.5, 0.6, 1.0), energy=900, size=0.3, target=(0, 0, 1.2), spot=30)
    k.light("SPOT", (-3, 6, 6), color=(0.3, 0.8, 1.0), energy=2500, size=0.5, target=(0, 0, 1.2), spot=30)
    k.camera(tuple(cam), (-0.3, 10, 4.2), lens=24, dof_target=(0, 0, 1.4), fstop=4)
    k.post(mist=(8, 40, (0.08, 0.3, 0.38), 0.5), bloom=0.6, bloom_threshold=1.0, vignette=0.35, grain=0.03,
           saturation=1.1, contrast=12)
