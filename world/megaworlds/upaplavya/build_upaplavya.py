"""Upaplavya and Vrikasthala: the Matsya town where the Pandavas gather their allies (S5E16, S7E23).

Usage: mw_bpy.sh build_upaplavya.py -- <out_dir> [--no-render] [--samples N]
  <out_dir> receives renders/*.jpg and world_index.json; the .blend goes to
  /mnt/project-files/megaworlds/upaplavya/upaplavya.blend

Layout (metres, Z up, Y north): town walls centred on the origin (400 x 320 m), gate on the east wall,
council hall + dawn courtyard in the town centre-west, road east through Vrikasthala (x ~ 900) to the
plain's edge, eight allied tent camps on the plain, rocky Aravalli ridges to the north and west.
"""
import json
import math
import os
import random
import sys
import time

import bpy  # noqa: I001 (bpy must load before bmesh)
import bmesh  # noqa: F401
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "cities")))
import worldlib as WL  # noqa: E402
from worldlib import Kit, World, tree  # noqa: E402

SLUG = "upaplavya"
BLEND_DIR = "/mnt/project-files/megaworlds/upaplavya"

# extra material slots (added at runtime to worldlib's tables; file not edited)
EXTRA = {
    "MAT_Plaster": ((0.86, 0.79, 0.66), 0.9, 0.0, 0.08, 0.15),
    "MAT_Brick": ((0.52, 0.25, 0.15), 0.9, 0.0, 0.15, 0.3),
    "MAT_Thatch": ((0.58, 0.45, 0.25), 0.95, 0.0, 0.2, 0.5),
    "MAT_Cloth": ((0.86, 0.82, 0.71), 0.85, 0.0, 0.06, 0.05),
    "MAT_Rock": ((0.50, 0.40, 0.33), 0.95, 0.0, 0.3, 0.6),
    "MAT_Road": ((0.62, 0.50, 0.36), 0.95, 0.0, 0.15, 0.2),
    "MAT_Ridge": ((0.55, 0.48, 0.45), 0.95, 0.0, 0.2, 0.2),
    "MAT_Fire": ((1.0, 0.45, 0.1), 0.5, 0.0, 0.0, 0.0),
}
for n, v in EXTRA.items():
    if n not in WL.SLOTS:
        WL.SLOTS.append(n)
    WL.LOOK[n] = v
I = {n: WL.SLOTS.index(n) for n in WL.SLOTS}
PLASTER, BRICK, THATCH, CLOTH, ROCK, ROAD, RIDGE, FIRE = (I[n] for n in EXTRA)
WOOD, GOLD, RED, SAFF, BLUE, MALA, FOL, BARK, GROUND, GRASS, WATER, BRONZE = (
    WL.WOOD, WL.GOLD, WL.RED, WL.SAFF, WL.BLUE, WL.MALA, WL.FOLIAGE, WL.BARK, WL.GROUND, WL.GRASS, WL.WATER, WL.BRONZE)

TERRAIN = 3200.0
TOWN_X, TOWN_Y = 200.0, 160.0
GATE = (TOWN_X, -50.0)
ROADPTS = [(TOWN_X + 10, -50), (500, -80), (800, -45), (1100, -90), (1350, -60), (1620, -75)]
VRIK = (905.0, -100.0)


# ---------------------------------------------------------------- terrain
def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def ground(x, y):
    n = 1.2 * math.sin(x * 0.004 + 1) * math.cos(y * 0.005) + 0.6 * math.sin(x * 0.011 + y * 0.007)
    rock = 0.55 + 0.45 * abs(math.sin(x * 0.009 + 2.0 * math.cos(y * 0.007)))
    north = smooth((y - 650) / 700) * (110 + 45 * math.sin(x * 0.0035 + 0.7)) * rock
    west = smooth((-x - 850) / 600) * (90 + 35 * math.cos(y * 0.004)) * rock
    knoll = 30 * smooth(1 - math.hypot(x + 700, y - 420) / 220)  # small rocky outlier hill
    z = n + max(north, west) + knoll
    r = max(abs(x) / (TOWN_X + 60), abs(y) / (TOWN_Y + 60))
    return z * smooth(r - 0.85) if r < 1.4 else z


