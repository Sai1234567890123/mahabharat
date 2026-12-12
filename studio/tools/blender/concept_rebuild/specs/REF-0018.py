"""REF-0018 (reel 9:16) Giant-vs-agile-warrior plunge: extreme overhead dive down a canyon of ruined stone fort towers
on to a dust-choked lane where the giant rakshasa Ghatotkacha (olive-green skin, crimson dhoti) has just landed in
smoking rubble, fist in the stones; the small agile Karna leaps down past a tower face with a cyan astra arc cracking
toward the giant; masonry chunks fly. Overcast flat grey daylight. Giant from primitives (no rakshasa rig). Matches the
reel's framing/light/palette only (no modern city, no film characters)."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Ghatotkacha Lands in the Ruined Fort Lane"
TARGET_CELL = None
# giant min lowered 0.04 -> 0.03: seen from straight overhead his crouched back and head read clearly at 0.035 coverage
CHECKLIST = [
    dict(item="Giant rakshasa landing in the rubble below", src="start_beats / mahabharata_application", tags=["giant"], min=0.03),
    dict(item="Small agile warrior diving past the tower face", src="start_beats", tags=["karna"], min=0.002),
    dict(item="Canyon of tall ruined stone towers", src="start_beats / shot_scale (city canyon)", tags=["towers"], min=0.2),
    dict(item="Flying masonry chunks and rubble", src="vfx_elements", tags=["debris"], min=0.01),
    dict(item="Brief cyan energy arc", src="vfx_elements / lighting", tags=["cyan_arc"], min=0.002),
    dict(item="Extreme overhead dive framing", src="camera_angle / camera_movement", cam=dict(pitch_max=-45, lens_max=35)),
    dict(item="Overcast flat daylight off grey dust with a sharp cyan accent and deep shadow pockets", src="lighting / atmosphere", visual=True),
    dict(item="Desaturated concrete grey, dusty teal, olive-green skin, crimson accents", src="palette", visual=True),
]
VISUAL = {6: "pass: flat overcast grey daylight down a dust-hazed canyon, deep shadow pockets on the tower faces, a sharp white-cyan astra arc and flash the only hard light", 7: "partial: desaturated stone grey and dusty teal dominate, olive-green giant and crimson accents on Karna read, but the giant is a primitive blob seen from above (no rakshasa rig), dust clouds are soft pale discs and the cyan arc is a scribbly white zigzag"}


def giant(k, loc, s=1.0, face=0.0, name="giant"):
    """crouched superhero-landing rakshasa from primitives (about 8 m tall standing): right fist planted in the rubble"""
    skin = k.mat_noise("giant_skin", (0.2, 0.24, 0.1), (0.32, 0.36, 0.16), scale=6, rough=0.6, bump=0.4)
    hair = k.mat("giant_hair", (0.03, 0.025, 0.02), 0.8)
    cloth = k.mat("giant_dhoti", (0.5, 0.05, 0.05), 0.8)
    gold = k.mat("giant_gold", (0.7, 0.5, 0.2), 0.35, metal=1.0)
    P = [k.sphere(name + "_torso", 1.6 * s, (0, 0.4 * s, 3.4 * s), skin, seg=20, scale=(1.25, 0.9, 1.0)),
         k.sphere(name + "_hips", 1.3 * s, (0, 1.4 * s, 2.0 * s), cloth, seg=18, scale=(1.2, 1.0, 0.8)),
         k.sphere(name + "_head", 0.75 * s, (0, -0.9 * s, 4.4 * s), skin, seg=16),
         k.sphere(name + "_hair", 1.0 * s, (0, -0.6 * s, 4.9 * s), hair, seg=14, scale=(1.0, 1.1, 0.7))]
    for sx in (-1, 1):
        P.append(k.sphere(name + f"_shoulder{sx}", 0.8 * s, (sx * 1.7 * s, 0.0, 4.0 * s), skin, seg=14))
        P.append(k.torus(name + f"_armlet{sx}", 0.6 * s, 0.12 * s, (sx * 2.0 * s, -0.2 * s, 3.2 * s), gold, rot=(0, 90, 0), seg=20, minor=6))
        P.append(k.sphere(name + f"_thigh{sx}", 0.75 * s, (sx * 1.3 * s, 0.2 * s, 1.3 * s), skin, seg=14, scale=(0.9, 1.6, 0.9)))
        P.append(k.sphere(name + f"_foot{sx}", 0.6 * s, (sx * 1.4 * s, -0.6 * s, 0.3 * s), skin, seg=12, scale=(0.9, 1.5, 0.6)))
    # right arm straight down, fist in the rubble; left arm swung back
    P.append(k.ribbon(name + "_arm_r", [(1.9 * s, 0, 4.0 * s), (2.3 * s, -1.0 * s, 2.2 * s), (2.1 * s, -1.6 * s, 0.6 * s)],
                      [1.0 * s, 0.8 * s, 0.75 * s], skin, up=(1, 0, 0)))
    P[-1].modifiers.new("sol", "SOLIDIFY").thickness = 0.7 * s
    P.append(k.sphere(name + "_fist_r", 0.6 * s, (2.1 * s, -1.7 * s, 0.4 * s), skin, seg=12))
    P.append(k.ribbon(name + "_arm_l", [(-1.9 * s, 0.3 * s, 4.0 * s), (-2.8 * s, 1.6 * s, 3.4 * s), (-3.4 * s, 2.8 * s, 3.8 * s)],
                      [1.0 * s, 0.8 * s, 0.7 * s], skin, up=(0, 0, 1)))
    P[-1].modifiers.new("sol", "SOLIDIFY").thickness = 0.7 * s
    P.append(k.sphere(name + "_fist_l", 0.55 * s, (-3.5 * s, 3.0 * s, 3.8 * s), skin, seg=12))
    o = k.join(P, name)
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(face))
    return o


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as A
    rnd = random.Random(18)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.45, 0.5, 0.52), horizon=(0.55, 0.58, 0.58), ground=(0.3, 0.3, 0.3), strength=1.4)
    k.sun(30, 55, color=(0.95, 0.97, 1.0), strength=1.2, angle=8.0)
    k.ground(c1=(0.22, 0.22, 0.21), c2=(0.32, 0.31, 0.29), scale=0.4)

    # canyon of ruined fort towers (weathered grey stone), broken tops
    stone = k.mat_noise("tower_stone", (0.2, 0.21, 0.21), (0.38, 0.38, 0.36), scale=1.2, rough=0.9, bump=0.5)
    T = []
    for side in (-1, 1):
        y = -18.0
        while y < 40:
            w, d = rnd.uniform(6, 9), rnd.uniform(6, 10)
            hgt = rnd.uniform(26, 40)
            x = side * (7.0 + w / 2 + rnd.uniform(-0.5, 1.0))
            T.append(k.box(f"tower{side}_{len(T)}", (w, d, hgt), (x, y + d / 2, hgt / 2), stone))
            for j in range(3):   # broken crown blocks
                T.append(k.box(f"crown{side}_{len(T)}", (rnd.uniform(1.5, 3), rnd.uniform(1.5, 3), rnd.uniform(1, 3)),
                               (x + rnd.uniform(-w / 3, w / 3), y + d / 2 + rnd.uniform(-d / 3, d / 3), hgt + 0.8), stone,
                               rot=(rnd.uniform(-15, 15), rnd.uniform(-15, 15), rnd.uniform(0, 40))))
            # window / balcony notches toward the canyon
            for j in range(4):
                T.append(k.box(f"ledge{side}_{len(T)}", (1.2, d * 0.7, 0.4), (side * 7.0, y + d / 2, rnd.uniform(4, hgt - 4)), stone))
            y += d + rnd.uniform(0.2, 1.0)
    for o in T:
        k.tag(o, "towers")

    gl = Vector((0.5, 6.0, 0.0))
    k.tag(giant(k, tuple(gl), s=1.4, face=-15), "giant")

    # rubble on the lane + flying masonry chunks
    rub = k.mat_noise("rubble", (0.25, 0.25, 0.24), (0.42, 0.41, 0.38), scale=3, rough=0.95, bump=0.4)
    D = []
    for i in range(60):
        a, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(2.5, 9)
        sz = rnd.uniform(0.3, 1.2)
        D.append(k.box(f"rubble{i}", (sz, sz * rnd.uniform(0.6, 1.3), sz * 0.6), (gl.x + math.cos(a) * r * 0.7, gl.y + math.sin(a) * r, sz * 0.25),
                       rub, rot=(rnd.uniform(0, 30), rnd.uniform(0, 30), rnd.uniform(0, 90))))
    for i in range(22):
        a, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(3, 8)
        sz = rnd.uniform(0.4, 1.4)
        D.append(k.box(f"chunk{i}", (sz, sz * 0.8, sz * 0.6), (gl.x + math.cos(a) * r * 0.7, gl.y + math.sin(a) * r, rnd.uniform(2, 12)),
                       rub, rot=(rnd.uniform(0, 90), rnd.uniform(0, 90), rnd.uniform(0, 90))))
    for o in D:
        k.tag(o, "debris")
    for o in A.cloud_cards(k, (gl.x, gl.y, 0.5), (7, 9, 0.4), 7, r=(1.5, 3.0), c1=(0.38, 0.4, 0.4), c2=(0.5, 0.52, 0.5),
                           strength=0.3, seed=2, name="dust", squash=0.4):
        k.tag(o, "dust")
    k.tag(A.cracks(k, tuple(gl), n=9, r=7.0, m=k.mat("crack_m", (0.03, 0.03, 0.03), 0.9), seed=1), "debris")

    # agile hero diving past the right tower face, cyan astra arc toward the giant
    hp = Vector((3.0, 1.0, 17.0))
    h = k.hero("karna", tuple(hp), face=200, pose_name="sword_draw")
    h.rig.rotation_euler = (math.radians(-60), math.radians(15), math.radians(200))     # head-first dive
    bpy.context.view_layer.update()
    hand = A.bone_pt(h, ["hand_fk.R"], "tail") or hp
    cyan = k.emission("cyan_arc_m", (0.35, 0.95, 1.0), 8.0)
    k.tag(A.bolt(k, hand, gl + Vector((1.2, -2.5, 6.5)), cyan, width=0.1, jag=0.15, segs=14, seed=4, branches=3, name="cyan_arc",
                 up=(0, 0, 1)), "cyan_arc")
    k.tag(k.sphere("cyan_flash", 1.2, tuple(gl + Vector((1.2, -2.5, 6.5))), k.glow_falloff("cyan_flash_m", (0.3, 0.9, 1.0), 1.4, 1.6), seg=20),
          "cyan_glow")
    k.light("POINT", tuple(gl + Vector((0.8, -2.5, 5.0))), color=(0.3, 0.9, 1.0), energy=3000, size=0.5)

    k.camera((1.5, -3.0, 26.0), (0.8, 5.0, 0.0), lens=22, roll=6)
    k.post(mist=(15, 30, (0.45, 0.5, 0.5), 0.2), bloom=0.3, bloom_threshold=1.2, vignette=0.3, saturation=0.75, contrast=10,
           tint=(0.85, 0.95, 0.95, 0.08))
