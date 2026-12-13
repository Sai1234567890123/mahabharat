#!/usr/bin/env python3
"""Raivataka hill and the Sudharma hall (NB3 World 12, DWK; episode s2e08 sc07-sc08).

Usage: mw_bpy.sh build_raivataka.py -- <out_dir> [--no-render] [--samples N]

A 4 km coastal tile: the multi-peaked forested Raivataka hill rising off a plain, the Vrishni festival
ground at its foot (gem-decked pavilions, artificial gaudy trees, stall avenues, banners, garlands),
a stepped processional path to the summit with rest pavilions, the Sudharma assembly hall of the
Yadavas on the plain, a fishing village and boats on the shore, and the island city of Dwaraka as
distant massing in the turquoise sea with a causeway. Painted ridges and haze beyond.
Layout origin: festival ground near (150,-200); summit (750,550); hall (-520,-320); Dwaraka (-2900,-450).
Metres, Z up, Y north. Every kit piece is one shared mesh placed as linked duplicates. Seed fixed.
"""
import json
import math
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "cities"))
import bpy  # noqa: E402
import worldlib as WL  # noqa: E402
from worldlib import (MARBLE, SAND, GOLD, MALA, SAFF, RED, WOOD, BRONZE, WATER,  # noqa: E402,F401
                      FOLIAGE, BARK, MOSS, GROUND, GRASS, BLUE, Kit, World)
from mathutils import Vector  # noqa: E402

SLUG = "raivataka"
SIZE = 4000.0
RES = 220
FEST = (150.0, -200.0)
FEST_R = 170.0
HALL = (-520.0, -320.0)
HALL_R = 130.0
PEAK = (750.0, 550.0)
DWK = (-2900.0, -450.0)


def smooth(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def shore_x(y):
    return -900 + 160 * math.sin(y / 520) + 90 * math.sin(y / 210 + 1) + max(0.0, -y - 900) * 0.9


def hills(x, y):
    g = lambda cx, cy, h, s: h * math.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (2 * s * s))  # noqa: E731
    h = (g(PEAK[0], PEAK[1], 420, 420) + g(300, 1050, 260, 300) + g(1200, 60, 230, 320)
         + g(1500, 1150, 180, 420) + g(-150, 1500, 120, 350) + g(1100, 900, 150, 220))
    h *= 1 + 0.16 * math.sin(x / 90) * math.cos(y / 110) + 0.08 * math.sin(x / 41 + y / 33)
    return h


def base_z(x, y):
    d = x - shore_x(y)
    land = smooth(-180, 260, d)
    zl = 4 + 0.01 * max(d, 0) + 2.5 * math.sin(x / 61 + y / 47) + hills(x, y)
    return -14 * (1 - land) + zl * land


FEST_Z = base_z(*FEST) + 2
HALL_Z = base_z(*HALL) + 1.5


def zf(x, y):
    z = base_z(x, y)
    for (cx, cy), r, lev in ((FEST, FEST_R, FEST_Z), (HALL, HALL_R, HALL_Z)):
        t = 1 - smooth(r, r + 90, math.hypot(x - cx, y - cy))
        z = z * (1 - t) + lev * t
    return z


# ------------------------------------------------------------- path
def build_path():
    """Switchback processional path from the festival ground to the summit."""
    ctrl = [(FEST[0] + 120, FEST[1] + 150), (330, 0), (230, 140), (450, 190), (360, 330),
            (580, 330), (520, 450), (690, 470), (PEAK[0] - 20, PEAK[1] - 25)]
    pts = []
    for (ax, ay), (bx, by) in zip(ctrl, ctrl[1:]):
        n = max(1, int(math.hypot(bx - ax, by - ay) / 5.0))
        for i in range(n):
            t = i / n
            pts.append((ax + (bx - ax) * t, ay + (by - ay) * t))
    pts.append(ctrl[-1])
    return pts


PATH = build_path()


def near_path(x, y, r):
    for px, py in PATH[::4]:
        if abs(px - x) < r and abs(py - y) < r and math.hypot(px - x, py - y) < r:
            return True
    return False


# ------------------------------------------------------------- kit
def k_terrain():
    k = Kit()
    k.terrain(SIZE, RES, zf, GRASS)
    k.bm.normal_update()
    for f in k.bm.faces:
        c = f.calc_center_median()
        n = f.normal
        slope = 1 - abs(n.z)
        if c.z < 1.5:
            f.material_index = SAND
        elif c.z < 7 and c.x - shore_x(c.y) < 120:
            f.material_index = SAND
        elif slope > 0.42 or c.z > 330:
            f.material_index = MOSS
        elif math.hypot(c.x - FEST[0], c.y - FEST[1]) < FEST_R + 10 or math.hypot(c.x - HALL[0], c.y - HALL[1]) < HALL_R:
            f.material_index = GROUND
        elif near_path(c.x, c.y, 14):
            f.material_index = GROUND
    return k