def road_dist(x, y):
    best = 1e9
    for (ax, ay), (bx, by) in zip(ROADPTS, ROADPTS[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


def road_y(x):
    for (ax, ay), (bx, by) in zip(ROADPTS, ROADPTS[1:]):
        if ax <= x <= bx:
            return ay + (by - ay) * (x - ax) / (bx - ax)
    return ROADPTS[-1][1]


def kit_terrain():
    k = Kit()
    k.terrain(TERRAIN, 160, ground, GROUND)
    for f in k.bm.faces:
        c = f.calc_center_median()
        if c.z > 14:
            f.material_index = ROCK if (math.sin(c.x * 0.05) * math.cos(c.y * 0.06) > -0.3 or c.z > 50) else GRASS
    return k


def kit_far_ridges():
    k = Kit()
    seg, rings = 160, [(2350, 0.0), (2900, 0.6), (3700, 1.0), (4800, 1.25)]
    rows = []
    for ri, (r, hf) in enumerate(rings):
        row = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            north = 0.25 + 0.75 * max(0.0, math.sin(a) * 0.8 + 0.2 - 0.3 * math.cos(a))
            h = hf * north * (140 + 110 * abs(math.sin(a * 5 + ri)) + 60 * math.sin(a * 13 + 2 * ri))
            row.append(k.bm.verts.new((r * math.cos(a), r * math.sin(a), max(-5.0, h - 5))))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            k.bm.faces.new((a[i], a[j], b[j], b[i])).material_index = RIDGE
    k.open_surface = True
    return k


# ---------------------------------------------------------------- helpers
def gable(k, cx, cy, z, w, d, h, m):
    """Gable roof, ridge along X."""
    v = [k.bm.verts.new(p) for p in ((cx - w / 2, cy - d / 2, z), (cx + w / 2, cy - d / 2, z), (cx + w / 2, cy + d / 2, z),
                                       (cx - w / 2, cy + d / 2, z), (cx - w / 2, cy, z + h), (cx + w / 2, cy, z + h))]
    for f in ((v[0], v[1], v[5], v[4]), (v[2], v[3], v[4], v[5]), (v[0], v[4], v[3]), (v[1], v[2], v[5]), (v[3], v[2], v[1], v[0])):
        k.bm.faces.new(f).material_index = m


def pyramid(k, cx, cy, z, w, d, h, m):
    v = [k.bm.verts.new(p) for p in ((cx - w / 2, cy - d / 2, z), (cx + w / 2, cy - d / 2, z), (cx + w / 2, cy + d / 2, z),
                                       (cx - w / 2, cy + d / 2, z), (cx, cy, z + h))]
    for f in ((v[0], v[1], v[4]), (v[1], v[2], v[4]), (v[2], v[3], v[4]), (v[3], v[0], v[4]), (v[3], v[2], v[1], v[0])):
        k.bm.faces.new(f).material_index = m


def post(k, x, y, z0, z1, r=0.12, m=WOOD, seg=6):
    k.cyl((x, y, (z0 + z1) / 2), r, r * 0.9, z1 - z0, m, seg)


ROTX = Matrix.Rotation(math.pi / 2, 4, "X")


# ---------------------------------------------------------------- town kit
def kit_rampart(L=40.0):
    k = Kit()
    # earthen rampart, trapezoid section along X (outer face -Y)
    bw, tw, h = 16.0, 7.0, 5.0
    v = [k.bm.verts.new(p) for p in ((-L / 2, -bw / 2, -1), (L / 2, -bw / 2, -1), (L / 2, bw / 2, -1), (-L / 2, bw / 2, -1),
                                       (-L / 2, -tw / 2, h), (L / 2, -tw / 2, h), (L / 2, tw / 2, h), (-L / 2, tw / 2, h))]
    for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)):
        k.bm.faces.new([v[i] for i in f]).material_index = GROUND
    # brick parapet with merlons on the outer edge, timber walk
    k.box((0, -2.6, h + 1.2), (L, 1.2, 2.4), BRICK)
    for i in range(int(L / 2.5)):
        if i % 2 == 0:
            k.box((-L / 2 + (i + 0.5) * 2.5, -2.6, h + 2.9), (1.8, 1.2, 1.0), BRICK)
    k.box((0, 1.0, h + 0.1), (L, 4.0, 0.2), WOOD)
    return k


def kit_bastion():
    k = Kit()
    k.lathe([(9.5, -1), (8.0, 7.5), (8.4, 7.8), (8.4, 9.0)], (0, 0, 0), BRICK, 24)
    for i in range(0, 20, 2):
        a = 2 * math.pi * i / 20
        k.box((8.2 * math.cos(a), 8.2 * math.sin(a), 9.6), (1.6, 1.0, 1.2), BRICK, a + math.pi / 2)
    # small timber watch pavilion with thatch
    for sx in (-1, 1):
        for sy in (-1, 1):
            post(k, sx * 2.2, sy * 2.2, 9, 12.5, 0.15)
    pyramid(k, 0, 0, 12.5, 6.4, 6.4, 2.6, THATCH)
    return k


def kit_gate():
    """Gate complex in the east wall; local front -Y faces outwards (placed with yaw so -Y points east)."""
    k = Kit()
    for sx in (-1, 1):
        x = sx * 12
        k.box((x, 0, 5), (12, 18, 11), BRICK)
        k.box((x, 0, 10.8), (12.6, 18.6, 0.6), PLASTER)
        for px in (-4.5, 4.5):
            for py in (-6.5, 6.5):
                post(k, x + px, py, 11, 15.5, 0.25)
        k.box((x, 0, 15.6), (11, 15, 0.4), WOOD)
        gable(k, x, 0, 15.8, 13, 17, 4.0, THATCH)
    # timber gateway: heavy posts and lintels, double doors standing open
    for sx in (-1, 1):
        post(k, sx * 5.4, -7, 0, 10.5, 0.5, WOOD, 8)
        post(k, sx * 5.4, 7, 0, 10.5, 0.5, WOOD, 8)
    for z in (10.2, 11.4):
        k.box((0, -7, z), (13, 1.2, 0.7), WOOD)
        k.box((0, 7, z), (13, 1.2, 0.7), WOOD)
    k.box((0, 0, 12.2), (13, 16, 0.5), WOOD)
    gable(k, 0, 0, 12.4, 15, 17, 3.2, THATCH)
    for sx in (-1, 1):
        k.box((sx * 6.4, -9.5, 4.5), (0.4, 4.6, 9), WOOD, sx * 0.25)
        for j in range(4):
            k.box((sx * 6.6, -9.5, 1.5 + j * 2.2), (0.5, 4.8, 0.3), BRONZE, sx * 0.25)
    k.box((0, 0, 0.05), (10, 22, 0.1), ROAD)
    return k


