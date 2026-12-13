"""L_Arena: the Hastinapura tournament ground (NB3 World 6, ARN; S1E05 "The Tournament").

Usage: mw_bpy.sh build_arena.py -- <out_dir> [--no-render] [--samples N]

Drona's measured ground outside Hastinapura (Ganguli, Adi Parva CXXXVI): a level oval field of raked earth with a
chariot track, archery targets and a mace-fight ring; a ring of tiered timber-and-lime stands with thousands of
bench instances; the gilded royal pavilion with lapis and pearl strings; the screened queens' hall; citizens'
platforms and tents all around; the competitors' timber gate; the walled city to the north and the Ganga to the east.
Layout origin = centre of the field. Metres, Z up, Y north, kit fronts face -Y.
"""
import json
import math
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "cities")))
import bpy  # noqa: E402
import bmesh  # noqa: E402,F401
from mathutils import Vector  # noqa: E402

import worldlib as wl  # noqa: E402  (read-only import; extra slots are added in memory only)

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OUT = argv[0] if argv and not argv[0].startswith("--") else HERE
NO_RENDER = "--no-render" in argv
SAMPLES = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 16
BLEND = "/mnt/project-files/megaworlds/arena/arena.blend"

# ---------------------------------------------------------------- extra material slots (in memory)
EXTRA = {
    "MAT_ArenaEarth": ((0.56, 0.34, 0.14), 0.95, 0.0, 0.12, 0.3),
    "MAT_Lime": ((0.86, 0.80, 0.66), 0.85, 0.0, 0.06, 0.08),
    "MAT_Brick": ((0.42, 0.20, 0.10), 0.9, 0.0, 0.18, 0.25),
    "MAT_Cloth": ((0.88, 0.85, 0.78), 0.8, 0.0, 0.05, 0.05),
    "MAT_Straw": ((0.66, 0.50, 0.22), 0.9, 0.0, 0.2, 0.3),
    "MAT_Field": ((0.30, 0.32, 0.10), 0.9, 0.0, 0.3, 0.3),
}
for _n, _v in EXTRA.items():
    wl.LOOK[_n] = _v
    if _n not in wl.SLOTS:
        wl.SLOTS.append(_n)
S = {n: i for i, n in enumerate(wl.SLOTS)}
EARTH, LIME, BRICK, CLOTH, STRAW, FIELD = (S[n] for n in EXTRA)
from worldlib import (BARK, BLUE, FOLIAGE, GOLD, GRASS, GROUND, MARBLE, MOSS, RED, SAFF, WATER, WOOD, Kit, World)  # noqa: E402

A_IN, B_IN = 162.0, 108.0          # inner (front) line of the stands, ellipse semi-axes (3:2 measured oval)
ARENA_FLAT = (420.0, 340.0)       # flattened pad semi-axes
CITY_Y = 640.0                    # city south wall
TER = 3200.0


def river_x(y):
    return 1250.0 + 140.0 * math.sin(y / 520.0) + 60.0 * math.sin(y / 190.0 + 1.0)


def gz(x, y):
    z = 0.9 * math.sin(x * 0.0041) * math.cos(y * 0.0033) + 0.4 * math.sin(x * 0.011 + y * 0.007)
    e = (x / ARENA_FLAT[0]) ** 2 + (y / ARENA_FLAT[1]) ** 2
    if e < 1.6:
        t = min(1.0, max(0.0, (1.6 - e) / 0.6))
        z *= 1 - t
    # city mound
    if y > CITY_Y - 120:
        t = min(1.0, (y - CITY_Y + 120) / 120.0)
        inside = min(1.0, max(0.0, (950 - abs(x + 100)) / 80.0))
        z += 4.0 * t * inside
    # Ganga channel and sandy banks
    d = abs(x - river_x(y))
    if d < 260:
        t = max(0.0, 1 - d / 260.0)
        z -= 5.5 * t * t
    return z


def ell(t, a=A_IN, b=B_IN):
    return a * math.cos(t), b * math.sin(t)


def yaw_facing(dx, dy):
    """Yaw (deg) that turns the kit front (-Y) toward direction (dx, dy)."""
    return math.degrees(math.atan2(dx, -dy))