def k_sea():
    k = Kit()
    k.plane((-1500, 0, 0.0), 90000, 90000, WATER)
    return k


def k_tree(rng, h, kind):
    k = Kit()
    if kind == "broad":
        k.limb((0, 0, -0.5), (0, 0, h * 0.5), h * 0.05, h * 0.035)
        for i in range(5):
            a = i * 1.257 + rng.uniform(-0.3, 0.3)
            c = (math.cos(a) * h * 0.22, math.sin(a) * h * 0.22, h * rng.uniform(0.6, 0.75))
            k.blob(c, h * rng.uniform(0.2, 0.26), FOLIAGE, 1, 0.25, 0.75, rng)
        k.blob((0, 0, h * 0.85), h * 0.27, FOLIAGE, 1, 0.25, 0.7, rng)
    elif kind == "tall":
        k.limb((0, 0, -0.5), (0, 0, h * 0.7), h * 0.035, h * 0.02)
        for i in range(3):
            k.blob((rng.uniform(-1, 1), rng.uniform(-1, 1), h * (0.5 + 0.17 * i)), h * (0.2 - 0.04 * i), GRASS, 1, 0.3, 0.8, rng)
    elif kind == "bamboo":
        for i in range(9):
            a = rng.uniform(0, 6.28)
            r = rng.uniform(0, 1.2)
            top = (math.cos(a) * (r + h * 0.18), math.sin(a) * (r + h * 0.18), h * rng.uniform(0.8, 1.0))
            k.limb((math.cos(a) * r, math.sin(a) * r, -0.3), top, 0.09, 0.05, MOSS, 5)
            k.blob(top, h * 0.13, GRASS, 1, 0.35, 0.6, rng)
    elif kind == "palm":
        top = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), h))
        k.limb((0, 0, -0.3), top, 0.3, 0.2, BARK, 6)
        for i in range(7):
            a = i * 0.9
            tip = top + Vector((math.cos(a) * 3.5, math.sin(a) * 3.5, -1.4))
            k.limb(top, tip, 0.35, 0.05, FOLIAGE, 4)
    return k


def k_clump(rng, n=8, r=24):
    """Dense forest patch: several trees in one mesh (reads as continuous canopy from afar)."""
    k = Kit()
    for _ in range(n):
        x, y = rng.uniform(-r, r), rng.uniform(-r, r)
        h = rng.uniform(11, 19)
        k.limb((x, y, -1.5), (x, y, h * 0.55), h * 0.04, h * 0.03)
        for j in range(3):
            c = (x + rng.uniform(-2.5, 2.5), y + rng.uniform(-2.5, 2.5), h * rng.uniform(0.6, 0.9))
            k.blob(c, h * rng.uniform(0.24, 0.32), rng.choice((FOLIAGE, FOLIAGE, GRASS)), 1, 0.3, 0.7, rng)
    return k


def k_rock(rng):
    k = Kit()
    for _ in range(3):
        k.blob((rng.uniform(-3, 3), rng.uniform(-3, 3), 0.5), rng.uniform(2, 4.5), MOSS, 1, 0.35, 0.6, rng)
    return k


def k_arttree(rng):
    """'Artificial tree of gaudy hue': gilded trunk, lacquered red and saffron crowns, bronze bells."""
    k = Kit()
    k.limb((0, 0, 0), (0, 0, 5), 0.28, 0.18, GOLD, 10)
    for i in range(4):
        a = i * 1.57
        tip = (math.cos(a) * 2.2, math.sin(a) * 2.2, 6.5)
        k.limb((0, 0, 4.5), tip, 0.14, 0.08, GOLD, 6)
        k.blob(tip, 1.3, RED if i % 2 else SAFF, 1, 0.2, 0.8, rng)
    k.blob((0, 0, 7.6), 1.6, MALA, 1, 0.2, 0.8, rng)
    k.box((0, 0, 0.3), (1.6, 1.6, 0.6), MARBLE)
    return k


def roof_tiers(k, w, d, z, tiers, m, cap=GOLD, step=0.72):
    for t in range(tiers):
        s = step ** t
        k.cyl((0, 0, z + t * 1.6 * s + 0.6), max(w, d) * 0.72 * s, max(w, d) * 0.12 * s, 1.6 * s, m, 4,
              WL.Matrix.Rotation(math.pi / 4, 4, "Z") @ WL.Matrix.Diagonal((1, d / w, 1, 1)))
    k.kalash(0, 0, z + tiers * 1.6 * step ** (tiers - 1) + 0.2, 0.8, cap)


