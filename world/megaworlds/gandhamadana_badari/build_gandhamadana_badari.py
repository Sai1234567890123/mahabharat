#!/usr/bin/env python3
"""L_Himalaya: Gandhamadana and Badari (NB3 World 14 HIM, episode s4e13_bhima_and_hanuman).

Usage: mw_bpy.sh build_gandhamadana_badari.py -- <out_dir> [--no-render] [--samples N]

A 4 km x 4 km glacial valley (Y north). A cold green river runs north to south and widens into a wide
stony bed where it leaves the hills (south). Badari hermitage (leaf huts, jujube tree, fire altar) sits on
the east-bank terrace at y=-300. On the east slope a raised rock shelf carries the golden plantain grove
(procedural Musa: pseudostem + paddle leaves) with a narrow path running north to Kuvera's Saugandhika lake
(gold lotuses) under a white cliff with a cascade. Forest belts (broadleaf low, deodar/fir mid), snow above,
and a ring of instanced snow peaks out to ~9 km. Everything is procedural; every piece is one shared mesh
placed as linked duplicates. The .blend goes to /mnt/project-files/megaworlds/gandhamadana_badari/.
"""
import json
import math
import os
import sys
import time

import bpy  # noqa: E402  (bpy first: it registers bmesh/mathutils)
import bmesh
from mathutils import Matrix, Vector

sys.path.insert(0, "/home/claude/mahabharat/world/cities")
import worldlib as wl  # noqa: E402
from worldlib import Kit, World  # noqa: E402

SLUG = "gandhamadana_badari"
HERE = os.path.dirname(os.path.abspath(__file__))
BLEND_DIR = f"/mnt/project-files/megaworlds/{SLUG}"

# ---------------------------------------------------------------- extra material slots
EXTRA = {
    "MAT_Snow": ((0.86, 0.86, 0.85), 0.55, 0.0, 0.05, 0.15),
    "MAT_Rock": ((0.24, 0.22, 0.21), 0.9, 0.0, 0.3, 0.6),
    "MAT_WhiteRock": ((0.80, 0.78, 0.73), 0.8, 0.0, 0.12, 0.5),
    "MAT_Gravel": ((0.40, 0.38, 0.35), 0.9, 0.0, 0.25, 0.6),
    "MAT_Plantain": ((0.42, 0.52, 0.10), 0.55, 0.0, 0.25, 0.1),
    "MAT_DryLeaf": ((0.50, 0.38, 0.16), 0.8, 0.0, 0.25, 0.2),
    "MAT_Pseudostem": ((0.36, 0.30, 0.12), 0.6, 0.0, 0.3, 0.2),
    "MAT_Banana": ((0.78, 0.62, 0.12), 0.5, 0.0, 0.1, 0.05),
    "MAT_LotusGold": ((0.95, 0.68, 0.20), 0.45, 0.0, 0.08, 0.02),
    "MAT_LotusPad": ((0.10, 0.28, 0.10), 0.35, 0.0, 0.2, 0.05),
    "MAT_Pine": ((0.06, 0.13, 0.08), 0.8, 0.0, 0.3, 0.5),
    "MAT_Thatch": ((0.52, 0.42, 0.22), 0.9, 0.0, 0.2, 0.5),
    "MAT_Foam": ((0.92, 0.95, 0.97), 0.4, 0.0, 0.03, 0.1),
}
for n, v in EXTRA.items():
    if n not in wl.SLOTS:
        wl.SLOTS.append(n)
    wl.LOOK[n] = v
M = {n: i for i, n in enumerate(wl.SLOTS)}
SNOW, ROCK, WROCK, GRAVEL = M["MAT_Snow"], M["MAT_Rock"], M["MAT_WhiteRock"], M["MAT_Gravel"]
PLANT, DRY, PSTEM, BANANA = M["MAT_Plantain"], M["MAT_DryLeaf"], M["MAT_Pseudostem"], M["MAT_Banana"]
LOTUS, PAD, PINE, THATCH, FOAM = M["MAT_LotusGold"], M["MAT_LotusPad"], M["MAT_Pine"], M["MAT_Thatch"], M["MAT_Foam"]
FOL, BARK, MOSS, GROUND, GRASS, WOOD, WATER, RED = wl.FOLIAGE, wl.BARK, wl.MOSS, wl.GROUND, wl.GRASS, wl.WOOD, wl.WATER, wl.RED

# ---------------------------------------------------------------- layout constants
SIZE, RES = 4000.0, 400
SHELF_C, SHELF_R, SHELF_Z = (416.0, 560.0), (170.0, 330.0), 262.0
LAKE_C, LAKE_R, LAKE_Z = (420.0, 1000.0), (150.0, 95.0), 262.0
WATER_LAKE = LAKE_Z - 0.4
CLIFF_O = (420.0, 1088.0, LAKE_Z - 6.0)


def floor_z(y):
    return 0.08 * (y + 2000.0)


def tval(y):
    return min(1.0, max(0.0, (y + 2000.0) / 4000.0))


def rx(y):
    return 120 * math.sin(y / 600.0) + 40 * math.sin(y / 230.0)


def fw(y):
    return 220 - 150 * tval(y)


def rw(y):
    return 70 - 58 * tval(y)


HERM = (rx(-300) + 135, -300.0)