def kit_house(variant, rng):
    k = Kit()
    w, d = [(9, 7), (12, 8), (8, 6), (14, 11)][variant]
    h = [3.4, 3.6, 3.0, 3.6][variant]
    k.box((0, 0, 0.3), (w + 0.6, d + 0.6, 0.6), BRICK)
    k.box((0, 0, 0.6 + h / 2), (w, d, h), PLASTER)
    k.box((0, -d / 2 - 0.05, 0.6 + 1.1), (1.2, 0.2, 2.2), WOOD)
    for sx in (-1, 1):
        k.box((sx * w * 0.32, -d / 2 - 0.05, 0.6 + h * 0.62), (0.9, 0.2, 0.8), WOOD)
    top = 0.6 + h
    if variant == 1:  # two storey, flat roof with parapet and a small thatched room
        k.box((0, 0, top + h / 2), (w, d, h), PLASTER)
        top += h
        k.box((0, 0, top + 0.4), (w + 0.2, d + 0.2, 0.8), PLASTER)
        k.box((w * 0.2, d * 0.15, top + 1.4), (3.5, 3.5, 2.6), PLASTER)
        pyramid(k, w * 0.2, d * 0.15, top + 2.7, 4.6, 4.6, 1.8, THATCH)
    elif variant == 3:  # courtyard house: wings around a yard
        k.box((0, 0, top + 0.2), (w - 5, d - 5, 0.4), GROUND)
        for sy in (-1, 1):
            gable(k, 0, sy * (d / 2 - 1.6), top, w + 1.0, 4.2, 1.8, THATCH)
        for sx in (-1, 1):
            k.box((sx * (w / 2 - 1.5), 0, top + 0.9), (3.6, d - 4.0, 1.8), THATCH)
    else:
        gable(k, 0, 0, top, w + 1.2, d + 1.4, 2.6 + 0.2 * variant, THATCH)
        k.box((0, -d / 2 - 1.4, 2.4), (w * 0.6, 2.4, 0.12), THATCH)  # veranda awning
        for sx in (-1, 1):
            post(k, sx * w * 0.28, -d / 2 - 2.4, 0.6, 2.4, 0.1)
    return k


def kit_council_hall():
    """Pillared sabha on a brick plinth; rear third is the women's side behind timber lattice screens."""
    k = Kit()
    W, D, P = 44.0, 32.0, 1.6
    k.box((0, 0, P / 2), (W, D, P), BRICK)
    k.box((0, 0, P + 0.05), (W - 0.4, D - 0.4, 0.1), PLASTER)
    for i in range(7):  # front steps
        k.box((0, -D / 2 - (7 - i - 0.5) * 0.45, (i + 0.5) * P / 7), (16, 0.45, P / 7), BRICK)
    H = 7.0
    xs = [-W / 2 + 2 + i * (W - 4) / 8 for i in range(9)]
    ys = [-D / 2 + 2 + j * (D - 4) / 5 for j in range(6)]
    for x in xs:
        for y in ys:
            k.box((x, y, P + 0.3), (1.0, 1.0, 0.6), PLASTER)
            k.cyl((x, y, P + 0.6 + H / 2), 0.32, 0.27, H, WOOD, 10)
            k.box((x, y, P + 0.6 + H + 0.25), (1.6, 0.6, 0.5), WOOD)  # bracket capital
            k.box((x, y, P + 0.6 + H - 0.4), (0.8, 0.8, 0.25), GOLD)
    top = P + 0.6 + H + 0.5
    for y in ys:
        k.box((0, y, top + 0.3), (W - 2, 0.6, 0.6), WOOD)
    for x in (xs[0], xs[-1]):
        k.box((x, 0, top + 0.3), (0.6, D - 2, 0.6), WOOD)
    k.box((0, 0, top + 0.75), (W + 2.0, D + 2.0, 0.4), WOOD)  # eave frame
    k.box((0, -D / 2 - 1.0, top + 0.4), (W + 2.0, 0.25, 0.7), RED)  # painted fascia
    gable(k, 0, 0, top + 0.95, W + 3.5, D + 4.0, 9.0, THATCH)
    k.box((0, 0, top + 10.0), (W + 3.6, 0.8, 0.6), WOOD)  # ridge beam
    for sx in (-1, 1):
        k.kalash(sx * (W / 2 + 1.4), 0, top + 10.2, 0.9, GOLD)
    # raised dais for the king and the council seats
    k.box((0, ys[2] + 1.5, P + 0.35), (12, 5, 0.5), PLASTER)
    for i in range(7):
        k.box((-9 + i * 3, ys[2] - 1.0, P + 0.75), (1.4, 1.2, 0.5), RED)
    k.box((0, ys[2] + 1.8, P + 1.1), (2.2, 1.6, 1.0), GOLD)
    # women's side: screen wall across the rear third and along its flanks
    ysc = ys[3] + 1.0

    def screen(ax, ay, bx, by):
        L = math.hypot(bx - ax, by - ay)
        rz = math.atan2(by - ay, bx - ax)
        cx, cy = (ax + bx) / 2, (ay + by) / 2
        hgt = H - 0.4
        z0 = P + 0.1
        k.box((cx, cy, z0 + 0.15), (L, 0.3, 0.3), WOOD, rz)
        k.box((cx, cy, z0 + hgt), (L, 0.3, 0.3), WOOD, rz)
        n = int(L / 0.7)
        u = Vector((math.cos(rz), math.sin(rz), 0))
        for i in range(n + 1):
            p = Vector((ax, ay, 0)) + u * (i * L / n)
            k.box((p.x, p.y, z0 + hgt / 2), (0.12, 0.16, hgt), WOOD, rz)
        for j in range(1, 10):
            k.box((cx, cy, z0 + j * hgt / 10), (L, 0.14, 0.1), WOOD, rz)
        for i in range(n):  # diagonal lattice hint: small inset panels
            p = Vector((ax, ay, 0)) + u * ((i + 0.5) * L / n)
            k.box((p.x, p.y, z0 + 1.3), (0.35, 0.1, 0.35), GOLD, rz + 0.785)

    screen(-W / 2 + 2, ysc, -3, ysc)
    screen(3, ysc, W / 2 - 2, ysc)
    screen(-W / 2 + 2, ysc, -W / 2 + 2, D / 2 - 2)
    screen(W / 2 - 2, ysc, W / 2 - 2, D / 2 - 2)
    k.box((0, D / 2 - 2, P + H / 2), (W - 4, 0.4, H), PLASTER)  # solid back wall
    for sx in (-1, 1):  # curtains at the screen doorway
        k.box((sx * 2.4, ysc, P + H * 0.45), (1.2, 0.08, H * 0.85), SAFF)
    return k


