"""CON-0032 Impact-frame starburst flash, 2D anime: snap smash-cut on two divine arrows colliding mid-air over the night
battlefield; a jagged radial white-cyan starburst spikes out of the collision, orange sparks and dark smoke begin to
bloom outward, chariot silhouettes far below. Dutch-tilted."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Impact-Frame Starburst Flash"
CHECKLIST = [
    dict(item="Jagged radial starburst shockwave at the collision", src="description / assets", tags=["starburst"], min=0.08, where="center"),
    dict(item="Two divine arrows meeting mid-air", src="description", tags=["arrows"], min=0.004),
    dict(item="Smoke blooming outward", src="description", tags=["smoke"], min=0.05),
    dict(item="Battlefield below (chariots, ground)", src="style shot_scale", tags=["field"], min=0.05, where="lower_third"),
    dict(item="Stark white-cyan high-contrast spikes", src="lighting", visual=True),
    dict(item="Navy-black ambient, white-hot core, orange-gold sparks; dutch-tilted anime impact frame", src="palette / camera_angle / style", visual=True),
]
TARGET_CELL = None
VISUAL = {4: "pass: big white spikes with cyan edging radiate from a white-hot core against near-black", 5: "partial: navy-black, white core and dutch tilt read as an impact frame; orange sparks are tiny, the lit smoke puffs read as a pale grey-blue cloud ring, and the ink pass turns the soldier line into busy toy cut-outs"}


def build(k):
    from mathutils import Vector
    import _agent1 as A
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.004, 0.006, 0.03), horizon=(0.03, 0.05, 0.12), ground=(0.01, 0.01, 0.03), strength=0.8, stars=0.3)
    k.sun(azimuth=20, elevation=30, color=(0.4, 0.55, 1.0), strength=0.6)
    F = [k.ground(c1=(0.03, 0.03, 0.05), c2=(0.07, 0.06, 0.08), scale=0.3, bump=0.3)]
    sil = k.silhouette_mat("field_sil", (0.01, 0.012, 0.025))
    src = k.kit("krk_rank_chariot", (-9, 30, 0), face=60, m=sil)
    F.append(src)
    for i, (x, y, f) in enumerate(((7, 34, -50), (-2, 42, 80), (14, 46, -70))):
        F.append(k.instance(src, (x, y, 0), f))
    F += k.soldier_line(-20, 20, 26, 26, kind="krk_kaurava_soldier", m=sil, seed=3, face=20, tag_name="field")
    for o in F:
        k.tag(o, "field")
    c = Vector((0, 20, 9))
    cam = Vector((0, -2, 3.5))
    rnd = random.Random(4)
    wc = k.emission("spike_white", (0.85, 0.97, 1.0), 30)
    cy = k.emission("spike_cyan", (0.3, 0.85, 1.0), 18)
    S = []
    view = (cam - c).normalized()
    side = view.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(view).normalized()
    for i in range(22):
        a = 2 * math.pi * i / 22 + rnd.uniform(-0.1, 0.1)
        L = rnd.uniform(6.0, 12.0) if i % 2 else rnd.uniform(3.0, 6.0)
        d = (side * math.cos(a) + up * math.sin(a)).normalized()
        mid = c + d * L * 0.45 + side.cross(d) * rnd.uniform(-0.3, 0.3)
        S.append(k.ribbon(f"spike{i}", [c, mid, c + d * L], [1.4, 0.7, 0.0], wc if i % 3 else cy, up=view))
    S.append(k.sphere("core", 1.6, tuple(c), k.emission("core_m", (1, 1, 1), 40), seg=20))
    for o in k.shock_rings(tuple(c), (2.4, 3.6), color=(0.4, 0.9, 1.0), strength=12, thick=0.05, squash=1.0, name="ring"):
        o.visible_shadow = False   # untagged: its see-through glow would replace the solid spikes' ID coverage
    for o in S:
        o.visible_shadow = False
        k.tag(o, "starburst")
    k.light("POINT", tuple(c), color=(0.8, 0.95, 1.0), energy=2e4, size=1.0)
    gold = k.emission("arrow_gold", (1.0, 0.7, 0.25), 15)
    blue = k.emission("arrow_blue", (0.4, 0.85, 1.0), 15)
    A1 = k.arrow(tuple(c + Vector((-9, -1, -2.5))), tuple(c + Vector((-0.6, 0, -0.1))), r=0.06, m=gold, head_m=gold, name="arrowL")
    A2 = k.arrow(tuple(c + Vector((9, 1, -1.8))), tuple(c + Vector((0.6, 0, 0.1))), r=0.06, m=blue, head_m=blue, name="arrowR")
    for o in (A1, A2):
        k.tag(o, "arrows")
    k.tag(k.ribbon("trailL", [c + Vector((-14, -1.5, -3.8)), c + Vector((-1, 0, -0.2))], [0.0, 0.25], gold, up=view), "arrows")
    k.tag(k.ribbon("trailR", [c + Vector((14, 1.5, -2.8)), c + Vector((1, 0, 0.2))], [0.0, 0.25], blue, up=view), "arrows")
    smm = k.mat_noise("smoke_m", (0.05, 0.05, 0.08), (0.14, 0.13, 0.17), scale=2, rough=1.0, bump=0.3)
    sm = []
    for i in range(14):
        a = 2 * math.pi * i / 14 + rnd.uniform(-0.2, 0.2)
        rr = rnd.uniform(5, 9)
        p = c + side * math.cos(a) * rr + up * math.sin(a) * rr * 0.7 + Vector((0, 4, 0))
        sm.append(k.sphere(f"smoke{i}", rnd.uniform(2, 3.5), tuple(p), smm, seg=16))
    for o in sm:
        k.tag(o, "smoke")
    A.embers(k, tuple(c), (6, 2, 4), n=90, color=(1.0, 0.6, 0.2), strength=14, seed=2, up=tuple(view))
    k.camera(tuple(cam), tuple(c + Vector((0, 0, -2.5))), lens=28, roll=-10)
    k.post(bloom=0.25, bloom_threshold=2.0, posterize=10, ink=1.0, vignette=0.35, saturation=1.15, contrast=12)