def path_x(y):
    return SHELF_C[0] + 6 * math.sin(y / 40.0)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def shelf_g(x, y):
    return ((x - SHELF_C[0]) / SHELF_R[0]) ** 2 + ((y - SHELF_C[1]) / SHELF_R[1]) ** 2


def lake_f(x, y):
    return ((x - LAKE_C[0]) / LAKE_R[0]) ** 2 + ((y - LAKE_C[1]) / LAKE_R[1]) ** 2


def natural(x, y):
    d = abs(x - rx(y))
    side = max(0.0, d - fw(y))
    z = floor_z(y) + 0.022 * side ** 1.5
    z += side * 0.16 * math.sin(x / 210 + 1.3 * math.sin(y / 330)) * math.cos(y / 260 - 0.7 * math.sin(x / 400))
    z += 6 * math.sin(x / 90) * math.cos(y / 120) * min(1.0, side / 60)
    r = rw(y)
    if d < r * 1.9:
        z -= 2.2 * max(0.0, 1 - (d / r) ** 2)
        z += 0.25 * math.sin(x / 9) * math.cos(y / 11)
    else:
        z += 1.4 * math.sin(x / 37) * math.cos(y / 43) * min(1.0, (d - r * 1.9) / 40)
    return z


def ground_z(x, y):
    z = natural(x, y)
    g = shelf_g(x, y)
    if g < 1.3:
        w = smooth((g - 1.0) / 0.3)
        sz = SHELF_Z + 0.3 * math.sin(x * 0.05) * math.cos(y * 0.04)
        z = sz * (1 - w) + z * w
    h = ((x - 420.0) / 200.0) ** 2 + ((y - 1215.0) / 115.0) ** 2
    if h < 1.0:
        z = max(z, LAKE_Z + 155 * smooth((1 - h) / 0.5) + 8 * math.sin(x / 23) * math.cos(y / 19))
    f = lake_f(x, y)
    if f < 1.0:
        z = LAKE_Z - 7.0 * math.sqrt(1 - f)
    elif f < 1.5:
        w = smooth((f - 1.0) / 0.5)
        z = LAKE_Z * (1 - w) + z * w
    return z


def snowline(x, y):
    return 760 + 90 * math.sin(x / 310) * math.cos(y / 270) - 0.04 * y


def slope(x, y, e=4.0):
    gx = (ground_z(x + e, y) - ground_z(x - e, y)) / (2 * e)
    gy = (ground_z(x, y + e) - ground_z(x, y - e)) / (2 * e)
    return math.hypot(gx, gy)


# ---------------------------------------------------------------- generic helpers
def obox(k, c, s, rot, m):
    mat = Matrix.Translation(c) @ rot @ Matrix.Diagonal((s[0], s[1], s[2], 1))
    k._paint(bmesh.ops.create_cube(k.bm, size=1, matrix=mat)["verts"], m)


def grid_shell(k, F, B, m):
    """Closed shell from front grid F[i][j] and back grid B[i][j] (lists of Vectors)."""
    bm = k.bm
    VF = [[bm.verts.new(p) for p in col] for col in F]
    VB = [[bm.verts.new(p) for p in col] for col in B]
    nu, nv = len(F) - 1, len(F[0]) - 1
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((VF[i][j], VF[i + 1][j], VF[i + 1][j + 1], VF[i][j + 1])).material_index = m
            bm.faces.new((VB[i][j + 1], VB[i + 1][j + 1], VB[i + 1][j], VB[i][j])).material_index = m
    for i in range(nu):
        bm.faces.new((VF[i][0], VB[i][0], VB[i + 1][0], VF[i + 1][0])).material_index = m
        bm.faces.new((VF[i + 1][nv], VB[i + 1][nv], VB[i][nv], VF[i][nv])).material_index = m
    for j in range(nv):
        bm.faces.new((VF[0][j + 1], VB[0][j + 1], VB[0][j], VF[0][j])).material_index = m
        bm.faces.new((VF[nu][j], VB[nu][j], VB[nu][j + 1], VF[nu][j + 1])).material_index = m


# ---------------------------------------------------------------- kit: landscape
def kit_terrain(k):
    k.terrain(SIZE, RES, ground_z, GROUND)
    for f in k.bm.faces:
        c = f.calc_center_median()
        n = f.normal.z if f.normal.length > 0 else 1.0
        x, y, z = c.x, c.y, c.z
        d = abs(x - rx(y))
        rel = z - floor_z(y)
        noise = math.sin(x / 47) * math.cos(y / 53) + 0.5 * math.sin(x / 13 + y / 17)
        if lake_f(x, y) < 1.05:
            m = MOSS
        elif z > snowline(x, y) + 60 * noise and n > 0.45:
            m = SNOW
        elif n < 0.62:
            m = ROCK
        elif shelf_g(x, y) < 1.05:
            m = GROUND if noise > -0.2 else MOSS
        elif d < rw(y) * 1.9:
            m = GRAVEL
        elif z > snowline(x, y) - 120:
            m = ROCK if noise > 0.2 else MOSS
        elif rel < 30:
            m = GRASS if noise > -0.6 else GROUND
        else:
            m = GRASS if noise > 0.3 else (MOSS if noise > -0.5 else GROUND)
        f.material_index = m


