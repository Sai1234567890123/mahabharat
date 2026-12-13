#!/usr/bin/env python3
"""L_Ganga: a multi-kilometre reach of the Ganga with a Yamuna dressing zone downstream.

Usage: mw_bpy.sh build_ganga.py -- <out_dir> [--no-render] [--samples N]
  (or: python3 build_ganga.py <out_dir> [--no-render] [--samples N] with bpy 5.x importable)

Layout: river flows west -> east along +X, centreline y = cy(x), origin at the middle of the reach.
South bank (y < cy) carries the sages' sitting place, the meeting ground and the rite shallows (x -900..-150)
and the Yamuna-dressed fishers' hamlet and ferry landing (x 1250..1850). Far (north) bank is a tree belt in haze.
No stone anywhere (canon): earth, sand, reed, thatch, timber and cloth only. Fixed seed 4242.
Writes <out_dir>/world_index.json, <out_dir>/renders/Ganga_<view>.jpg and /mnt/project-files/megaworlds/ganga/ganga.blend.
"""
import json
import math
import os
import random
import sys
import time

sys.path.insert(0, "/home/claude/mahabharat/world/cities")
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import worldlib as wl  # noqa: E402
from worldlib import (BARK, FOLIAGE, GRASS, GROUND, MARBLE, MOSS, RED, SAND, WATER, WOOD, Kit, World,  # noqa: E402
                      tree)

T0 = time.time()
SEED = 4242
SIZE = 4000.0
RES = 480
BLEND_DIR = "/mnt/project-files/megaworlds/ganga"

# --- look overrides (only in this process; worldlib file untouched) ---
wl.LOOK["MAT_Sandstone"] = ((0.80, 0.65, 0.44), 0.9, 0.0, 0.10, 0.15)   # pale river sand
wl.LOOK["MAT_Ground"] = ((0.47, 0.35, 0.23), 0.95, 0.0, 0.20, 0.3)      # earthen bank / wet sand
wl.LOOK["MAT_Grass"] = ((0.26, 0.31, 0.12), 0.9, 0.0, 0.30, 0.3)       # dry-season plain, kasha blades
wl.LOOK["MAT_Moss"] = ((0.56, 0.45, 0.27), 0.9, 0.0, 0.20, 0.3)        # thatch, grass mats
wl.LOOK["MAT_Red"] = ((0.55, 0.22, 0.10), 0.8, 0.0, 0.12, 0.1)         # terracotta pots
wl.LOOK["MAT_Marble"] = ((0.90, 0.88, 0.82), 0.8, 0.0, 0.05, 0.05)     # undyed cloth, silver reed plumes
wl.LOOK["MAT_Foliage"] = ((0.10, 0.22, 0.06), 0.6, 0.0, 0.35, 0.4)


# ------------------------------------------------------------------ river geometry
def cy(x):
    return 140 * math.sin(x / 700) + 50 * math.sin(x / 260 + 1.3)


def hw(x):
    return 400 + 50 * math.sin(x / 530 + 0.7)


def shore_w(x, south):
    return 170 + 50 * math.sin(x / 410) if south else 140 + 40 * math.sin(x / 380 + 2)


BANK_W = 28.0
PLAIN_Z = 8.75
# sandbars: x, offset from centreline, rx, ry (the 1210 one is the long spit that closes the Yamuna reach)
BARS = [(-1500, 80, 260, 70), (-900, -150, 200, 50), (-380, 200, 300, 75), (150, -40, 380, 90),
        (700, 210, 220, 60), (1000, -210, 180, 45), (1210, -90, 70, 390), (1700, 150, 260, 70)]
RITE = (-480, -170)   # x-range of the rite shallows below the meeting ground


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def zone(x, y):
    """Returns (kind, t, side) with kind in bed/shore/bank/plain; side -1 south, +1 north."""
    d = y - cy(x)
    side = -1 if d < 0 else 1
    a, W = abs(d), hw(x)
    S = shore_w(x, side < 0)
    if a < W:
        return "bed", a / W, side
    if a < W + S:
        return "shore", (a - W) / S, side
    if a < W + S + BANK_W:
        return "bank", (a - W - S) / BANK_W, side
    return "plain", a - W - S - BANK_W, side


