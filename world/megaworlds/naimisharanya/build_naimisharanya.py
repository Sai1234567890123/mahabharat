#!/usr/bin/env python3
"""Naimisha forest: the twelve-year sacrifice (Shaunaka's sattra by the Gomati).

Usage: mw_bpy.sh build_naimisharanya.py -- <out_dir> [--no-render] [--samples N]
  (or: python build_naimisharanya.py <out_dir> [--no-render] [--samples N] with bpy as a module)

Kilometre-scale world: a 4 km displaced terrain with the meandering Gomati on the east, the sacrificial
enclosure (sattra) at the origin with brick fire altars in their shapes (round garhapatya, square ahavaniya,
half-moon dakshina, five-layer falcon altar), sadas / havirdhana / pracinavamsa sheds with empty seats,
rows of leaf huts of the assembly, cattle pastures, kusha grass fields, earth-bank bathing places and a
dense sacred forest of clumped sal / banyan / kadamba / mango all round. Every piece is one shared mesh
placed as linked duplicates. Writes world_index.json + renders/*.jpg in <out_dir>; .blend to
/mnt/project-files/megaworlds/naimisharanya/.
"""
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "cities")))
import bpy  # noqa: E402,F401  (bpy must load before bmesh)
import worldlib as WL  # noqa: E402
from worldlib import (Kit, World, tree, MARBLE, SAND, SAFF, RED, WOOD, WATER, FOLIAGE, BARK, MOSS,  # noqa: E402
                      GROUND, GRASS)
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

# Slot re-tints for this world only (in-process): Sandstone reads as straw thatch, Red as fired brick,
# Marble as cream cattle / lime. Foliage a little deeper for the sacred forest.
WL.LOOK["MAT_Sandstone"] = ((0.47, 0.35, 0.19), 0.9, 0.0, 0.2, 0.3)
WL.LOOK["MAT_Red"] = ((0.50, 0.21, 0.11), 0.9, 0.0, 0.18, 0.3)
WL.LOOK["MAT_Marble"] = ((0.82, 0.78, 0.70), 0.7, 0.0, 0.08, 0.05)
WL.LOOK["MAT_Ground"] = ((0.40, 0.30, 0.20), 0.95, 0.0, 0.22, 0.3)
WL.LOOK["MAT_Water"] = ((0.18, 0.36, 0.38), 0.06, 0.0, 0.0, 0.0)

SLUG = "naimisharanya"
BLEND_DIR = "/mnt/project-files/megaworlds/naimisharanya"
SIZE = 4000.0
RES = 260
WATER_Z = -1.0


# ------------------------------------------------------------------ terrain
def river_x(y):
    return 430.0 + 160.0 * math.sin(y / 520.0) + 55.0 * math.sin(y / 170.0 + 1.0)


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def base_z(x, y):
    z = 1.6 * math.sin(x * 0.0031 + 0.4) * math.cos(y * 0.0027) + 0.7 * math.sin(x * 0.011 + y * 0.008)
    z += 0.25 * math.sin(x * 0.043) * math.cos(y * 0.051)
    r = math.hypot(x, y)
    z *= smooth((r - 140.0) / 220.0)  # sacrificial ground levelled
    return z + 0.6


def ground_z(x, y):
    z = base_z(x, y)
    d = abs(x - river_x(y))
    t = smooth((d - 28.0) / 48.0)
    return -3.4 * (1 - t) + z * t


def in_river(x, y, pad=0.0):
    return abs(x - river_x(y)) < 60.0 + pad


def kit_terrain(k):
    k.terrain(SIZE, RES, ground_z, GROUND)
    for f in k.bm.faces:
        c = f.calc_center_median()
        r = math.hypot(c.x, c.y)
        d = abs(c.x - river_x(c.y))
        if d < 75:
            f.material_index = GROUND if d > 40 else MOSS
        elif zone(c.x, c.y) == "forest":
            f.material_index = MOSS
        elif zone(c.x, c.y) in ("pasture", "kusha"):
            f.material_index = GRASS
        elif r < 260 or zone(c.x, c.y) == "huts":
            f.material_index = GROUND
        else:
            f.material_index = GRASS


