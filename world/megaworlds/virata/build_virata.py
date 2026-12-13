#!/usr/bin/env python3
"""L_Virata: the Matsya capital (S4E15 "The Year in Disguise"), as one procedural kilometre-scale world.

Usage:
  mw_bpy.sh build_virata.py -- <out_dir> [--no-render] [--samples N]

A lime-plaster and sandstone provincial city (walls, gates, ~2,000 houses with timber balconies and lattice
screens), an inner compound on a low hill (palace, council hall with king's seat and dice board, the girls'
dancing hall with bedstead and one lamp, women's quarters, the royal kitchen), a tank, the outer wall with a
banyan beside the north gate, the cemetery plain with the hero Sami tree under a rocky peak, pastures with
zebu herds, hamlets, fields and a ring of Aravalli-like ridges. Saves <out_dir>/virata.blend, writes
world_index.json beside this script and renders/<Name>_<view>.jpg.
Conventions: metres, Z up, Y north, kit fronts face -Y. Fixed seed.
"""
import json
import math
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
import bpy  # noqa: E402  (bpy first: it makes bmesh importable)
sys.path.insert(0, os.path.join(REPO, "world", "cities"))
import worldlib as WL  # noqa: E402
from worldlib import Kit, World  # noqa: E402

from mathutils import Matrix, Vector, noise  # noqa: E402

T0 = time.time()
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OUT = argv[0] if argv and not argv[0].startswith("--") else "/mnt/project-files/megaworlds/virata"
NO_RENDER = "--no-render" in argv
SAMPLES = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 16
SEED = 1515

# ------------------------------------------------------------------ materials (extend the worldlib slots)
WL.LOOK["MAT_Marble"] = ((0.84, 0.78, 0.66), 0.85, 0.0, 0.07, 0.08)      # lime plaster, warm whitewash
WL.LOOK["MAT_Sandstone"] = ((0.66, 0.42, 0.27), 0.85, 0.0, 0.18, 0.25)   # warm sandstone
EXTRA = {
    "MAT_Terracotta": ((0.62, 0.24, 0.11), 0.8, 0.0, 0.15, 0.15),
    "MAT_Cattle": ((0.80, 0.74, 0.60), 0.85, 0.0, 0.10, 0.10),
    "MAT_CattleTan": ((0.50, 0.33, 0.19), 0.85, 0.0, 0.15, 0.10),
    "MAT_CattleDark": ((0.18, 0.16, 0.15), 0.85, 0.0, 0.15, 0.10),
    "MAT_Shami": ((0.19, 0.23, 0.11), 0.75, 0.0, 0.30, 0.35),
    "MAT_Khejri": ((0.16, 0.21, 0.08), 0.75, 0.0, 0.35, 0.35),
    "MAT_Cloth": ((0.66, 0.52, 0.33), 0.9, 0.0, 0.10, 0.10),
    "MAT_Thatch": ((0.42, 0.33, 0.16), 0.95, 0.0, 0.20, 0.40),
    "MAT_Ash": ((0.20, 0.19, 0.18), 0.95, 0.0, 0.20, 0.20),
    "MAT_Rock": ((0.36, 0.25, 0.19), 0.9, 0.0, 0.25, 0.45),
}
for k_, v_ in EXTRA.items():
    WL.LOOK[k_] = v_
    if k_ not in WL.SLOTS:
        WL.SLOTS.append(k_)
WL.SLOTS.append("MAT_Lamp")
S = {n: i for i, n in enumerate(WL.SLOTS)}
PLA, SAND, GOLD, RED, WOOD, BRONZE, WATER = S["MAT_Marble"], S["MAT_Sandstone"], S["MAT_Gold"], S["MAT_Red"], S["MAT_Wood"], S["MAT_Bronze"], S["MAT_Water"]
FOL, BARK, MOSS, GROUND, GRASS = S["MAT_Foliage"], S["MAT_Bark"], S["MAT_Moss"], S["MAT_Ground"], S["MAT_Grass"]
TER, COW, COWT, COWD, SHAMI, KHEJ, CLOTH, THATCH, ASH, LAMP = (S[n] for n in (
    "MAT_Terracotta", "MAT_Cattle", "MAT_CattleTan", "MAT_CattleDark", "MAT_Shami", "MAT_Khejri", "MAT_Cloth",
    "MAT_Thatch", "MAT_Ash", "MAT_Lamp"))
ROCK = S["MAT_Rock"]

# ------------------------------------------------------------------ layout constants
TER_SIZE, TER_RES = 6000.0, 400
WX0, WX1, WY0, WY1 = -420.0, 420.0, -360.0, 380.0          # outer wall
CMP = (-150.0, 270.0, 40.0, 330.0)                          # inner compound x0,x1,y0,y1
PAL = (60.0, 180.0)
COUNCIL = (60.0, 82.0)
DANCE = (210.0, 222.0)
KITCH = (-88.0, 222.0)
ZENANA = (60.0, 290.0)
TANK = (-235.0, -170.0, 100.0, 70.0)                        # cx, cy, w, d
AKHADA = (-280.0, 120.0)
PEAK = (430.0, 1420.0)
SHAMI_P = (200.0, 1080.0)
NGATE = (-280.0, WY1)
BANYAN = (-246.0, 404.0)
ROADS = [
    [(-280, 380), (-250, 560), (-120, 760), (60, 930), (130, 1040), (170, 1200), (260, 1500), (320, 2400)],
    [(0, -360), (-30, -700), (-130, -1300), (-180, -2000), (-260, -2900)],
    [(420, 0), (800, 60), (1300, -60), (2000, 40), (2900, 160)],
]


