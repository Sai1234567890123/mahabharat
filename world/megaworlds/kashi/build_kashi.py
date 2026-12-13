#!/usr/bin/env python3
"""KSH: Kashi and its swayamvara hall (S1E03 "Three princesses, three sons").

Usage: mw_bpy.sh build_kashi.py -- <out_dir> [--no-render] [--samples N]

Kilometre-scale procedural world: the city of Kashi on the high western (concave) bank of a Ganga
crescent. Brick-and-lime-plaster houses with timber balconies and thatched barrel / hip roofs, an
earthen rampart with brick revetment and timber palisade, the king's palace, the open-sided
timber-and-cloth swayamvara enclosure (tiered seating for kings, indigo/gold/marigold canopies,
parasol thrones, banners, torana entrance), the royal road to the west gate with Bhishma's single
chariot (palmyra banner), brick ghats, moored boats, the far sandy bank with kans grass, fields,
villages and painted low ridges beyond. No stone temples, no figures.

Conventions: metres, Z up, Y north, kit fronts face -Y. River on the east (+X). Seed 1103.
Writes the .blend to /mnt/project-files/megaworlds/kashi/kashi.blend, world_index.json and
renders/KSH_wide.jpg, renders/KSH_hero.jpg into <out_dir>.
"""
import json
import math
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "world", "cities"))
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
import worldlib as wl  # noqa: E402

# ---------------------------------------------------------------- args
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OUT = argv[0] if argv and not argv[0].startswith("--") else HERE
NO_RENDER = "--no-render" in argv
SAMPLES = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 16
BLEND_DIR = "/mnt/project-files/megaworlds/kashi"
SEED = 1103

# ---------------------------------------------------------------- extra material slots (runtime only)
EXTRA = {
    "MAT_SandBank": ((0.66, 0.56, 0.40), 0.95, 0.0, 0.12, 0.2),
    "MAT_Brick": ((0.44, 0.16, 0.08), 0.9, 0.0, 0.2, 0.35),
    "MAT_Thatch": ((0.46, 0.35, 0.17), 0.95, 0.0, 0.25, 0.5),
    "MAT_Plaster": ((0.80, 0.74, 0.62), 0.85, 0.0, 0.1, 0.1),
    "MAT_Indigo": ((0.026, 0.042, 0.195), 0.6, 0.0, 0.1, 0.02),
    "MAT_Marigold": ((0.89, 0.40, 0.0), 0.7, 0.0, 0.12, 0.05),
}
for n, v in EXTRA.items():
    if n not in wl.SLOTS:
        wl.SLOTS.append(n)
    wl.LOOK[n] = v
wl.LOOK["MAT_Sandstone"] = ((0.58, 0.27, 0.10), 0.85, 0.0, 0.18, 0.25)  # palette #C98F5B
(MARBLE, SAND, GOLD, MALA, SAFF, RED, WOOD, BRONZE, WATER, FOLIAGE, BARK, MOSS, GROUND, GRASS, BLUE) = range(15)
SANDB, BRICK, THATCH, PLASTER, INDIGO, MARI = (wl.SLOTS.index(n) for n in EXTRA)

# ---------------------------------------------------------------- geography
RW = 280.0          # river half width
BANK = 45.0         # horizontal run of the high bank
TOP = 18.0          # city plateau above water
TSIZE, TRES = 5000.0, 320
HALL = (0.0, 150.0)       # (y, u) u = distance inland from the west water edge
PALACE = (265.0, 175.0)
GATE_U = 1100.0
CITY_Y = 1500.0


def xc(y):
    return 250.0 - 300.0 * (1.0 - (y / 2200.0) ** 2)


def xe(y):
    return xc(y) - RW


def dxe(y):
    return 600.0 * y / 2200.0 ** 2


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def ground_z(x, y):
    u = xe(y) - x
    if u >= 0:
        if u <= BANK:
            z = -1.0 + (TOP + 1.0) * u / BANK
        else:
            n = 0.6 * math.sin(x * 0.004 + 1.0) * math.cos(y * 0.005) + 0.35 * math.sin(x * 0.011 + y * 0.007)
            z = TOP + n * smooth((u - BANK) / 80.0) - 3.0 * smooth((u - 1500.0) / 900.0)
    else:
        v = x - xc(y)
        if v < RW:
            d = abs(v) / RW
            z = -1.0 - 6.0 * (1 - d * d)
        else:
            s = v - RW
            z = -1.0 + 3.5 * smooth(s / 160.0) + 0.0007 * max(0.0, s - 160) \
                + 0.4 * (1 + math.sin(x * 0.009) * math.cos(y * 0.006)) * smooth((s - 200) / 300)
    e = max(abs(x), abs(y))
    if e > 2000 and z > 2.0:
        z += (2.0 - z) * smooth((e - 2000) / 500)
    return z


def at_u(y, u):
    """World xy at distance u inland from the west water edge."""
    return xe(y) - u, y


def river_yaw(y):
    """Yaw (deg) that turns a kit's -Y front to face the river at latitude y."""
    nx, ny = 1.0, -dxe(y)
    L = math.hypot(nx, ny)
    return math.degrees(math.atan2(nx / L, -ny / L))


# ---------------------------------------------------------------- kit helpers
def boxm(k, mat, m):
    k._paint(bmesh.ops.create_cube(k.bm, size=1, matrix=mat)["verts"], m)


def barrel(k, c, length, r, m, axis="X", squash=0.75, seg=14):
    rot = Matrix.Rotation(math.pi / 2, 4, "Y" if axis == "X" else "X")
    k.cyl(c, r, r, length, m, seg, Matrix.Diagonal((1, 1, squash, 1)) @ rot)


def pyramid(k, c, side, h, m):
    k.cyl((c[0], c[1], c[2] + h / 2), side / math.sqrt(2), 0.15, h, m, 4, Matrix.Rotation(math.pi / 4, 4, "Z"))


def chhatri(k, x, y, z, s=3.0, h=3.0, roof=THATCH):
    for dx in (-1, 1):
        for dy in (-1, 1):
            k.box((x + dx * s / 2, y + dy * s / 2, z + h / 2), (0.25, 0.25, h), WOOD)
    k.box((x, y, z + h + 0.1), (s + 0.8, s + 0.8, 0.2), WOOD)
    pyramid(k, (x, y, z + h + 0.2), s + 1.2, s * 0.7, roof)


