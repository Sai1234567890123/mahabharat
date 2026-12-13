#!/usr/bin/env python3
"""L_Khandava: the forest and the burning (NB3 World 9, KHD).

Usage: python build_khandava.py -- <out_dir> [--no-render] [--samples N] [--state both|living|ash]

A 4 x 4 km tile (inside a 14 km haze ring) on the east bank of a meandering Yamuna.
North half: the living Khandava forest (dense mixed canopy, emergents, banyans, understory) rising to a
forested swell. South half (default --state both): the after-the-fire ash plain (charred snags, burnt
banyan skeletons, logs, ash mounds, embers, low-density smoke volumes), with a scorched fire-line band
between. On the bank: the Yamuna grove (timber-and-lime mansions, pavilions, two seats, ghat, chariots).
Origin = tile centre; X east, Y north, Z up, metres. Kit fronts face -Y. Fixed seed.
"""
import json
import math
import os
import random
import sys
import time

import bpy  # noqa: I001 (bpy first: it registers bmesh/mathutils)
import bmesh
from mathutils import Matrix, Vector

ROOT = "/home/claude/mahabharat/world"
sys.path.insert(0, os.path.join(ROOT, "cities"))
import worldlib as wl  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
BLEND_DIR = "/mnt/project-files/megaworlds/khandava"

# extra material slots (runtime only; worldlib file untouched)
EXTRA = {
    "MAT_Ash": ((0.20, 0.185, 0.175), 0.95, 0.0, 0.35, 0.3),
    "MAT_Char": ((0.025, 0.022, 0.02), 0.9, 0.0, 0.3, 0.6),
    "MAT_Scorched": ((0.30, 0.13, 0.03), 0.8, 0.0, 0.35, 0.4),
    "MAT_Ember": ((1.0, 0.35, 0.05), 0.5, 0.0, 0.0, 0.0),
    "MAT_Smoke": ((0.5, 0.5, 0.5), 0.5, 0.0, 0.0, 0.0),
    "MAT_SandBank": ((0.55, 0.47, 0.33), 0.95, 0.0, 0.15, 0.2),
    "MAT_Floor": ((0.045, 0.085, 0.03), 0.95, 0.0, 0.3, 0.4),
}
for n, v in EXTRA.items():
    if n not in wl.SLOTS:
        wl.SLOTS.append(n)
    wl.LOOK[n] = v
ASH, CHAR, SCORCH, EMBER, SMOKE, SANDB, FLOOR = (wl.SLOTS.index(n) for n in EXTRA)
F, BARK, WOOD, GOLD, MARBLE, RED, GRASS, MOSS, GROUND, WATER, SAFF = (
    wl.FOLIAGE, wl.BARK, wl.WOOD, wl.GOLD, wl.MARBLE, wl.RED, wl.GRASS, wl.MOSS, wl.GROUND, wl.WATER, wl.SAFF)

HALF = 2000.0  # inner tile half size
STATE = "both"


# ------------------------------------------------------------------ terrain
def rc(y):
    """Yamuna centreline x at y."""
    return -1300 + 170 * math.sin(y / 650.0) + 60 * math.sin(y / 230.0 + 1.0)


def edge(x):
    """Burn line y (living to the north, ash to the south)."""
    return 40 * math.sin(x / 230.0) + 25 * math.sin(x / 97.0 + 2.0) - 20


def zone(x, y):
    if STATE == "living":
        return "live"
    if STATE == "ash":
        return "ash"
    e = edge(x)
    if y > e + 110:
        return "live"
    if y < e - 110:
        return "ash"
    return "band"


def ss(a, b, v):
    t = min(1.0, max(0.0, (v - a) / (b - a)))
    return t * t * (3 - 2 * t)


GROVE = (None, 620.0)


def grove_c():
    return (rc(GROVE[1]) + 330.0, GROVE[1])