def kit_courtyard():
    k = Kit()
    k.box((0, 0, 0.06), (54, 40, 0.12), BRICK)
    k.box((0, 0, 0.1), (50, 36, 0.06), ROAD)
    for sx in (-1, 1):  # low brick walls on the flanks with lamp niches
        k.box((sx * 27, 0, 0.8), (0.8, 40, 1.6), PLASTER)
        for j in range(6):
            k.box((sx * 27, -15 + j * 6, 1.7), (1.0, 0.8, 0.3), BRICK)
    return k


def kit_fire_altar():
    k = Kit()
    for i, s in enumerate((4.6, 3.6, 2.6)):
        k.box((0, 0, 0.25 + i * 0.5), (s, s, 0.5), BRICK)
    k.box((0, 0, 1.52), (1.6, 1.6, 0.06), GROUND)
    rng = random.Random(4)
    for i in range(7):
        a = 2 * math.pi * i / 7
        r = 0.35 if i else 0.0
        h = rng.uniform(0.9, 1.6) if i else 2.0
        k.cyl((r * math.cos(a), r * math.sin(a), 1.55 + h / 2), rng.uniform(0.18, 0.3) if i else 0.42, 0.02, h, FIRE, 8)
    for i in range(6):  # firewood
        a = math.pi * i / 6
        k.limb((0.7 * math.cos(a), 0.7 * math.sin(a), 1.6), (-0.7 * math.cos(a), -0.7 * math.sin(a), 1.65), 0.07, 0.07, WOOD, 6)
    for sx in (-1, 1):  # ladle stands and kusha seats around the altar
        k.box((sx * 3.6, 0, 0.1), (1.2, 1.8, 0.2), THATCH)
        k.box((0, sx * 3.6, 0.1), (1.8, 1.2, 0.2), THATCH)
    return k


def kit_tulsi():
    k = Kit()
    k.box((0, 0, 0.6), (1.4, 1.4, 1.2), PLASTER)
    k.blob((0, 0, 1.7), 0.7, FOL, 1, 0.3, 0.9)
    return k


# ---------------------------------------------------------------- camp kit
def kit_ridge_tent(rng, big=False):
    k = Kit()
    w, d, h = (7.0, 4.6, 3.4) if big else (4.4, 3.2, 2.6)
    k.box((0, 0, 0.6), (w, d, 1.2), CLOTH)
    gable(k, 0, 0, 1.2, w + 0.3, d + 0.4, h - 1.2, CLOTH)
    post(k, -w / 2 - 0.1, 0, 0, h + 0.4, 0.07)
    post(k, w / 2 + 0.1, 0, 0, h + 0.4, 0.07)
    k.box((0, -d / 2 - 0.02, 0.9), (1.0, 0.05, 1.8), WOOD)  # door opening (dark)
    return k


def kit_bell_tent(r=2.6):
    k = Kit()
    k.cyl((0, 0, 0.8), r, r, 1.6, CLOTH, 14)
    k.cyl((0, 0, 1.6 + 1.3), r * 1.12, 0.12, 2.6, CLOTH, 14)
    post(k, 0, 0, 3.8, 5.0, 0.05)
    k.box((0, -r - 0.02, 0.8), (0.9, 0.06, 1.6), WOOD)
    return k


def kit_command_tent(trim):
    k = Kit()
    W, D = 14.0, 10.0
    k.box((0, 0, 1.5), (W, D, 3.0), CLOTH)
    k.box((0, 0, 2.9), (W + 0.2, D + 0.2, 0.3), trim)
    gable(k, 0, 0, 3.0, W + 0.8, D + 1.0, 3.2, CLOTH)
    k.box((0, -D / 2 - 2.0, 2.8), (W * 0.6, 4.0, 0.1), trim)  # front awning
    for sx in (-1, 1):
        post(k, sx * W * 0.3, -D / 2 - 4.0, 0, 2.8, 0.1)
    post(k, 0, 0, 6.0, 11.0, 0.08)
    k.box((0.9, 0, 10.3), (1.8, 0.05, 1.2), trim)
    return k


def kit_banner(m):
    k = Kit()
    post(k, 0, 0, 0, 12, 0.12)
    k.box((1.4, 0, 10.8), (2.8, 0.05, 1.8), m)
    k.box((0, 0, 12.1), (0.35, 0.35, 0.35), GOLD)
    return k


def kit_chariot():
    k = Kit()
    for sx in (-1, 1):
        k.cyl((sx * 1.05, 0, 0.75), 0.75, 0.75, 0.12, WOOD, 14, Matrix.Rotation(math.pi / 2, 4, "Y"))
        k.cyl((sx * 1.12, 0, 0.75), 0.18, 0.18, 0.3, BRONZE, 8, Matrix.Rotation(math.pi / 2, 4, "Y"))
    k.box((0, 0, 0.75), (2.4, 0.15, 0.15), WOOD)  # axle
    k.box((0, 0.1, 1.05), (1.7, 1.4, 0.12), WOOD)  # floor
    k.box((0, -0.55, 1.5), (1.7, 0.08, 0.8), WOOD)
    for sx in (-1, 1):
        k.box((sx * 0.85, 0.1, 1.45), (0.08, 1.3, 0.7), WOOD)
    k.limb((0, -0.6, 1.0), (0, -4.6, 1.15), 0.08, 0.06, WOOD, 6)  # pole
    k.box((0, -4.5, 1.2), (2.0, 0.12, 0.12), WOOD)  # yoke
    post(k, 0.6, 0.7, 1.1, 5.2, 0.04)  # banner staff
    k.box((0.95, 0.7, 4.8), (0.7, 0.03, 0.5), SAFF)
    return k


