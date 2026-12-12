"""REF-0008 (reel 9:16) Golden astra loop toward a colossal asura: wide over-the-shoulder from behind Arjuna on a sea crag
(bottom right) as a glowing golden astra loop leads the eye straight up to a colossal mist-shrouded winged asura with a
purple-glowing core filling the upper left; slate storm mist, dark water. A Mahabharata asura (built from primitives),
not the reel's creature. Matches framing/light/palette beat (F1) only."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Golden Astra Loop toward the Colossal Asura"
CHECKLIST = [
    dict(item="Hero from behind, bottom right (over-the-shoulder)", src="analysis F1 / camera_angle", tags=["hero"], min=0.02),
    dict(item="Glowing golden energy loop leading up to the creature", src="analysis F1 / vfx_elements", tags=["loop"], min=0.01),
    dict(item="Colossal mist-shrouded winged creature, upper frame", src="analysis F1 / start_beats", tags=["asura"], min=0.15, where="upper_half"),
    dict(item="Purple glowing creature core / tendrils", src="palette / vfx_elements", tags=["core"], min=0.003),
    dict(item="Slate storm mist over dark water and jagged cliffs", src="atmosphere", tags=["storm"], min=0.15),
    dict(item="Low-angle heroic wide framing", src="camera_angle / shot_scale", cam=dict(lens_max=28, pitch_min=8)),
    dict(item="Desaturated slate-teal ambient vs bright amber-gold energy and purple glow", src="lighting / palette", visual=True),
    dict(item="Misty, stormy mythic clash of scale", src="atmosphere", visual=True),
]
TARGET_CELL = None
VISUAL = {6: "pass: slate-grey storm ambient, hot gold loop from the hero's blade, violet core and tendrils on the creature", 7: "partial: the colossal winged asura looms over the small hero and the loop leads the eye to its core, but the creature is a crude primitive silhouette sitting centre rather than upper-left, wings are flat planes and the mist does not shroud it"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as A
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.07, 0.09, 0.1), horizon=(0.24, 0.29, 0.31), ground=(0.04, 0.05, 0.06), strength=1.1)
    k.sun(azimuth=190, elevation=35, color=(0.65, 0.75, 0.8), strength=1.2)
    water = k.mat("water", (0.02, 0.03, 0.035), 0.06)
    k.tag(k.plane("water", 800, 800, (0, 0, -25), water), "storm")
    rock = k.mat_noise("rock", (0.04, 0.045, 0.05), (0.13, 0.14, 0.15), scale=1.5, rough=0.9, bump=0.8)
    R = [k.cyl("crag_hero", 6.0, 25, (1.5, 3, -25), rock, seg=9, r2=3.0)]
    for i, (x, y, h, r) in enumerate(((-35, 90, 75, 10), (40, 110, 85, 12), (-60, 140, 60, 14))):
        c = k.cyl(f"crag{i}", r, h, (x, y, -25), rock, seg=12, r2=r * 0.12)
        k.displace(c, strength=r * 0.25, size=r * 0.4, seed=i)
        c.modifiers["sub"].levels = c.modifiers["sub"].render_levels = 4
        R.append(c)
    for o in R:
        k.tag(o, "storm")
    h = k.hero("arjuna", (1.5, 3.0, 0), face=200, pose_name="sword_draw", tag_name="hero")
    bpy.context.view_layer.update()
    hand = A.bone_pt(h, ["hand_fk.R"], "tail") or Vector((1.2, 3.5, 1.5))
    # colossal asura: dark hulking body, huge leathery wings, horns, purple core
    skin = k.mat_noise("asura_skin", (0.025, 0.02, 0.03), (0.08, 0.07, 0.09), scale=3, rough=0.8, bump=0.5)
    O = Vector((-18, 95, 45))
    P = [k.sphere("asura_body", 14, tuple(O), skin, seg=24, scale=(1.0, 0.8, 1.5)),
         k.sphere("asura_head", 6, tuple(O + Vector((2, -4, 20))), skin, seg=20, scale=(1.0, 1.0, 1.1))]
    for sx in (-1, 1):
        P.append(k.cyl(f"asura_horn{sx}", 1.2, 9, tuple(O + Vector((sx * 4 + 2, -4, 24))), skin, seg=8, r2=0.0,
                       rot=(0, sx * 35, 0)))
        P.append(k.cyl(f"asura_arm{sx}", 2.4, 26, tuple(O + Vector((sx * 10, -6, 10))), skin, seg=10, r2=1.2,
                       rot=(-25, sx * 140, 0)))
    w = A.bird(k, (0, 0, 0), 150, skin, flap=0.45, name="asura_wings", feathers=5, tail=False)
    w.location = O + Vector((0, 6, 14)); w.rotation_euler = (math.radians(75), 0, 0)
    P.append(w)
    for o in P:
        k.tag(o, "asura")
    core = k.sphere("asura_core", 3.2, tuple(O + Vector((0, -10, 4))), k.emission("core_m", (0.65, 0.2, 1.0), 25), seg=20)
    k.tag(core, "core")
    tm = k.emission("tendril_m", (0.6, 0.25, 1.0), 12)
    for i in range(6):
        a = i * 1.05
        k.tag(A.bolt(k, O + Vector((0, -10, 4)), O + Vector((math.cos(a) * 22, -12, math.sin(a) * 18 - 6)), tm, width=0.6,
                     jag=0.08, seed=i, branches=1, name=f"tendril{i}"), "core")
    k.light("POINT", tuple(O + Vector((0, -16, 4))), color=(0.6, 0.25, 1.0), energy=3e4, size=3)
    # golden astra loop from the hero's blade up to the core
    gold = k.emission("loop_gold", (1.0, 0.7, 0.25), 25)
    soft = k.glow_falloff("loop_soft", (1.0, 0.6, 0.2), 5, 1.2)
    tgt = O + Vector((0, -10, 4))
    pts, ws, ws2 = [], [], []
    n = 50
    for i in range(n + 1):
        t = i / n
        p = hand.lerp(tgt, t ** 1.2)
        a = t * 3 * math.pi
        rr = 6 * math.sin(math.pi * t)
        pts.append(p + Vector((math.cos(a) * rr, 0, math.sin(a) * rr * 0.6)))
        ws.append(0.08 + 0.9 * t); ws2.append(0.4 + 4 * t)
    k.tag(k.ribbon("loop_core", pts, ws, gold, up=(0, 1, 0)), "loop")
    sg = k.ribbon("loop_glow", pts, ws2, soft, up=(0, 1, 0)); sg.visible_shadow = False
    k.tag(sg, "loop")
    k.light("POINT", tuple(hand + Vector((0, 1, 0.5))), color=(1.0, 0.65, 0.25), energy=400, size=0.5)
    M = A.cloud_cards(k, (-10, 160, 40), (70, 20, 40), 18, r=(15, 30), c1=(0.12, 0.15, 0.17), c2=(0.3, 0.35, 0.37),
                      strength=0.7, seed=3, power=2.0, squash=0.6)
    M += A.cloud_cards(k, (0, 60, -15), (60, 20, 6), 8, r=(10, 20), c1=(0.22, 0.26, 0.28), c2=(0.32, 0.36, 0.38),
                       strength=0.4, seed=6, name="sea_mist", squash=0.3)
    for o in M:
        k.tag(o, "storm")
    k.camera((0.6, -2.0, 1.1), (-3.0, 30.0, 15.0), lens=24)
    k.post(mist=(40, 220, (0.26, 0.3, 0.32), 0.4), bloom=0.9, bloom_threshold=0.9, vignette=0.3, saturation=0.95, contrast=8)