def kit_river(k):
    bm = k.bm
    rows = []
    y = -SIZE / 2
    while y <= SIZE / 2 + 1:
        c, r = rx(y), rw(y) * 1.12
        z = floor_z(y) - 0.55
        rows.append([bm.verts.new((c + r * u, y, z)) for u in (-1, -0.5, 0, 0.5, 1)])
        y += 20
    for a, b in zip(rows, rows[1:]):
        for i in range(4):
            bm.faces.new((a[i], a[i + 1], b[i + 1], b[i])).material_index = WATER
    k.open_surface = True


def kit_lake(k):
    bm = k.bm
    c = bm.verts.new((LAKE_C[0], LAKE_C[1], WATER_LAKE))
    ring = [bm.verts.new((LAKE_C[0] + LAKE_R[0] * 1.15 * math.cos(a), LAKE_C[1] + LAKE_R[1] * 1.15 * math.sin(a), WATER_LAKE))
            for a in (2 * math.pi * i / 48 for i in range(48))]
    for i in range(48):
        bm.faces.new((c, ring[i], ring[(i + 1) % 48])).material_index = WATER
    k.open_surface = True


def kit_path(k):
    bm = k.bm
    rows = []
    y = 250.0
    while y <= 905:
        px = path_x(y)
        rows.append([bm.verts.new((px + u, y, ground_z(px + u, y) + 0.07)) for u in (-0.8, 0, 0.8)])
        y += 2.0
    for a, b in zip(rows, rows[1:]):
        for i in range(2):
            bm.faces.new((a[i], a[i + 1], b[i + 1], b[i])).material_index = GROUND
    k.open_surface = True


def cliff_front(u, v):
    y = -0.004 * u * u + 5 * math.sin(u / 7.0) * math.cos(v / 11.0) + 3 * math.sin(v * 0.35) + v * 0.12
    return Vector((u + 2 * math.sin(v / 5.0), y, v))


def kit_cliff(k, rng):
    F, B = [], []
    for i in range(31):
        u = -125 + 250 * i / 30
        fc, bc = [], []
        for j in range(21):
            v = 165 * j / 20
            p = cliff_front(u, v)
            p.z += rng.uniform(-1.5, 1.5) if 0 < j < 20 else 0
            top = 1.0 - 0.15 * (abs(u) / 125) ** 2
            p.z *= top
            fc.append(p)
            bc.append(Vector((p.x, p.y + 45 + 0.002 * u * u, p.z)))
        F.append(fc)
        B.append(bc)
    grid_shell(k, F, B, WROCK)


def kit_cascade(k, rng):
    """Two falls down the white cliff face (same origin as the cliff) with spray at the foot."""
    bm = k.bm
    for u0, wdt in ((8.0, 10.0), (-62.0, 4.0)):
        rows = []
        for j in range(25):
            v = 160 * (1 - j / 24) * (1.0 - 0.15 * (abs(u0) / 125) ** 2)
            p = cliff_front(u0, v)
            out = 1.8 + 6 * math.sin(math.pi * j / 24) ** 2
            spread = wdt * (0.8 + 0.6 * j / 24)
            rows.append([bm.verts.new((p.x + s * spread / 2, p.y - out, p.z)) for s in (-1, 0, 1)])
        for a, b in zip(rows, rows[1:]):
            for i in range(2):
                bm.faces.new((a[i], a[i + 1], b[i + 1], b[i])).material_index = FOAM
        p = cliff_front(u0, 0)
        for _ in range(7):
            k.blob((p.x + rng.uniform(-wdt, wdt), p.y - rng.uniform(4, 14), rng.uniform(4.5, 7.0)), rng.uniform(2.0, 4.5) * wdt / 10 + 1.0,
                   FOAM, 2, 0.3, 0.55, rng)
    k.open_surface = True


def kit_peak(k, rng, ridges=1.0):
    bm = k.bm
    nr, ns = 16, 44
    ph = [rng.uniform(0, 6.28) for _ in range(4)]
    rings = []
    for i in range(nr):
        h = i / nr
        rr = 0.78 * (1 - h) ** 1.25
        ring = []
        for s in range(ns):
            a = 2 * math.pi * s / ns
            mod = 1 + ridges * (0.28 * math.sin(3 * a + ph[0]) + 0.14 * math.sin(7 * a + ph[1]) + 0.06 * math.sin(13 * a + ph[2]))
            mod *= 1 + rng.uniform(-0.04, 0.04)
            z = h + 0.03 * ridges * math.sin(5 * a + ph[3]) * (1 - h) + rng.uniform(-0.01, 0.01)
            ring.append(bm.verts.new((rr * mod * math.cos(a), rr * mod * math.sin(a), z)))
        rings.append(ring)
    apex = bm.verts.new((rng.uniform(-0.02, 0.02), rng.uniform(-0.02, 0.02), 1.0))
    for a, b in zip(rings, rings[1:]):
        for s in range(ns):
            t = (s + 1) % ns
            bm.faces.new((a[s], a[t], b[t], b[s]))
    for s in range(ns):
        bm.faces.new((rings[-1][s], rings[-1][(s + 1) % ns], apex))
    bm.faces.new(list(reversed(rings[0])))
    bm.normal_update()
    for f in bm.faces:
        c = f.calc_center_median()
        snowh = 0.42 + 0.08 * math.sin(math.atan2(c.y, c.x) * 5 + ph[0])
        f.material_index = SNOW if (c.z > snowh and f.normal.z > 0.25) or c.z > 0.8 else ROCK