def canopy(k, x0, x1, y0, y1, z, nx, ny, sag, mats):
    """Sagging cloth bays: each bay four triangles meeting at a lowered centre."""
    bm = k.bm
    dx, dy = (x1 - x0) / nx, (y1 - y0) / ny
    for i in range(nx):
        for j in range(ny):
            a = (x0 + i * dx, y0 + j * dy)
            corners = [bm.verts.new((a[0] + ox * dx, a[1] + oy * dy, z)) for ox, oy in ((0, 0), (1, 0), (1, 1), (0, 1))]
            c = bm.verts.new((a[0] + dx / 2, a[1] + dy / 2, z - sag))
            m = mats[(i + j) % len(mats)]
            for q in range(4):
                bm.faces.new((corners[q], corners[(q + 1) % 4], c)).material_index = m


# ---------------------------------------------------------------- kit pieces
def k_house_a(k):
    """Two-storey brick-and-plaster house, timber balcony, thatched barrel roof."""
    w, d = 8.0, 7.0
    k.box((0, 0, 0.4), (w + 0.8, d + 0.8, 1.4), BRICK)
    k.box((0, 0, 1.1 + 1.6), (w, d, 3.2), PLASTER)
    k.box((0, 0, 1.1 + 0.4), (w + 0.05, d + 0.05, 0.8), BRICK)
    k.box((0, 0, 4.35), (w + 0.4, d + 0.4, 0.25), WOOD)
    k.box((0, 0, 4.4 + 1.4), (w - 0.6, d - 0.6, 2.8), PLASTER)
    k.box((0, -d / 2 - 0.6, 4.5), (w * 0.8, 1.3, 0.15), WOOD)
    k.box((0, -d / 2 - 1.2, 5.0), (w * 0.8, 0.08, 0.9), WOOD)
    for x in (-w * 0.4, 0, w * 0.4):
        k.box((x, -d / 2 - 1.2, 5.7), (0.15, 0.15, 2.4), WOOD)
    k.box((0, -d / 2 - 0.03, 2.2), (1.3, 0.12, 2.2), WOOD)
    for x in (-2.6, 2.6):
        k.box((x, -d / 2 - 0.03, 2.8), (0.9, 0.12, 1.0), WOOD)
    for x in (-2.2, 2.2):
        k.box((x, -(d - 0.6) / 2 - 0.03, 5.9), (0.9, 0.12, 1.2), WOOD)
    barrel(k, (0, 0, 7.2), w + 0.6, (d - 0.2) / 2, THATCH, "X", 0.7)
    for x in (-(w / 2 + 0.3), w / 2 + 0.3):
        k.cyl((x, 0, 7.2 + 2.4 + 0.3), 0.12, 0.04, 0.8, WOOD, 6)


def k_house_b(k):
    """One-storey courtyard house with brick dado and thatched hip roof."""
    w = 9.0
    k.box((0, 0, 0.3), (w + 0.6, w + 0.6, 1.0), BRICK)
    k.box((0, 0, 0.8 + 1.5), (w, w, 3.0), PLASTER)
    k.box((0, 0, 0.8 + 0.5), (w + 0.05, w + 0.05, 1.0), BRICK)
    k.box((0, -w / 2 - 0.03, 1.9), (1.4, 0.12, 2.1), WOOD)
    k.box((0, -w / 2 - 0.9, 3.6), (w * 0.6, 1.8, 0.12), THATCH)
    for x in (-w * 0.28, w * 0.28):
        k.box((x, -w / 2 - 1.7, 1.9), (0.15, 0.15, 3.4), WOOD)
    pyramid(k, (0, 0, 3.8), w + 1.4, 3.4, THATCH)


def k_house_c(k):
    """Three-storey riverside mansion: galleries, painted barrel roof, gold finials, roof chhatri."""
    w, d = 11.0, 9.0
    k.box((0, 0, 0.6), (w + 1.2, d + 1.2, 2.2), BRICK)
    k.box((0, 0, 1.7 + 1.8), (w, d, 3.6), PLASTER)
    k.box((0, 0, 5.3 + 1.6), (w - 0.6, d - 0.6, 3.2), PLASTER)
    k.box((0, 0, 8.5 + 1.4), (w - 1.4, d - 1.4, 2.8), PLASTER)
    for z, ww in ((5.4, w), (8.6, w - 0.6)):
        k.box((0, 0, z), (ww + 0.5, d + 0.5, 0.25), WOOD)
    k.box((0, -d / 2 - 0.8, 5.5), (w, 1.6, 0.15), WOOD)
    k.box((0, -d / 2 - 1.55, 6.0), (w, 0.08, 0.9), RED)
    for x in (-w / 2 + 0.2, -w / 6, w / 6, w / 2 - 0.2):
        k.box((x, -d / 2 - 1.55, 6.9), (0.18, 0.18, 2.8), WOOD)
    k.box((0, -d / 2 - 0.8, 8.4), (w + 0.4, 1.9, 0.15), THATCH)
    for x in (-3.6, -1.2, 1.2, 3.6):
        k.box((x, -d / 2 - 0.03, 3.4), (0.9, 0.12, 1.3), WOOD)
        k.box((x, -(d - 1.4) / 2 - 0.03, 10.0), (0.8, 0.12, 1.1), WOOD)
    k.box((0, -d / 2 - 0.03, 2.8), (1.6, 0.12, 2.4), WOOD)
    barrel(k, (0, 0, 11.3), w - 0.6, (d - 1.2) / 2, RED, "X", 0.75)
    for x in (-3.5, 0.0, 3.5):
        k.kalash(x, 0, 11.3 + 0.75 * (d - 1.2) / 2 - 0.1, 0.45, GOLD)
    chhatri(k, -w / 2 + 1.6, d / 2 - 1.6, 11.3, 1.8, 2.0, RED)


def k_hut(k):
    k.cyl((0, 0, 1.1), 2.6, 2.5, 2.2, PLASTER, 12)
    k.box((0, -2.55, 0.9), (0.9, 0.2, 1.7), WOOD)
    k.cyl((0, 0, 2.2 + 1.3), 3.4, 0.08, 2.6, THATCH, 12)


def k_tree_sal(k):
    wl.tree(k, 0, 0, 0, 21, random.Random(11), spread=0.55)