def height(x, y):
    d = x - rc(y)
    ad = abs(d)
    if d > 0:
        land = (55 * math.exp(-((x - 500) ** 2 + (y - 1300) ** 2) / (950.0 ** 2))
                + 30 * math.exp(-((x - 900) ** 2 + (y + 1200) ** 2) / (1100.0 ** 2))
                + 14 * math.sin(x / 410.0) * math.cos(y / 530.0) + 6 * math.sin(x / 170.0 + y / 210.0))
        land = 3.0 + max(0.0, land) * ss(180, 750, d)
        r = max(abs(x), abs(y))
        land += max(0.0, r - 2300) * 0.07 * (1 + 0.5 * math.sin(x / 900.0) * math.cos(y / 700.0))
    else:
        land = 2.0 + 0.8 * math.sin(x / 300.0) * math.sin(y / 250.0)
        land += max(0.0, -d - 3500) * 0.06
    gx, gy = grove_c()
    gd = math.hypot(x - gx, y - gy)
    if gd < 260:  # flatten the grove terrace
        land = land * ss(120, 260, gd) + 3.2 * (1 - ss(120, 260, gd))
    t = ss(130, 240, ad)
    return -5.0 * (1 - t) + land * t


def terrain_mat(x, y, z, outer=False):
    d = x - rc(y)
    if z < 2.6 and abs(d) < 330:
        return SANDB
    if d < 0:
        return GRASS
    gx, gy = grove_c()
    if math.hypot(x - gx, y - gy) < 190:
        return GRASS
    zz = zone(x, y)
    if outer and max(abs(x), abs(y)) > 5200:
        return F
    if zz == "live":
        return F if outer else FLOOR
    if zz == "band":
        return GROUND
    return ASH


def build_terrain(W, name, size, res, outer):
    k = wl.Kit()
    bm = k.bm
    n = res
    rows = []
    for j in range(n + 1):
        row = []
        for i in range(n + 1):
            x = -size / 2 + size * i / n
            y = -size / 2 + size * j / n
            z = height(x, y)
            if outer and abs(x) < HALF - 1 and abs(y) < HALF - 1:
                z -= 6.0
            if outer and max(abs(x), abs(y)) > 2300:  # far canopy roughness
                z += 9 * math.sin(x / 61.0) * math.cos(y / 53.0) * (1 if x > rc(y) else 0.2)
            row.append(bm.verts.new((x, y, z)))
        rows.append(row)
    for j in range(n):
        for i in range(n):
            vs = (rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i])
            f = bm.faces.new(vs)
            c = sum((v.co for v in vs), Vector()) / 4
            f.material_index = terrain_mat(c.x, c.y, c.z, outer)
    k.open_surface = True
    W.piece(name, k)
    W.put(name)


# ------------------------------------------------------------------ kit
def k_tree(W, name, h, rng, m=F, spread=1.0, banyan=False):
    k = wl.Kit()
    wl.tree(k, 0, 0, 0, h, rng, spread, m, banyan)
    W.piece(name, k)


def k_bush(W, name, rng, m=F, r=2.2, n=5):
    k = wl.Kit()
    for _ in range(n):
        k.blob((rng.uniform(-1.5, 1.5), rng.uniform(-1.5, 1.5), r * 0.6 + rng.uniform(0, 1)), r * rng.uniform(0.6, 1.0), m, 1, 0.3, 0.8, rng)
    W.piece(name, k)


def k_reeds(W, rng):
    k = wl.Kit()
    for _ in range(14):
        x, y = rng.uniform(-1.4, 1.4), rng.uniform(-1.4, 1.4)
        h = rng.uniform(1.8, 3.2)
        k.limb((x, y, 0), (x + rng.uniform(-0.4, 0.4), y + rng.uniform(-0.4, 0.4), h), 0.12, 0.01, GRASS, 4)
    W.piece("reeds", k)