# ---------------------------------------------------------------- kit: vegetation
def leaf(k, base, yaw, L, W, a0, droop, m, rng, nseg=8, torn=0.0):
    bm = k.bm
    hd = Vector((math.cos(yaw), math.sin(yaw), 0))
    sd = Vector((-math.sin(yaw), math.cos(yaw), 0))
    p = Vector(base)
    rows = []
    ds = L / nseg
    for i in range(nseg + 1):
        s = i / nseg
        ang = a0 - droop * s
        if i > 0:
            p = p + (hd * math.cos(ang) + Vector((0, 0, math.sin(ang)))) * ds
        w = W * (math.sin(math.pi * min(1.0, 0.08 + s * 0.92)) ** 0.45 if s > 0 else 0.04)
        if s < 0.12:
            w = W * 0.06  # petiole
        wl_ = w * (1 - torn * rng.random()) if s > 0.3 else w
        wr_ = w * (1 - torn * rng.random()) if s > 0.3 else w
        fold = 0.12 * w
        rows.append([bm.verts.new(p - sd * wl_ - Vector((0, 0, fold))), bm.verts.new(p + Vector((0, 0, 0.02))),
                     bm.verts.new(p + sd * wr_ - Vector((0, 0, fold)))])
    for a, b in zip(rows, rows[1:]):
        for i in range(2):
            bm.faces.new((a[i], a[i + 1], b[i + 1], b[i])).material_index = m


def kit_plantain(k, rng, H, bunch):
    """Himalayan plantain (Musa): tapered reddish pseudostem, crown of arching paddle leaves."""
    hs = H * 0.58
    k.cyl((0, 0, hs / 2 - 0.2), 0.2 * H / 5, 0.12 * H / 5, hs + 0.4, PSTEM, 14)
    # old sheath rags at the base
    for i in range(3):
        a = rng.uniform(0, 6.28)
        leaf(k, (0.1 * math.cos(a), 0.1 * math.sin(a), hs * 0.35), a, H * 0.3, 0.25, -0.2, 0.9, DRY, rng, 4, 0.3)
    nl = rng.randint(9, 12)
    for i in range(nl):
        yaw = i * 2.4 + rng.uniform(-0.25, 0.25)
        age = i / nl  # 0 = oldest (lowest, most drooped)
        L = H * rng.uniform(0.42, 0.55)
        W = L * rng.uniform(0.22, 0.27)
        base = (0.06 * math.cos(yaw), 0.06 * math.sin(yaw), hs - 0.3 + age * 0.5)
        a0 = math.radians(25 + 55 * age)
        droop = math.radians(80 - 30 * age)
        m = DRY if age < 0.12 else PLANT
        leaf(k, base, yaw, L, W, a0, droop, m, rng, 8, 0.35 if rng.random() < 0.6 else 0.0)
    # newest rolled leaf spike
    k.cyl((0, 0, hs + 0.7), 0.05, 0.015, 1.4, PLANT, 8)
    if bunch:
        a = rng.uniform(0, 6.28)
        c = Vector((0.45 * math.cos(a), 0.45 * math.sin(a), hs - 0.5))
        k.limb((0, 0, hs - 0.1), c, 0.05, 0.04, PSTEM, 6)
        k.blob(c - Vector((0, 0, 0.3)), 0.24, BANANA, 2, 0.3, 1.6, rng)
        k.limb(c - Vector((0, 0, 0.7)), c - Vector((0, 0, 1.4)), 0.03, 0.02, PSTEM, 6)
        k.blob(c - Vector((0, 0, 1.6)), 0.16, RED, 1, 0.1, 1.9, rng)
    k.open_surface = True


def kit_conifer(k, rng, H, broad):
    k.cyl((0, 0, H * 0.45 - 1), H * 0.022, H * 0.008, H * 0.9 + 2, BARK, 8)
    tiers = 7 if broad else 9
    for i in range(tiers):
        t = i / tiers
        r = H * (0.32 if broad else 0.2) * (1 - t) ** 1.05 + 0.4
        z0 = H * (0.18 + 0.78 * t)
        h = H * (0.2 if broad else 0.17)
        k.cyl((rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), z0), r, r * 0.12, h, PINE, 9)


def kit_broadleaf(k, rng, H):
    wl.tree(k, 0, 0, 0, H, rng, 1.0, FOL)


def kit_jujube(k, rng):
    """Badari: a broad gnarled jujube with small dense foliage and red fruit."""
    k.limb((0, 0, -0.5), (0.6, 0.3, 3.2), 0.65, 0.45)
    tips = []
    for i in range(7):
        a = 2 * math.pi * i / 7 + rng.uniform(-0.3, 0.3)
        L = rng.uniform(4.5, 6.5)
        mid = Vector((0.6 + math.cos(a) * L * 0.5, 0.3 + math.sin(a) * L * 0.5, 4.5 + rng.uniform(0, 1.5)))
        tip = Vector((0.6 + math.cos(a) * L, 0.3 + math.sin(a) * L, 6.5 + rng.uniform(0, 2.5)))
        k.limb((0.6, 0.3, 3.0), mid, 0.32, 0.2)
        k.limb(mid, tip, 0.2, 0.08)
        tips.append(tip)
    for t in tips:
        for _ in range(5):
            c = t + Vector((rng.uniform(-2, 2), rng.uniform(-2, 2), rng.uniform(-0.8, 1.2)))
            k.blob(c, rng.uniform(1.4, 2.2), FOL, 2, 0.3, 0.7, rng)
            for _ in range(3):
                k.blob(c + Vector((rng.uniform(-1.6, 1.6), rng.uniform(-1.6, 1.6), rng.uniform(-1.4, 0.2))), 0.09, RED, 1, 0.1, 1.0, rng)
    k.blob((0.6, 0.3, 9.0), 3.2, FOL, 2, 0.25, 0.6, rng)


