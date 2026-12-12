"""REF-0247 Chakravyuha folk-mandala title plate (reel rebuild, original design): flat top-down 9:16 macro of a
hand-embroidered indigo-and-gold textile mandala laid on a cream sketchbook page. Concentric gold rings, a radial
ring of ochre/gold folk birds (phenakistoscope cycle), an outer ring of tiny terracotta chariot-warrior tiles (the
Chakravyuha), turquoise stitch dots, and a cream egg at the centre cracking into gold shards. Blue-ink storyboard
frames and bird sketches on the paper above; a dark indigo scroll strip of birds below. Soft studio key light."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Chakravyuha Folk Mandala Title Plate"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Indigo-and-gold textile mandala, radial geometry", src="art_style / end_beats", tags=["mandala"], min=0.2),
    dict(item="Radial ring of folk-art birds (phenakistoscope cycle cards)", src="animation_style / blender_tasks",
         tags=["birds"], min=0.03),
    dict(item="Central egg cracking into a gold shard mosaic", src="end_beats / vfx_elements", tags=["egg"], min=0.008),
    dict(item="Chakravyuha warrior / chariot tiles in the outer ring", src="mahabharata_application", tags=["warriors"],
         min=0.01),
    dict(item="Raw cream sketchbook page with blue-ink storyboard linework", src="art_style / start_beats", tags=["ink"],
         min=0.004),
    dict(item="Flat top-down orthographic mandala framing", src="camera_angle", cam=dict(pitch_max=-80)),
    dict(item="Deep indigo, antique gold, ochre, terracotta, turquoise and sketchbook cream / blue ink", src="palette",
         visual=True),
    dict(item="Soft studio key light on tactile embroidered/clay textures; warm artisanal mood", src="lighting / atmosphere",
         visual=True),
]
VISUAL = {6: "pass: deep indigo cloth, antique gold rings and birds, ochre petals, terracotta warrior tiles, turquoise stitch dots and turquoise scroll birds on a cream page with blue-ink storyboard sketches",
          7: "partial: soft even studio key with gentle gold-leaf speculars reads warm and crafted, but the cloth lacks visible embroidery stitching and the paper is flat beige rather than tactile sketchbook; the egg shards read as small gold flecks, not a mosaic"}


def bird(k, name, m, s=1.0):
    """flat folk bird (bustard-like) facing +X in the XY plane, at origin: body, neck, head, beak, tail, legs"""
    P = [k.sphere(name + "_b", 0.32 * s, (0, 0, 0), m, seg=16, scale=(1.3, 0.75, 0.15)),
         k.sphere(name + "_t", 0.18 * s, (-0.42 * s, 0.05 * s, 0), m, seg=10, scale=(1.4, 0.5, 0.12)),
         k.box(name + "_n", (0.07 * s, 0.32 * s, 0.03 * s), (0.36 * s, 0.25 * s, 0), m, rot=(0, 0, -30)),
         k.sphere(name + "_h", 0.08 * s, (0.48 * s, 0.42 * s, 0), m, seg=10, scale=(1, 1, 0.4)),
         k.box(name + "_k", (0.14 * s, 0.03 * s, 0.02 * s), (0.6 * s, 0.42 * s, 0), m)]
    for i, dx in enumerate((-0.06, 0.08)):
        P.append(k.box(f"{name}_l{i}", (0.025 * s, 0.3 * s, 0.02 * s), (dx * s, -0.36 * s, 0), m))
    return k.join(P, name)


def build(k):
    import bpy
    import _agent3 as A3
    rnd = random.Random(4)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.6, 0.58, 0.55), horizon=(0.6, 0.58, 0.55), strength=0.5)
    # sketchbook page and the blue-ink storyboard linework
    paper = k.mat_noise("paper", (0.72, 0.58, 0.4), (0.8, 0.67, 0.48), scale=8, rough=0.95, bump=0.05)
    k.plane("page", 16, 26, (0, 0, -0.06), paper)
    ink = k.mat("blue_ink", (0.06, 0.12, 0.38), 0.8)
    I = []
    for j, (x, y) in enumerate([(-2.6, 6.6), (0.0, 6.6), (2.6, 6.6)]):        # storyboard frames, top of page
        for a, b in (((-1.1, -0.75), (1.1, -0.75)), ((-1.1, 0.75), (1.1, 0.75)), ((-1.1, -0.75), (-1.1, 0.75)),
                     ((1.1, -0.75), (1.1, 0.75))):
            I.append(k.ribbon(f"frame{j}_{len(I)}", [(x + a[0], y + a[1], -0.04), (x + b[0], y + b[1], -0.04)],
                              [0.035, 0.035], ink))
        sk = bird(k, f"sketch{j}", ink, s=1.1)
        sk.location = (x, y, -0.04)
        sk.rotation_euler = (0, 0, math.radians(15 * (j - 1)))
        I.append(sk)
        for t in range(3):                                                    # hatch strokes
            I.append(k.ribbon(f"hatch{j}_{t}", [(x - 0.9, y - 0.55 + 0.12 * t, -0.04), (x - 0.4, y - 0.35 + 0.12 * t, -0.04)],
                              [0.015, 0.015], ink))
    for o in I:
        k.tag(o, "ink")
    # the indigo textile mandala
    indigo = k.mat_noise("indigo_cloth", (0.008, 0.015, 0.07), (0.02, 0.04, 0.14), scale=60, rough=0.85, bump=0.6)
    gold = k.mat("gold_leaf", (0.85, 0.6, 0.2), 0.35, metal=1.0)
    ochre = k.mat("ochre", (0.8, 0.5, 0.12), 0.7)
    terra = k.mat("terracotta", (0.65, 0.2, 0.08), 0.8)
    turq = k.mat("turquoise", (0.1, 0.6, 0.55), 0.5)
    M = [k.disc("cloth", 4.4, (0, 0, 0), indigo, seg=96)]
    for i, r in enumerate((0.95, 1.55, 2.95, 3.35, 4.3)):
        M.append(k.torus(f"ring{i}", r, 0.045 if i != 4 else 0.08, (0, 0, 0.02), gold, seg=128, minor=6,
                         scale=(1, 1, 0.4)))
    for i in range(48):                                                       # turquoise stitch dots
        a = 2 * math.pi * i / 48
        M.append(k.sphere(f"dot{i}", 0.06, (math.cos(a) * 3.15, math.sin(a) * 3.15, 0.02), turq, seg=8,
                          scale=(1, 1, 0.4)))
    for i in range(24):                                                       # gold petal fan inside ring 1
        a = 2 * math.pi * i / 24
        M.append(k.sphere(f"petal{i}", 0.22, (math.cos(a) * 1.25, math.sin(a) * 1.25, 0.02), ochre if i % 2 else gold,
                          seg=10, scale=(1.4, 0.45, 0.2)))
        M[-1].rotation_euler = (0, 0, a)
    for o in M:
        k.tag(o, "mandala")
    # radial ring of folk birds (one phenakistoscope cycle: wings/neck shift a little per card)
    for i in range(12):
        a = 2 * math.pi * i / 12
        b = bird(k, f"bird{i}", gold if i % 2 == 0 else ochre, s=1.25 + 0.06 * math.sin(i * 1.3))
        b.location = (math.cos(a) * 2.25, math.sin(a) * 2.25, 0.04)
        b.rotation_euler = (0, 0, a + math.pi / 2)
        k.tag(b, "birds")
    # outer ring: tiny terracotta chariot-warrior tiles (the Chakravyuha formation)
    for i in range(20):
        a = 2 * math.pi * i / 20
        x, y = math.cos(a) * 3.82, math.sin(a) * 3.82
        W = [k.box(f"tile{i}", (0.52, 0.52, 0.04), (0, 0, 0), terra),
             k.torus(f"twheel{i}", 0.11, 0.025, (-0.1, -0.12, 0.04), gold, seg=16, minor=4),
             k.box(f"tcar{i}", (0.3, 0.12, 0.03), (0.03, -0.02, 0.04), gold),
             k.box(f"tman{i}", (0.05, 0.22, 0.03), (0.08, 0.13, 0.04), gold),
             k.sphere(f"thead{i}", 0.045, (0.08, 0.27, 0.05), gold, seg=8, scale=(1, 1, 0.5))]
        t = k.join(W, f"warrior{i}")
        t.location = (x, y, 0.02)
        t.rotation_euler = (0, 0, a - math.pi / 2)
        k.tag(t, "warriors")
    # the cracking egg at the centre, gold shards lifting away, blue-ink crack lines
    egg = k.sphere("egg", 0.5, (0, 0, 0.12), k.mat("egg_shell", (0.9, 0.85, 0.72), 0.5), seg=32, scale=(1.05, 1.4, 0.5))
    E = [egg]
    pts = [(-0.3, 0.05, 0.36), (-0.15, -0.06, 0.36), (0.0, 0.08, 0.37), (0.13, -0.07, 0.36), (0.3, 0.04, 0.35)]
    E.append(k.ribbon("crack", pts, [0.025] * 5, ink, up=(0, 0, 1)))
    E.append(k.ribbon("crack2", [(0.0, 0.08, 0.37), (0.05, 0.3, 0.35), (-0.05, 0.6, 0.3)], [0.02] * 3, ink, up=(0, 0, 1)))
    E.append(A3.triangles(k, (0, 0), (0.8, 0.8), 22, (0.06, 0.12), gold, seed=6, y=0.0))
    E[-1].rotation_euler = (math.radians(90), 0, 0)
    E[-1].location = (0, 0, 0.08)
    for o in E:
        k.tag(o, "egg")
    # dark indigo scroll strip of birds across the bottom of the page
    S = [k.box("scroll", (11, 2.0, 0.04), (0, -7.0, -0.03), indigo)]
    for i in range(7):
        b = bird(k, f"sbird{i}", gold if i % 2 else turq, s=0.9)
        b.location = (-4.2 + i * 1.4, -7.0, 0.0)
        S.append(b)
    for o in S:
        k.tag(o, "scroll")
    k.light("SUN", (0, 0, 10), color=(1.0, 0.9, 0.75), energy=3.5, target=(1.5, 2.5, 0))
    k.light("POINT", (-6, -4, 8), color=(0.9, 0.9, 1.0), energy=1500, size=4)
    k.camera((0, 0, 24), (0, 0, 0), lens=50)
    k.post(bloom=0.2, bloom_threshold=1.5, vignette=0.25, saturation=1.1, contrast=6)