def k_snag(W, name, h, rng, r=0.6):
    k = wl.Kit()
    top = Vector((rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), h))
    k.limb((0, 0, -0.5), top, r, r * 0.35, CHAR, 7)
    for _ in range(rng.randint(1, 3)):
        a = rng.uniform(0, 6.28)
        z0 = h * rng.uniform(0.45, 0.85)
        L = h * rng.uniform(0.12, 0.3)
        k.limb((0, 0, z0), (math.cos(a) * L, math.sin(a) * L, z0 + L * 0.7), r * 0.3, r * 0.1, CHAR, 5)
    k.cyl((0, 0, 0.3), r * 1.6, r, 1.2, CHAR, 7)  # flared butt
    W.piece(name, k)


def k_skeleton(W, name, h, rng):
    """A burnt banyan: thick trunk, bare limbs and aerial-root stubs, no crown."""
    k = wl.Kit()
    tr = h * 0.07
    top = Vector((0, 0, h * 0.5))
    k.limb((0, 0, -0.5), top, tr, tr * 0.7, CHAR, 8)
    for i in range(6):
        a = 2 * math.pi * i / 6 + rng.uniform(-0.4, 0.4)
        L = h * rng.uniform(0.3, 0.5)
        tip = top + Vector((math.cos(a) * L, math.sin(a) * L, h * rng.uniform(0.1, 0.35)))
        k.limb(top, tip, tr * 0.45, tr * 0.12, CHAR, 6)
        for _ in range(2):
            hx = top + (tip - top) * rng.uniform(0.3, 0.9)
            k.limb(hx, (hx.x, hx.y, hx.z - h * rng.uniform(0.15, 0.4)), 0.1, 0.12, CHAR, 5)
    W.piece(name, k)


def k_log(W, rng):
    k = wl.Kit()
    k.limb((-6, 0, 0.35), (6, rng.uniform(-0.5, 0.5), 0.3), 0.45, 0.3, CHAR, 7)
    k.limb((2, 0, 0.35), (4.5, 1.6, 0.4), 0.15, 0.06, CHAR, 5)
    W.piece("char_log", k)


def k_ashmound(W, rng):
    k = wl.Kit()
    k.blob((0, 0, 0), 5.0, ASH, 2, 0.3, 0.12, rng)
    k.blob((3, 1, 0), 3.0, ASH, 1, 0.3, 0.15, rng)
    W.piece("ash_mound", k)


def k_ember(W, rng):
    k = wl.Kit()
    for _ in range(5):
        k.blob((rng.uniform(-3, 3), rng.uniform(-3, 3), 0.05), rng.uniform(0.8, 1.8), EMBER, 1, 0.35, 0.12, rng)
    k.limb((-2.5, -0.5, 0.25), (2.5, 0.8, 0.3), 0.3, 0.2, CHAR, 6)
    W.piece("ember_bed", k)


def k_stump(W, rng):
    k = wl.Kit()
    k.cyl((0, 0, 0.4), 0.9, 0.6, 1.6, CHAR, 8)
    W.piece("char_stump", k)


def k_smoke(W, rng):
    k = wl.Kit()
    res = bmesh.ops.create_icosphere(k.bm, subdivisions=2, radius=1.0, matrix=Matrix.Diagonal((1, 1, 0.55, 1)))
    for v in res["verts"]:
        v.co *= 1 + rng.uniform(-0.12, 0.12)
    k._paint(res["verts"], SMOKE)
    W.piece("smoke_puff", k)


def pyramid(k, c, half, h, m):
    k.cyl((c[0], c[1], c[2] + h / 2), half * 1.414, 0.05, h, m, 4, Matrix.Rotation(math.pi / 4, 4, "Z"))


