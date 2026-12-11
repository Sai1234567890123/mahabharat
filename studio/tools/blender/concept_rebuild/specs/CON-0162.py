"""CON-0162 One-vs-many crowd-clearing melee: lone saffron hero (Arjuna rig as Abhimanyu stand-in) ploughing through
dark-armoured Kaurava infantry in dusty overcast battle light. The reel sheet's frames are stored turned 90 degrees,
so build.py's vs_target_cell compares against a sideways cell; specs/_agent3.score_rot gives the upright number."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Lone Saffron Warrior Ploughs Through the Kaurava Infantry"
TARGET_CELL = (7, 4)
CHECKLIST = [
    dict(item="Lone saffron-clad hero mid-strike, large in frame", src="description", tags=["hero", "blade"], min=0.002),
    dict(item="Hero big enough to lead the frame", src="description / camera", tags=["hero"], min=0.06),
    dict(item="Dense dark-armoured infantry horde around him", src="description / assets (kurukshetra_army_crowd)", tags=["horde"], min=0.12),
    dict(item="Enemies knocked back / thrown by the blow", src="animation", tags=["thrown"], min=0.01),
    dict(item="Thick battle dust clouds", src="vfx (style)", tags=["dust"], min=0.05),
    dict(item="Ground embers and burning fires", src="lighting / vfx", tags=["embers"], min=0.003),
    dict(item="Dynamic tilted low tracking angle", src="camera", cam=dict(z_max=1.3, lens_max=35)),
    dict(item="Dusty overcast bronze-ochre light, saffron accent, charcoal enemies", src="lighting / palette", visual=True),
]
VISUAL = {7: "partial: overcast slate sky, charcoal horde, ember fires read; ground is a pale peach (dust mist too light), hero costume is Arjuna's violet/green not saffron, no motion blur"}


def build(k):
    import bpy
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=-0.7)
    k.world_sky(zenith=(0.1, 0.11, 0.13), horizon=(0.36, 0.28, 0.19), ground=(0.2, 0.15, 0.1), strength=1.2)
    k.sun(azimuth=160, elevation=24, color=(1.0, 0.78, 0.55), strength=2.5, angle=8)
    k.ground(c1=(0.22, 0.16, 0.1), c2=(0.36, 0.27, 0.17), scale=0.9)
    # the hero mid-strike
    h = k.hero("arjuna", (0, 0, 0), face=15, pose_name="sword_draw", tag_name="hero")
    bpy.context.view_layer.update()
    hand = h.rig.matrix_world @ h.pb["DEF-hand.R"].tail
    blade = k.sword(hand, length=0.9, m=k.mat("steel", (0.7, 0.72, 0.75), 0.25, 1.0), rot=(20, -60, 0), name="khadga")
    k.tag(blade, "blade")
    sm = k.smear((hand.x - 0.2, hand.y, hand.z - 0.15), 0.7, 160, 30, width=0.05, color=(1.0, 0.75, 0.45), strength=1.5, plane_rot=(75, 0, 10),
                 name="swing")
    k.tag(sm, "blade")
    # dark-armoured horde: rings of kit soldiers in charcoal, facing the hero
    ash = k.mat("ash_armour", (0.035, 0.03, 0.03), 0.45, metal=0.5)
    src = k.kit("krk_kaurava_soldier", (0, 30, 0), 0, 0.62, m=ash)
    rnd = random.Random(9)
    horde = []
    for ring, (rad, n) in enumerate(((2.2, 10), (3.6, 16), (5.2, 22), (7.2, 30), (9.8, 36))):
        for i in range(n):
            a = 2 * math.pi * i / n + rnd.uniform(-0.12, 0.12) + ring * 0.3
            x, y = math.cos(a) * rad + rnd.uniform(-0.4, 0.4), math.sin(a) * rad + rnd.uniform(-0.4, 0.4)
            if y < -1.2 and abs(x) < 2.8:          # keep the camera lane open
                continue
            face = math.degrees(math.atan2(x, -y)) + 180 + rnd.uniform(-20, 20)
            horde.append(k.instance(src, (x, y, 0), face, rnd.uniform(0.58, 0.68)))
    for r in horde:
        k.tag(r, "horde")
    k.tag(src, "horde")
    # two soldiers thrown back by the blow
    th = []
    for (x, y, z, rx, f) in ((1.5, 0.9, 0.9, -55, -70), (-1.4, 1.5, 0.5, 40, 60)):
        t = k.instance(src, (x, y, z), f, 0.62)
        t.rotation_euler.rotate_axis("X", math.radians(rx))
        th.append(t)
    for t in th:
        k.tag(t, "thrown")
    # dust and embers, background fires
    for o in k.dust_kick((0, 2.5, 0.6), (5, 3, 0.6), n=10, color=(0.42, 0.31, 0.2), density=0.5, seed=2):
        k.tag(o, "dust")
    for o in k.dust_kick((0, 16, 2.5), (18, 4, 2.0), n=12, color=(0.4, 0.3, 0.2), density=0.3, seed=5, name="dustfar"):
        k.tag(o, "dust")
    fire = k.glow_falloff("fire", (1.0, 0.45, 0.1), 25, 1.2)
    F = []
    for i, (x, y) in enumerate(((-5, 11), (4, 13), (8, 9), (-9, 15))):
        for j in range(4):
            F.append(k.cyl(f"fire{i}_{j}", 0.5, rnd.uniform(1.2, 2.4), (x + rnd.uniform(-0.6, 0.6), y + rnd.uniform(-0.4, 0.4), 0), fire, seg=10, r2=0))
        k.light("POINT", (x, y, 1.2), color=(1.0, 0.5, 0.15), energy=3000, size=1)
    F.append(k.motes((0, 3, 1.0), (6, 5, 1.0), n=160, r=(0.004, 0.01), color=(1.0, 0.45, 0.1), strength=18, seed=6, name="embers"))
    for o in F:
        o.visible_shadow = False
        k.tag(o, "embers")
    k.light("AREA", (-2, -4, 3), color=(1.0, 0.82, 0.6), energy=600, size=3, target=(0, 0, 1.3))
    import _agent3; _agent3.no_hero_subsurf()
    k.camera((0.8, -2.7, 0.8), (-0.1, 3.0, 1.25), lens=24, roll=7)
    k.post(mist=(6, 50, (0.38, 0.29, 0.19), 0.35), bloom=0.5, bloom_threshold=1.0, vignette=0.35, contrast=8, saturation=0.95,
           tint=(1.0, 0.92, 0.8, 0.3))
