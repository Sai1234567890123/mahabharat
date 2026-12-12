"""REF-0065 Unequal duel lookdev shown on a widescreen monitor in a purple-lit desk frame: in a cold slate-blue fog
of a ruined Kurukshetra zone, a towering vermilion-armoured rakshasa raises a huge cleaver over a nimble hero
(Abhimanyu stand-in: Arjuna rig) who parries with a cyan impact flash; orange embers drift, a cyan lightning bolt
strikes the misty horizon. The purple desk / shelf frame above and below the screen is built in 3D."""
import math
TITLE = "Unequal duel on the monitor: hero parries a vermilion rakshasa in slate fog"
TARGET_CELL = (7, 2)
CHECKLIST = [
    dict(item="Purple-lit desk frame around a widescreen monitor", src="art_style", tags=["desk_frame"], min=0.3),
    dict(item="Towering vermilion-armoured boss (rakshasa) with huge blade", src="end_beats / palette", tags=["rakshasa"], min=0.04),
    dict(item="Nimble duelist (Abhimanyu stand-in) parrying", src="middle_beats / mahabharata_application", tags=["duelist"], min=0.008),
    dict(item="Cyan parry impact flash / sword trail", src="vfx_elements", tags=["cyan_flash"], min=0.003),
    dict(item="Charcoal ruins in slate-blue fog", src="atmosphere / palette", tags=["ruins"], min=0.02),
    dict(item="Glowing orange battle embers", src="vfx_elements", tags=["embers"], min=0.001),
    dict(item="Slate-blue fog ambient vs bright cyan sparks and warm ember glow on red armour", src="lighting", visual=True),
    dict(item="Steel-blue fog, charcoal ruins, electric cyan, vivid vermilion boss with orange embers; purple desk", src="palette", visual=True),
]
VISUAL = {6: "pass: pale slate-blue fog ambient, cyan parry flash + lightning, warm ember streaks and orange point light on the red boss", 7: "partial: steel-blue fog, charcoal ruins, cyan, vermilion boss, purple desk all read; boss is a crude primitive brute (no rakshasa rig) and its head is cropped by the bezel"}


def _desk(k, cam, d=1.5):
    """purple room: shelf with dark frames above the screen, desk with plant + keyboard below; emissive so it ignores
    the battle lights. Screen window spans 39 %..72 % of the frame height."""
    H = d * 36 / 35.0
    W = H * 9 / 16
    cx, cy, cz = cam
    y = cy + d
    top = cz + H / 2
    s_top, s_bot = top - 0.39 * H, top - 0.72 * H
    pur = k.emission("desk_purple", (0.36, 0.27, 0.62), 0.95)
    pur2 = k.emission("desk_purple2", (0.3, 0.22, 0.52), 0.75)
    dark = k.emission("desk_dark", (0.05, 0.035, 0.07), 1.0)
    bar = k.emission("desk_bar", (0.85, 0.8, 1.0), 4.0)
    P = []
    P.append(k.box("wall_top", (W * 1.3, 0.01, top - s_top + 0.05), (cx, y + 0.02, (top + s_top) / 2 + 0.02), pur))
    P.append(k.box("shelf", (W * 1.3, 0.02, 0.06 * H), (cx, y + 0.01, top - 0.07 * H - 0.11 * H), dark))
    for i in range(3):
        P.append(k.box(f"frame{i}", (W * 0.28, 0.012, 0.13 * H), (cx - W * 0.31 + i * W * 0.31, y, top - 0.075 * H), dark))
    P.append(k.box("lightbar", (W * 0.7, 0.01, 0.012 * H), (cx, y - 0.005, top - 0.215 * H), bar))
    P.append(k.box("bezel_t", (W * 1.3, 0.01, 0.012 * H), (cx, y - 0.004, s_top + 0.006 * H), dark))
    P.append(k.box("bezel_b", (W * 1.3, 0.01, 0.03 * H), (cx, y - 0.004, s_bot - 0.012 * H), dark))
    P.append(k.box("wall_bot", (W * 1.3, 0.01, s_bot - (top - H) + 0.05), (cx, y + 0.02, (s_bot + top - H) / 2 - 0.02), pur2))
    P.append(k.box("stand", (W * 0.25, 0.008, 0.08 * H), (cx - W * 0.3, y - 0.01, s_bot - 0.09 * H), dark))
    P.append(k.cyl("pot", 0.03 * H, 0.06 * H, (cx + W * 0.05, y - 0.03, s_bot - 0.14 * H), pur, seg=12, r2=0.024 * H))
    P.append(k.sphere("plant", 0.03 * H, (cx + W * 0.05, y - 0.03, s_bot - 0.065 * H), dark, seg=10))
    P.append(k.box("keyboard", (W * 0.7, 0.01, 0.06 * H), (cx - W * 0.1, y - 0.02, top - 0.97 * H), dark))
    return P


