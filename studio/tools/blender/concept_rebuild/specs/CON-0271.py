"""CON-0271 tactical vyuha pre-vis board as an ink-on-low-poly diorama: a high isometric view over a Kurukshetra
war-camp ravine. Flagstone floor, rocky cliff blocks, a ring of standing stones where the commanders meet, a teal-lit
chasm cutting across, amber braziers, crimson banners, olive-amber scrub trees and a chariot piece on the board.
Every surface is hand-inked paper tone (hatching shader), lit only by braziers and the teal abyss."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Vyuha Board: Ink Diorama of the Ravine Camp"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Flagstone dungeon / camp floor on simple low-poly blocks", src="description / camera", tags=["floor"], min=0.12),
    dict(item="Rocky low-poly cliff blocks", src="camera", tags=["cliffs"], min=0.08),
    dict(item="Ring of standing stones", src="camera", tags=["stones"], min=0.015),
    dict(item="Warm amber brazier flames", src="lighting / vfx", tags=["braziers"], min=0.002),
    dict(item="Teal glowing chasm mist", src="lighting / palette", tags=["chasm"], min=0.02),
    dict(item="High-angle isometric telephoto game camera", src="camera / style", cam=dict(pitch_max=-25, lens_min=50)),
    dict(item="Crisp hand-inked outlines and painted hatch shadows on low-poly forms", src="style / lighting", visual=True),
    dict(item="Parchment tan, slate grey, moss olive, black ink, amber torch, teal mist, crimson banners", src="palette", visual=True),
]
VISUAL = {6: "pass: every block carries hatch/cross-hatch shading with a black ink outline, low-poly faceted cliffs and cones, flat paper tones; the hatch pattern is screen-space so it does not follow the forms like a projected drawing",
          7: "partial: parchment-tan flagstones, slate cliffs, moss-olive cones, amber brazier pools, teal chasm and crimson banners all read; outside the board the frame is black rather than teal abyssal mist, and the flame flipbooks are plain emissive cones"}


def build(k):
    import bpy
    import _agent4 as a4
    rnd = random.Random(271)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.02, 0.07, 0.07), horizon=(0.06, 0.22, 0.21), ground=(0.02, 0.05, 0.05), strength=0.8)
    L = (-0.5, -0.35, 0.8)
    floor_m = a4.ink_hatch_mat("ink_floor", L, tone=0.05, scale=60, paper=(0.62, 0.52, 0.36), ink=(0.03, 0.025, 0.02))
    floor2 = a4.ink_hatch_mat("ink_floor2", L, tone=0.12, scale=60, paper=(0.55, 0.46, 0.32), ink=(0.03, 0.025, 0.02))
    slate = a4.ink_hatch_mat("ink_slate", L, tone=0.22, scale=50, paper=(0.33, 0.34, 0.36), ink=(0.02, 0.02, 0.025))
    moss = a4.ink_hatch_mat("ink_moss", L, tone=0.1, scale=50, paper=(0.36, 0.38, 0.18), ink=(0.02, 0.025, 0.01))
    stone = a4.ink_hatch_mat("ink_stone", L, tone=0.0, scale=55, paper=(0.6, 0.58, 0.52), ink=(0.02, 0.02, 0.02))
    # flagstone floor: tiles of slightly varied height on the board (chasm gap along x = 3..6)
    for i in range(-6, 7):
        for j in range(-6, 7):
            x, y = i * 1.6, j * 1.6
            if 3.0 < x < 6.6:
                continue
            k.tag(k.box(f"tile{i}_{j}", (1.5, 1.5, 0.6 + rnd.uniform(0, 0.12)), (x, y, -0.3),
                        floor_m if (i + j) % 3 else floor2), "floor")
    # teal chasm: dark pit with glowing mist rising from it
    k.box("chasm_pit", (3.6, 22, 0.2), (4.8, 0, -6), k.mat("pit", (0.0, 0.02, 0.02)))
    k.tag(k.box("chasm_glow", (3.4, 22, 0.1), (4.8, 0, -3.5), k.emission("teal", (0.05, 0.75, 0.7), 2.5)), "chasm")
    for i in range(4):
        k.tag(k.plane(f"chasm_mist{i}", 3.6, 22, (4.8, 0, -2.5 + i * 0.6),
                      k.glow_falloff(f"mist{i}_m", (0.1, 0.8, 0.75), 0.6, 1.5)), "chasm")
    for sx in (-1, 1):
        k.tag(k.box(f"chasm_wall{sx}", (0.3, 22, 6), (4.8 + sx * 1.8, 0, -3.3), slate), "cliffs")
    # rocky cliff blocks around the board edge (low-poly, faceted)
    for n in range(16):
        a = 2 * math.pi * n / 16
        R = rnd.uniform(12, 13.5)
        front = math.cos(a - math.radians(225)) > 0.3     # the cliffs between the camera and the board stay low
        h = rnd.uniform(0.8, 1.8) if front else rnd.uniform(3.0, 6.0)
        c = k.cyl(f"cliff{n}", rnd.uniform(1.8, 2.8), h, (math.cos(a) * R, math.sin(a) * R, -0.6), slate, seg=6,
                  r2=rnd.uniform(1.0, 2.2), smooth=False)
        c.rotation_euler = (0, 0, rnd.uniform(0, 1))
        k.tag(c, "cliffs")
    # standing-stone circle where the commanders meet
    for n in range(10):
        a = 2 * math.pi * n / 10
        s = k.box(f"stone{n}", (0.7, 0.45, rnd.uniform(1.6, 2.4)), (-3 + math.cos(a) * 3.2, 1 + math.sin(a) * 3.2, 0.9), stone)
        s.rotation_euler = (rnd.uniform(-0.08, 0.08), 0, a)
        k.tag(s, "stones")
    k.tag(k.cyl("altar", 0.9, 0.5, (-3, 1, 0), stone, seg=8), "stones")
    # braziers with amber flames and warm pools of light
    fl = k.emission("flame", (1.0, 0.5, 0.1), 12)
    for n, (x, y) in enumerate(((-3, 4.8), (-6.8, 1), (0.8, 1), (-3, -2.8), (8.5, 5), (8.5, -5))):
        k.cyl(f"bowl{n}", 0.35, 0.9, (x, y, 0.0), slate, seg=8, r2=0.5)
        k.tag(k.cyl(f"flame{n}", 0.32, 0.8, (x, y, 0.9), fl, seg=8, r2=0.02), "braziers")
        k.disc(f"pool{n}", 3.0, (x, y, 0.12), k.glow_falloff(f"pool{n}_m", (1.0, 0.55, 0.15), 0.45, 2.5))
    k.tag(k.motes((-1, 1, 2.5), (8, 6, 1.8), n=90, r=(0.03, 0.06), color=(1.0, 0.55, 0.15), strength=10, seed=4,
                  name="embers"), "embers")
    # crimson banners on poles
    red = a4.ink_hatch_mat("ink_red", L, tone=0.05, scale=50, paper=(0.6, 0.06, 0.05), ink=(0.05, 0.0, 0.0))
    for n, (x, y) in enumerate(((-6.5, 5.5), (0.5, 5.5), (9.5, 7.5), (9.5, -7.5))):
        k.cyl(f"pole{n}", 0.06, 4.2, (x, y, 0), slate, seg=6)
        k.tag(k.plane(f"banner{n}", 1.3, 2.4, (x + 0.45, y - 0.45, 2.7), red, rot=(90, 0, -45)), "banners")
    # olive-amber scrub trees (low-poly cones)
    for n in range(10):
        a = rnd.uniform(0, 2 * math.pi)
        R = rnd.uniform(8.5, 10.5)
        x, y = math.cos(a) * R, math.sin(a) * R
        k.tag(k.cyl(f"tree{n}", rnd.uniform(0.8, 1.3), rnd.uniform(2.4, 3.6), (x, y, 0.5), moss, seg=6, r2=0.05, smooth=False),
              "trees")
    # a chariot piece on the board (the vyuha token)
    ch = k.kit("krk_rank_chariot", (8.4, 0.5, 0.0), 30, scale=0.8, m=stone)
    k.tag(ch, "chariot")
    k.camera((-38, -38, 40), (1.5, 0.5, 0), lens=70)
    k.post(mist=(55, 40, (0.08, 0.3, 0.3), 0.25), ink=0.9, posterize=10, vignette=0.35, contrast=8, saturation=1.05)