def smooth(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def nz(x, y, s, o=0.37):
    return noise.noise(Vector((x / s, y / s, o)))


def ridged(x, y, s, octv=5):
    v = tot = 0.0
    a = f = 1.0
    for i in range(octv):
        n = 1 - abs(noise.noise(Vector((x * f / s + 11.3 * i, y * f / s - 7.1 * i, 1.7))))
        v += a * n * n
        tot += a
        a *= 0.5
        f *= 2.03
    return v / tot


def rect_dist(x, y, x0, x1, y0, y1):
    return math.hypot(max(x0 - x, 0, x - x1), max(y0 - y, 0, y - y1))


def city_mask(x, y):
    return 1 - smooth(0, 170, rect_dist(x, y, WX0, WX1, WY0, WY1))


def valley_ring(x, y):
    return smooth(1300, 2300, math.hypot(x * 0.95, (y - 250) / 1.15))


def height(x, y):
    base = 10 * nz(x, y, 900) + 3 * nz(x, y, 260) + 0.8 * nz(x, y, 60)
    ring = valley_ring(x, y)
    hills = ring * (70 + 200 * ridged(x, y, 900)) * (0.8 + 0.4 * nz(x, y, 1500, 2.2)) if ring > 0 else 0.0
    r = math.hypot(x - PEAK[0], y - PEAK[1])
    peak = 0.0
    if r < 1100:
        peak = 160 * math.exp(-(r / 230) ** 2) * (0.5 + 0.9 * ridged(x, y, 110, 4)) + 40 * math.exp(-(r / 260) ** 2) * ridged(x, y, 38, 3)
    z = base + hills + peak
    cm = city_mask(x, y)
    if cm > 0:
        pr = math.hypot(x - PAL[0], y - PAL[1])
        cz = 9 + 16 * math.exp(-(pr / 120) ** 2) + 0.6 * nz(x, y, 80)
        tx, ty, tw, td = TANK
        if abs(x - tx) < tw / 2 + 6 and abs(y - ty) < td / 2 + 6:
            cz = 5.0
        z = z * (1 - cm) + cz * cm
    return z


def seg_dist(px, py, a, b):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def road_dist(x, y):
    return min(seg_dist(x, y, a, b) for pl in ROADS for a, b in zip(pl, pl[1:]))


def field_mask(x, y):
    if city_mask(x, y) > 0.3:
        return 0.0
    dc = rect_dist(x, y, WX0, WX1, WY0, WY1)
    south_west = smooth(150, -250, y) + smooth(-450, -700, x)
    return min(1.0, south_west) * smooth(40, 120, dc) * (1 - smooth(1100, 1600, dc)) * (1 - valley_ring(x, y))


def lerp3(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


FIELD_COLS = [(0.28, 0.31, 0.09), (0.50, 0.42, 0.17), (0.42, 0.29, 0.17), (0.34, 0.34, 0.12), (0.55, 0.47, 0.22)]


def ground_rgb(x, y, z, slope):
    g = lerp3((0.36, 0.32, 0.14), (0.24, 0.28, 0.10), 0.5 + 0.5 * nz(x, y, 500, 4.1))
    g = lerp3(g, (0.45, 0.36, 0.22), max(0.0, nz(x, y, 120, 5.3)) * 0.6)       # dusty patches
    fm = field_mask(x, y)
    if fm > 0:
        a = 0.35
        u, v = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
        i, j = math.floor(u / 70), math.floor(v / 45)
        h = (i * 73856093 ^ j * 19349663) & 0xffff
        g = lerp3(g, FIELD_COLS[h % len(FIELD_COLS)], fm)
    rock = max(smooth(0.35, 0.75, slope), smooth(70, 140, z) * 0.8)
    g = lerp3(g, lerp3((0.44, 0.31, 0.24), (0.36, 0.30, 0.27), 0.5 + 0.5 * nz(x, y, 70, 6.6)), rock)
    dsh = math.hypot(x - SHAMI_P[0], y - SHAMI_P[1])
    g = lerp3(g, (0.34, 0.25, 0.16), 1 - smooth(120, 300, dsh))                 # ash-dusty cemetery plain
    rd = road_dist(x, y)
    g = lerp3(g, (0.62, 0.46, 0.30), 1 - smooth(6, 16, rd))
    g = lerp3(g, (0.56, 0.43, 0.30), city_mask(x, y))
    return g


# ------------------------------------------------------------------ kit helpers
def pyr(k, c, w, d, h, m, top=0.0):
    """Rectangular hipped/pyramid roof, base centred at c."""
    S_ = Matrix.Diagonal((w / 2 / 0.70711, d / 2 / 0.70711, h, 1))
    rot = S_ @ Matrix.Rotation(math.pi / 4, 4, "Z")
    k.cyl((c[0], c[1], c[2] + h / 2), 1.0, top, 1.0, m, 4, rot)


def jali(k, x, y, z, w, h, axis="x", m=WOOD, step=0.42):
    """Carved timber lattice screen: frame plus a bar grid. axis = run direction."""
    def B(cx, cz, sx, sz):
        if axis == "x":
            k.box((cx, y, cz), (sx, 0.12, sz), m)
        else:
            k.box((x, cx, cz), (0.12, sx, sz), m)
    c0 = x if axis == "x" else y
    B(c0, z + h / 2, w, 0.12)
    B(c0, z + h / 2, 0.12, h)
    for e in (-1, 1):
        B(c0 + e * w / 2, z + h / 2, 0.16, h)
        B(c0, z + h / 2 + e * h / 2, w, 0.16)
    for i in range(1, int(w / step)):
        B(c0 - w / 2 + i * step, z + h / 2, 0.05, h)
    for i in range(1, int(h / step)):
        B(c0, z + i * step, w, 0.05)


def posts(k, x0, x1, y, z, h, n, r=0.16, m=WOOD):
    for i in range(n):
        px = x0 + (x1 - x0) * i / max(1, n - 1)
        k.box((px, y, z + h / 2), (r, r, h), m)


def kiosk(k, x, y, z, s=2.6):
    """Small timber roof pavilion with a pyramid tile roof."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box((x + sx * s * 0.4, y + sy * s * 0.4, z + 1.1), (0.18, 0.18, 2.2), WOOD)
    k.box((x, y, z + 2.25), (s, s, 0.2), WOOD)
    pyr(k, (x, y, z + 2.35), s * 1.2, s * 1.2, s * 0.6, TER, 0.05)


def flag(k, x, y, z, h=6.0):
    k.cyl((x, y, z + h / 2), 0.07, 0.05, h, WOOD, 6)
    k.box((x + 0.9, y, z + h - 0.6), (1.7, 0.05, 1.0), GOLD)


# ------------------------------------------------------------------ houses
def house_tall(k, rng, wall=PLA, W=8.0, D=7.0, H=7.0, floors=2, roofkiosk=False):
    k.box((0, 0, 0.0), (W + 0.6, D + 0.6, 1.6), SAND)               # plinth (sunk half)
    k.box((0, 0, 0.8 + H / 2), (W, D, H), wall)
    top = 0.8 + H
    for f in range(1, floors):
        fz = 0.8 + H * f / floors
        k.box((0, 0, fz), (W + 0.25, D + 0.25, 0.22), SAND)
        bw = W * rng.uniform(0.55, 0.75)
        k.box((0, -D / 2 - 0.65, fz + 0.1), (bw, 1.3, 0.16), WOOD)   # balcony floor
        posts(k, -bw / 2, bw / 2, -D / 2 - 1.2, fz + 0.18, H / floors - 0.6, 4)
        jali(k, 0, -D / 2 - 1.25, fz + 0.2, bw, 0.9)
        k.box((0, -D / 2 - 0.8, fz + H / floors - 0.35), (bw + 0.6, 1.8, 0.14), TER)   # chhajja eave
    k.box((0, -D / 2 - 0.05, 0.8 + 1.15), (1.3, 0.14, 2.3), WOOD)   # door
    for e in (-1, 1):
        k.box((e * W * 0.32, -D / 2 - 0.05, 0.8 + H / floors * 0.55), (0.9, 0.12, 1.0), WOOD)
        k.box((e * (W / 2 + 0.05), 0, 0.8 + H * 0.7), (0.12, 1.0, 1.0), WOOD)
    for e in (-1, 1):                                                  # parapet
        k.box((0, e * D / 2, top + 0.45), (W, 0.3, 0.9), wall)
        k.box((e * W / 2, 0, top + 0.45), (0.3, D, 0.9), wall)
    if roofkiosk:
        kiosk(k, W * 0.2, D * 0.15, top, 2.6)
    else:
        k.box((W * 0.28, D * 0.25, top + 1.2), (2.4, 2.4, 2.4), wall)
        pyr(k, (W * 0.28, D * 0.25, top + 2.4), 3.0, 3.0, 1.4, TER, 0.05)


def house_low(k, rng, wall=PLA, W=9.0, D=8.0, H=4.2):
    k.box((0, 0, 0.0), (W + 0.6, D + 0.6, 1.6), SAND)
    k.box((0, 0, 0.8 + H / 2), (W, D, H), wall)
    pyr(k, (0, 0, 0.8 + H), W + 1.2, D + 1.2, 3.2, TER, 0.18)
    k.box((0, -D / 2 - 1.3, 0.8 + 2.7), (W * 0.8, 2.8, 0.15), TER)  # veranda lean-to
    posts(k, -W * 0.38, W * 0.38, -D / 2 - 2.5, 0.8, 2.7, 4)
    k.box((0, -D / 2 - 0.05, 0.8 + 1.1), (1.3, 0.14, 2.2), WOOD)
    for e in (-1, 1):
        k.box((e * W * 0.3, -D / 2 - 0.05, 0.8 + 2.0), (1.0, 0.12, 0.9), WOOD)


def house_court(k, rng, wall=PLA, W=13.0, H=4.4):
    k.box((0, 0, 0.0), (W + 0.6, W + 0.6, 1.6), SAND)
    rd = 3.6
    for (cx, cy, sx, sy) in ((0, -W / 2 + rd / 2, W, rd), (0, W / 2 - rd / 2, W, rd),
                             (-W / 2 + rd / 2, 0, rd, W - 2 * rd), (W / 2 - rd / 2, 0, rd, W - 2 * rd)):
        k.box((cx, cy, 0.8 + H / 2), (sx, sy, H), wall)
        pyr(k, (cx, cy, 0.8 + H), sx + 0.8, sy + 0.8, 1.8, TER, 0.3)
    k.box((0, 0, 0.85), (W - 2 * rd, W - 2 * rd, 0.1), GROUND)
    k.box((0, -W / 2 - 0.05, 0.8 + 1.2), (1.6, 0.14, 2.4), WOOD)
    jali(k, 2.8, -W / 2 - 0.08, 2.0, 2.4, 1.4)
    jali(k, -2.8, -W / 2 - 0.08, 2.0, 2.4, 1.4)
    k.cyl((0.0, 0.0, 0.9 + 0.6), 0.5, 0.35, 1.2, TER, 10)            # water jar in the court


# ------------------------------------------------------------------ royal pieces
def palace(k, rng):
    k.box((0, 0, -4), (112, 82, 12), SAND)                           # terrace (sinks into hill)
    k.box((0, 0, 2.15), (113, 83, 0.3), PLA)
    k.box((0, 8, 2 + 5.5), (62, 34, 11), PLA)
    k.box((0, 8, 2 + 0.8), (63, 35, 1.6), SAND)
    k.box((0, 8, 13.2), (64, 36, 0.4), SAND)
    k.box((0, 10, 13.4 + 3.5), (44, 24, 7), PLA)
    pyr(k, (0, 10, 20.4), 50, 30, 10, TER, 0.12)
    kiosk(k, 0, 10, 30.0, 3.4)
    flag(k, 0, 10, 33.0, 7)
    # timber gallery on the upper storey front
    posts(k, -21, 21, -2.8, 13.4, 3.4, 15, 0.22)
    k.box((0, -2.2, 17.0), (46, 2.4, 0.2), TER)
    jali(k, 0, -3.0, 13.5, 40, 1.0)
    # front balconies on the main block
    for bx in (-22, -11, 11, 22):
        k.box((bx, -9.7, 7.0), (6, 1.6, 0.2), WOOD)
        jali(k, bx, -10.4, 7.1, 6, 1.0)
        k.box((bx, -9.8, 9.6), (7, 2.0, 0.15), TER)
        posts(k, bx - 2.8, bx + 2.8, -10.4, 7.1, 2.4, 3, 0.16)
    for e in (-1, 1):
        k.box((e * 10, -9.1, 2 + 2.0), (4, 0.2, 4.0), WOOD)          # great doors
    # side wings with hipped roofs
    for e in (-1, 1):
        k.box((e * 42, 0, 2 + 4), (16, 46, 8), PLA)
        pyr(k, (e * 42, 0, 10), 19, 49, 5, TER, 0.25)
        posts(k, e * 42 - 7, e * 42 + 7, -24, 2, 3.5, 5, 0.2)
        k.box((e * 42, -24.5, 5.7), (17, 2.2, 0.15), TER)
    # corner towers
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 52, sy * 37
            k.box((x, y, 2 + 7), (8, 8, 14), PLA)
            k.box((x, y, 16.2), (9, 9, 0.4), SAND)
            pyr(k, (x, y, 16.4), 10, 10, 6, TER, 0.05)
            flag(k, x, y, 22.3, 5)
    # front steps and a timber gateway
    for i in range(8):
        k.box((0, -41 - 0.6 * i - 0.3, 2.0 - 0.75 * i - 0.37), (22, 0.6, 0.75), SAND)
    for e in (-1, 1):
        k.box((e * 7, -47, -2 + 4.5), (0.8, 0.8, 9), WOOD)
    k.box((0, -47, 6.8), (16, 1.0, 0.7), WOOD)
    k.box((0, -47, 7.8), (13, 0.8, 0.5), WOOD)


def council_hall(k, rng):
    W, D = 40.0, 28.0
    k.box((0, 0, -1.0), (W + 4, D + 4, 3.6), SAND)
    for i in range(6):
        k.box((0, -D / 2 - 2 - 0.45 * i - 0.2, 0.8 - 0.3 * i - 0.15), (16, 0.45, 0.3), SAND)
    k.box((0, 0, 0.82), (W + 3, D + 3, 0.05), PLA)
    H = 7.5
    for ix in range(8):
        for iy in range(6):
            if 0 < ix < 7 and 0 < iy < 5 and not (iy in (2, 3) and ix in (2, 5)):
                continue
            x = -W / 2 + W * ix / 7
            y = -D / 2 + D * iy / 5
            k.cyl((x, y, 0.8 + H / 2), 0.34, 0.28, H, WOOD, 10)
            k.box((x, y, 0.8 + H - 0.3), (1.6, 0.5, 0.35), WOOD)   # bracket capital
            k.box((x, y, 1.0), (0.9, 0.9, 0.4), SAND)
    k.box((0, 0, 0.8 + H + 0.3), (W + 2, D + 2, 0.6), WOOD)
    pyr(k, (0, 0, 0.8 + H + 0.6), W + 6, D + 6, 4.0, TER, 0.55)
    k.box((0, 0, 0.8 + H + 4.6 + 1.0), (W * 0.55, D * 0.55, 2.0), PLA)
    pyr(k, (0, 0, 0.8 + H + 6.6), W * 0.62, D * 0.62, 5.5, TER, 0.05)
    flag(k, 0, 0, 0.8 + H + 12.0, 5)
    jali(k, 0, D / 2 - 0.2, 0.9, W - 2, 3.0)                        # back screen
    # dais and the king's seat
    k.box((0, D / 2 - 5, 0.8 + 0.5), (14, 6, 1.0), SAND)
    k.box((0, D / 2 - 5, 1.85), (13.4, 5.4, 0.1), RED)
    k.box((0, D / 2 - 4.6, 2.4), (2.4, 1.6, 1.0), WOOD)            # seat
    k.box((0, D / 2 - 3.7, 3.6), (2.6, 0.3, 3.4), GOLD)            # back
    for e in (-1, 1):
        k.box((e * 1.25, D / 2 - 4.6, 3.1), (0.25, 1.6, 0.5), GOLD)
    k.cyl((0, D / 2 - 3.3, 4.5), 0.06, 0.06, 5.0, GOLD, 6)          # parasol of state
    k.cyl((0, D / 2 - 3.3, 7.0), 1.6, 0.1, 0.8, GOLD, 16)
    # dice board on a low platform with cushions
    k.box((-6, 2, 1.0), (3.2, 3.2, 0.35), WOOD)
    k.box((-6, 2, 1.19), (1.0, 2.6, 0.03), GOLD)
    k.box((-6, 2, 1.19), (2.6, 1.0, 0.03), GOLD)
    for (cx, cy) in ((-8.2, 2), (-3.8, 2), (-6, -0.2), (-6, 4.2)):
        k.blob((cx, cy, 1.05), 0.7, RED, 1, 0.1, 0.35, rng)


def dance_hall(k, rng):
    W, D = 38.0, 26.0
    k.box((0, 0, -1.0), (W + 3, D + 3, 3.4), SAND)
    for i in range(5):
        k.box((0, -D / 2 - 1.5 - 0.45 * i - 0.2, 0.7 - 0.3 * i - 0.15), (10, 0.45, 0.3), SAND)
    k.box((0, 0, 0.72), (W, D, 0.06), WOOD)                          # polished timber floor
    H = 7.0
    nx, ny = 10, 7
    for ix in range(nx):
        for iy in range(ny):
            if 0 < ix < nx - 1 and 0 < iy < ny - 1:
                continue
            x = -W / 2 + W * ix / (nx - 1)
            y = -D / 2 + D * iy / (ny - 1)
            k.cyl((x, y, 0.7 + H / 2), 0.32, 0.26, H, WOOD, 10)
            k.box((x, y, 0.7 + H - 0.3), (1.4, 1.4, 0.3), WOOD)
    # latticed screens between pillars (sides and back); front has three open bays
    for ix in range(nx - 1):
        x = -W / 2 + W * (ix + 0.5) / (nx - 1)
        jali(k, x, D / 2, 0.75, W / (nx - 1) - 0.7, H - 0.8)
        if ix not in (3, 4, 5):
            jali(k, x, -D / 2, 0.75, W / (nx - 1) - 0.7, H - 0.8)
    for iy in range(ny - 1):
        y = -D / 2 + D * (iy + 0.5) / (ny - 1)
        for e in (-1, 1):
            jali(k, e * W / 2, y, 0.75, D / (ny - 1) - 0.7, H - 0.8, "y")
    k.box((0, 0, 0.7 + H + 0.25), (W + 2, D + 2, 0.5), WOOD)
    pyr(k, (0, 0, 0.7 + H + 0.5), W + 7, D + 7, 13.0, TER, 0.04)   # the great pyramid roof
    k.amalaka(0, 0, 0.7 + H + 13.3, 0.9, GOLD)
    # heavy wooden bedstead in the far corner, and one lamp
    bx, by = W / 2 - 5, D / 2 - 4
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box((bx + sx * 1.3, by + sy * 1.0, 0.75 + 0.4), (0.22, 0.22, 0.8), WOOD)
    k.box((bx, by, 1.2), (2.9, 2.3, 0.25), WOOD)
    k.box((bx, by, 1.38), (2.7, 2.1, 0.12), CLOTH)
    k.box((bx, by + 1.1, 1.9), (2.9, 0.2, 1.3), WOOD)
    k.lathe([(0.35, 0), (0.08, 0.1), (0.05, 1.5), (0.25, 1.6), (0.18, 1.72)], (bx - 3.2, by - 0.5, 0.75), BRONZE, 12)
    k.blob((bx - 3.2, by - 0.5, 2.55), 0.1, LAMP, 1, 0.1, 1.6, rng)


def kitchen(k, rng):
    W, D = 54.0, 16.0
    k.box((0, 6, -1), (W + 2, D + 2, 2.6), SAND)
    k.box((0, 6 + D / 2 - 0.3, 0.3 + 3.2), (W, 0.6, 6.4), PLA)      # back wall
    for e in (-1, 1):
        k.box((e * W / 2, 6, 0.3 + 3.2), (0.6, D, 6.4), PLA)
    for i in range(12):
        x = -W / 2 + 2 + (W - 4) * i / 11
        k.cyl((x, 6 - D / 2 + 0.5, 0.3 + 3.2), 0.3, 0.25, 6.4, WOOD, 8)
    pyr(k, (0, 6, 6.7), W + 3, D + 3, 5.0, TER, 0.25)
    for x in (-16, 0, 16):                                          # smoke lanterns on the ridge
        k.box((x, 6, 11.4), (3.0, 2.0, 1.4), WOOD)
        pyr(k, (x, 6, 12.1), 4.0, 3.0, 1.3, TER, 0.05)
    # walled cooking yard in front (-Y)
    yd = 30.0
    for e in (-1, 1):
        k.box((e * W / 2, 6 - D / 2 - yd / 2, 1.0), (0.6, yd, 2.0), PLA)
        k.box((e * (W / 4 + 4), 6 - D / 2 - yd, 1.0), (W / 2 - 8, 0.6, 2.0), PLA)
    k.box((0, -9.5, 0.12), (W - 1, yd - 1, 0.25), GROUND)
    # hearths with copper cauldrons
    for row, yy in enumerate((-4.0, -12.0, -20.0)):
        for i in range(6):
            x = -20 + 8 * i
            k.cyl((x, yy, 0.8), 1.1, 0.85, 1.1, TER, 12)
            k.cyl((x, yy, 1.37), 0.8, 0.8, 0.06, ASH, 12)
            k.lathe([(0.2, 0), (1.0, 0.25), (1.25, 0.75), (1.15, 1.05), (1.2, 1.1)], (x, yy, 1.3), BRONZE, 16)
    # giant ladle leaning on a cauldron
    k.limb((-16.5, -4, 0.3), (-19.5, -4, 3.6), 0.07, 0.06, WOOD, 6)
    k.blob((-16.4, -4, 0.35), 0.35, BRONZE, 1, 0.05, 0.5, rng)
    # pot stacks, grain sacks, woodpiles
    for i in range(40):
        x = rng.uniform(-W / 2 + 2, W / 2 - 2)
        y = rng.choice((rng.uniform(-23.5, -22), rng.uniform(1.0, 2.0)))
        s = rng.uniform(0.5, 0.9)
        k.lathe([(0.2 * s, 0), (0.55 * s, 0.35 * s), (0.6 * s, 0.6 * s), (0.3 * s, 1.0 * s), (0.25 * s, 1.1 * s)], (x, y, 0.25), TER, 10)
    for i in range(24):
        k.blob((W / 2 - 3 - (i % 6) * 1.1, -14 + (i // 6) * 1.1, 0.6), 0.6, CLOTH, 1, 0.12, 0.7, rng)
    for j in range(3):
        for i in range(9 - j * 2):
            k.cyl((-W / 2 + 3, -18 + i * 0.5 + j * 0.25, 0.45 + j * 0.42), 0.21, 0.21, 3.0, WOOD, 6,
                  Matrix.Rotation(math.pi / 2, 4, "Y"))


def zenana(k, rng):
    W, D = 64.0, 40.0
    k.box((0, 0, -1), (W + 2, D + 2, 3), SAND)
    rd = 9.0
    for (cx, cy, sx, sy) in ((0, -D / 2 + rd / 2, W, rd), (0, D / 2 - rd / 2, W, rd),
                             (-W / 2 + rd / 2, 0, rd, D - 2 * rd), (W / 2 - rd / 2, 0, rd, D - 2 * rd)):
        k.box((cx, cy, 0.5 + 4.5), (sx, sy, 9), PLA)
        k.box((cx, cy, 9.6), (sx + 0.4, sy + 0.4, 0.3), SAND)
    for i in range(10):
        x = -W / 2 + 4 + (W - 8) * i / 9
        jali(k, x, -D / 2 - 0.1, 5.0, 4.6, 2.6)
        k.box((x, -D / 2 - 0.9, 7.9), (5.4, 1.8, 0.15), TER)
    for (x, y) in ((-W / 2 + 4.5, -D / 2 + 4.5), (W / 2 - 4.5, -D / 2 + 4.5), (-W / 2 + 4.5, D / 2 - 4.5), (W / 2 - 4.5, D / 2 - 4.5), (0, -D / 2 + 4.5)):
        kiosk(k, x, y, 9.75, 4.0)
    k.box((0, 0, 0.55), (W - 2 * rd, D - 2 * rd, 0.1), GRASS)
    k.cyl((0, 0, 0.9), 3.0, 3.0, 0.6, SAND, 24)
    k.cyl((0, 0, 1.15), 2.6, 2.6, 0.1, WATER, 24)


def wall_seg(k, rng, L=40.0):
    k.box((0, 0, 2.5), (L, 7.5, 11), SAND)
    k.box((0, 0, 8.05), (L + 0.1, 7.6, 0.25), PLA)
    n = int(L / 2.6)
    for i in range(n):
        x = -L / 2 + (i + 0.5) * L / n
        k.box((x, -3.4, 8.9), (1.4, 0.8, 1.5), SAND)
    k.box((0, 3.4, 8.6), (L, 0.5, 0.9), SAND)


def bastion_piece(k, rng, watch=False):
    k.cyl((0, 0, 3.0), 8.4, 7.4, 12, SAND, 24)
    k.cyl((0, 0, 9.05), 7.6, 7.6, 0.2, PLA, 24)
    for i in range(0, 20, 2):
        a = 2 * math.pi * i / 20
        k.box((7.2 * math.cos(a), 7.2 * math.sin(a), 9.9), (1.6, 0.9, 1.6), SAND, a + math.pi / 2)
    if watch:
        kiosk(k, 0, 0, 9.15, 5.0)


def gatehouse(k, rng):
    for e in (-1, 1):
        k.box((e * 10, 0, 4.5), (10, 12, 17), SAND)
        k.box((e * 10, 0, 13.2), (10.6, 12.6, 0.4), PLA)
        kiosk(k, e * 10, 0, 13.4, 6.0)
    k.box((0, 0, 11.5), (10.2, 12, 3.0), SAND)                     # lintel block over the passage
    k.box((0, -5.5, 12.5), (10.4, 1.0, 1.0), PLA)
    for e in (-1, 1):
        k.box((e * 2.5, -4.0, 4.5), (4.8, 0.4, 9), WOOD)          # timber gate leaves
    k.box((0, 0, 14.0), (12, 8, 2.0), WOOD)                        # timber gallery
    pyr(k, (0, 0, 15.0), 14, 10, 5.0, TER, 0.1)
    flag(k, 0, 0, 19.8, 5)


def tank_piece(k, rng):
    tx, ty, tw, td = 0, 0, TANK[2], TANK[3]
    k.plane((0, 0, 7.4), tw, td, WATER)
    for i in range(6):
        e = 1.0 + i * 1.1
        z = 7.0 + i * 0.45
        for s in (-1, 1):
            k.box((0, s * (td / 2 + e), z), (tw + 2 * e + 1.1, 1.1, 2.0), SAND)
            k.box((s * (tw / 2 + e), 0, z), (1.1, td + 2 * e, 2.0), SAND)
    for (x, y) in ((tw / 2 + 7, td / 2 + 7), (-tw / 2 - 7, td / 2 + 7), (tw / 2 + 7, -td / 2 - 7), (-tw / 2 - 7, -td / 2 - 7)):
        kiosk(k, x, y, 9.3, 4.0)


def akhada_piece(k, rng):
    k.cyl((0, 0, 0.2), 22, 22, 0.8, SAND, 40)
    k.cyl((0, 0, 0.62), 18, 18, 0.1, GROUND, 40)
    for i in range(16):
        a = 2 * math.pi * i / 16
        k.box((20 * math.cos(a), 20 * math.sin(a), 1.8), (0.25, 0.25, 2.6), WOOD)


# ------------------------------------------------------------------ nature and countryside
def khejri(k, rng, h=7.0, m=KHEJ):
    top = Vector((rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), h * 0.42))
    mid = Vector((top.x * 0.4 + rng.uniform(-0.2, 0.2), top.y * 0.4, h * 0.22))
    k.limb((0, 0, -0.3), mid, h * 0.05, h * 0.042, BARK, 7)
    k.limb(mid, top, h * 0.042, h * 0.032, BARK, 7)
    for i in range(5):
        a = 2 * math.pi * i / 5 + rng.uniform(-0.4, 0.4)
        L = h * rng.uniform(0.28, 0.42)
        tip = top + Vector((math.cos(a) * L, math.sin(a) * L, h * rng.uniform(0.18, 0.4)))
        k.limb(top, tip, h * 0.022, h * 0.008, BARK, 5)
        for _ in range(3):
            c = tip + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.2, 0.4))) * h * 0.12
            k.blob(c, h * rng.uniform(0.11, 0.17), m, 1, 0.3, 0.55, rng)


def babul(k, rng, h=8.0):
    top = Vector((rng.uniform(-0.8, 0.8), rng.uniform(-0.8, 0.8), h * 0.6))
    k.limb((0, 0, -0.3), top, h * 0.045, h * 0.03, BARK, 7)
    for i in range(4):
        a = 2 * math.pi * i / 4 + rng.uniform(-0.3, 0.3)
        tip = top + Vector((math.cos(a) * h * 0.3, math.sin(a) * h * 0.3, h * 0.2))
        k.limb(top, tip, h * 0.02, h * 0.01, BARK, 5)
    for i in range(7):
        a = rng.uniform(0, 2 * math.pi)
        rr = rng.uniform(0, h * 0.3)
        k.blob(top + Vector((math.cos(a) * rr, math.sin(a) * rr, h * 0.3)), h * rng.uniform(0.16, 0.24), FOL, 1, 0.25, 0.32, rng)


def shrub(k, rng, s=1.0):
    for _ in range(4):
        k.blob((rng.uniform(-0.8, 0.8) * s, rng.uniform(-0.8, 0.8) * s, 0.4 * s), s * rng.uniform(0.6, 1.0), rng.choice((KHEJ, FOL, MOSS)), 1, 0.3, 0.7, rng)


def rock(k, rng, s=1.0):
    k.blob((0, 0, 0.1 * s), s, ROCK, 2, 0.32, rng.uniform(0.45, 0.8), rng)
    k.blob((s * 0.6, s * 0.3, 0.05 * s), s * 0.6, ROCK, 1, 0.3, 0.6, rng)


def dead_tree(k, rng, h=6.0):
    k.limb((0, 0, -0.3), (0.3, 0.1, h * 0.5), h * 0.05, h * 0.035, BARK, 7)
    top = Vector((0.3, 0.1, h * 0.5))
    for i in range(4):
        a = 2 * math.pi * i / 4 + rng.uniform(-0.5, 0.5)
        tip = top + Vector((math.cos(a) * h * 0.35, math.sin(a) * h * 0.35, h * rng.uniform(0.2, 0.5)))
        k.limb(top, tip, h * 0.025, h * 0.006, BARK, 5)


def hut(k, rng):
    k.cyl((0, 0, 1.0), 2.6, 2.5, 2.4, GROUND, 14)
    k.cyl((0, 0, 3.4), 3.4, 0.08, 2.6, THATCH, 14)
    k.box((0, -2.5, 0.95), (0.9, 0.3, 1.7), WOOD)


def pen(k, rng, r=13.0):
    n = 28
    pts = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    for i, (x, y) in enumerate(pts):
        k.box((x, y, 0.6), (0.15, 0.15, 1.6), WOOD)
        if i != 0:
            x2, y2 = pts[(i + 1) % n]
            k.limb((x, y, 1.0), (x2, y2, 1.0), 0.05, 0.05, WOOD, 4)


def cow(k, rng, mat=COW, graze=False):
    body_r = Matrix.Rotation(math.pi / 2, 4, "X")
    k.cyl((0, 0.05, 1.15), 0.42, 0.40, 1.8, mat, 10, body_r)
    k.blob((0, -0.62, 1.62), 0.26, mat, 1, 0.05, 1.0, rng)           # zebu hump
    k.box((0, -0.85, 0.9), (0.2, 0.3, 0.45), mat)                    # dewlap
    hz = 0.55 if graze else 1.42
    hy = -1.35 if graze else -1.25
    k.limb((0, -0.85, 1.25), (0, hy + 0.15, hz + 0.1), 0.2, 0.15, mat, 8)
    k.box((0, hy, hz), (0.3, 0.55, 0.3), mat)
    for e in (-1, 1):
        k.limb((e * 0.1, hy + 0.15, hz + 0.15), (e * 0.32, hy + 0.2, hz + 0.5), 0.04, 0.01, BARK, 5)
        k.box((e * 0.2, hy + 0.2, hz + 0.05), (0.18, 0.08, 0.1), mat)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl((sx * 0.22, sy * 0.68, 0.5), 0.08, 0.06, 1.0, mat, 6)
    k.limb((0, 0.95, 1.3), (0, 1.05, 0.45), 0.03, 0.02, mat, 4)


def shami_tree(k, rng):
    """Hero Sami: thick gnarled trunk, gigantic spreading thorny limbs, small-leaf clumps, wrapped bundle high in a fork."""
    k.cyl((0, 0, 0.3), 1.6, 0.9, 1.6, BARK, 12)
    pts = [Vector((0, 0, -0.5)), Vector((0.3, -0.2, 1.8)), Vector((0.1, 0.25, 3.2)), Vector((0.5, 0.1, 4.3))]
    rads = [0.95, 0.85, 0.75, 0.7]
    for a, b, ra, rb in zip(pts, pts[1:], rads, rads[1:]):
        k.limb(a, b, ra, rb, BARK, 12)
        k.blob(b, rb * 1.15, BARK, 1, 0.15, 1.0, rng)
    fork = pts[-1]
    bundle_done = False
    thorn_rot = []
    for i in range(6):
        a = 2 * math.pi * i / 6 + rng.uniform(-0.3, 0.3)
        reach = rng.uniform(6.5, 9.5)
        rise = rng.uniform(3.5, 9.0)
        p = fork.copy()
        r = 0.55
        segs = []
        for s in range(4):
            t = (s + 1) / 4
            q = fork + Vector((math.cos(a) * reach * t, math.sin(a) * reach * t, rise * (t ** 0.8))) \
                + Vector((rng.uniform(-0.7, 0.7), rng.uniform(-0.7, 0.7), rng.uniform(-0.6, 0.6)))
            k.limb(p, q, r, r * 0.75, BARK, 9)
            k.blob(q, r * 0.8, BARK, 1, 0.1, 1.0, rng)
            segs.append((p, q))
            p, r = q, r * 0.75
        if not bundle_done and i == 1:                                # the wrapped bundle, lashed under a limb
            p0, q0 = segs[1]
            d = (q0 - p0).normalized()
            c = p0 + (q0 - p0) * 0.5 - Vector((0, 0, 0.45))
            rot = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
            k.cyl(c, 0.34, 0.3, 2.4, CLOTH, 10, rot)
            for u in (-0.9, -0.3, 0.3, 0.9):
                k.cyl(c + d * u, 0.37, 0.37, 0.08, WOOD, 10, rot)
                k.limb(c + d * u + Vector((0, 0, 0.3)), c + d * u + Vector((0, 0, 0.75)), 0.025, 0.025, WOOD, 4)
            bundle_done = True
        for (p0, q0) in segs[1:]:
            for _ in range(2):
                b0 = p0 + (q0 - p0) * rng.uniform(0.2, 0.9)
                dirv = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.2, 0.9))).normalized()
                b1 = b0 + dirv * rng.uniform(1.8, 3.6)
                k.limb(b0, b1, 0.14, 0.04, BARK, 6)
                for tt in range(6):                                   # thorns
                    tp = b0 + (b1 - b0) * (0.15 + 0.14 * tt)
                    td_ = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))).normalized()
                    k.limb(tp, tp + td_ * 0.18, 0.025, 0.003, BARK, 3)
                for _ in range(4):
                    c = b1 + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.3, 0.6))) * 1.1
                    k.blob(c, rng.uniform(0.55, 1.05), SHAMI, 2, 0.35, 0.5, rng)
        for _ in range(5):
            c = p + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.2, 0.7))) * 1.4
            k.blob(c, rng.uniform(0.7, 1.2), SHAMI, 2, 0.35, 0.5, rng)
    # roots
    for i in range(7):
        a = 2 * math.pi * i / 7 + rng.uniform(-0.2, 0.2)
        k.limb((0, 0, 0.6), (math.cos(a) * 2.8, math.sin(a) * 2.8, -0.2), 0.35, 0.08, BARK, 6)


def pyre_platform(k, rng):
    k.box((0, 0, 0.0), (3.4, 2.2, 0.9), SAND)
    k.box((0, 0, 0.47), (3.0, 1.8, 0.05), ASH)
    for i in range(5):
        k.blob((rng.uniform(-1.3, 1.3), rng.uniform(-0.8, 0.8), 0.55), rng.uniform(0.1, 0.22), ASH, 1, 0.3, 0.4, rng)


def far_ring(k, rng):
    na, rs = 240, [2900, 3400, 4000, 4700, 5500, 6400, 7400, 8500, 9700, 11000]
    vs = []
    for j, r in enumerate(rs):
        row = []
        for i in range(na):
            a = 2 * math.pi * i / na
            x, y = r * math.cos(a), r * math.sin(a)
            prof = smooth(2900, 4800, r) * (1 - 0.5 * smooth(8000, 11000, r))
            z = -90 + prof * (180 + 520 * ridged(x, y, 2600, 4)) * (0.7 + 0.5 * nz(x, y, 5000, 8.8))
            if j == len(rs) - 1:
                z = -20
            row.append(k.bm.verts.new((x, y, z)))
        vs.append(row)
    for j in range(len(rs) - 1):
        for i in range(na):
            i2 = (i + 1) % na
            k.bm.faces.new((vs[j][i], vs[j][i2], vs[j + 1][i2], vs[j + 1][i])).material_index = MOSS
    k.open_surface = True


# ------------------------------------------------------------------ build
def build_terrain():
    n = TER_RES
    step = TER_SIZE / n
    zs = [[height(-TER_SIZE / 2 + i * step, -TER_SIZE / 2 + j * step) for i in range(n + 1)] for j in range(n + 1)]
    verts, cols = [], []
    for j in range(n + 1):
        for i in range(n + 1):
            x, y, z = -TER_SIZE / 2 + i * step, -TER_SIZE / 2 + j * step, zs[j][i]
            dzx = (zs[j][min(n, i + 1)] - zs[j][max(0, i - 1)]) / (2 * step)
            dzy = (zs[min(n, j + 1)][i] - zs[max(0, j - 1)][i]) / (2 * step)
            verts.append((x, y, z))
            cols.extend((*ground_rgb(x, y, z, math.hypot(dzx, dzy)), 1.0))
    faces = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
    me = bpy.data.meshes.new("terrain")
    me.from_pydata(verts, [], faces)
    me.update()
    ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    ca.data.foreach_set("color", cols)
    me.materials.append(bpy.data.materials["MAT_Terrain"])
    me.shade_smooth()
    ob = bpy.data.objects.new("Terrain", me)
    return ob, sum(len(p.vertices) - 2 for p in me.polygons)


def terrain_material():
    src = bpy.data.materials["MAT_Ground"]
    m = src.copy()
    m.name = "MAT_Terrain"
    N, L = m.node_tree.nodes, m.node_tree.links
    ramp = next(nd for nd in N if nd.type == "VALTORGB")
    pb = next(nd for nd in N if nd.type == "BSDF_PRINCIPLED")
    ramp.color_ramp.elements[0].color = (0.78, 0.78, 0.78, 1)
    ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1)
    at = N.new("ShaderNodeAttribute")
    at.attribute_name = "Col"
    mix = N.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = 1.0
    L.new(ramp.outputs["Color"], mix.inputs[6])
    L.new(at.outputs["Color"], mix.inputs[7])
    L.new(mix.outputs[2], pb.inputs["Base Color"])
    return m


def lamp_material():
    m = bpy.data.materials.get("MAT_Lamp") or bpy.data.materials.new("MAT_Lamp")
    m.use_nodes = True
    N = m.node_tree.nodes
    N.clear()
    o = N.new("ShaderNodeOutputMaterial")
    e = N.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (1.0, 0.55, 0.15, 1)
    e.inputs["Strength"].default_value = 30.0
    m.node_tree.links.new(e.outputs[0], o.inputs[0])


def main():
    W = World("virata", seed=SEED)
    rng = W.rng
    HZ = (0.88, 0.80, 0.68)
    WL.materials(haze_rgb=HZ, haze_dist=6000.0, haze_max=0.72, haze_strength=1.0)
    terrain_material()
    lamp_material()

    def mk(name, fn, *a, **kw):
        k = Kit()
        fn(k, random.Random(sum(ord(c) * (i + 1) for i, c in enumerate(name)) + SEED), *a, **kw)
        W.piece(name, k)

    # kit
    mk("house_tall_p", house_tall, PLA)
    mk("house_tall_s", house_tall, SAND)
    mk("house_tall3_p", house_tall, PLA, 6.5, 6.5, 10.5, 3, True)
    mk("house_low_p", house_low, PLA)
    mk("house_low_s", house_low, SAND, 8.0, 7.0)
    mk("house_court_p", house_court, PLA)
    mk("house_court_s", house_court, SAND, 12.0)
    mk("palace", palace)
    mk("council_hall", council_hall)
    mk("dance_hall", dance_hall)
    mk("royal_kitchen", kitchen)
    mk("zenana", zenana)
    mk("wall_seg", wall_seg)
    mk("bastion", bastion_piece)
    mk("bastion_watch", bastion_piece, True)
    mk("gatehouse", gatehouse)
    mk("tank", tank_piece)
    mk("akhada", akhada_piece)
    for i in range(3):
        mk(f"khejri_{i}", khejri, 6.0 + 1.5 * i)
    mk("babul", babul, 8.0)
    mk("neem_0", lambda k, r: WL.tree(k, 0, 0, 0, 11.0, r, 1.0, FOL))
    mk("neem_1", lambda k, r: WL.tree(k, 0, 0, 0, 14.0, r, 1.1, FOL))
    mk("banyan", lambda k, r: WL.tree(k, 0, 0, 0, 22.0, r, 1.3, FOL, True))
    for i in range(2):
        mk(f"shrub_{i}", shrub, 1.0 + 0.4 * i)
    for i in range(3):
        mk(f"rock_{i}", rock, 1.0 + 0.5 * i)
    mk("dead_tree", dead_tree)
    mk("hut", hut)
    mk("pen", pen)
    mk("cow_cream", cow, COW)
    mk("cow_cream_graze", cow, COW, True)
    mk("cow_tan_graze", cow, COWT, True)
    mk("cow_dark", cow, COWD)
    mk("shami_hero", shami_tree)
    mk("pyre_platform", pyre_platform)
    mk("far_ridges", far_ring)

    ter, ter_tris = build_terrain()
    W.col.objects.link(ter)
    H = height

    # ---------------- outer wall, bastions, gates
    gates = {"S": (0.0, WY0, 0.0), "N": (NGATE[0], WY1, 180.0), "E": (WX1, 0.0, 90.0)}
    sides = [((WX0, WY0), (WX1, WY0), 0.0, "S"), ((WX1, WY0), (WX1, WY1), 90.0, "E"),
             ((WX1, WY1), (WX0, WY1), 180.0, "N"), ((WX0, WY1), (WX0, WY0), 270.0, None)]
    for (a, b, yaw, gk) in sides:
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        n = int(L / 40)
        segL = L / n
        for i in range(n):
            cx, cy = a[0] + ux * segL * (i + 0.5), a[1] + uy * segL * (i + 0.5)
            if gk:
                gx, gy, _ = gates[gk]
                if math.hypot(cx - gx, cy - gy) < 22:
                    continue
            z = min(H(cx, cy), H(cx - ux * 20, cy - uy * 20), H(cx + ux * 20, cy + uy * 20)) - 0.6
            W.put("wall_seg", cx, cy, z, yaw, s=1.0)
        for i in range(0, n + 1, 3):
            bx, by = a[0] + ux * segL * i, a[1] + uy * segL * i
            if gk and math.hypot(bx - gates[gk][0], by - gates[gk][1]) < 30:
                continue
            W.put("bastion_watch" if i % 6 == 0 else "bastion", bx, by, H(bx, by) - 0.8, 0)
    for gx, gy, yaw in gates.values():
        W.put("gatehouse", gx, gy, H(gx, gy) - 0.5, yaw)

    # ---------------- inner compound and royal pieces
    cx0, cx1, cy0, cy1 = CMP
    for (a, b, yaw) in (((cx0, cy0), (cx1, cy0), 0.0), ((cx1, cy0), (cx1, cy1), 90.0), ((cx1, cy1), (cx0, cy1), 180.0), ((cx0, cy1), (cx0, cy0), 270.0)):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        n = int(L / 22)
        segL = L / n
        for i in range(n):
            x, y = a[0] + ux * segL * (i + 0.5), a[1] + uy * segL * (i + 0.5)
            if yaw == 0.0 and abs(x - PAL[0]) < 14:
                continue
            W.put("wall_seg", x, y, H(x, y) - 2.2, yaw, s=0.55)
    W.put("gatehouse", PAL[0], cy0, H(PAL[0], cy0) - 0.5, 0, s=0.7)
    W.put("palace", PAL[0], PAL[1], H(*PAL) - 1.0, 0)
    W.put("council_hall", COUNCIL[0], COUNCIL[1], H(*COUNCIL) - 0.2, 0)
    W.put("dance_hall", DANCE[0], DANCE[1], H(*DANCE) - 0.2, 0)
    W.put("royal_kitchen", KITCH[0], KITCH[1], H(*KITCH) - 0.2, 0)
    W.put("zenana", ZENANA[0], ZENANA[1], H(*ZENANA) - 0.3, 0)
    W.put("tank", TANK[0], TANK[1], 0.0, 0)
    W.put("akhada", AKHADA[0], AKHADA[1], H(*AKHADA) - 0.3, 0)
    W.put("banyan", BANYAN[0], BANYAN[1], H(*BANYAN) - 0.3, 40)

    busy = [  # (x0,x1,y0,y1) no houses
        (cx0 - 10, cx1 + 10, cy0 - 10, cy1 + 10),
        (TANK[0] - TANK[2] / 2 - 16, TANK[0] + TANK[2] / 2 + 16, TANK[1] - TANK[3] / 2 - 16, TANK[1] + TANK[3] / 2 + 16),
        (AKHADA[0] - 28, AKHADA[0] + 28, AKHADA[1] - 28, AKHADA[1] + 28),
        (-14, 14, WY0, cy0), (NGATE[0] - 14, NGATE[0] + 14, cy1 - 40, WY1), (WX1 - 60, WX1, -14, 14),
        (WX0, WX1, -112, -96), (-120, 260, 0, 40),
    ]

    def free(x, y):
        return not any(a <= x <= b and c <= y <= d for (a, b, c, d) in busy)

    houses = ["house_tall_p"] * 4 + ["house_tall_s"] * 2 + ["house_tall3_p"] * 2 + ["house_low_p"] * 4 + ["house_low_s"] * 2 + ["house_court_p"] * 2 + ["house_court_s"]
    n_house = 0
    gs = 15.5
    y = WY0 + 16
    while y < WY1 - 14:
        x = WX0 + 16
        while x < WX1 - 14:
            lane = (abs((x - WX0) % 78 - 39) < 3.2) or (abs((y - WY0) % 62 - 31) < 3.2)
            if not lane and free(x, y) and rng.random() < 0.93:
                px, py = x + rng.uniform(-1.2, 1.2), y + rng.uniform(-1.2, 1.2)
                nm = rng.choice(houses)
                yaw = rng.choice((0, 0, 90, 180, 270))
                W.put(nm, px, py, H(px, py) - 0.2, yaw + rng.uniform(-2, 2), rng.uniform(0.85, 1.1))
                n_house += 1
            x += gs
        y += gs
    # trees in the compound gardens and around the tank
    for _ in range(260):
        x, y = rng.uniform(WX0 + 15, WX1 - 15), rng.uniform(WY0 + 15, WY1 - 15)
        inside = cx0 + 4 < x < cx1 - 4 and cy0 + 4 < y < cy1 - 4
        royal = any(abs(x - p[0]) < w and abs(y - p[1]) < d for p, w, d in ((PAL, 62, 48), (COUNCIL, 26, 22), (DANCE, 27, 20), (KITCH, 32, 34), (ZENANA, 36, 25)))
        near_tank = abs(x - TANK[0]) < TANK[2] / 2 + 15 and abs(y - TANK[1]) < TANK[3] / 2 + 15 and not (abs(x - TANK[0]) < TANK[2] / 2 + 8 and abs(y - TANK[1]) < TANK[3] / 2 + 8)
        if (inside and not royal) or near_tank:
            W.put(rng.choice(("neem_0", "neem_1", "babul")), x, y, H(x, y) - 0.3, rng.uniform(0, 360), rng.uniform(0.8, 1.15))

    # ---------------- cemetery plain and the Sami tree
    W.put("shami_hero", SHAMI_P[0], SHAMI_P[1], H(*SHAMI_P) - 0.4, 20, 1.3)
    for _ in range(14):
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(40, 170)
        x, y = SHAMI_P[0] + math.cos(a) * r, SHAMI_P[1] + math.sin(a) * r
        if road_dist(x, y) > 12:
            W.put("pyre_platform", x, y, H(x, y) - 0.2, rng.uniform(0, 360))
    for _ in range(140):
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(18, 260)
        x, y = SHAMI_P[0] + math.cos(a) * r, SHAMI_P[1] + math.sin(a) * r
        W.put(rng.choice(("rock_0", "rock_0", "rock_1")), x, y, H(x, y) - 0.2, rng.uniform(0, 360), rng.uniform(0.3, 0.9))
    for _ in range(6):
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(70, 220)
        x, y = SHAMI_P[0] + math.cos(a) * r, SHAMI_P[1] + math.sin(a) * r
        W.put("dead_tree", x, y, H(x, y) - 0.2, rng.uniform(0, 360), rng.uniform(0.8, 1.3))
    # crags on the peak
    for _ in range(450):
        a, r = rng.uniform(0, 2 * math.pi), abs(rng.gauss(0, 240))
        x, y = PEAK[0] + math.cos(a) * r, PEAK[1] + math.sin(a) * r
        W.put(rng.choice(("rock_1", "rock_2", "rock_2")), x, y, H(x, y) - 1.0, rng.uniform(0, 360), rng.uniform(0.8, 3.0))

    # ---------------- countryside: hamlets, herds, trees, shrubs, rocks
    def open_ground(x, y, clear_roads=14, clear_shami=45):
        if abs(x) > 2850 or abs(y) > 2850:
            return False
        if rect_dist(x, y, WX0, WX1, WY0, WY1) < 45:
            return False
        if math.hypot(x - SHAMI_P[0], y - SHAMI_P[1]) < clear_shami:
            return False
        return road_dist(x, y) > clear_roads

    def slope(x, y):
        return math.hypot(H(x + 4, y) - H(x - 4, y), H(x, y + 4) - H(x, y - 4)) / 8

    hamlets = []
    while len(hamlets) < 9:
        x, y = rng.uniform(-1500, 1500), rng.uniform(-1300, 1700)
        if open_ground(x, y, 40) and valley_ring(x, y) < 0.1 and rect_dist(x, y, WX0, WX1, WY0, WY1) > 250 and math.hypot(x - SHAMI_P[0], y - SHAMI_P[1]) > 350:
            hamlets.append((x, y))
    for hx, hy in hamlets:
        for _ in range(rng.randint(9, 16)):
            x, y = hx + rng.gauss(0, 30), hy + rng.gauss(0, 30)
            W.put("hut", x, y, H(x, y) - 0.2, rng.uniform(0, 360), rng.uniform(0.85, 1.15))
        for _ in range(2):
            x, y = hx + rng.uniform(-70, 70), hy + rng.uniform(-70, 70)
            W.put("pen", x, y, H(x, y) - 0.2, rng.uniform(0, 360), rng.uniform(0.9, 1.4))
        for _ in range(6):
            x, y = hx + rng.gauss(0, 45), hy + rng.gauss(0, 45)
            W.put(rng.choice(("neem_0", "neem_1")), x, y, H(x, y) - 0.3, rng.uniform(0, 360), rng.uniform(0.8, 1.2))

    herd_c = [(330.0, 1200.0), (40.0, 1260.0), (-320.0, 900.0), (720.0, 820.0), (-40.0, 1000.0)]
    while len(herd_c) < 32:
        x, y = rng.uniform(-1600, 1800), rng.uniform(-600, 1900)
        if open_ground(x, y, 30) and valley_ring(x, y) < 0.2 and field_mask(x, y) < 0.2 and rect_dist(x, y, WX0, WX1, WY0, WY1) > 200 \
                and math.hypot(x - SHAMI_P[0], y - SHAMI_P[1]) > 160 and math.hypot(x - PEAK[0], y - PEAK[1]) > 320:
            herd_c.append((x, y))
    cows = ["cow_cream"] * 3 + ["cow_cream_graze"] * 4 + ["cow_tan_graze"] * 2 + ["cow_dark"]
    n_cattle = 0
    for (hx, hy) in herd_c:
        nh = rng.randint(35, 85)
        spread = rng.uniform(18, 45)
        head = rng.uniform(0, 360)
        for _ in range(nh):
            x, y = hx + rng.gauss(0, spread), hy + rng.gauss(0, spread * 0.7)
            if road_dist(x, y) < 5 or slope(x, y) > 0.35:
                continue
            W.put(rng.choice(cows), x, y, H(x, y) - 0.05, head + rng.gauss(0, 50), rng.uniform(0.9, 1.08))
            n_cattle += 1

    n_tree = 0
    tries = 0
    while n_tree < 3200 and tries < 40000:
        tries += 1
        x, y = rng.uniform(-2850, 2850), rng.uniform(-2850, 2850)
        if not open_ground(x, y) or math.hypot(x - SHAMI_P[0], y - SHAMI_P[1]) < 220:
            continue
        ring = valley_ring(x, y)
        s = slope(x, y)
        if s > 0.7:
            continue
        fm = field_mask(x, y)
        dens = 0.35 + 0.5 * ring - 0.25 * fm + 0.3 * max(0.0, nz(x, y, 400, 9.1))
        if rng.random() > dens:
            continue
        if ring > 0.3:
            nm = rng.choice(("khejri_0", "khejri_1", "babul", "khejri_0"))
        elif fm > 0.3 or road_dist(x, y) < 40:
            nm = rng.choice(("neem_0", "neem_1", "khejri_2", "babul"))
        else:
            nm = rng.choice(("khejri_0", "khejri_1", "khejri_2", "babul", "neem_0"))
        W.put(nm, x, y, H(x, y) - 0.3, rng.uniform(0, 360), rng.uniform(0.75, 1.25))
        n_tree += 1
    n_shrub = 0
    tries = 0
    while n_shrub < 2600 and tries < 30000:
        tries += 1
        x, y = (rng.uniform(-2850, 2850), rng.uniform(-2850, 2850)) if n_shrub % 6 else (SHAMI_P[0] + rng.uniform(-250, 250), SHAMI_P[1] + rng.uniform(-250, 250))
        if not open_ground(x, y, 8, 14) or field_mask(x, y) > 0.4:
            continue
        W.put(rng.choice(("shrub_0", "shrub_1")), x, y, H(x, y) - 0.2, rng.uniform(0, 360), rng.uniform(0.6, 1.4))
        n_shrub += 1
    n_rock = 0
    tries = 0
    while n_rock < 1200 and tries < 30000:
        tries += 1
        x, y = rng.uniform(-2850, 2850), rng.uniform(-2850, 2850)
        if valley_ring(x, y) < 0.35 and slope(x, y) < 0.3:
            continue
        if not open_ground(x, y):
            continue
        W.put(rng.choice(("rock_0", "rock_1", "rock_2")), x, y, H(x, y) - 0.8, rng.uniform(0, 360), rng.uniform(1.5, 6.0))
        n_rock += 1
    W.put("far_ridges", 0, 0, 0, 0)

    # ---------------- sky, cameras
    W.sky(23.0, 238.0, zenith=(0.16, 0.32, 0.68), horizon=(0.86, 0.78, 0.66), glow=(1.0, 0.80, 0.55), glow_power=12.0,
          glow_strength=0.5, ground=(0.5, 0.42, 0.33), sun_strength=3.2, sun_rgb=(1.0, 0.90, 0.74), curve=0.5)
    cams = {
        "wide": ((-760.0, -1180.0, 210.0), (140.0, 520.0, 30.0), 24),
        "shami": ((174.0, 1043.0, 1.8), (214.0, 1100.0, 9.5), 22),
    }
    cam_objs = {}
    for nm, (loc, tgt, lens) in cams.items():
        loc = (loc[0], loc[1], H(loc[0], loc[1]) + loc[2])        # heights are above local ground
        tgt = (tgt[0], tgt[1], H(tgt[0], tgt[1]) + tgt[2])
        cams[nm] = (loc, tgt, lens)
        co = W.camera(loc, tgt, lens)
        co.name = f"CAM_{nm}"
        cam_objs[nm] = co

    build_s = time.time() - T0
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "virata.blend"), compress=True)

    # ---------------- index
    def tris(me):
        return sum(len(p.vertices) - 2 for p in me.polygons)
    counts = {}
    for row in W.layout:
        counts[row["piece"]] = counts.get(row["piece"], 0) + 1
    pieces = [{"name": n_, "tris": tris(me), "instances": counts.get(n_, 0)} for n_, me in W.meshes.items()]
    uniq = sum(p["tris"] for p in pieces) + ter_tris
    inst = sum(p["tris"] * p["instances"] for p in pieces) + ter_tris
    index = {
        "world": "L_Virata", "slug": "virata", "name": "L_Virata: the Matsya capital", "nb3": "World 17 (MTS)",
        "episode": "s4e15_the_year_in_disguise", "seed": SEED,
        "terrain_size_m": TER_SIZE, "terrain_res": TER_RES, "terrain_tris": ter_tris, "far_ridges_radius_m": 11000,
        "instance_count": len(W.layout), "houses": n_house, "cattle": n_cattle, "trees_countryside": n_tree,
        "shrubs": n_shrub, "hill_rocks": n_rock, "herds": len(herd_c), "hamlets": len(hamlets),
        "unique_tris": uniq, "instanced_tris": inst, "pieces": pieces,
        "landmarks": {"palace": PAL, "council_hall": COUNCIL, "dance_hall": DANCE, "royal_kitchen": KITCH, "zenana": ZENANA,
                      "north_gate": NGATE, "banyan_by_wall": BANYAN, "shami_tree": SHAMI_P, "rock_peak": PEAK,
                      "outer_wall": [WX0, WX1, WY0, WY1]},
        "cameras": {k_: {"loc": v[0], "target": v[1], "lens": v[2]} for k_, v in cams.items()},
        "build_seconds": round(build_s, 1), "render_seconds": None,
        "blend": os.path.join(OUT, "virata.blend"),
    }
    print(f"[virata] instances={len(W.layout)} houses={n_house} cattle={n_cattle} trees={n_tree} uniq_tris={uniq} inst_tris={inst} build={build_s:.1f}s", flush=True)

    if not NO_RENDER:
        t1 = time.time()
        sc = bpy.context.scene
        sc.render.engine = "CYCLES"
        sc.cycles.device = "CPU"
        sc.render.threads_mode = "FIXED"
        sc.render.threads = 1
        sc.cycles.samples = SAMPLES
        sc.cycles.use_adaptive_sampling = True
        sc.cycles.use_denoising = True
        try:
            sc.cycles.denoiser = "OPENIMAGEDENOISE"
        except Exception:
            pass
        sc.cycles.max_bounces = 4
        sc.cycles.diffuse_bounces = 2
        sc.cycles.glossy_bounces = 2
        sc.cycles.transparent_max_bounces = 4
        sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 960, 540, 100
        try:
            sc.view_settings.view_transform = "AgX"
        except Exception:
            pass
        for lk in ("AgX - Punchy", "Punchy", "AgX - Medium High Contrast"):
            try:
                sc.view_settings.look = lk
                break
            except Exception:
                continue
        sc.view_settings.exposure = -0.1
        try:
            sc.render.image_settings.media_type = "IMAGE"
        except Exception:
            pass
        sc.render.image_settings.file_format = "JPEG"
        sc.render.image_settings.quality = 85
        rdir = os.path.join(HERE, "renders")
        os.makedirs(rdir, exist_ok=True)
        for nm, co in cam_objs.items():
            sc.camera = co
            sc.render.filepath = os.path.join(rdir, f"Virata_{nm}")
            try:
                bpy.ops.render.render(write_still=True)
            except Exception as ex:  # denoiser missing
                print("render retry without denoise:", ex, flush=True)
                sc.cycles.use_denoising = False
                bpy.ops.render.render(write_still=True)
            print(f"[virata] rendered {nm} at {time.time() - t1:.1f}s", flush=True)
        index["render_seconds"] = round(time.time() - t1, 1)
    json.dump(index, open(os.path.join(HERE, "world_index.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