def k_mansion(W):
    """Two-storey riverside mansion: brick plinth, lime-plastered ground floor, open timber upper hall."""
    k = wl.Kit()
    k.box((0, 0, 0.6), (16, 12, 1.2), RED)
    k.box((0, 0, 3.2), (13, 9, 4.0), MARBLE)
    k.box((0, -4.55, 2.6), (2.4, 0.2, 2.8), WOOD)  # door leaf
    k.box((0, 0, 5.4), (15, 11, 0.4), WOOD)
    for i in range(6):
        for j in (-1, 1):
            k.box((-6.5 + i * 2.6, j * 5.0, 7.0), (0.35, 0.35, 2.8), WOOD)
    for i in (-1, 1):
        k.box((i * 6.5, 0, 7.0), (0.35, 10, 0.3), WOOD)
    k.box((0, 0, 8.5), (16.5, 12.5, 0.4), WOOD)
    pyramid(k, (0, 0, 8.7), 7.6, 6.0, GROUND)
    k.kalash(0, 0, 14.5, 0.8, GOLD)
    W.piece("grove_mansion", k)


def k_pavilion(W):
    k = wl.Kit()
    k.box((0, 0, 0.4), (9, 9, 0.8), RED)
    for i in (-1, 1):
        for j in (-1, 1):
            k.cyl((i * 3.6, j * 3.6, 2.6), 0.22, 0.2, 3.6, WOOD, 8)
    k.box((0, 0, 4.5), (9.4, 9.4, 0.3), WOOD)
    pyramid(k, (0, 0, 4.65), 5.0, 3.6, SAFF)
    k.kalash(0, 0, 8.3, 0.5, GOLD)
    W.piece("grove_pavilion", k)


def k_seats(W):
    """The 'two very costly seats': a low lime dais with two gilded seats and a canopy."""
    k = wl.Kit()
    k.box((0, 0, 0.3), (6, 4, 0.6), MARBLE)
    for x in (-1.2, 1.2):
        k.box((x, 0, 0.95), (1.2, 1.0, 0.7), GOLD)
        k.box((x, 0.45, 1.6), (1.2, 0.15, 1.2), GOLD)
    for i in (-1, 1):
        for j in (-1, 1):
            k.cyl((i * 2.7, j * 1.8, 2.0), 0.08, 0.08, 3.4, WOOD, 6)
    k.box((0, 0, 3.75), (6, 4.2, 0.12), SAFF)
    W.piece("grove_seats", k)


def k_chariot(W):
    k = wl.Kit()
    k.box((0, 0, 1.3), (1.8, 1.4, 0.9), WOOD)
    k.box((0, 0, 1.8), (1.9, 1.5, 0.08), GOLD)
    for x in (-1.05, 1.05):
        k.cyl((x, 0, 0.8), 0.8, 0.8, 0.12, WOOD, 16, Matrix.Rotation(math.pi / 2, 4, "Y"))
    k.limb((0, -0.6, 1.0), (0, -4.2, 1.3), 0.07, 0.06, WOOD, 6)
    k.limb((0, 0.5, 1.8), (0, 0.5, 5.5), 0.04, 0.04, WOOD, 6)
    k.box((0.45, 0.5, 5.0), (0.9, 0.03, 0.6), SAFF)
    W.piece("chariot", k)


def k_ghat(W):
    k = wl.Kit()
    for i in range(10):
        k.box((0, -i * 0.8, 2.6 - i * 0.55), (24, 0.8, 0.55 + 0.1), RED)
    W.piece("ghat_steps", k)


# ------------------------------------------------------------------ layout
def jitter_grid(rng, x0, x1, y0, y1, step):
    y = y0
    while y < y1:
        x = x0
        while x < x1:
            yield x + rng.uniform(-0.45, 0.45) * step, y + rng.uniform(-0.45, 0.45) * step
            x += step
        y += step