def zone(x, y):
    """Land use: sattra core, hut rows, pasture (W/SW), kusha fields (S), forest beyond."""
    r = math.hypot(x, y)
    wob = 90.0 * math.sin(math.atan2(y, x) * 5.0) + 50.0 * math.sin(math.atan2(y, x) * 11.0 + 1.0)
    if x > river_x(y) + 60:
        return "forest" if x > river_x(y) + 140 else "bank"
    if r < 170:
        return "sattra"
    if r > 880 + wob:
        return "forest"
    if r < 560 + 0.5 * wob:
        return "huts"
    if x < -150 and y < 300:
        return "pasture"
    if y < -150:
        return "kusha"
    return "grove"


def kit_water(k):
    bm = k.bm
    n = 120
    rows = []
    for j in range(n + 1):
        y = -SIZE / 2 + SIZE * j / n
        xc = river_x(y)
        rows.append([bm.verts.new((xc + o, y, WATER_Z)) for o in (-62.0, 0.0, 62.0)])
    for a, b in zip(rows, rows[1:]):
        for i in range(2):
            bm.faces.new((a[i], a[i + 1], b[i + 1], b[i])).material_index = WATER
    k.open_surface = True


# ------------------------------------------------------------------ helpers
def prism(k, a, b, c, dv, m):
    bm = k.bm
    d = Vector(dv)
    v0 = [bm.verts.new(Vector(p)) for p in (a, b, c)]
    v1 = [bm.verts.new(Vector(p) + d) for p in (a, b, c)]
    for f in ([*v0], [*reversed(v1)], *[[v0[i], v1[i], v1[(i + 1) % 3], v0[(i + 1) % 3]] for i in range(3)]):
        bm.faces.new(f).material_index = m


def gable_roof(k, cx, cy, z, w, d, h, m=SAND, over=0.5):
    """Thatched gable, ridge along X, overhanging eaves."""
    w2, d2 = w / 2 + over, d / 2 + over
    prism(k, (cx - w2, cy - d2, z - 0.25), (cx - w2, cy + d2, z - 0.25), (cx - w2, cy, z + h), (2 * w2, 0, 0), m)


def post(k, x, y, z0, z1, r=0.12, m=WOOD, seg=6):
    k.cyl((x, y, (z0 + z1) / 2), r, r * 0.85, z1 - z0, m, seg)


def shed(k, cx, cy, w, d, h, roof_h, nx, ny, m_roof=SAND):
    """Open timber pavilion: grid of posts and a thatched gable."""
    for i in range(nx):
        for j in range(ny):
            if 0 < i < nx - 1 and 0 < j < ny - 1:
                continue
            post(k, cx - w / 2 + w * i / (nx - 1), cy - d / 2 + d * j / (ny - 1), 0, h, 0.16)
    k.box((cx, cy - d / 2, h), (w + 0.4, 0.25, 0.3), WOOD)
    k.box((cx, cy + d / 2, h), (w + 0.4, 0.25, 0.3), WOOD)
    gable_roof(k, cx, cy, h + 0.15, w, d, roof_h, m_roof, 0.9)


# ------------------------------------------------------------------ kit pieces
def kit_falcon_altar(k):
    """Syenaciti: five courses of fired brick in a falcon outline, head +Y (yawed to face east)."""
    def mask(x, y):
        ax = abs(x)
        if ax < 2.2 and -5.0 < y < 4.2:
            return True
        if ax * ax + (y - 5.0) ** 2 < 1.5 ** 2:
            return True
        if 2.2 <= ax < 10.0 and -1.6 - 0.18 * (ax - 2.2) < y < 2.6 - 0.10 * (ax - 2.2):
            return True
        if -9.0 < y <= -5.0 and ax < 2.2 + 0.45 * (-5.0 - y):
            return True
        return False
    b, hgt = 0.62, 0.22
    for layer in range(5):
        off = 0.31 if layer % 2 else 0.0
        z = 0.15 + layer * hgt
        n = int(11.0 / b)
        for i in range(-n, n + 1):
            for j in range(-16, 11):
                x, y = i * b + off, j * b + off
                if mask(x, y):
                    k.box((x, y, z), (b - 0.04, b - 0.04, hgt - 0.02), RED)
    k.box((0, 0, 0.05), (21.5, 16.0, 0.1), GROUND)  # earth bed
    # kusha strewn at the edge and the fire on the head
    k.cyl((0, 5.0, 0.15 + 5 * hgt + 0.1), 0.9, 0.7, 0.2, GROUND, 12)


