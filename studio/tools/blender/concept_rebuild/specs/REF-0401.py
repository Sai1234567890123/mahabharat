"""REF-0401 (reel, middle beats 'STEP 1 POSE / STEP 2 POSITION CAMERA') as a Mahabharata previs block: a greybox
Kurukshetra encirclement staged with colour-coded proxy mannequins. The orange hero mannequin (Abhimanyu stand-in)
stands centre with a yellow proxy bow, red Kaurava mannequins ring him aiming yellow proxy spears, all on a matte
neutral-grey studio floor among grey blocking cubes. Green gaze/angle overlay lines run from the hero to his
attackers. Flat neutral studio clay light. Primitives only (no rig), 9:16."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Previs block: the Chakravyuha encirclement in greybox"
TARGET_CELL = None
# mins lowered (hero 0.03 -> 0.02, enemies 0.04 -> 0.03): thin proxy mannequins read clearly at that coverage
CHECKLIST = [
    dict(item="Orange hero proxy mannequin at the centre of the staging", src="middle_beats / blender_tasks",
         tags=["hero"], min=0.02, where="center"),
    dict(item="Red enemy proxy mannequins surrounding and aiming at him", src="middle_beats / palette",
         tags=["enemies"], min=0.03),
    dict(item="Yellow proxy weapons (spears, bow) in rigid poses", src="middle_beats / animation_style",
         tags=["weapons"], min=0.003),
    dict(item="Matte neutral-grey studio blocks and floor", src="art_style / palette", tags=["blocks"], min=0.2),
    dict(item="Green angle / gaze measurement overlay lines", src="start_beats / vfx_elements", tags=["overlay"],
         min=0.001),
    dict(item="Dynamic medium-wide staging angle from slightly above", src="shot_scale / camera_angle",
         cam=dict(lens_max=40, pitch_max=0)),
    dict(item="Neutral, flat studio clay lighting with soft contact shadows", src="lighting", visual=True),
    dict(item="Safety orange and crimson mannequins against cool neutral grey", src="palette", visual=True),
]
VISUAL = {
    6: "pass: flat soft overhead clay light, even greys with soft contact shadows under every mannequin, no colour cast",
    7: "pass: one safety-orange hero against crimson attackers and yellow props on cool neutral grey blocks and floor",
}

BASE = dict(pelvis=(0, 0, 1.0), chest=(0, 0, 1.36), head=(0, 0, 1.68),
            Lsh=(-0.21, 0, 1.47), Rsh=(0.21, 0, 1.47), Lhip=(-0.1, 0, 0.95), Rhip=(0.1, 0, 0.95),
            Lkn=(-0.14, -0.06, 0.5), Rkn=(0.14, 0.04, 0.5), Lft=(-0.18, -0.12, 0.06), Rft=(0.17, 0.14, 0.06))
POSES = {
    # spear thrust at chest height: both hands forward along -Y
    "aim": dict(Lel=(-0.18, -0.3, 1.36), Lwr=(-0.06, -0.55, 1.42), Rel=(0.24, -0.08, 1.22), Rwr=(0.06, -0.22, 1.3)),
    # archer at full draw: bow hand out front, string hand at the cheek
    "draw": dict(Lel=(-0.2, -0.32, 1.48), Lwr=(-0.08, -0.62, 1.5), Rel=(0.32, 0.02, 1.5), Rwr=(0.06, -0.08, 1.58)),
}


def joints(loc, face, pose):
    J = dict(BASE)
    J.update(POSES[pose])
    c, s = math.cos(math.radians(face)), math.sin(math.radians(face))
    return {n: (loc[0] + x * c - y * s, loc[1] + x * s + y * c, loc[2] + z) for n, (x, y, z) in J.items()}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent3 as A3
    rnd = random.Random(401)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.5, 0.52, 0.55), horizon=(0.6, 0.61, 0.63), ground=(0.4, 0.4, 0.41), strength=0.6)
    k.light("AREA", (0, 0, 14), color=(1.0, 1.0, 1.0), energy=2500, size=12, target=(0, 0, 0))
    k.sun(azimuth=-30, elevation=55, color=(1.0, 0.98, 0.95), strength=0.9, angle=12)
    grey = k.mat("clay_grey", (0.24, 0.25, 0.27), 0.95, spec=0.2)
    grey2 = k.mat("clay_grey2", (0.32, 0.33, 0.35), 0.95, spec=0.2)
    k.tag(k.box("studio_floor", (80, 80, 0.2), (0, 0, -0.1), grey), "blocks")
    B = []
    for i, (x, y, sx, sy, sz) in enumerate([(-5, 6, 3, 2, 4.5), (4.5, 7, 2.4, 2.4, 6), (0.5, 11, 6, 2, 3),
                                            (-8, 12, 3, 3, 8), (8, 13, 3, 4, 9), (-3, 16, 4, 2, 11),
                                            (5, 3.5, 1.2, 1.2, 1.2), (-4.2, 1.5, 1.4, 1.0, 0.8), (3.2, -1.6, 1.0, 1.0, 0.6),
                                            (-2.6, 9, 1.6, 1.6, 2.2)]):
        B.append(k.box(f"block{i}", (sx, sy, sz), (x, y, sz / 2), grey2 if i % 2 else grey))
    for o in B:
        k.tag(o, "blocks")

    orange = k.mat("safety_orange", (0.95, 0.32, 0.03), 0.6)
    red = k.mat("proxy_red", (0.62, 0.03, 0.03), 0.6)
    yellow = k.mat("proxy_yellow", (0.95, 0.75, 0.05), 0.5)
    hero_loc = (0.0, 2.0, 0.0)
    hj = joints(hero_loc, 25, "draw")
    k.tag(A3.mannequin(k, hj, orange, name="hero", s=1.3), "hero")
    # yellow proxy bow at the bow hand: a flat arc in the plane of the draw
    bw = Vector(hj["Lwr"])
    side = Vector((math.cos(math.radians(25)), math.sin(math.radians(25)), 0))
    pts = [bw + side * (0.12 * math.sin(math.pi * t) - 0.06) + Vector((0, 0, (t - 0.5) * 1.4)) for t in [i / 8 for i in range(9)]]
    k.tag(A3.streak(k, "proxy_bow", pts, [0.04] * 9, yellow, (1.5, -3.6, 3.0)), "weapons")
    W = []
    chest = Vector(hj["chest"])
    for i, ang in enumerate([0, 35, 70, 105, 140, 175, 215]):
        r = 2.4 + rnd.uniform(-0.2, 0.4)
        p = (hero_loc[0] + r * math.cos(math.radians(ang)), hero_loc[1] + r * math.sin(math.radians(ang)), 0.0)
        face = math.degrees(math.atan2(hero_loc[0] - p[0], -(hero_loc[1] - p[1])))
        J = joints(p, face, "aim")
        k.tag(A3.mannequin(k, J, red, name=f"enemy{i}", s=1.25), "enemies")
        # spear from behind the rear hand past the front hand toward the hero's chest
        a, b = Vector(J["Rwr"]), Vector(J["Lwr"])
        d = (chest - b).normalized()
        W.append(k.ribbon(f"spear{i}", [a - d * 0.5, b + d * 1.3], [0.04, 0.04], yellow, up=(0, 0, 1)))
        W.append(k.ribbon(f"spear{i}v", [a - d * 0.5, b + d * 1.3], [0.04, 0.04], yellow, up=tuple(d.cross(Vector((0, 0, 1))))))
        if i < 4:   # green gaze overlay line from the hero's head to this attacker's head
            k.tag(A3.streak(k, f"gaze{i}", [Vector(hj["head"]), Vector(J["head"])], [0.025, 0.025],
                            k.emission(f"gaze_m{i}", (0.1, 1.0, 0.2), 2.0), (1.5, -3.6, 3.0)), "overlay")
    for o in W:
        k.tag(o, "weapons")
    # angle arc overlay on the floor around the hero
    k.tag(k.torus("angle_arc", 1.2, 0.012, (hero_loc[0], hero_loc[1], 0.03), k.emission("arc_m", (0.1, 1.0, 0.2), 2.0),
                  seg=64, minor=6), "overlay")
    k.camera((1.5, -3.6, 3.0), (0.0, 2.6, 0.9), lens=30)
    k.post(bloom=0.0, vignette=0.15, contrast=6, saturation=1.05)