def kit_shrub(k, rng, m):
    for _ in range(4):
        k.blob((rng.uniform(-0.8, 0.8), rng.uniform(-0.8, 0.8), rng.uniform(0.2, 0.6)), rng.uniform(0.5, 0.9), m, 1, 0.3, 0.7, rng)


def kit_boulder(k, rng, m):
    k.blob((0, 0, 0.15), 1.0, m, 2, 0.32, rng.uniform(0.45, 0.7), rng)
    for v in k.bm.verts:  # flatten facets a little for a stony look
        v.co.z = max(v.co.z, -0.25)


def kit_lotus_pad(k):
    bm = k.bm
    c = bm.verts.new((0, 0, 0.03))
    ring = [bm.verts.new((0.55 * math.cos(a), 0.55 * math.sin(a), 0.02)) for a in (0.25 + (2 * math.pi - 0.5) * i / 15 for i in range(16))]
    for i in range(15):
        bm.faces.new((c, ring[i], ring[i + 1])).material_index = PAD
    k.open_surface = True


def kit_lotus(k, rng):
    """Saugandhika: a large golden lotus, two rings of cupped petals around a seed pod."""
    bm = k.bm
    for ring, (n, L, tilt, z0) in enumerate(((10, 0.36, 35, 0.06), (8, 0.3, 62, 0.1))):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * ring) / n
            hd = Vector((math.cos(a), math.sin(a), 0))
            sd = Vector((-math.sin(a), math.cos(a), 0))
            el = math.radians(tilt)
            dirv = hd * math.cos(el) + Vector((0, 0, math.sin(el)))
            b = Vector((0, 0, z0)) + hd * 0.04
            mid = b + dirv * L * 0.5
            tip = b + dirv * L + Vector((0, 0, 0.05))
            vs = [bm.verts.new(b), bm.verts.new(mid - sd * L * 0.22 + Vector((0, 0, 0.03))),
                  bm.verts.new(tip), bm.verts.new(mid + sd * L * 0.22 + Vector((0, 0, 0.03))), bm.verts.new(mid - dirv * 0.01 - Vector((0, 0, 0.02)))]
            bm.faces.new((vs[0], vs[1], vs[4])).material_index = LOTUS
            bm.faces.new((vs[1], vs[2], vs[4])).material_index = LOTUS
            bm.faces.new((vs[2], vs[3], vs[4])).material_index = LOTUS
            bm.faces.new((vs[3], vs[0], vs[4])).material_index = LOTUS
    k.cyl((0, 0, 0.14), 0.07, 0.1, 0.1, M["MAT_Gold"], 10)
    kit_lotus_pad(k)


# ---------------------------------------------------------------- kit: hermitage
def kit_hut(k, rng, w=4.6, d=3.6, wall=1.8, roof=2.0):
    k.box((0, 0, 0.15), (w + 0.8, d + 0.8, 0.3), GROUND)
    for x in (-w / 2, 0, w / 2):
        for y in (-d / 2, d / 2):
            k.cyl((x, y, 0.3 + wall / 2 + 0.1), 0.08, 0.07, wall + 0.2, WOOD, 6)
    for y in (-d / 2, d / 2):
        for i, x0 in enumerate((-w / 2, -w / 6, w / 6)):
            if y < 0 and i == 1:
                k.box((x0 + w / 6, y, 0.3 + wall - 0.2), (w / 3, 0.1, 0.4), THATCH)
                continue
            k.box((x0 + w / 6, y, 0.3 + wall / 2), (w / 3 - 0.05, 0.1, wall), FOL if i == 1 else THATCH)
    for x in (-w / 2, w / 2):
        k.box((x, 0, 0.3 + wall / 2), (0.1, d, wall), THATCH)
    k.box((0, -d / 2 + 0.3, 0.3 + (wall - 0.4) / 2), (w / 3 - 0.1, 0.05, wall - 0.4), ROCK)
    ez = 0.3 + wall
    half = d / 2 + 0.6
    ang = math.atan2(roof, half)
    ln = math.hypot(roof, half)
    for sgn in (-1, 1):
        rot = Matrix.Rotation(-sgn * ang, 4, "X")
        obox(k, (0, sgn * half / 2, ez + roof / 2), (w + 1.2, ln, 0.35), rot, THATCH)
    for x in (-w / 2 - 0.05, w / 2 + 0.05):
        bm = k.bm
        vs = [bm.verts.new((x, -d / 2, ez)), bm.verts.new((x, d / 2, ez)), bm.verts.new((x, 0, ez + roof))]
        bm.faces.new(vs).material_index = FOL
    k.cyl((0, 0, ez + roof + 0.05), 0.18, 0.18, w + 1.3, THATCH, 8, Matrix.Rotation(math.pi / 2, 4, "Y"))