def kit_garhapatya(k):
    for layer in range(5):
        r = 2.0 - layer * 0.06
        k.cyl((0, 0, 0.12 + layer * 0.22), r, r, 0.2, RED, 20)
    k.cyl((0, 0, 1.25), 0.6, 0.45, 0.1, GROUND, 12)


def kit_ahavaniya(k):
    for layer in range(5):
        s = 3.5 - layer * 0.1
        k.box((0, 0, 0.12 + layer * 0.22), (s, s, 0.2), RED)
    k.cyl((0, 0, 1.25), 0.6, 0.45, 0.1, GROUND, 12)


def kit_dakshina(k):
    """Half-moon hearth: a semicircle of brick."""
    bm = k.bm
    for layer in range(3):
        z0, z1 = layer * 0.22, layer * 0.22 + 0.2
        pts = [(2.0 * math.cos(math.pi * i / 12), 2.0 * math.sin(math.pi * i / 12)) for i in range(13)]
        lo = [bm.verts.new((x, y, z0)) for x, y in pts]
        hi = [bm.verts.new((x, y, z1)) for x, y in pts]
        bm.faces.new(list(reversed(lo))).material_index = RED
        bm.faces.new(hi).material_index = RED
        for i in range(12):
            bm.faces.new((lo[i], lo[i + 1], hi[i + 1], hi[i])).material_index = RED
        bm.faces.new((lo[12], lo[0], hi[0], hi[12])).material_index = RED


def kit_mahavedi(k):
    """Trapezoid great altar ground (west 30, east 24, length 36 prakrama ~ 1 m each), kusha-strewn."""
    bm = k.bm
    pts = [(-18, -15), (18, -12), (18, 12), (-18, 15)]
    lo = [bm.verts.new((x, y, 0.0)) for x, y in pts]
    hi = [bm.verts.new((x, y, 0.35)) for x, y in pts]
    bm.faces.new(list(reversed(lo))).material_index = MOSS
    bm.faces.new(hi).material_index = MOSS
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((lo[i], lo[j], hi[j], hi[i])).material_index = GROUND
    # low earth rim
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        c = ((x0 + x1) / 2, (y0 + y1) / 2, 0.5)
        L = math.hypot(x1 - x0, y1 - y0)
        k.box(c, (L, 0.5, 0.3), GROUND, math.atan2(y1 - y0, x1 - x0))


def kit_dhishnya(k):
    k.cyl((0, 0, 0.2), 0.9, 0.75, 0.4, GROUND, 10)


def kit_sadas(k):
    """Sadas: assembly hall of the priests, 27 x 18 m, rows of empty low seats and kusha mats."""
    shed(k, 0, 0, 27, 18, 3.4, 4.2, 7, 5)
    for row in range(4):
        for i in range(12):
            x = -12 + i * 2.2
            for sy in (-1, 1):
                y = sy * (7.5 - row * 1.6)
                k.box((x, y, 0.18), (1.4, 0.9, 0.36), WOOD)
                k.box((x, y, 0.38), (1.2, 0.8, 0.04), MOSS)


def kit_havirdhana(k):
    """Shed over the two soma carts."""
    shed(k, 0, 0, 12, 10, 3.0, 3.2, 4, 3)
    for sx in (-2.2, 2.2):
        k.box((sx, 0, 1.1), (2.2, 4.0, 0.4), WOOD)
        for sy in (-1.4, 1.4):
            k.cyl((sx - 1.25, sy, 0.75), 0.75, 0.75, 0.15, WOOD, 16,
                  __import__("mathutils").Matrix.Rotation(math.pi / 2, 4, "Y"))
            k.cyl((sx + 1.25, sy, 0.75), 0.75, 0.75, 0.15, WOOD, 16,
                  __import__("mathutils").Matrix.Rotation(math.pi / 2, 4, "Y"))
        k.box((sx, -3.5, 0.9), (0.15, 3.0, 0.15), WOOD)


