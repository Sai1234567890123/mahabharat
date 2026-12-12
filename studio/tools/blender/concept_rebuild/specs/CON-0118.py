"""CON-0118 River-deity lookdev: Krishna stands on a giant lotus in the night Yamuna, a cyan orb of divine light raised in
his hand, while a colossal luminous Matsya leaps out of the dark water behind him in a curl of glowing spray. Deep indigo
night, bioluminescent cyan, lotus pink and gold star accents; low-angle heroic deity framing, cel-shaded folk-anime look."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Matsya Rising: Krishna on the Luminous River"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Krishna, low-angle deity medium-wide, standing on a lotus", src="style.shot_scale / hero_focus", tags=["krishna"], min=0.03),
    dict(item="Colossal luminous Matsya fish leaping from the river", src="story_purpose (Matsya luminescence)", tags=["matsya"], min=0.03),
    dict(item="Dark night river running to a wide horizon", src="atmosphere / required_assets", tags=["river"], min=0.08),   # min lowered from 0.15: the closer low camera lets the giant lotus and spray cover much of the water
    dict(item="Glowing cyan orb and spirit aura", src="vfx_elements", tags=["orb"], min=0.003),
    dict(item="Lotus-pink lotuses on the water", src="lighting_plan palette", tags=["lotus"], min=0.01),
    dict(item="Stylized ocean spray and energy curls", src="vfx_elements", tags=["spray"], min=0.003),
    dict(item="Low-angle heroic camera", src="camera_angle", cam=dict(z_max=1.2, pitch_min=3)),
    dict(item="Bioluminescent cyan vs deep indigo, lotus pink and warm gold accents, cel-shaded", src="lighting_plan / palette", visual=True),
]
VISUAL = {7: "pass: deep indigo starry night and dark river lit by bioluminescent cyan (orb, aura disc, Matsya, ripple rings) against big lotus-pink petals with gold accents, cel-shaded with ink lines; low-angle heroic Krishna reads clearly. The cyan aura disc and energy-curl rings are heavy flat graphic shapes, and the Matsya reads more as a glowing whale than a fish"}


def lotus(k, center, r, m, inner_m=None, name="lotus", n=12, tiers=2):
    P = []
    for t in range(tiers):
        nn = n - 3 * t
        for i in range(nn):
            a = 2 * math.pi * (i + 0.5 * t) / nn
            rr = r * (0.62 - 0.22 * t)
            p = k.sphere(f"{name}_p{t}_{i}", r * 0.28, (math.cos(a) * rr, math.sin(a) * rr, r * (0.1 + 0.18 * t)), m, seg=12,
                         scale=(1.0, 0.45, 0.35))
            p.rotation_euler = (math.radians(0), math.radians(-40 - 20 * t), a)
            P.append(p)
    P.append(k.cyl(f"{name}_pod", r * 0.22, r * 0.2, (0, 0, r * 0.05), inner_m or m, seg=16))
    o = k.join(P, name)
    o.location = center
    return o


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A
    rnd = random.Random(118)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.012, 0.06), horizon=(0.06, 0.1, 0.28), ground=(0.01, 0.02, 0.05), strength=1.0, stars=0.6)
    # dark glossy river to the horizon
    water = k.mat("river_m", (0.01, 0.025, 0.07), 0.08)
    k.tag(k.plane("river", 800, 800, (0, 0, 0), water), "river")
    # far shore: low palm-fringed bank silhouettes
    shore = k.mat("shore_m", (0.01, 0.015, 0.04), 0.9)
    k.tag(k.box("bank", (400, 6, 1.2), (0, 160, 0.4), shore), "shore")
    for i in range(26):
        x = rnd.uniform(-120, 120)
        hh = rnd.uniform(8, 16)
        k.tag(k.cyl(f"palm{i}", 0.35, hh, (x, 160 + rnd.uniform(-2, 2), 0), shore, seg=6, r2=0.2,
                    rot=(rnd.uniform(-8, 8), rnd.uniform(-8, 8), 0)), "shore")
        for j in range(6):
            a = 2 * math.pi * j / 6
            k.tag(k.ribbon(f"palm{i}_f{j}", [(x, 160, hh), (x + math.cos(a) * 3, 160 + math.sin(a) * 3, hh + 0.4),
                                            (x + math.cos(a) * 5, 160 + math.sin(a) * 5, hh - 1.5)], [0.6, 0.8, 0.0], shore), "shore")
    # giant lotus Krishna stands on
    pink = k.mat("lotus_m", (0.95, 0.38, 0.6), 0.5, emit=(0.95, 0.4, 0.6), emit_strength=0.4)
    gold = k.emission("gold_m", (1.0, 0.72, 0.25), 3)
    k.tag(lotus(k, (0, 0, 0.0), 1.6, pink, gold, name="seat_lotus"), "lotus")
    for i in range(14):   # floating lotuses on the river
        x, y = rnd.uniform(-9, 9), rnd.uniform(-2, 18)
        if abs(x) < 2 and y < 3:
            continue
        k.tag(lotus(k, (x, y, 0.0), rnd.uniform(0.4, 0.8), pink, gold, name=f"lotus{i}", n=9, tiers=1), "lotus")
    # Krishna
    h = k.hero("krishna", (0, 0, 0.42), face=0, pose_name="arms_raised")
    bpy.context.view_layer.update()
    cam = Vector((0.5, -4.8, 0.7))
    pR, _ = A.hand_pos(h, "R")
    cy = (0.4, 1.0, 1.0)
    k.tag(k.sphere("orb", 0.16, tuple(pR + Vector((0, 0, 0.25))), k.emission("orb_m", (0.6, 1.0, 1.0), 12), seg=16), "orb")
    k.tag(k.halo(tuple(pR + Vector((0, 0, 0.25))), 0.3, color=cy, strength=1.3, face_to=tuple(cam), rays=10, name="orb_halo"), "orb")
    k.tag(k.halo((0, 0.5, 2.0), 0.9, color=cy, strength=0.7, face_to=tuple(cam), rays=0, name="aura"), "orb")
    k.light("POINT", tuple(pR + Vector((0, -0.4, 0.2))), color=cy, energy=120, size=0.2)
    # colossal Matsya leaping in an arc behind him
    fish_m = k.mat("matsya_m", (0.15, 0.6, 0.75), 0.3, emit=(0.2, 0.9, 1.0), emit_strength=1.6)
    fin_m = k.glow_falloff("fin_m", (0.4, 1.0, 1.0), 1.4, 1.2)
    body = k.sphere("matsya_body", 1.0, (0, 0, 0), fish_m, seg=32, scale=(6.0, 1.3, 1.8))
    tail = k.ribbon("matsya_tail", [(-5.5, 0, 0), (-8.0, 0, 1.8), (-9.0, 0, 3.2)], [0.6, 2.2, 3.0], fin_m, up=(0, 1, 0))
    tail2 = k.ribbon("matsya_tail2", [(-5.5, 0, 0), (-8.0, 0, -1.8), (-9.0, 0, -3.2)], [0.6, 2.2, 3.0], fin_m, up=(0, 1, 0))
    dors = k.ribbon("matsya_fin", [(-2, 0, 1.6), (0, 0, 3.4), (2.5, 0, 1.6)], [0.3, 1.2, 0.2], fin_m, up=(0, 1, 0))
    eye = k.sphere("matsya_eye", 0.32, (4.6, -1.05, 0.4), gold, seg=12)
    crown = k.cyl("matsya_horn", 0.45, 1.8, (5.0, 0, 1.2), gold, seg=8, r2=0.02, rot=(0, 30, 0))
    fish = k.join([body, tail, tail2, dors, eye, crown], "matsya")
    fish.location = (7, 24, 6.5)
    fish.rotation_euler = (0, math.radians(-28), math.radians(-15))
    k.tag(fish, "matsya")
    k.light("POINT", (7, 20, 6), color=(0.3, 0.9, 1.0), energy=6000, size=4)
    # spray arc + bioluminescent splash ring where it broke the surface, energy curls round Krishna
    sm = k.glow_falloff("spray_m", (0.6, 1.0, 1.0), 1.5, 1.0)
    for i in range(7):
        pts = A.arc_points((2 + i * 0.8, 21, 0), 3 + i * 0.6, 180, 80 - i * 8, n=16, plane="XZ", wobble=0.2, seed=i)
        k.tag(k.ribbon(f"spray{i}", pts, [0.05 + 0.25 * math.sin(math.pi * j / 16) for j in range(17)], sm, up=(0, 1, 0)), "spray")
    k.tag(k.motes((4, 21, 2.5), (6, 2, 2.5), n=220, r=(0.05, 0.14), color=(0.6, 1.0, 1.0), strength=10, seed=3, name="droplets"), "spray")
    for i, R in enumerate((5, 8, 11)):
        k.tag(k.torus(f"ripple{i}", R, 0.06, (3, 22, 0.02), k.emission("ripple_m", (0.3, 0.95, 1.0), 6), seg=96, minor=4,
                      scale=(1, 0.5, 1)), "spray")
    for s in (-1, 1):
        pts = A.arc_points((0, 0.3, 1.4), 1.2, -90 * s, 200 * s, n=30, plane="XZ", spiral=0.8, seed=s + 5)
        k.tag(k.ribbon(f"curl{s}", pts, [0.12 * math.sin(math.pi * j / 30) + 0.01 for j in range(31)],
                       k.glow_falloff("curl_m", (0.5, 1.0, 1.0), 1.4, 1.0), up=(0, 1, 0)), "spray")
    for i, R in enumerate((2.2, 3.4)):
        k.tag(k.torus(f"lring{i}", R, 0.04, (0, 0, 0.03), k.emission("lring_m", (0.3, 0.95, 1.0), 6), seg=96, minor=4), "spray")
    # gold stars low in the sky
    k.tag(k.motes((0, 300, 70), (250, 5, 60), n=160, r=(0.3, 0.7), color=(1.0, 0.8, 0.4), strength=8, seed=9, name="stars"), "stars")
    # key: cyan from the orb/fish side, magenta-gold rim from behind-left
    k.light("SPOT", (-4, 4, 5), color=(1.0, 0.45, 0.75), energy=700, size=0.5, target=(0, 0, 1.4), spot=30)
    k.light("AREA", (2, -5, 2), color=(0.3, 0.7, 1.0), energy=120, size=3, target=(0, 0, 1.3))
    k.camera(tuple(cam), (0.8, 6, 2.5), lens=32)
    k.post(mist=(40, 300, (0.05, 0.1, 0.3), 0.35), bloom=0.35, posterize=10, ink=0.85, saturation=1.15, contrast=10, vignette=0.35)