def kit_altar(k, rng):
    """Earthen fire altar (vedi) with a ring of river stones and a woodpile."""
    k.box((0, 0, 0.2), (2.4, 2.4, 0.4), GROUND)
    k.box((0, 0, 0.5), (1.6, 1.6, 0.2), GROUND)
    k.box((0, 0, 0.62), (0.9, 0.9, 0.06), M["MAT_Saffron"])
    for i in range(14):
        a = 2 * math.pi * i / 14
        k.blob((2.0 * math.cos(a), 2.0 * math.sin(a), 0.1), 0.22, GRAVEL, 1, 0.25, 0.6, rng)
    for i in range(9):
        k.limb((3.2, -1 + 0.25 * i, 0.15 + 0.2 * (i % 3)), (4.6, -1 + 0.25 * i, 0.15 + 0.2 * (i % 3)), 0.09, 0.08, WOOD, 6)


# ---------------------------------------------------------------- build
def build(w):
    rng = w.rng
    tw = time.time()
    k = Kit(); kit_terrain(k); w.piece("terrain", k); w.put("terrain")
    print(f"terrain {time.time() - tw:.1f}s", flush=True)
    k = Kit(); kit_river(k); w.piece("river", k); w.put("river")
    k = Kit(); kit_lake(k); w.piece("lake", k); w.put("lake")
    k = Kit(); kit_path(k); w.piece("shelf_path", k); w.put("shelf_path")
    k = Kit(); kit_cliff(k, rng); w.piece("white_cliff", k); w.put("white_cliff", *CLIFF_O)
    k = Kit(); kit_cascade(k, rng); w.piece("cascade", k); w.put("cascade", *CLIFF_O)
    for i, rid in enumerate((0.35, 1.0, 1.25)):
        k = Kit(); kit_peak(k, rng, rid); w.piece(f"peak_{i}", k)
    for i, H in enumerate((4.2, 5.4, 6.4)):
        k = Kit(); kit_plantain(k, rng, H, i != 0); w.piece(f"plantain_{i}", k)
    for i, (H, broad) in enumerate(((30, False), (26, True), (18, False))):
        k = Kit(); kit_conifer(k, rng, H, broad); w.piece(f"conifer_{i}", k)
    for i, H in enumerate((13, 17)):
        k = Kit(); kit_broadleaf(k, rng, H); w.piece(f"broadleaf_{i}", k)
    k = Kit(); kit_jujube(k, rng); w.piece("jujube", k)
    for i, m in enumerate((FOL, MOSS, M["MAT_Malachite"])):
        k = Kit(); kit_shrub(k, rng, m); w.piece(f"shrub_{i}", k)
    for i, m in enumerate((GRAVEL, ROCK, WROCK)):
        k = Kit(); kit_boulder(k, rng, m); w.piece(f"boulder_{i}", k)
    k = Kit(); kit_lotus_pad(k); w.piece("lotus_pad", k)
    k = Kit(); kit_lotus(k, rng); w.piece("lotus_gold", k)
    k = Kit(); kit_hut(k, rng); w.piece("leaf_hut", k)
    k = Kit(); kit_altar(k, rng); w.piece("fire_altar", k)

    def free(x, y):
        return lake_f(x, y) > 1.35 and math.hypot(x - HERM[0], y - HERM[1]) > 28

    # --- snow peaks ring (Kailasa-like peak due north)
    w.put("peak_0", 380, 7800, -200, 0, 5200)
    for i in range(34):
        a = 2 * math.pi * i / 34 + rng.uniform(-0.08, 0.08)
        H = rng.uniform(2000, 3800)
        r = 2500 + 0.75 * H + rng.uniform(0, 2600)
        w.put(f"peak_{1 + i % 2}", r * math.sin(a), r * math.cos(a), -200, rng.uniform(0, 360), H)
    # --- hermitage
    hx, hy = HERM
    w.put("fire_altar", hx, hy, ground_z(hx, hy) - 0.1, 10)
    w.put("jujube", hx + 6, hy + 14, ground_z(hx + 6, hy + 14) - 0.3, 40)
    for i in range(10):
        a = math.radians(-70 + 150 * i / 9) + rng.uniform(-0.05, 0.05)
        R = rng.uniform(17, 23)
        x, y = hx + R * math.sin(a), hy + R * math.cos(a) * 0.9
        yaw = math.degrees(math.atan2(hx - x, -(hy - y)))
        w.put("leaf_hut", x, y, ground_z(x, y) - 0.15, yaw, rng.uniform(0.9, 1.1))
    # --- plantain grove on the shelf + lake fringe
    n = 0
    tries = 0
    while n < 1500 and tries < 30000:
        tries += 1
        y = SHELF_C[1] + rng.uniform(-1, 1) * SHELF_R[1]
        x = (path_x(y) + rng.uniform(-45, 45)) if rng.random() < 0.75 else SHELF_C[0] + rng.uniform(-1, 1) * SHELF_R[0]
        if shelf_g(x, y) > 0.92 or lake_f(x, y) < 1.12:
            continue
        if abs(x - path_x(y)) < 3.4:
            continue
        w.put(f"plantain_{rng.randrange(3)}", x, y, ground_z(x, y) - 0.1, rng.uniform(0, 360), rng.uniform(0.8, 1.2))
        n += 1
    for i in range(150):
        a = rng.uniform(0, 2 * math.pi)
        s = rng.uniform(1.12, 1.45)
        x, y = LAKE_C[0] + LAKE_R[0] * s * math.cos(a), LAKE_C[1] + LAKE_R[1] * s * math.sin(a)
        if y > LAKE_C[1] + LAKE_R[1] * 0.6 and abs(x - LAKE_C[0]) < 125:
            continue  # cliff foot
        if abs(x - path_x(y)) < 3.4:
            continue
        w.put(f"plantain_{rng.randrange(3)}", x, y, ground_z(x, y) - 0.1, rng.uniform(0, 360), rng.uniform(0.9, 1.25))
    # --- lotuses
    for i in range(900):
        a = rng.uniform(0, 2 * math.pi); s = math.sqrt(rng.random()) * 0.88
        x, y = LAKE_C[0] + LAKE_R[0] * s * math.cos(a), LAKE_C[1] + LAKE_R[1] * s * math.sin(a)
        if i < 320:
            w.put("lotus_gold", x, y, WATER_LAKE, rng.uniform(0, 360), rng.uniform(0.9, 1.5))
        else:
            w.put("lotus_pad", x, y, WATER_LAKE + 0.01, rng.uniform(0, 360), rng.uniform(0.7, 1.4))
    # --- boulders: riverbed, shelf rim, slopes
    for i in range(1700):
        y = rng.uniform(-SIZE / 2 + 5, SIZE / 2 - 5)
        r = rw(y)
        x = rx(y) + rng.uniform(-1.9, 1.9) * r
        s = rng.uniform(0.4, 1.6) * (1 + 1.6 * (1 - tval(y))) ** 0.5 * (2.2 if rng.random() < 0.05 else 1)
        w.put(f"boulder_{0 if rng.random() < 0.7 else 2}", x, y, ground_z(x, y) - 0.2 * s, rng.uniform(0, 360), s)
    for i in range(220):
        a = rng.uniform(0, 2 * math.pi)
        x, y = SHELF_C[0] + SHELF_R[0] * 1.02 * math.cos(a), SHELF_C[1] + SHELF_R[1] * 1.02 * math.sin(a)
        if lake_f(x, y) < 1.3:
            continue
        s = rng.uniform(1.5, 4.0)
        w.put("boulder_1", x, y, ground_z(x, y) - 0.4 * s, rng.uniform(0, 360), s)
    cnt = 0
    while cnt < 500:
        x, y = rng.uniform(-1950, 1950), rng.uniform(-1950, 1950)
        z = ground_z(x, y)
        if not free(x, y) or shelf_g(x, y) < 1.3 or abs(x - rx(y)) < rw(y) * 2:
            continue
        s = rng.uniform(2, 9)
        w.put("boulder_1", x, y, z - 0.4 * s, rng.uniform(0, 360), s)
        cnt += 1
    # --- forest belts
    counts = {"conifer": 0, "broad": 0, "shrub": 0}
    tries = 0
    while tries < 60000 and (counts["conifer"] < 3000 or counts["broad"] < 550 or counts["shrub"] < 1100):
        tries += 1
        x, y = rng.uniform(-1990, 1990), rng.uniform(-1990, 1990)
        if not free(x, y) or shelf_g(x, y) < 1.25:
            continue
        d = abs(x - rx(y))
        if d < rw(y) * 2.1:
            continue
        z = ground_z(x, y)
        rel = z - floor_z(y)
        sl = snowline(x, y)
        if z > sl - 30:
            continue
        sp = slope(x, y)
        if sp > 1.1:
            continue
        band = math.sin(x / 140 + math.sin(y / 190)) * math.cos(y / 170) > -0.35  # patchy belts
        if rel > 45 and z < sl - 80 and band and counts["conifer"] < 3000:
            H = rng.uniform(0.75, 1.25)
            w.put(f"conifer_{rng.randrange(3)}", x, y, z - 1.0, rng.uniform(0, 360), H)
            counts["conifer"] += 1
        elif rel <= 70 and counts["broad"] < 550 and rng.random() < 0.6:
            w.put(f"broadleaf_{rng.randrange(2)}", x, y, z - 0.6, rng.uniform(0, 360), rng.uniform(0.8, 1.25))
            counts["broad"] += 1
        elif counts["shrub"] < 1100:
            w.put(f"shrub_{rng.randrange(3)}", x, y, z - 0.2, rng.uniform(0, 360), rng.uniform(0.8, 2.2))
            counts["shrub"] += 1
    # shrubs and ferns under the grove edge
    for i in range(260):
        x = SHELF_C[0] + rng.uniform(-1, 1) * SHELF_R[0]
        y = SHELF_C[1] + rng.uniform(-1, 1) * SHELF_R[1]
        if shelf_g(x, y) > 0.95 or abs(x - path_x(y)) < 1.6 or lake_f(x, y) < 1.1:
            continue
        w.put(f"shrub_{rng.randrange(3)}", x, y, ground_z(x, y) - 0.1, rng.uniform(0, 360), rng.uniform(0.4, 0.9))
    print("counts", counts, "tries", tries, flush=True)