def k_tree_banyan(k):
    wl.tree(k, 0, 0, 0, 15, random.Random(12), spread=1.5, banyan=True)


def k_tree_mango(k):
    wl.tree(k, 0, 0, 0, 11, random.Random(13), spread=1.05)


def k_palmyra(k):
    k.limb((0, 0, -0.5), (0.3, 0.1, 16), 0.36, 0.24, BARK, 8)
    rng = random.Random(14)
    for i in range(9):
        a = 2 * math.pi * i / 9
        k.blob((0.3 + 1.5 * math.cos(a), 0.1 + 1.5 * math.sin(a), 16.2 + rng.uniform(-0.3, 0.4)), 1.6, FOLIAGE, 1, 0.3, 0.35, rng)
    k.blob((0.3, 0.1, 16.8), 1.1, FOLIAGE, 1, 0.2, 0.6, rng)


def k_reeds(k):
    rng = random.Random(15)
    for i in range(7):
        a = rng.uniform(0, 6.28)
        r = rng.uniform(0, 0.8)
        b = (r * math.cos(a), r * math.sin(a), 0)
        t = (b[0] * 1.8 + rng.uniform(-0.3, 0.3), b[1] * 1.8 + rng.uniform(-0.3, 0.3), rng.uniform(1.8, 2.8))
        k.limb(b, t, 0.18, 0.02, MOSS if i % 3 else MARBLE, 4)


def k_ghat(k):
    """30 m wide brick ghat from the water (local y=-45, z=-1) to the plateau (y=0, z=18), facing -Y."""
    n, L, w = 38, BANK / 38, 30.0
    for i in range(n):
        top = -1.0 + (TOP + 1.0) * (i + 1) / n
        yc = -BANK + (i + 0.5) * L
        k.box((0, yc, (top - 3.0) / 2), (w, L + 0.02, top + 3.0), BRICK if i % 6 else PLASTER)
        if i % 3 == 0:
            for sx in (-1, 1):
                k.box((sx * (w / 2 + 0.6), yc, (top + 0.9 - 3.0) / 2), (1.2, L * 3.05, top + 3.9), PLASTER)
    k.box((0, 4.0, TOP - 1.0), (w + 2.4, 8.0, 2.4), BRICK)
    for sx in (-1, 1):
        chhatri(k, sx * 10.5, 3.5, TOP + 0.2, 3.0, 3.0, THATCH)
    k.box((0, -BANK - 1.6, -0.25), (9.0, 3.0, 0.4), WOOD)
    for x in (-2.5, 2.5):
        k.limb((x, -BANK - 1.6, -0.1), (x, -BANK - 1.6, 2.6), 0.05, 0.04, WOOD, 6)
        k.cyl((x, -BANK - 1.6, 2.8), 1.5, 0.06, 0.5, THATCH, 10)


def k_rampart(k):
    """40 m of earthen rampart, brick revetment both faces, timber palisade on the crest."""
    k.box((0, 0, 1.5), (40.2, 24, 3.4), GROUND)
    k.box((0, 0, 4.5), (40.2, 15, 3.0), GROUND)
    k.box((0, 0, 7.0), (40.2, 8.5, 2.2), GROUND)
    for s in (-1, 1):
        boxm(k, Matrix.Translation((0, s * 9.6, 4.0)) @ Matrix.Rotation(s * 0.5, 4, "X") @ Matrix.Diagonal((40.2, 0.9, 9.6, 1)), BRICK)
    k.box((0, 1.6, 9.9), (40.2, 0.35, 3.6), WOOD)
    for i in range(40):
        k.cyl((-19.5 + i, 1.6, 11.9), 0.28, 0.02, 0.9, WOOD, 4)
    k.box((0, -1.2, 8.2), (40.2, 2.6, 0.2), WOOD)


def k_tower(k):
    k.box((0, 0, 6.0), (13, 13, 14), BRICK)
    k.box((0, 0, 13.2), (14, 14, 0.4), WOOD)
    k.box((0, 0, 15.2), (10, 10, 3.8), WOOD)
    for x in (-3, 0, 3):
        k.box((x, -5.05, 15.4), (1.2, 0.12, 1.2), PLASTER)
    pyramid(k, (0, 0, 17.1), 12, 4.5, THATCH)


def k_gate(k):
    """West gate: twin brick towers, timber gatehouse with barrel roof; passage along local Y."""
    for sx in (-1, 1):
        k.box((sx * 13, 0, 6.5), (12, 22, 15), BRICK)
        pyramid(k, (sx * 13, 0, 14.0), 13, 4.5, THATCH)
    k.box((0, 0, 13.0), (16, 14, 4.0), WOOD)
    k.box((0, 0, 11.0), (14.4, 14.4, 0.6), RED)
    barrel(k, (0, 0, 15.0), 18, 7.2, THATCH, "X", 0.7)
    for x in (-5, 0, 5):
        k.kalash(x, 0, 15.0 + 7.2 * 0.7 - 0.2, 0.6, GOLD)
    for sx in (-1, 1):
        k.box((sx * 3.7, -11.2, 5.0), (0.4, 0.6, 10.0), WOOD)


def k_boat_ferry(k):
    k.box((0, 0, 0.35), (1.8, 7.0, 0.7), WOOD)
    for s in (-1, 1):
        k.limb((0, s * 3.4, 0.35), (0, s * 5.2, 1.0), 0.9, 0.12, WOOD, 4)
    k.box((0, 0, 0.72), (1.5, 6.6, 0.05), BARK)
    k.limb((0.5, 2.0, 0.6), (0.6, 5.6, 2.2), 0.05, 0.04, WOOD, 5)


def k_boat_canopy(k):
    k_boat_ferry(k)
    barrel(k, (0, -0.6, 0.75), 3.2, 0.95, THATCH, "Y", 1.0, 10)