def k_pavilion(big=False):
    """Gem-decked festival mansion: timber posts, lime plaster plinth, cloth-and-gold tiered roof."""
    k = Kit()
    w, d, h = (18, 14, 6) if big else (10, 8, 4.2)
    k.box((0, 0, 0.6), (w + 2, d + 2, 1.2), MARBLE)
    k.stairs(0, -d / 2 - 1, 0, 4, 4, 0.3, 0.5, MARBLE)
    for ix in range(4):
        for iy in range(3):
            x = -w / 2 + w * ix / 3
            y = -d / 2 + d * iy / 2
            k.box((x, y, 1.2 + h / 2), (0.45, 0.45, h), WOOD)
            k.box((x, y, 1.2 + h - 0.2), (0.8, 0.8, 0.4), GOLD)
    k.box((0, 0, 1.2 + h + 0.25), (w + 1, d + 1, 0.5), RED)
    k.box((0, -d / 2 - 0.4, 1.2 + h - 0.8), (w + 0.6, 0.15, 1.2), SAFF)
    if big:
        k.box((0, 0, 1.2 + h + 0.5 + 2.2), (w * 0.7, d * 0.7, 4.4), MARBLE)
        for ix in range(5):
            k.box((-w * 0.28 + ix * w * 0.14, -d * 0.35 - 0.05, 1.2 + h + 2.6), (0.9, 0.2, 1.8), BLUE)
        roof_tiers(k, w * 0.8, d * 0.8, 1.2 + h + 5, 3, SAFF)
    else:
        roof_tiers(k, w, d, 1.2 + h + 0.4, 2, RED if random.random() < 0.5 else SAFF)
    # gem studs along the eave
    for ix in range(9):
        k.box((-w / 2 + ix * w / 8, -d / 2 - 0.55, 1.2 + h + 0.25), (0.35, 0.2, 0.35), MALA if ix % 2 else BLUE)
    return k


def k_stall(m):
    k = Kit()
    k.box((0, 0, 0.5), (4, 2.4, 1.0), WOOD)
    for x in (-1.9, 1.9):
        for y in (-1.6, 1.1):
            k.box((x, y, 1.4), (0.15, 0.15, 2.8 if y < 0 else 3.4), WOOD)
    k.box((0, -0.25, 3.05), (4.6, 3.6, 0.12), m, 0)
    for i in range(5):
        k.blob((-1.5 + i * 0.75, -0.3, 1.2), 0.32, (SAFF, RED, GOLD, MALA, SAFF)[i], 1, 0.2, 0.7, random)
    return k


def k_banner(m, h=11.0):
    k = Kit()
    k.cyl((0, 0, h / 2), 0.14, 0.09, h, WOOD, 6)
    k.kalash(0, 0, h, 0.25)
    bm = k.bm
    vs = [bm.verts.new(p) for p in ((0, 0, h - 0.4), (3.6, 0.2, h - 1.3), (0, 0, h - 2.6))]
    bm.faces.new(vs).material_index = m
    vs = [bm.verts.new(p) for p in ((0, 0, h - 2.6), (3.6, 0.2, h - 1.3), (0, 0, h - 0.4))]
    bm.faces.new(vs).material_index = m
    return k


def k_garland(span=24.0):
    k = Kit()
    for x in (-span / 2, span / 2):
        k.cyl((x, 0, 3.5), 0.12, 0.1, 7, WOOD, 6)
    for row, sag in ((6.6, 1.8), (5.4, 1.2)):
        n = int(span / 0.7)
        for i in range(n + 1):
            x = -span / 2 + span * i / n
            z = row - sag * (1 - (2 * x / span) ** 2)
            k.box((x, 0, z), (0.4, 0.4, 0.4), (SAFF, RED, GOLD, MARBLE)[i % 4], 0.7)
    return k


def k_lamp():
    k = Kit()
    k.cyl((0, 0, 1.6), 0.12, 0.1, 3.2, BRONZE, 6)
    k.lathe([(0.1, 0), (0.45, 0.2), (0.5, 0.35), (0.1, 0.4)], (0, 0, 3.2), BRONZE, 10)
    k.blob((0, 0, 3.75), 0.22, SAFF, 1, 0.1, 1.5)
    return k


def k_step():
    k = Kit()
    k.box((0, 0, -0.4), (4.2, 1.8, 1.2), SAND)
    return k


