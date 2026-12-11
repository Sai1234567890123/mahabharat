"""REF-0013 (reel 9:16) Painterly classical-Indian tableau: flat frontal frieze of a tall Devi standing in tribhanga on a
pink lotus, golden aura behind her, two small white elephants lifting water to her, a golden stream of coins pouring
into the bowl of a kneeling devotee (Arjuna receiving a boon) on the lower right; warm sandalwood parchment ground.
Devi and elephants from primitives (no female rig). Matches the reel's framing/light/palette only."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Devi on the Lotus Blessing the Kneeling Devotee"
CHECKLIST = [
    dict(item="Tall Devi standing on a pink lotus, left of centre", src="start_beats / composition", tags=["devi"], min=0.06),
    dict(item="Pink lotus pedestal", src="start_beats / palette", tags=["lotus"], min=0.015),
    dict(item="Smaller kneeling devotee, lower right", src="start_beats / composition", tags=["devotee"], min=0.015, where="right"),
    dict(item="White elephants flanking the Devi", src="start_beats", tags=["elephants"], min=0.01),
    dict(item="Golden aura and pouring gold stream into the bowl", src="vfx_elements / lighting", tags=["gold"], min=0.01),
    dict(item="Flat frontal frieze composition", src="camera_angle", cam=dict(lens_min=40, pitch_min=-6, pitch_max=6)),
    dict(item="Warm sandalwood parchment, cream silk, antique gold, lotus pink", src="palette", visual=True),
    dict(item="Painterly gouache look, soft diffused devotional light", src="art_style / lighting / atmosphere", visual=True),
]
TARGET_CELL = None
VISUAL = {6: "pass: warm sandalwood parchment wall and floor, cream silk, antique gold aura, mandorla and coin stream, pink lotus pedestals", 7: "partial: kuwahara gives a soft gouache feel and the light is soft and devotional, but forms read as 3D toy primitives rather than painted linework: the Devi (no female rig) is a cone-and-sphere figure, the elephants are simple white blobs, and the coin stream is a pale ribbon"}


def devi(k, loc, h=2.7, name="devi"):
    """tall Devi from primitives: ivory sari, gold crown and ornaments, four arms (two lifted holding lotuses)"""
    s = h / 2.7
    skin = k.mat("devi_skin", (0.78, 0.52, 0.32), 0.6)
    silk = k.mat("devi_silk", (0.92, 0.86, 0.74), 0.7)
    sash = k.mat("devi_sash", (0.7, 0.1, 0.12), 0.7)
    gold = k.mat("devi_gold", (0.9, 0.65, 0.25), 0.3, metal=1.0)
    pink = k.mat("devi_lotus", (0.95, 0.5, 0.6), 0.6)
    P = [k.cyl(name + "_skirt", 0.42 * s, 1.35 * s, (0, 0, 0), silk, seg=20, r2=0.2 * s),
         k.cyl(name + "_torso", 0.2 * s, 0.6 * s, (0.02 * s, 0, 1.35 * s), skin, seg=14, r2=0.17 * s),
         k.torus(name + "_belt", 0.21 * s, 0.03 * s, (0, 0, 1.36 * s), gold, seg=24, minor=6),
         k.cyl(name + "_sash", 0.21 * s, 0.14 * s, (0, 0, 1.5 * s), sash, seg=14),
         k.cyl(name + "_neck", 0.07 * s, 0.12 * s, (0.02 * s, 0, 1.94 * s), skin, seg=10),
         k.torus(name + "_necklace", 0.13 * s, 0.025 * s, (0.02 * s, -0.03 * s, 1.92 * s), gold, rot=(15, 0, 0), seg=24, minor=6),
         k.sphere(name + "_head", 0.14 * s, (0.03 * s, 0, 2.15 * s), skin, seg=14, scale=(0.9, 0.9, 1.1)),
         k.cyl(name + "_crown", 0.12 * s, 0.38 * s, (0.03 * s, 0, 2.24 * s), gold, seg=12, r2=0.03 * s)]
    for sx in (-1, 1):
        sh = (sx * 0.24 * s, 0, 1.85 * s)
        # lower arms: one blessing (varada) out toward the devotee, one at the hip
        a = k.cyl(name + f"_arm_lo{sx}", 0.045 * s, 0.6 * s, sh, skin, seg=8, r2=0.035 * s,
                  rot=(0, 160 if sx < 0 else 120, 0))
        b = k.cyl(name + f"_arm_hi{sx}", 0.045 * s, 0.55 * s, sh, skin, seg=8, r2=0.035 * s, rot=(0, sx * 40, 0))
        top = (sh[0] + sx * 0.55 * s * math.sin(math.radians(40)), 0, sh[2] + 0.55 * s * math.cos(math.radians(40)))
        P += [a, b, k.sphere(name + f"_held_lotus{sx}", 0.1 * s, top, pink, seg=10, scale=(1, 1, 0.8)),
              k.torus(name + f"_armlet{sx}", 0.05 * s, 0.015 * s, (sh[0], 0, sh[2] - 0.1 * s), gold, rot=(0, 90, 0), seg=16, minor=4)]
    o = k.join(P, name)
    o.location = loc
    o.rotation_euler = (0, math.radians(-4), math.radians(-12))
    return o


def lotus(k, loc, r=0.7, name="lotus"):
    pink = k.mat("lotus_pink", (0.95, 0.48, 0.58), 0.6)
    pale = k.mat("lotus_pale", (1.0, 0.8, 0.82), 0.6)
    P = [k.cyl(name + "_pod", r * 0.55, r * 0.25, (0, 0, r * 0.15), k.mat("lotus_pod", (0.9, 0.7, 0.3), 0.6), seg=16)]
    for ring, (n, rr, tilt, m) in enumerate(((10, r * 0.75, 70, pink), (8, r * 0.5, 45, pale))):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * ring) / n
            p = k.sphere(name + f"_pet{ring}{i}", r * 0.32, (math.cos(a) * rr, math.sin(a) * rr, r * 0.2), m, seg=12,
                         scale=(0.45, 1.0, 0.25))
            p.rotation_euler = (math.radians(tilt), 0, a - math.pi / 2)
            P.append(p)
    o = k.join(P, name)
    o.location = loc
    return o


def elephant(k, loc, s, face, name):
    """small white elephant with lifted trunk (primitives)"""
    m = k.mat(name + "_m", (0.92, 0.9, 0.86), 0.7)
    P = [k.sphere(name + "_body", 0.6 * s, (0, 0, 0.9 * s), m, seg=16, scale=(1.0, 1.4, 0.9)),
         k.sphere(name + "_head", 0.42 * s, (0, -0.85 * s, 1.15 * s), m, seg=14),
         k.ribbon(name + "_trunk", [(0, -1.2 * s, 1.1 * s), (0, -1.5 * s, 1.4 * s), (0, -1.55 * s, 1.85 * s), (0, -1.4 * s, 2.1 * s)],
                  [0.22 * s, 0.17 * s, 0.12 * s, 0.08 * s], m, up=(1, 0, 0))]
    for sx in (-1, 1):
        P.append(k.sphere(name + f"_ear{sx}", 0.35 * s, (sx * 0.38 * s, -0.75 * s, 1.2 * s), m, seg=12, scale=(0.25, 1, 1.1)))
        for sy in (-1, 1):
            P.append(k.cyl(name + f"_leg{sx}{sy}", 0.17 * s, 0.6 * s, (sx * 0.3 * s, sy * 0.45 * s, 0), m, seg=10))
    P[2].modifiers.new("sol", "SOLIDIFY").thickness = 0.15 * s
    o = k.join(P, name)
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(face))
    return o


def build(k):
    from mathutils import Vector
    k.render_setup(samples=20, style="painterly", exposure=-0.4)
    k.world_sky(zenith=(0.85, 0.72, 0.52), horizon=(0.9, 0.78, 0.58), ground=(0.6, 0.45, 0.3), strength=1.0)
    k.light("AREA", (0, -10, 6), color=(1.0, 0.92, 0.8), energy=2500, size=10, target=(0, 0, 1.5))
    parch = k.mat_noise("parchment", (0.55, 0.38, 0.22), (0.75, 0.58, 0.36), scale=1.5, rough=0.95, bump=0.2)
    k.plane("backdrop", 30, 30, (0, 3, 8), parch, rot=(90, 0, 0))
    k.plane("floor", 60, 60, (0, -10, 0), k.mat_noise("floor_m", (0.4, 0.26, 0.14), (0.55, 0.38, 0.22), scale=2, rough=0.95, bump=0.2))
    dv_loc = Vector((-0.45, 0.5, 0.45))
    k.tag(lotus(k, (dv_loc.x, dv_loc.y, 0.0), r=0.8), "lotus")
    k.tag(devi(k, tuple(dv_loc), h=3.0), "devi")
    cam = Vector((0, -9, 1.9))
    k.tag(k.halo((dv_loc.x, dv_loc.y + 0.4, 2.85), 0.55, color=(1.0, 0.75, 0.3), strength=4, face_to=tuple(cam), rings=2,
                 rays=24, name="aura_head"), "gold")
    k.tag(k.torus("mandorla", 1.0, 0.03, (dv_loc.x, dv_loc.y + 0.5, 1.75), k.emission("mandorla_m", (1.0, 0.72, 0.3), 4),
                  rot=(90, 0, 0), seg=64, minor=6, scale=(0.75, 1, 1.5)), "gold")
    for sx, x in ((-1, -1.55), (1, 0.65)):
        k.tag(elephant(k, (x, 1.0, 2.3), 0.42, -sx * 70, f"eleph{sx}"), "elephants")
        k.tag(lotus(k, (x, 1.0, 2.1), r=0.45, name=f"eleph_lotus{sx}"), "lotus")
    h = k.hero("arjuna", (1.05, -0.5, 0), face=-60, pose_name="kneel", tag_name="devotee")
    gold = k.mat("bowl_gold", (0.9, 0.65, 0.25), 0.3, metal=1.0)
    bowl = k.cyl("bowl", 0.14, 0.1, (0.75, -0.8, 0.0), gold, seg=16, r2=0.24)
    k.tag(bowl, "gold")
    coin = k.emission("coins", (1.0, 0.75, 0.3), 4)
    rnd = random.Random(2)
    p0, p1 = dv_loc + Vector((0.55, -0.1, 1.75)), Vector((0.75, -0.8, 0.15))
    pts = [p0.lerp(p1, t) + Vector((0, 0, 0.5 * math.sin(math.pi * t))) for t in [i / 8 for i in range(9)]]
    k.tag(k.ribbon("gold_stream", pts, [0.12] * 4 + [0.09, 0.07, 0.05, 0.04, 0.03], k.glow_falloff("stream", (1.0, 0.75, 0.3), 3, 1.5),
                   up=(0, 1, 0)), "gold")
    C = []
    for i in range(40):
        t = rnd.random()
        p = p0.lerp(p1, t) + Vector((rnd.uniform(-0.08, 0.08), 0, 0.5 * math.sin(math.pi * t) + rnd.uniform(-0.1, 0.1)))
        C.append(k.cyl(f"coin{i}", 0.04, 0.008, tuple(p), coin, seg=10, rot=(rnd.uniform(0, 90), rnd.uniform(0, 90), 0)))
    k.tag(k.join(C, "coins"), "gold")
    k.camera(tuple(cam), (0.2, 0.5, 1.75), lens=50)
    k.post(kuwahara=6, bloom=0.4, bloom_threshold=1.2, vignette=0.2, tint=(1.0, 0.85, 0.65, 0.12), saturation=0.95, contrast=4)
