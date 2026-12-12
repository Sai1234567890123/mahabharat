"""CON-0038 Ink-Wash Parva Title Sequence: 2.5D layered paper tableau for a parva title card: Rishi Vyasa seated on a
rock at the Ganga's bank, right hand raised in blessing over the river, a warm golden aura of brush-stroke rays behind
him and gold streams flowing from his hand into the teal water; layered ink-wash hill cut-outs on parchment, paper
reed cards in the foreground. Flat frontal 50 mm (start of a slow lateral pan). Vyasa from primitives (no sage rig)."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Ink-Wash Parva Title Sequence"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Rishi Vyasa seated in blessing, left of centre", src="description", tags=["vyasa"], min=0.015),
    dict(item="Ganga river winding through the tableau", src="description (Ganga's river blessing) / palette teal", tags=["river"], min=0.03),
    dict(item="Layered parchment and ink-wash paper cut-out planes", src="camera_plan (2.5D layered paper) / assets", tags=["paper_layers"], min=0.15),
    dict(item="Warm golden aura brush strokes and blessing stream", src="lighting_plan / style vfx_elements", tags=["aura"], min=0.01),
    dict(item="Flat frontal 2.5D framing", src="camera_plan / style camera_angle", cam=dict(lens_min=40, pitch_min=-8, pitch_max=6)),
    dict(item="Sandalwood parchment, antique gold, cream and teal process palette", src="style palette", visual=True),
    dict(item="Serene ink-wash / gouache painterly title-card look", src="art_style / vfx_requirements", visual=True),
]
VISUAL = {5: "pass: warm sandalwood parchment ground and hills, cream and gold aura rays, teal-green Ganga and ink-wash bands", 6: "partial: layered paper cut-outs, ink outlines and kuwahara give a serene 2.5D title-card look, but the gold blessing streams render pale cream rather than glowing gold, the far ink-wash hills are flat beige, and Vyasa is a simple primitive figure (no sage rig)"}


def vyasa(k, loc, s=1.0, name="vyasa"):
    """seated sage: saffron robe pyramid, bare shoulder, long white beard and hair bun, blessing right hand"""
    skin = k.mat("vy_skin", (0.55, 0.36, 0.22), 0.6)
    robe = k.mat("vy_robe", (0.85, 0.5, 0.18), 0.8)
    white = k.mat("vy_white", (0.95, 0.93, 0.88), 0.7)
    P = [k.sphere(name + "_lap", 0.55 * s, (0, 0, 0.18 * s), robe, seg=16, scale=(1.0, 0.75, 0.38)),
         k.cyl(name + "_torso", 0.24 * s, 0.6 * s, (0, 0, 0.2 * s), robe, seg=14, r2=0.17 * s),
         k.sphere(name + "_shoulder", 0.12 * s, (-0.16 * s, -0.02 * s, 0.76 * s), skin, seg=10),
         k.sphere(name + "_head", 0.14 * s, (0, 0, 1.0 * s), skin, seg=14, scale=(0.9, 0.95, 1.1)),
         k.cyl(name + "_beard", 0.11 * s, 0.34 * s, (0, -0.07 * s, 0.62 * s), white, seg=10, r2=0.02 * s, rot=(180, 0, 0)),
         k.sphere(name + "_hair", 0.15 * s, (0, 0.03 * s, 1.04 * s), white, seg=12, scale=(1, 1, 0.9)),
         k.sphere(name + "_bun", 0.08 * s, (0, 0.02 * s, 1.2 * s), white, seg=10)]
    P[4].location = (0, -0.07 * s, 0.96 * s)
    # right hand raised in blessing (abhaya) out toward the river, left hand resting on the knee
    P.append(k.ribbon(name + "_arm_r", [(0.2 * s, -0.02 * s, 0.75 * s), (0.4 * s, -0.12 * s, 0.6 * s), (0.5 * s, -0.2 * s, 0.9 * s)],
                      [0.09 * s, 0.08 * s, 0.07 * s], skin, up=(0, 1, 0)))
    P.append(k.sphere(name + "_palm", 0.06 * s, (0.5 * s, -0.21 * s, 0.97 * s), skin, seg=10, scale=(0.7, 0.4, 1.2)))
    P.append(k.sphere(name + "_hand_l", 0.06 * s, (-0.38 * s, -0.3 * s, 0.3 * s), skin, seg=10))
    o = k.join(P, name)
    o.location = loc
    return o


def build(k):
    from mathutils import Vector
    import _agent1 as A
    rnd = random.Random(4)
    k.render_setup(samples=20, style="painterly", exposure=-0.2)
    k.world_sky(zenith=(0.85, 0.72, 0.52), horizon=(0.9, 0.78, 0.58), ground=(0.6, 0.45, 0.3), strength=1.0)
    k.light("AREA", (0, -12, 7), color=(1.0, 0.9, 0.75), energy=3500, size=12, target=(0, 4, 1.5))
    k.light("POINT", (-2.2, 3.4, 2.2), color=(1.0, 0.7, 0.3), energy=120, size=0.5)   # aura warmth on Vyasa

    # layered paper planes, back to front: parchment sky, two ink-wash hill cut-outs, a warm near bank
    L = [k.plane("parchment_back", 60, 30, (0, 16, 8), k.mat_noise("parch_back", (0.72, 0.56, 0.36), (0.86, 0.72, 0.5),
                                                                       scale=1.2, rough=0.95, bump=0.15), rot=(90, 0, 0))]
    wash = [((0.42, 0.36, 0.3), (0.55, 0.47, 0.37)), ((0.25, 0.23, 0.22), (0.38, 0.33, 0.28)), ((0.17, 0.3, 0.3), (0.28, 0.42, 0.4))]
    for i, (y, z0, top) in enumerate(((13, 0, [3.5, 6.5, 4.8, 7.8, 5.2, 4.0, 6.8, 5.5]),
                                      (10, 0, [2.2, 3.8, 2.5, 4.6, 3.0, 2.0, 3.6, 2.4]),
                                      (7.5, 0, [1.0, 1.4, 0.9, 1.6, 1.2, 0.8, 1.5, 1.1]))):
        c1, c2 = wash[i]
        L.append(A.paper_card(k, y, -22, 22, z0, top, k.mat_noise(f"inkwash{i}", c1, c2, scale=2.5, rough=0.95, bump=0.1),
                              name=f"paper_hill{i}", seed=i, rough=0.12))
    L.append(A.paper_card(k, 5.2, -22, 22, 0, [0.5, 0.7, 0.4, 0.3, 0.2, 0.25, 0.35, 0.3], k.mat_noise("near_bank", (0.55, 0.4, 0.24),
                          (0.7, 0.54, 0.34), scale=3, rough=0.95, bump=0.15), name="paper_bank", seed=7, rough=0.05))
    for o in L:
        k.tag(o, "paper_layers")
    k.plane("floor", 80, 40, (0, -4, 0), k.mat_noise("floor_m", (0.5, 0.36, 0.22), (0.65, 0.5, 0.32), scale=2, rough=0.95, bump=0.1))

    # Ganga: a teal paper river winding from the far hills to the front
    water = k.mat_noise("ganga", (0.2, 0.5, 0.52), (0.45, 0.72, 0.7), scale=6, rough=0.3, bump=0.05)
    pts = [(6.0, 12.5, 0.02), (3.0, 9.5, 0.02), (4.5, 6.5, 0.02), (1.5, 3.0, 0.02), (2.5, 0.0, 0.02), (0.5, -2.5, 0.02)]
    pts = [tuple(Vector(pts[i]).lerp(Vector(pts[i + 1]), t / 6)) for i in range(len(pts) - 1) for t in range(6)] + [pts[-1]]
    pts = [tuple(sum((Vector(pts[max(0, min(len(pts) - 1, i + d))]) for d in (-2, -1, 0, 1, 2)), Vector()) / 5) for i in range(len(pts))]
    ws = [0.8 + 3.8 * i / (len(pts) - 1) for i in range(len(pts))]
    k.tag(k.ribbon("river", pts, ws, water, up=(0, 0, 1)), "river")
    k.tag(k.ribbon("river_foam", [(p[0] + 0.3, p[1], 0.03) for p in pts], [0.05 + 0.13 * i / (len(pts) - 1) for i in range(len(pts))],
                   k.mat("foam", (0.95, 0.92, 0.85), 0.5), up=(0, 0, 1)), "river")

    # Vyasa on a rock at the left bank
    rock = A.boulder(k, (-2.2, 3.0, 0.2), (1.1, 0.8, 0.55), k.mat_noise("rock_m", (0.3, 0.26, 0.22), (0.45, 0.38, 0.3), scale=3), seed=2)
    v = vyasa(k, (-2.2, 2.9, 0.62), s=1.15)
    k.tag(v, "vyasa")
    k.tag(rock, "vyasa_rock")
    cam = Vector((0, -9.5, 1.6))
    head = Vector((-2.2, 2.9, 0.62 + 1.0 * 1.15))
    k.tag(k.halo((head.x, head.y + 0.4, head.z), 0.75, color=(1.0, 0.72, 0.3), strength=2.6, face_to=tuple(cam), rings=2, rays=28,
                 name="aura_head"), "aura")
    # golden brush-stroke streams flowing from the blessing hand down into the river
    gm = k.emission("gold_stroke", (1.0, 0.68, 0.22), 2.5)
    hand = Vector((-2.2 + 0.5 * 1.15, 2.9 - 0.2 * 1.15, 0.62 + 0.97 * 1.15))
    for i in range(5):
        end = Vector((1.2 + i * 0.6, 1.5 - i * 0.6, 0.05))
        pts = [hand.lerp(end, t) + Vector((0, 0, 0.9 * math.sin(math.pi * t) + rnd.uniform(-0.05, 0.05))) for t in [j / 10 for j in range(11)]]
        k.tag(k.ribbon(f"gold_stream{i}", pts, [0.015 + 0.06 * math.sin(math.pi * j / 10) for j in range(11)], gm, up=(0, 1, 0)), "aura")

    # foreground paper reeds / lotus-leaf cut-outs framing the lower corners
    reed = k.mat_noise("reed_m", (0.12, 0.16, 0.12), (0.2, 0.26, 0.18), scale=3, rough=0.9, bump=0.1)
    F = []
    for sx in (-1, 1):
        for j in range(7):
            x = sx * (1.45 + j * 0.13 + rnd.uniform(-0.05, 0.05))
            hgt = rnd.uniform(0.8, 1.6)
            F.append(k.ribbon(f"reed{sx}{j}", [(x, -4.5, 0), (x + sx * 0.1, -4.5, hgt * 0.6), (x + sx * 0.25, -4.5, hgt)],
                              [0.07, 0.045, 0.0], reed, up=(0, 1, 0)))
    for o in F:
        k.tag(o, "paper_layers")
    k.camera(tuple(cam), (0, 4, 1.15), lens=50)
    k.post(kuwahara=6, ink=0.5, bloom=0.3, bloom_threshold=1.2, vignette=0.25, tint=(1.0, 0.86, 0.66, 0.1), saturation=0.95, contrast=5)