def k_house(rng, w, d):
    k = Kit()
    h = rng.uniform(3, 4.2)
    k.box((0, 0, h / 2 - 0.5), (w, d, h + 1), MARBLE)
    k.box((0, -d / 2 - 0.02, 1.1), (1.0, 0.1, 2.0), WOOD)
    k.cyl((0, 0, h + 1.2), max(w, d) * 0.78, 0.2, 2.6, MOSS if rng.random() < 0.6 else GROUND, 4,
          WL.Matrix.Rotation(math.pi / 4, 4, "Z") @ WL.Matrix.Diagonal((1, d / w, 1, 1)))
    return k


def k_boat(sail):
    k = Kit()
    L = 22 if sail else 8
    k.box((0, 0, 0.4), (L * 0.2, L, 1.4 if sail else 0.8), WOOD)
    k.box((0, L * 0.5, 0.8), (L * 0.12, L * 0.12, 1.6), WOOD)
    if sail:
        k.cyl((0, 0, 9), 0.25, 0.18, 17, WOOD, 6)
        k.box((0, 0.3, 10), (12, 0.2, 10), MARBLE)
        k.box((0, 0.35, 14.5), (12.2, 0.15, 0.8), RED)
    return k


def k_sudharma():
    """Sudharma, the assembly hall of the Yadavas: brick plinth, lime plaster, 60 timber pillars, tiered roofs."""
    k = Kit()
    W, D = 84.0, 56.0
    k.box((0, 0, 1.5), (W + 16, D + 16, 3.0), SAND)
    k.box((0, 0, 3.2), (W + 8, D + 8, 0.4), MARBLE)
    k.stairs(0, -D / 2 - 4, 0, 24, 11, 0.3, 0.6, MARBLE)
    # pillar grid
    nx, ny = 12, 8
    for ix in range(nx):
        for iy in range(ny):
            x = -W / 2 + W * ix / (nx - 1)
            y = -D / 2 + D * iy / (ny - 1)
            k.box((x, y, 3.4 + 0.5), (1.8, 1.8, 1.0), MARBLE)
            k.cyl((x, y, 3.4 + 1 + 5), 0.62, 0.52, 10, WOOD, 10)
            k.box((x, y, 3.4 + 11.3), (2.2, 2.2, 0.6), GOLD)
    # inner walls (lime plaster) with a doorway band
    k.box((0, D * 0.16, 3.4 + 6), (W * 0.62, D * 0.42, 12), MARBLE)
    for i in range(7):
        k.box((-W * 0.27 + i * W * 0.09, D * 0.16 - D * 0.21 - 0.1, 3.4 + 4.5), (3.0, 0.4, 7), BLUE)
    # entablature and roofs
    z = 3.4 + 11.6
    k.box((0, 0, z + 0.9), (W + 5, D + 5, 1.8), RED)
    k.box((0, -D / 2 - 2.6, z + 0.9), (W + 5, 0.5, 1.2), GOLD)
    k.box((0, 0, z + 2.2), (W + 9, D + 9, 0.8), WOOD)
    for t, (s, hh, m) in enumerate(((1.0, 7, SAFF), (0.7, 6, RED), (0.45, 5, SAFF))):
        zz = z + 2.6 + sum((7, 6, 5)[:t])
        k.cyl((0, 0, zz + hh / 2), (W + 8) * 0.71 * s, (W + 8) * 0.71 * s * 0.72, hh, m, 4,
              WL.Matrix.Rotation(math.pi / 4, 4, "Z") @ WL.Matrix.Diagonal((1, (D + 8) / (W + 8), 1, 1)))
    top = z + 2.6 + 18
    k.dome(0, 0, top, 5.5, GOLD, 12)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.kalash(sx * (W / 2 + 2), sy * (D / 2 + 2), z + 2.6, 1.2)
    return k


def k_gate():
    k = Kit()
    k.torana(0, 0, 0, 16, 13, WOOD, 3, 1.4)
    for sx in (-1, 1):
        k.kalash(sx * 8, 0, 13.5, 0.7)
    return k


def k_wall_seg():
    k = Kit()
    k.box((0, 0, 1.6), (20, 1.4, 3.2), MARBLE)
    k.box((0, 0, 3.35), (20.4, 1.8, 0.3), RED)
    return k


# distant Dwaraka massing
def k_island(rng):
    k = Kit()
    k.blob((0, 0, -30), 1, SAND, 3, 0.06, 1.0, rng)
    for v in k.bm.verts:
        v.co.x *= 1150
        v.co.y *= 760
        v.co.z = v.co.z * 55 + 30 if v.co.z > 0 else v.co.z * 30
    return k


