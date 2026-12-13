#!/usr/bin/env python3
"""KNV: Kanva's hermitage on the Malini (Adi Parva, Sambhava section: Shakuntala and Dushyanta).

Usage (through the slot wrapper):
  mw_bpy.sh build_kanva_hermitage.py -- <out_dir> [--no-render] [--samples N]

<out_dir> is the folder for world_index.json and renders/ (normally this script's own folder).
The .blend is saved to /mnt/project-files/megaworlds/kanva_hermitage/kanva_hermitage.blend.

Layout (metres, Z up, Y north; origin = map centre):
  a 3.2 km terrain sheet; the Malini comes out of a Shivalik gorge in the north and winds south, widening into a
  braided, island-studded reach at the hermitage (y ~ 0). The ashrama clearing sits on the east bank at ASH:
  a ring of leaf huts round a central fire altar, a fire altar before each hut, river steps, a deer lawn,
  Shakuntala's flower garden fed by a water channel from the river, a lotus pond, a swing bower and a mango orchard.
  The hunting trail comes up from the bare "herbless plain" in the south-east through the flowering forest;
  Dushyanta's empty chariot stands where the trail enters the forest. Foothills rise behind; painted far ranges
  and a pale snow line close the north. Every plant, hut and animal is a linked duplicate of one kit mesh.
"""
import json
import math
import os
import random
import sys
import time

import bpy  # noqa: E402  (bpy first: bmesh/mathutils load with it)
import bmesh  # noqa: F401,E402
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "world", "cities"))
import worldlib as wl  # noqa: E402

SLUG = "kanva_hermitage"
BLEND_DIR = "/mnt/project-files/megaworlds/kanva_hermitage"

# ---- extra material slots (appended after worldlib.SLOTS on every kit mesh) ----
EXTRA = {
    "MAT_FlowerPink": ((0.82, 0.30, 0.40), 0.6, 0.0, 0.25, 0.3),
    "MAT_FlowerOrange": ((0.95, 0.30, 0.04), 0.6, 0.0, 0.25, 0.3),
    "MAT_FlowerYellow": ((0.98, 0.66, 0.08), 0.6, 0.0, 0.2, 0.3),
    "MAT_Blossom": ((0.90, 0.82, 0.62), 0.7, 0.0, 0.15, 0.3),
    "MAT_Thatch": ((0.48, 0.33, 0.14), 0.95, 0.0, 0.25, 0.6),
    "MAT_Clay": ((0.52, 0.33, 0.20), 0.9, 0.0, 0.2, 0.3),
    "MAT_Brick": ((0.42, 0.16, 0.08), 0.9, 0.0, 0.2, 0.4),
    "MAT_Deer": ((0.50, 0.28, 0.12), 0.8, 0.0, 0.15, 0.1),
    "MAT_Sand": ((0.36, 0.33, 0.21), 0.95, 0.0, 0.2, 0.3),
    "MAT_FarRidge": ((0.16, 0.26, 0.20), 0.9, 0.0, 0.2, 0.2),
    "MAT_Snow": ((0.85, 0.88, 0.92), 0.6, 0.0, 0.1, 0.1),
    "MAT_LeafLight": ((0.16, 0.34, 0.08), 0.6, 0.0, 0.3, 0.4),
}
for k_, v_ in EXTRA.items():
    wl.LOOK[k_] = v_
ALL_SLOTS = wl.SLOTS + list(EXTRA)
M = {n.replace("MAT_", "").upper(): i for i, n in enumerate(ALL_SLOTS)}
M["FIRE"] = len(ALL_SLOTS)  # appended last

WATER_Z = 0.0
FLAT_Z = 2.0
SIZE = 3200.0
RES = 300


# ------------------------------------------------------------------ river and terrain
def river_x(y):
    return -60 + 140 * math.sin(y / 420.0) + 45 * math.sin(y / 160.0 + 0.7)


def river_w(y):
    return 62 + 55 * math.exp(-(y / 380.0) ** 2)


ASH = (river_x(0) + river_w(0) / 2 + 72, 0.0)  # ashrama centre, east bank