def patch_materials():
    for name, strength in (("MAT_LotusGold", 1.2), ("MAT_Foam", 0.35), ("MAT_Snow", 0.0)):
        mat = bpy.data.materials.get(name)
        if not mat:
            continue
        for nd in mat.node_tree.nodes:
            if nd.type == "BSDF_PRINCIPLED":
                rgb = wl.LOOK[name][0]
                nd.inputs["Emission Color"].default_value = (*rgb, 1)
                nd.inputs["Emission Strength"].default_value = strength
    wat = bpy.data.materials.get("MAT_Water")
    if wat:
        for nd in wat.node_tree.nodes:
            if nd.type == "BSDF_PRINCIPLED":
                nd.inputs["Roughness"].default_value = 0.12


CAMS = {}


def add_cams(w):
    sc = bpy.context.scene
    wy = -1850.0
    CAMS["establishing"] = dict(loc=(260.0, wy, ground_z(260, wy) + 430), target=(120.0, 700.0, 260.0), lens=22)
    cy = 845.0
    px = path_x(cy)
    CAMS["hero_grove"] = dict(loc=(px - 1.0, cy, ground_z(px, cy) + 4.5), target=(LAKE_C[0] + 5, 1090.0, SHELF_Z + 45), lens=24)
    objs = {}
    for n, c in CAMS.items():
        co = w.camera(c["loc"], c["target"], lens=c["lens"])
        co.name = f"CAM_{n}"
        objs[n] = co
    return objs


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
        pass
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    sc.render.resolution_percentage = 100
    try:
        sc.view_settings.view_transform = "Standard"
        sc.view_settings.look = "Medium High Contrast"
    except TypeError:
        pass
    sc.view_settings.exposure = -0.25
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 85
    sc.render.filepath = path
    try:
        bpy.ops.render.render(write_still=True)
    except RuntimeError as e:
        print("render failed, retry without denoise:", e, flush=True)
        sc.cycles.use_denoising = False
        bpy.ops.render.render(write_still=True)