def kit_pracinavamsa(k):
    """Old hall over the three household fires (open sides so the hearths read)."""
    shed(k, 0, 0, 22, 14, 3.2, 3.6, 6, 4)


def kit_yupa(k):
    k.cyl((0, 0, 4.0), 0.22, 0.17, 8.0, WOOD, 8)
    k.cyl((0, 0, 6.8), 0.32, 0.32, 0.3, WOOD, 8)  # the ring (chashala)
    k.cyl((0, 0, 8.2), 0.12, 0.02, 0.5, WOOD, 8)
    k.box((0, 0, 7.6), (0.5, 0.05, 0.35), SAFF)


def kit_palisade(k):
    """10 m panel of timber posts with rails."""
    for i in range(14):
        x = -5 + i * 10 / 13
        post(k, x, 0, -0.3, 2.2 + 0.15 * (i % 2), 0.09, WOOD, 5)
    for z in (0.7, 1.7):
        k.box((0, 0, z), (10.2, 0.08, 0.1), WOOD)


def kit_gate(k):
    for sx in (-2.4, 2.4):
        post(k, sx, 0, 0, 4.8, 0.22, WOOD, 8)
    k.box((0, 0, 4.7), (6.4, 0.4, 0.35), WOOD)
    k.box((0, 0, 5.1), (5.6, 0.35, 0.25), WOOD)
    gable_roof(k, 0, 0, 5.3, 6.0, 1.6, 1.3, SAND, 0.4)


def kit_rishi_hall(k):
    """Large open assembly pavilion for the gathered rishis (empty seats)."""
    shed(k, 0, 0, 30, 14, 3.2, 3.8, 8, 4)
    for row in range(3):
        for i in range(13):
            k.box((-12 + i * 2.0, -4 + row * 1.6, 0.15), (1.3, 0.9, 0.3), WOOD)
            k.box((-12 + i * 2.0, -4 + row * 1.6, 0.32), (1.1, 0.8, 0.04), MOSS)


def kit_parnashala(k, w=4.6, d=3.4, h=1.7):
    """Leaf hut: pole frame, woven leaf walls, thatched gable, door to -Y."""
    for x in (-w / 2, w / 2):
        for y in (-d / 2, d / 2):
            post(k, x, y, 0, h, 0.08, WOOD, 5)
    k.box((0, d / 2, h / 2), (w, 0.12, h), MOSS)
    k.box((-w / 2, 0, h / 2), (0.12, d, h), MOSS)
    k.box((w / 2, 0, h / 2), (0.12, d, h), MOSS)
    k.box((-w * 0.3, -d / 2, h / 2), (w * 0.4, 0.12, h), MOSS)
    k.box((w * 0.3, -d / 2, h / 2), (w * 0.4, 0.12, h), MOSS)
    prism(k, (-w / 2 - 0.1, -d / 2, h), (-w / 2 - 0.1, d / 2, h), (-w / 2 - 0.1, 0, h + 1.0), (0.2, 0, 0), MOSS)
    prism(k, (w / 2 - 0.1, -d / 2, h), (w / 2 - 0.1, d / 2, h), (w / 2 - 0.1, 0, h + 1.0), (0.2, 0, 0), MOSS)
    gable_roof(k, 0, 0, h + 0.1, w, d, 1.35, SAND, 0.45)
    k.box((0, -d / 2 - 0.6, 0.05), (w * 0.8, 1.2, 0.1), GROUND)  # beaten earth yard


def kit_round_hut(k):
    k.cyl((0, 0, 0.8), 1.9, 1.9, 1.6, MOSS, 12)
    k.lathe([(2.4, 0), (1.6, 0.9), (0.6, 1.9), (0.05, 2.5)], (0, 0, 1.55), SAND, 12)


def kit_cow(k, m=MARBLE):
    k.box((0, 0, 1.05), (0.62, 1.7, 0.7), m)
    k.box((0, -0.55, 1.45), (0.4, 0.35, 0.25), m)  # hump
    for sx in (-0.2, 0.2):
        for sy in (-0.65, 0.65):
            k.cyl((sx, sy, 0.38), 0.08, 0.06, 0.76, m, 6)
    k.box((0, -1.05, 1.3), (0.32, 0.5, 0.36), m, 0)
    k.box((0, -1.3, 1.2), (0.26, 0.2, 0.26), m)
    for sx in (-1, 1):
        k.limb((sx * 0.12, -1.0, 1.5), (sx * 0.32, -1.0, 1.85), 0.04, 0.015, WOOD, 5)
    k.limb((0, 0.85, 1.25), (0, 1.0, 0.55), 0.04, 0.03, m, 5)