def k_dw_block(rng):
    k = Kit()
    w, d, h = rng.uniform(24, 46), rng.uniform(20, 40), rng.uniform(14, 30)
    k.box((0, 0, h / 2), (w, d, h), MARBLE)
    k.box((0, 0, h + 4), (w * 0.6, d * 0.6, 8), MARBLE)
    k.dome(0, 0, h + 8, min(w, d) * 0.22, GOLD, 8)
    return k


def k_dw_tower(rng):
    k = Kit()
    h = rng.uniform(45, 80)
    k.lathe([(9, 0), (8, h * 0.6), (6, h * 0.62), (6, h)], (0, 0, 0), MARBLE, 12)
    k.dome(0, 0, h, 6.5, GOLD, 8)
    return k


def k_seawall():
    k = Kit()
    k.box((0, 0, 4), (120, 10, 16), MARBLE)
    k.box((0, -3, 13), (120, 4, 2.5), GOLD)
    return k


def k_causeway():
    k = Kit()
    k.box((0, 0, 3.5), (100, 14, 1.5), MARBLE)
    for x in (-40, 0, 40):
        k.box((x, 0, -3), (7, 12, 12), MARBLE)
    return k


def k_ridge(rng, L=6000, depth=900, h=700):
    k = Kit()
    n = 60

    def f(u):
        return h * (0.55 + 0.25 * math.sin(u * 7.1 + 1) + 0.15 * math.sin(u * 19.3) + 0.05 * math.sin(u * 47))
    row0 = [k.bm.verts.new((-L / 2 + L * i / n, -depth / 2, -20)) for i in range(n + 1)]
    row1 = [k.bm.verts.new((-L / 2 + L * i / n, 0, f(i / n))) for i in range(n + 1)]
    row2 = [k.bm.verts.new((-L / 2 + L * i / n, depth / 2, -20)) for i in range(n + 1)]
    for a, b in ((row0, row1), (row1, row2)):
        for i in range(n):
            k.bm.faces.new((a[i], a[i + 1], b[i + 1], b[i])).material_index = MOSS
    k.open_surface = True
    return k