def kit_stockade(L=20.0):
    k = Kit()
    n = int(L / 0.5)
    for i in range(n):
        x = -L / 2 + (i + 0.5) * L / n
        h = 3.2 + 0.25 * math.sin(i * 2.3)
        k.cyl((x, 0, h / 2 - 0.3), 0.16, 0.12, h, WOOD, 5)
    for z in (0.9, 2.3):
        k.box((0, 0.2, z), (L, 0.12, 0.18), WOOD)
    return k


def kit_campfire():
    k = Kit()
    for i in range(8):
        a = 2 * math.pi * i / 8
        k.box((0.9 * math.cos(a), 0.9 * math.sin(a), 0.15), (0.45, 0.35, 0.3), ROCK, a)
    for i in range(4):
        a = math.pi * i / 4
        k.limb((0.6 * math.cos(a), 0.6 * math.sin(a), 0.1), (-0.6 * math.cos(a), -0.6 * math.sin(a), 0.25), 0.06, 0.06, WOOD, 5)
    k.cyl((0, 0, 0.5), 0.3, 0.02, 0.8, FIRE, 6)
    return k


def kit_rack():
    """Weapon/fodder rack: timber frame with bundled spears and hay."""
    k = Kit()
    for sx in (-1, 1):
        post(k, sx * 2.0, 0, 0, 2.2, 0.08)
    k.box((0, 0, 2.1), (4.4, 0.12, 0.12), WOOD)
    for i in range(10):
        k.limb((-1.8 + i * 0.4, 0.3, 0), (-1.8 + i * 0.4, -0.1, 3.4), 0.025, 0.02, WOOD, 4)
    k.blob((3.4, 0.5, 0.6), 0.9, THATCH, 1, 0.2, 0.7)
    return k


# ---------------------------------------------------------------- Vrikasthala pavilion
def kit_pavilion():
    """Duryodhana's gem-studded silk pavilion: gilded timber posts, silk canopy, seats, garlands. Front -Y."""
    k = Kit()
    W, D, H = 16.0, 11.0, 5.2
    k.box((0, 0, 0.35), (W + 2, D + 2, 0.7), PLASTER)
    k.box((0, 0, 0.72), (W + 1, D + 1, 0.06), RED)  # carpet
    for i in range(5):
        k.box((0, -D / 2 - 1 - (5 - i - 0.5) * 0.4, (i + 0.5) * 0.14), (6, 0.4, 0.14), PLASTER)
    rng = random.Random(9)
    gems = (MALA, BLUE, RED, GOLD)
    xs = [-W / 2 + i * W / 4 for i in range(5)]
    ys = [-D / 2, 0.0, D / 2]
    for x in xs:
        for y in ys:
            if y == 0.0 and x not in (xs[0], xs[-1]):
                continue
            k.cyl((x, y, 0.7 + H / 2), 0.18, 0.15, H, GOLD, 10)
            for zb in (1.4, 3.0, 4.6):
                k.cyl((x, y, 0.7 + zb), 0.24, 0.24, 0.18, gems[rng.randrange(4)], 10)
    top = 0.7 + H
    for y in ys:
        k.box((0, y, top + 0.15), (W + 0.4, 0.3, 0.3), GOLD)
    for x in (xs[0], xs[-1]):
        k.box((x, 0, top + 0.15), (0.3, D + 0.4, 0.3), GOLD)
    # tented silk canopy: two pitched panels in saffron and crimson stripes
    for i in range(8):
        x0 = -W / 2 - 0.6 + i * (W + 1.2) / 8
        gable(k, x0 + (W + 1.2) / 16, 0, top + 0.3, (W + 1.2) / 8, D + 1.2, 2.4, SAFF if i % 2 else RED)
    pyramid(k, 0, 0, top + 2.6, 2.4, 2.4, 1.6, GOLD)
    k.kalash(0, 0, top + 4.1, 0.6, GOLD)
    # scalloped valance with gem studs
    per = 2 * (W + D)
    n = int(per / 0.9)
    for i in range(n):
        s = i * per / n
        if s < W:
            p, rz = (-W / 2 + s, -D / 2 - 0.6), 0
        elif s < W + D:
            p, rz = (W / 2 + 0.6, -D / 2 + s - W), math.pi / 2
        elif s < 2 * W + D:
            p, rz = (W / 2 - (s - W - D), D / 2 + 0.6), 0
        else:
            p, rz = (-W / 2 - 0.6, D / 2 - (s - 2 * W - D)), math.pi / 2
        k.box((p[0], p[1], top - 0.15), (0.8, 0.06, 0.9), BLUE if i % 2 else SAFF, rz)
        k.blob((p[0], p[1], top - 0.7), 0.13, gems[i % 4], 1, 0.0)
    # garlands sagging between front posts
    for a, b in zip(xs, xs[1:]):
        for j in range(9):
            t = (j + 0.5) / 9
            x = a + (b - a) * t
            z = top - 1.1 - 0.9 * math.sin(math.pi * t)
            k.blob((x, -D / 2 - 0.1, z), 0.16, SAFF if j % 2 else GOLD, 1, 0.1)
    # silk side curtains tied back
    for x in xs:
        for y in (-D / 2, D / 2):
            k.box((x + 0.5, y, 0.7 + H * 0.55), (0.6, 0.1, H * 0.85), BLUE if y < 0 else MALA)
    # seats with cushions, low tables with vessels
    for i in range(5):
        x = -6 + i * 3
        k.box((x, 2.0, 1.1), (1.8, 1.4, 0.7), GOLD)
        k.box((x, 2.0, 1.55), (1.6, 1.2, 0.25), RED)
        k.box((x, 2.6, 2.1), (1.6, 0.25, 1.0), GOLD)
        k.box((x, 0.2, 1.0), (0.9, 0.9, 0.5), WOOD)
        k.kalash(x, 0.2, 1.25, 0.25, BRONZE)
    k.box((0, 4.3, 1.6), (3.0, 1.8, 1.8), GOLD)  # principal seat
    k.box((0, 4.3, 2.6), (2.6, 1.4, 0.3), RED)
    return k