def build(W):
    rng = W.rng
    wl_mats = wl.materials(haze_rgb=(0.78, 0.82, 0.86), haze_dist=3600.0, haze_max=0.72, haze_strength=0.8,
                          water_rgb=(0.025, 0.09, 0.085))
    special_materials()
    build_terrain(W, "terrain_inner", 2 * HALF, 200, False)
    build_terrain(W, "terrain_outer", 14000.0, 140, True)

    # water: one sheet across the river corridor (terrain hides it elsewhere)
    k = wl.Kit()
    k.plane((-1300, 0, 0.0), 2600, 14000, WATER)
    W.piece("yamuna_water", k)
    W.put("yamuna_water")

    # kit
    trees = []
    for i, (h, sp) in enumerate([(30, 0.8), (26, 0.9), (22, 1.1), (34, 0.75)]):
        k_tree(W, f"sal_{i}", h, rng, F, sp)
        trees.append(f"sal_{i}")
    k_tree(W, "kadamba", 22, rng, F, 1.2)
    k_tree(W, "banyan", 24, rng, F, 1.3, True)
    k_tree(W, "emergent", 46, rng, F, 0.8)
    k_tree(W, "scorched_0", 26, rng, SCORCH, 0.8)
    k_tree(W, "scorched_1", 20, rng, SCORCH, 1.0)
    k_bush(W, "bush", rng)
    k_bush(W, "fern", rng, MOSS, 1.3, 4)
    k_reeds(W, rng)
    for i, h in enumerate((8, 14, 22)):
        k_snag(W, f"snag_{i}", h, rng, 0.35 + h * 0.025)
    k_skeleton(W, "banyan_skeleton", 22, rng)
    k_log(W, rng)
    k_ashmound(W, rng)
    k_ember(W, rng)
    k_stump(W, rng)
    k_smoke(W, rng)
    k_mansion(W)
    k_pavilion(W)
    k_seats(W)
    k_chariot(W)
    k_ghat(W)

    gx, gy = grove_c()

    def ok_land(x, y, margin=60):
        return x - rc(y) > 240 + margin and abs(x) < HALF and abs(y) < HALF

    # forest + ash, jittered grid over the east bank
    for x, y in jitter_grid(rng, -HALF + 10, HALF, -HALF + 10, HALF, 24.0):
        if not ok_land(x, y, rng.uniform(0, 80)):
            continue
        gd = math.hypot(x - gx, y - gy)
        if gd < 200:
            continue
        z = height(x, y)
        zz = zone(x, y)
        r = rng.random()
        if zz == "live":
            if gd < 260 and r < 0.5:
                continue
            if r < 0.04:
                W.put("emergent", x, y, z, rng.uniform(0, 360), rng.uniform(0.85, 1.2))
            elif r < 0.10:
                W.put("banyan", x, y, z, rng.uniform(0, 360), rng.uniform(0.9, 1.4))
            elif r < 0.22:
                W.put("kadamba", x, y, z, rng.uniform(0, 360), rng.uniform(0.8, 1.2))
            else:
                W.put(rng.choice(trees), x, y, z, rng.uniform(0, 360), rng.uniform(0.75, 1.25))
            if rng.random() < 0.35:
                W.put(rng.choice(("bush", "fern")), x + rng.uniform(-10, 10), y + rng.uniform(-10, 10), z - 0.3,
                      rng.uniform(0, 360), rng.uniform(0.8, 1.6))
        elif zz == "band":
            if r < 0.55:
                W.put(rng.choice(("scorched_0", "scorched_1")), x, y, z, rng.uniform(0, 360), rng.uniform(0.8, 1.2))
            else:
                W.put(rng.choice(("snag_1", "snag_2")), x, y, z, rng.uniform(0, 360), rng.uniform(0.8, 1.2))
        else:
            if r < 0.62:
                W.put(rng.choice(("snag_0", "snag_1", "snag_1", "snag_2")), x, y, z - 0.2, rng.uniform(0, 360),
                      rng.uniform(0.7, 1.3))
            elif r < 0.68:
                W.put("banyan_skeleton", x, y, z - 0.3, rng.uniform(0, 360), rng.uniform(0.9, 1.3))
            elif r < 0.78:
                W.put("char_log", x, y, z, rng.uniform(0, 360), rng.uniform(0.7, 1.3))
            elif r < 0.86:
                W.put("char_stump", x, y, z - 0.2, rng.uniform(0, 360), rng.uniform(0.7, 1.4))
            elif r < 0.93:
                W.put("ash_mound", x, y, z - 0.4, rng.uniform(0, 360), rng.uniform(0.6, 1.5))
            elif r < 0.96:
                W.put("ember_bed", x, y, z, rng.uniform(0, 360), rng.uniform(0.7, 1.3))

    # west floodplain: kans reeds and sparse trees; reeds on both banks
    for x, y in jitter_grid(rng, -HALF + 10, HALF, -HALF + 10, HALF, 30.0):
        d = x - rc(y)
        if abs(y) > HALF - 5 or abs(x) > HALF - 5:
            continue
        if -1200 < d < -250:
            if rng.random() < 0.55:
                W.put("reeds", x, y, height(x, y), rng.uniform(0, 360), rng.uniform(0.8, 1.6))
            if rng.random() < 0.05:
                W.put(rng.choice(("kadamba", "sal_2")), x, y, height(x, y), rng.uniform(0, 360), rng.uniform(0.7, 1.1))
        elif 240 < d < 330 and rng.random() < 0.6 and math.hypot(x - gx, y - gy) > 230:
            if zone(x, y) != "ash":
                W.put("reeds", x, y, height(x, y), rng.uniform(0, 360), rng.uniform(0.8, 1.4))

    # smoke columns over the ash plain (light, low-density)
    if STATE != "living":
        cols = [(-300, -700), (400, -1100), (1100, -500), (-100, -1600), (800, -1700), (1500, -1300), (200, -350),
                (-650, -1150)]
        for cx, cy in cols:
            if zone(cx, cy) != "ash":
                continue
            base = height(cx, cy)
            for i in range(4):
                W.put("smoke_puff", cx + i * 35 + rng.uniform(-15, 15), cy + i * 20, base + 15 + i * 70,
                      rng.uniform(0, 360), 45 + i * 30)

    # the Yamuna grove
    W.put("kadamba", gx - 60, gy + 10, height(gx - 60, gy + 10), 30, 1.6)
    W.put("grove_seats", gx - 60, gy - 14, height(gx - 60, gy - 14), 0)
    for i, (dx, dy, yaw) in enumerate([(60, 90, 0), (110, 30, -90), (100, -60, -90), (40, -120, 180), (-10, 120, 0)]):
        W.put("grove_mansion", gx + dx, gy + dy, height(gx + dx, gy + dy), yaw)
    for dx, dy in [(20, 20), (60, -20), (-20, -60)]:
        W.put("grove_pavilion", gx + dx, gy + dy, height(gx + dx, gy + dy), 15)
    for a in range(18):  # ring of tall trees around the clearing
        ang = 2 * math.pi * a / 18
        x, y = gx + 205 * math.cos(ang), gy + 205 * math.sin(ang)
        if x - rc(y) > 260:
            W.put(rng.choice(("kadamba", "banyan", "sal_0")), x, y, height(x, y), rng.uniform(0, 360), rng.uniform(1.0, 1.3))
    bx = rc(gy) + 228
    W.put("ghat_steps", bx, gy, 0.0, -90)
    W.put("chariot", bx + 40, gy - 50, height(bx + 40, gy - 50), 120)
    W.put("chariot", bx + 48, gy - 40, height(bx + 48, gy - 40), 128)
    return wl_mats