def ground_z(x, y):
    kind, t, side = zone(x, y)
    d = y - cy(x)
    if kind == "bed":
        z = -3.8 * (1 - t * t) - 0.15
        if side < 0 and RITE[0] - 120 < x < RITE[1] + 120 and t > 0.8:   # broad shallow shelf for the water rite
            z = max(z, -0.15 - 2.2 * (1 - t))
        for bx, bd, rx, ry in BARS:
            f = ((x - bx) / rx) ** 2 + ((d - bd) / ry) ** 2
            if f < 1:
                z = max(z, -0.3 + 0.95 * (1 - f) ** 0.7)
        return z
    if kind == "shore":
        return -0.15 + 1.9 * t ** 1.3 + 0.08 * math.sin(x * 0.05 + y * 0.03)
    if kind == "bank":
        return 1.75 + (PLAIN_Z - 1.75) * smooth(t)
    return PLAIN_Z + 0.6 * math.sin(x / 170) * math.cos(y / 230) + 0.3 * math.sin(x / 61 + y / 47)


def point_at(x, side, dist_from_water):
    """World y for a point dist_from_water metres inland from the water line (negative = into the river)."""
    return cy(x) + side * (hw(x) + dist_from_water)


# ------------------------------------------------------------------ kit
def kit_terrain(k):
    k.terrain(SIZE, RES, ground_z, SAND)
    for f in k.bm.faces:
        c = f.calc_center_median()
        n = f.normal
        nz = abs(n.z) if n.length > 0 else 1
        if nz < 0.93:
            f.material_index = GROUND
        elif c.z < 0.22:
            f.material_index = GROUND if c.z > -0.6 else SAND
        elif c.z > 7.4:
            f.material_index = GRASS if (math.sin(c.x / 90) + math.cos(c.y / 70) + math.sin((c.x + c.y) / 33)) > -0.9 else GROUND


def kit_water(k):
    k.plane((0, 0, 0), 16000, 16000, WATER)


def kit_far_plain(k):
    """Flat plain ring outside the 4 km terrain square, with a gap for the river, so the haze has land to eat."""
    h, F, z = SIZE / 2, 8000.0, PLAIN_Z - 0.6
    k.plane((0, (h + F) / 2, z), 2 * F, F - h, GRASS)
    k.plane((0, -(h + F) / 2, z), 2 * F, F - h, GRASS)
    for sx in (-1, 1):
        x = sx * h
        top_n = cy(x) + hw(x) + shore_w(x, False) + BANK_W
        top_s = cy(x) - hw(x) - shore_w(x, True) - BANK_W
        cx = sx * (h + F) / 2
        k.plane((cx, (top_n + h) / 2, z), F - h, h - top_n, GRASS)
        k.plane((cx, (top_s - h) / 2, z), F - h, top_s + h, GRASS)
        k.plane((cx, (top_n + cy(x) + hw(x)) / 2, 0.4), F - h, top_n - cy(x) - hw(x), SAND)
        k.plane((cx, (top_s + cy(x) - hw(x)) / 2, 0.4), F - h, cy(x) - hw(x) - top_s, SAND)
    k.open_surface = True


def kit_reeds(k, rng, n=26, h=2.8, plume=True):
    """Kasha / kans clump (Saccharum spontaneum): leaning blades, silver plumes."""
    for _ in range(n):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(0, 0.9)
        bx, by = math.cos(a) * r, math.sin(a) * r
        hh = h * rng.uniform(0.6, 1.1)
        lean = rng.uniform(0.1, 0.5) * hh
        tip = (bx + math.cos(a) * lean, by + math.sin(a) * lean, hh)
        k.limb((bx, by, -0.1), tip, 0.035, 0.008, GRASS, 3)
        if plume and rng.random() < 0.55:
            t2 = (tip[0] + math.cos(a) * 0.35, tip[1] + math.sin(a) * 0.35, hh + 0.55)
            k.limb(tip, t2, 0.07, 0.01, MARBLE, 4)