# ---------------------------------------------------------------- nature
def kit_tree(seed, h, banyan=False, spread=1.0):
    k = Kit()
    tree(k, 0, 0, 0, h, random.Random(seed), spread, FOL, banyan)
    return k


def kit_scrub(seed):
    k = Kit()
    rng = random.Random(seed)
    for _ in range(4):
        k.blob((rng.uniform(-1, 1), rng.uniform(-1, 1), 0.5), rng.uniform(0.6, 1.1), FOL, 1, 0.3, 0.6, rng)
    return k


def kit_rock(seed):
    k = Kit()
    rng = random.Random(seed)
    k.blob((0, 0, 0.6), 2.2, ROCK, 1, 0.35, 0.6, rng)
    k.blob((1.6, 0.8, 0.3), 1.3, ROCK, 1, 0.35, 0.6, rng)
    return k


def kit_road():
    k = Kit()
    pts = []
    for (ax, ay), (bx, by) in zip(ROADPTS, ROADPTS[1:]):
        n = max(2, int(math.hypot(bx - ax, by - ay) / 10))
        for i in range(n):
            t = i / n
            pts.append(Vector((ax + (bx - ax) * t, ay + (by - ay) * t, 0)))
    pts.append(Vector((*ROADPTS[-1], 0)))
    prev = None
    for i, p in enumerate(pts):
        q = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        nrm = Vector((-q.y, q.x, 0)).normalized() * 4.5
        a, b = p + nrm, p - nrm
        va = k.bm.verts.new((a.x, a.y, ground(a.x, a.y) + 0.25))
        vb = k.bm.verts.new((b.x, b.y, ground(b.x, b.y) + 0.25))
        if prev:
            k.bm.faces.new((prev[1], vb, va, prev[0])).material_index = ROAD
        prev = (va, vb)
    k.open_surface = True
    return k


def kit_moat():
    k = Kit()
    for (cx, cy, sx, sy) in ((0, -TOWN_Y - 22, 2 * TOWN_X + 56, 12), (0, TOWN_Y + 22, 2 * TOWN_X + 56, 12),
                             (-TOWN_X - 22, 0, 12, 2 * TOWN_Y + 32), (TOWN_X + 22, 75, 12, TOWN_Y + 50),
                             (TOWN_X + 22, -125, 12, TOWN_Y - 98)):
        k.plane((cx, cy, 0.12), sx, sy, WATER)
        k.box((cx, cy, 0.04), (sx + 3, sy + 3, 0.08), GROUND)
    k.box((TOWN_X + 22, -50, 0.9), (16, 12, 0.6), WOOD)  # timber bridge over the moat
    return k