def special_materials():
    em = bpy.data.materials["MAT_Ember"]
    nt = em.node_tree
    nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (1.0, 0.33, 0.04, 1)
    e.inputs["Strength"].default_value = 7.0
    nt.links.new(e.outputs[0], o.inputs["Surface"])
    sm = bpy.data.materials["MAT_Smoke"]
    nt = sm.node_tree
    nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    v = nt.nodes.new("ShaderNodeVolumePrincipled")
    v.inputs["Color"].default_value = (0.62, 0.6, 0.58, 1)
    v.inputs["Density"].default_value = 0.0016
    try:
        v.inputs["Anisotropy"].default_value = 0.35
    except KeyError:
        pass
    nt.links.new(v.outputs[0], o.inputs["Volume"])


# ------------------------------------------------------------------ cameras / render
CAMS = {
    "LivingWide": dict(loc=(-1850, -420, 430), target=(300, 1500, -160), lens=24),
    "AshPlain": dict(loc=(250, -240, 30), target=(-750, -1500, -10), lens=26, agl=True),
}


def make_cam(name, loc, target, lens, agl=False):
    if agl:  # loc z is height above ground
        loc = (loc[0], loc[1], height(loc[0], loc[1]) + loc[2])
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_end = 20000
    co = bpy.data.objects.new(name, cd)
    co.location = loc
    co.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(co)
    return co


