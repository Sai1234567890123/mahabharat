"""CON-0275 Jarasandha's Girivraja citadel as a set-extension establishing plate: an extreme wide drone view of a green
mountain ridge whose summit crags have been carved into a massive slate-grey stone fortress: stacked towers, curtain walls,
arched gates and a rock-cut stair climbing the cliff, tiny crimson flags. Cool overcast light, layered low fog banks drifting
across the slopes. Photoreal."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Girivraja: the Carved Cliff Citadel"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Massive carved stone fortress crowning the ridge", src="description", tags=["fortress"], min=0.04),
    dict(item="Green mountain ridge and cliffs it grows from", src="description / palette", tags=["ridge"], min=0.15),
    dict(item="Carved arches and a cliff staircase", src="lighting", tags=["stairs"], min=0.003),
    dict(item="Tiny crimson flag accents", src="palette", tags=["flags"], min=0.0004),
    dict(item="Multi-layer low mountain fog cards", src="style / atmosphere", tags=["mist"], min=0.08),
    dict(item="Distant aerial drone establishing view", src="camera", cam=dict(z_min=30, lens_max=50)),
    dict(item="Cool overcast misty daylight, CG stone matched to terrain, misty rim highlights", src="lighting", visual=True),
    dict(item="Slate-grey stone, misty white, muted sage-green, tiny crimson flags", src="palette", visual=True),
]
VISUAL = {6: "partial: soft overcast grey daylight with no hard shadows, low fog banks drifting across the slopes and the citadel's foot; the crag is a low-poly faceted cone and the stone is flat CG grey with no strata, so it does not yet read as a photoreal set extension matched to terrain, and fog cards show preview grain",
          7: "partial: slate-grey stone, misty white sky and fog, sage-green slopes and tiny crimson flags all present; green is limited to the side hills and the frame is a little too monochrome grey overall"}


def build(k):
    import bpy
    import _agent4 as a4
    rnd = random.Random(275)
    k.render_setup(samples=20, style="photoreal", exposure=0.3)
    k.world_sky(zenith=(0.28, 0.32, 0.38), horizon=(0.62, 0.66, 0.7), ground=(0.2, 0.22, 0.2), strength=1.3)
    k.sun(azimuth=-60, elevation=35, color=(0.85, 0.9, 1.0), strength=1.2, angle=10)
    sage = k.mat_noise("sage_slope", (0.1, 0.16, 0.07), (0.2, 0.27, 0.13), scale=3, rough=0.9, bump=0.5)
    rockm = k.mat_noise("cliff", (0.1, 0.105, 0.11), (0.2, 0.2, 0.2), scale=4, rough=0.85, bump=0.7)
    stone = k.mat_noise("fort_stone", (0.16, 0.165, 0.17), (0.28, 0.28, 0.28), scale=6, rough=0.8, bump=0.3)
    k.ground(c1=(0.06, 0.08, 0.05), c2=(0.12, 0.15, 0.09), scale=0.05, rough=0.95)
    # the ridge: a broad green massif with a sheer grey crag at its crown
    k.tag(k.mountains((0, 260, 0), 520, 120, depth=30, m=sage, seed=5, name="ridge", peaks=9), "ridge")
    k.tag(k.mountains((60, 520, 0), 900, 190, depth=60, m=k.mat("far_range", (0.3, 0.34, 0.38), 0.9), seed=8, name="far", peaks=8),
          "ridge")
    crag = k.cyl("crag", 110, 148, (0, 200, 0), rockm, seg=7, r2=52, smooth=False, rot=(0, 0, 13))     # no displace: its subdivision shrinks the crag
    k.tag(crag, "ridge")
    for i, sx in enumerate((-1, 1)):           # green shoulders running up the crag
        sh = k.cyl(f"shoulder{i}", 80, 105, (sx * 85, 215, 0), sage, seg=7, r2=8, smooth=False, rot=(0, sx * -14, 0))
        k.tag(sh, "ridge")
    TOP = 150.0
    # fortress on the crown: stepped towers, curtain walls, a keep
    P = []
    for i, (x, y, r, h) in enumerate(((-30, 195, 7, 30), (30, 190, 7, 34), (-12, 182, 6, 24), (14, 180, 6, 26),
                                     (0, 210, 10, 52), (-42, 215, 6, 22), (44, 212, 6, 24))):
        P.append(k.cyl(f"tower{i}", r, h, (x, y, TOP - 4), stone, seg=10, r2=r * 0.9, smooth=False))
        P.append(k.cyl(f"tcap{i}", r * 1.15, 2.5, (x, y, TOP - 4 + h), stone, seg=10, smooth=False))
        P.append(k.sphere(f"troof{i}", r * 0.85, (x, y, TOP - 4 + h + 2.5), stone, seg=12, scale=(1, 1, 0.75)))   # chhatri dome
        P.append(k.cyl(f"tfin{i}", r * 0.12, r * 1.1, (x, y, TOP - 4 + h + 2.5 + r * 0.6), stone, seg=6, r2=0.05))
    P += [k.box("wall_f", (64, 6, 16), (0, 184, TOP + 4), stone), k.box("wall_l", (6, 36, 14), (-38, 200, TOP + 3), stone),
          k.box("wall_r", (6, 36, 14), (40, 198, TOP + 3), stone), k.box("keep", (36, 26, 30), (0, 206, TOP + 10), stone)]
    for i in range(16):                      # crenellations
        P.append(k.box(f"cren{i}", (2.2, 6.4, 2.4), (-30 + i * 4, 184, TOP + 13), stone))
    # lower terrace halfway down the cliff, carved into the rock
    P.append(k.box("terrace", (50, 14, 12), (-6, 126, 86), stone))
    P.append(k.cyl("bastion", 9, 28, (22, 128, 74), stone, seg=10, smooth=False))
    for o in P:
        k.tag(o, "fortress")
    # carved arches on the main wall and terrace, and a zigzag stair down the cliff face
    dark = k.mat("gate_dark", (0.02, 0.022, 0.025), 0.9)
    A = []
    for i in range(5):
        x = -20 + i * 10
        A.append(k.arch((x - 3, 180.6, TOP - 2), (x + 3, 180.6, TOP - 2), 4.0, 1.4, stone, name=f"garch{i}", pointed=0.4))
        A.append(k.box(f"gdoor{i}", (5.0, 1.0, 6.5), (x, 180.8, TOP + 0.6), dark))
    for i in range(4):
        x = -24 + i * 12
        A.append(k.box(f"tdoor{i}", (4.0, 1.0, 6.0), (x, 118.6, 86), dark))
    pts, ws = [], []
    for i in range(9):
        zz = 80 - i * 9.0
        pts.append(((-1) ** i * 14 + 4, 200 - (110 - 58 * zz / 148) * 0.95 - 2, zz))
        ws.append(3.2)
    for i in range(len(pts) - 1):
        a, b = Vector(pts[i]), Vector(pts[i + 1])
        A.append(k.ribbon(f"stair{i}", [a, b], [2.2, 2.2], k.mat("stair_stone", (0.26, 0.25, 0.23), 0.85), up=(0, 1, 0.4)))
    for o in A:
        k.tag(o, "stairs")
    # tiny crimson flags on the tower tops
    crimson = k.mat("flag_red", (0.6, 0.02, 0.02), 0.7)
    for i, (x, y, h) in enumerate(((-30, 195, 30), (30, 190, 34), (0, 210, 52), (-42, 215, 22), (44, 212, 24))):
        z = TOP - 4 + h + 2.5 + 7
        k.cyl(f"fpole{i}", 0.25, 8, (x, y, z - 6), stone, seg=6)
        k.tag(k.box(f"flag{i}", (7.0, 0.3, 3.5), (x + 3.5, y, z + 0.6), crimson), "flags")
    # scrub trees dotting the green slopes
    for i in range(60):
        x, y = rnd.uniform(-220, 220), rnd.uniform(170, 300)
        if abs(x) < 80 and y < 240:
            continue
        k.sphere(f"scrub{i}", rnd.uniform(4, 8), (x, y, rnd.uniform(5, 40)), k.mat("scrub", (0.04, 0.07, 0.035), 0.9), seg=8,
                 scale=(1, 1, 0.6))
    # layered fog cards drifting across the slopes and around the citadel's foot
    for i in range(5):
        y = 120 + i * 30
        z = 30 + i * 9 + rnd.uniform(-6, 6)
        f = k.disc(f"fog{i}", 140 + i * 15, (rnd.uniform(-60, 60), y, z),
                   a4.soft_glow(f"fog{i}_m", (0.82, 0.85, 0.88), 0.4, 1.3, noise=0.0), rot=(90, 0, rnd.uniform(-6, 6)))
        f.scale = (1.8, 0.28, 1)
        f.visible_shadow = False
        k.tag(f, "mist")
    k.camera((-90, -260, 85), (0, 200, 120), lens=40)
    k.post(mist=(150, 700, (0.62, 0.66, 0.7), 0.4), bloom=0.2, vignette=0.25, contrast=8, saturation=0.9)