def k_chariot(k, banner=MARBLE, emblem=False):
    """Two-wheeled chariot, front -Y (horses not modelled)."""
    rx = Matrix.Rotation(math.pi / 2, 4, "Y")
    for sx in (-1, 1):
        k.cyl((sx * 0.95, 0.3, 0.75), 0.75, 0.75, 0.08, WOOD, 20, rx)
        k.cyl((sx * 0.95, 0.3, 0.75), 0.62, 0.62, 0.1, BARK, 20, rx)
        k.cyl((sx * 0.95, 0.3, 0.75), 0.13, 0.13, 0.3, GOLD, 10, rx)
    k.limb((-1.1, 0.3, 0.75), (1.1, 0.3, 0.75), 0.06, 0.06, WOOD, 6)
    k.box((0, 0.3, 1.05), (1.5, 1.3, 0.12), WOOD)
    for sx in (-1, 1):
        k.box((sx * 0.72, 0.3, 1.5), (0.06, 1.3, 0.8), GOLD)
    k.box((0, -0.32, 1.6), (1.5, 0.06, 1.0), GOLD)
    k.limb((0, -0.35, 1.0), (0, -3.6, 1.25), 0.07, 0.06, WOOD, 6)
    k.box((0, -3.5, 1.3), (2.2, 0.12, 0.12), WOOD)
    k.limb((0.0, 0.85, 1.1), (0.0, 0.85, 6.2), 0.05, 0.04, WOOD, 6)
    k.box((0, 1.35, 5.6), (0.04, 1.0, 0.7), banner)
    if emblem:  # palmyra (tala) emblem: gold fan of fronds on the banner pole
        for i in range(7):
            a = math.radians(-60 + i * 20)
            k.limb((0, 0.85, 6.2), (0, 0.85 + 0.7 * math.sin(a), 6.2 + 0.7 * math.cos(a)), 0.06, 0.02, GOLD, 4)


def k_royal_seat(k, m):
    k.box((0, 0, 0.3), (1.4, 1.2, 0.6), WOOD)
    k.box((0, 0, 0.62), (1.2, 1.0, 0.08), m if m != MARBLE else INDIGO)
    k.box((0, 0.55, 1.1), (1.3, 0.12, 1.0), GOLD)
    k.limb((0, 0.75, 0), (0, 0.75, 3.3), 0.04, 0.035, GOLD, 6)
    k.cyl((0, 0.4, 3.35), 1.25, 0.05, 0.55, m, 14)


def k_banner(k, m):
    k.limb((0, 0, 0), (0, 0, 12.0), 0.12, 0.08, WOOD, 6)
    k.box((0, 1.4, 10.6), (0.06, 2.8, 1.8), m)
    k.box((0, 2.9, 10.2), (0.05, 0.4, 1.0), GOLD)
    k.cyl((0, 0, 12.2), 0.18, 0.02, 0.5, GOLD, 8)


def k_lamp(k):
    k.lathe([(0.5, 0), (0.3, 0.3), (0.12, 0.5), (0.1, 3.6), (0.2, 3.8), (0.02, 4.0)], (0, 0, 0), BRONZE, 10)
    for z, r in ((1.4, 0.45), (2.2, 0.38), (3.0, 0.3)):
        k.cyl((0, 0, z), r, r * 0.8, 0.08, BRONZE, 10)