def sstep(a, b, t):
    t = max(0.0, min(1.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


rng_isl = random.Random(31)
ISLANDS = []
for i in range(14):
    yy = rng_isl.uniform(-650, 650)
    off = rng_isl.uniform(-0.22, 0.22) * river_w(yy)
    ISLANDS.append((river_x(yy) + off, yy, rng_isl.uniform(9, 20), rng_isl.uniform(30, 75)))

# hunting trail polyline: from the herbless plain (south-east) to the ashrama gate
TRAIL = [(ASH[0] + 560, -1350), (ASH[0] + 470, -980), (ASH[0] + 300, -720), (ASH[0] + 240, -470),
         (ASH[0] + 120, -260), (ASH[0] + 30, -120)]


def seg_dist(px, py, a, b):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def trail_d(x, y):
    return min(seg_dist(x, y, TRAIL[i], TRAIL[i + 1]) for i in range(len(TRAIL) - 1))


def island_h(x, y):
    h = -9.0
    for ix, iy, rw, rl in ISLANDS:
        f = ((x - ix) / rw) ** 2 + ((y - iy) / rl) ** 2
        if f < 1.6:
            h = max(h, 0.9 - 2.8 * f)
    return h


def plain_f(y):
    return sstep(-950, -1150, y)  # 1 on the herbless plain in the far south


def hill_h(x, y):
    d = abs(x - river_x(y))
    gorge = sstep(70, 420, d)
    north = sstep(300, 1500, y) * (230 + 140 * math.sin(x * 0.0037 + 1.0)) * (0.75 + 0.25 * math.sin(x * 0.011) * math.cos(y * 0.009))
    sides = sstep(950, 1600, abs(x - river_x(y))) * (70 + 30 * math.sin(y * 0.006))
    rid = 14 * math.sin(x * 0.021 + y * 0.013) * sstep(300, 900, y)
    return (north + rid) * gorge + sides * (1 - plain_f(y))


def ground_z(x, y):
    base = FLAT_Z + 0.9 * math.sin(x * 0.013) * math.cos(y * 0.011) + 0.5 * math.sin(x * 0.041 + y * 0.027)
    a = math.hypot(x - ASH[0], y - ASH[1])
    base = base + (FLAT_Z - base) * sstep(190, 110, a)  # level clearing
    z = base + hill_h(x, y)
    d = abs(x - river_x(y)) - river_w(y) / 2
    if d < 28:
        bank = sstep(-14, 28, d)
        z = -2.4 + (z + 2.4) * bank
        z = max(z, island_h(x, y))
    return z


def kit_terrain(k):
    k.terrain(SIZE, RES, ground_z, M["GRASS"])
    for f in k.bm.faces:
        c = f.calc_center_median()
        d = abs(c.x - river_x(c.y)) - river_w(c.y) / 2
        if c.z < 0.9:
            f.material_index = M["SAND"]
        elif d < 14:
            f.material_index = M["MOSS"]
        elif plain_f(c.y) > 0.5 or trail_d(c.x, c.y) < 7:
            f.material_index = M["GROUND"]
        elif c.z > 120:
            f.material_index = M["MOSS"] if (int(c.x * 0.05) + int(c.y * 0.05)) % 3 else M["GRASS"]


def kit_water(k):
    k.plane((0, 0, WATER_Z), SIZE, SIZE, M["WATER"])


def kit_outer_ground(k):
    """Annulus beyond the sheet so the plains continue to the horizon."""
    n = 48
    r0, r1 = 1590.0, 16000.0
    inner = [k.bm.verts.new((r0 * math.cos(2 * math.pi * i / n), r0 * math.sin(2 * math.pi * i / n), 1.6)) for i in range(n)]
    outer = [k.bm.verts.new((r1 * math.cos(2 * math.pi * i / n), r1 * math.sin(2 * math.pi * i / n), 1.6)) for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        k.bm.faces.new((inner[i], inner[j], outer[j], outer[i])).material_index = M["GRASS"]
    k.open_surface = True


def kit_ridge(k, radius, a0, a1, hmin, hmax, seed, m, n=90, base=0.0):
    """A painted ridge ribbon on an arc (angles in degrees, 0 = north, clockwise)."""
    r = random.Random(seed)
    ph = [r.uniform(0, 6.28) for _ in range(4)]
    top, bot = [], []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        t = i / n
        h = hmin + (hmax - hmin) * (0.5 + 0.22 * math.sin(t * 9 + ph[0]) + 0.16 * math.sin(t * 23 + ph[1])
                                     + 0.08 * math.sin(t * 57 + ph[2]) + 0.04 * math.sin(t * 131 + ph[3]))
        rr = radius * (1 + 0.04 * math.sin(t * 7 + ph[1]))
        x, y = rr * math.sin(a), rr * math.cos(a)
        bot.append(k.bm.verts.new((x, y, -40.0)))
        top.append(k.bm.verts.new((x * 1.02, y * 1.02, base + h)))
    for i in range(n):
        k.bm.faces.new((bot[i], bot[i + 1], top[i + 1], top[i])).material_index = m
    k.open_surface = True


# ------------------------------------------------------------------ helpers
def prism_roof(k, cx, cy, z, w, d, h, m, over=0.6):
    """Gable roof: ridge along X, eaves overhanging."""
    W, D = w / 2 + over, d / 2 + over
    v = [k.bm.verts.new(p) for p in ((cx - W, cy - D, z), (cx + W, cy - D, z), (cx + W, cy + D, z), (cx - W, cy + D, z),
                                      (cx - W, cy, z + h), (cx + W, cy, z + h))]
    for f in ((v[0], v[1], v[5], v[4]), (v[2], v[3], v[4], v[5]), (v[0], v[4], v[3]), (v[1], v[2], v[5]),
              (v[0], v[3], v[2], v[1])):
        k.bm.faces.new(f).material_index = m


def flower_tree(k, rng, h, leaf, flower, n_fl, spread=1.0, sub=2, trunk=0.045):
    """worldlib tree + flower blobs on the crown surface."""
    wl.tree(k, 0, 0, 0, h, rng, spread, leaf)
    for _ in range(n_fl):
        a = rng.uniform(0, 2 * math.pi)
        rr = h * rng.uniform(0.2, 0.42) * spread
        c = (math.cos(a) * rr, math.sin(a) * rr, h * rng.uniform(0.62, 0.98))
        k.blob(c, h * rng.uniform(0.05, 0.09), flower, 1, 0.3, 0.8, rng)


# ------------------------------------------------------------------ plant kit
def kit_kadamba(k, seed):
    r = random.Random(seed)
    h = 24.0
    k.limb((0, 0, -0.5), (0, 0, h * 0.8), 0.55, 0.3, M["BARK"], 8)
    for tier, z in enumerate((0.42, 0.56, 0.7, 0.82)):
        nb = 5 - tier // 2
        L = h * (0.32 - tier * 0.05)
        for i in range(nb):
            a = 2 * math.pi * i / nb + r.uniform(-0.3, 0.3) + tier
            tip = (math.cos(a) * L, math.sin(a) * L, h * z + r.uniform(0.5, 1.5))
            k.limb((0, 0, h * z), tip, 0.22, 0.08, M["BARK"], 6)
            k.blob(tip, L * 0.55, M["FOLIAGE"], 2, 0.25, 0.45, r)
            for _ in range(3):
                c = (tip[0] + r.uniform(-2, 2), tip[1] + r.uniform(-2, 2), tip[2] + L * 0.25)
                k.blob(c, 0.55, M["FLOWERORANGE"], 1, 0.2, 1.0, r)
    k.blob((0, 0, h * 0.93), h * 0.14, M["FOLIAGE"], 2, 0.25, 0.6, r)


def kit_ashoka(k, seed):
    r = random.Random(seed)
    h = 9.0
    k.limb((0, 0, -0.3), (0, 0, h * 0.5), 0.2, 0.14, M["BARK"], 7)
    for i in range(7):
        z = h * (0.35 + 0.09 * i)
        rad = h * (0.24 - 0.022 * i)
        k.blob((r.uniform(-0.4, 0.4), r.uniform(-0.4, 0.4), z), rad, M["FOLIAGE"], 2, 0.2, 0.75, r)
    for _ in range(16):
        a = r.uniform(0, 2 * math.pi)
        z = h * r.uniform(0.38, 0.92)
        rad = h * (0.26 - 0.18 * (z / h - 0.35))
        col = M["FLOWERORANGE"] if r.random() < 0.6 else M["RED"]
        k.blob((math.cos(a) * rad, math.sin(a) * rad, z), 0.45, col, 1, 0.25, 0.9, r)


def kit_mango(k, seed):
    r = random.Random(seed)
    h = 12.0
    k.limb((0, 0, -0.4), (0, 0, h * 0.35), 0.4, 0.32, M["BARK"], 8)
    for i in range(5):
        a = 2 * math.pi * i / 5 + r.uniform(-0.3, 0.3)
        k.limb((0, 0, h * 0.33), (math.cos(a) * 3, math.sin(a) * 3, h * 0.55), 0.22, 0.12, M["BARK"], 6)
    for _ in range(12):
        a = r.uniform(0, 2 * math.pi)
        rr = r.uniform(0, h * 0.36)
        k.blob((math.cos(a) * rr, math.sin(a) * rr, h * r.uniform(0.55, 0.8)), h * r.uniform(0.17, 0.24), M["MALACHITE"], 2, 0.22, 0.75, r)
    for _ in range(22):
        a = r.uniform(0, 2 * math.pi)
        rr = r.uniform(h * 0.15, h * 0.48)
        k.blob((math.cos(a) * rr, math.sin(a) * rr, h * r.uniform(0.62, 0.95)), 0.5, M["BLOSSOM"], 1, 0.2, 1.4, r)


def kit_champaka(k, seed):
    r = random.Random(seed)
    flower_tree(k, r, 14.0, M["LEAFLIGHT"], M["FLOWERYELLOW"], 26, 0.8)


def kit_pinkbloom(k, seed):
    r = random.Random(seed)
    flower_tree(k, r, 13.0, M["FOLIAGE"], M["FLOWERPINK"], 34, 1.0)


def kit_sal(k, seed):
    r = random.Random(seed)
    h = 26.0
    k.limb((0, 0, -0.5), (0, 0, h * 0.75), 0.45, 0.25, M["BARK"], 8)
    for i in range(9):
        z = h * r.uniform(0.6, 0.95)
        a = r.uniform(0, 2 * math.pi)
        rr = r.uniform(0.5, 3.5)
        k.blob((math.cos(a) * rr, math.sin(a) * rr, z), r.uniform(2.6, 3.8), M["FOLIAGE"], 2, 0.25, 0.8, r)


def kit_far_tree(k, seed, flower=None):
    """Light tree for the hills and far belts (~150 tris)."""
    r = random.Random(seed)
    h = r.uniform(15, 20)
    k.cyl((0, 0, h * 0.3), 0.35, 0.25, h * 0.6, M["BARK"], 5)
    for i in range(3):
        c = (r.uniform(-2, 2), r.uniform(-2, 2), h * (0.6 + 0.12 * i))
        k.blob(c, h * (0.26 - 0.05 * i), M["FOLIAGE"] if i or flower is None else flower, 1, 0.2, 0.8, r)
    if flower is not None:
        k.blob((0, 0, h * 0.86), h * 0.14, flower, 1, 0.2, 0.8, r)


def kit_flower_bush(k, seed, col):
    r = random.Random(seed)
    for _ in range(4):
        k.blob((r.uniform(-0.6, 0.6), r.uniform(-0.6, 0.6), r.uniform(0.3, 0.7)), r.uniform(0.45, 0.7), M["LEAFLIGHT"], 1, 0.25, 0.8, r)
    for _ in range(10):
        a = r.uniform(0, 2 * math.pi)
        k.blob((math.cos(a) * 0.8, math.sin(a) * 0.8, r.uniform(0.6, 1.1)), 0.16, col, 1, 0.2, 1.0, r)


def kit_reeds(k, seed):
    r = random.Random(seed)
    for _ in range(26):
        x, y = r.uniform(-2, 2), r.uniform(-2, 2)
        h = r.uniform(1.4, 2.6)
        k.limb((x, y, -0.3), (x + r.uniform(-0.3, 0.3), y + r.uniform(-0.3, 0.3), h), 0.03, 0.01, M["MOSS"], 4)


def kit_creeper_carpet(k, seed):
    """Low flowering ground cover: fallen-petal carpet patch."""
    r = random.Random(seed)
    for _ in range(30):
        col = r.choice((M["FLOWERPINK"], M["FLOWERORANGE"], M["BLOSSOM"], M["FLOWERYELLOW"]))
        k.blob((r.uniform(-3, 3), r.uniform(-3, 3), 0.02), r.uniform(0.18, 0.35), col, 1, 0.3, 0.15, r)


# ------------------------------------------------------------------ hermitage kit
def kit_hut(k, w, d, wall_h, roof_h):
    k.box((0, 0, 0.25), (w + 1.6, d + 1.6, 0.9), M["CLAY"])          # clay plinth
    k.box((0, 0.0, 0.7 + wall_h / 2), (w, d, wall_h), M["CLAY"])      # wattle-and-daub walls
    k.box((0, -d / 2 - 0.02, 0.7 + 0.95), (1.0, 0.1, 1.9), M["WOOD"])  # doorway (front, -Y)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl((sx * (w / 2 + 0.7), sy * (d / 2 + 0.7), 0.7 + wall_h / 2), 0.09, 0.08, wall_h, M["WOOD"], 6)
    prism_roof(k, 0, 0, 0.7 + wall_h, w, d, roof_h, M["THATCH"], 0.9)
    k.cyl((0, 0, 0.7 + wall_h + roof_h + 0.05), 0.12, 0.12, w + 1.8, M["WOOD"], 6,
          Matrix.Rotation(math.pi / 2, 4, "Y"))


def kit_fire_altar(k, big):
    s = 1.6 if big else 1.0
    for i, (a, h) in enumerate(((1.6, 0.25), (1.25, 0.25), (0.95, 0.22))):
        z = sum(hh for _, hh in ((1.6, 0.25), (1.25, 0.25), (0.95, 0.22))[:i])
        k.box((0, 0, (z + h / 2) * s), (a * s, a * s, h * s), M["BRICK"])
    top = 0.72 * s
    for i in range(4):
        a = i * math.pi / 2 + 0.4
        k.limb((math.cos(a) * 0.35 * s, math.sin(a) * 0.35 * s, top), (-math.cos(a) * 0.1, -math.sin(a) * 0.1, top + 0.15 * s), 0.05, 0.05, M["WOOD"], 5)
    k.cyl((0, 0, top + 0.35 * s), 0.28 * s, 0.02, 0.7 * s, M["FIRE"], 8)
    k.cyl((0.1, 0.05, top + 0.25 * s), 0.18 * s, 0.01, 0.55 * s, M["FIRE"], 7)


def kit_deer(k, grazing):
    k.blob((0, 0, 0.95), 0.42, M["DEER"], 2, 0.05, 0.55, random.Random(1))
    bm = k.bm
    for v in bm.verts:
        pass
    for sx in (-0.15, 0.15):
        for sy in (-0.32, 0.32):
            k.limb((sx, sy, 0.95), (sx, sy, 0.0), 0.05, 0.03, M["DEER"], 5)
    if grazing:
        neck_top = (0, -0.75, 0.35)
    else:
        neck_top = (0, -0.6, 1.45)
    k.limb((0, -0.3, 1.0), neck_top, 0.1, 0.07, M["DEER"], 6)
    k.blob((neck_top[0], neck_top[1] - 0.1, neck_top[2]), 0.14, M["DEER"], 1, 0.05, 1.0, random.Random(2))
    for sx in (-1, 1):
        base = Vector(neck_top) + Vector((sx * 0.06, 0.0, 0.12))
        k.limb(base, base + Vector((sx * 0.15, 0.1, 0.35)), 0.025, 0.01, M["WOOD"], 4)
    k.limb((0, 0.38, 1.05), (0, 0.48, 0.92), 0.05, 0.02, M["MARBLE"], 4)


def kit_ghat(k):
    """River steps of rammed earth edged with timber, descending west (-Y front) into the water."""
    for i in range(7):
        k.box((0, -i * 1.1, FLAT_Z - 0.4 - i * 0.45), (14, 1.2, 0.9), M["CLAY"])
        k.box((0, -i * 1.1 - 0.55, FLAT_Z - i * 0.45 - 0.02), (14, 0.18, 0.16), M["WOOD"])
    for sx in (-1, 1):
        k.cyl((sx * 7.3, -3, FLAT_Z - 0.5), 0.15, 0.13, 5.0, M["WOOD"], 6)
    for i in range(4):
        k.lathe([(0.22, 0), (0.32, 0.2), (0.25, 0.42), (0.1, 0.5), (0.14, 0.6)], (-5 + i * 1.1, 0.4, FLAT_Z + 0.05), M["CLAY"], 10)


def kit_channel_seg(k):
    """10 m of earth-lipped water channel (runs along local Y)."""
    for sx in (-1, 1):
        k.box((sx * 0.95, 0, FLAT_Z + 0.12), (0.45, 10.05, 0.35), M["CLAY"])
    k.plane((0, 0, FLAT_Z + 0.14), 1.5, 10.05, M["WATER"])


def kit_garden_bed(k, seed):
    r = random.Random(seed)
    k.box((0, 0, FLAT_Z + 0.1), (6.5, 2.2, 0.3), M["CLAY"])
    cols = (M["FLOWERPINK"], M["FLOWERYELLOW"], M["FLOWERORANGE"], M["BLOSSOM"], M["RED"])
    for i in range(14):
        x = -2.8 + i * 0.43
        for y in (-0.5, 0.0, 0.5):
            c = cols[(i // 3 + int(y * 2) + seed) % len(cols)]
            k.blob((x + r.uniform(-0.1, 0.1), y + r.uniform(-0.1, 0.1), FLAT_Z + 0.45), 0.2, c, 1, 0.25, 0.9, r)
            k.blob((x, y, FLAT_Z + 0.32), 0.17, M["LEAFLIGHT"], 1, 0.2, 0.6, r)


def kit_lotus_pond(k):
    r = random.Random(5)
    n = 28
    for i in range(n):
        a = 2 * math.pi * i / n
        k.box((math.cos(a) * 11, math.sin(a) * 11, FLAT_Z + 0.12), (2.6, 0.7, 0.35), M["CLAY"], a + math.pi / 2)
    k.lathe([(10.9, 0), (0.01, 0)], (0, 0, FLAT_Z + 0.16), M["WATER"], 32)
    for _ in range(40):
        a = r.uniform(0, 2 * math.pi)
        rr = r.uniform(1, 9.5)
        c = (math.cos(a) * rr, math.sin(a) * rr, FLAT_Z + 0.19)
        k.cyl(c, 0.55, 0.55, 0.03, M["MALACHITE"], 9)
        if r.random() < 0.45:
            k.blob((c[0], c[1], c[2] + 0.2), 0.18, M["FLOWERPINK"], 1, 0.2, 1.2, r)


def kit_swing_bower(k):
    r = random.Random(9)
    for sx in (-1, 1):
        k.cyl((sx * 1.6, 0, FLAT_Z + 1.6), 0.1, 0.09, 3.2, M["WOOD"], 7)
    k.cyl((0, 0, FLAT_Z + 3.2), 0.08, 0.08, 3.6, M["WOOD"], 6, Matrix.Rotation(math.pi / 2, 4, "Y"))
    k.box((0, 0, FLAT_Z + 0.7), (1.3, 0.45, 0.07), M["WOOD"])
    for sx in (-0.55, 0.55):
        k.limb((sx, 0, FLAT_Z + 0.72), (sx, 0, FLAT_Z + 3.2), 0.015, 0.015, M["THATCH"], 4)
    for _ in range(26):
        x = r.uniform(-2.0, 2.0)
        k.blob((x, r.uniform(-0.6, 0.6), FLAT_Z + 3.25 + r.uniform(0, 0.5)), r.uniform(0.3, 0.5), M["LEAFLIGHT"], 1, 0.3, 0.8, r)
        k.blob((x, r.uniform(-0.7, 0.7), FLAT_Z + 3.3 + r.uniform(0, 0.5)), 0.13,
               r.choice((M["BLOSSOM"], M["FLOWERPINK"])), 1, 0.2, 1.0, r)
    for sx in (-1, 1):
        for i in range(6):
            k.blob((sx * 1.6 + r.uniform(-0.2, 0.2), r.uniform(-0.2, 0.2), FLAT_Z + 0.4 + i * 0.5), 0.28, M["LEAFLIGHT"], 1, 0.3, 0.8, r)


def kit_garland_line(k):
    for sx in (-1, 1):
        k.cyl((sx * 3, 0, FLAT_Z + 1.0), 0.05, 0.05, 2.0, M["WOOD"], 5)
    r = random.Random(3)
    for i in range(11):
        x = -2.5 + i * 0.5
        for j in range(4):
            k.blob((x, 0, FLAT_Z + 1.85 - j * 0.14), 0.07, r.choice((M["FLOWERORANGE"], M["BLOSSOM"], M["FLOWERYELLOW"])), 1, 0.1, 1.0, r)


def kit_chariot(k):
    """Dushyanta's chariot, unyoked and empty, front along -Y."""
    rot = Matrix.Rotation(math.pi / 2, 4, "Y")
    for sx in (-1, 1):
        c = Vector((sx * 1.05, 0.4, 0.85))
        k.cyl(c, 0.85, 0.85, 0.12, M["WOOD"], 20, rot)
        k.cyl(c, 0.2, 0.2, 0.3, M["BRONZE"], 10, rot)
        for i in range(8):
            a = i * math.pi / 4
            k.limb(c, c + Vector((0, math.cos(a) * 0.8, math.sin(a) * 0.8)), 0.035, 0.035, M["WOOD"], 4)
    k.cyl((0, 0.4, 0.85), 0.07, 0.07, 2.3, M["WOOD"], 6, rot)
    k.box((0, 0.2, 1.25), (1.5, 1.6, 0.12), M["WOOD"])
    for sx in (-1, 1):
        k.box((sx * 0.72, 0.2, 1.7), (0.08, 1.6, 0.8), M["RED"])
    k.box((0, 0.98, 1.7), (1.5, 0.08, 0.8), M["RED"])
    k.box((0, -0.58, 1.75), (1.5, 0.08, 0.9), M["GOLD"])
    k.limb((0, -0.6, 1.2), (0, -4.6, 1.3), 0.07, 0.06, M["WOOD"], 6)
    k.cyl((0, -4.4, 1.3), 0.06, 0.06, 2.4, M["WOOD"], 6, rot)
    k.cyl((0, 0.6, 2.9), 0.04, 0.04, 3.4, M["WOOD"], 6)
    k.lathe([(1.2, 0), (0.9, 0.25), (0.05, 0.6)], (0, 0.6, 4.3), M["SAFFRON"], 16)
    k.limb((0, 0.6, 4.9), (0, 0.6, 6.2), 0.02, 0.02, M["WOOD"], 4)
    k.box((0.3, 0.6, 5.9), (0.6, 0.02, 0.35), M["SAFFRON"])


def kit_woodpile(k):
    r = random.Random(4)
    for i in range(14):
        a = r.uniform(-0.3, 0.3)
        z = 0.15 + (i // 5) * 0.22
        y = -0.9 + (i % 5) * 0.42
        k.limb((-1.1, y, z), (1.1, y + a, z), 0.1, 0.1, M["WOOD"], 6)


# ------------------------------------------------------------------ build
def fire_material():
    mat = bpy.data.materials.new("MAT_Fire")
    mat.use_nodes = True
    N, L = mat.node_tree.nodes, mat.node_tree.links
    N.clear()
    o = N.new("ShaderNodeOutputMaterial")
    e = N.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (1.0, 0.45, 0.1, 1)
    e.inputs["Strength"].default_value = 12.0
    L.new(e.outputs[0], o.inputs["Surface"])
    return mat


def add_piece(W, name, fn, *a):
    k = wl.Kit()
    fn(k, *a)
    me = W.piece(name, k)
    for s in ALL_SLOTS[len(wl.SLOTS):]:
        me.materials.append(bpy.data.materials.get(s))
    me.materials.append(bpy.data.materials.get("MAT_Fire"))
    return me


def clear_of_cam(px, py, r=12.0):
    hx, hy = CAMS["hero"]["loc"][:2]
    return math.hypot(px - hx, py - hy) > r


def yaw_facing(px, py, tx, ty):
    return math.degrees(math.atan2(tx - px, -(ty - py)))


def build(W):
    rng = random.Random(7)
    pieces = [
        ("terrain", kit_terrain), ("water", kit_water), ("outer_ground", kit_outer_ground),
        ("kadamba_a", kit_kadamba, 1), ("kadamba_b", kit_kadamba, 2),
        ("ashoka_a", kit_ashoka, 3), ("ashoka_b", kit_ashoka, 4),
        ("mango_a", kit_mango, 5), ("mango_b", kit_mango, 6),
        ("champaka", kit_champaka, 7), ("pinkbloom_a", kit_pinkbloom, 8), ("pinkbloom_b", kit_pinkbloom, 9),
        ("sal_a", kit_sal, 10), ("sal_b", kit_sal, 11),
        ("far_tree_a", kit_far_tree, 12), ("far_tree_b", kit_far_tree, 13),
        ("far_tree_pink", kit_far_tree, 14, M["FLOWERPINK"]), ("far_tree_orange", kit_far_tree, 15, M["FLOWERORANGE"]),
        ("far_tree_cream", kit_far_tree, 16, M["BLOSSOM"]),
        ("bush_pink", kit_flower_bush, 20, M["FLOWERPINK"]), ("bush_yellow", kit_flower_bush, 21, M["FLOWERYELLOW"]),
        ("bush_orange", kit_flower_bush, 22, M["FLOWERORANGE"]), ("bush_white", kit_flower_bush, 23, M["BLOSSOM"]),
        ("reeds", kit_reeds, 24), ("petal_carpet", kit_creeper_carpet, 25),
        ("hut_large", kit_hut, 7.0, 5.0, 2.2, 3.4), ("hut_small", kit_hut, 4.6, 3.6, 1.9, 2.6),
        ("altar_main", kit_fire_altar, True), ("altar_small", kit_fire_altar, False),
        ("deer_stand", kit_deer, False), ("deer_graze", kit_deer, True),
        ("ghat", kit_ghat), ("channel_seg", kit_channel_seg),
        ("garden_bed_a", kit_garden_bed, 1), ("garden_bed_b", kit_garden_bed, 2),
        ("lotus_pond", kit_lotus_pond), ("swing_bower", kit_swing_bower), ("garland_line", kit_garland_line),
        ("chariot", kit_chariot), ("woodpile", kit_woodpile),
        ("ridge_near", kit_ridge, 2600, -115, 115, 260, 520, 41, M["FARRIDGE"], 120, 150.0),
        ("ridge_mid", kit_ridge, 4600, -125, 125, 500, 900, 42, M["FARRIDGE"], 140, 100.0),
        ("ridge_far", kit_ridge, 8000, -100, 100, 900, 1500, 43, M["FARRIDGE"], 160, 0.0),
        ("snow_range", kit_ridge, 15000, -60, 60, 2600, 3800, 44, M["SNOW"], 180, 0.0),
        ("ridge_east", kit_ridge, 3800, 70, 180, 80, 220, 45, M["FARRIDGE"], 80, 0.0),
        ("ridge_west", kit_ridge, 3800, 180, 290, 80, 220, 46, M["FARRIDGE"], 80, 0.0),
    ]
    for p in pieces:
        add_piece(W, p[0], p[1], *p[2:])

    for n in ("terrain", "water", "outer_ground", "ridge_near", "ridge_mid", "ridge_far", "snow_range", "ridge_east", "ridge_west"):
        W.put(n)

    ax, ay = ASH
    Z = FLAT_Z
    # --- ashrama: ring of huts round the main altar, each with its own fire altar
    W.put("altar_main", ax, ay, Z)
    W.put("woodpile", ax + 9, ay + 6, Z, 30)
    hut_pos = []
    kanva = (ax + 18, ay + 26)
    W.put("hut_large", kanva[0], kanva[1], Z, yaw_facing(*kanva, ax, ay))
    hut_pos.append(kanva)
    for i in range(13):
        a = math.radians(-120 + i * 21 + rng.uniform(-4, 4))
        rr = rng.uniform(38, 52)
        p = (ax + math.sin(a) * rr + 8, ay + math.cos(a) * rr)
        if math.hypot(p[0] - kanva[0], p[1] - kanva[1]) < 14:
            continue
        name = "hut_small" if rng.random() < 0.7 else "hut_large"
        W.put(name, p[0], p[1], Z, yaw_facing(*p, ax, ay) + rng.uniform(-8, 8))
        hut_pos.append(p)
    for p in hut_pos:
        d = Vector((ax - p[0], ay - p[1])).normalized()
        W.put("altar_small", p[0] + d.x * 7, p[1] + d.y * 7, Z, rng.uniform(0, 90))
    # Shakuntala's hut and garden (south side)
    sh = (ax - 6, ay - 62)
    W.put("hut_large", sh[0], sh[1], Z, 180)
    W.put("altar_small", sh[0], sh[1] + 8, Z)
    for gi in range(4):
        for gj in range(5):
            W.put("garden_bed_a" if (gi + gj) % 2 else "garden_bed_b", sh[0] - 18 + gj * 8, sh[1] - 12 - gi * 4.2, 0, 0)
    W.put("swing_bower", sh[0] + 22, sh[1] - 4, 0, 90)
    W.put("garland_line", sh[0] + 10, sh[1] + 4, 0, 0)
    # water channel from the river to the garden
    bank_x = river_x(sh[1] - 20) + river_w(sh[1] - 20) / 2 - 3
    cy = sh[1] - 20
    x = bank_x
    while x < sh[0] - 18:
        W.put("channel_seg", x + 5, cy, 0, 90)
        x += 10
    W.put("lotus_pond", ax + 58, ay - 22, 0)
    # river steps
    for gy in (ay + 6, ay - 40):
        gx = river_x(gy) + river_w(gy) / 2 + 9
        W.put("ghat", gx, gy, 0, -90)
    # orchard of mango east of the huts
    for i in range(8):
        for j in range(7):
            px = ax + 85 + i * 13 + rng.uniform(-2, 2)
            py = ay - 45 + j * 14 + rng.uniform(-2, 2)
            W.put("mango_a" if (i + j) % 2 else "mango_b", px, py, ground_z(px, py) - 0.2, rng.uniform(0, 360), rng.uniform(0.85, 1.1))
    # flowering trees inside the clearing (ashoka round huts, champaka in the garden)
    for p in hut_pos:
        for _ in range(2):
            a = rng.uniform(0, 2 * math.pi)
            q = (p[0] + math.cos(a) * 9, p[1] + math.sin(a) * 9)
            if math.hypot(q[0] - ax, q[1] - ay) > 20 and clear_of_cam(*q, 10):
                W.put(rng.choice(("ashoka_a", "ashoka_b")), q[0], q[1], Z - 0.1, rng.uniform(0, 360), rng.uniform(0.8, 1.2))
    for i in range(6):
        W.put("champaka", sh[0] - 26 + i * 9, sh[1] - 34, Z - 0.1, rng.uniform(0, 360), rng.uniform(0.8, 1.1))
    # flower bushes and petal carpet through the clearing
    bushes = ("bush_pink", "bush_yellow", "bush_orange", "bush_white")
    for _ in range(420):
        a = rng.uniform(0, 2 * math.pi)
        rr = rng.uniform(22, 150)
        px, py = ax + math.cos(a) * rr, ay + math.sin(a) * rr
        if abs(px - river_x(py)) < river_w(py) / 2 + 6:
            continue
        if min(math.hypot(px - h[0], py - h[1]) for h in hut_pos) < 6 or not clear_of_cam(px, py):
            continue
        W.put(rng.choice(bushes), px, py, ground_z(px, py), rng.uniform(0, 360), rng.uniform(0.7, 1.4))
    for _ in range(90):
        a = rng.uniform(0, 2 * math.pi)
        rr = rng.uniform(15, 120)
        px, py = ax + math.cos(a) * rr, ay + math.sin(a) * rr
        if abs(px - river_x(py)) < river_w(py) / 2 + 4 or not clear_of_cam(px, py, 6):
            continue
        W.put("petal_carpet", px, py, ground_z(px, py), rng.uniform(0, 360))
    # deer: lawn between huts and river, and on the far bank
    deer_n = 0
    for herd in ((ax - 42, ay + 50), (ax - 30, ay + 95), (ax - 48, ay - 15), (ax + 40, ay + 75)):
        for _ in range(rng.randint(5, 9)):
            px, py = herd[0] + rng.uniform(-14, 14), herd[1] + rng.uniform(-14, 14)
            if abs(px - river_x(py)) < river_w(py) / 2 + 3:
                continue
            W.put(rng.choice(("deer_stand", "deer_graze", "deer_graze")), px, py, ground_z(px, py), rng.uniform(0, 360), rng.uniform(0.85, 1.05))
            deer_n += 1
    for _ in range(26):
        py = rng.uniform(-300, 400)
        px = river_x(py) - river_w(py) / 2 - rng.uniform(8, 40)
        W.put(rng.choice(("deer_stand", "deer_graze")), px, py, ground_z(px, py), rng.uniform(0, 360))
        deer_n += 1
    # the hunting trail: chariot at the forest entrance, kadamba rows along the trail
    cx, cy = TRAIL[3][0] + 8, TRAIL[3][1] + 4
    W.put("chariot", cx, cy, ground_z(cx, cy), yaw_facing(cx, cy, TRAIL[4][0], TRAIL[4][1]))
    # --- reeds along the banks and on the islands
    for _ in range(700):
        py = rng.uniform(-1500, 1500)
        side = rng.choice((-1, 1))
        px = river_x(py) + side * (river_w(py) / 2 + rng.uniform(-6, 3))
        if not clear_of_cam(px, py, 14):
            continue
        W.put("reeds", px, py, max(ground_z(px, py), WATER_Z - 0.2), rng.uniform(0, 360), rng.uniform(0.7, 1.3))
    for ix, iy, rw, rl in ISLANDS:
        for _ in range(int(rl / 6)):
            px, py = ix + rng.uniform(-rw, rw) * 0.5, iy + rng.uniform(-rl, rl) * 0.5
            W.put("reeds", px, py, ground_z(px, py), rng.uniform(0, 360))
        for _ in range(int(rl / 25) + 1):
            px, py = ix + rng.uniform(-rw, rw) * 0.25, iy + rng.uniform(-rl, rl) * 0.35
            W.put(rng.choice(("pinkbloom_a", "kadamba_a", "far_tree_cream")), px, py, ground_z(px, py) - 0.2, rng.uniform(0, 360), rng.uniform(0.6, 0.9))

    # --- the forest: kilometres of instanced trees
    near_kit = ["kadamba_a", "kadamba_b", "ashoka_a", "ashoka_b", "mango_a", "champaka", "pinkbloom_a", "pinkbloom_b",
                "sal_a", "sal_b", "sal_a", "sal_b", "pinkbloom_a", "kadamba_a"]
    far_kit = ["far_tree_a", "far_tree_b", "far_tree_a", "far_tree_b", "far_tree_pink", "far_tree_orange", "far_tree_cream"]
    cams = [Vector(c["loc"][:2]) for c in CAMS.values()]
    trees = 0
    attempts = 0
    half = SIZE / 2 - 10
    while trees < 21000 and attempts < 120000:
        attempts += 1
        x, y = rng.uniform(-half, half), rng.uniform(-half, half)
        if plain_f(y) > 0.3 + 0.4 * rng.random():
            continue
        dr = abs(x - river_x(y)) - river_w(y) / 2
        if dr < 10:
            continue
        da = math.hypot(x - ax, y - ay)
        if da < 165:
            continue
        if trail_d(x, y) < 9:
            continue
        if any((Vector((x, y)) - c).length < 25 for c in cams):
            continue
        z = ground_z(x, y)
        near = da < 750 and z < 60
        # clumps
        for _ in range(rng.randint(2, 5)):
            px, py = x + rng.uniform(-9, 9), y + rng.uniform(-9, 9)
            pz = ground_z(px, py)
            if abs(px - river_x(py)) - river_w(py) / 2 < 8:
                continue
            name = rng.choice(near_kit if near else far_kit)
            s = rng.uniform(0.75, 1.25)
            W.put(name, px, py, pz - 0.3, rng.uniform(0, 360), s)
            trees += 1
    # tall kadamba rows lining the trail ("rows with heads touching the very heavens")
    for i in range(len(TRAIL) - 1):
        a, b = Vector(TRAIL[i]), Vector(TRAIL[i + 1])
        d = (b - a)
        nrm = Vector((-d.y, d.x)).normalized()
        steps = int(d.length / 22)
        for j in range(steps):
            p = a + d * (j / max(1, steps))
            for sd in (-1, 1):
                q = p + nrm * sd * rng.uniform(12, 16)
                if math.hypot(q.x - ax, q.y - ay) < 120:
                    continue
                W.put(rng.choice(("kadamba_a", "kadamba_b", "pinkbloom_b")), q.x, q.y, ground_z(q.x, q.y) - 0.3, rng.uniform(0, 360), rng.uniform(1.0, 1.25))
                trees += 1
    # flowering understorey along the forest edge of the clearing
    for _ in range(900):
        a = rng.uniform(0, 2 * math.pi)
        rr = rng.uniform(150, 420)
        px, py = ax + math.cos(a) * rr, ay + math.sin(a) * rr
        if abs(px - river_x(py)) < river_w(py) / 2 + 6 or trail_d(px, py) < 5:
            continue
        W.put(rng.choice(bushes), px, py, ground_z(px, py), rng.uniform(0, 360), rng.uniform(0.8, 1.6))
    return {"trees": trees, "deer": deer_n, "huts": len(hut_pos) + 1}


# ------------------------------------------------------------------ cameras and render
AX, AY = ASH
CAMS = {
    "establishing": {"loc": (AX - 620, AY - 950, 230), "target": (AX + 20, AY + 260, 30), "lens": 24},
    "hero": {"loc": (river_x(-75) + river_w(-75) / 2 + 6, AY - 75, FLAT_Z + 4.5), "target": (AX + 10, AY + 25, FLAT_Z + 3.0), "lens": 26},
}


def set_cam(cam, c):
    cam.location = c["loc"]
    cam.rotation_euler = (Vector(c["target"]) - Vector(c["loc"])).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = c["lens"]
    cam.data.clip_start = 0.1
    cam.data.clip_end = 40000


def render_view(path, samples):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 1
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.max_bounces = 4
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except TypeError:
        pass
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    sc.render.resolution_percentage = 100
    try:
        sc.view_settings.view_transform = "Standard"
        sc.view_settings.look = "Medium High Contrast"
    except TypeError:
        pass
    sc.view_settings.exposure = -0.1
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 85
    sc.render.filepath = path
    t = time.time()
    try:
        bpy.ops.render.render(write_still=True)
    except RuntimeError:
        sc.cycles.use_denoising = False
        bpy.ops.render.render(write_still=True)
    return round(time.time() - t, 1)


def tri_count(me):
    return sum(len(p.vertices) - 2 for p in me.polygons)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    out = os.path.abspath(argv[0]) if argv and not argv[0].startswith("--") else HERE
    no_render = "--no-render" in argv
    samples = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 16
    t0 = time.time()
    W = wl.World(SLUG, seed=7)
    for s in EXTRA:
        bpy.data.materials.new(s)
    W.mats = wl.materials(haze_rgb=(0.86, 0.84, 0.80), haze_dist=2600, haze_max=0.72, haze_strength=1.0,
                          water_rgb=(0.16, 0.42, 0.45))
    fire_material()
    stats = build(W)
    W.sky(22, 112, zenith=(0.26, 0.46, 0.80), horizon=(0.92, 0.84, 0.74), glow=(1.0, 0.70, 0.42), glow_power=6,
          glow_strength=0.45, disc=False, sun_strength=4.5, sun_rgb=(1.0, 0.84, 0.62), ground=(0.3, 0.28, 0.2), curve=0.7)
    cam = W.camera((0, 0, 10), (0, 100, 10), lens=28)
    build_s = round(time.time() - t0, 1)
    os.makedirs(BLEND_DIR, exist_ok=True)
    set_cam(cam, CAMS["establishing"])
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BLEND_DIR, f"{SLUG}.blend"), compress=True)

    counts = {}
    for e in W.layout:
        counts[e["piece"]] = counts.get(e["piece"], 0) + 1
    tris = {n: tri_count(me) for n, me in W.meshes.items()}
    inst_tris = sum(tris[n] * c for n, c in counts.items())
    renders = []
    if not no_render:
        os.makedirs(os.path.join(out, "renders"), exist_ok=True)
        for view, c in CAMS.items():
            set_cam(cam, c)
            fn = f"KNV_{view}.jpg"
            sec = render_view(os.path.join(out, "renders", fn), samples)
            renders.append({"view": view, "file": "renders/" + fn, "seconds": sec, "samples": samples})
            print("rendered", fn, sec, flush=True)
    idx = {
        "world": "KNV: Kanva's hermitage on the Malini",
        "slug": SLUG,
        "blend": os.path.join(BLEND_DIR, f"{SLUG}.blend"),
        "terrain_size_m": SIZE,
        "terrain_res": RES,
        "ashrama_centre": [round(ASH[0], 1), round(ASH[1], 1)],
        "pieces": [{"name": n, "tris": tris[n], "instances": counts.get(n, 0)} for n in W.meshes],
        "instance_count": len(W.layout),
        "unique_tris": sum(tris.values()),
        "instanced_tris": inst_tris,
        "stats": stats,
        "cameras": {k: {"loc": [round(v, 1) for v in c["loc"]], "target": [round(v, 1) for v in c["target"]], "lens": c["lens"]} for k, c in CAMS.items()},
        "build_seconds": build_s,
        "renders": renders,
        "render_seconds": round(sum(r["seconds"] for r in renders), 1),
    }
    with open(os.path.join(out, "world_index.json"), "w") as f:
        json.dump(idx, f, indent=1)
    print(json.dumps({k: idx[k] for k in ("instance_count", "unique_tris", "instanced_tris", "build_seconds", "render_seconds", "stats")}), flush=True)


main()