def tris(me):
    return sum(len(p.vertices) - 2 for p in me.polygons)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    out = argv[0] if argv and not argv[0].startswith("--") else HERE
    no_render = "--no-render" in argv
    samples = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 16
    t0 = time.time()
    w = World(f"L_Himalaya_{SLUG}", seed=14)
    w.mats = wl.materials(haze_rgb=(0.80, 0.87, 0.95), haze_dist=4500, haze_max=0.75, haze_strength=0.6,
                          water_rgb=(0.04, 0.22, 0.18))
    patch_materials()
    build(w)
    w.sky(34, 140, zenith=(0.22, 0.48, 0.85), horizon=(0.80, 0.88, 0.96), glow=(1.0, 0.9, 0.7), glow_power=6,
          glow_strength=0.35, sun_strength=4.5, sun_rgb=(1.0, 0.95, 0.86), ground=(0.3, 0.3, 0.3), curve=0.7)
    cams = add_cams(w)
    build_s = round(time.time() - t0, 1)
    print(f"build {build_s}s, objects {len(w.layout)}", flush=True)
    os.makedirs(BLEND_DIR, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BLEND_DIR, f"{SLUG}.blend"), compress=True)
    rend = {}
    if not no_render:
        os.makedirs(os.path.join(out, "renders"), exist_ok=True)
        for n, co in cams.items():
            bpy.context.scene.camera = co
            t1 = time.time()
            render(os.path.join(out, "renders", f"Gandhamadana_{n}.jpg"), samples)
            rend[n] = round(time.time() - t1, 1)
            print(f"render {n} {rend[n]}s", flush=True)
    pieces = {}
    for row in w.layout:
        pieces[row["piece"]] = pieces.get(row["piece"], 0) + 1
    uniq = {n: tris(me) for n, me in w.meshes.items()}
    inst_tris = sum(uniq[r["piece"]] for r in w.layout)
    idx = {
        "world": f"L_Himalaya: Gandhamadana and Badari", "slug": SLUG, "nb3": "World 14 HIM",
        "episode": "s4e13_bhima_and_hanuman",
        "terrain_size_m": [SIZE, SIZE], "terrain_res": RES, "far_peaks_radius_m": 9000,
        "pieces": [{"name": n, "tris": uniq[n], "instances": pieces.get(n, 0)} for n in w.meshes],
        "instance_count": len(w.layout), "unique_tris": sum(uniq.values()), "instanced_tris": inst_tris,
        "landmarks": {"badari_hermitage": [round(HERM[0], 1), HERM[1]], "plantain_shelf": list(SHELF_C) + [SHELF_Z],
                      "saugandhika_lake": list(LAKE_C) + [WATER_LAKE], "white_cliff_cascade": list(CLIFF_O)},
        "cameras": {n: {"loc": [round(v, 1) for v in c["loc"]], "target": list(c["target"]), "lens": c["lens"]} for n, c in CAMS.items()},
        "build_seconds": build_s, "render_seconds": rend, "samples": samples,
        "blend": os.path.join(BLEND_DIR, f"{SLUG}.blend"),
    }
    if no_render and os.path.exists(os.path.join(out, "world_index.json")):
        try:
            old = json.load(open(os.path.join(out, "world_index.json")))
            idx["render_seconds"] = old.get("render_seconds", {})
        except Exception:
            pass
    json.dump(idx, open(os.path.join(out, "world_index.json"), "w"), indent=1)
    json.dump(w.layout, open(os.path.join(BLEND_DIR, "layout.json"), "w"))
    print("instances", len(w.layout), "unique tris", idx["unique_tris"], "instanced tris", inst_tris, flush=True)


if __name__ == "__main__":
    main()
