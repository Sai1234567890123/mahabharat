"""REF-0021 rebuild (Samudra Manthan lookdev): wide reveal of Lakshmi enthroned in a giant pink lotus with a scalloped
conch-shell back, on the sea floor among dark sunken temple pillars. Warm golden-pink key glow and gold halo on the
goddess against cool teal god-rays from the surface; orange-gold fish and drifting gold dust; crimson-and-gold saree,
gold mukut. Painterly kuwahara oil look. Lakshmi is built from primitives (no female rig). Matches the reel's light,
palette and framing only; no figure, pose or design is copied."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Lakshmi Enthroned in the Ocean Lotus"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Goddess enthroned, centred, crimson saree and gold mukut", src="end_beats / mahabharata_application", tags=["lakshmi"], min=0.015, where="center"),
    dict(item="Giant pink lotus / conch shell throne", src="end_beats / palette", tags=["lotus_throne"], min=0.08),
    dict(item="Dark underwater temple ruins behind", src="middle_beats (dark underwater ruins)", tags=["ruins"], min=0.03),
    dict(item="Cool teal underwater light shafts", src="lighting / vfx_elements", tags=["rays"], min=0.02),
    dict(item="Swimming orange-gold fish and gold dust", src="vfx_elements / atmosphere", tags=["fish"], min=0.002),
    dict(item="Eye-level / slight low-angle full-body wide reveal", src="camera_angle / shot_scale", cam=dict(pitch_min=-3, pitch_max=12, lens_min=30)),
    dict(item="Warm golden-pink key on the goddess against cool teal-indigo depths", src="lighting / palette", visual=True),
    dict(item="Painterly impasto oil look, serene hazy underwater sanctuary", src="art_style / atmosphere", visual=True),
]
VISUAL = {6: "pass: warm golden-pink glow, gold halo and pink lotus/shell around the crimson-clad goddess against cool teal-indigo depths and teal shafts", 7: "partial: kuwahara gives a soft painted look and hazy underwater depth with fish and gold dust, but no thick impasto brushwork, and the goddess is a small primitive figure (no female rig) with little facial or jewellery detail"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as A
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.12, 0.16), horizon=(0.02, 0.07, 0.1), ground=(0.01, 0.03, 0.05), strength=1.0)
    k.ground(c1=(0.04, 0.08, 0.08), c2=(0.1, 0.14, 0.12), scale=0.4)

    # sunken temple ruins: dark pillars, a broken lintel, toppled drums
    stone = k.mat_noise("ruin_stone", (0.03, 0.07, 0.08), (0.08, 0.14, 0.14), scale=3, rough=0.9, bump=0.5)
    for i, (x, y, h) in enumerate(((-3.2, 5, 7), (-1.4, 8, 6.5), (1.6, 8, 5.0), (3.4, 5.5, 7.5), (-4.8, 10, 6), (5.0, 11, 4.0))):
        k.tag(k.pillar((x, y, 0), h=h, r=0.45, m=stone, name=f"ruin_pillar{i}"), "ruins")
    k.tag(k.box("lintel", (4.0, 0.7, 0.6), (-2.3, 6.5, 6.6), stone, rot=(0, 8, 4)), "ruins")
    k.tag(k.cyl("drum", 0.5, 0.8, (2.8, 3.5, 0.5), stone, rot=(80, 0, 30)), "ruins")
    k.tag(k.box("back_wall", (14, 0.8, 4.0), (0, 13, 2.0), stone), "ruins")

    # giant pink lotus throne with a scalloped conch-shell back
    pink = k.mat("lotus_pink", (0.95, 0.42, 0.52), 0.55)
    pale = k.mat("lotus_pale", (1.0, 0.72, 0.76), 0.55)
    shell = k.mat("shell_pink", (0.9, 0.5, 0.55), 0.35)
    L = []
    for ring, (n, rr, tilt, m, sc) in enumerate(((12, 1.6, 28, pink, 0.8), (10, 1.1, 48, pale, 0.5))):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * ring) / n
            p = k.sphere(f"petal{ring}_{i}", sc, (math.cos(a) * rr, math.sin(a) * rr, 0.55), m, seg=16,
                         scale=(0.5, 1.0, 0.18))
            p.rotation_euler = (math.radians(tilt), 0, a - math.pi / 2)
            L.append(p)
    L.append(k.cyl("lotus_pod", 1.0, 0.3, (0, 0, 0.45), k.mat("pod", (0.85, 0.62, 0.3), 0.5), seg=24))
    for i in range(9):    # fluted conch-shell fan behind the goddess
        a = math.radians(-70 + 140 * i / 8)
        L.append(k.ribbon(f"shell_rib{i}", [(0, 0.9, 0.7), (math.sin(a) * 2.2, 1.3, 0.7 + math.cos(a) * 2.6)], [0.15, 0.55],
                          shell if i % 2 else pale, up=(0, 1, 0)))
    L.append(k.torus("shell_lip", 2.4, 0.08, (0, 1.32, 0.7), shell, rot=(90, 0, 0), seg=64, minor=8, scale=(0.9, 1.08, 1)))
    throne = k.join(L, "lotus_throne")
    k.tag(throne, "lotus_throne")

    crimson = k.mat("saree_crimson", (0.55, 0.03, 0.04), 0.5)
    gold = k.mat("gold_leaf", (0.9, 0.62, 0.25), 0.3, metal=1.0)
    skin = k.mat("goddess_skin", (0.72, 0.42, 0.28), 0.45)
    g, hands = A.woman(k, (0, 0.1, 0.72), face=0, h=1.7, pose="seat", saree=crimson, border=gold, skin=skin, veil=False,
                       name="lakshmi")
    k.tag(g, "lakshmi")
    s = 1.7 / 1.6
    hz = 0.72 + (0.22 + 0.55 + 0.17) * s
    C = []
    r, z = 0.1, hz + 0.06
    for i in range(4):
        C.append(k.cyl(f"mukut{i}", r, 0.07, (0, 0.1, z), gold, seg=16, r2=r * 0.8))
        z += 0.06
        r *= 0.8
    C.append(k.cyl("mukut_tip", r, 0.08, (0, 0.1, z), gold, seg=12, r2=0.0))
    C.append(k.torus("necklace", 0.12, 0.015, (0, 0.06, hz - 0.22), gold, seg=24, minor=4, rot=(20, 0, 0)))
    k.tag(k.join(C, "mukut"), "lakshmi")
    # pink lotus held in the raised hand, translucent pink veil drifting off the shoulder
    k.tag(A.lotus(k, tuple(hands + Vector((0, -0.05, 0.12))), r=0.13, name="hand_lotus"), "lakshmi")
    k.ribbon("veil", [(-0.2, 0.15, hz - 0.15), (-0.7, 0.3, hz - 0.3), (-1.2, 0.2, hz - 0.1), (-1.6, 0.4, hz + 0.2)],
             [0.2, 0.35, 0.4, 0.3], k.glow_falloff("veil_m", (1.0, 0.55, 0.65), 0.35, 1.0), up=(0, 1, 0))

    cam = Vector((0, -6.4, 1.6))
    k.tag(k.halo((0, 0.6, hz + 0.05), 0.55, color=(1.0, 0.72, 0.35), strength=2.0, face_to=tuple(cam), rings=2, rays=16,
                 name="halo"), "halo")
    # warm golden-pink key + soft glow around the goddess, cool teal rim from above
    k.light("AREA", (-2.5, -4.0, 3.2), color=(1.0, 0.7, 0.6), energy=900, size=3, target=(0, 0.2, 1.4))
    k.light("POINT", (0, -1.2, 1.6), color=(1.0, 0.65, 0.45), energy=90, size=0.5)
    k.light("SPOT", (0, 4, 12), color=(0.35, 0.85, 0.9), energy=4000, size=1.0, target=(0, 0.5, 1.0), spot=40)
    rays = A.open_rays(k, (1.5, 9, 16), (0, 1, 0), n=7, length=20, spread=14, width=(0.12, 0.5), color=(0.4, 0.9, 0.95),
                       strength=0.7, seed=2, name="teal_rays")
    for o in rays:
        k.tag(o, "rays")

    # orange-gold fish and gold dust
    fm = k.mat("fish_gold", (1.0, 0.45, 0.08), 0.4, emit=(1.0, 0.5, 0.1), emit_strength=0.6)
    import random
    rnd = random.Random(5)
    for i in range(9):
        p = (rnd.uniform(-1.8, 1.8), rnd.uniform(-2.5, 2.0), rnd.uniform(1.2, 4.2))
        k.tag(A.fish(k, p, L=rnd.uniform(0.25, 0.4), m=fm, face=rnd.uniform(60, 120) * rnd.choice((-1, 1)), name=f"fish{i}"), "fish")
    k.motes((0, 0, 2.2), (2.5, 2.5, 2.0), n=140, r=(0.006, 0.016), color=(1.0, 0.8, 0.4), strength=4, name="gold_dust")
    k.motes((0, 3, 3.0), (4, 3, 3), n=80, r=(0.01, 0.03), color=(0.6, 0.9, 0.95), strength=1.5, name="bubbles")

    k.camera(tuple(cam), (0, 0, 1.8), lens=36)
    k.post(kuwahara=6, bloom=0.4, bloom_threshold=1.0, vignette=0.3, mist=(6, 18, (0.04, 0.14, 0.17), 0.45), saturation=1.1, contrast=5)