def kit_kusha_patch(k, rng):
    """30 x 20 m kusha grass patch: tufts of tall thin blades (one mesh, instanced)."""
    for _ in range(170):
        cx, cy = rng.uniform(-15, 15), rng.uniform(-10, 10)
        for _b in range(5):
            a = rng.uniform(0, 2 * math.pi)
            L = rng.uniform(0.7, 1.3)
            tip = (cx + math.cos(a) * 0.35, cy + math.sin(a) * 0.35, L)
            k.limb((cx, cy, 0), tip, 0.05, 0.005, GRASS if rng.random() < 0.6 else SAND, 3)


def kit_tree_clump(k, rng, kinds, n, radius, hmin, hmax):
    """Several trees of mixed kinds in one mesh: a stand of forest."""
    for _ in range(n):
        a, r = rng.uniform(0, 2 * math.pi), radius * math.sqrt(rng.random())
        x, y = math.cos(a) * r, math.sin(a) * r
        kind = rng.choice(kinds)
        h = rng.uniform(hmin, hmax)
        if kind == "sal":
            tree(k, x, y, 0, h * 1.15, rng, spread=0.55, m=FOLIAGE)
        elif kind == "banyan":
            tree(k, x, y, 0, h * 0.85, rng, spread=1.35, m=FOLIAGE, banyan=True)
        elif kind == "kadamba":
            tree(k, x, y, 0, h * 0.9, rng, spread=0.85, m=GRASS)
        else:
            tree(k, x, y, 0, h * 0.75, rng, spread=1.05, m=FOLIAGE)
    k.blob((0, 0, 0.5), radius * 0.6, MOSS, 1, 0.3, 0.12, rng)  # undergrowth


def kit_bush(k, rng):
    for _ in range(4):
        k.blob((rng.uniform(-1.5, 1.5), rng.uniform(-1.5, 1.5), 0.9), rng.uniform(0.8, 1.4), MOSS, 1, 0.3, 0.7, rng)


def kit_ghat(k):
    """Earth-bank bathing place: five beaten-earth terraces stepping down to the water, timber edge."""
    for i in range(6):
        k.box((0, 0 - i * 2.0, 0.9 - i * 0.75), (40.0, 2.4, 1.6), GROUND)
        k.box((0, -1.15 - i * 2.0, 1.72 - i * 0.75), (40.0, 0.14, 0.12), WOOD)
    for x in (-14, 0, 14):
        post(k, x, -12.5, -3.0, 0.6, 0.12, WOOD, 6)
        k.box((x, -11.0, 0.35), (3.0, 4.0, 0.12), WOOD)


def kit_fire_glow(k):
    """Small flame cones for the altars (emissive slot Saffron)."""
    for i in range(5):
        a = i * 2 * math.pi / 5
        k.cyl((0.2 * math.cos(a), 0.2 * math.sin(a), 0.45), 0.22, 0.01, 0.9, SAFF, 6)


def kit_ridge_ring(k, rng):
    """Low far forest horizon: a ring of dark mounds well beyond the terrain edge (painted-haze layer)."""
    for i in range(160):
        a = 2 * math.pi * i / 160 + rng.uniform(-0.01, 0.01)
        R = rng.uniform(3000, 3600)
        k.blob((math.cos(a) * R, math.sin(a) * R, -10), rng.uniform(160, 260), FOLIAGE, 1, 0.2, rng.uniform(0.18, 0.3), rng)