# ---------------------------------------------------------------- layout
def build(W):
    rng = W.rng
    P = W.piece
    P("terrain", kit_terrain())
    P("far_ridges", kit_far_ridges())
    P("road", kit_road())
    P("moat", kit_moat())
    W.put("terrain")
    W.put("far_ridges")
    W.put("road")
    W.put("moat")

    # walls
    P("rampart", kit_rampart(40.0))
    P("bastion", kit_bastion())
    P("gate", kit_gate())
    for side, (ax, ay, bx, by, yaw) in {"S": (-TOWN_X, -TOWN_Y, TOWN_X, -TOWN_Y, 0), "N": (TOWN_X, TOWN_Y, -TOWN_X, TOWN_Y, 180),
                                         "W": (-TOWN_X, TOWN_Y, -TOWN_X, -TOWN_Y, -90), "E": (TOWN_X, -TOWN_Y, TOWN_X, TOWN_Y, 90)}.items():
        L = math.hypot(bx - ax, by - ay)
        n = int(round(L / 40))
        for i in range(n):
            t = (i + 0.5) / n
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            if side == "E" and abs(y - GATE[1]) < 25:
                continue
            W.put("rampart", x, y, 0, yaw, 1.0)
        for i in range(0, n + 1, 2):
            t = i / n
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            if side == "E" and abs(y - GATE[1]) < 30:
                continue
            W.put("bastion", x, y, 0, 0)
    W.put("gate", TOWN_X, GATE[1], 0, 90)  # local -Y faces east

    # centre: council hall, dawn courtyard, fire altar
    P("council_hall", kit_council_hall())
    P("courtyard", kit_courtyard())
    P("fire_altar", kit_fire_altar())
    P("tulsi", kit_tulsi())
    HALL = (-40.0, 30.0)
    W.put("council_hall", *HALL, 0, 0)
    W.put("courtyard", HALL[0], -14.0, 0, 0)
    W.put("fire_altar", HALL[0], -16.0, 0.1, 0)
    for sx in (-1, 1):
        W.put("tulsi", HALL[0] + sx * 18, -28.0, 0.1, 0)

    # trees and houses inside the walls
    for i in range(4):
        P(f"tree_{i}", kit_tree(30 + i, [16, 12, 19, 14][i], banyan=(i == 2), spread=1.0 + 0.15 * i))
    for i in range(4):
        P(f"house_{i}", kit_house(i, rng))
    for i in range(3):
        P(f"scrub_{i}", kit_scrub(60 + i))
    houses = 0
    y = -TOWN_Y + 22
    while y < TOWN_Y - 16:
        x = -TOWN_X + 22
        while x < TOWN_X - 20:
            free_hall = abs(x - HALL[0]) < 45 and -48 < y < 58
            street = abs(y - GATE[1]) < 9 or abs(x - 60) < 6 or abs(y - 90) < 5
            if not free_hall and not street:
                if rng.random() < 0.1:
                    W.put(f"tree_{rng.randrange(4)}", x, y, 0, rng.uniform(0, 360), rng.uniform(0.6, 0.9))
                else:
                    v = rng.choices(range(4), (4, 2, 3, 1))[0]
                    W.put(f"house_{v}", x + rng.uniform(-1, 1), y + rng.uniform(-1, 1), 0,
                          rng.choice((0, 0, 180, 90, -90)) + rng.uniform(-3, 3))
                    houses += 1
            x += 17 + rng.uniform(0, 3)
        y += 15 + rng.uniform(0, 2)

    # allied camps on the plain
    P("tent_ridge", kit_ridge_tent(rng))
    P("tent_ridge_big", kit_ridge_tent(rng, True))
    P("tent_bell", kit_bell_tent())
    P("tent_bell_small", kit_bell_tent(1.9))
    trims = [SAFF, RED, BLUE, MALA, GOLD]
    for i, m in enumerate(trims):
        P(f"command_tent_{i}", kit_command_tent(m))
        P(f"banner_{i}", kit_banner(m))
    P("chariot", kit_chariot())
    P("stockade", kit_stockade())
    P("campfire", kit_campfire())
    P("rack", kit_rack())
    camps = []
    cand = [(-560, -380), (-120, -560), (380, -520), (640, 280), (330, 560), (-280, 520), (-640, 120), (720, -330)]
    for ci, (cx, cy) in enumerate(cand):
        R = rng.uniform(120, 165)
        camps.append((cx, cy, R))
    counts = {"tents": 0, "chariots": 0}
    for ci, (cx, cy, R) in enumerate(camps):
        yaw = rng.uniform(-25, 25)
        ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        to_town = math.atan2(-cy, -cx)
        W.put(f"command_tent_{ci % 5}", cx, cy, ground(cx, cy), math.degrees(to_town) + 90)
        for j in range(6):
            a = to_town + (j - 2.5) * 0.35
            bx, by = cx + 16 * math.cos(a), cy + 16 * math.sin(a)
            W.put(f"banner_{(ci + j) % 5}", bx, by, ground(bx, by), math.degrees(a))
        gx = -R
        while gx <= R:
            gy = -R
            while gy <= R:
                r = math.hypot(gx, gy)
                if r < R and r > 24:
                    x, y = cx + gx * ca - gy * sa, cy + gx * sa + gy * ca
                    if road_dist(x, y) > 35 and math.hypot(x - VRIK[0], y - VRIK[1]) > 160 and ground(x, y) < 8:
                        z = ground(x, y)
                        ang = math.atan2(gy, gx)
                        if math.cos(ang - math.radians(200)) > 0.82 and r > 50:  # chariot park sector
                            for dx in (-2.5, 2.5):
                                W.put("chariot", x + dx * ca, y + dx * sa, z, yaw + rng.uniform(-4, 4))
                                counts["chariots"] += 1
                        else:
                            u = rng.random()
                            if u < 0.04:
                                W.put("campfire", x, y, z, 0)
                            elif u < 0.07:
                                W.put("rack", x, y, z, yaw)
                            else:
                                name = rng.choices(["tent_ridge", "tent_ridge_big", "tent_bell", "tent_bell_small"], (5, 1, 3, 2))[0]
                                W.put(name, x + rng.uniform(-0.8, 0.8), y + rng.uniform(-0.8, 0.8), z - 0.1, yaw + rng.choice((0, 180)))
                                counts["tents"] += 1
                gy += 10.5
            gx += 9.5
        # stockade ring with a gap toward the town
        n = int(2 * math.pi * (R + 12) / 20)
        for j in range(n):
            a = 2 * math.pi * (j + 0.5) / n
            if math.cos(a - to_town) > 0.93:
                continue
            x, y = cx + (R + 12) * math.cos(a), cy + (R + 12) * math.sin(a)
            if road_dist(x, y) < 25:
                continue
            W.put("stockade", x, y, ground(x, y), math.degrees(a) + 90)

    # Vrikasthala: pavilion beside the road and a small tent camp
    P("vrik_pavilion", kit_pavilion())
    vx, vy = VRIK
    W.put("vrik_pavilion", vx, vy, ground(vx, vy), 180)
    for j in range(4):
        bx, by = vx - 14 + j * 9.3, vy + 14
        W.put(f"banner_{j}", bx, by, ground(bx, by), 0)
    vt = 0
    for j in range(80):
        a = rng.uniform(math.pi * 1.05, math.pi * 1.95)
        r = rng.uniform(40, 110)
        x, y = vx + r * math.cos(a), vy + r * math.sin(a)
        if road_dist(x, y) < 20:
            continue
        W.put(rng.choice(["tent_bell_small", "tent_ridge", "tent_bell"]), x, y, ground(x, y) - 0.1, rng.uniform(0, 360))
        vt += 1
        if vt >= 34:
            break
    for j in range(5):
        x, y = vx - 40 + j * 20, vy - 30
        W.put("campfire", x, y, ground(x, y), 0)
    for (x, y, s) in ((vx - 30, vy + 8, 1.0), (vx + 28, vy + 5, 0.9), (vx + 5, vy - 22, 1.1)):
        W.put("tree_2", x, y, ground(x, y), rng.uniform(0, 360), s)

    # nature on the plain and the ridges
    for i in range(3):
        P(f"rock_{i}", kit_rock(80 + i))
    nat = {"trees": 0, "scrub": 0, "rocks": 0}
    half = TERRAIN / 2 - 20

    def free(x, y, pad=15):
        if abs(x) < TOWN_X + 45 and abs(y) < TOWN_Y + 45:
            return False
        if road_dist(x, y) < 12:
            return False
        if math.hypot(x - vx, y - vy) < 40:
            return False
        return all(math.hypot(x - cx, y - cy) > R + pad for cx, cy, R in camps)

    tries = 0
    while nat["trees"] < 1100 and tries < 20000:
        tries += 1
        x, y = rng.uniform(-half, half), rng.uniform(-half, half)
        z = ground(x, y)
        dens = 0.35 + 0.65 * smooth(z / 20) - 0.5 * smooth((z - 70) / 30)
        if rng.random() > dens or not free(x, y):
            continue
        W.put(f"tree_{rng.choices(range(4), (4, 3, 1, 3))[0]}", x, y, z - 0.3, rng.uniform(0, 360), rng.uniform(0.7, 1.2))
        nat["trees"] += 1
    tries = 0
    while nat["scrub"] < 900 and tries < 20000:
        tries += 1
        x, y = rng.uniform(-half, half), rng.uniform(-half, half)
        if not free(x, y, 5):
            continue
        W.put(f"scrub_{rng.randrange(3)}", x, y, ground(x, y) - 0.2, rng.uniform(0, 360), rng.uniform(0.8, 1.8))
        nat["scrub"] += 1
    tries = 0
    while nat["rocks"] < 500 and tries < 20000:
        tries += 1
        x, y = rng.uniform(-half, half), rng.uniform(-half, half)
        z = ground(x, y)
        if z < 10 or not free(x, y):
            continue
        W.put(f"rock_{rng.randrange(3)}", x, y, z - 0.5, rng.uniform(0, 360), rng.uniform(1.0, 3.5))
        nat["rocks"] += 1
    return {"houses": houses, **counts, "vrik_tents": vt, **nat, "camps": len(camps)}