def render(path, cam, samples):
    sc = bpy.context.scene
    sc.camera = cam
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
    sc.view_settings.exposure = 0.0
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
    me.calc_loop_triangles()
    return len(me.loop_triangles)


def main():
    global STATE
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    out = HERE
    if argv and not argv[0].startswith("--"):
        out = argv.pop(0)
    no_render = "--no-render" in argv
    samples = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 16
    if "--state" in argv:
        STATE = argv[argv.index("--state") + 1]
    t0 = time.time()
    W = wl.World("khandava", seed=9)
    build(W)
    W.sky(52, 150, zenith=(0.25, 0.42, 0.72), horizon=(0.80, 0.84, 0.86), glow=(1.0, 0.86, 0.62),
          glow_power=16, glow_strength=0.6, sun_strength=3.6, sun_rgb=(1.0, 0.94, 0.84), ground=(0.74, 0.78, 0.80))
    cams = {n: make_cam(n, **c) for n, c in CAMS.items()}
    build_s = round(time.time() - t0, 1)
    os.makedirs(BLEND_DIR, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BLEND_DIR, "khandava.blend"), compress=True)
    renders = {}
    if not no_render:
        os.makedirs(os.path.join(out, "renders"), exist_ok=True)
        for n, cam in cams.items():
            if STATE == "living" and n == "AshPlain":
                continue
            p = os.path.join(out, "renders", f"L_Khandava_{n}.jpg")
            renders[n] = render(p, cam, samples)
            print("rendered", n, renders[n], "s", flush=True)
    counts = {}
    for row in W.layout:
        counts[row["piece"]] = counts.get(row["piece"], 0) + 1
    tris = {n: tri_count(me) for n, me in W.meshes.items()}
    idx = {
        "world": "L_Khandava", "slug": "khandava", "state": STATE, "seed": 9,
        "terrain_size_m": {"detailed_tile": [2 * HALF, 2 * HALF], "haze_ring": [14000, 14000]},
        "pieces": {n: {"tris": tris[n], "instances": counts.get(n, 0)} for n in W.meshes},
        "instance_count": len(W.layout),
        "unique_tris": sum(tris.values()),
        "instanced_tris": sum(tris[r["piece"]] for r in W.layout),
        "cameras": {n: {k: list(v) if isinstance(v, tuple) else v for k, v in c.items()} for n, c in CAMS.items()},
        "build_seconds": build_s, "render_seconds": renders,
        "render": {"engine": "CYCLES CPU 1 thread", "res": [960, 540], "samples": samples},
        "blend": os.path.join(BLEND_DIR, "khandava.blend"),
    }
    with open(os.path.join(out, "world_index.json"), "w") as f:
        json.dump(idx, f, indent=1)
    print("instances", idx["instance_count"], "unique tris", idx["unique_tris"], "instanced tris", idx["instanced_tris"],
          "build", build_s, flush=True)


if __name__ == "__main__":
    main()