# ------------------------------------------------------------------ build
def build(W):
    rng = W.rng
    t0 = time.time()
    kits = {}

    def mk(name, fn, *a):
        k = Kit()
        fn(k, *a)
        W.piece(name, k)
        kits[name] = 1

    mk("terrain", kit_terrain)
    mk("water", kit_water)
    mk("ridge_ring", kit_ridge_ring, rng)
    mk("falcon_altar", kit_falcon_altar)
    mk("garhapatya", kit_garhapatya)
    mk("ahavaniya", kit_ahavaniya)
    mk("dakshina", kit_dakshina)
    mk("mahavedi", kit_mahavedi)
    mk("dhishnya", kit_dhishnya)
    mk("sadas", kit_sadas)
    mk("havirdhana", kit_havirdhana)
    mk("pracinavamsa", kit_pracinavamsa)
    mk("yupa", kit_yupa)
    mk("palisade", kit_palisade)
    mk("gate", kit_gate)
    mk("rishi_hall", kit_rishi_hall)
    mk("parnashala", kit_parnashala)
    mk("parnashala_l", kit_parnashala, 6.0, 4.0, 1.9)
    mk("round_hut", kit_round_hut)
    mk("cow_white", kit_cow, MARBLE)
    mk("cow_brown", kit_cow, WOOD)
    mk("kusha_patch", kit_kusha_patch, rng)
    mk("ghat", kit_ghat)
    mk("fire", kit_fire_glow)
    for i in range(3):
        mk(f"bush_{i}", kit_bush, rng)
    mk("clump_sal", kit_tree_clump, rng, ["sal"], 9, 22, 22, 30)
    mk("clump_mixed", kit_tree_clump, rng, ["sal", "kadamba", "mango"], 8, 22, 18, 26)
    mk("clump_banyan", kit_tree_clump, rng, ["banyan", "mango", "kadamba"], 5, 20, 16, 22)
    mk("tree_banyan", kit_tree_clump, rng, ["banyan"], 1, 0.1, 22, 24)
    mk("tree_kadamba", kit_tree_clump, rng, ["kadamba"], 1, 0.1, 16, 20)

    W.put("terrain")
    W.put("water")
    W.put("ridge_ring")

    # --- sacrificial enclosure: ritual axis west -> east along +X
    W.put("pracinavamsa", -52, 0, 0.6)
    W.put("garhapatya", -60, 0, 0.6)
    W.put("ahavaniya", -44, 0, 0.6)
    W.put("dakshina", -54, -5.5, 0.6, 180)
    for x in (-60, -44):
        W.put("fire", x, 0, 1.9 if x == -60 else 1.9)
    W.put("mahavedi", -8, 0, 0.6)
    W.put("sadas", -14, 0, 0.95)
    for i in range(6):
        W.put("dhishnya", -24 + i * 4.0, 0, 0.95)
    W.put("havirdhana", 5, 0, 0.95)
    W.put("falcon_altar", 28, 0, 0.6, -90)
    W.put("fire", 33.0, 0, 0.6 + 1.4)
    W.put("yupa", 41, 0, 0.6)
    for i in range(10):
        W.put("yupa", 45, -18 + i * 4.0, 0.6, rng.uniform(0, 360), 0.9)
    # palisade rectangle 160 x 100 with gates on four sides
    hx, hy = 80, 50
    for i in range(16):
        x = -hx + 5 + i * 10
        if abs(x) > 6:
            W.put("palisade", x, -hy, 0.6)
            W.put("palisade", x, hy, 0.6)
    for j in range(10):
        y = -hy + 5 + j * 10
        if abs(y) > 6:
            W.put("palisade", -hx, y, 0.6, 90)
            W.put("palisade", hx, y, 0.6, 90)
    for _ in range(14):
        x, y = rng.uniform(-75, 75), rng.choice([-1, 1]) * rng.uniform(22, 45)
        W.put("kusha_patch", x, y, 0.55, rng.choice([0, 180]), 0.45)
    W.put("gate", 0, -hy, 0.6)
    W.put("gate", 0, hy, 0.6)
    W.put("gate", -hx, 0, 0.6, 90)
    W.put("gate", hx, 0, 0.6, 90)
    # rishi halls in a ring outside the palisade
    for i in range(10):
        a = 2 * math.pi * i / 10 + 0.3
        x, y = math.cos(a) * 128, math.sin(a) * 105
        W.put("rishi_hall", x, y, ground_z(x, y), math.degrees(a) + 90)
    # a few great trees shading the enclosure
    for x, y in ((-115, 70), (110, -78), (-120, -85), (100, 90)):
        W.put("tree_banyan", x, y, ground_z(x, y), rng.uniform(0, 360))

    # --- assembly: rows of leaf huts on streets around the enclosure
    huts = 0
    for ring in range(9):
        R = 190 + ring * 40
        n = int(2 * math.pi * R / 14)
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (ring % 2)) / n
            x, y = math.cos(a) * R * 1.05, math.sin(a) * R * 0.92
            if zone(x, y) != "huts" or in_river(x, y, 40):
                continue
            if (i % 9) == 0:  # lanes
                continue
            p = rng.random()
            piece = "round_hut" if p < 0.15 else ("parnashala_l" if p < 0.3 else "parnashala")
            yaw = math.degrees(a) + 90 + rng.uniform(-6, 6)  # door (-Y) faces the sacrifice
            W.put(piece, x, y, ground_z(x, y), yaw, rng.uniform(0.9, 1.1))
            huts += 1
            if rng.random() < 0.2:
                bx, by = x + rng.uniform(-6, 6), y + rng.uniform(-6, 6)
                W.put(f"bush_{rng.randrange(3)}", bx, by, ground_z(bx, by), rng.uniform(0, 360))
    # kadamba and banyan shade trees along the hut rings
    for _ in range(160):
        a, R = rng.uniform(0, 2 * math.pi), rng.uniform(180, 560)
        x, y = math.cos(a) * R, math.sin(a) * R
        if zone(x, y) == "huts" and not in_river(x, y, 30):
            W.put(rng.choice(["tree_kadamba", "tree_banyan", "tree_kadamba"]), x, y, ground_z(x, y) - 0.2,
                  rng.uniform(0, 360), rng.uniform(0.8, 1.1))

    # --- fields: cattle pastures and kusha
    cows = 0
    for _ in range(110):  # herds
        hx0, hy0 = rng.uniform(-1300, -150), rng.uniform(-1100, 300)
        if zone(hx0, hy0) != "pasture":
            continue
        for _c in range(rng.randint(4, 12)):
            x, y = hx0 + rng.gauss(0, 14), hy0 + rng.gauss(0, 14)
            W.put("cow_white" if rng.random() < 0.7 else "cow_brown", x, y, ground_z(x, y), rng.uniform(0, 360), rng.uniform(0.9, 1.1))
            cows += 1
    kusha = 0
    for gx in range(-40, 40):
        for gy in range(-40, 0):
            x, y = gx * 32.0 + rng.uniform(-4, 4), gy * 22.0 + rng.uniform(-3, 3)
            if zone(x, y) == "kusha" and rng.random() < 0.55 and not in_river(x, y, 20):
                W.put("kusha_patch", x, y, ground_z(x, y) - 0.05, rng.choice([0, 180]))
                kusha += 1

    # --- river: bathing places on the west bank near the assembly
    ghats = 0
    for y in range(-520, 560, 90):
        xr = river_x(y)
        W.put("ghat", xr - 46, y, -0.3, -90)
        ghats += 1

    # --- sacred forest: clumps everywhere zone == forest, groves sparser elsewhere
    clumps = 0
    step = 46.0
    n = int(SIZE / step)
    for i in range(n):
        for j in range(n):
            x = -SIZE / 2 + (i + 0.5) * step + rng.uniform(-14, 14)
            y = -SIZE / 2 + (j + 0.5) * step + rng.uniform(-14, 14)
            if in_river(x, y, 10):
                continue
            z_ = zone(x, y)
            if z_ == "forest":
                keep = 0.92
            elif z_ in ("grove", "bank"):
                keep = 0.3
            elif z_ in ("pasture", "kusha"):
                keep = 0.05
            else:
                keep = 0.0
            if rng.random() < keep:
                piece = rng.choices(["clump_sal", "clump_mixed", "clump_banyan"], [0.5, 0.35, 0.15])[0]
                W.put(piece, x, y, ground_z(x, y) - 0.3, rng.uniform(0, 360), rng.uniform(0.85, 1.2))
                clumps += 1
    stats = {"huts": huts, "cows": cows, "kusha_patches": kusha, "ghats": ghats, "forest_clumps": clumps,
             "build_s": round(time.time() - t0, 1)}
    print("STATS", stats, "objects", len(W.layout))
    return stats


