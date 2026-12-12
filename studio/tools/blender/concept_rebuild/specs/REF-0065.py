"""REF-0065 (reel: foggy ruined battlefield, nimble duelist parrying a towering vermilion boss, cyan sparks) as a
Mahabharata frame: young Abhimanyu (the Arjuna rig standing in, no Abhimanyu rig) braces under a downward cleaver blow
from a towering horned Kaurava rakshasa-champion in vermilion armour, in a fog-drowned ruin of Kurukshetra (broken
pillars, a chariot wreck, a shattered wheel). Electric-cyan parry sparks burst where the blades meet, a steel-blue swing
trail follows the cleaver, orange embers smoulder around the boss and a vertical cyan lightning strike splits the mist
behind. Low heroic third-person angle, slight Dutch tilt. Boss from primitives (no rakshasa rig). 9:16."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Abhimanyu parries the vermilion giant in the Kurukshetra fog"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Nimble young duelist (Abhimanyu) parrying, sword raised", src="start_beats / mahabharata_application",
         tags=["abhimanyu"], min=0.03),
    dict(item="Towering vermilion-armoured horned boss with an oversized cleaver", src="end_beats / blender_tasks",
         tags=["boss"], min=0.07),
    dict(item="Electric-cyan parry spark flash where the blades meet", src="vfx_elements / middle_beats",
         tags=["sparks"], min=0.004),
    dict(item="Charcoal ruins of a battlefield in fog (pillars, chariot wreck)", src="atmosphere / palette",
         tags=["ruins"], min=0.03),
    dict(item="Vertical cyan lightning strike in the misty distance", src="middle_beats / vfx_elements",
         tags=["lightning"], min=0.002),
    dict(item="Glowing orange battle embers around the red armour", src="vfx_elements / lighting",
         tags=["embers"], min=0.002),
    dict(item="Low heroic third-person combat angle", src="camera_angle", cam=dict(pitch_min=5, z_max=1.3)),
    dict(item="Desaturated slate-blue fog vs bright cyan sparks and warm ember glow on vermilion armour",
         src="lighting / palette", visual=True),
]
VISUAL = {
    7: "partial: slate-grey fog and warm ember glow on the vermilion boss read, cyan spark burst clear; lightning and sparks clip near white rather than cyan, boss reads as stacked red primitives (no rakshasa rig)",
}


def build(k):
    import bpy
    from mathutils import Vector, Matrix
    import _agent1 as A
    rnd = random.Random(65)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.16, 0.2, 0.25), horizon=(0.33, 0.38, 0.43), ground=(0.08, 0.09, 0.1), strength=0.9)
    k.sun(azimuth=200, elevation=35, color=(0.7, 0.8, 0.95), strength=1.2, angle=8)
    k.ground(c1=(0.06, 0.065, 0.07), c2=(0.12, 0.12, 0.125), scale=0.8, bump=0.6)

    C = Vector((0.15, 0.6, 2.05))           # clash point

    # hero (Abhimanyu): faces the boss (+X, a little toward camera), sword up to block the downward cut
    h = k.hero("arjuna", (-0.75, -0.1, 0), face=70, pose_name="sword_draw", tag_name="abhimanyu")
    from moves import arm
    arm(h, "R", (-0.1, -0.7, 0.45), (-0.2, -0.45, 0.85), (-0.2, -0.3, 0.9))
    arm(h, "L", (0.7, 0.3, -0.4), (0.6, 0.4, -0.5), (0.5, 0.4, -0.6))
    h.fingers("R", 85)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    hand = A.bone_pt(h, ["hand_fk.R", "hand.R"], "tail") or Vector((-0.4, -0.3, 1.8))
    steel = k.mat("steel", (0.6, 0.63, 0.68), 0.25, 1.0)
    sd = (C + Vector((0.35, 0.1, 0.15)) - hand).normalized()
    sw = [A.beam(k, hand - sd * 0.12, hand + sd * 0.05, 0.035, k.mat("grip", (0.12, 0.07, 0.04), 0.6), name="grip"),
          A.beam(k, hand + sd * 0.05, hand + sd * 0.09, 0.22, steel, thick=0.04, name="hguard"),
          A.beam(k, hand + sd * 0.09, hand + sd * 1.05, 0.06, steel, thick=0.012, taper=0.3, name="hblade")]
    for o in sw:
        k.tag(o, "abhimanyu")

    # boss: compute blade grip/tip in his local frame so the cleaver comes down onto the clash point
    bloc, bface, bs = Vector((1.55, 1.9, 0)), -125.0, 1.05
    inv = Matrix.Rotation(math.radians(-bface), 3, "Z")
    G = Vector((0.95, 1.1, 3.15))
    T = G + (C - G) * 1.75
    gl, tl = inv @ ((G - bloc) / bs), inv @ ((T - bloc) / bs)
    armor = k.mat("vermilion", (0.62, 0.07, 0.02), 0.38, 0.35)
    boss = A.armored_giant(k, tuple(bloc), s=bs, face=bface, armor=armor, grip=tuple(gl), tip=tuple(tl), name="boss",
                           blade_m=k.mat("cleaver", (0.75, 0.78, 0.82), 0.3, 0.9))
    k.tag(boss, "boss")

    # cyan parry sparks + flash
    cyan = k.emission("cyan_spark", (0.35, 0.95, 1.0), 9.0)
    S = []
    for i in range(70):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.7, 1))).normalized()
        L = rnd.uniform(0.2, 0.95)
        p0 = C + d * rnd.uniform(0.02, 0.15)
        S.append(k.ribbon(f"spk{i}", [p0, p0 + d * L], [rnd.uniform(0.018, 0.04), 0.0], cyan, up=(0, 1, 0)))
    sp = k.join(S, "sparks")
    sp.visible_shadow = False
    k.tag(sp, "sparks")
    fl = k.sphere("flash", 0.09, tuple(C), k.emission("flash_m", (0.85, 1.0, 1.0), 14.0), seg=12)
    fl.visible_shadow = False
    k.tag(fl, "sparks")
    k.tag(k.sphere("flash_glow", 0.5, tuple(C), k.glow_falloff("flash_glow_m", (0.3, 0.85, 1.0), 1.4, 2.0), seg=24),
          "spark_glow")
    pl = k.light("POINT", tuple(C + Vector((0, -0.3, 0))), color=(0.4, 0.9, 1.0), energy=260, size=0.1)
    pl.visible_camera = False
    pl.visible_glossy = False

    # cleaver swing trail (steel-blue arc from above the boss down to the clash)
    trail = []
    top = G + Vector((0.6, 0.6, 2.2))
    for i in range(13):
        t = i / 12
        p = top.lerp(T, t) + Vector((0.9, 0.3, 0.2)) * math.sin(math.pi * t)
        trail.append(p)
    tr = k.ribbon("trail", trail, [0.02 + 0.28 * math.sin(math.pi * i / 12) ** 0.7 for i in range(13)],
                  k.glow_falloff("trail_m", (0.55, 0.75, 1.0), 1.3, 0.8), up=(0, 1, 0))
    tr.visible_shadow = False
    k.tag(tr, "trail")

    # embers + warm under-light on the red armour
    em = A.embers(k, (1.4, 1.6, 1.6), (1.8, 1.6, 1.6), n=110, color=(1.0, 0.42, 0.08), strength=10.0, seed=3,
                  length=(0.06, 0.2), width=(0.015, 0.03))
    k.tag(em, "embers")
    wl = k.light("POINT", (1.9, 0.6, 0.4), color=(1.0, 0.4, 0.1), energy=220, size=0.4)
    wl.visible_camera = False
    wl.visible_glossy = False
    k.light("SPOT", (0.8, -2.6, 2.6), color=(0.75, 0.85, 1.0), energy=500, size=0.3, target=(-0.75, -0.1, 1.3), spot=30)
    k.light("SPOT", (-2.5, -2.0, 4.5), color=(0.65, 0.75, 0.9), energy=600, size=0.5, target=(0.5, 1.0, 2.0), spot=40)

    # ruins: broken pillars, chariot wreck, shattered wheel, rubble
    stone = k.mat_noise("ruin_stone", (0.07, 0.07, 0.075), (0.16, 0.16, 0.17), scale=3, rough=0.9, bump=0.5)
    R = []
    for i, (x, y, hh) in enumerate([(-3.2, 5.0, 5.5), (3.8, 7.5, 3.0), (-1.2, 11.0, 7.5), (5.5, 14.0, 6.0),
                                    (-5.5, 16.0, 4.0), (1.5, 20.0, 8.0)]):
        p = k.pillar((x, y, 0), h=hh, r=0.55, m=stone, bands=3, name=f"ruin_p{i}")
        p.rotation_euler = (math.radians(rnd.uniform(-6, 6)), math.radians(rnd.uniform(-6, 6)), 0)
        R.append(p)
    R.append(k.kit("krk_chariot_wreck", (-3.0, 3.2, 0), face=30))
    R.append(A.broken_wheel(k, (3.2, 3.5, 0.6), r=1.3, face=70, tilt=(25, 0, 0), m=stone, seed=2, name="wheel"))
    for i in range(14):
        R.append(A.boulder(k, (rnd.uniform(-4, 5), rnd.uniform(1.5, 10), 0.1), (rnd.uniform(0.25, 0.7),) * 2 + (0.35,), stone, seed=i,
                           name=f"rubble{i}"))
    for o in R:
        k.tag(o, "ruins")

    # vertical cyan lightning strike behind, in the mist
    bm = k.emission("bolt_m", (0.55, 0.95, 1.0), 7.0)
    b = A.bolt(k, (6.6, 26, 34), (7.2, 26, 0), bm, width=0.8, jag=0.05, segs=18, seed=5, branches=4)
    k.tag(b, "lightning")
    k.tag(k.sphere("bolt_glow", 4.0, (7.2, 26.5, 1.0), k.glow_falloff("bolt_glow_m", (0.3, 0.8, 1.0), 1.2, 2.0),
                   seg=24, scale=(1, 1, 0.5)), "fog_glow")

    cam = k.camera((-1.5, -3.3, 0.6), (0.4, 1.1, 2.15), lens=24, roll=-6)
    k.post(mist=(6.0, 40.0, (0.33, 0.4, 0.48), 0.55), bloom=0.5, saturation=0.9, contrast=8, vignette=0.35,
           grain=0.02)
