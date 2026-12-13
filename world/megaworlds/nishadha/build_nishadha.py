#!/usr/bin/env python3
"""L_Nishadha: Nala's kingdom (NB3 World 15, NSD; episode s4e12_nala_and_damayanti).

Usage: mw_bpy.sh build_nishadha.py -- <out_dir> [--no-render] [--samples N]

Kilometre-scale world (3.2 km terrain + painted far ridges): Nala's walled brick-and-timber capital
(moat, rampart, towers, four gatehouses, street grid of ~1,500 houses), the palace compound with the
palace hall, the dice pavilion and the kitchen courtyard with clay pots; outside, the forest road north
into a closed forest and low hills with the bare travellers' shed (poles and thatch) in a clearing and the
sword lying beside it, a lake to the north-east, and a caravan track along its shore with parked carts.
Layout origin: (0,0) is just north of the city's north gate; the city centre is (0,-450). Metres, Z up,
Y north, kit fronts face -Y. All pieces are one shared mesh each, placed as linked duplicates.
"""
import json
import math
import os
import random
import sys
import time

sys.path.insert(0, "/home/claude/mahabharat/world/cities")
import bpy  # noqa: E402  (must precede bmesh)
import bmesh  # noqa: E402,F401
from mathutils import Matrix, Vector  # noqa: E402

import worldlib as wl  # noqa: E402
from worldlib import (BARK, BRONZE, FOLIAGE, GOLD, GRASS, GROUND, Kit, MARBLE, MOSS, RED, SAFF, SAND,  # noqa: E402
                      WATER, WOOD, World)

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = "nishadha"

# ---------------------------------------------------------------- palette (NB3 World 15)
wl.LOOK["MAT_Sandstone"] = ((0.66, 0.36, 0.26), 0.85, 0.0, 0.12, 0.2)   # rose plaster #D79A82
wl.LOOK["MAT_Gold"] = ((0.95, 0.66, 0.22), 0.35, 1.0, 0.06, 0.02)        # swan gold
wl.LOOK["MAT_Foliage"] = ((0.05, 0.15, 0.05), 0.6, 0.0, 0.35, 0.4)       # forest #2E5A3A
wl.LOOK["MAT_Grass"] = ((0.20, 0.27, 0.08), 0.9, 0.0, 0.3, 0.3)
wl.LOOK["MAT_Ground"] = ((0.46, 0.34, 0.22), 0.95, 0.0, 0.2, 0.3)
wl.LOOK["MAT_Moss"] = ((0.17, 0.20, 0.09), 0.9, 0.0, 0.3, 0.4)
wl.LOOK["MAT_Water"] = ((0.10, 0.32, 0.34), 0.05, 0.0, 0.0, 0.0)
for nm, look in (("MAT_Thatch", ((0.52, 0.39, 0.19), 0.95, 0.0, 0.25, 0.5)),
                 ("MAT_Brick", ((0.48, 0.20, 0.11), 0.9, 0.0, 0.2, 0.35)),
                 ("MAT_Clay", ((0.58, 0.27, 0.12), 0.8, 0.0, 0.15, 0.1))):
    wl.SLOTS.append(nm)
    wl.LOOK[nm] = look
THATCH, BRICK, CLAY = wl.SLOTS.index("MAT_Thatch"), wl.SLOTS.index("MAT_Brick"), wl.SLOTS.index("MAT_Clay")

# ---------------------------------------------------------------- layout constants
CITY_X, CITY_Y0, CITY_Y1 = 380.0, -730.0, -170.0
CITY_C = (0.0, -450.0)
LAKE_C, LAKE_R, LAKE_Z = (650.0, 420.0), (300.0, 170.0), -1.0
MOAT_IN, MOAT_OUT, MOAT_Z = 28.0, 56.0, -1.0
TERRAIN = 3200.0
SHED = None  # set after the road is sampled
CAM_OFF = (17.0, -19.0)  # hero camera offset from the shed


def smooth(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def city_d(x, y):
    dx = max(0.0, abs(x) - CITY_X)
    dy = max(0.0, abs(y - CITY_C[1]) - (CITY_Y1 - CITY_Y0) / 2)
    return math.hypot(dx, dy)


def lake_f(x, y):
    return ((x - LAKE_C[0]) / LAKE_R[0]) ** 2 + ((y - LAKE_C[1]) / LAKE_R[1]) ** 2


def nat_z(x, y):
    n = 3.0 * math.sin(x * 0.004 + 1) * math.cos(y * 0.005) + 1.5 * math.sin(x * 0.013 + y * 0.009) \
        + 0.6 * math.sin(x * 0.041) * math.cos(y * 0.037)
    rise = smooth(-150, 1600, y) * 45
    hills = 38 * (math.sin(x * 0.0045 + 0.7) * math.cos(y * 0.003) + 1) * smooth(700, 1500, y)
    return n + rise + hills


def ground_z(x, y):
    z = nat_z(x, y)
    d = city_d(x, y)
    z = 0.4 * math.sin(x * 0.02) * math.cos(y * 0.017) + (z - 0.0) * smooth(70, 260, d)
    if MOAT_IN - 4 < d < MOAT_OUT + 4:
        z = min(z, -3.5)
    f = lake_f(x, y)
    if f < 1.35:
        z = -6.0 + (z + 6.0) * smooth(0.7, 1.35, f)
    return z


# ---------------------------------------------------------------- paths
def catmull(pts, step=8.0):
    out = []
    P = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = (Vector((*P[j], 0)) for j in (i - 1, i, i + 1, i + 2))
        n = max(2, int((p2 - p1).length / step))
        for k in range(n):
            t = k / n
            q = 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)
            out.append((q.x, q.y))
    out.append(pts[-1])
    return out


ROAD = catmull([(0, -125), (-40, 40), (-190, 290), (-360, 500), (-470, 690), (-560, 960), (-620, 1250), (-700, 1600)])
TRACK = catmull([(425, -450), (540, -330), (640, -140), (760, 60), (940, 170), (1150, 240), (1400, 300), (1600, 330)])


def near_path(x, y, path, r):
    r2 = r * r
    for px, py in path[::2]:
        if (px - x) ** 2 + (py - y) ** 2 < r2:
            return True
    return False