def k_hall(k):
    """Swayamvara enclosure, local origin at terrace centre; river side -Y, princesses' entrance +Y."""
    T = 0.7
    k.box((0, 0, -1.3), (184, 144, 4.0), BRICK)
    k.box((0, 0, 0.6), (180, 140, 0.2), SAND)
    k.stairs(0, -70.0, -1.6, 40, 8, 0.29, 0.5, SAND, -1)
    k.box((0, -6, T + 0.03), (64, 88, 0.06), PLASTER)
    k.box((0, -4, T + 0.08), (7, 108, 0.05), MARI)
    k.box((0, -6, T + 0.07), (66, 2.0, 0.05), MARI)
    # tiered seating: two side wings and a back wing split by the aisle
    for t in range(5):
        h = 1.1 * (t + 1)
        for sx in (-1, 1):
            x = sx * (36 + 1.6 + t * 3.2)
            k.box((x, -6, T + h / 2), (3.2, 88, h), WOOD)
            k.box((sx * (36 + t * 3.2) - sx * 0.05, -6, T + h - 0.5), (0.08, 88, 0.9), RED if t % 2 else INDIGO)
            yb = 42 + 1.6 + t * 3.2
            k.box((sx * 31.5, yb, T + h / 2), (45, 3.2, h), WOOD)
            k.box((sx * 31.5, 42 + t * 3.2 - 0.05, T + h - 0.5), (45, 0.08, 0.9), RED if t % 2 else INDIGO)
    # posts and sagging silk canopies over the wings
    ctop = 13.0
    for sx in (-1, 1):
        for y in range(-50, 43, 12):
            for x in (36, 54):
                k.cyl((sx * x, y, T + ctop / 2), 0.32, 0.26, ctop, RED, 10)
        canopy(k, *(sorted((sx * 35, sx * 55))), -51, 41, T + ctop, 2, 9, 1.0, [INDIGO, GOLD, INDIGO, MARI])
        for y in range(-50, 41, 3):
            k.box((sx * 35, y + 1.5, T + ctop - 0.9), (0.05, 2.9, 1.8), MARI if (y // 3) % 2 else RED)
    for x in range(-54, 55, 12):
        for y in (40, 59):
            k.cyl((x, y, T + ctop / 2), 0.32, 0.26, ctop, RED, 10)
    canopy(k, -55, 55, 41, 60, T + ctop, 11, 2, 1.0, [GOLD, INDIGO, MARI, INDIGO])
    for x in range(-54, 55, 3):
        k.box((x + 1.5, 41, T + ctop - 0.9), (2.9, 0.05, 1.8), MARI if (x // 3) % 2 else RED)
    # princesses' dais under a gilded timber pavilion
    k.box((0, 30, T + 0.6), (16, 11, 1.2), SAND)
    k.stairs(0, 24.5, T, 6, 4, 0.3, 0.5, SAND, -1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl((sx * 6, 30 + sy * 4, T + 1.2 + 3.6), 0.38, 0.32, 7.2, RED, 12)
    k.box((0, 30, T + 8.6), (14.5, 10.5, 0.5), GOLD)
    k.dome(0, 30, T + 8.85, 3.6, GOLD, 12)
    k.box((0, 29, T + 1.5), (2.0, 0.8, 0.6), GOLD)
    for x in (-0.6, 0, 0.6):
        k.lathe([(0.32, 0), (0.36, 0.05), (0.32, 0.1), (0.26, 0.05)], (x, 29, T + 1.8), MARBLE, 12)
    # gilded torana: the princesses' entrance at the back
    k.torana(0, 66.0, T, 12, 10.5, WOOD, 3, 1.8)
    for sx in (-1, 1):
        k.box((sx * 6.6, 66.0, T + 9.5), (0.5, 2.2, 0.5), GOLD)
    # vedika railing round the terrace with gaps at the river stair and the gate
    for (a, b) in (((-89, -69), (-20, -69)), ((20, -69), (89, -69)), ((-89, -69), (-89, 69)), ((89, -69), (89, 69)),
                   ((-89, 69), (-9, 69)), ((9, 69), (89, 69))):
        a, b = Vector(a), Vector(b)
        dv = b - a
        rz = math.atan2(dv.y, dv.x)
        c = (a + b) / 2
        k.box((c.x, c.y, T + 1.0), (dv.length, 0.3, 0.2), WOOD, rz)
        k.box((c.x, c.y, T + 0.5), (dv.length, 0.25, 0.15), WOOD, rz)
        n = int(dv.length / 2.0)
        for i in range(n + 1):
            p = a + dv * (i / max(1, n))
            k.box((p.x, p.y, T + 0.6), (0.3, 0.3, 1.2), WOOD)


def k_palace(k):
    """Kashi palace: brick plinths, plastered storeys, timber galleries, painted barrel roofs, gold finials."""
    k.box((0, 0, -1.0), (156, 126, 3.0), BRICK)
    for (a, b) in (((-77, -62), (77, -62)), ((-77, 62), (-8, 62)), ((8, 62), (77, 62)), ((-77, -62), (-77, 62)), ((77, -62), (77, 62))):
        k.wall(a, b, 4.5, 1.6, BRICK, 2.0)
    k.torana(0, 62.5, 0.5, 10, 9, WOOD, 3, 1.8)
    # main block
    k.box((0, 12, 2.5), (72, 42, 4.0), BRICK)
    k.box((0, 12, 4.5 + 3.0), (66, 36, 6.0), PLASTER)
    k.box((0, 12, 10.5 + 2.7), (56, 28, 5.4), PLASTER)
    k.box((0, 12, 15.9 + 2.5), (30, 18, 5.0), PLASTER)
    for z, w, d in ((10.6, 70, 40), (16.0, 60, 32), (20.9, 34, 22)):
        k.box((0, 12, z), (w, d, 0.35), WOOD)
    for z, w, y in ((10.9, 66, -6.0 - 1.4), (16.3, 56, 12 - 14 - 1.4)):
        k.box((0, y, z), (w, 2.8, 0.15), WOOD)
        k.box((0, y - 1.35, z + 0.5), (w, 0.08, 1.0), RED)
        for i in range(int(w / 4) + 1):
            k.box((-w / 2 + i * 4, y - 1.35, z + 1.6), (0.22, 0.22, 3.2), WOOD)
    for i in range(14):
        x = -30 + i * 4.6
        k.box((x, 12 - 18.04, 7.8), (1.4, 0.12, 2.2), WOOD)
        k.box((x, 12 - 14.04, 13.4), (1.2, 0.12, 1.8), WOOD)
    barrel(k, (0, 12, 20.9), 32, 8.8, RED, "X", 0.75)
    for x in (-12, -6, 0, 6, 12):
        k.kalash(x, 12, 20.9 + 8.8 * 0.75 - 0.2, 0.9, GOLD)
    for sx in (-1, 1):
        barrel(k, (sx * 21, 12, 15.9), 12, 6.5, THATCH, "Y", 0.7)
        chhatri(k, sx * 26, -1, 15.9, 3.2, 3.2, RED)
    # side wings and courtyard ranges
    for sx in (-1, 1):
        k.box((sx * 52, 0, 1.5 + 4.5), (24, 90, 9.0), PLASTER)
        k.box((sx * 52, 0, 1.0), (26, 92, 2.0), BRICK)
        k.box((sx * 52, 0, 10.6), (25, 91, 0.3), WOOD)
        barrel(k, (sx * 52, 0, 10.6), 92, 11.5, THATCH, "Y", 0.55)
        for j in range(10):
            k.box((sx * (52 - 12.04), -40 + j * 9, 5.5), (0.12, 1.4, 2.0), WOOD)
    k.box((0, 48, 4.5), (80, 16, 7.0), PLASTER)
    barrel(k, (0, 48, 8.0), 82, 7.4, THATCH, "X", 0.6)
    # riverside pavilion facing the Ganga
    for i in range(5):
        for j in range(3):
            k.cyl((-16 + i * 8, -50 + j * 5, 0.5 + 3.5), 0.35, 0.3, 7.0, RED, 10)
    k.box((0, -45, 0.65), (36, 14, 0.3), SAND)
    k.box((0, -45, 7.7), (36, 14, 0.4), WOOD)
    pyramid(k, (0, -45, 7.9), 38, 6.5, RED)
    k.kalash(0, -45, 14.0, 0.9, GOLD)


def k_hills(k):
    """Painted far ridges: a ring of low hazy hills 7-16 km out (Vindhyan scarps higher to the south)."""
    na, nr = 128, 8
    rows = []
    for j in range(nr + 1):
        r = 7000 + 9000 * j / nr
        row = []
        for i in range(na):
            a = 2 * math.pi * i / na
            x, y = r * math.sin(a), r * math.cos(a)
            south = max(0.0, -math.cos(a))
            ridge = (0.5 + 0.5 * math.sin(a * 7 + 1.3)) * (0.6 + 0.4 * math.sin(a * 17))
            bell = math.sin(math.pi * j / nr)
            row.append(k.bm.verts.new((x, y, 2.0 + bell * (40 + 260 * south * ridge + 60 * ridge))))
        rows.append(row)
    for j in range(nr):
        for i in range(na):
            i2 = (i + 1) % na
            k.bm.faces.new((rows[j][i], rows[j + 1][i], rows[j + 1][i2], rows[j][i2])).material_index = MOSS
    k.open_surface = True


def k_skirt(k):
    """Flat plain beyond the terrain tile, open along the river strip north and south."""
    h, F = TSIZE / 2, 20000.0
    rects = [(-F, -h, -F, F), (h, F, -F, F)]
    for y0, y1 in ((h, F), (-F, -h)):
        yy = h if y0 > 0 else -h
        rects += [(-h, xe(yy), y0, y1), (xe(yy) + 2 * RW, h, y0, y1)]
    for x0, x1, y0, y1 in rects:
        k.plane(((x0 + x1) / 2, (y0 + y1) / 2, 2.0), x1 - x0, y1 - y0, GRASS)
    k.open_surface = True


def k_water(k):
    k.plane((0, 0, 0.0), 40000, 40000, WATER)
    k.open_surface = True


def k_terrain(k):
    k.terrain(TSIZE, TRES, ground_z, GROUND)
    for f in k.bm.faces:
        c = f.calc_center_median()
        x, y = c.x, c.y
        u = xe(y) - x
        if u > BANK + 2:
            in_city = u < GATE_U + 30 and abs(y) < CITY_Y + 20
            if abs(y - HALL[0]) < 9 and HALL[1] < u < GATE_U + 60:
                f.material_index = SANDB
            elif not in_city:
                band = math.sin(x * 0.02 + math.sin(y * 0.004) * 3) + 0.6 * math.sin(y * 0.031)
                f.material_index = GRASS if band > 0.3 else (MOSS if band > -0.6 else GROUND)
        elif u < -1:
            v = x - xc(y)
            if v < RW:
                f.material_index = MOSS
            else:
                s = v - RW
                if s < 420 + 60 * math.sin(y * 0.003):
                    f.material_index = SANDB
                else:
                    band = math.sin(y * 0.018 + math.sin(x * 0.003) * 2) + 0.5 * math.sin(x * 0.027)
                    f.material_index = GRASS if band > 0.2 else (MOSS if band > -0.7 else GROUND)


# ---------------------------------------------------------------- layout
class Placer:
    def __init__(self, w):
        self.w = w
        self.counts = {}

    def put(self, name, x, y, z=None, yaw=0.0, s=1.0):
        if z is None:
            z = ground_z(x, y)
        self.counts[name] = self.counts.get(name, 0) + 1
        return self.w.put(name, x, y, z, yaw, s)


def local_to_world(origin, yaw, lx, ly):
    a = math.radians(yaw)
    return origin[0] + lx * math.cos(a) - ly * math.sin(a), origin[1] + lx * math.sin(a) + ly * math.cos(a)


def layout(w, P):
    rng = random.Random(SEED)
    P.put("terrain", 0, 0, 0)
    P.put("water", 0, 0, 0)
    P.put("skirt", 0, 0, 0)
    P.put("hills", 0, 0, 0)

    # --- hall, palace, road, chariots
    hy, hu = HALL
    hx, _ = at_u(hy, hu)
    hyaw = river_yaw(hy)
    hz = ground_z(hx, hy) + 0.3
    P.put("hall", hx, hy, hz, hyaw)
    py, pu = PALACE
    px, _ = at_u(py, pu)
    pyaw = river_yaw(py)
    P.put("palace", px, py, ground_z(px, py) + 0.5, pyaw)
    seats = ["seat_red", "seat_saff", "seat_white"]
    for sx in (-1, 1):
        for t in (1, 3):
            for i in range(18):
                lx, ly = sx * (36 + t * 3.2 + 1.6), -46 + i * 4.6
                x, y = local_to_world((hx, hy), hyaw, lx, ly)
                P.put(seats[(i + t) % 3], x, y, hz + 0.7 + 1.1 * (t + 1), hyaw - sx * 90)
            for i in range(9):
                lx, ly = sx * (12 + i * 4.6), 42 + t * 3.2 + 1.6
                x, y = local_to_world((hx, hy), hyaw, lx, ly)
                P.put(seats[(i + t + 1) % 3], x, y, hz + 0.7 + 1.1 * (t + 1), hyaw)
    for i in range(14):
        for sx in (-1, 1):
            x, y = local_to_world((hx, hy), hyaw, sx * 5.0, -52 + i * 7.0)
            P.put("lamp", x, y, hz + 0.7, 0)
    bn = ["banner_saff", "banner_red", "banner_indigo"]
    for i, (lx, ly) in enumerate([(sx * 90, y) for sx in (-1, 1) for y in range(-66, 70, 12)] +
                                 [(x, sy * 70) for sy in (-1, 1) for x in range(-78, 79, 12) if abs(x) > 20]):
        x, y = local_to_world((hx, hy), hyaw, lx, ly)
        P.put(bn[i % 3], x, y, hz + 0.7, hyaw + 90)
    for i in range(8):
        lx = -60 + i * 17
        x, y = local_to_world((px, py), pyaw, lx, -64)
        P.put(bn[(i + 1) % 3], x, y, None, pyaw + 90)
    # royal road: banners both sides, Bhishma's chariot heading for the west gate
    for u in range(int(hu + 90), int(GATE_U - 40), 30):
        for sy in (-1, 1):
            x, y = at_u(hy + sy * 11, u)
            P.put(bn[(u // 30) % 3], x, y, None, 0)
    cx, cy = at_u(hy - 3, hu + 140)
    P.put("chariot_bhishma", cx, cy, None, hyaw + 180)
    for i in range(16):
        x, y = at_u(-150 - (i % 4) * 12, 110 + (i // 4) * 22)
        P.put("chariot", x, y, None, river_yaw(y) + 180 + rng.uniform(-8, 8))

    # groves on the open riverfront terrace round the hall and palace
    for _ in range(70):
        y = hy + rng.uniform(-95, 95)
        u = rng.choice([rng.uniform(56, 72), rng.uniform(hu + 80, hu + 100)])
        if u < 75 and abs(y - hy) < 50:
            continue
        x, _ = at_u(y, u)
        P.put(rng.choice(["tree_banyan", "tree_mango", "tree_mango", "palmyra"]), x, y, None, rng.uniform(0, 360), rng.uniform(0.8, 1.2))
    for _ in range(25):
        y = rng.uniform(180, 350)
        x, _ = at_u(y, rng.uniform(56, 100))
        P.put(rng.choice(["tree_mango", "palmyra"]), x, y, None, rng.uniform(0, 360), rng.uniform(0.8, 1.2))
    # --- ghats and boats along the city front
    y = -CITY_Y + 40
    while y < CITY_Y - 30:
        if not (-80 < y - hy < 80):
            x, _ = at_u(y, BANK)
            P.put("ghat", x, y, 0.0, river_yaw(y))
            for _ in range(rng.randint(1, 3)):
                by = y + rng.uniform(-20, 20)
                bx, _ = at_u(by, -rng.uniform(6, 30))
                P.put(rng.choice(["boat_ferry", "boat_canopy"]), bx, by, 0.05, rng.uniform(-15, 15) + (0 if rng.random() < 0.8 else 90))
        y += rng.uniform(62, 85)
    x, _ = at_u(hy, BANK)
    P.put("ghat", x, hy - 18, 0.0, river_yaw(hy))
    P.put("ghat", x, hy + 18, 0.0, river_yaw(hy))
    for _ in range(26):
        by = rng.uniform(-1800, 1800)
        bx = xc(by) + rng.uniform(-RW * 0.8, RW * 0.8)
        P.put(rng.choice(["boat_ferry", "boat_canopy"]), bx, by, 0.05, rng.uniform(-30, 30))

    # --- city blocks
    step = 15.0
    yy = -CITY_Y + 10
    row = 0
    while yy < CITY_Y - 10:
        row += 1
        col = 0
        u = 62.0
        while u < GATE_U - 25:
            col += 1
            u += step
            y = yy + rng.uniform(-1.8, 1.8)
            uu = u + rng.uniform(-1.8, 1.8)
            if row % 7 == 0 or col % 9 == 0:
                continue
            if abs(y - hy) < 96 and uu < hu + 78:
                continue
            if abs(y - hy) < 16:
                continue
            if 165 < y < 365 and uu < 270:
                continue
            if -215 < y < -105 and uu < 230:
                continue
            p = 0.88 - 0.45 * (uu / GATE_U)
            x, _ = at_u(y, uu)
            yaw = river_yaw(y) + rng.choice((0, 0, 180, 90, -90)) + rng.uniform(-4, 4)
            if rng.random() > p:
                if rng.random() < 0.25:
                    P.put(rng.choice(["tree_mango", "tree_mango", "tree_banyan", "palmyra"]), x, y, None, rng.uniform(0, 360), rng.uniform(0.8, 1.15))
                continue
            if uu < 230 and rng.random() < 0.55:
                name = "house_c"
            elif rng.random() < 0.55 - 0.3 * (uu / GATE_U):
                name = "house_a"
            else:
                name = "house_b"
            P.put(name, x, y, ground_z(x, y) - 0.4, yaw, rng.uniform(0.9, 1.08))
        yy += step

    # --- rampart, towers and the west gate
    def wall_line(pts):
        segs = []
        for a, b in zip(pts, pts[1:]):
            L = math.dist(a, b)
            n = max(1, int(L / 39.5))
            for i in range(n):
                t0, t1 = i / n, (i + 1) / n
                segs.append(((a[0] + (b[0] - a[0]) * (t0 + t1) / 2, a[1] + (b[1] - a[1]) * (t0 + t1) / 2),
                             math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), L / n))
        return segs
    west = [at_u(y, GATE_U) for y in range(-int(CITY_Y), int(CITY_Y) + 1, 100)]
    north = [at_u(CITY_Y, GATE_U), at_u(CITY_Y, 50)]
    south = [at_u(-CITY_Y, GATE_U), at_u(-CITY_Y, 50)]
    k = 0
    for pts in (west, north, south):
        for (c, yaw, L) in wall_line(pts):
            if pts is west and abs(c[1] - hy) < 24:
                continue
            z = ground_z(*c) - 1.0
            P.put("rampart", c[0], c[1], z, yaw, 1.0)
            k += 1
            if k % 6 == 0:
                P.put("tower", c[0], c[1], z, yaw)
    gx, gy = at_u(hy, GATE_U)
    P.put("gate", gx, gy, ground_z(gx, gy) - 1.0, river_yaw(hy))

    # --- outside the walls: groves, villages, fields
    for _ in range(1400):
        y = rng.uniform(-2400, 2400)
        u = rng.uniform(GATE_U + 40, 2700)
        if abs(y) < CITY_Y + 60 and u < GATE_U + 60:
            continue
        x, _ = at_u(y, u)
        if abs(x) > 2450:
            continue
        g = math.sin(x * 0.006) * math.cos(y * 0.005) + 0.4 * math.sin(y * 0.013)
        if g < -0.1 and rng.random() < 0.8:
            continue
        P.put(rng.choice(["tree_sal", "tree_sal", "tree_mango", "tree_banyan", "palmyra"]), x, y, None, rng.uniform(0, 360), rng.uniform(0.8, 1.2))
    for y in (-CITY_Y - 60, CITY_Y + 60):  # trees along the bank beyond the city ends
        for i in range(90):
            yy2 = y + math.copysign(rng.uniform(0, 800), y)
            x, _ = at_u(yy2, rng.uniform(55, 1200))
            P.put(rng.choice(["tree_mango", "tree_sal", "palmyra"]), x, yy2, None, rng.uniform(0, 360), rng.uniform(0.8, 1.2))
    villages = [(-1900, 1500), (2000, 1300), (-600, 1700)]  # (y, u) west of the walls
    for (vy, vu) in villages:
        for _ in range(28):
            y, u = vy + rng.uniform(-90, 90), vu + rng.uniform(-80, 80)
            x, _ = at_u(y, u)
            if abs(x) < 2450 and abs(y) < 2450:
                P.put("hut", x, y, None, rng.uniform(0, 360), rng.uniform(0.85, 1.15))
    # far (east) bank: kans grass on the sand, villages and mango groves on the plain
    for _ in range(1100):
        y = rng.uniform(-2400, 2400)
        s = rng.uniform(45, 520)
        x = xc(y) + RW + s
        if x < 2450:
            P.put("reeds", x, y, None, rng.uniform(0, 360), rng.uniform(0.7, 1.4))
    for (vy, vs) in [(-900, 900), (400, 1050), (1600, 800), (-1900, 1200)]:
        for _ in range(30):
            y = vy + rng.uniform(-100, 100)
            x = xc(y) + RW + vs + rng.uniform(-70, 70)
            if x < 2450:
                P.put("hut", x, y, None, rng.uniform(0, 360), rng.uniform(0.85, 1.15))
        for _ in range(45):
            y = vy + rng.uniform(-260, 260)
            x = xc(y) + RW + vs + rng.uniform(-260, 260)
            if x < 2450 and x > xc(y) + RW + 480:
                P.put(rng.choice(["tree_mango", "tree_mango", "palmyra", "tree_banyan"]), x, y, None, rng.uniform(0, 360), rng.uniform(0.8, 1.2))
    for _ in range(500):
        y = rng.uniform(-2400, 2400)
        x = xc(y) + RW + rng.uniform(560, 2200)
        if x < 2450 and math.sin(y * 0.004 + x * 0.002) > 0.2:
            P.put(rng.choice(["tree_mango", "tree_sal", "palmyra"]), x, y, None, rng.uniform(0, 360), rng.uniform(0.8, 1.2))
    return (hx, hy, hz), (px, py), (cx, cy)


# ---------------------------------------------------------------- render
def setup_render(samples):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 1
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except TypeError:
        pass
    sc.cycles.max_bounces = 4
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.sample_clamp_indirect = 8.0
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    sc.render.resolution_percentage = 100
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Punchy"
    except TypeError:
        pass
    sc.view_settings.exposure = -0.25
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 85


def render_view(path):
    t = time.time()
    bpy.context.scene.render.filepath = path
    try:
        bpy.ops.render.render(write_still=True)
    except RuntimeError:
        bpy.context.scene.cycles.use_denoising = False
        bpy.ops.render.render(write_still=True)
    return round(time.time() - t, 1)


# ---------------------------------------------------------------- main
PIECES = [
    ("terrain", k_terrain), ("water", k_water), ("skirt", k_skirt), ("hills", k_hills),
    ("house_a", k_house_a), ("house_b", k_house_b), ("house_c", k_house_c), ("hut", k_hut),
    ("tree_sal", k_tree_sal), ("tree_banyan", k_tree_banyan), ("tree_mango", k_tree_mango), ("palmyra", k_palmyra),
    ("reeds", k_reeds), ("ghat", k_ghat), ("rampart", k_rampart), ("tower", k_tower), ("gate", k_gate),
    ("boat_ferry", k_boat_ferry), ("boat_canopy", k_boat_canopy),
    ("chariot", lambda k: k_chariot(k, SAFF)), ("chariot_bhishma", lambda k: k_chariot(k, MARBLE, True)),
    ("seat_red", lambda k: k_royal_seat(k, RED)), ("seat_saff", lambda k: k_royal_seat(k, MARI)),
    ("seat_white", lambda k: k_royal_seat(k, MARBLE)),
    ("banner_saff", lambda k: k_banner(k, SAFF)), ("banner_red", lambda k: k_banner(k, RED)),
    ("banner_indigo", lambda k: k_banner(k, INDIGO)), ("lamp", k_lamp),
    ("hall", k_hall), ("palace", k_palace),
]


def main():
    t0 = time.time()
    random.seed(SEED)
    w = wl.World("kashi", seed=SEED)
    w.mats = wl.materials(haze_rgb=(0.90, 0.80, 0.68), haze_dist=5500, haze_max=0.6, haze_strength=0.85,
                          water_rgb=(0.20, 0.36, 0.38))
    for name, fn in PIECES:
        k = wl.Kit()
        fn(k)
        w.piece(name, k)
    P = Placer(w)
    hall_c, pal_c, char_c = layout(w, P)
    # painted mid-morning sky: sun in the east-south-east over the far bank
    w.sky(34, 118, zenith=(0.16, 0.34, 0.78), horizon=(0.95, 0.80, 0.62), glow=(1.0, 0.78, 0.5), glow_power=4,
          glow_strength=0.5, disc=False, sun_strength=4.6, sun_rgb=(1.0, 0.9, 0.76), ground=(0.3, 0.27, 0.22), curve=0.7)
    hx, hy, hz = hall_c
    cams = {
        "wide": dict(loc=(420.0, -1350.0, 300.0), target=(-700.0, 380.0, 0.0), lens=26),
        "hero": dict(loc=(hx + 175.0, hy - 150.0, hz + 36.0), target=(hx - 15.0, hy + 18.0, hz + 3.0), lens=30),
    }
    cam_objs = {}
    for n, c in cams.items():
        co = w.camera(c["loc"], c["target"], c["lens"])
        co.name = f"Cam_{n}"
        co.data.clip_start = 0.5
        cam_objs[n] = co
    build_s = round(time.time() - t0, 1)

    tri = {n: sum(len(p.vertices) - 2 for p in me.polygons) for n, me in w.meshes.items()}
    n_inst = sum(P.counts.values())
    inst_tris = sum(tri[n] * c for n, c in P.counts.items())
    os.makedirs(BLEND_DIR, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BLEND_DIR, "kashi.blend"), compress=True)

    render_s = {}
    if not NO_RENDER:
        setup_render(SAMPLES)
        rd = os.path.join(OUT, "renders")
        os.makedirs(rd, exist_ok=True)
        for n, co in cam_objs.items():
            bpy.context.scene.camera = co
            render_s[n] = render_view(os.path.join(rd, f"KSH_{n}.jpg"))
    idx = {
        "world": "KSH: Kashi and its swayamvara hall", "slug": "kashi", "episode": "s1e03_three_princesses_three_sons",
        "seed": SEED, "terrain_size_m": [TSIZE, TSIZE], "terrain_res": TRES, "skirt_m": 40000, "far_ridges_km": [7, 16],
        "river": {"half_width_m": RW, "bank_height_m": TOP, "centreline": "x = 250 - 300*(1-(y/2200)^2)"},
        "landmarks": {"hall": [round(hx, 1), round(hy, 1), round(hz, 1)], "palace": [round(pal_c[0], 1), round(pal_c[1], 1)],
                      "bhishma_chariot": [round(char_c[0], 1), round(char_c[1], 1)]},
        "pieces": [{"name": n, "tris": tri[n], "instances": P.counts.get(n, 0)} for n in w.meshes],
        "instance_count": n_inst, "unique_tris": sum(tri.values()), "instanced_tris": inst_tris,
        "cameras": {n: {"loc": list(c["loc"]), "target": list(c["target"]), "lens": c["lens"]} for n, c in cams.items()},
        "build_seconds": build_s, "render_seconds": render_s, "samples": SAMPLES,
        "blend": os.path.join(BLEND_DIR, "kashi.blend"),
    }
    with open(os.path.join(OUT, "world_index.json"), "w") as f:
        json.dump(idx, f, indent=1)
    print("KSH instances", n_inst, "unique tris", sum(tri.values()), "instanced tris", inst_tris, "build", build_s, "render", render_s)


main()