# ------------------------------------------------------------------ look + render
def look(W):
    W.mats = WL.materials(haze_rgb=(0.84, 0.80, 0.74), haze_dist=3200.0, haze_max=0.72, haze_strength=0.75)
    # fire: emissive saffron
    m = bpy.data.materials["MAT_Saffron"]
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (1.0, 0.45, 0.08, 1)
    e.inputs["Strength"].default_value = 12.0
    nt.links.new(e.outputs[0], o.inputs["Surface"])
    W.sky(16.0, 115.0, disc=True, disc_strength=18.0, zenith=(0.36, 0.50, 0.74), horizon=(0.95, 0.87, 0.76),
          glow=(1.0, 0.80, 0.55), glow_power=10.0, glow_strength=1.0, ground=(0.80, 0.76, 0.70),
          sun_strength=4.2, sun_rgb=(1.0, 0.88, 0.70), curve=0.5)


def render(W, path, samples):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 1
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.max_bounces = 4
    try:
        sc.cycles.use_denoising = True
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        sc.cycles.use_denoising = False
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    sc.render.resolution_percentage = 100
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        sc.view_settings.view_transform = "Standard"
    sc.view_settings.exposure = W.exposure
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


CAMS = {
    "establishing": ((-640.0, -780.0, 230.0), (70.0, 60.0, 0.0), 28),
    "hero": ((60.0, -34.0, 6.5), (14.0, 4.0, 1.5), 24),
}