# ---------------------------------------------------------------- look + render
def look(W):
    WL.materials(haze_rgb=(0.93, 0.80, 0.70), haze_dist=3800.0, haze_max=0.7, haze_strength=0.75)
    fm = bpy.data.materials["MAT_Fire"]
    nt = fm.node_tree
    nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (1.0, 0.42, 0.08, 1)
    e.inputs["Strength"].default_value = 14.0
    nt.links.new(e.outputs[0], o.inputs["Surface"])
    W.sky(8.0, 98.0, zenith=(0.30, 0.42, 0.68), horizon=(0.98, 0.82, 0.68), glow=(1.0, 0.72, 0.42), glow_power=10.0,
          glow_strength=1.3, disc=True, disc_strength=20.0, ground=(0.45, 0.38, 0.30), sun_strength=3.6,
          sun_rgb=(1.0, 0.80, 0.58), curve=0.5)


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
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Base Contrast"
    except TypeError:
        sc.view_settings.view_transform = "Standard"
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


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    out = os.path.abspath(argv[0]) if argv and not argv[0].startswith("--") else HERE
    no_render = "--no-render" in argv
    samples = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 16
    t0 = time.time()
    W = World(SLUG, seed=23)
    look(W)
    stats = build(W)
    build_s = round(time.time() - t0, 1)
    cams = {
        "establishing": ((950.0, -1250.0, 330.0), (-80.0, 120.0, 0.0), 30),
        "hero": ((-12.0, -52.0, 5.0), (-44.0, 22.0, 6.5), 26),
    }
    renders = []
    if not no_render:
        os.makedirs(os.path.join(out, "renders"), exist_ok=True)
        for view, (loc, tgt, lens) in cams.items():
            W.camera(loc, tgt, lens)
            fn = f"Upaplavya_{view}.jpg"
            sec = render(os.path.join(out, "renders", fn), samples)
            renders.append({"view": view, "file": "renders/" + fn, "seconds": sec})
            print("rendered", view, sec, "s")
    else:
        for view, (loc, tgt, lens) in cams.items():
            W.camera(loc, tgt, lens)
    os.makedirs(BLEND_DIR, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BLEND_DIR, f"{SLUG}.blend"), compress=True)

    def tris(me):
        me.calc_loop_triangles()
        return len(me.loop_triangles)

    tri = {n: tris(me) for n, me in W.meshes.items()}
    uses = {}
    for r in W.layout:
        uses[r["piece"]] = uses.get(r["piece"], 0) + 1
    idx = {
        "world": "Upaplavya and Vrikasthala", "slug": SLUG, "episodes": ["s5e16_the_embassy", "s7e23_the_night_raid"],
        "terrain_size_m": TERRAIN, "far_ridges_radius_m": 4800,
        "pieces": {n: {"tris": tri[n], "instances": uses.get(n, 0)} for n in W.meshes},
        "piece_count": len(W.meshes), "instance_count": len(W.layout),
        "unique_tris": sum(tri.values()), "instanced_tris": sum(tri[r["piece"]] for r in W.layout),
        "counts": stats, "cameras": {k: {"loc": v[0], "target": v[1], "lens": v[2]} for k, v in cams.items()},
        "build_seconds": build_s, "renders": renders, "render_seconds": round(sum(r["seconds"] for r in renders), 1),
        "blend": os.path.join(BLEND_DIR, f"{SLUG}.blend"),
    }
    if no_render and os.path.exists(os.path.join(out, "world_index.json")):
        idx["renders"] = json.load(open(os.path.join(out, "world_index.json"))).get("renders", [])
    with open(os.path.join(out, "world_index.json"), "w") as f:
        json.dump(idx, f, indent=1)
    print("STATS", json.dumps({k: idx[k] for k in ("instance_count", "unique_tris", "instanced_tris", "build_seconds")}), stats)


main()