def build(k):
    import sys, pathlib, random
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _s3 as S
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.35, 0.45, 0.52), horizon=(0.62, 0.7, 0.74), ground=(0.2, 0.22, 0.24), strength=1.0)
    k.ground(c1=(0.12, 0.13, 0.14), c2=(0.3, 0.32, 0.33), scale=0.5)
    cam = (0, -9.0, 2.1)
    S.tag_all(k, _desk(k, cam), "desk_frame")
    # ruins: broken pillars, arches, rubble (charcoal, fading into fog)
    rm = k.mat_noise("ruin", (0.06, 0.065, 0.07), (0.16, 0.17, 0.18), scale=2, rough=0.9, bump=0.5)
    rnd = random.Random(4)
    R = []
    for i in range(14):
        x = rnd.choice((-1, 1)) * rnd.uniform(3, 18)
        y = rnd.uniform(6, 40)
        R.append(k.cyl(f"col{i}", rnd.uniform(0.4, 0.9), rnd.uniform(3, 14), (x, y, 0), rm, seg=10))
    R.append(k.arch((-14, 24, 0), (-6, 24, 0), 7, 1.2, rm, name="arch0"))
    R.append(k.box("wall0", (8, 1.2, 6), (12, 28, 3), rm, rot=(0, 8, 0)))
    for i in range(30):
        R.append(k.box(f"rub{i}", [rnd.uniform(0.3, 1.2)] * 3, (rnd.uniform(-10, 10), rnd.uniform(-2, 12), 0.2), rm,
                       rot=(rnd.uniform(0, 40), rnd.uniform(0, 40), rnd.uniform(0, 90))))
    S.tag_all(k, R, "ruins")
    # the rakshasa: right of centre, cleaver raised over the hero
    red = k.mat_noise("oni_red", (0.4, 0.025, 0.01), (0.75, 0.09, 0.02), scale=6, rough=0.45, metal=0.3, bump=0.3)
    darkm = k.mat("oni_dark", (0.06, 0.04, 0.04), rough=0.6)
    boss, blade = S.brute(k, (1.6, 2.5, 0), h=4.2, m=red, dark=darkm, face=-35, weapon="cleaver")
    k.tag(boss, "rakshasa"); k.tag(blade, "rakshasa")
    hero = k.hero("arjuna", (-1.4, 0.5, 0), 35, "sword_draw")
    k.tag(hero.rig, "duelist")
    hp = S.hand_pos(hero, "R")
    sw = k.sword(tuple(hp), length=1.0, m=k.mat("steel", (0.7, 0.75, 0.8), rough=0.2, metal=1), rot=(0, 40, 0))
    k.tag(sw, "duelist")
    # cyan parry flash + trails where blades meet
    hit = Vector((-0.4, 0.6, 2.6))
    F = [S.haze(k, "parry_glow", hit, 0.9, 0.9, cam, (0.3, 0.9, 1.0), 3.0, 1.5),
         k.sphere("parry_core", 0.08, hit, k.emission("cyan_core", (0.7, 1.0, 1.0), 60), seg=10),
         k.smear(hit + Vector((0.5, 0, -0.4)), 1.1, 100, 220, width=0.12, color=(0.35, 0.9, 1.0), strength=12)]
    F.append(S.embers(k, hit, (0.6, 0.3, 0.6), n=40, color=(0.5, 0.95, 1.0), strength=40, seed=1, name="sparks",
                      streak=0.35, dirn=(-1, -0.3, 0.4)))
    S.tag_all(k, F, "cyan_flash")
    k.light("POINT", tuple(hit + Vector((0, -0.6, 0))), color=(0.4, 0.9, 1.0), energy=600, size=0.2)
    # lightning bolt on the horizon
    k.tag(S.bolt(k, (-9, 45, 30), (-8, 45, 0), 14, 1.2, k.emission("bolt", (0.6, 0.95, 1.0), 25), seed=2, w=0.35), "cyan_flash")
    # embers
    k.tag(S.embers(k, (-5, 4, 1.5), (5, 3, 2.0), n=220, color=(1.0, 0.45, 0.1), strength=30, seed=5, streak=0.3, dirn=(0.3, 0, 1)), "embers")
    k.light("POINT", (-3, 1, 1.2), color=(1.0, 0.45, 0.12), energy=900, size=1)
    k.sun(200, 25, color=(0.75, 0.85, 0.95), strength=1.5)
    k.light("AREA", (4, -3, 5), color=(0.7, 0.8, 0.9), energy=300, size=4, target=(1, 2, 2.5))
    k.camera(cam, (0, 0, 2.1), lens=35)
    k.post(mist=(6, 45, (0.55, 0.64, 0.7), 0.7), bloom=0.6, contrast=8, saturation=1.0, vignette=0.2)