def tri_count(me):
    return sum(len(p.vertices) - 2 for p in me.polygons)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    out = argv[0] if argv and not argv[0].startswith("--") else HERE
    no_render = "--no-render" in argv
    samples = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 16
    T0 = time.time()
    W = World("Naimisharanya", seed=1212)
    W.exposure = -0.25
    stats = build(W)
    look(W)
    os.makedirs(BLEND_DIR, exist_ok=True)
    cams, renders = {}, []
    for name, (loc, tgt, lens) in CAMS.items():
        cams[name] = W.camera(loc, tgt, lens)
        cams[name].name = f"CAM_{name}"
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BLEND_DIR, f"{SLUG}.blend"), compress=True)
    build_s = round(time.time() - T0, 1)
    if not no_render:
        os.makedirs(os.path.join(out, "renders"), exist_ok=True)
        for name, cam in cams.items():
            bpy.context.scene.camera = cam
            fn = f"Naimisharanya_{name}.jpg"
            sec = render(W, os.path.join(out, "renders", fn), samples)
            renders.append({"view": name, "file": "renders/" + fn, "seconds": sec, "samples": samples})
            print("rendered", name, sec)
    uniq = {n: tri_count(me) for n, me in W.meshes.items()}
    inst = sum(uniq[r["piece"]] for r in W.layout)
    pieces = {}
    for r in W.layout:
        pieces[r["piece"]] = pieces.get(r["piece"], 0) + 1
    idx = {
        "world": SLUG, "name": "Naimisha forest: the twelve-year sacrifice",
        "pieces": [{"name": n, "tris": uniq[n], "instances": pieces.get(n, 0)} for n in W.meshes],
        "instance_count": len(W.layout), "unique_triangles": sum(uniq.values()), "instanced_triangles": inst,
        "terrain_size_m": SIZE, "terrain_res": RES, "stats": stats,
        "cameras": {n: {"loc": list(l), "target": list(t), "lens": le} for n, (l, t, le) in CAMS.items()},
        "renders": renders, "build_seconds": build_s,
        "render_seconds": round(sum(r["seconds"] for r in renders), 1),
        "blend": os.path.join(BLEND_DIR, f"{SLUG}.blend"), "seed": 1212,
    }
    if no_render and os.path.exists(os.path.join(out, "world_index.json")):
        old = json.load(open(os.path.join(out, "world_index.json")))
        idx["renders"], idx["render_seconds"] = old.get("renders", []), old.get("render_seconds", 0)
    json.dump(idx, open(os.path.join(out, "world_index.json"), "w"), indent=1)
    print("INDEX", idx["instance_count"], idx["unique_triangles"], idx["instanced_triangles"], "build_s", build_s)


if __name__ == "__main__":
    main()