def kit_tuft(k, rng):
    for _ in range(9):
        a = rng.uniform(0, 2 * math.pi)
        L = rng.uniform(0.4, 0.8)
        k.limb((0, 0, -0.05), (math.cos(a) * 0.25, math.sin(a) * 0.25, L), 0.03, 0.005, GRASS, 3)


def kit_tree(k, rng, h, spread, banyan=False):
    tree(k, 0, 0, 0, h, rng, spread, FOLIAGE, banyan)


def hull(k, L=6.0, W=0.8, H=0.55, n=10):
    """Dugout / plank boat hull: U-sections along X tapering to points; open top."""
    bm = k.bm
    rows = []
    for i in range(n + 1):
        x = -L / 2 + L * i / n
        s = max(0.02, 1 - (2 * x / L) ** 2) ** 0.6
        w = W / 2 * s
        zb = -0.3 + 0.15 * (2 * x / L) ** 4
        top = H - 0.3 + 0.12 * (2 * x / L) ** 2
        pts = [(-w, top), (-w * 0.85, (top + zb) / 2), (0, zb), (w * 0.85, (top + zb) / 2), (w, top)]
        rows.append([bm.verts.new((x, py, pz)) for py, pz in pts])
    for a, b in zip(rows, rows[1:]):
        for j in range(4):
            bm.faces.new((a[j], b[j], b[j + 1], a[j + 1])).material_index = WOOD
    k.open_surface = True


def kit_boat(k):
    hull(k)
    for x in (-1.5, 0.2, 1.6):
        k.box((x, 0, 0.12), (0.18, 0.7, 0.05), WOOD)
    k.cyl((2.6, 0.3, 0.2), 0.03, 0.03, 3.2, WOOD, 5,  # a pole lying across
          Vector((0, 0, 1)).rotation_difference(Vector((-1, 0, 0.12))).to_matrix().to_4x4())


def kit_ferry(k):
    for y in (-1.3, 1.3):
        b = Kit()
        hull(b, 9.0, 1.0, 0.6)
        import bmesh
        bmesh.ops.translate(b.bm, verts=b.bm.verts, vec=(0, y, 0))
        tmp = bpy.data.meshes.new("tmp_hull")
        b.bm.to_mesh(tmp)
        b.bm.free()
        k.bm.from_mesh(tmp)
        bpy.data.meshes.remove(tmp)
    k.box((0, 0, 0.32), (6.5, 3.6, 0.1), WOOD)
    for x in (-3, 3):
        for y in (-1.7, 1.7):
            k.box((x, y, 0.75), (0.1, 0.1, 0.8), WOOD)
    k.box((0, -1.7, 1.1), (6.2, 0.08, 0.08), WOOD)
    k.box((0, 1.7, 1.1), (6.2, 0.08, 0.08), WOOD)
    k.open_surface = True


def kit_hut(k, rng):
    """Round reed-and-mud fisher's hut with conical thatch; door faces -Y."""
    r = rng.uniform(1.9, 2.4)
    k.cyl((0, 0, 0.9), r, r, 1.8, GROUND, 14)
    k.cyl((0, 0, 1.8 + 1.3), r + 0.6, 0.08, 2.6, MOSS, 14)
    k.box((0, -r + 0.02, 0.75), (0.8, 0.12, 1.5), BARK)
    k.box((0, 0, 0.04), (2 * r + 1.4, 2 * r + 1.4, 0.08), GROUND)