# ---------------------------------------------------------------- kit helpers
def prism_roof(k, c, w, d, h, m=THATCH, over=0.6):
    """Gable roof, ridge along X, eaves overhang."""
    x, y, z = c
    w2, d2 = w / 2 + over, d / 2 + over
    bm = k.bm
    v = [bm.verts.new(p) for p in ((x - w2, y - d2, z), (x + w2, y - d2, z), (x + w2, y + d2, z), (x - w2, y + d2, z),
                                    (x - w2, y, z + h), (x + w2, y, z + h))]
    for f in ((v[0], v[1], v[5], v[4]), (v[2], v[3], v[4], v[5]), (v[0], v[4], v[3]), (v[1], v[2], v[5]), (v[0], v[3], v[2], v[1])):
        bm.faces.new(f).material_index = m


def hip_roof(k, c, w, d, h, m=THATCH, over=0.6):
    x, y, z = c
    w2, d2 = w / 2 + over, d / 2 + over
    r = max(0.0, (w - d) / 2)
    bm = k.bm
    v = [bm.verts.new(p) for p in ((x - w2, y - d2, z), (x + w2, y - d2, z), (x + w2, y + d2, z), (x - w2, y + d2, z),
                                    (x - r, y, z + h), (x + r + 0.01, y, z + h))]
    for f in ((v[0], v[1], v[5], v[4]), (v[2], v[3], v[4], v[5]), (v[0], v[4], v[3]), (v[1], v[2], v[5]), (v[0], v[3], v[2], v[1])):
        bm.faces.new(f).material_index = m


def barrel(k, c, L, r, m=THATCH):
    """Chaitya-style barrel-vault roof along X."""
    k.cyl(c, r, r, L, m, 12, Matrix.Rotation(math.pi / 2, 4, "Y"))
    for sx in (-1, 1):
        k.kalash(c[0] + sx * L / 2 * 0.8, c[1], c[2] + r * 0.9, 0.5)


def pot(k, x, y, z, s=1.0, m=None):
    m = CLAY if m is None else m
    p = [(0.05, 0), (0.22, 0.04), (0.34, 0.18), (0.36, 0.32), (0.28, 0.48), (0.15, 0.56), (0.17, 0.62), (0.14, 0.63)]
    k.lathe([(r * s, h * s) for r, h in p], (x, y, z), m, 12)


# ---------------------------------------------------------------- kit pieces
def kit_terrain():
    k = Kit()
    n = 200
    bm = k.bm
    rows = []
    for j in range(n + 1):
        row = []
        for i in range(n + 1):
            x = -TERRAIN / 2 + TERRAIN * i / n
            y = -TERRAIN / 2 + TERRAIN * j / n
            row.append(bm.verts.new((x, y, ground_z(x, y))))
        rows.append(row)
    for j in range(n):
        for i in range(n):
            f = bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
            cx = -TERRAIN / 2 + TERRAIN * (i + 0.5) / n
            cy = -TERRAIN / 2 + TERRAIN * (j + 0.5) / n
            d = city_d(cx, cy)
            if d < 70 or lake_f(cx, cy) < 1.15:
                f.material_index = GROUND
            elif cy > 100 and d > 120:
                f.material_index = MOSS
            else:
                f.material_index = GRASS
    k.open_surface = True
    return k