# ------------------------------------------------------------- layout
def build():
    W = World(SLUG, seed=12)
    rng = random.Random(12)
    random.seed(12)
    WL.LOOK["MAT_Grass"] = ((0.13, 0.25, 0.05), 0.9, 0.0, 0.35, 0.3)
    WL.LOOK["MAT_Moss"] = ((0.30, 0.29, 0.24), 0.9, 0.0, 0.3, 0.4)
    WL.LOOK["MAT_Sandstone"] = ((0.70, 0.58, 0.42), 0.85, 0.0, 0.15, 0.25)
    W.mats = WL.materials(haze_rgb=(0.80, 0.84, 0.90), haze_dist=4200.0, haze_max=0.72, haze_strength=0.85,
                          water_rgb=(0.03, 0.40, 0.38))

    W.piece("terrain", k_terrain()); W.put("terrain")
    W.piece("sea", k_sea()); W.put("sea")

    # --- kit
    for i, kind in enumerate(("broad", "broad", "tall", "bamboo", "palm")):
        W.piece(f"tree_{kind}{i}", k_tree(rng, (14 if kind != "palm" else 13), kind))
    tree_names = [f"tree_{k}{i}" for i, k in enumerate(("broad", "broad", "tall", "bamboo", "palm"))]
    for i in range(4):
        W.piece(f"clump{i}", k_clump(rng))
    for i in range(3):
        W.piece(f"rock{i}", k_rock(rng))
    W.piece("arttree", k_arttree(rng))
    W.piece("pavilion", k_pavilion())
    W.piece("pavilion_big", k_pavilion(True))
    W.piece("stall_red", k_stall(RED)); W.piece("stall_saff", k_stall(SAFF)); W.piece("stall_blue", k_stall(BLUE))
    W.piece("banner_saff", k_banner(SAFF)); W.piece("banner_red", k_banner(RED)); W.piece("banner_gold", k_banner(GOLD))
    W.piece("garland", k_garland())
    W.piece("lamp", k_lamp())
    W.piece("step", k_step())
    for i in range(3):
        W.piece(f"house{i}", k_house(rng, rng.uniform(6, 10), rng.uniform(5, 8)))
    W.piece("boat", k_boat(False)); W.piece("ship", k_boat(True))
    W.piece("sudharma", k_sudharma())
    W.piece("gate", k_gate())
    W.piece("wall", k_wall_seg())
    W.piece("dw_island", k_island(rng))
    for i in range(4):
        W.piece(f"dw_block{i}", k_dw_block(rng))
    for i in range(2):
        W.piece(f"dw_tower{i}", k_dw_tower(rng))
    W.piece("dw_seawall", k_seawall())
    W.piece("causeway", k_causeway())
    W.piece("ridge", k_ridge(rng))

    # --- Sudharma hall precinct
    W.put("sudharma", HALL[0], HALL[1], HALL_Z, 0)
    W.put("gate", HALL[0], HALL[1] - 105, HALL_Z, 0)
    for side in range(4):
        for j in range(-4, 5):
            if side == 0 and abs(j) < 1:
                continue
            if side in (0, 1):
                x, y, yaw = HALL[0] + j * 20, HALL[1] + (-105 if side == 0 else 105), 0
            else:
                x, y, yaw = HALL[0] + (-95 if side == 2 else 95), HALL[1] + j * 20 * 1.1, 90
            if abs(y - HALL[1]) > 106 or abs(x - HALL[0]) > 96:
                continue
            W.put("wall", x, y, zf(x, y), yaw)
    for j in range(-3, 4):
        for sx in (-1, 1):
            W.put("lamp", HALL[0] + sx * 14, HALL[1] - 115 - (j + 3) * 14, zf(HALL[0] + sx * 14, HALL[1] - 115 - (j + 3) * 14))
    for i in range(16):
        a = i / 16 * 2 * math.pi
        x, y = HALL[0] + math.cos(a) * 75, HALL[1] + math.sin(a) * 60
        if abs(math.sin(a)) < 0.7 or math.sin(a) > 0:
            W.put(tree_names[i % 2], x, y, zf(x, y), rng.uniform(0, 360), rng.uniform(0.9, 1.2))

    # --- festival ground
    fx, fy = FEST
    W.put("pavilion_big", fx, fy + 40, FEST_Z, 180)
    for i in range(14):
        a = i / 14 * 2 * math.pi + 0.1
        x, y = fx + math.cos(a) * 140, fy + math.sin(a) * 140
        yaw = math.degrees(a) + 90 + 180
        W.put("pavilion_big" if i % 4 == 0 else "pavilion", x, y, FEST_Z, yaw)
    for ring, rr in enumerate((62, 98)):
        n = 22 if ring == 0 else 34
        for i in range(n):
            a = i / n * 2 * math.pi
            x, y = fx + math.cos(a) * rr, fy + math.sin(a) * rr
            W.put(("stall_red", "stall_saff", "stall_blue")[i % 3], x, y, FEST_Z, math.degrees(a) + 90)
    for i in range(6):  # avenue stalls along the four radial ways
        a = i / 6 * 2 * math.pi
        for d in range(115, 175, 9):
            for side in (-1, 1):
                px = fx + math.cos(a) * d - math.sin(a) * side * 9
                py = fy + math.sin(a) * d + math.cos(a) * side * 9
                W.put(("stall_saff", "stall_red")[side > 0], px, py, zf(px, py), math.degrees(a) + 90 * side)
    for i in range(48):
        a = i / 48 * 2 * math.pi
        x, y = fx + math.cos(a) * 168, fy + math.sin(a) * 168
        W.put(("banner_saff", "banner_red", "banner_gold")[i % 3], x, y, zf(x, y), math.degrees(a))
        if i % 2 == 0:
            gx, gy = fx + math.cos(a + 0.065) * 168, fy + math.sin(a + 0.065) * 168
            W.put("garland", gx, gy, zf(gx, gy), math.degrees(a) + 90)
    for i in range(12):
        a = i / 12 * 2 * math.pi
        for d in (20, 44):
            x, y = fx + math.cos(a) * d, fy + math.sin(a) * d
            W.put("garland", x, y, FEST_Z, math.degrees(a) + 90)
    for i in range(30):  # grove of gaudy artificial trees
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(25, 52)
        x, y = fx + math.cos(a) * r, fy - 10 + math.sin(a) * r
        W.put("arttree", x, y, FEST_Z, rng.uniform(0, 360), rng.uniform(0.9, 1.3))
    for i in range(36):
        a = i / 36 * 2 * math.pi
        x, y = fx + math.cos(a) * 80, fy + math.sin(a) * 80
        W.put("lamp", x, y, FEST_Z)

    # --- processional path
    for i in range(1, len(PATH)):
        (ax, ay), (bx, by) = PATH[i - 1], PATH[i]
        yaw = math.degrees(math.atan2(by - ay, bx - ax)) - 90
        W.put("step", bx, by, zf(bx, by), yaw)
        if i % 8 == 0:
            for side in (-1, 1):
                d = Vector((bx - ax, by - ay)).normalized()
                px, py = bx - d.y * side * 4, by + d.x * side * 4
                W.put("lamp" if i % 16 else ("banner_saff" if side < 0 else "banner_red"), px, py, zf(px, py), yaw)
    for frac in (0.3, 0.6, 0.85):  # rest pavilions
        bx, by = PATH[int(len(PATH) * frac)]
        px, py = bx + 18, by - 12
        W.put("pavilion", px, py, zf(px, py) - 0.6, rng.uniform(0, 360))
    sx, sy = PATH[-1]
    W.put("pavilion_big", sx + 6, sy + 22, zf(sx + 6, sy + 22) - 1.0, 200)
    for i in range(10):
        a = i / 10 * 2 * math.pi
        x, y = sx + 6 + math.cos(a) * 26, sy + 22 + math.sin(a) * 26
        W.put(("banner_saff", "banner_red")[i % 2], x, y, zf(x, y) - 0.5, math.degrees(a))

    # --- village by the shore and boats
    n_house = 0
    tries = 0
    while n_house < 230 and tries < 6000:
        tries += 1
        y = rng.uniform(-1700, 1600)
        x = shore_x(y) + rng.uniform(90, 330)
        z = zf(x, y)
        if z < 4 or z > 40 or math.hypot(x - HALL[0], y - HALL[1]) < 180 or math.hypot(x - FEST[0], y - FEST[1]) < 260:
            continue
        if not (-1900 < x < 1900):
            continue
        W.put(f"house{rng.randrange(3)}", x, y, z, rng.choice((0, 90, 180, 270)) + rng.uniform(-8, 8))
        n_house += 1
    for i in range(46):
        y = rng.uniform(-1800, 1800)
        x = shore_x(y) - rng.uniform(120, 900)
        W.put("boat", x, y, 0.2, rng.uniform(0, 360))
    for i in range(18):
        x = rng.uniform(-2600, -1300)
        y = rng.uniform(-1600, 900)
        W.put("ship", x, y, 0.3, rng.uniform(0, 360))

    # --- forest, rocks
    n_tree = n_clump = n_rock = 0
    tries = 0
    while (n_clump < 3000 or n_tree < 1500 or n_rock < 450) and tries < 60000:
        tries += 1
        x, y = rng.uniform(-1950, 1950), rng.uniform(-1950, 1950)
        z = zf(x, y)
        dfest = math.hypot(x - FEST[0], y - FEST[1])
        dhall = math.hypot(x - HALL[0], y - HALL[1])
        if z < 3 or dfest < FEST_R + 30 or dhall < HALL_R + 25 or math.hypot(x - FEST[0] + 215, y - FEST[1] + 250) < 70:
            continue
        coast = x - shore_x(y)
        if coast < 140:
            if n_tree < 1500 and rng.random() < 0.6 and z > 1.5:
                W.put(tree_names[4], x, y, z, rng.uniform(0, 360), rng.uniform(0.8, 1.25)); n_tree += 1
            continue
        if near_path(x, y, 9):
            continue
        hill = hills(x, y)
        if z > 300 or (hill > 180 and rng.random() < 0.22):
            if n_rock < 450:
                W.put(f"rock{rng.randrange(3)}", x, y, z - 1, rng.uniform(0, 360), rng.uniform(0.8, 2.2)); n_rock += 1
            continue
        if hill > 25 and n_clump < 3000:
            W.put(f"clump{rng.randrange(4)}", x, y, z, rng.uniform(0, 360), rng.uniform(1.1, 1.6)); n_clump += 1
        elif n_tree < 1500 and rng.random() < (0.9 if hill > 5 else 0.35):
            nm = tree_names[rng.choice((0, 1, 2, 3, 3))]
            W.put(nm, x, y, z, rng.uniform(0, 360), rng.uniform(0.8, 1.4)); n_tree += 1

    # --- Dwaraka in the distance
    dx, dy = DWK
    W.put("dw_island", dx, dy, 0)
    n_dw = 0
    while n_dw < 260:
        a, r = rng.uniform(0, 2 * math.pi), math.sqrt(rng.random()) * 0.82
        x, y = dx + math.cos(a) * r * 1150, dy + math.sin(a) * r * 760
        zt = 30 + 55 * math.sqrt(max(0.0, 1 - r * r)) - 8
        if rng.random() < 0.12:
            W.put(f"dw_tower{rng.randrange(2)}", x, y, zt, 0, rng.uniform(0.9, 1.3))
        else:
            W.put(f"dw_block{rng.randrange(4)}", x, y, zt, rng.choice((0, 90)) + rng.uniform(-5, 5))
        n_dw += 1
    for i in range(30):
        a = i / 30 * 2 * math.pi
        x, y = dx + math.cos(a) * 1180, dy + math.sin(a) * 790
        W.put("dw_seawall", x, y, 0, math.degrees(a) + 90)
    cy = dy + 120
    ex = dx + 1150
    sx_ = shore_x(cy)
    n = int((sx_ - ex) / 100) + 1
    for i in range(n):
        W.put("causeway", ex + (i + 0.5) * (sx_ - ex) / n, cy, 0, 0)

    # --- painted far ridges inland (east and north) and across the gulf (south-west)
    for (x, y, yaw, s) in ((7500, 500, 90, 1.1), (6800, 4600, 50, 1.0), (2500, 7200, 0, 1.2), (-1500, 8200, 10, 0.9),
                           (8200, -3500, 120, 0.9), (5200, -6200, 150, 0.7), (-3500, -9000, 170, 0.6), (11000, 1800, 95, 1.5)):
        W.put("ridge", x, y, 0, yaw, s)
    return W