def kit_netrack(k):
    for x in (-2.0, 2.0):
        k.cyl((x, 0, 1.1), 0.06, 0.05, 2.3, WOOD, 6)
    k.cyl((0, 0, 2.2), 0.04, 0.04, 4.6, WOOD, 6, Vector((0, 0, 1)).rotation_difference(Vector((1, 0, 0))).to_matrix().to_4x4())
    bm = k.bm
    rows = []
    for j in range(5):
        z = 2.15 - 1.7 * j / 4
        rows.append([bm.verts.new((-1.9 + 3.8 * i / 6, 0.05 * math.sin(i + j), z - 0.12 * math.sin(math.pi * i / 6))) for i in range(7)])
    for a, b in zip(rows, rows[1:]):
        for i in range(6):
            bm.faces.new((a[i], a[i + 1], b[i + 1], b[i])).material_index = BARK
    k.open_surface = True


def kit_jetty(k):
    """Timber ferry landing on piles, built from the shore (origin) out along +Y."""
    L = 38.0
    for y in range(0, int(L) + 1, 3):
        for x in (-1.4, 1.4):
            k.cyl((x, y, -0.6), 0.14, 0.12, 3.4, WOOD, 7)
    for i in range(int(L / 0.6)):
        k.box((0, 0.3 + i * 0.6, 1.05), (3.2, 0.5, 0.1), WOOD)
    for x in (-1.5, 1.5):
        k.box((x, L / 2, 0.92), (0.14, L, 0.18), WOOD)
    for y in (L - 1, L - 4):
        for x in (-1.7, 1.7):
            k.cyl((x, y, 1.4), 0.1, 0.08, 1.2, WOOD, 6)