def kit_ridges():
    """Painted far ridges: a polar ring of hills from 1.5 to 7 km."""
    k = Kit()
    rng = random.Random(3)
    ph = [rng.uniform(0, 6.28) for _ in range(4)]
    radii = [1500, 1900, 2500, 3300, 4300, 5500, 7000]
    seg = 160
    rows = []
    for ri, R in enumerate(radii):
        row = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            t = ri / (len(radii) - 1)
            h = (math.sin(a * 3 + ph[0]) * 0.5 + 0.5) * 0.6 + (math.sin(a * 7 + ph[1]) * 0.5 + 0.5) * 0.3 + (math.sin(a * 17 + ph[2]) * 0.5 + 0.5) * 0.15
            north = 0.6 + 0.4 * math.cos(a - math.pi / 2)  # higher toward the north (+Y)
            z = -8 + (t ** 0.8) * (120 + 520 * h * north) * (1 if ri else 0)
            row.append(k.bm.verts.new((R * math.cos(a), R * math.sin(a), z)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            k.bm.faces.new((a[i], a[j], b[j], b[i])).material_index = MOSS
    k.open_surface = True
    return k


def kit_lake():
    k = Kit()
    seg = 64
    c = k.bm.verts.new((LAKE_C[0], LAKE_C[1], LAKE_Z))
    ring = [k.bm.verts.new((LAKE_C[0] + LAKE_R[0] * 1.2 * math.cos(2 * math.pi * i / seg),
                            LAKE_C[1] + LAKE_R[1] * 1.2 * math.sin(2 * math.pi * i / seg), LAKE_Z)) for i in range(seg)]
    for i in range(seg):
        k.bm.faces.new((c, ring[i], ring[(i + 1) % seg])).material_index = WATER
    k.open_surface = True
    return k


def kit_moat():
    k = Kit()
    mid = (MOAT_IN + MOAT_OUT) / 2
    wdt = MOAT_OUT - MOAT_IN + 8
    X, Y0, Y1 = CITY_X + mid, CITY_Y0 - mid, CITY_Y1 + mid
    cy = CITY_C[1]
    k.plane((0, Y0 - cy, 0), 2 * X + wdt, wdt)
    k.plane((0, Y1 - cy, 0), 2 * X + wdt, wdt)
    k.plane((-X, 0, 0), wdt, (Y1 - Y0) - wdt)
    k.plane((X, 0, 0), wdt, (Y1 - Y0) - wdt)
    k.open_surface = True
    return k


def kit_wall(L):
    k = Kit()
    k.box((0, 0, 1.5), (L, 16, 3), GROUND)              # earthen rampart
    k.box((0, 0, 1.2), (L, 20, 1.2), GROUND)
    k.wall((-L / 2, 0), (L / 2, 0), 10, 4.2, BRICK, 2.4)  # brick wall on top (base at z=0)
    k.box((0, 2.6, 9.4), (L, 1.2, 0.3), WOOD)          # timber wall-walk edge
    return k


def kit_tower():
    k = Kit()
    k.box((0, 0, 2), (16, 16, 4), GROUND)
    k.box((0, 0, 7.5), (11, 11, 15), BRICK)
    k.box((0, 0, 15.3), (12.4, 12.4, 0.6), WOOD)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box((sx * 5.6, sy * 5.6, 17.3), (0.5, 0.5, 4), WOOD)
    k.box((0, 0, 17), (10.6, 10.6, 1.0), WOOD)
    hip_roof(k, (0, 0, 19.2), 12, 12, 4.5, THATCH, 0.8)
    k.kalash(0, 0, 23.6, 0.6)
    return k


def kit_gate():
    k = Kit()
    for sx in (-1, 1):
        x = sx * 13
        k.box((x, 0, 2), (18, 22, 4), GROUND)
        k.box((x, 0, 9), (14, 16, 18), BRICK)
        k.box((x, 0, 18.4), (15.4, 17.4, 0.8), WOOD)
        for px in (-6.5, 0, 6.5):
            for py in (-7.5, 7.5):
                k.box((x + px, py, 20.6), (0.6, 0.6, 3.6), WOOD)
        k.box((x, 0, 22.6), (15, 17, 0.6), WOOD)
        barrel(k, (x, 0, 23.6), 14, 4.6, THATCH)
    k.box((0, 0, 15.5), (12, 14, 5), SAND)            # gallery over the gate passage
    for px in (-4.5, -1.5, 1.5, 4.5):
        k.box((px, -7.2, 14.5), (1.4, 0.4, 2.6), WOOD)
    barrel(k, (0, 0, 18.4), 13, 3.6, THATCH)
    k.box((0, -8.6, 12.6), (12, 1.0, 0.8), WOOD)
    for sx in (-1, 1):                                # timber gate leaves, half open
        k.box((sx * 4.2, -6.8, 6), (3.6, 0.5, 12), WOOD, sx * 0.5)
    return k


def kit_bridge(L=50):
    k = Kit()
    k.box((0, 0, 0.6), (9, L, 0.6), WOOD)
    for y in range(-int(L / 2) + 3, int(L / 2), 8):
        for sx in (-1, 1):
            k.box((sx * 4.2, y, -2.0), (0.5, 0.5, 5.6), WOOD)
            k.box((sx * 4.4, y, 1.7), (0.3, 0.3, 1.6), WOOD)
    for sx in (-1, 1):
        k.box((sx * 4.4, 0, 2.4), (0.25, L, 0.25), WOOD)
    return k


def kit_house(kind, rng):
    k = Kit()
    if kind == 0:     # one-storey plastered brick, thatch gable
        w, d, h = rng.uniform(7, 9), rng.uniform(6, 7), 3.6
        k.box((0, 0, 0.3), (w + 0.6, d + 0.6, 0.6), BRICK)
        k.box((0, 0, h / 2 + 0.3), (w, d, h), MARBLE)
        k.box((0, -d / 2 - 0.05, 1.5), (1.2, 0.2, 2.2), WOOD)
        prism_roof(k, (0, 0, h + 0.3), w, d, 2.6, THATCH)
    elif kind == 1:   # two storeys with timber balcony
        w, d, h = 8, 7, 7.2
        k.box((0, 0, h / 2), (w, d, h), SAND)
        k.box((0, 0, 3.6), (w + 0.4, d + 0.4, 0.3), WOOD)
        k.box((0, -d / 2 - 0.8, 4.3), (w * 0.8, 1.6, 0.2), WOOD)
        for px in (-3, -1, 1, 3):
            k.box((px, -d / 2 - 1.5, 2.2), (0.25, 0.25, 4.4), WOOD)
            k.box((px, -d / 2 - 0.05, 5.4), (0.8, 0.2, 1.3), WOOD)
        k.box((0, -d / 2 - 0.05, 1.4), (1.3, 0.2, 2.4), WOOD)
        hip_roof(k, (0, 0, h), w, d, 3.0, THATCH)
    elif kind == 2:   # courtyard house, three wings, tiled
        for (cx, cy, ww, dd) in ((0, 4, 14, 5), (-5, -2, 4, 8), (5, -2, 4, 8)):
            k.box((cx, cy, 2), (ww, dd, 4), MARBLE)
            hip_roof(k, (cx, cy, 4), ww, dd, 1.8, CLAY, 0.5)
        k.box((0, -6, 1.1), (14, 0.6, 2.2), MARBLE)
        k.box((0, -6.3, 1.2), (1.6, 0.3, 2.0), WOOD)
    else:             # shop row with verandah
        w, d, h = 18, 6, 4.2
        k.box((0, 0, h / 2), (w, d, h), MARBLE)
        k.box((0, -d / 2 - 1.4, 0.25), (w, 2.8, 0.5), BRICK)
        for px in range(-8, 9, 4):
            k.box((px, -d / 2 - 2.6, 1.9), (0.25, 0.25, 3.8), WOOD)
            k.box((px + 2, -d / 2 - 0.05, 1.3), (2.4, 0.2, 2.2), WOOD)
        k.box((0, -d / 2 - 1.5, 3.9), (w + 0.6, 3.4, 0.25), THATCH)
        prism_roof(k, (0, 0, h), w, d, 2.4, THATCH)
    return k


def kit_palace():
    k = Kit()
    k.box((0, 0, 2), (76, 52, 4), BRICK)                       # plinth
    k.box((0, 0, 4.15), (77, 53, 0.3), MARBLE)
    k.stairs(0, -26, 0, 18, 13, 0.31, 0.5, MARBLE)
    k.box((0, 2, 10), (60, 36, 12), SAND)                     # ground storey, rose plaster
    for px in range(-27, 28, 6):                               # verandah posts
        k.box((px, -18.4, 9), (0.8, 0.8, 10), WOOD)
    k.box((0, -18.4, 14.4), (62, 3, 0.8), WOOD)
    k.box((0, 2, 16.5), (62, 38, 1.0), MARBLE)
    k.box((0, 4, 21.5), (44, 26, 9), SAND)                     # upper storey
    for px in range(-20, 21, 5):
        k.box((px, -9.2, 21.5), (1.6, 0.4, 4.5), WOOD)
    k.box((0, 4, 26.4), (46, 28, 0.8), WOOD)
    barrel(k, (0, 4, 27), 46, 9.5, THATCH)                     # great barrel-vault hall roof
    k.box((0, 4, 27), (46, 1, 9.5), THATCH)
    for sx in (-1, 1):                                         # corner pavilions
        for sy in (-1, 1):
            x, y = sx * 27, 2 + sy * 15
            k.box((x, y, 21), (8, 8, 8), MARBLE)
            hip_roof(k, (x, y, 25), 8, 8, 4, THATCH, 0.8)
            k.kalash(x, y, 29, 0.7)
    for i in range(-4, 5):                                     # gold finial row on the vault
        k.kalash(i * 4.5, 4, 36.3, 0.6)
    k.box((0, -18.4, 18.2), (16, 2, 3.4), GOLD)                # gilded front gable plate
    return k


def kit_compound():
    """Palace compound wall with gate pavilions on four sides, plus a swan pool."""
    k = Kit()
    W2, D2 = 95.0, 65.0
    for a, b in (((-W2, -D2), (-12, -D2)), ((12, -D2), (W2, -D2)), ((-W2, D2), (-12, D2)), ((12, D2), (W2, D2)),
                 ((-W2, -D2), (-W2, -8)), ((-W2, 8), (-W2, D2)), ((W2, -D2), (W2, -8)), ((W2, 8), (W2, D2))):
        k.wall(a, b, 4.5, 1.2, MARBLE, 1.6)
    for (x, y, rot) in ((0, -D2, 0), (0, D2, 0), (-W2, 0, 1), (W2, 0, 1)):
        w, d = (24, 6) if not rot else (6, 16)
        k.box((x, y, 4), (w, d, 8), SAND)
        hip_roof(k, (x, y, 8), w, d, 3, THATCH)
        k.kalash(x, y, 10.9 if not rot else 10.9, 0.6)
    k.box((0, 46, 0.4), (40, 22, 0.8), MARBLE)                   # swan-pool coping
    k.plane((0, 46, 0.6), 36, 18, WATER)
    return k


def kit_dice_pavilion():
    k = Kit()
    k.box((0, 0, 0.7), (20, 20, 1.4), BRICK)
    k.box((0, 0, 1.45), (20.4, 20.4, 0.1), MARBLE)
    k.stairs(0, -10, 0, 6, 4, 0.35, 0.45, MARBLE)
    for i in range(4):
        for j in range(4):
            x, y = -7.5 + 5 * i, -7.5 + 5 * j
            if 0 < i < 3 and 0 < j < 3:
                continue
            k.lathe([(0.32, 0), (0.28, 5.0), (0.42, 5.3), (0.5, 5.6)], (x, y, 1.5), WOOD, 10)
    k.box((0, 0, 7.4), (19, 19, 0.6), WOOD)
    hip_roof(k, (0, 0, 7.7), 19, 19, 3.2, THATCH, 1.4)
    k.box((0, 0, 11.4), (7, 7, 1.6), WOOD)
    hip_roof(k, (0, 0, 12.2), 7, 7, 2.6, THATCH, 0.8)
    k.kalash(0, 0, 14.8, 0.7)
    k.box((0, 0, 1.55), (3.0, 3.0, 0.06), RED)                    # cloth dice board
    k.box((0, 0, 1.6), (2.2, 2.2, 0.02), SAFF)
    for (x, y, r) in ((-0.5, 0.2, 0.3), (0.3, -0.4, 1.2), (0.6, 0.5, 2.0)):  # long four-sided dice
        k.box((x, y, 1.66), (0.32, 0.07, 0.07), MARBLE, r)
    for (x, y) in ((-6, 0), (6, 0), (0, 6)):                       # floor cushions
        k.box((x, y, 1.65), (2.4, 1.6, 0.3), SAFF)
    return k


def kit_kitchen():
    k = Kit()
    W2, D2 = 16.0, 12.0
    for a, b in (((-W2, -D2), (-2.5, -D2)), ((2.5, -D2), (W2, -D2)), ((-W2, D2), (W2, D2)), ((-W2, -D2), (-W2, D2)), ((W2, -D2), (W2, D2))):
        k.wall(a, b, 3.2, 0.8, MARBLE, 50)
    k.box((0, 0, 0.05), (32, 24, 0.1), GROUND)
    for x in (-12, -4, 4, 12):                                      # lean-to on the north wall
        k.box((x, 6.5, 1.6), (0.3, 0.3, 3.2), WOOD)
    k.box((0, 9, 3.3), (32, 6.5, 0.3), THATCH, 0)
    for i, x in enumerate((-10, -5, 0, 5, 10)):                    # earthen hearths
        k.box((x, 9.5, 0.45), (2.6, 1.6, 0.9), CLAY)
        k.box((x, 9.5, 0.92), (0.9, 0.9, 0.06), BARK)
    k.box((-13, -6, 0.6), (3, 6, 1.2), WOOD)                       # woodpile
    k.box((8, -4, 0.45), (6, 2, 0.9), WOOD)                        # work bench
    return k


def kit_pot():
    k = Kit()
    pot(k, 0, 0, 0, 1.0)
    return k


def kit_jar():
    k = Kit()
    pot(k, 0, 0, 0, 1.9)
    return k


def kit_shed():
    """The bare travellers' shed: six poles, a thatched gable roof, an earth floor. Sword lies beside it."""
    k = Kit()
    k.box((0, 0, 0.04), (6.5, 5.0, 0.12), GROUND)
    for x in (-2.6, 0, 2.6):
        for y in (-1.9, 1.9):
            k.limb((x, y, -0.4), (x + 0.05, y, 2.4), 0.09, 0.07, WOOD, 6)
    k.limb((-2.9, 0, 3.3), (2.9, 0, 3.3), 0.08, 0.08, WOOD, 6)
    for y in (-1.9, 1.9):
        k.limb((-2.9, y, 2.35), (2.9, y, 2.35), 0.07, 0.07, WOOD, 6)
    prism_roof(k, (0, 0, 2.3), 5.6, 3.8, 1.1, THATCH, 0.6)
    k.box((4.2, -2.6, 0.06), (0.95, 0.05, 0.02), BRONZE, 0.4)       # the sword, lying unsheathed
    k.box((3.75, -2.8, 0.07), (0.18, 0.06, 0.05), WOOD, 0.4)
    return k


def tree_light(k, x, y, z, h, rng, kind):
    """Cheap tree for instancing. kind 0 sal (tall, narrow), 1 round kadamba, 2 ashoka (conical)."""
    tr = h * 0.035
    if kind == 0:
        k.limb((x, y, z - 4), (x, y, z + h * 0.62), tr, tr * 0.6, BARK, 6)
        for i in range(5):
            c = (x + rng.uniform(-1.6, 1.6), y + rng.uniform(-1.6, 1.6), z + h * rng.uniform(0.6, 0.95))
            k.blob(c, h * rng.uniform(0.12, 0.17), FOLIAGE, 1, 0.25, 1.1, rng)
    elif kind == 1:
        k.limb((x, y, z - 4), (x, y, z + h * 0.45), tr * 1.2, tr * 0.7, BARK, 6)
        for i in range(6):
            a = i * 1.05 + rng.uniform(-0.3, 0.3)
            c = (x + math.cos(a) * h * 0.18, y + math.sin(a) * h * 0.18, z + h * rng.uniform(0.55, 0.75))
            k.blob(c, h * rng.uniform(0.17, 0.22), FOLIAGE, 1, 0.25, 0.8, rng)
        k.blob((x, y, z + h * 0.82), h * 0.22, FOLIAGE, 1, 0.2, 0.8, rng)
    else:
        k.limb((x, y, z - 4), (x, y, z + h * 0.9), tr, tr * 0.4, BARK, 6)
        for i in range(4):
            t = i / 4
            k.blob((x, y, z + h * (0.3 + 0.6 * t)), h * 0.16 * (1 - 0.6 * t), MOSS if i == 0 else FOLIAGE, 1, 0.2, 1.3, rng)


def kit_tree(kind, h, seed):
    k = Kit()
    tree_light(k, 0, 0, 0, h, random.Random(seed), kind)
    return k


def kit_banyan():
    k = Kit()
    wl.tree(k, 0, 0, 0, 20, random.Random(11), 1.3, FOLIAGE, banyan=True)
    return k


def kit_clump(seed):
    """A 60 x 60 m patch of mixed forest as one mesh (closed canopy when tiled)."""
    k = Kit()
    rng = random.Random(seed)
    for i in range(14):
        x, y = rng.uniform(-28, 28), rng.uniform(-28, 28)
        tree_light(k, x, y, rng.uniform(-0.5, 0.5), rng.uniform(15, 25), rng, rng.choice((0, 0, 1, 2)))
    for i in range(6):
        k.blob((rng.uniform(-28, 28), rng.uniform(-28, 28), 0.6), rng.uniform(1.4, 2.6), MOSS, 1, 0.3, 0.6, rng)
    return k


def kit_bush(seed):
    k = Kit()
    rng = random.Random(seed)
    for i in range(3):
        k.blob((rng.uniform(-1, 1), rng.uniform(-1, 1), 0.6), rng.uniform(1.0, 1.6), FOLIAGE if i else MOSS, 1, 0.3, 0.7, rng)
    return k


def kit_rock(seed):
    k = Kit()
    rng = random.Random(seed)
    k.blob((0, 0, 0.3), 1.6, GROUND, 1, 0.35, 0.6, rng)
    return k


def kit_grass():
    k = Kit()
    rng = random.Random(5)
    for i in range(9):
        a = rng.uniform(0, 6.28)
        r = rng.uniform(0, 0.5)
        k.cyl((math.cos(a) * r, math.sin(a) * r, 0.45), 0.06, 0.0, 0.9 + rng.uniform(0, 0.5), GRASS, 3,
              Matrix.Rotation(rng.uniform(-0.3, 0.3), 4, "X"))
    return k


def kit_reeds():
    k = Kit()
    rng = random.Random(6)
    for i in range(16):
        x, y = rng.uniform(-2.5, 2.5), rng.uniform(-2.5, 2.5)
        k.cyl((x, y, 1.0), 0.05, 0.01, 2.0 + rng.uniform(0, 1), GRASS, 3)
    return k


def kit_lotus():
    k = Kit()
    rng = random.Random(7)
    for i in range(10):
        x, y = rng.uniform(-6, 6), rng.uniform(-6, 6)
        k.cyl((x, y, 0.02), rng.uniform(0.4, 0.8), rng.uniform(0.4, 0.8), 0.04, GRASS, 10)
        if i % 3 == 0:
            k.blob((x + 0.3, y, 0.25), 0.22, MARBLE, 1, 0.3, 0.8, rng)
    return k


def kit_road_seg(w):
    k = Kit()
    k.box((0, 0, 0), (w, 9.0, 0.6), GROUND)
    return k


def kit_cart():
    k = Kit()
    k.box((0, 0, 1.3), (2.2, 3.6, 0.2), WOOD)
    for sx in (-1, 1):
        k.box((sx * 1.05, 0, 1.7), (0.1, 3.6, 0.6), WOOD)
        k.cyl((sx * 1.25, 0.2, 0.75), 0.75, 0.75, 0.12, WOOD, 12, Matrix.Rotation(math.pi / 2, 4, "Y"))
    k.limb((0, -1.8, 1.25), (0, -4.6, 1.0), 0.08, 0.06, WOOD, 6)
    k.lathe([(1.15, 0), (1.2, 0.9), (0.9, 1.6), (0.01, 1.8)], (0, 0.3, 1.4), THATCH, 10)
    k.box((0, 0.4, 1.7), (1.8, 1.4, 0.6), SAFF)
    return k


def kit_awning():
    k = Kit()
    for x in (-2.5, 2.5):
        for y in (-2, 2):
            k.limb((x, y, -0.3), (x, y, 2.6 if y < 0 else 3.0), 0.06, 0.05, WOOD, 5)
    k.box((0, 0, 2.85), (5.6, 4.6, 0.06), RED, 0)
    for i in range(4):
        pot(k, -1.5 + i, 1.2, 0, 1.1)
    return k


def kit_field(seed):
    k = Kit()
    rng = random.Random(seed)
    w, d = 70, 45
    k.box((0, 0, 0.1), (w, d, 0.4), GROUND)
    m = rng.choice((GRASS, SAFF, GRASS, MOSS))
    for i in range(int(d / 3)):
        k.box((0, -d / 2 + 1.5 + i * 3, 0.45), (w - 2, 1.4, 0.4), m)
    for sx in (-1, 1):
        k.box((sx * w / 2, 0, 0.4), (1.2, d, 0.6), GRASS)
    return k


def kit_haystack():
    k = Kit()
    k.lathe([(2.0, 0), (2.2, 1.5), (1.6, 3.2), (0.4, 4.2), (0.01, 4.4)], (0, 0, 0), THATCH, 10)
    return k


def kit_banner():
    k = Kit()
    k.limb((0, 0, 0), (0, 0, 9), 0.1, 0.07, WOOD, 6)
    k.box((1.3, 0, 8.0), (2.6, 0.05, 1.6), SAFF)
    k.kalash(0, 0, 9, 0.25)
    return k


# ---------------------------------------------------------------- build
def build(W):
    rng = random.Random(1912)
    t = kit_terrain()
    W.piece("terrain", t)
    W.put("terrain")
    W.piece("ridges", kit_ridges()); W.put("ridges")
    W.piece("lake", kit_lake()); W.put("lake")
    W.piece("moat", kit_moat()); W.put("moat", CITY_C[0], CITY_C[1], MOAT_Z)

    # --- city wall ring
    W.piece("wall40", kit_wall(40.0))
    W.piece("wall37", kit_wall(560.0 / 15))
    W.piece("tower", kit_tower())
    W.piece("gate", kit_gate())
    W.piece("bridge", kit_bridge())
    W.piece("banner", kit_banner())
    for y, yaw in ((CITY_Y0, 0), (CITY_Y1, 180)):
        for i in range(19):
            x = -360 + 40 * i
            if i == 9:
                W.put("gate", x, y, 0, yaw)
            else:
                W.put("wall40", x, y, 0, yaw)
    for x, yaw in ((-CITY_X, -90), (CITY_X, 90)):
        L = 560.0 / 15
        for i in range(15):
            y = CITY_Y0 + L * (i + 0.5)
            if i == 7:
                W.put("gate", x, y, 0, yaw)
            else:
                W.put("wall37", x, y, 0, yaw)
    for i in range(20):
        for y in (CITY_Y0, CITY_Y1):
            x = -380 + 40 * i
            if abs(x) > 20:
                W.put("tower", x, y, 0, 0)
                if i % 4 == 0:
                    W.put("banner", x, y, 23.5)
    for j in range(1, 15):
        for x in (-CITY_X, CITY_X):
            y = CITY_Y0 + 560.0 / 15 * j
            if abs(y - CITY_C[1]) > 25:
                W.put("tower", x, y, 0, 0)
    for (x, y, yaw) in ((0, CITY_Y0 - 42, 0), (0, CITY_Y1 + 42, 0), (-CITY_X - 42, -450, 90), (CITY_X + 42, -450, 90)):
        W.put("bridge", x, y, -0.2, yaw)

    # --- palace compound
    W.piece("palace", kit_palace())
    W.piece("compound", kit_compound())
    W.piece("dice_pavilion", kit_dice_pavilion())
    W.piece("kitchen", kit_kitchen())
    W.piece("pot", kit_pot())
    W.piece("jar", kit_jar())
    W.put("compound", 0, -450, 0.3)
    W.put("palace", 0, -470, 0.3)
    W.put("dice_pavilion", 62, -418, 0.3)
    W.put("kitchen", -62, -418, 0.3)
    kx, ky = -62, -418
    for i in range(11):                 # rows of pots along the lean-to and stacked by the hearths
        for j in range(4):
            W.put("pot", kx - 13 + i * 2.6 + rng.uniform(-0.3, 0.3), ky + 3.5 - j * 1.4, 0.4, rng.uniform(0, 360), rng.uniform(0.7, 1.3))
    for i in range(8):
        W.put("jar", kx - 14 + i * 1.8, ky - 10.5, 0.4, rng.uniform(0, 360), rng.uniform(0.85, 1.1))
    for i in range(30):
        W.put("pot", kx + rng.uniform(-14, 14), ky + rng.uniform(-9, 2), 0.4, rng.uniform(0, 360), rng.uniform(0.6, 1.2))
    for (x, y) in ((-30, -495), (30, -495), (-60, -500), (60, -500)):
        W.put("banner", x, y, 4.6)

    # --- streets and houses
    for kind in range(4):
        for v in range(2):
            W.piece(f"house{kind}{v}", kit_house(kind, random.Random(kind * 10 + v)))
    W.piece("street", kit_road_seg(10.0))
    W.piece("road", kit_road_seg(6.0))
    nh = 0
    for j, y0 in enumerate(range(-710, -185, 34)):
        for x0 in range(-358, 359, 13):
            for side in (-1, 1):
                x, y = x0 + rng.uniform(-1.2, 1.2), y0 + side * 10
                if abs(x) < 16 or abs(y - CITY_C[1]) < 14:
                    continue
                if abs(x) < 112 and abs(y - CITY_C[1]) < 82:
                    continue
                if rng.random() < 0.12:
                    continue
                kind = rng.choices((0, 1, 2, 3), (5, 3, 1.4, 1.2))[0]
                if kind == 3 and (x0 // 13) % 2:
                    continue
                W.put(f"house{kind}{rng.randrange(2)}", x, y, 0.15, 180 if side < 0 else 0)
                nh += 1
    for i in range(63):                       # paved avenues
        y = CITY_Y0 + 4.5 + i * 8.9
        if abs(y - CITY_C[1]) > 66:
            W.put("street", 0, y, -0.2, 0)
    for i in range(86):
        x = -CITY_X + 4.5 + i * 8.9
        if abs(x) > 96:
            W.put("street", x, CITY_C[1], -0.2, 90)
    # trees inside the city (courtyards)
    W.piece("tree_sal", kit_tree(0, 22, 1))
    W.piece("tree_kadamba", kit_tree(1, 14, 2))
    W.piece("tree_ashoka", kit_tree(2, 12, 3))
    W.piece("banyan", kit_banyan())
    for i in range(140):
        x, y = rng.uniform(-360, 360), rng.uniform(-710, -190)
        if abs(x) < 20 or abs(y + 450) < 20 or (abs(x) < 110 and abs(y + 450) < 80):
            continue
        W.put(rng.choice(("tree_kadamba", "tree_ashoka")), x, y, 0, rng.uniform(0, 360), rng.uniform(0.6, 0.9))

    # --- forest road north and the travellers' shed
    global SHED
    for i in range(len(ROAD) - 1):
        (x0, y0), (x1, y1) = ROAD[i], ROAD[i + 1]
        x, y = (x0 + x1) / 2, (y0 + y1) / 2
        if MOAT_IN - 6 < city_d(x, y) < MOAT_OUT + 6:
            continue
        W.put("road", x, y, ground_z(x, y) - 0.1, math.degrees(math.atan2(y1 - y0, x1 - x0)) + 90)
    # shed: beside the road where it passes (-470, 690)
    best = min(range(len(ROAD)), key=lambda i: (ROAD[i][0] + 455) ** 2 + (ROAD[i][1] - 655) ** 2)
    (ax, ay), (bx, by) = ROAD[best], ROAD[best + 1]
    d = Vector((bx - ax, by - ay)).normalized()
    perp = Vector((d.y, -d.x))
    SHED = (ax + perp.x * 15, ay + perp.y * 15)
    W.piece("shed", kit_shed())
    road_yaw = math.degrees(math.atan2(d.y, d.x))
    W.put("shed", SHED[0], SHED[1], ground_z(*SHED) + 0.05, road_yaw)
    W.put("banyan", SHED[0] - perp.x * 30 + d.x * 22, SHED[1] - perp.y * 30 + d.y * 22, ground_z(*SHED) - 0.3, 40)

    # --- caravan track and lake camp
    for i in range(len(TRACK) - 1):
        (x0, y0), (x1, y1) = TRACK[i], TRACK[i + 1]
        x, y = (x0 + x1) / 2, (y0 + y1) / 2
        W.put("road", x, y, ground_z(x, y) - 0.1, math.degrees(math.atan2(y1 - y0, x1 - x0)) + 90)
    W.piece("cart", kit_cart())
    W.piece("awning", kit_awning())
    for i in range(14):
        a = math.radians(200 + i * 7)
        x = LAKE_C[0] + math.cos(a) * LAKE_R[0] * 1.42 + rng.uniform(-6, 6)
        y = LAKE_C[1] + math.sin(a) * LAKE_R[1] * 1.42 + rng.uniform(-6, 6)
        W.put("cart", x, y, ground_z(x, y), rng.uniform(0, 360))
        if i % 2 == 0:
            W.put("awning", x + 8, y + 5, ground_z(x + 8, y + 5), rng.uniform(0, 360))
    W.piece("reeds", kit_reeds())
    W.piece("lotus", kit_lotus())
    for i in range(170):
        a = rng.uniform(0, 6.283)
        r = rng.uniform(1.08, 1.24)
        x, y = LAKE_C[0] + math.cos(a) * LAKE_R[0] * r, LAKE_C[1] + math.sin(a) * LAKE_R[1] * r
        W.put("reeds", x, y, LAKE_Z - 0.5, rng.uniform(0, 360), rng.uniform(0.8, 1.4))
    for i in range(60):
        a = rng.uniform(0, 6.283)
        r = rng.uniform(0.5, 1.0)
        W.put("lotus", LAKE_C[0] + math.cos(a) * LAKE_R[0] * r, LAKE_C[1] + math.sin(a) * LAKE_R[1] * r, LAKE_Z + 0.03, rng.uniform(0, 360))

    # --- fields to the south and east, outside the moat
    for s in range(3):
        W.piece(f"field{s}", kit_field(40 + s))
    W.piece("haystack", kit_haystack())
    for x in range(-1450, 1500, 78):
        for y in range(-1500, -820, 52):
            if rng.random() < 0.8:
                W.put(f"field{rng.randrange(3)}", x + rng.uniform(-4, 4), y, ground_z(x, y) - 0.2, rng.uniform(-6, 6))
                if rng.random() < 0.2:
                    W.put("haystack", x + 30, y + 18, ground_z(x + 30, y + 18), 0, rng.uniform(0.8, 1.2))

    # --- forest: tiled 60 m clumps north, scattered single trees elsewhere
    for s in range(5):
        W.piece(f"clump{s}", kit_clump(100 + s))
    W.piece("bush0", kit_bush(1)); W.piece("bush1", kit_bush(2))
    W.piece("rock0", kit_rock(1)); W.piece("rock1", kit_rock(2))
    W.piece("grass", kit_grass())
    nclump = 0
    step = 52.0
    gy = -1580.0
    while gy < 1600:
        gx = -1580.0
        while gx < 1600:
            x, y = gx + rng.uniform(-10, 10), gy + rng.uniform(-10, 10)
            gx += step
            if city_d(x, y) < 160 or lake_f(x, y) < 1.6 or near_path(x, y, ROAD, 40) or near_path(x, y, TRACK, 36):
                continue
            if math.hypot(x - SHED[0], y - SHED[1]) < 80:
                continue
            dens = 0.92 if y > -60 else (0.35 if y > -800 else 0.05)
            if x > 300 and y < 200:
                dens *= 0.4
            if rng.random() > dens:
                continue
            zc = min(ground_z(x + a, y + b) for a in (-26, 0, 26) for b in (-26, 0, 26))
            W.put(f"clump{rng.randrange(5)}", x, y, zc, rng.uniform(0, 360), rng.uniform(0.9, 1.1))
            nclump += 1
        gy += step
    nsingle = 0
    tries = 0
    while nsingle < 1100 and tries < 20000:
        tries += 1
        x, y = rng.uniform(-1580, 1580), rng.uniform(-1580, 1580)
        dc = city_d(x, y)
        ds = math.hypot(x - SHED[0], y - SHED[1])
        if dc < 75 or lake_f(x, y) < 1.3 or near_path(x, y, ROAD, 9) or near_path(x, y, TRACK, 8) or ds < 32 or near_cam(x, y, 16):
            continue
        near = ds < 120 or near_path(x, y, ROAD, 60) or lake_f(x, y) < 2.2 or dc < 260
        if not near and rng.random() < 0.85:
            continue
        nm = rng.choices(("tree_sal", "tree_kadamba", "tree_ashoka"), (4, 3, 2))[0]
        W.put(nm, x, y, ground_z(x, y), rng.uniform(0, 360), rng.uniform(0.75, 1.2))
        nsingle += 1
    nsmall = 0
    while nsmall < 1300:
        if rng.random() < 0.45:   # concentrate small cover around the shed clearing and the road
            a, r = rng.uniform(0, 6.283), rng.uniform(9, 110)
            x, y = SHED[0] + math.cos(a) * r, SHED[1] + math.sin(a) * r
        else:
            x, y = rng.uniform(-1500, 1500), rng.uniform(-800, 1500)
        if city_d(x, y) < 70 or lake_f(x, y) < 1.15 or near_path(x, y, ROAD, 6) or math.hypot(x - SHED[0], y - SHED[1]) < 8 or near_cam(x, y, 24):
            continue
        nm = rng.choices(("bush0", "bush1", "rock0", "rock1", "grass"), (3, 3, 1, 1, 4))[0]
        W.put(nm, x, y, ground_z(x, y) - 0.1, rng.uniform(0, 360), rng.uniform(0.45, 0.95))
        nsmall += 1
    return {"houses": nh, "forest_clumps": nclump, "single_trees": nsingle, "small_cover": nsmall}


def near_cam(x, y, r):
    return math.hypot(x - SHED[0] - CAM_OFF[0], y - SHED[1] - CAM_OFF[1]) < r


# ---------------------------------------------------------------- render
def render(path, samples):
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
        sc.cycles.use_denoising = False
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 960, 540, 100
    try:
        sc.view_settings.view_transform = "Standard"
        sc.view_settings.look = "Medium Contrast"
    except TypeError:
        pass
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 85
    sc.render.filepath = path
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    return round(time.time() - t0, 1)


def tris(me):
    return sum(len(p.vertices) - 2 for p in me.polygons)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    out = argv[0] if argv and not argv[0].startswith("--") else HERE
    no_render = "--no-render" in argv
    samples = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 16
    t0 = time.time()
    W = World(SLUG, seed=1912)
    W.mats = wl.materials(haze_rgb=(0.88, 0.80, 0.72), haze_dist=4800.0, haze_max=0.62, haze_strength=1.0)
    counts = build(W)
    W.sky(16, 248, zenith=(0.30, 0.42, 0.68), horizon=(0.90, 0.80, 0.70), glow=(1.0, 0.72, 0.42),
          glow_power=10.0, glow_strength=0.8, ground=(0.90, 0.80, 0.70), sun_strength=3.6, sun_rgb=(1.0, 0.86, 0.66))
    build_s = round(time.time() - t0, 1)
    sx, sy = SHED
    sz = ground_z(sx, sy)
    cams = {
        "wide": {"loc": (-820.0, -1560.0, 430.0), "target": (60.0, 120.0, 0.0), "lens": 24},
        "shed": {"loc": (sx + CAM_OFF[0], sy + CAM_OFF[1], sz + 3.4), "target": (sx - 4.0, sy + 6.0, sz + 2.2), "lens": 28},
    }
    usage = os.path.join("world", "megaworlds", SLUG)
    renders = []
    os.makedirs(os.path.join(out, "renders"), exist_ok=True)
    for key, c in cams.items():
        cam = W.camera(c["loc"], c["target"], c["lens"])
        cam.name = f"CAM_{key}"
        if not no_render:
            path = os.path.join(out, "renders", f"Nishadha_{key}.jpg")
            secs = render(path, samples)
            renders.append({"view": key, "file": f"renders/Nishadha_{key}.jpg", "seconds": secs, "samples": samples})
            print("rendered", key, secs, "s", flush=True)
    bpy.context.scene.camera = bpy.data.objects["CAM_wide"]
    blend_dir = f"/mnt/project-files/megaworlds/{SLUG}"
    os.makedirs(blend_dir, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(blend_dir, f"{SLUG}.blend"), compress=True)
    use = {}
    for row in W.layout:
        use[row["piece"]] = use.get(row["piece"], 0) + 1
    pieces = [{"name": n, "tris": tris(me), "instances": use.get(n, 0)} for n, me in W.meshes.items()]
    idx = {
        "world": "L_Nishadha", "slug": SLUG, "nb3": "World 15 (NSD)", "episode": "s4e12_nala_and_damayanti",
        "terrain_size_m": TERRAIN, "far_ridges_radius_m": 7000,
        "instance_count": len(W.layout), "counts": counts,
        "unique_tris": sum(p["tris"] for p in pieces),
        "instanced_tris": sum(p["tris"] * p["instances"] for p in pieces),
        "pieces": pieces,
        "landmarks": {"city_centre": CITY_C, "city_rect_m": [760, 560], "palace": [0, -470], "dice_pavilion": [62, -418],
                      "kitchen_courtyard": [-62, -418], "travellers_shed": [round(sx, 1), round(sy, 1)],
                      "lake_centre": LAKE_C, "lake_radii_m": LAKE_R},
        "cameras": {k: {"loc": list(v["loc"]), "target": list(v["target"]), "lens": v["lens"]} for k, v in cams.items()},
        "build_seconds": build_s, "renders": renders, "blend": os.path.join(blend_dir, f"{SLUG}.blend"),
        "rebuild": f"/home/claude/mwtools/mw_bpy.sh {usage}/build_{SLUG}.py -- {usage}",
    }
    if no_render and os.path.exists(os.path.join(out, "world_index.json")):
        idx["renders"] = json.load(open(os.path.join(out, "world_index.json"))).get("renders", [])
    json.dump(idx, open(os.path.join(out, "world_index.json"), "w"), indent=1)
    print("instances", len(W.layout), "unique tris", idx["unique_tris"], "instanced tris", idx["instanced_tris"], "build s", build_s, counts, flush=True)


if __name__ == "__main__":
    main()