def tri_count(me):
    return sum(len(p.vertices) - 2 for p in me.polygons)


def setup_render(W, samples):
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
    except Exception:
        pass
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    sc.render.resolution_percentage = 100
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Base Contrast"
    except TypeError:
        sc.view_settings.view_transform = "Standard"
    sc.view_settings.exposure = 0.0
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 85


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    out_dir = argv[0] if argv and not argv[0].startswith("--") else HERE
    no_render = "--no-render" in argv
    samples = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 16
    t0 = time.time()
    W = build()
    W.sky(34, 205, zenith=(0.20, 0.42, 0.78), horizon=(0.80, 0.84, 0.88), glow=(1.0, 0.86, 0.66),
          glow_power=12.0, glow_strength=0.5, ground=(0.30, 0.52, 0.52), sun_strength=3.6, sun_rgb=(1.0, 0.93, 0.83))
    cams = {
        "wide": ((1300.0, -1700.0, 640.0), (-600.0, 200.0, 0.0), 24),
        "hero": ((FEST[0] - 215, FEST[1] - 250, FEST_Z + 30), (PEAK[0] - 100, PEAK[1] - 100, 230.0), 30),
    }
    cam_objs = {}
    for name, (loc, tgt, lens) in cams.items():
        co = W.camera(loc, tgt, lens)
        co.name = f"CAM_{name}"
        co.data.clip_end = 90000
        cam_objs[name] = co
    build_s = time.time() - t0
    os.makedirs(out_dir, exist_ok=True)
    blend = f"/mnt/project-files/megaworlds/{SLUG}/{SLUG}.blend"
    os.makedirs(os.path.dirname(blend), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
    counts = {}
    for row in W.layout:
        counts[row["piece"]] = counts.get(row["piece"], 0) + 1
    uniq = sum(tri_count(me) for me in W.meshes.values())
    inst = sum(tri_count(W.meshes[p]) * n for p, n in counts.items())
    renders = []
    if not no_render:
        setup_render(W, samples)
        for name, co in cam_objs.items():
            bpy.context.scene.camera = co
            path = os.path.join(out_dir, "renders", f"Raivataka_{name}.jpg")
            os.makedirs(os.path.dirname(path), exist_ok=True)
            bpy.context.scene.render.filepath = path
            t1 = time.time()
            bpy.ops.render.render(write_still=True)
            renders.append({"view": name, "file": os.path.relpath(path, out_dir), "seconds": round(time.time() - t1, 1)})
    idx = {
        "world": SLUG, "name": "Raivataka hill and the Sudharma hall", "nb3": "World 12 (DWK)", "episode": "s2e08_khandava",
        "terrain_size_m": SIZE, "terrain_res": RES, "instances": len(W.layout), "pieces": counts,
        "unique_tris": uniq, "instanced_tris": inst,
        "cameras": {k: {"loc": v[0], "target": v[1], "lens": v[2]} for k, v in cams.items()},
        "build_seconds": round(build_s, 1), "renders": renders,
        "render_seconds": round(sum(r["seconds"] for r in renders), 1), "blend": blend, "seed": 12,
    }
    if not no_render or not os.path.exists(os.path.join(out_dir, "world_index.json")):
        json.dump(idx, open(os.path.join(out_dir, "world_index.json"), "w"), indent=1)
    print("INDEX", json.dumps({k: idx[k] for k in ("instances", "unique_tris", "instanced_tris", "build_seconds", "render_seconds")}))


if __name__ == "__main__":
    main()