def kit_awning(k):
    """Plain undyed cloth awning on six poles, ridge higher, sagging edges (meeting ground)."""
    w, d = 9.0, 6.0
    for x in (-w / 2, 0, w / 2):
        for y in (-d / 2, d / 2):
            k.cyl((x, y, 1.45), 0.06, 0.05, 2.9, WOOD, 6)
    k.cyl((0, 0, 1.8), 0.07, 0.06, 3.6, WOOD, 6)
    bm = k.bm
    rows = []
    nx, ny = 8, 6
    for j in range(ny + 1):
        v = j / ny
        row = []
        for i in range(nx + 1):
            u = i / nx
            z = 2.9 + 0.7 * (1 - abs(2 * v - 1)) - 0.18 * math.sin(math.pi * u * 2) ** 2
            row.append(bm.verts.new((-w / 2 - 0.3 + (w + 0.6) * u, -d / 2 - 0.3 + (d + 0.6) * v, z)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for i in range(nx):
            bm.faces.new((a[i], a[i + 1], b[i + 1], b[i])).material_index = MARBLE
    for x in (-w / 2, w / 2):   # guy ropes as thin rods
        for y in (-d / 2, d / 2):
            k.limb((x, y, 2.9), (x * 1.25, y * 1.6, 0), 0.012, 0.012, BARK, 3)
    k.box((0, 0, 0.02), (w - 1, d - 1, 0.04), MOSS)   # spread grass mat floor
    k.open_surface = True


def pot(k, x, y, z, s=1.0):
    k.lathe([(0.12 * s, 0), (0.25 * s, 0.12 * s), (0.27 * s, 0.25 * s), (0.14 * s, 0.42 * s), (0.11 * s, 0.48 * s),
             (0.14 * s, 0.52 * s), (0.02 * s, 0.53 * s)], (x, y, z), RED, 10)


def kit_pot(k):
    pot(k, 0, 0, 0)


def kit_sage_seat(k, rng):
    """Sages' sitting place at the water's edge: low earthen platform, grass mats, water pots, a small fire ring."""
    k.box((0, 0, 0.18), (9.0, 5.0, 0.36), GROUND)
    k.box((0, 0, 0.37), (8.4, 4.4, 0.04), GROUND)
    for i in range(6):
        a = math.pi * (0.15 + 0.7 * i / 5)
        k.box((math.cos(a) * 3.0, -math.sin(a) * 1.6 + 0.6, 0.41), (1.1, 0.75, 0.04), MOSS, rz=-a + math.pi / 2)
    for i in range(10):
        a = 2 * math.pi * i / 10
        k.box((math.cos(a) * 0.55, 0.3 + math.sin(a) * 0.55, 0.47), (0.22, 0.16, 0.14), GROUND, rz=a)
    for p in ((3.6, 1.8), (3.9, 1.3), (-3.8, 1.9)):
        pot(k, p[0], p[1], 0.39, 0.9)
    k.box((0, -2.9, 0.08), (2.0, 1.2, 0.16), GROUND)   # step down to the water


def kit_log(k, rng):
    L = rng.uniform(4, 7)
    k.limb((-L / 2, 0, 0.18), (L / 2, 0, 0.12), 0.22, 0.12, BARK, 7)
    k.limb((L * 0.2, 0, 0.18), (L * 0.35, 1.0, 0.5), 0.08, 0.03, BARK, 5)


def kit_pole(k):
    k.cyl((0, 0, 0.8), 0.08, 0.06, 2.6, WOOD, 6)


# ------------------------------------------------------------------ world
class Ganga(World):
    pass


def tri_count(me):
    return sum(len(p.vertices) - 2 for p in me.polygons)


def build(w):
    rng = random.Random(SEED)
    w.piece("terrain", (lambda k: (kit_terrain(k), k)[1])(Kit()))
    w.piece("water", (lambda k: (kit_water(k), k)[1])(Kit()))
    w.piece("far_plain", (lambda k: (kit_far_plain(k), k)[1])(Kit()))
    for name, fn in [("reeds_a", lambda k: kit_reeds(k, random.Random(1), 26, 2.9)),
                     ("reeds_b", lambda k: kit_reeds(k, random.Random(2), 34, 2.3)),
                     ("reeds_c", lambda k: kit_reeds(k, random.Random(3), 18, 3.2)),
                     ("reeds_low", lambda k: kit_reeds(k, random.Random(4), 20, 1.3, plume=False)),
                     ("tuft", lambda k: kit_tuft(k, random.Random(5))),
                     ("tree_a", lambda k: kit_tree(k, random.Random(6), 14, 1.0)),
                     ("tree_b", lambda k: kit_tree(k, random.Random(7), 19, 0.7)),
                     ("tree_c", lambda k: kit_tree(k, random.Random(8), 11, 1.2)),
                     ("banyan", lambda k: kit_tree(k, random.Random(9), 21, 1.7, True)),
                     ("boat", kit_boat), ("ferry", kit_ferry),
                     ("hut_a", lambda k: kit_hut(k, random.Random(10))),
                     ("hut_b", lambda k: kit_hut(k, random.Random(11))),
                     ("netrack", kit_netrack), ("jetty", kit_jetty), ("awning", kit_awning), ("pot", kit_pot),
                     ("sage_seat", lambda k: kit_sage_seat(k, random.Random(12))),
                     ("log_a", lambda k: kit_log(k, random.Random(13))),
                     ("log_b", lambda k: kit_log(k, random.Random(14))), ("pole", kit_pole)]:
        k = Kit()
        fn(k)
        w.piece(name, k)

    w.put("terrain")
    w.put("water")
    w.put("far_plain")

    # key places (south bank)
    xb = -700.0
    banyan_p = (xb, point_at(xb, -1, 48))
    sage_p = (xb + 8, point_at(xb + 8, -1, 14))
    meet_xs = [-450 + 34 * i for i in range(8)]
    jetty_x = 1500.0
    hero_cam = (-800.0, point_at(-800, -1, 6))
    excl = [(banyan_p, 26), (sage_p, 14), ((-330, point_at(-330, -1, 70)), 170), ((jetty_x, point_at(jetty_x, -1, 0)), 30),
            (hero_cam, 15)]

    def free(x, y):
        return all(math.hypot(x - p[0], y - p[1]) > r for p, r in excl)

    # sages' place, hero banyan, meeting ground
    w.put("banyan", banyan_p[0], banyan_p[1], ground_z(*banyan_p) - 0.3, 20, 1.0)
    w.put("sage_seat", sage_p[0], sage_p[1], ground_z(*sage_p) - 0.15, -4)
    for i, x in enumerate(meet_xs):
        for j in range(2 if i % 3 else 1):
            y = point_at(x, -1, 55 + 22 * j + rng.uniform(-4, 4))
            w.put("awning", x + rng.uniform(-3, 3), y, ground_z(x, y) - 0.05, rng.uniform(-6, 6))
    for i in range(30):   # pots along the rite shallows
        x = rng.uniform(RITE[0], RITE[1])
        y = point_at(x, -1, rng.uniform(2, 9))
        w.put("pot", x, y, ground_z(x, y) - 0.03, rng.uniform(0, 360), rng.uniform(0.8, 1.2))
    for i in range(16):
        x = rng.uniform(-520, -150)
        y = point_at(x, -1, rng.uniform(-1, 1))
        w.put("pole", x, y, ground_z(x, y) - 0.4, 0, rng.uniform(0.9, 1.2))

    # Yamuna dressing: fishers' hamlet on the bank top, nets on the shore, boats, ferry landing
    huts = []
    tries = 0
    while len(huts) < 40 and tries < 3000:
        tries += 1
        x = rng.uniform(1280, 1880)
        off = hw(x) + shore_w(x, True) + BANK_W + rng.uniform(6, 110)
        y = cy(x) - off
        if all(math.hypot(x - a, y - b) > 10 for a, b in huts):
            huts.append((x, y))
            w.put(rng.choice(["hut_a", "hut_b"]), x, y, ground_z(x, y) - 0.05, rng.uniform(-40, 40) + 0, rng.uniform(0.9, 1.15))
    excl.extend(((h, 6) for h in huts))
    for i in range(26):
        x = rng.uniform(1260, 1880)
        y = point_at(x, -1, rng.uniform(25, 90))
        if free(x, y):
            w.put("netrack", x, y, ground_z(x, y) - 0.1, rng.uniform(-20, 20))
    jy = point_at(jetty_x, -1, 4)
    w.put("jetty", jetty_x, jy, 0, math.degrees(math.atan2(-(cy(jetty_x + 5) - cy(jetty_x - 5)), 10)) * 0)
    w.put("ferry", jetty_x + 4.5, jy + 33, 0.05, 0)
    for i in range(20):   # beached at the hamlet
        x = rng.uniform(1260, 1880)
        y = point_at(x, -1, rng.uniform(1, 8))
        if free(x, y):
            w.put("boat", x, y, max(0.0, ground_z(x, y)) + 0.22, rng.uniform(60, 120), rng.uniform(0.9, 1.2))
    for i in range(14):   # out on the dark water
        x = rng.uniform(1300, 1950)
        y = point_at(x, -1, -rng.uniform(30, 500))
        if ground_z(x, y) < -0.8:
            w.put("boat", x, y, 0.0, rng.uniform(0, 360), rng.uniform(0.9, 1.2))
    for i in range(24):   # elsewhere on the Ganga
        x = rng.uniform(-1900, 1150)
        side = rng.choice((-1, 1))
        y = point_at(x, side, -rng.uniform(20, 300))
        if ground_z(x, y) < -0.8:
            w.put("boat", x, y, 0.0, rng.uniform(0, 360), rng.uniform(0.9, 1.2))
    for i in range(8):   # beached by the meeting ground
        x = rng.uniform(-560, -140)
        y = point_at(x, -1, rng.uniform(0, 5))
        w.put("boat", x, y, max(0.0, ground_z(x, y)) + 0.22, rng.uniform(70, 110))
    for i in range(30):
        x = rng.uniform(1260, 1880)
        y = point_at(x, -1, rng.uniform(-1.5, 1.5))
        w.put("pole", x, y, ground_z(x, y) - 0.5, 0, rng.uniform(0.8, 1.3))

    # reed beds: bank foot, water edge, shallows, sandbars
    reed_names = ["reeds_a", "reeds_b", "reeds_c", "reeds_low"]
    n_reed = 0
    for i in range(5200):
        x = rng.uniform(-1990, 1990)
        side = rng.choice((-1, 1))
        r = rng.random()
        if r < 0.5:
            y = cy(x) + side * (hw(x) + shore_w(x, side < 0) * rng.uniform(0.72, 1.0))
        elif r < 0.82:
            y = point_at(x, side, rng.uniform(-6, 12))
        else:
            bx, bd, rx, ry = rng.choice(BARS)
            a, rr = rng.uniform(0, 2 * math.pi), math.sqrt(rng.random()) * 0.75
            x, y = bx + math.cos(a) * rx * rr, cy(bx + math.cos(a) * rx * rr) + bd + math.sin(a) * ry * rr
        if abs(y) > 1990 or abs(x) > 1990:
            continue
        if math.sin(x / 37 + side) + math.sin(x / 91 + 2 * side) + 0.6 * math.sin(y / 23) < -0.5:
            continue
        if not free(x, y) or RITE[0] < x < RITE[1] and side < 0 and zone(x, y)[0] == "bed":
            continue
        z = ground_z(x, y)
        if z < -0.9:
            continue
        w.put(rng.choice(reed_names), x, y, z - 0.05, rng.uniform(0, 360), rng.uniform(0.8, 1.35))
        n_reed += 1

    # trees: grove belts on both plains, densest near the bank top
    n_tree = 0
    for i in range(2300):
        x = rng.uniform(-1990, 1990)
        side = rng.choice((-1, 1))
        o = 6 + 1300 * rng.random() ** 1.7
        y = cy(x) + side * (hw(x) + shore_w(x, side < 0) + BANK_W + o)
        if abs(y) > 1990:
            continue
        if math.sin(x / 120 + 3 * side) + math.cos(y / 140) + 0.8 * math.sin((x - y) / 57) < -0.3 and o > 40:
            continue
        if not free(x, y) or any(math.hypot(x - a, y - b) < 9 for a, b in huts):
            continue
        name = rng.choices(["tree_a", "tree_b", "tree_c", "banyan"], [5, 4, 4, 0.25])[0]
        w.put(name, x, y, ground_z(x, y) - 0.3, rng.uniform(0, 360), rng.uniform(0.75, 1.3))
        n_tree += 1
    for i in range(900):   # tufts on the plain edge and upper shore
        x = rng.uniform(-1990, 1990)
        side = rng.choice((-1, 1))
        y = cy(x) + side * (hw(x) + shore_w(x, side < 0) + BANK_W + rng.uniform(-60, 80))
        if abs(y) < 1990 and free(x, y):
            w.put("tuft", x, y, ground_z(x, y) - 0.05, rng.uniform(0, 360), rng.uniform(0.8, 1.6))
    for i in range(160):   # driftwood
        x = rng.uniform(-1990, 1990)
        side = rng.choice((-1, 1))
        y = point_at(x, side, rng.uniform(1, 70))
        if abs(y) < 1990 and free(x, y):
            w.put(rng.choice(["log_a", "log_b"]), x, y, ground_z(x, y) - 0.05, rng.uniform(0, 360), rng.uniform(0.8, 1.3))
    return {"banyan": banyan_p, "sage": sage_p, "hero_cam": hero_cam, "reeds": n_reed, "trees": n_tree, "jetty_x": jetty_x}


def patch_water():
    """River jade upstream blending to dark Yamuna water east of the spit (x 1150..1350)."""
    m = bpy.data.materials["MAT_Water"]
    N, L = m.node_tree.nodes, m.node_tree.links
    p = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    tc = next(n for n in N if n.type == "TEX_COORD")
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Object"], sep.inputs[0])
    mr = N.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 1150
    mr.inputs["From Max"].default_value = 1350
    L.new(sep.outputs["X"], mr.inputs["Value"])
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs[6].default_value = (0.20, 0.42, 0.37, 1)
    mix.inputs[7].default_value = (0.025, 0.075, 0.07, 1)
    L.new(mr.outputs["Result"], mix.inputs[0])
    L.new(mix.outputs[2], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.08


def set_render(samples):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 1
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.03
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
    sc.view_settings.exposure = 0.0
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 85


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    out = os.path.abspath(argv[0]) if argv and not argv[0].startswith("--") else os.path.dirname(os.path.abspath(__file__))
    no_render = "--no-render" in argv
    samples = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 16

    w = Ganga("ganga", SEED)
    w.mats = wl.materials(haze_rgb=(0.98, 0.80, 0.62), haze_dist=2800, haze_max=0.75, haze_strength=1.0,
                          water_rgb=(0.20, 0.42, 0.37))
    patch_water()
    info = build(w)
    w.sky(13, 250, zenith=(0.16, 0.34, 0.75), horizon=(1.0, 0.80, 0.60), glow=(1.0, 0.66, 0.36), glow_power=10,
          glow_strength=0.8, ground=(0.98, 0.80, 0.62), sun_strength=7.0, sun_rgb=(1.0, 0.84, 0.62), curve=0.3)
    t_build = round(time.time() - T0, 1)

    # cameras
    xw = -1750.0
    wide_loc = (xw, point_at(xw, -1, shore_w(xw, True) + BANK_W + 40), PLAIN_Z + 70)
    wide_tgt = (700.0, cy(700) + 60, -160.0)
    hc = info["hero_cam"]
    hero_loc = (hc[0], hc[1], ground_z(*hc) + 2.4)
    tx = -690.0
    hero_tgt = (tx, point_at(tx, -1, 40), 6.0)
    cams = {"wide": (wide_loc, wide_tgt, 26), "hero": (hero_loc, hero_tgt, 32)}
    w.camera(wide_loc, wide_tgt, 24)
    bpy.context.scene.camera.data.clip_start = 0.1

    # counts
    objs = list(w.col.objects)
    uniq = {n: tri_count(me) for n, me in w.meshes.items()}
    inst_tris = sum(uniq[o.data.name] for o in objs if o.data.name in uniq)
    pieces = {}
    for o in objs:
        pieces[o.data.name] = pieces.get(o.data.name, 0) + 1

    os.makedirs(BLEND_DIR, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BLEND_DIR, "ganga.blend"), compress=True)

    renders = []
    if not no_render:
        set_render(samples)
        os.makedirs(os.path.join(out, "renders"), exist_ok=True)
        cam = bpy.context.scene.camera
        for view, (loc, tgt, lens) in cams.items():
            cam.location = loc
            cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
            cam.data.lens = lens
            path = os.path.join(out, "renders", f"Ganga_{view}.jpg")
            bpy.context.scene.render.filepath = path
            t = time.time()
            bpy.ops.render.render(write_still=True)
            renders.append({"view": view, "file": f"renders/Ganga_{view}.jpg", "seconds": round(time.time() - t, 1)})
            print("rendered", view, renders[-1]["seconds"], flush=True)

    idx = {
        "world": "L_Ganga", "slug": "ganga", "seed": SEED,
        "terrain_size_m": [SIZE, SIZE], "terrain_res": RES, "far_plain_m": 16000,
        "pieces": {n: {"instances": pieces.get(n, 0), "tris": uniq[n]} for n in uniq},
        "instance_count": len(objs),
        "unique_tris": sum(uniq.values()),
        "instanced_tris": inst_tris,
        "reed_clumps": info["reeds"], "trees": info["trees"],
        "cameras": {v: {"loc": [round(c, 1) for c in l], "target": [round(c, 1) for c in t_], "lens": le}
                    for v, (l, t_, le) in cams.items()},
        "build_seconds": t_build,
        "renders": renders,
        "render_seconds": round(sum(r["seconds"] for r in renders), 1),
        "blend": os.path.join(BLEND_DIR, "ganga.blend"),
    }
    os.makedirs(out, exist_ok=True)
    json.dump(idx, open(os.path.join(out, "world_index.json"), "w"), indent=1)
    print(json.dumps({k: idx[k] for k in ("instance_count", "unique_tris", "instanced_tris", "build_seconds", "render_seconds")}))


if __name__ == "__main__":
    main()