# ---------------------------------------------------------------- kit pieces
def k_terrain():
    k = Kit()
    k.terrain(TER, 200, gz, GROUND)
    rng = random.Random(3)
    for f in k.bm.faces:
        c = f.calc_center_median()
        d = abs(c.x - river_x(c.y))
        e = (c.x / ARENA_FLAT[0]) ** 2 + (c.y / ARENA_FLAT[1]) ** 2
        if d < 150:
            f.material_index = EARTH if d > 95 else GROUND
        elif e < 1.0:
            f.material_index = GRASS if e > 0.55 else GROUND
        elif c.y > CITY_Y - 40 and abs(c.x + 100) < 900:
            f.material_index = GROUND
        else:
            cell = (int((c.x + 5000) // 90) * 7919 + int((c.y + 5000) // 70) * 104729) % 9
            f.material_index = (FIELD, GRASS, MOSS, GRASS, FIELD, GROUND, GRASS, MOSS, FIELD)[cell]
    return k


def k_field():
    """Raked arena floor, chariot track, mace ring."""
    k = Kit()
    n = 96
    c0 = k.bm.verts.new((0, 0, 0.06))
    ring = [k.bm.verts.new((*ell(2 * math.pi * i / n, A_IN - 1, B_IN - 1), 0.06)) for i in range(n)]
    for i in range(n):
        k.bm.faces.new((c0, ring[i], ring[(i + 1) % n])).material_index = EARTH
    # chariot track band (darker earth)
    r1 = [k.bm.verts.new((*ell(2 * math.pi * i / n, A_IN - 26, B_IN - 26), 0.1)) for i in range(n)]
    r2 = [k.bm.verts.new((*ell(2 * math.pi * i / n, A_IN - 8, B_IN - 8), 0.1)) for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        k.bm.faces.new((r1[i], r1[j], r2[j], r2[i])).material_index = GROUND
    # mace-fight ground: sanded disc with a low earthen bund
    k.lathe([(0.01, 0.0), (13.0, 0.0), (13.0, 0.14)], (0, 0, 0.05), STRAW, 48)
    k.lathe([(13.2, 0.0), (14.0, 0.55), (14.8, 0.6), (15.6, 0.0)], (0, 0, 0.05), GROUND, 48)
    k.open_surface = True
    return k


def k_bay(canopy):
    """One 13 m bay of tiered timber stands, lime-plastered risers, cloth canopy. Front faces -Y (to the field)."""
    k = Kit()
    W, run, rise, N = 13.0, 1.4, 0.9, 8
    k.box((0, -0.4, 0.6), (W, 0.6, 1.2), LIME)                      # front parapet
    for i in range(N):
        y0 = i * run
        h = 1.2 + (i + 1) * rise
        k.box((0, y0 + run / 2, h / 2), (W, run, h), LIME)            # riser mass
        k.box((0, y0 + run / 2, h + 0.04), (W + 0.1, run, 0.08), WOOD)  # tread board
    D = N * run
    top = 1.2 + N * rise
    for sx in (-6.3, -2.1, 2.1, 6.3):
        k.box((sx, D - 0.2, (top + 6.5) / 2), (0.35, 0.35, top + 6.5), WOOD)   # back posts
        k.box((sx, 0.2, top / 2 + 5.0), (0.25, 0.25, top - 2.0), WOOD)          # front canopy posts
    k.box((0, D - 0.1, top + 0.6), (W, 0.25, 1.2), WOOD)                         # back rail
    # sloping cloth canopy
    v = k.bm.verts
    a = v.new((-W / 2, -0.6, top + 5.4))
    b = v.new((W / 2, -0.6, top + 5.4))
    c = v.new((W / 2, D + 0.2, top + 7.2))
    d = v.new((-W / 2, D + 0.2, top + 7.2))
    k.bm.faces.new((a, b, c, d)).material_index = canopy
    for i in range(6):  # scalloped valance
        x = -W / 2 + (i + 0.5) * W / 6
        k.box((x, -0.6, top + 4.95), (W / 6 - 0.15, 0.05, 0.9), canopy)
    return k


def k_bench(cushion):
    k = Kit()
    k.box((0, 0, 0.22), (2.8, 0.5, 0.08), WOOD)
    for sx in (-1.2, 1.2):
        k.box((sx, 0, 0.1), (0.1, 0.4, 0.2), WOOD)
    k.box((0, 0.02, 0.3), (2.6, 0.44, 0.1), cushion)
    return k


def k_royal():
    """The king's pavilion: gilded columns, gold canopy, lapis frieze, pearl strings. Front -Y."""
    k = Kit()
    W, D, H = 40.0, 22.0, 4.0
    k.box((0, 0, H / 2), (W, D, H), LIME)
    k.box((0, 0, H + 0.1), (W + 0.6, D + 0.6, 0.2), GOLD)
    k.stairs(0, -D / 2, 0, 12, 12, rise=H / 12, run=0.45, m=LIME, sy=-1)
    # three tiers of royal seats at the back
    for i in range(3):
        k.box((0, 3 + i * 2.2, H + 0.6 + i * 0.7), (W - 8, 2.2, 1.2 + i * 1.4), LIME)
    k.box((0, -2, H + 0.6), (3.0, 2.4, 1.0), GOLD)  # throne dais
    k.box((0, -1.2, H + 1.8), (2.0, 0.4, 2.4), GOLD)
    cols = []
    for ix in range(6):
        for iy in range(3):
            x = -W / 2 + 2 + ix * (W - 4) / 5
            y = -D / 2 + 2 + iy * (D - 4) / 2
            if iy == 1 and 0 < ix < 5:
                continue
            cols.append((x, y))
            k.lathe([(0.55, 0), (0.45, 0.5), (0.38, 8.0), (0.6, 8.6), (0.7, 9.0)], (x, y, H), GOLD, 12, 0.05, 6)
    CZ = H + 9.0
    k.box((0, 0, CZ + 0.4), (W + 1.5, D + 1.5, 0.8), GOLD)
    k.box((0, 0, CZ + 1.3), (W + 1.2, D + 1.2, 1.0), BLUE)             # lapis frieze
    k.box((0, 0, CZ + 2.0), (W + 1.6, D + 1.6, 0.4), GOLD)
    # stepped gold canopy roof and domes
    for i in range(4):
        s = 1 - i * 0.2
        k.box((0, 0, CZ + 2.6 + i * 1.3), (W * s, D * s, 1.3), GOLD if i % 2 == 0 else RED)
    k.dome(0, 0, CZ + 7.8, 5.0, GOLD, 12)
    for sx in (-1, 1):
        k.dome(sx * 14, 0, CZ + 4.0, 3.0, GOLD, 10)
    # pearl strings along the canopy edges (swagged)
    for side in (-1, 1):
        for i in range(60):
            t = i / 59
            x = -W / 2 + t * W
            sag = 1.6 * math.sin(math.pi * ((t * 8) % 1))
            k.blob((x, side * (D / 2 + 0.9), CZ - 0.2 - sag), 0.18, MARBLE, 1, 0.0)
    # Kuru banners on the corners
    for x, y in ((-W / 2, -D / 2), (W / 2, -D / 2), (-W / 2, D / 2), (W / 2, D / 2)):
        k.cyl((x, y, CZ + 6), 0.15, 0.1, 12, WOOD, 6)
        k.box((x + 1.6, y, CZ + 10.5), (3.2, 0.05, 2.0), SAFF)
    return k


def k_queens():
    """Hall for the lady-spectators: raised, screened with lattices, timber roof with gold finials. Front -Y."""
    k = Kit()
    W, D, H = 30.0, 16.0, 3.5
    k.box((0, 0, H / 2), (W, D, H), LIME)
    k.stairs(0, -D / 2, 0, 8, 8, rise=H / 8, run=0.45, m=LIME)
    for i in range(3):
        k.box((0, 1 + i * 2.0, H + 0.4 + i * 0.6), (W - 4, 2.0, 0.8 + i * 1.2), LIME)
    # lattice (jali) screens on the front: vertical and horizontal slats
    for i in range(41):
        x = -W / 2 + 0.75 * i
        k.box((x, -D / 2 + 0.6, H + 3.2), (0.1, 0.1, 5.5), WOOD)
    for j in range(9):
        k.box((0, -D / 2 + 0.6, H + 0.6 + j * 0.65), (W, 0.08, 0.08), WOOD)
    for x in (-W / 2, -W / 6, W / 6, W / 2):
        for y in (-D / 2 + 0.6, D / 2 - 0.4):
            k.box((x, y, H + 4), (0.6, 0.6, 8), WOOD)
    k.box((0, 0, H + 8.3), (W + 2, D + 2, 0.6), WOOD)
    k.box((0, 0, H + 9.0), (W + 1, D + 1, 0.8), RED)
    for i in range(3):
        s = 1 - 0.25 * (i + 1)
        k.box((0, 0, H + 9.8 + i * 1.0), (W * s, D * s, 1.0), CLOTH if i % 2 == 0 else SAFF)
    for x in (-10, 0, 10):
        k.kalash(x, 0, H + 12.8, 1.4, GOLD)
    return k


def k_gate():
    """Competitors' gate: timber torana with banners. Front -Y."""
    k = Kit()
    k.torana(0, 0, 0, 14, 16, WOOD, 3, 2.2)
    k.box((0, 0, 17.8), (22, 0.3, 1.6), RED)
    for sx in (-1, 1):
        k.cyl((sx * 11, 0, 11), 0.2, 0.12, 22, WOOD, 6)
        k.box((sx * 11 + 1.4, 0, 19.5), (2.8, 0.05, 3.5), SAFF)
    return k


def k_target():
    k = Kit()
    import mathutils
    rot = mathutils.Matrix.Rotation(math.radians(90), 4, "X")
    for sx in (-0.7, 0.7):
        k.box((sx, 0.3, 1.2), (0.15, 0.15, 2.4), WOOD)
    k.cyl((0, 0, 1.9), 0.9, 0.9, 0.35, STRAW, 20, rot)
    k.cyl((0, -0.19, 1.9), 0.55, 0.55, 0.04, RED, 16, rot)
    k.cyl((0, -0.22, 1.9), 0.25, 0.25, 0.04, CLOTH, 12, rot)
    return k


def k_rack():
    k = Kit()
    for sx in (-2, 2):
        k.box((sx, 0, 1.1), (0.15, 0.6, 2.2), WOOD)
    k.box((0, 0, 2.1), (4.4, 0.2, 0.15), WOOD)
    k.box((0, 0, 0.6), (4.4, 0.5, 0.12), WOOD)
    for i in range(9):
        x = -1.8 + i * 0.45
        k.cyl((x, 0.05, 1.5), 0.025, 0.02, 2.8, BARK if i % 3 else GOLD, 5)  # bows and spears
    return k


def k_marker():
    k = Kit()
    k.cyl((0, 0, 2.0), 0.08, 0.06, 4.0, WOOD, 6)
    k.box((0.45, 0, 3.6), (0.9, 0.03, 0.6), SAFF)
    return k


def k_banner(m):
    k = Kit()
    k.cyl((0, 0, 7.0), 0.14, 0.08, 14.0, WOOD, 6)
    k.box((1.0, 0, 12.4), (2.0, 0.04, 3.0), m)
    k.lathe([(0.25, 0), (0.05, 0.6)], (0, 0, 14.0), GOLD, 8)
    return k


def k_tent(m, r=5.0, h=6.0):
    k = Kit()
    k.lathe([(r, 0.0), (r, 1.8), (r * 0.15, h), (0.02, h + 0.2)], (0, 0, 0), m, 12)
    k.cyl((0, 0, h + 1.2), 0.06, 0.04, 2.4, WOOD, 4)
    k.box((0.5, 0, h + 2.0), (1.0, 0.02, 0.6), SAFF)
    return k


def k_platform():
    """Citizens' raised timber platform with a cloth awning."""
    k = Kit()
    for x in (-5, 0, 5):
        for y in (-3, 3):
            k.box((x, y, 2.0), (0.3, 0.3, 4.0), WOOD)
            k.box((x, y, 6.0), (0.18, 0.18, 4.0), WOOD)
    k.box((0, 0, 3.0), (11, 7, 0.3), WOOD)
    k.box((0, -3.4, 3.6), (11, 0.1, 0.9), WOOD)
    k.box((0, 0, 8.1), (12, 8, 0.12), CLOTH)
    k.stairs(5.6, 0, 0, 1.4, 10, rise=0.3, run=0.4, m=WOOD, sy=-1)
    return k


def k_wallseg():
    """60 m of city rampart: earthen bank, lime-washed brick parapet."""
    k = Kit()
    v = k.bm.verts
    p = [(-30, -9, 0), (30, -9, 0), (30, -3, 7), (-30, -3, 7)]
    q = [(-30, 9, 0), (30, 9, 0), (30, 3, 7), (-30, 3, 7)]
    a = [v.new(c) for c in p]
    b = [v.new(c) for c in q]
    k.bm.faces.new(a).material_index = GROUND
    k.bm.faces.new((b[1], b[0], b[3], b[2])).material_index = GROUND
    k.bm.faces.new((a[3], a[2], b[2], b[3])).material_index = GROUND
    k.box((0, 0, 7 + 4.5), (60, 3.0, 9.0), LIME)
    k.box((0, 0, 7 + 2.0), (60, 3.4, 0.5), BRICK)
    for i in range(15):
        k.box((-28 + i * 4, -0.2, 17.0), (2.0, 3.2, 2.0), LIME)
    return k


def k_bastion():
    k = Kit()
    k.lathe([(13, 0), (11, 7), (8.5, 7), (8.5, 19), (9.2, 19.5), (9.2, 21)], (0, 0, 0), LIME, 24)
    k.lathe([(9.6, 0), (6.5, 4.5), (0.5, 5.5)], (0, 0, 21), RED, 16)
    k.kalash(0, 0, 26.2, 1.0, GOLD)
    return k


def k_citygate():
    k = Kit()
    for sx in (-1, 1):
        k.box((sx * 14, 0, 14), (12, 22, 28), LIME)
        k.box((sx * 14, 0, 28.6), (13, 23, 1.2), BRICK)
        k.dome(sx * 14, 0, 29.2, 4.5, GOLD, 10)
    k.box((0, 0, 24), (16, 20, 8), LIME)
    k.box((0, -10.2, 10), (14, 0.5, 20), WOOD)
    for i in range(5):
        k.box((0, -10.6, 2 + i * 4), (14, 0.2, 0.4), wl.BRONZE)
    k.torana(0, -16, 0, 20, 22, WOOD, 3, 2.0)
    return k


def k_house(i):
    k = Kit()
    rng = random.Random(100 + i)
    w, d, h = ((10, 8, 6), (14, 10, 9), (8, 12, 12), (16, 14, 7))[i]
    k.house(0, 0, w, d, h, LIME, rng, roof_m=RED if i % 2 else GOLD, trim=GOLD)
    k.box((0, 0, h + 0.8), (w * 0.9, d * 0.9, 0.6), RED if i != 2 else BRICK)
    return k


def k_palace():
    k = Kit()
    for i, (w, d, h) in enumerate(((180, 120, 10), (130, 85, 10), (85, 55, 10), (45, 30, 10))):
        k.box((0, 0, i * 10 + 5), (w, d, h), LIME)
        k.box((0, 0, i * 10 + 10.2), (w + 2, d + 2, 0.6), GOLD if i == 3 else BRICK)
        for sx in (-1, 1):
            for sy in (-1, 1):
                k.dome(sx * w * 0.42, sy * d * 0.4, i * 10 + 10.5, 4 + i, GOLD, 10)
    k.dome(0, 0, 40.5, 14, GOLD, 16)
    return k


def k_tree(kind, seed):
    k = Kit()
    rng = random.Random(seed)
    if kind == "sal":
        wl.tree(k, 0, 0, 0, 24, rng, 0.6, FOLIAGE)
    elif kind == "kadamba":
        wl.tree(k, 0, 0, 0, 16, rng, 1.1, MOSS)
    else:
        wl.tree(k, 0, 0, 0, 20, rng, 1.5, FOLIAGE, banyan=True)
    return k


def k_skirt():
    """Flat plain beyond the terrain tile out to 30 km, so the horizon dissolves into haze."""
    k = Kit()
    h, H = TER / 2 - 2, 30000.0
    v = k.bm.verts
    inner = [v.new((x, y, -0.4)) for x, y in ((-h, -h), (h, -h), (h, h), (-h, h))]
    outer = [v.new((x, y, -0.4)) for x, y in ((-H, -H), (H, -H), (H, H), (-H, H))]
    for i in range(4):
        j = (i + 1) % 4
        k.bm.faces.new((outer[i], outer[j], inner[j], inner[i])).material_index = GRASS
    k.open_surface = True
    return k


def k_river():
    k = Kit()
    v = k.bm.verts
    prev = None
    for j in range(81):
        y = -TER / 2 + TER * j / 80
        x = river_x(y)
        a, b = v.new((x - 150, y, -2.2)), v.new((x + 150, y, -2.2))
        if prev:
            k.bm.faces.new((prev[0], prev[1], b, a)).material_index = WATER
        prev = (a, b)
    k.open_surface = True
    return k


# ---------------------------------------------------------------- layout
def build(w):
    rng = random.Random(42)
    put = w.put

    def piece(name, kit):
        w.piece(name, kit)

    piece("terrain", k_terrain()); put("terrain")
    piece("river", k_river()); put("river")
    piece("skirt", k_skirt()); put("skirt")
    piece("field", k_field()); put("field")
    piece("bay_saffron", k_bay(SAFF)); piece("bay_red", k_bay(RED)); piece("bay_white", k_bay(CLOTH))
    piece("bench_red", k_bench(RED)); piece("bench_saffron", k_bench(SAFF))
    for n, f in (("royal", k_royal), ("queens", k_queens), ("gate", k_gate), ("target", k_target), ("rack", k_rack),
                 ("marker", k_marker), ("platform", k_platform), ("wallseg", k_wallseg), ("bastion", k_bastion),
                 ("citygate", k_citygate), ("palace", k_palace)):
        piece(n, f())
    piece("banner_saffron", k_banner(SAFF)); piece("banner_red", k_banner(RED)); piece("banner_white", k_banner(CLOTH))
    piece("tent_white", k_tent(CLOTH)); piece("tent_saffron", k_tent(SAFF, 4.0, 5.0)); piece("tent_big", k_tent(CLOTH, 8.0, 9.0))
    for i in range(4):
        piece(f"house{i}", k_house(i))
    piece("tree_sal", k_tree("sal", 1)); piece("tree_kadamba", k_tree("kadamba", 2)); piece("tree_banyan", k_tree("banyan", 3))

    # --- stands ring: sample ellipse by arc length, skip the royal / queens / gate gaps
    pts = []
    n = 4000
    acc = 0.0
    prev = ell(0)
    for i in range(1, n + 1):
        t = 2 * math.pi * i / n
        p = ell(t)
        acc += math.hypot(p[0] - prev[0], p[1] - prev[1])
        pts.append((acc, t))
        prev = p
    per = acc
    nb = int(per // 13.4)
    bays = []
    j = 0
    for b in range(nb):
        target = (b + 0.5) * per / nb
        while pts[j][0] < target:
            j += 1
        bays.append(pts[j][1])
    gaps = [(math.pi / 2, 0.20), (math.pi / 2 - 0.62, 0.13), (-math.pi / 2, 0.08), (math.pi, 0.05), (0.0, 0.05)]
    nbench = 0
    nbays = 0
    for bi, t in enumerate(bays):
        if any(abs(math.atan2(math.sin(t - g), math.cos(t - g))) < hw for g, hw in gaps):
            continue
        x, y = ell(t)
        # outward normal of the ellipse
        nx, ny = math.cos(t) / A_IN, math.sin(t) / B_IN
        L = math.hypot(nx, ny); nx, ny = nx / L, ny / L
        yaw = yaw_facing(-nx, -ny)
        put(("bay_saffron", "bay_red", "bay_white")[bi % 3], x, y, 0.0, yaw)
        nbays += 1
        cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        for i in range(8):
            for lx in (-4.65, -1.55, 1.55, 4.65):
                ly = i * 1.4 + 0.75
                z = 1.2 + (i + 1) * 0.9 + 0.08
                wx = x + lx * cy - ly * sy
                wy = y + lx * sy + ly * cy
                put("bench_red" if (i + bi) % 2 else "bench_saffron", wx, wy, z, yaw)
                nbench += 1
        # banner on every other bay's back
        if bi % 2 == 0:
            bx, by = x + nx * 12.5, y + ny * 12.5
            put(("banner_saffron", "banner_red")[bi // 2 % 2], bx, by, 10.4, yaw)

    # --- royal pavilion, queens' hall, gate
    put("royal", 0, B_IN + 13, 0, 0)
    tq = math.pi / 2 - 0.62
    qx, qy = ell(tq, A_IN + 9, B_IN + 9)
    put("queens", qx, qy, 0, yaw_facing(-qx, -qy))
    put("gate", 0, -B_IN - 6, 0, 0)
    for sx in (-1, 1):
        put("tent_big", sx * 26, -B_IN - 20, 0, 0)
    # weapon racks before the royal pavilion
    for i in range(8):
        put("rack", -28 + i * 8, B_IN - 4, 0.06, 0)
    # archery targets (west half) and horse-archery marks along the track
    for r in range(3):
        for c in range(5):
            put("target", -120 + r * 22, -40 + c * 20, 0.06, 90)
    for i in range(40):
        t = 2 * math.pi * i / 40
        x, y = ell(t, A_IN - 28, B_IN - 28)
        put("marker", x, y, 0.06, math.degrees(t))
    for i in range(16):
        t = 2 * math.pi * (i + 0.5) / 16
        x, y = ell(t, A_IN - 33, B_IN - 33)
        put("target", x, y, 0.06, yaw_facing(x, y) + 180)
    # a foreground row of archery targets for the hero view
    for x, y in ((-30, -14), (-36, 2), (-42, 18), (-48, 34)):
        put("target", x, y, 0.06, 90)
    # mace-ring posts
    for i in range(12):
        a = 2 * math.pi * i / 12
        put("marker", 16.5 * math.cos(a), 16.5 * math.sin(a), 0.06, math.degrees(a))

    # --- citizens' platforms (ring 1) and tents (ring 2)
    for i in range(44):
        t = 2 * math.pi * (i + 0.5) / 44
        if abs(math.atan2(math.sin(t - math.pi / 2), math.cos(t - math.pi / 2))) < 0.25:
            continue
        x, y = ell(t, A_IN + 30, B_IN + 30)
        put("platform", x, y, gz(x, y), yaw_facing(-x, -y))
    nt = 0
    for ring, (a, b, cnt) in enumerate(((A_IN + 52, B_IN + 52, 90), (A_IN + 72, B_IN + 72, 110), (A_IN + 94, B_IN + 94, 120))):
        for i in range(cnt):
            t = 2 * math.pi * (i + rng.random() * 0.5) / cnt
            if abs(math.atan2(math.sin(t + math.pi / 2), math.cos(t + math.pi / 2))) < 0.07:
                continue  # keep the processional way to the gate open
            x, y = ell(t, a, b)
            x += rng.uniform(-3, 3); y += rng.uniform(-3, 3)
            put(rng.choice(("tent_white", "tent_white", "tent_saffron")), x, y, gz(x, y) - 0.1, rng.uniform(0, 360))
            nt += 1
    # banners lining the processional way from the city gate to the arena gate
    for i in range(36):
        y = B_IN + 60 + i * 13.5
        for sx in (-1, 1):
            x = sx * 14
            put(("banner_saffron", "banner_white", "banner_red")[i % 3], x, y, gz(x, y), 0)
    # around the south approach too
    for i in range(14):
        y = -B_IN - 30 - i * 14
        for sx in (-1, 1):
            put(("banner_red", "banner_saffron")[i % 2], sx * 12, y, gz(sx * 12, y), 0)

    # --- the city: walls, bastions, gate, palace, houses
    x0, x1, y1 = -1000.0, 800.0, 1500.0
    zc = gz(0, CITY_Y) - 0.5
    for i in range(int((x1 - x0) / 60)):
        x = x0 + 30 + i * 60
        if abs(x) < 40:
            continue
        put("wallseg", x, CITY_Y, gz(x, CITY_Y) - 0.5, 0)
    for i in range(int((y1 - CITY_Y) / 60)):
        y = CITY_Y + 30 + i * 60
        put("wallseg", x0, y, gz(x0, y) - 0.5, 90)
        put("wallseg", x1, y, gz(x1, y) - 0.5, 90)
    for i in range(0, int((x1 - x0) / 120) + 1):
        x = x0 + i * 120
        put("bastion", x, CITY_Y, gz(x, CITY_Y) - 0.5, 0)
    for i in range(1, int((y1 - CITY_Y) / 120) + 1):
        y = CITY_Y + i * 120
        put("bastion", x0, y, gz(x0, y) - 0.5, 0); put("bastion", x1, y, gz(x1, y) - 0.5, 0)
    put("citygate", 0, CITY_Y, zc, 0)
    put("palace", -120, 1120, gz(-120, 1120), 0)
    nh = 0
    for gx in range(-960, 780, 26):
        for gy in range(int(CITY_Y + 40), 1480, 24):
            if abs(gx) < 18 or abs(gy - 1000) < 10:      # main streets
                continue
            if abs(gx + 120) < 110 and abs(gy - 1120) < 80:  # palace
                continue
            if rng.random() < 0.28:
                continue
            x = gx + rng.uniform(-2, 2); y = gy + rng.uniform(-2, 2)
            put(f"house{rng.randrange(4)}", x, y, gz(x, y) - 0.2, rng.choice((0, 90, 180, 270)))
            nh += 1

    # --- trees: belts around the cleared ground, Ganga banks, scattered on the plain, far tree lines
    ntree = 0

    def free(x, y):
        if (x / 360) ** 2 + (y / 290) ** 2 < 1.0:
            return False
        if y > CITY_Y - 60 and x0 - 40 < x < x1 + 40:
            return False
        if abs(x) < 24 and -B_IN - 230 < y < CITY_Y:
            return False
        if abs(x - river_x(y)) < 170:
            return False
        return True

    kinds = ("tree_sal", "tree_sal", "tree_kadamba", "tree_kadamba", "tree_banyan")
    tries = 0
    while ntree < 900 and tries < 20000:
        tries += 1
        if rng.random() < 0.35:   # river bank belt
            y = rng.uniform(-TER / 2 + 50, TER / 2 - 50)
            x = river_x(y) + rng.choice((-1, 1)) * rng.uniform(175, 320)
        elif rng.random() < 0.5:  # groves on the plain (clustered)
            cx = rng.choice((-700, -520, -380, 420, 560, -900, 300, -250, 700, -1200, -1350, 1500))
            cy = rng.choice((-300, -520, -700, -150, 250, -900, -1100, 400, -1300))
            x, y = cx + rng.gauss(0, 70), cy + rng.gauss(0, 60)
        else:
            x, y = rng.uniform(-TER / 2 + 60, TER / 2 - 60), rng.uniform(-TER / 2 + 60, TER / 2 - 60)
        if not free(x, y):
            continue
        put(rng.choice(kinds), x, y, gz(x, y), rng.uniform(0, 360), rng.uniform(0.8, 1.35))
        ntree += 1
    # far tree lines on the plain beyond the terrain tile
    for i in range(260):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(1750, 2900)
        x, y = r * math.cos(a), r * math.sin(a)
        if abs(x - river_x(y)) < 200:
            continue
        put(rng.choice(kinds), x, y, -0.4, rng.uniform(0, 360), rng.uniform(1.3, 1.9))
        ntree += 1
    # a few garden trees inside the city
    for i in range(80):
        x, y = rng.uniform(x0 + 30, x1 - 30), rng.uniform(CITY_Y + 40, y1 - 20)
        put(rng.choice(kinds), x, y, gz(x, y), rng.uniform(0, 360), rng.uniform(0.7, 1.1))
        ntree += 1
    return {"bays": nbays, "benches": nbench, "seats_est": nbench * 4, "tents": nt, "houses": nh, "trees": ntree}


# ---------------------------------------------------------------- cameras, render
CAMS = {
    "wide": dict(loc=(-430.0, -560.0, 210.0), target=(40.0, 160.0, 0.0), lens=24),
    "hero": dict(loc=(-14.0, -42.0, 3.0), target=(0.0, 121.0, 10.0), lens=30),
}


def make_cams():
    out = {}
    for name, c in CAMS.items():
        cd = bpy.data.cameras.new("CAM_" + name)
        cd.lens = c["lens"]
        cd.clip_end = 20000
        co = bpy.data.objects.new("CAM_" + name, cd)
        co.location = c["loc"]
        co.rotation_euler = (Vector(c["target"]) - Vector(c["loc"])).to_track_quat("-Z", "Y").to_euler()
        bpy.context.scene.collection.objects.link(co)
        out[name] = co
    return out


def render(path, cam):
    sc = bpy.context.scene
    sc.camera = cam
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 1
    sc.cycles.samples = SAMPLES
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except TypeError:
        pass
    sc.cycles.max_bounces = 4
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    sc.render.resolution_percentage = 100
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Base Contrast"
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


def main():
    t0 = time.time()
    w = World("L_Arena", seed=42)
    w.mats = wl.materials(haze_rgb=(0.92, 0.84, 0.76), haze_dist=3800, haze_max=0.62, haze_strength=1.0)
    stats = build(w)
    w.sky(28, 128, zenith=(0.16, 0.42, 0.78), horizon=(0.95, 0.86, 0.76), glow=(1.0, 0.78, 0.5), glow_power=6,
          glow_strength=0.5, sun_strength=4.0, sun_rgb=(1.0, 0.9, 0.76), ground=(0.85, 0.80, 0.72))
    cams = make_cams()
    build_s = round(time.time() - t0, 1)
    os.makedirs(os.path.dirname(BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=True)
    counts = {}
    for row in w.layout:
        counts[row["piece"]] = counts.get(row["piece"], 0) + 1
    pieces = []
    uniq = inst = 0
    for name, me in w.meshes.items():
        tris = sum(len(p.vertices) - 2 for p in me.polygons)
        uniq += tris
        inst += tris * counts.get(name, 0)
        pieces.append({"name": name, "tris": tris, "instances": counts.get(name, 0)})
    rsec = {}
    if not NO_RENDER:
        rd = os.path.join(OUT, "renders")
        os.makedirs(rd, exist_ok=True)
        for name, co in cams.items():
            rsec[name] = render(os.path.join(rd, f"Arena_{name}.jpg"), co)
    idx = {
        "world": "L_Arena", "slug": "arena", "nb3": "World 6 (ARN)", "episode": "s1e05_the_tournament",
        "origin": "centre of the tournament field", "units": "m, Z up, Y north",
        "terrain_size_m": [TER, TER], "pieces": pieces, "instance_count": len(w.layout),
        "unique_triangles": uniq, "instanced_triangles": inst, "stats": stats,
        "cameras": {k: {"loc": v["loc"], "target": v["target"], "lens": v["lens"]} for k, v in CAMS.items()},
        "build_seconds": build_s, "render_seconds": rsec, "samples": SAMPLES, "resolution": [960, 540],
        "blend": BLEND,
    }
    with open(os.path.join(OUT, "world_index.json"), "w") as f:
        json.dump(idx, f, indent=1)
    print("ARENA_DONE", json.dumps({"instances": len(w.layout), "uniq": uniq, "inst": inst, "stats": stats,
                                    "build_s": build_s, "render_s": rsec}))


main()
