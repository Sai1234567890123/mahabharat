"""Hastinapur, the Kuru capital on the Ganga: modular Blender world blockout.

    python3 build_hastinapur.py <out_dir> [--samples N] [--pct P] [--views a,b] [--no-render] [--blend PATH]
                                [--export-kit DIR]
    blender -b --factory-startup -P build_hastinapur.py -- <out_dir> [same options]

Two sub-scenes live in one .blend:
  * CITY  - the white-marble palace on stacked terraces, fort walls with bastions and gopura/torana gates,
            streets of houses, shikhara temples, gardens, the Ganga with ghats and boats, far hills in haze.
  * SABHA - Dhritarashtra's assembly hall (the "crystal-arched hall of a thousand columns, decked with
            gold and lapis", Sabha Parva): pillared nave, crystal arches, throne dais with canopy,
            tiered courtiers' seats, jali windows with sun shafts, the dice board.
Every kit piece is one function that returns a worldlib.Kit; the layout places linked duplicates.
Outputs: <out_dir>/layout.json, world_index.json, <view>.jpg renders; the .blend goes to scratch only.
"""
import json
import math
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "cities")))
import bpy  # noqa: E402  (must come before bmesh with the PyPI bpy module)
import bmesh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import worldlib as wl  # noqa: E402  (read-only import)
from worldlib import (BARK, BLUE, BRONZE, FOLIAGE, GOLD, GRASS, GROUND, MALA, MARBLE, MOSS, RED, SAFF, SAND, WATER, WOOD,  # noqa: E402,F401
                      Kit, World, tree)

# ---------------------------------------------------------------- extra material slots (appended, worldlib untouched on disk)
EXTRA = {
    "MAT_Plaster": ((0.86, 0.78, 0.64), 0.9, 0.0, 0.10, 0.10),
    "MAT_Crystal": ((0.86, 0.93, 1.0), 0.04, 0.0, 0.0, 0.0),
    "MAT_Enamel": ((0.025, 0.02, 0.016), 0.3, 0.0, 0.05, 0.0),
    "MAT_Carpet": ((0.36, 0.035, 0.03), 0.95, 0.0, 0.25, 0.15),
    "MAT_Flame": ((1.0, 0.62, 0.2), 0.5, 0.0, 0.0, 0.0),
    "MAT_Blossom": ((0.98, 0.36, 0.06), 0.7, 0.0, 0.3, 0.2),
    "MAT_Terracotta": ((0.58, 0.26, 0.13), 0.85, 0.0, 0.2, 0.2),
    "MAT_Silk": ((0.55, 0.05, 0.06), 0.55, 0.0, 0.1, 0.0),
    "MAT_Pink": ((0.95, 0.55, 0.62), 0.7, 0.0, 0.3, 0.2),
}
for _n, _v in EXTRA.items():
    if _n not in wl.LOOK:
        wl.LOOK[_n] = _v
        wl.SLOTS.append(_n)
PLASTER, CRYSTAL, ENAMEL, CARPET, FLAME, BLOSSOM, TERRA, SILK, PINK = (wl.SLOTS.index(n) for n in EXTRA)
# Hastinapur marble: a touch whiter and cleaner than the shared Dwaraka marble
wl.LOOK["MAT_Marble"] = ((0.90, 0.86, 0.79), 0.3, 0.0, 0.05, 0.04)
wl.LOOK["MAT_Sandstone"] = ((0.66, 0.44, 0.29), 0.85, 0.0, 0.16, 0.25)

# ---------------------------------------------------------------- CLI
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]


def _opt(flag, default=None, cast=str):
    if flag in argv:
        i = argv.index(flag)
        return cast(argv[i + 1])
    return default


_VALUED = ("--samples", "--pct", "--views", "--blend", "--export-kit")
POS = [a for i, a in enumerate(argv) if not a.startswith("--") and (i == 0 or argv[i - 1] not in _VALUED)]
OUT = os.path.abspath(POS[0]) if POS else HERE
SAMPLES = min(48, _opt("--samples", 40, int))
PCT = _opt("--pct", 100, int)
VIEWS = _opt("--views", "city_wide,city_street,sabha,ghats", str).split(",")
NO_RENDER = "--no-render" in argv
EXPORT_KIT = _opt("--export-kit", None, str)   # optional dir: one GLB per kit piece (SM_HST_<piece>.glb) for Unreal
BLEND = _opt("--blend", "/home/user/work/hastinapur/hastinapur.blend", str)
RES = (1280, 720)

SX, SY = 6000.0, 0.0
SHAFT_DENSITY = 0.022  # the Sabha interior lives far from the city

# terraces: (name, top z)
L0, L1, L2, L3 = 0.0, 10.0, 22.0, 44.0
Y1, Y2, Y3, Y3B = 230.0, 470.0, 650.0, 920.0
X3 = 270.0
WATER_Z = -6.0   # Ganga surface: 6 m below the quay so the ghats are tall stepped flights
WALL_X, WALL_S, WALL_N = 660.0, -70.0, 1030.0


def level(x, y):
    if Y3 <= y <= Y3B and abs(x) <= X3:
        return L3
    if y >= Y2:
        return L2
    if y >= Y1:
        return L1
    return L0


def hills(x, y):
    h = 0.0
    if y > 1500:
        h += min(60.0, (y - 1500) * 0.025) * (1.0 + 0.35 * math.sin(x * 0.0021 + 1.3) * math.cos(y * 0.0017))
    if abs(x) > 1600:
        h += min(40.0, (abs(x) - 1600) * 0.02) * (1 + 0.3 * math.sin(y * 0.002))
    return h


def ground_h(x, y):
    """Walkable ground height anywhere north of the river (terrace fills or the hill terrain)."""
    if abs(x) <= 1400 and y <= 1500:
        if Y3 <= y <= Y3B and abs(x) <= X3:
            return L3
        if y >= Y2:
            return L2
        if y >= Y1:
            return L1
    return hills(x, y)


def noise2(x, y, seed=0):
    return (math.sin(x * 0.013 + seed) * math.cos(y * 0.011 - seed * 0.7) + 0.5 * math.sin(x * 0.031 + y * 0.027 + seed * 1.3)
            + 0.25 * math.sin(x * 0.07 - y * 0.06 + seed * 2.1))


# ================================================================= generic helpers
def grid(k, x0, x1, y0, y1, nx, ny, fn, m):
    rows = []
    for j in range(ny + 1):
        y = y0 + (y1 - y0) * j / ny
        rows.append([k.bm.verts.new((x0 + (x1 - x0) * i / nx, y, fn(x0 + (x1 - x0) * i / nx, y))) for i in range(nx + 1)])
    for j in range(ny):
        for i in range(nx):
            k.bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i])).material_index = m
    k.open_surface = True


def solid_stairs(k, x, y, z, w, n, rise, run, m=MARBLE, sy=-1):
    """Stepped solid flight: top step touches (x, y, z+n*rise), descends toward sy."""
    for i in range(n):
        h = (i + 1) * rise
        yc = y + sy * (n - i - 0.5) * run
        k.box((x, yc, z + h / 2), (w, run, h), m)


def arch(k, c, span, rise, thick, depth, m, axis="X", seg=14):
    """Semicircular (or raised) arch band; springs at c, spans along axis."""
    bm = k.bm
    cx, cy, cz = c
    rings = []
    for i in range(seg + 1):
        a = math.pi * i / seg
        u, v = math.cos(a), math.sin(a)
        pts = []
        for ro, dd in ((span / 2, -depth / 2), (span / 2 + thick, -depth / 2), (span / 2 + thick, depth / 2), (span / 2, depth / 2)):
            px = -u * ro
            pz = v * ro * (rise / (span / 2))
            if axis == "X":
                pts.append(bm.verts.new((cx + px, cy + dd, cz + pz)))
            else:
                pts.append(bm.verts.new((cx + dd, cy + px, cz + pz)))
        rings.append(pts)
    for a_, b_ in zip(rings, rings[1:]):
        for q in range(4):
            r = (q + 1) % 4
            bm.faces.new((a_[q], a_[r], b_[r], b_[q])).material_index = m
    bm.faces.new(list(reversed(rings[0]))).material_index = m
    bm.faces.new(rings[-1]).material_index = m


def pyramid(k, c, w, h, m=TERRA):
    k.cyl((c[0], c[1], c[2] + h / 2), w * 0.7071, 0.05, h, m, 4, Matrix.Rotation(math.pi / 4, 4, "Z"))


def chhatri(k, x, y, z, s=1.0, m=MARBLE, dome_m=GOLD, cols=4):
    """Domed open pavilion on four (or more) posts."""
    k.box((x, y, z + 0.3 * s), (4.4 * s, 4.4 * s, 0.6 * s), m)
    for px, py in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        k.box((x + px * 1.75 * s, y + py * 1.75 * s, z + 0.6 * s + 1.6 * s), (0.42 * s, 0.42 * s, 3.2 * s), m)
    k.box((x, y, z + 4.0 * s), (5.0 * s, 5.0 * s, 0.35 * s), m)
    k.box((x, y, z + 4.4 * s), (4.0 * s, 4.0 * s, 0.5 * s), m)
    k.dome(x, y, z + 4.65 * s, 1.75 * s, dome_m, 8)


def column_ornate(k, x, y, z, h, r=0.55, shaft=MARBLE, trim=GOLD, band=BLUE):
    """Kuru pillar: square base, octagonal shaft with gold and lapis bands, bracket capital."""
    k.box((x, y, z + 0.35), (r * 3.0, r * 3.0, 0.7), shaft)
    k.box((x, y, z + 0.85), (r * 2.5, r * 2.5, 0.3), trim)
    k.lathe([(r * 1.05, 0), (r, h)], (x, y, z + 1.0), shaft, 8)
    for f in (0.2, 0.55, 0.85):
        k.lathe([(r * 1.12, 0), (r * 1.12, 0.32)], (x, y, z + 1.0 + h * f), trim, 8)
        k.lathe([(r * 1.08, 0), (r * 1.08, 0.18)], (x, y, z + 1.0 + h * f + 0.34), band, 8)
    t = z + 1.0 + h
    k.lathe([(r, 0), (r * 1.5, 0.45), (r * 1.25, 0.8)], (x, y, t), trim, 16)
    k.box((x, y, t + 1.0), (r * 3.0, r * 3.0, 0.4), shaft)
    for rz in (0, math.pi / 2):
        k.box((x, y, t + 1.4), (r * 5.2, r * 1.0, 0.45), shaft, rz)
        k.box((x, y, t + 1.68), (r * 5.4, r * 1.1, 0.12), trim, rz)
    return t + 1.75


def hull(k, L, W, D, m=WOOD, prow=1.6):
    """Long river-boat hull lofted from U sections; ends rise into prows."""
    bm = k.bm
    n = 12
    secs = []
    for i in range(n + 1):
        u = -1 + 2 * i / n
        half = W / 2 * max(0.06, math.sqrt(max(0.0, 1 - u ** 2)))
        lift = prow * abs(u) ** 3
        x = u * L / 2
        dep = D * (1 - 0.6 * abs(u) ** 2)
        pts = [(x, -half, D + lift), (x, -half * 0.9, D * 0.3 + lift * 0.4), (x, 0, D - dep + lift * 0.3),
               (x, half * 0.9, D * 0.3 + lift * 0.4), (x, half, D + lift)]
        secs.append([bm.verts.new(p) for p in pts])
    for a, b in zip(secs, secs[1:]):
        for q in range(4):
            bm.faces.new((a[q], a[q + 1], b[q + 1], b[q])).material_index = m
    for s_ in (secs[0], secs[-1]):
        bm.faces.new(s_).material_index = m
    k.box((0, 0, D - 0.05), (L * 0.8, W * 0.85, 0.1), m)


# ================================================================= CITY kit pieces
def k_river():
    k = Kit()
    k.plane((0, 0, WATER_Z), 14000, 14000, WATER)
    return k


def k_ground_north():
    k = Kit()

    grid(k, -4000, 4000, -50, 5200, 80, 105, lambda x, y: hills(x, y) + 0.2 * noise2(x * 3, y * 3, 2), GROUND)
    return k


def k_ground_south():
    k = Kit()
    grid(k, -4000, 4000, -6000, -440, 60, 60, lambda x, y: 0.3 * noise2(x * 3, y * 3, 7) + (0.0 if y > -2500 else (-2500 - y) * 0.03), GRASS)
    # sandy bank sloping into the water
    grid(k, -4000, 4000, -440, -400, 60, 2, lambda x, y: (WATER_Z - 1.0) * (-400 - y) / 40, SAND)
    return k


def k_far_range(y0, depth, height, seed, nx=120):
    """Distant hill/mountain ridge layer (reads as a flat pastel silhouette through the aerial haze)."""
    k = Kit()

    def f(x, y):
        t = (y - y0) / depth
        ridge = (0.55 + 0.25 * math.sin(x * 0.0007 + seed) + 0.15 * math.sin(x * 0.0023 + seed * 2.1)
                 + 0.08 * math.sin(x * 0.0061 - seed))
        return max(0.0, height * ridge * math.sin(min(1.0, t * 1.4) * math.pi / 2)) - 2.0

    grid(k, -14000, 14000, y0, y0 + depth, nx, 6, f, MOSS)
    return k


def k_embankment():
    """River front of the city: 6 m stone quay face along the bank, 100 m segment, with buttresses and a marble kerb."""
    k = Kit()
    hq = 0.1 - (WATER_Z - 1.5)
    k.box((0, -2, 0.1 - hq / 2), (100, 40, hq), SAND)
    k.box((0, -21.6, 0.05), (100, 1.4, 0.3), MARBLE)
    k.box((0, -22.1, WATER_Z + 2.6), (100, 0.4, 0.5), MARBLE)       # flood-mark string course
    for i in range(10):
        k.box((-45 + i * 10, -22.4, 0.1 - hq / 2), (1.6, 1.4, hq), SAND)
    return k


def k_ghat():
    """Ghat: 40 m wide flight of 22 steps from the quay down into the Ganga, landings, side towers and lamp posts."""
    k = Kit()
    n, rise, run = 22, 0.3, 1.15
    for i in range(n):
        top = -i * rise
        k.box((0, -1.0 - i * run, top - 2.0), (40 - i * 0.5, run, 4.0), MARBLE if i % 5 == 0 else SAND)
    L = n * run
    for sx in (-1, 1):
        k.box((sx * 21.5, -L / 2 - 0.5, (WATER_Z - 1.5) / 2 + 0.6), (4, L + 1, -(WATER_Z - 1.5) + 1.2), SAND)
        k.box((sx * 21.5, -L / 2 - 0.5, 1.35), (4.4, L + 1.4, 0.3), MARBLE)
        for yy in (-4.0, -L + 2.0):
            k.lathe([(0.35, 0), (0.25, 3.0), (0.6, 3.3), (0.1, 3.8)], (sx * 21.5, yy, 1.5), SAND, 8)
        chhatri(k, sx * 21.5, -L / 2, 1.5, 0.9, MARBLE, GOLD)
    return k


def k_ghat_chhatri():
    k = Kit()
    k.box((0, 0, 0.6), (7, 7, 1.2), SAND)
    chhatri(k, 0, 0, 1.2, 1.3, MARBLE, GOLD)
    return k


def k_fort_wall():
    """40 m curtain wall segment (16 m above grade, 12 m foundation) with merlons and a gold string course."""
    k = Kit()
    k.box((0, 0, 2), (40, 7, 28), SAND)
    k.box((0, 0, 11.0), (40, 7.6, 0.6), SAND)
    k.box((0, -3.85, 15.9), (40, 0.25, 0.25), GOLD)
    for i in range(10):
        if i % 2 == 0:
            k.box((-18 + i * 4, -3.0, 17.0), (2.4, 1.2, 2.0), SAND)
            k.box((-18 + i * 4, 3.0, 17.0), (2.4, 1.2, 2.0), SAND)
    for i in range(4):
        k.box((-15 + i * 10, -3.9, 4.0), (1.6, 1.0, 20), SAND)
    return k


def k_bastion():
    k = Kit()
    k.lathe([(13.5, -12), (12, 18), (12.8, 18.6), (12.8, 20), (11, 20)], (0, 0, 0), SAND, 32)
    k.box((0, 0, 18.6 - 0.1), (0.1, 0.1, 0.1), SAND)
    for i in range(0, 24, 2):
        a = 2 * math.pi * i / 24
        k.box((12.2 * math.cos(a), 12.2 * math.sin(a), 21.0), (2.2, 1.2, 2.0), SAND, a + math.pi / 2)
    chhatri(k, 0, 0, 20, 1.6, MARBLE, GOLD)
    return k


def k_gate_gopura():
    """Main river gate: marble gopura with gold kalash crest over a carved passage."""
    k = Kit()
    W, D, H, T = 34.0, 20.0, 52.0, 8
    k.gopuram(0, 0, 0, W, D, H, MARBLE, tiers=T, trim=GOLD)
    base_h = H * 0.22
    th = (H - base_h) / T
    # gilded door frame with a kirtimukha arch, pilasters on the base, corner kalashas on every tier
    for sx in (-1, 1):
        k.box((sx * 4.6, -D / 2 - 0.45, base_h * 0.34), (1.1, 0.9, base_h * 0.68), GOLD)
        for px in (9.0, 14.5):
            k.box((sx * px, -D / 2 - 0.35, base_h * 0.5), (1.4, 0.7, base_h), SAND)
    arch(k, (0, -D / 2 - 0.5, base_h * 0.66), 10.2, 2.6, 0.6, 1.0, GOLD, "X", 16)
    k.box((0, -D / 2 - 0.4, base_h * 0.66 + 2.9), (3.0, 0.8, 1.8), GOLD)
    for i in range(T):
        t = i / T
        sw, sd = W * (1 - 0.58 * t), D * (1 - 0.45 * t)
        zz = base_h + i * th + th * 0.97
        for sx in (-1, 1):
            k.kalash(sx * sw * 0.5, -sd * 0.5 - 0.3, zz, 0.42, GOLD)
    for sx in (-1, 1):
        k.box((sx * 21, 0, 8), (8, 18, 20), SAND)
        chhatri(k, sx * 21, 0, 18, 1.4, MARBLE, GOLD)
    return k


def k_gate_torana():
    k = Kit()
    k.box((0, 0, -2), (30, 10, 4), SAND)
    k.torana(0, 0, 0, 14, 20, SAND, 3, 3.0)
    k.box((0, 0, 20 * 1.2), (20, 3.4, 1.0), GOLD)
    for sx in (-1, 1):
        k.box((sx * 12, 0, 9), (8, 10, 18), SAND)
        chhatri(k, sx * 12, 0, 18, 1.3, MARBLE, GOLD)
    return k


def k_terrace_wall():
    """20 m retaining-wall segment of the city terraces (top at z=0, 28 m deep) with marble coping, balustrade,
    buttresses and a blind-arcade band so the tall acropolis face reads at distance."""
    k = Kit()
    k.box((0, 1.2, -14), (20, 2.4, 28), SAND)
    for sx in (-7.5, 0, 7.5):
        k.box((sx, -0.25, -14), (1.6, 1.0, 28), SAND)
    for sx in (-3.75, 3.75):
        k.box((sx, -0.02, -8.0), (3.2, 0.3, 4.2), RED)       # shaded niches
        k.box((sx, -0.08, -5.75), (3.8, 0.4, 0.3), MARBLE)
    k.box((0, -0.3, -11.0), (20.0, 0.6, 0.5), MARBLE)
    k.box((0, 1.0, -0.4), (20.2, 2.9, 0.8), MARBLE)
    k.box((0, -0.5, -3.0), (20.0, 0.25, 0.4), GOLD)
    k.balustrade((-10, 0.4), (10, 0.4), 0.0, 1.1, MARBLE, 0.55)
    return k


def k_fill(x0, x1, y0, y1, top, m=GROUND):
    k = Kit()
    k.box(((x0 + x1) / 2, (y0 + y1) / 2, top - 15), (x1 - x0, y1 - y0, 30), m)
    return k


def k_grand_stair(rise):
    """Avenue stair up one terrace: solid flight, marble side walls, lamp pillars at the top."""
    k = Kit()
    run = 0.5
    n = int(round(rise / 0.3))
    r = rise / n
    solid_stairs(k, 0, 0, -rise, 14, n, r, run, MARBLE, -1)
    L = n * run
    for sx in (-1, 1):
        for i in range(n):
            h = (i + 1) * r + 1.0
            k.box((sx * 7.8, -(n - i - 0.5) * run, -rise + h / 2), (1.6, run, h), SAND)
        k.box((sx * 7.8, 0.6, 0.6), (2.0, 2.0, 1.2), MARBLE)
        k.lathe([(0.45, 0), (0.35, 4.0), (0.8, 4.3), (0.15, 5.0)], (sx * 7.8, 0.6, 1.2), MARBLE, 12)
        k.kalash(sx * 7.8, 0.6, 6.2, 0.45, GOLD)
    k.box((0, -L - 1.0, -rise + 0.1), (16, 2, 0.2), MARBLE)
    return k


def k_street():
    """Paved avenue strip, 100 m long, with kerbs."""
    k = Kit()
    k.box((0, 0, 0.06), (16, 100, 0.12), SAND)
    for sx in (-1, 1):
        k.box((sx * 8.4, 0, 0.15), (0.8, 100, 0.3), MARBLE)
    return k


def k_street_torana():
    k = Kit()
    k.torana(0, 0, 0, 18, 13, SAND, 3, 1.2)
    k.box((0, 0, 13 * 1.13), (6, 0.6, 1.0), GOLD)
    for sx in (-1, 1):
        k.kalash(sx * 9, 0, 13 * 0.995, 0.5, GOLD)
    return k


def k_stall(seed):
    """Market stall: four posts, cloth canopy with a scalloped valance, goods on a low counter."""
    r = random.Random(seed)
    k = Kit()
    cloth = (SAFF, RED, BLUE, SILK)[seed % 4]
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box((sx * 1.9, sy * 1.2, 1.35), (0.12, 0.12, 2.7), WOOD)
    k.box((0, 0, 2.75), (4.3, 2.9, 0.08), cloth)
    for i in range(9):
        k.box((-2.0 + i * 0.5, -1.47, 2.55), (0.42, 0.04, 0.38 if i % 2 else 0.26), cloth)
    k.box((0, 0.2, 0.4), (3.6, 1.6, 0.8), WOOD)
    for i in range(7):
        x = -1.5 + i * 0.5
        if r.random() < 0.5:
            k.lathe([(0.12, 0), (0.22, 0.15), (0.18, 0.34), (0.08, 0.42), (0.1, 0.48)], (x, r.uniform(-0.2, 0.6), 0.8), TERRA, 10)
        else:
            k.cyl((x, r.uniform(-0.2, 0.6), 0.92), 0.22, 0.18, 0.24, (PLASTER, SAND)[i % 2], 10)
            for _ in range(4):
                k.blob((x + r.uniform(-0.1, 0.1), r.uniform(-0.2, 0.6), 1.08), 0.08, (SAFF, RED, GRASS)[r.randrange(3)], 1, 0.1, 1.0, r)
    return k


def k_awning(seed):
    """Cloth sunshade projecting from a house front (3.5 m above the street)."""
    k = Kit()
    cloth = (SAFF, RED, SILK, BLUE)[seed % 4]
    k.box((0, -1.1, 3.5), (5.0, 2.2, 0.06), cloth)
    for i in range(10):
        k.box((-2.25 + i * 0.5, -2.2, 3.32), (0.44, 0.04, 0.32 if i % 2 else 0.22), cloth)
    for sx in (-1, 1):
        k.limb((sx * 2.4, -2.15, 0.0), (sx * 2.4, -2.15, 3.5), 0.05, 0.04, WOOD, 6)
    return k


def k_banner_pole(seed):
    k = Kit()
    k.lathe([(0.14, 0), (0.1, 11.0)], (0, 0, 0), WOOD, 8)
    k.box((0, 0, 0.3), (0.8, 0.8, 0.6), SAND)
    k.kalash(0, 0, 11.0, 0.3, GOLD)
    k.box((0, 0, 10.2), (1.6, 0.08, 0.08), GOLD)
    cloth = (SAFF, RED)[seed % 2]
    k.box((0, 0, 7.4), (1.4, 0.04, 5.5), cloth)
    for i in range(3):
        k.box((-0.47 + i * 0.47, 0, 4.4), (0.3, 0.05, 0.5), GOLD)
    return k


def k_lamp_pillar():
    k = Kit()
    k.box((0, 0, 0.4), (1.4, 1.4, 0.8), SAND)
    k.lathe([(0.32, 0), (0.24, 6.0)], (0, 0, 0.8), SAND, 8)
    for f in range(5):
        k.box((0, 0, 1.8 + f * 1.0), (1.2, 0.12, 0.06), BRONZE)
        k.box((0, 0, 1.8 + f * 1.0), (0.12, 1.2, 0.06), BRONZE)
    k.lathe([(0.1, 0), (0.6, 0.3), (0.7, 0.45)], (0, 0, 6.8), BRONZE, 12)
    k.blob((0, 0, 7.4), 0.28, FLAME, 1, 0.1, 1.6)
    return k


def house_kit(rng, w, d, h, wallm, roof_style, trim=GOLD):
    k = Kit()
    k.box((0, 0, h / 2 - 0.5), (w, d, h + 1.0), wallm)
    k.box((0, 0, 0.5), (w + 0.4, d + 0.4, 1.0), SAND)
    floors = max(1, int(h / 3.8))
    for f in range(floors):
        fz = (f + 0.55) * h / floors
        nwin = max(1, int(w / 3.2))
        for j in range(nwin):
            px = -w / 2 + (j + 0.5) * w / nwin
            k.box((px, -d / 2 - 0.02, fz), (min(1.1, w / nwin * 0.45), 0.2, h / floors * 0.42), WOOD)
        k.box((0, -d / 2 - 0.15, (f + 1) * h / floors - 0.2), (w, 0.5, 0.18), SAND if wallm != SAND else PLASTER)
    k.box((0, -d / 2 - 0.05, 1.4), (1.6, 0.2, 2.6), WOOD)
    # jharokha balcony on the front
    if w > 7 and h > 6:
        bx = (rng.random() - 0.5) * w * 0.3
        bz = h * 0.62
        k.box((bx, -d / 2 - 0.7, bz), (2.6, 1.4, 1.4), wallm)
        k.box((bx, -d / 2 - 0.7, bz + 1.4), (2.0, 1.0, 1.4), WOOD)
        k.box((bx, -d / 2 - 0.7, bz + 2.2), (3.0, 1.8, 0.25), wallm)
        k.dome(bx, -d / 2 - 0.7, bz + 2.3, 0.9, trim if roof_style == 0 else wallm, 6)
    k.box((0, 0, h + 0.15), (w + 0.5, d + 0.5, 0.3), wallm)
    if roof_style == 1:
        pyramid(k, (0, 0, h + 0.3), min(w, d) * 0.98, min(w, d) * 0.45, TERRA)
    elif roof_style == 2:
        chhatri(k, w * 0.2, d * 0.15, h + 0.3, 0.7, wallm, trim)
        for sx in (-1, 1):
            k.box((sx * (w / 2), 0, h + 0.8), (0.4, d, 1.0), wallm)
        k.box((0, -d / 2, h + 0.8), (w, 0.4, 1.0), wallm)
    elif roof_style == 3:
        k.box((0, d * 0.15, h + 1.8), (w * 0.55, d * 0.55, 3.0), wallm)
        pyramid(k, (0, d * 0.15, h + 3.3), min(w, d) * 0.55, 2.2, TERRA)
    else:
        n = int(w / 1.4)
        for i in range(0, n, 2):
            k.box((-w / 2 + (i + 0.5) * w / n, -d / 2 - 0.1, h + 0.7), (w / n * 0.8, 0.4, 0.8), wallm)
    return k


def k_temple(sw, sh, m, cap=GOLD):
    k = Kit()
    for t in range(3):
        s = sw * (2.4 - t * 0.35)
        k.box((0, 0, t * 1.6 + 0.8 - 1.6), (s, s * 1.25, 1.6), SAND if m == MARBLE else m)
    base = 3.2
    k.box((0, 0, base + sw * 0.4), (sw * 1.1, sw * 1.1, sw * 0.8), m)
    k.shikhara(0, 0, base + sw * 0.8, sw, sh, m, tiers=11, cap=cap)
    # mandapa porch with pyramidal roof
    my = -sw * 1.05
    for sx in (-1, 1):
        for sy in (0, 1):
            k.box((sx * sw * 0.42, my + sy * sw * 0.5 - sw * 0.25, base + sw * 0.3), (0.7, 0.7, sw * 0.6), m)
    k.box((0, my, base + sw * 0.63), (sw * 1.05, sw * 0.95, 0.5), m)
    for i in range(4):
        s = sw * (1.0 - i * 0.2)
        k.box((0, my, base + sw * 0.63 + 0.5 + i * 0.7), (s, s * 0.9, 0.7), m)
    k.kalash(0, my, base + sw * 0.63 + 3.3, 0.5, cap)
    solid_stairs(k, 0, my - sw * 0.5, 0, sw * 0.5, int(base / 0.3), base / int(base / 0.3), 0.4, SAND if m == MARBLE else m, -1)
    # flag
    k.box((0, 0, base + sw * 0.8 + sh + sw * 0.45 + 2.5), (0.12, 0.12, 5), WOOD)
    k.box((1.3, 0, base + sw * 0.8 + sh + sw * 0.45 + 4.2), (2.4, 0.05, 1.4), SAFF)
    return k


def k_palace_main():
    """Kuru royal palace: marble prasada of three storeys with colonnades, chhatris, gold domes and a central tower."""
    k = Kit()
    # plinth + front stair
    k.box((0, 0, 3), (156, 96, 6), MARBLE)
    k.box((0, -48.2, 5.6), (156, 0.4, 0.4), GOLD)
    solid_stairs(k, 0, -48, 0, 44, 20, 0.3, 0.6, MARBLE, -1)
    # ground storey: core + front and side colonnades
    k.box((0, 6, 13.5), (132, 72, 15), MARBLE)
    for i in range(17):
        x = -64 + i * 8
        k.column(x, -38, 6, 10.8, 0.75, MARBLE, GOLD)
    for j in range(8):
        for sx in (-1, 1):
            k.column(sx * 72, -30 + j * 9, 6, 10.8, 0.75, MARBLE, GOLD)
    k.box((0, -38, 20.6), (140, 4.2, 1.2), MARBLE)
    for sx in (-1, 1):
        k.box((sx * 72, 2, 20.6), (4.2, 74, 1.2), MARBLE)
    k.box((0, 0, 21.5), (150, 84, 0.6), MARBLE)  # chhajja eave
    k.box((0, 0, 21.1), (151, 85, 0.2), GOLD)
    for x in range(-60, 61, 6):
        k.box((x, -37.2, 15.0), (2.0, 0.4, 7.0), WOOD)  # shaded doorways behind colonnade
    # second storey
    k.box((0, 8, 27), (104, 56, 11), MARBLE)
    for j in range(13):
        x = -48 + j * 8
        k.box((x, -20.2, 27), (2.4, 0.4, 4.4), WOOD)
        k.box((x, -20.9, 25.0), (3.6, 1.6, 0.4), MARBLE)
        k.box((x, -20.9, 29.8), (3.8, 1.8, 0.3), MARBLE)
    k.box((0, 8, 32.8), (110, 62, 0.6), MARBLE)
    k.box((0, 8, 32.45), (111, 63, 0.15), GOLD)
    k.balustrade((-54, -22.5), (54, -22.5), 22.0, 1.1, MARBLE, 0.7)
    # third storey + central tower
    k.box((0, 10, 37.5), (64, 38, 9), MARBLE)
    for j in range(7):
        k.box((-24 + j * 8, -9.2, 37.5), (2.0, 0.4, 4.0), WOOD)
    k.box((0, 10, 42.3), (70, 44, 0.6), MARBLE)
    k.box((0, 10, 42.0), (71, 45, 0.15), GOLD)
    k.shikhara(0, 10, 42.6, 26, 44, MARBLE, tiers=12, cap=GOLD)
    # chhatris and domes
    for sx in (-1, 1):
        for sy in (-1, 1):
            chhatri(k, sx * 62, sy * 34 + 2, 22.0, 2.0, MARBLE, GOLD)
            chhatri(k, sx * 44, sy * 22 + 8, 33.1, 1.6, MARBLE, GOLD)
            k.dome(sx * 26, 10 + sy * 13, 42.6, 4.2, GOLD, 12)
    for sx in (-1, 1):
        k.dome(sx * 30, -10, 33.1, 3.6, GOLD, 10)
        chhatri(k, sx * 16, -16, 33.1, 1.2, MARBLE, GOLD)
    # banners on the tower
    for sx in (-1, 1):
        k.box((sx * 9, -2, 52 + 9), (0.2, 0.2, 12), GOLD)
        k.box((sx * 9 + sx * 1.8, -2, 52 + 13.2), (3.6, 0.08, 2.2), SAFF)
    return k


def k_palace_wing():
    k = Kit()
    k.box((0, 0, 2), (74, 44, 4), MARBLE)
    k.box((0, 3, 10), (64, 34, 12), MARBLE)
    for i in range(9):
        k.column(-32 + i * 8, -18, 4, 7.6, 0.6, MARBLE, GOLD)
    k.box((0, -18, 15.5), (70, 3.4, 1.0), MARBLE)
    k.box((0, 0, 16.3), (72, 44, 0.5), MARBLE)
    k.box((0, 0, 16.05), (72.5, 44.5, 0.15), GOLD)
    k.box((0, 4, 20.5), (40, 22, 8), MARBLE)
    for j in range(5):
        k.box((-16 + j * 8, -7.2, 20.5), (1.8, 0.4, 3.6), WOOD)
    k.box((0, 4, 24.7), (44, 26, 0.5), MARBLE)
    k.dome(0, 4, 25.0, 8, GOLD, 12)
    for sx in (-1, 1):
        for sy in (-1, 1):
            chhatri(k, sx * 30, sy * 16, 16.6, 1.4, MARBLE, GOLD)
            chhatri(k, sx * 17, 4 + sy * 9, 25.0, 1.0, MARBLE, GOLD)
    return k


def k_palace_gate():
    k = Kit()
    k.torana(0, 0, 0, 16, 18, MARBLE, 3, 2.4)
    k.box((0, 0, 18 * 1.18), (12, 2.6, 1.0), GOLD)
    k.kalash(0, 0, 18 * 1.21, 0.8, GOLD)
    for sx in (-1, 1):
        k.box((sx * 14, 0, 6), (8, 8, 12), MARBLE)
        k.box((sx * 14, 0, 12.2), (9, 9, 0.4), GOLD)
        chhatri(k, sx * 14, 0, 12.4, 1.5, MARBLE, GOLD)
    return k


def k_court_tank():
    """Stepped lotus tank with a fountain pavilion in the palace forecourt."""
    k = Kit()
    for i in range(4):
        s = 46 - i * 5
        k.box((0, 0, -0.4 * i - 0.2), (s, s * 0.6, 0.4), MARBLE)
    k.plane((0, 0, -1.4), 30, 16, WATER)
    k.box((0, 0, -1.8), (30, 16, 0.6), SAND)
    chhatri(k, 0, 0, -1.4, 1.6, MARBLE, GOLD)
    rng = random.Random(3)
    for _ in range(18):
        k.blob((rng.uniform(-13, 13), rng.uniform(-6.5, 6.5), -1.35), rng.uniform(0.5, 0.9), FOLIAGE, 1, 0.2, 0.15, rng)
    for _ in range(8):
        k.blob((rng.uniform(-12, 12), rng.uniform(-6, 6), -1.1), 0.3, PINK, 1, 0.2, 0.8, rng)
    return k


def k_garden_pavilion():
    k = Kit()
    k.box((0, 0, 0.6), (12, 12, 1.2), MARBLE)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.column(sx * 4.6, sy * 4.6, 1.2, 4.0, 0.4, MARBLE, GOLD)
    k.box((0, 0, 8.6), (13, 13, 0.6), MARBLE)
    k.dome(0, 0, 8.9, 4.5, GOLD, 12)
    return k


def k_tree(seed, hmin, hmax, flowering=False, banyan=False):
    r = random.Random(seed)
    k = Kit()
    h = r.uniform(hmin, hmax)
    tree(k, 0, 0, 0, h, r, r.uniform(0.9, 1.2), FOLIAGE, banyan)
    if flowering:
        for _ in range(22):
            a = r.uniform(0, 2 * math.pi)
            d = r.uniform(0.2, 0.55) * h
            k.blob((math.cos(a) * d * 0.8, math.sin(a) * d * 0.8, h * r.uniform(0.6, 1.0)), h * r.uniform(0.06, 0.1), BLOSSOM, 1, 0.3, 0.8, r)
    return k


def k_palm(seed):
    r = random.Random(seed)
    k = Kit()
    h = r.uniform(13, 18)
    lean = r.uniform(-1.5, 1.5)
    pts = [Vector((lean * (i / 4) ** 2, 0, h * i / 4)) for i in range(5)]
    for a, b in zip(pts, pts[1:]):
        k.limb(a, b, 0.32, 0.26, BARK, 7)
    top = pts[-1]
    for i in range(11):
        a = 2 * math.pi * i / 11
        mid = top + Vector((math.cos(a) * 2.6, math.sin(a) * 2.6, 1.0))
        tip = top + Vector((math.cos(a) * 4.8, math.sin(a) * 4.8, -1.4))
        k.limb(top, mid, 0.35, 0.3, FOLIAGE, 4)
        k.limb(mid, tip, 0.3, 0.06, FOLIAGE, 4)
    k.blob(top, 0.6, BARK, 1, 0.1, 1.0, r)
    return k


def k_bush(seed):
    r = random.Random(seed)
    k = Kit()
    for _ in range(7):
        k.blob((r.uniform(-2.5, 2.5), r.uniform(-2.5, 2.5), 0.5), r.uniform(0.7, 1.3), FOLIAGE, 1, 0.3, 0.7, r)
    for _ in range(4):
        k.blob((r.uniform(-2, 2), r.uniform(-2, 2), 1.2), 0.35, BLOSSOM if seed % 2 else PINK, 1, 0.3, 0.8, r)
    return k


def k_boat_small():
    k = Kit()
    hull(k, 11, 2.6, 1.1, WOOD, 1.2)
    k.box((1.5, 0, 1.6), (3.2, 2.2, 1.2), SAFF)
    k.box((1.5, 0, 2.3), (3.6, 2.6, 0.12), WOOD)
    return k


def k_barge():
    k = Kit()
    hull(k, 26, 6.0, 2.0, WOOD, 2.4)
    k.box((0, 0, 2.2), (6, 4.4, 0.3), GOLD)
    k.box((0, 0, 9.0), (0.35, 0.35, 14), WOOD)
    k.box((0, 0.2, 10.5), (9.0, 0.12, 8.5), SAFF)
    k.box((-6, 0, 3.4), (5, 4.6, 2.2), RED)
    k.box((-6, 0, 4.6), (5.6, 5.2, 0.25), GOLD)
    return k


def k_fg_parapet(mirror=False):
    """Foreground carved parapet corner with a terracotta pot of marigolds (frames the bottom of the river view)."""
    k = Kit()
    sgn = -1 if mirror else 1
    r = random.Random(11)
    k.box((0, 0, 0.1), (3.2, 0.9, 0.2), MARBLE)
    k.box((0, 0, 0.75), (3.0, 0.7, 1.1), MARBLE)
    for i in range(5):
        x = -1.2 + i * 0.6
        k.box((x, -0.36, 0.75), (0.34, 0.06, 0.7), GOLD if i % 2 else BLUE)
        k.lathe([(0.12, 0), (0.18, 0.25), (0.1, 0.5)], (x, -0.4, 0.45), MARBLE, 8)
    k.box((0, 0, 1.36), (3.3, 0.95, 0.14), MARBLE)
    k.box((0, -0.48, 1.3), (3.3, 0.03, 0.05), GOLD)
    k.lathe([(0.28, 0), (0.42, 0.22), (0.36, 0.5), (0.44, 0.58)], (0.6 * sgn, 0, 1.43), TERRA, 14)
    for _ in range(8):
        k.blob((0.6 * sgn + r.uniform(-0.3, 0.3), r.uniform(-0.25, 0.25), 2.05 + r.uniform(0, 0.25)), r.uniform(0.14, 0.22), FOLIAGE, 1, 0.3, 0.9, r)
    for _ in range(9):
        k.blob((0.6 * sgn + r.uniform(-0.38, 0.38), r.uniform(-0.3, 0.3), 2.2 + r.uniform(0, 0.25)), 0.09, SAFF, 1, 0.2, 1.0, r)
    return k


def k_fg_chhatri():
    """Large riverside pavilion on a stepped plinth, seen as a near silhouette at the frame edge."""
    k = Kit()
    for i in range(4):
        s = 16 - i * 1.6
        k.box((0, 0, -4 + i * 1.5 + 0.75), (s, s, 1.5), SAND)
    z = 2.0
    for sx in (-1, 1):
        for sy in (-1, 1):
            column_ornate(k, sx * 4.2, sy * 4.2, z, 6.0, 0.5, SAND, GOLD, RED)
    k.box((0, 0, z + 9.0), (11.5, 11.5, 0.8), SAND)
    k.box((0, 0, z + 9.6), (13.5, 13.5, 0.35), SAND)
    for sx in (-1, 1):
        arch(k, (0, sx * 4.2, z + 5.6), 7.4, 2.0, 0.3, 0.6, SAND, "X", 14)
        arch(k, (sx * 4.2, 0, z + 5.6), 7.4, 2.0, 0.3, 0.6, SAND, "Y", 14)
    k.box((0, 0, z + 10.4), (10.5, 10.5, 1.2), SAND)
    k.dome(0, 0, z + 11.0, 4.6, SAND, 12)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.lathe([(0.7, 0), (0.7, 1.4), (0.9, 1.6), (0.05, 3.0)], (sx * 5.2, sy * 5.2, z + 9.8), SAND, 8)
    return k


def k_fg_branch():
    """Flowering kadamba branch hanging into the top-right of the river view."""
    r = random.Random(5)
    k = Kit()
    pts = [Vector((0, 0, 0)), Vector((-2.5, 0.5, -0.6)), Vector((-4.6, 0.8, -1.6)), Vector((-6.0, 1.2, -2.8))]
    for a, b in zip(pts, pts[1:]):
        k.limb(a, b, 0.14, 0.09, BARK, 6)
    for p in pts[1:]:
        for _ in range(9):
            c = p + Vector((r.uniform(-0.8, 0.8), r.uniform(-0.6, 0.6), r.uniform(-0.6, 0.4)))
            k.blob(c, r.uniform(0.25, 0.42), FOLIAGE, 2, 0.25, 0.45, r)
        for _ in range(3):
            c = p + Vector((r.uniform(-0.8, 0.8), r.uniform(-0.6, 0.6), r.uniform(-0.8, 0.2)))
            k.blob(c, 0.14, BLOSSOM, 2, 0.08, 1.0, r)
    return k


# ================================================================= SABHA kit pieces (local origin = hall centre floor)
HX, HY, HH = 20.0, 34.0, 16.0   # half width, half length, height
WIN_Y = [-24, -15, -6, 3, 12, 21]
WIN_Z0, WIN_Z1, WIN_W = 6.5, 12.0, 4.4


def k_sabha_shell():
    k = Kit()
    k.box((0, 0, -0.5), (2 * HX + 6, 2 * HY + 6, 1.0), MARBLE)
    # floor inlay: lapis and gold border lines
    for sx in (-1, 1):
        k.box((sx * 7.9, -2, 0.012), (0.25, 60, 0.02), GOLD)
    for i in range(10):
        k.box((0, -28 + i * 6, 0.011), (40, 0.15, 0.02), BLUE)
    t = 2.0
    for sx in (-1, 1):
        x = sx * (HX + t / 2)
        k.box((x, 0, WIN_Z0 / 2), (t, 2 * HY + 2 * t, WIN_Z0), MARBLE)
        k.box((x, 0, (WIN_Z1 + HH) / 2), (t, 2 * HY + 2 * t, HH - WIN_Z1), MARBLE)
        edges = [-HY - t] + sum([[wy - WIN_W / 2, wy + WIN_W / 2] for wy in WIN_Y], []) + [HY + t]
        for a, b in zip(edges[0::2], edges[1::2]):
            k.box((x, (a + b) / 2, (WIN_Z0 + WIN_Z1) / 2), (t, b - a, WIN_Z1 - WIN_Z0), MARBLE)
        # inner pilasters and gold dado
        for py in [wy + 4.5 for wy in WIN_Y] + [WIN_Y[0] - 4.5]:
            k.box((sx * (HX - 0.3), py, HH / 2), (0.6, 1.2, HH), MARBLE)
        k.box((sx * (HX - 0.05), 0, 1.2), (0.1, 2 * HY, 0.25), GOLD)
        k.box((sx * (HX - 0.05), 0, 3.0), (0.1, 2 * HY, 2.8), BLUE)
        k.box((sx * (HX - 0.1), 0, 4.5), (0.12, 2 * HY, 0.2), GOLD)
    # south wall with the great door, north wall with the throne backdrop
    for sy, door in ((-1, True), (1, False)):
        y = sy * (HY + t / 2)
        if door:
            k.box((-12.5, y, HH / 2), (17, t, HH), MARBLE)
            k.box((12.5, y, HH / 2), (17, t, HH), MARBLE)
            k.box((0, y, (9 + HH) / 2), (8.2, t, HH - 9), MARBLE)
        else:
            k.box((0, y, HH / 2), (2 * HX + 2 * t, t, HH), MARBLE)
    # throne backdrop: lapis panel, gold sunburst
    k.box((0, HY - 0.15, 8), (16, 0.3, 12), BLUE)
    k.box((0, HY - 0.35, 8), (16.6, 0.15, 12.6), GOLD)
    k.box((0, HY - 0.4, 8), (15.6, 0.12, 11.6), BLUE)
    k.cyl((0, HY - 0.6, 8.8), 3.2, 3.2, 0.2, GOLD, 32, Matrix.Rotation(math.pi / 2, 4, "X"))
    for i in range(24):
        a = 2 * math.pi * i / 24
        k.box((math.cos(a) * 4.4, HY - 0.6, 8.8 + math.sin(a) * 4.4), (0.35, 0.15, 2.0), GOLD, 0)
    # roof slab and coffered ceiling
    k.box((0, 0, HH + 1.0), (2 * HX + 6, 2 * HY + 6, 2.0), MARBLE)
    k.box((0, 0, HH - 0.05), (2 * HX, 2 * HY, 0.1), BLUE)
    for i in range(-3, 4):
        k.box((i * 6.6, 0, HH - 0.35), (0.5, 2 * HY, 0.6), GOLD)
    for j in range(-5, 6):
        k.box((0, j * 6.0 + 1, HH - 0.35), (2 * HX, 0.5, 0.6), GOLD)
    return k


def _bar_yz(k, a, b, t, depth, m):
    """Square bar between two points in the local Y-Z plane (window lattice), depth along X."""
    a, b = Vector(a), Vector(b)
    d = b - a
    ang = math.atan2(d.z, d.y)
    c = (a + b) / 2
    mat = (Matrix.Translation(c) @ Matrix.Rotation(ang, 4, "X") @ Matrix.Diagonal((depth, d.length, t, 1)))
    k._paint(bmesh.ops.create_cube(k.bm, size=1, matrix=mat)["verts"], m)


def k_sabha_jali():
    """Pierced marble jali (fits a 4.4 x 5.5 m opening): diamond lattice clipped to the opening, gold rosettes at
    the crossings, a cusped arch head and a marble frame."""
    k = Kit()
    w, h = WIN_W, WIN_Z1 - WIN_Z0
    y0, y1, z0, z1 = -w / 2, w / 2, 0.0, h * 0.82        # lattice field below the arch head
    step = 0.62
    for sgn in (1, -1):
        c = -(w + h)
        while c < w + h:
            pts = []
            # line: z - z0 = sgn * (y - y0) + c ; clip to the field rectangle
            for y in (y0, y1):
                z = z0 + sgn * (y - y0) + c
                if z0 <= z <= z1:
                    pts.append((0, y, z))
            for z in (z0, z1):
                y = y0 + (z - z0 - c) * sgn
                if y0 < y < y1:
                    pts.append((0, y, z))
            if len(pts) >= 2:
                a, b = pts[0], pts[1]
                if (Vector(a) - Vector(b)).length > 0.2:
                    _bar_yz(k, a, b, 0.07, 0.12, MARBLE)
            c += step
    for i in range(6):           # rosettes on the centre column of crossings
        k.box((0, 0, z0 + step * 0.5 * (2 * i + 1)), (0.16, 0.18, 0.18), GOLD)
    # cusped arch head: stepped corbels closing the top of the opening
    for j in range(4):
        r = (w / 2) * (1 - j / 4)
        zz = z1 + j * (h - z1) / 4
        for sy in (-1, 1):
            k.box((0, sy * (w / 2 - (w / 2 - r) / 2 - 0.05), zz + (h - z1) / 8), (0.2, w / 2 - r + 0.3, (h - z1) / 4), MARBLE)
    k.box((0, 0, z1), (0.2, w, 0.1), GOLD)
    for sy in (-1, 1):
        k.box((0, sy * (w / 2 - 0.12), h / 2), (0.4, 0.24, h), MARBLE)
    k.box((0, 0, 0.12), (0.4, w, 0.24), MARBLE)
    k.box((0, 0, h - 0.12), (0.4, w, 0.24), MARBLE)
    k.box((0.25, 0, -0.15), (0.6, w + 0.6, 0.3), GOLD)
    return k


def k_sabha_column():
    k = Kit()
    top = column_ornate(k, 0, 0, 0, 9.4, 0.5, MARBLE, GOLD, BLUE)
    k.box((0, 0, (top + HH - 0.65) / 2), (1.1, 1.1, HH - 0.65 - top), MARBLE)
    return k


def k_sabha_arch():
    """Crystal arch between two nave pillars (6 m bays), gold-edged."""
    k = Kit()
    arch(k, (0, 0, 9.8), 4.9, 2.4, 0.55, 0.5, CRYSTAL, "Y", 18)
    arch(k, (0, 0, 9.8), 6.0, 2.95, 0.12, 0.56, GOLD, "Y", 18)
    k.box((0, 0, 13.05), (0.6, 6.0, 0.3), GOLD)
    k.box((0, 0, 13.5), (0.7, 6.0, 0.6), MARBLE)
    return k


def k_sabha_dais():
    k = Kit()
    for i, (w, d) in enumerate(((26, 13), (20, 10), (13, 7))):
        k.box((0, 6.5 - d / 2 + (0 if i == 0 else 0), 0.3 + i * 0.6), (w, d, 0.6), MARBLE)
        k.box((0, 6.5 - d - 0.02, 0.58 + i * 0.6), (w, 0.06, 0.06), GOLD)
    k.box((0, 6.5 - 13, 0.6), (8, 0.05, 0.02), GOLD)
    # carpet runner up the steps
    for y0, y1, z in ((-6.5, -3.5, 0.6), (-3.5, -0.5, 1.2), (-0.5, 6.0, 1.8)):
        k.box((0, (y0 + y1) / 2, z + 0.02), (4, y1 - y0, 0.04), CARPET)
    return k


def k_sabha_throne():
    k = Kit()
    k.box((0, 0, 0.35), (3.4, 2.4, 0.7), GOLD)
    k.box((0, 0, 0.8), (3.0, 2.0, 0.2), ENAMEL)
    k.box((0, -0.1, 1.05), (2.6, 1.7, 0.3), SILK)
    k.box((0, 0.95, 2.2), (3.0, 0.4, 2.8), GOLD)
    k.box((0, 0.8, 2.0), (2.5, 0.12, 2.2), ENAMEL)
    k.box((0, 0.72, 1.7), (2.2, 0.2, 1.1), SILK)
    for sx in (-1, 1):
        k.box((sx * 1.55, 0, 1.35), (0.35, 2.2, 0.9), GOLD)
        k.blob((sx * 1.55, -1.05, 2.0), 0.32, GOLD, 2, 0.05, 1.1)
        k.box((sx * 1.55, -1.05, 1.5), (0.4, 0.4, 0.6), GOLD)
    k.cyl((0, 1.05, 4.0), 1.45, 1.45, 0.12, GOLD, 32, Matrix.Rotation(math.pi / 2, 4, "X"))
    k.cyl((0, 1.0, 4.0), 1.1, 1.1, 0.14, ENAMEL, 32, Matrix.Rotation(math.pi / 2, 4, "X"))
    k.cyl((0, 0.95, 4.0), 0.5, 0.5, 0.16, GOLD, 24, Matrix.Rotation(math.pi / 2, 4, "X"))
    k.kalash(0, 0.95, 5.45, 0.35, GOLD)
    # footstool
    k.box((0, -1.8, 0.2), (1.6, 0.8, 0.4), GOLD)
    k.box((0, -1.8, 0.45), (1.4, 0.6, 0.1), SILK)
    return k


def k_sabha_canopy():
    k = Kit()
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.lathe([(0.16, 0), (0.12, 6.4)], (sx * 2.6, sy * 2.2, 0), GOLD, 12)
            k.lathe([(0.28, 0), (0.28, 0.3)], (sx * 2.6, sy * 2.2, 0), GOLD, 12)
    k.box((0, 0, 6.5), (5.8, 5.0, 0.3), GOLD)
    k.lathe([(3.4, 0), (3.5, 0.2), (3.15, 0.9), (2.2, 1.6), (1.0, 2.1), (0.15, 2.3)], (0, 0, 6.65), SILK, 32)
    k.lathe([(3.55, 0), (3.55, 0.25)], (0, 0, 6.55), GOLD, 32)
    for i in range(32):
        a = 2 * math.pi * i / 32
        k.box((3.52 * math.cos(a), 3.52 * math.sin(a), 6.25), (0.12, 0.12, 0.55), GOLD, a)
    k.kalash(0, 0, 8.9, 0.5, GOLD)
    return k


def k_sabha_tier():
    """Stepped courtiers' platform, 6 m long bay: three tiers rising toward the wall (+X)."""
    k = Kit()
    for i in range(3):
        k.box(((i * 3.0 + 9.0) / 2, 0, (i + 1) * 0.3), (9.0 - i * 3.0, 6.0, (i + 1) * 0.6), MARBLE)
        k.box((i * 3.0 - 0.01, 0, (i + 1) * 0.6 - 0.03), (0.06, 6.0, 0.06), GOLD)
    return k


def k_sabha_seat():
    """One row bay of courtiers' seats: low gilded bench, cushions and bolsters."""
    k = Kit()
    r = random.Random(4)
    k.box((0, 0, 0.25), (1.5, 4.4, 0.5), WOOD)
    k.box((0, 0, 0.47), (1.56, 4.46, 0.06), GOLD)
    for j in range(3):
        y = -1.4 + j * 1.4
        m = (SILK, SAFF, MALA)[j % 3]
        k.box((0, y, 0.62), (1.3, 1.25, 0.24), m)
        k.cyl((0.55, y, 0.82), 0.2, 0.2, 1.2, m, 10, Matrix.Rotation(math.pi / 2, 4, "X"))
    return k


def k_sabha_chair():
    """Carved seat for the elders (Bhishma, Drona, Vidura) at the front of the tiers."""
    k = Kit()
    k.box((0, 0, 0.3), (1.2, 1.2, 0.6), GOLD)
    k.box((0, 0, 0.7), (1.1, 1.1, 0.2), SILK)
    k.box((0.55, 0, 1.4), (0.15, 1.2, 1.4), GOLD)
    k.box((0.48, 0, 1.3), (0.06, 0.9, 1.0), ENAMEL)
    for sy in (-1, 1):
        k.box((0, sy * 0.55, 0.95), (1.1, 0.12, 0.5), GOLD)
    return k


def k_sabha_carpet():
    k = Kit()
    k.box((0, 0, 0.02), (7.0, 54, 0.04), CARPET)
    for sx in (-1, 1):
        k.box((sx * 3.3, 0, 0.045), (0.25, 54, 0.02), GOLD)
    for j in range(18):
        k.box((0, -25.5 + j * 3, 0.045), (1.0, 1.0, 0.02), GOLD, math.pi / 4)
    return k


def k_dice_board():
    """Chaupar cloth on a low gilded platform, with gold dice and two players' cushions."""
    k = Kit()
    k.box((0, 0, 0.15), (5.2, 5.2, 0.3), GOLD)
    k.box((0, 0, 0.32), (4.8, 4.8, 0.04), ENAMEL)
    for rz in (0, math.pi / 2):
        k.box((0, 0, 0.36), (4.6, 1.2, 0.03), SILK, rz)
        for i in range(8):
            if i in (3, 4):
                continue
            for jj in (-1, 0, 1):
                c = -2.0 + i * 0.57
                p = (c, jj * 0.38) if rz == 0 else (jj * 0.38, c)
                if (i + jj) % 2 == 0:
                    k.box((p[0], p[1], 0.38), (0.3, 0.3, 0.02), GOLD)
    k.box((0, 0, 0.4), (1.1, 1.1, 0.06), GOLD)
    for i, (x, y) in enumerate(((0.6, -0.9), (0.9, -0.5), (-0.5, 0.8))):
        k.box((x, y, 0.47), (0.5, 0.12, 0.12), GOLD, 0.3 * i)
    for sx in (-1, 1):
        k.box((sx * 3.6, 0, 0.18), (1.6, 2.2, 0.36), SILK)
        k.cyl((sx * 4.3, 0, 0.5), 0.25, 0.25, 2.0, SAFF, 10, Matrix.Rotation(math.pi / 2, 4, "X"))
    return k


def k_sabha_lamp():
    """Hanging brass lamp: chain from the ceiling, tiered bowl, ghee flames."""
    k = Kit()
    k.cyl((0, 0, HH - 0.6 - 2.5), 0.03, 0.03, 5.0, BRONZE, 6)
    z = HH - 0.6 - 5.0
    k.lathe([(0.05, -0.4), (0.7, -0.1), (0.9, 0.05), (0.95, 0.12)], (0, 0, z), BRONZE, 16)
    for i in range(6):
        a = 2 * math.pi * i / 6
        k.blob((0.82 * math.cos(a), 0.82 * math.sin(a), z + 0.25), 0.08, FLAME, 1, 0.05, 1.8)
    k.blob((0, 0, z + 0.3), 0.12, FLAME, 1, 0.05, 1.8)
    return k


def k_sabha_deepa():
    """Standing lamp-tree (deepa stambha) for the dais."""
    k = Kit()
    k.lathe([(0.7, 0), (0.6, 0.2), (0.2, 0.5), (0.12, 4.4), (0.4, 4.5), (0.05, 4.7)], (0, 0, 0), BRONZE, 16)
    for t, rr in ((1.6, 0.7), (2.6, 0.55), (3.5, 0.4)):
        k.lathe([(0.1, 0), (rr, 0.08), (rr, 0.14)], (0, 0, t), BRONZE, 16)
        for i in range(8):
            a = 2 * math.pi * i / 8
            k.blob((rr * math.cos(a), rr * math.sin(a), t + 0.22), 0.06, FLAME, 1, 0.05, 1.8)
    k.blob((0, 0, 4.85), 0.1, FLAME, 1, 0.05, 2.0)
    return k


def k_mannequin():
    """Faceless scale figure (1.75 m), seated or standing silhouettes only."""
    k = Kit()
    k.cyl((0, 0, 0.45), 0.18, 0.16, 0.9, PLASTER, 10)
    k.cyl((0, 0, 1.2), 0.2, 0.24, 0.6, SAFF, 10)
    k.blob((0, 0, 1.64), 0.12, PLASTER, 2, 0.0, 1.25)
    k.blob((0, 0, 1.74), 0.13, GOLD, 1, 0.0, 0.5)
    return k


def k_mannequin_seated():
    """Faceless seated courtier silhouette (cross-legged), for scale in the Sabha."""
    k = Kit()
    k.box((0, 0, 0.12), (0.62, 0.7, 0.24), SILK)
    k.cyl((0, 0, 0.55), 0.2, 0.24, 0.6, PLASTER, 10)
    k.blob((0, 0, 0.98), 0.12, PLASTER, 2, 0.0, 1.25)
    k.blob((0, 0, 1.08), 0.13, GOLD, 1, 0.0, 0.5)
    return k


# ================================================================= world assembly
class Hastinapur(World):
    def __init__(self):
        super().__init__("Hastinapur", 22)
        self.groups = {}
        self.group = "city"
        self.piece_group = {}

    def use_group(self, g):
        if g not in self.groups:
            c = bpy.data.collections.new(f"HST_{g}")
            bpy.context.scene.collection.children.link(c)
            self.groups[g] = c
        self.col = self.groups[g]
        self.group = g

    def add(self, name, kit):
        self.piece_group[name] = self.group
        me = self.piece(name, kit)
        # smooth curved parts (lathes, domes, foliage) but keep box edges crisp
        me.shade_smooth()
        organic = name.startswith(("tree", "palm", "bush", "fg_branch"))
        me.set_sharp_from_angle(angle=math.radians(89 if organic else 50))
        return me

    def put(self, name, x=0.0, y=0.0, z=0.0, yaw=0.0, s=1.0):
        ob = super().put(name, x, y, z, yaw, s)
        self.layout[-1]["group"] = self.group
        return ob


def build_city(w):
    w.use_group("city")
    r = w.rng

    w.add("river", k_river()); w.put("river")
    w.add("ground_north", k_ground_north()); w.put("ground_north")
    w.add("ground_south", k_ground_south()); w.put("ground_south")
    w.add("far_range_a", k_far_range(5200, 1800, 260, 1.0)); w.put("far_range_a")
    w.add("far_range_b", k_far_range(8500, 2500, 620, 2.7)); w.put("far_range_b")

    # terraces
    w.add("terrace_L1", k_fill(-1400, 1400, Y1, 1500, L1)); w.put("terrace_L1")
    w.add("terrace_L2", k_fill(-1400, 1400, Y2, 1500, L2)); w.put("terrace_L2")
    w.add("terrace_L3", k_fill(-X3, X3, Y3, Y3B, L3, MARBLE)); w.put("terrace_L3")
    w.add("terrace_wall", k_terrace_wall())
    for yy, z in ((Y1, L1), (Y2, L2)):
        for i in range(-34, 35):
            x = i * 20
            if i == 0 or abs(abs(x) - 340) < 5:
                continue
            w.put("terrace_wall", x, yy - 1.2, z)
    for i in range(-13, 14):
        x = i * 20
        if i == 0:
            continue
        w.put("terrace_wall", x, Y3 - 1.2, L3)
    for j in range(14):
        y = Y3 + 10 + j * 20
        for sx in (-1, 1):
            w.put("terrace_wall", sx * (X3 + 1.2), y, L3, sx * 90)
    for i in range(-13, 14):
        w.put("terrace_wall", i * 20, Y3B + 1.2, L3, 180)
    for name, rise in (("stair_L1", L1 - L0), ("stair_L2", L2 - L1), ("stair_L3", L3 - L2)):
        w.add(name, k_grand_stair(rise))
    w.put("stair_L1", 0, Y1 - 1.0, L1)
    w.put("stair_L2", 0, Y2 - 1.0, L2)
    w.put("stair_L3", 0, Y3 - 1.0, L3)
    for sx in (-1, 1):  # side stairs
        w.put("stair_L1", sx * 340, Y1 - 1.0, L1)
        w.put("stair_L2", sx * 340, Y2 - 1.0, L2)

    # river front: embankment, ghats, ghat pavilions
    w.add("embankment", k_embankment())
    for i in range(-14, 15):
        w.put("embankment", i * 100, -60)
    w.add("ghat", k_ghat())
    w.add("ghat_chhatri", k_ghat_chhatri())
    for i, x in enumerate(range(-560, 561, 80)):
        w.put("ghat", x, -82)
        if i % 2 == 0 and abs(x) > 50:
            w.put("ghat_chhatri", x + 26, -74, 0.0)

    # fort
    w.add("fort_wall", k_fort_wall())
    w.add("bastion", k_bastion())
    w.add("gate_gopura", k_gate_gopura())
    w.add("gate_torana", k_gate_torana())
    for i in range(33):  # south (river) wall
        x = -WALL_X + 20 + i * 40
        if abs(x) < 40:
            continue
        w.put("fort_wall", x, WALL_S, 0)
    for i in range(33):  # north wall on L2
        x = -WALL_X + 20 + i * 40
        if abs(x) < 30:
            continue
        w.put("fort_wall", x, WALL_N, L2, 180)
    for j in range(28):  # side walls follow the terraces
        y = WALL_S + 20 + j * 40
        if y > WALL_N - 10:
            break
        for sx in (-1, 1):
            if abs(y - 600) < 25:
                continue
            w.put("fort_wall", sx * WALL_X, y, level(sx * WALL_X, y), sx * 90)
    for x, y in ((-WALL_X, WALL_S), (WALL_X, WALL_S), (-WALL_X, WALL_N), (WALL_X, WALL_N)):
        w.put("bastion", x, y, level(0, y) if y < Y3 else L2)
    for i in range(1, 8):
        x = -WALL_X + i * 165
        if abs(x) < 60:
            continue
        w.put("bastion", x, WALL_S + 4, 0)
        w.put("bastion", x, WALL_N, L2)
    for j in range(1, 7):
        y = WALL_S + j * 157
        for sx in (-1, 1):
            w.put("bastion", sx * WALL_X, y, level(0, y) if not (Y3 <= y <= Y3B) else L2)
    w.put("gate_gopura", 0, WALL_S, 0)
    w.put("gate_torana", 0, WALL_N, L2, 180)
    for sx in (-1, 1):
        w.put("gate_torana", sx * WALL_X, 600, L2, -sx * 90)

    # avenue, street toranas, lamp pillars
    w.add("street", k_street())
    for y0, y1, z in ((-60, Y1 - 15, L0), (Y1, Y2 - 18, L1), (Y2, Y3 - 22, L2)):
        y = y0 + 50
        while y - 50 < y1:
            # the clamped last strip overlaps its neighbour: sink it 3 cm so the coplanar tops do not shadow each other
            w.put("street", 0, min(y, y1 - 50), z - (0.03 if y > y1 - 50 else 0.0))
            y += 100
    w.add("street_torana", k_street_torana())
    for y in (20, 175, 300, 400, 520):
        w.put("street_torana", 0, y, level(0, y))
    w.add("lamp_pillar", k_lamp_pillar())
    for y in range(-30, 640, 30):
        if any(abs(y - e) < 20 for e in (Y1 - 8, Y2 - 8, Y3 - 12)):
            continue
        for sx in (-1, 1):
            w.put("lamp_pillar", sx * 9.6, y, level(0, y))

    # market life on the lower avenue: stalls, awnings on the frontage, banner poles
    for i in range(4):
        w.add(f"stall_{i}", k_stall(i))
        w.add(f"awning_{i}", k_awning(i))
    for i in range(2):
        w.add(f"banner_pole_{i}", k_banner_pole(i))
    for j, y in enumerate([92, 100, 118, 126, 146, 154, 160, 182, 190, 196, 248, 256, 278, 336, 344, 366, 425, 433, 452]):
        for sx in (-1, 1):
            if (j + (sx > 0)) % 3 == 2:
                continue
            w.put(f"stall_{(j * 3 + sx) % 4}", sx * 10.0, y, level(0, y), -sx * 90)
    for y in range(-30, 640, 60):
        for sx in (-1, 1):
            yy = y + 15
            if any(abs(yy - e) < 22 for e in (Y1, Y2, Y3)):
                continue
            w.put(f"banner_pole_{(y // 60 + (sx > 0)) % 2}", sx * 9.3, yy, level(0, yy))

    # palace acropolis
    w.add("palace_main", k_palace_main()); w.put("palace_main", 0, 818, L3, 0, 1.25)
    w.add("palace_wing", k_palace_wing())
    w.put("palace_wing", -190, 760, L3, 0)
    w.put("palace_wing", 190, 760, L3, 0)
    w.add("palace_gate", k_palace_gate()); w.put("palace_gate", 0, Y3 + 6, L3)
    w.add("court_tank", k_court_tank()); w.put("court_tank", 0, 700, L3)
    w.add("garden_pavilion", k_garden_pavilion())
    for x, y in ((-110, 690), (110, 690), (-235, 880), (235, 880)):
        w.put("garden_pavilion", x, y, L3)
    w.add("chhatri_terrace", (lambda: (lambda k: (chhatri(k, 0, 0, 0, 2.2, MARBLE, GOLD), k)[1])(Kit()))())
    for x in (-250, -170, -90, 90, 170, 250):
        w.put("chhatri_terrace", x, Y3 + 6, L3)
    for x in (-600, -440, -200, 200, 440, 600):
        w.put("chhatri_terrace", x, Y2 + 6, L2)
        w.put("chhatri_terrace", x + 40, Y1 + 6, L1)

    # temples
    w.add("temple_marble_L", k_temple(16, 40, MARBLE))
    w.add("temple_sand_M", k_temple(12, 30, SAND))
    w.add("temple_marble_S", k_temple(9, 22, MARBLE))
    temples = [("temple_marble_L", -380, 560, 0), ("temple_marble_L", 400, 580, 0), ("temple_sand_M", -470, 330, 10),
               ("temple_sand_M", 300, 330, -8), ("temple_marble_S", -170, 110, 0), ("temple_marble_S", 200, 140, 0),
               ("temple_sand_M", -560, 110, 0), ("temple_marble_S", 520, 60, 0), ("temple_marble_S", -60, 545, 0),
               ("temple_sand_M", 560, 400, 0)]
    for name, x, y, yaw in temples:
        w.put(name, x, y, level(x, y), yaw)

    # houses
    styles = []
    for i in range(10):
        wm = (PLASTER, SAND, MARBLE, PLASTER, SAND, MARBLE, PLASTER, SAND, PLASTER, MARBLE)[i]
        hw, hd, hh = r.uniform(8, 16), r.uniform(9, 15), r.uniform(6.5, 14)
        w.add(f"house_{i}", house_kit(r, hw, hd, hh, wm, i % 5))
        styles.append((f"house_{i}", hw, hd))

    def clear(x, y):
        if abs(x) < 24:
            return False
        if Y3 - 25 < y < Y3B + 10 and abs(x) < X3 + 15:
            return False
        if any(abs(y - e) < 17 for e in (Y1, Y2)):
            return False
        if abs(abs(x) - 340) < 18 and y < Y2 + 10:
            return False
        if any(math.hypot(x - tx, y - ty) < 46 for _, tx, ty, _ in temples):
            return False
        if abs(x) > WALL_X - 22 or y < WALL_S + 18 or y > WALL_N - 20:
            return False
        if abs((y - 25) % 90 - 45) > 39 and y < Y3:   # cross streets every 90 m
            return False
        return True
    # avenue frontage: continuous rows facing the street
    for sx in (-1, 1):
        y = -40.0
        while y < Y3 - 30:
            name, hw, hd = styles[r.randrange(len(styles))]
            yc = y + hw / 2
            if any(abs(yc - e) < 12 + hw / 2 for e in (Y1, Y2)) or abs((yc - 25) % 90 - 45) > 41:
                y += 6
                continue
            w.put(name, sx * (11.5 + hd / 2), yc, level(0, yc), -sx * 90)
            if r.random() < 0.55 and hw > 7:
                w.put(f"awning_{r.randrange(4)}", sx * 11.5, yc, level(0, yc), -sx * 90)
            y += hw + 0.6
    occ = Occupancy(12.0)
    for row in w.layout:
        if row["piece"].startswith("house_"):
            occ.add(row["x"], row["y"], 9.0)
    placed = 0
    tries = 0
    while placed < 900 and tries < 30000:
        tries += 1
        x, y = r.uniform(-WALL_X, WALL_X), r.uniform(WALL_S, WALL_N)
        s = r.uniform(0.85, 1.2)
        if abs(x) < 40 or not clear(x, y) or not occ.free(x, y, 9.5 * s):
            continue
        occ.add(x, y, 9.5 * s)
        w.put(f"house_{r.randrange(10)}", x, y, level(x, y), r.choice((0, 90, 180, 270)) + r.uniform(-2, 2), s)
        placed += 1
    # suburbs outside the walls (fade into haze)
    for _ in range(900):
        x, y = r.uniform(-2600, 2600), r.uniform(-20, 2600)
        if abs(x) < WALL_X + 60 and y < WALL_N + 60 or not occ.free(x, y, 10):
            continue
        if any(abs(y - e) < 14 for e in (Y1, Y2, 1500)) and abs(x) < 1420:
            continue
        occ.add(x, y, 10)
        w.put(f"house_{r.randrange(10)}", x, y, ground_h(x, y), r.uniform(0, 360), r.uniform(0.8, 1.2))

    # vegetation
    for i in range(4):
        w.add(f"tree_{i}", k_tree(100 + i, 10, 17))
    w.add("tree_banyan", k_tree(200, 18, 22, banyan=True))
    w.add("tree_flower_0", k_tree(300, 9, 13, flowering=True))
    w.add("tree_flower_1", k_tree(301, 10, 14, flowering=True))
    for i in range(3):
        w.add(f"palm_{i}", k_palm(400 + i))
    for i in range(2):
        w.add(f"bush_{i}", k_bush(500 + i))
    trees = [f"tree_{i}" for i in range(4)] + ["tree_flower_0", "tree_flower_1"]
    for y in range(15, 640, 60):          # avenue trees between lamps and banner poles
        if any(abs(y - e) < 22 for e in (Y1, Y2, Y3)) or 520 < y < 610:   # keep the street camera's view open
            continue
        for sx in (-1, 1):
            w.put(("tree_flower_0", "tree_1", "tree_flower_1", "palm_1")[(y // 60 + (sx > 0)) % 4], sx * 10.4, y,
                  level(0, y), (y * 37) % 360, 0.85)
    # palace gardens (formal rows flanking the forecourt, groves behind the wings)
    for y in range(int(Y3) + 22, 760, 16):
        for sx in (-1, 1):
            for xx in (34, 58):
                w.put(r.choice(["palm_0", "palm_1", "tree_flower_0", "tree_flower_1"]), sx * xx, y, L3, r.uniform(0, 360), r.uniform(0.85, 1.05))
    for _ in range(90):
        x, y = r.uniform(-X3 + 10, X3 - 10), r.uniform(Y3 + 20, Y3B - 10)
        if abs(x) < 95 or (abs(abs(x) - 190) < 45 and abs(y - 760) < 30) or not occ.free(x, y, 5):
            continue
        occ.add(x, y, 5)
        w.put(r.choice(trees + ["palm_0", "palm_1"]), x, y, L3, r.uniform(0, 360), r.uniform(0.8, 1.1))
    for _ in range(80):
        x, y = r.uniform(-X3 + 10, X3 - 10), r.uniform(Y3 + 15, Y3B - 5)
        if abs(x) < 30 or (abs(x) < 85 and y > 735) or not occ.free(x, y, 3):
            continue
        w.put(f"bush_{r.randrange(2)}", x, y, L3, r.uniform(0, 360), r.uniform(0.7, 1.2))
    # city trees in the gaps between houses
    for _ in range(700):
        x, y = r.uniform(-WALL_X + 25, WALL_X - 25), r.uniform(-40, WALL_N - 25)
        if abs(x) < 16 or (Y3 - 20 < y < Y3B + 10 and abs(x) < X3 + 10) or any(abs(y - e) < 8 for e in (Y1, Y2)):
            continue
        if not occ.free(x, y, 4):
            continue
        occ.add(x, y, 4)
        w.put(r.choice(trees + ["palm_0", "palm_1", "palm_2"]), x, y, level(x, y), r.uniform(0, 360), r.uniform(0.8, 1.3))
    # palms and flowering trees on the river promenade
    for x in range(-640, 641, 22):
        if abs(x) < 30:
            continue
        w.put(r.choice(["palm_0", "palm_1", "palm_2", "tree_flower_0"]), x + r.uniform(-4, 4), -56 + r.uniform(0, 3), 0, r.uniform(0, 360))
    for _ in range(1100):
        x, y = r.uniform(-3500, 3500), r.uniform(-20, 3800)
        if abs(x) < WALL_X + 30 and y < WALL_N + 30 or not occ.free(x, y, 5):
            continue
        w.put(r.choice(trees + ["tree_banyan"]), x, y, ground_h(x, y) - 0.5, r.uniform(0, 360), r.uniform(0.9, 1.5))
    # south (camera) bank: grove and flowering trees
    for _ in range(300):
        x, y = r.uniform(-2500, 2500), r.uniform(-1600, -470)
        if abs(x + 30) < 60 and y > -560:
            continue
        w.put(r.choice(trees + ["palm_0", "palm_1", "tree_banyan"]), x, y, 0, r.uniform(0, 360), r.uniform(0.9, 1.4))

    # boats on the Ganga
    w.add("boat_small", k_boat_small())
    w.add("barge", k_barge())
    for _ in range(26):
        w.put("boat_small", r.uniform(-900, 900), r.uniform(-380, -140), WATER_Z - 0.4, r.uniform(-25, 25) + r.choice((0, 180)), r.uniform(0.9, 1.2))
    for x, y, yaw in ((-260, -200, 8), (180, -260, -6), (420, -170, 12), (-520, -300, 0), (40, -330, 175)):
        w.put("barge", x, y, WATER_Z - 0.9, yaw)
    w.add("mannequin", k_mannequin())
    w.add("mannequin_seated", k_mannequin_seated())
    return w


class Occupancy:
    """Bucketed discs so houses and trees do not interpenetrate."""

    def __init__(self, cell):
        self.cell = cell
        self.b = {}

    def _keys(self, x, y, r):
        c = self.cell
        for i in range(int((x - r) // c), int((x + r) // c) + 1):
            for j in range(int((y - r) // c), int((y + r) // c) + 1):
                yield (i, j)

    def free(self, x, y, r):
        for kk in self._keys(x, y, r + 12):
            for (px, py, pr) in self.b.get(kk, ()):
                if math.hypot(px - x, py - y) < pr + r:
                    return False
        return True

    def add(self, x, y, r):
        for kk in self._keys(x, y, 0):
            self.b.setdefault(kk, []).append((x, y, r))


CAMS = {}


def cam_basis(loc, target, lens):
    f = (Vector(target) - Vector(loc)).normalized()
    rt = f.cross(Vector((0, 0, 1))).normalized()
    up = rt.cross(f)
    return f, rt, up, 18.0 / lens, 10.125 / lens


def cam_point(c, u, v, d):
    """World point at screen position (u, v in -1..1) and distance d in front of camera c."""
    f, rt, up, th, tv = cam_basis(c["loc"], c["target"], c["lens"])
    p = Vector(c["loc"]) + f * d + rt * (u * d * th) + up * (v * d * (tv + 0 * c.get("shift_y", 0)))
    return p


def place_city_cameras(w):
    # establishing wide: from a riverside burj on the south bank, across the Ganga to the terraced city
    cam = dict(loc=(-110.0, -455.0, 46.0), target=(0.0, 818.0, 22.0), lens=55, shift_y=0.0, group="city",
               sun=(16, 266), exposure=0.35)
    CAMS["city_wide"] = cam
    k = Kit()
    k.box((0, 0, -cam["loc"][2] / 2), (14, 14, cam["loc"][2]), SAND)
    k.box((0, 0, -0.2), (15, 15, 0.4), MARBLE)
    w.add("fg_burj", k)
    w.put("fg_burj", cam["loc"][0], cam["loc"][1] + 2, cam["loc"][2] - 1.7)
    floor = cam["loc"][2] - 1.7
    kp = Kit()   # the burj's balcony arms: solid piers carrying the corner parapets down to the bank
    ph = floor + 9.0
    kp.box((0, 0.05, -ph / 2), (1.9, 0.6, ph), SAND)
    kp.box((0, 0.05, -0.3), (2.05, 0.66, 0.6), MARBLE)
    kp.box((0, -0.27, -0.8), (2.05, 0.04, 0.1), GOLD)
    w.add("fg_pier", kp)
    w.add("fg_parapet", k_fg_parapet())
    w.add("fg_parapet_r", k_fg_parapet(True))
    w.add("fg_chhatri", k_fg_chhatri())
    w.add("fg_branch", k_fg_branch())
    yaw = math.degrees(math.atan2(-(cam["target"][0] - cam["loc"][0]), cam["target"][1] - cam["loc"][1]))
    floor = cam["loc"][2] - 1.7
    for u in (-0.9, 0.9):
        p = cam_point(cam, u * 1.05, -0.95, 13.0)
        w.put("fg_parapet_r" if u > 0 else "fg_parapet", p.x, p.y, floor, yaw, 0.62)
        w.put("fg_pier", p.x, p.y + 0.0, floor, yaw)
    for u, d, yb in ((-0.25, 330, 10), (0.18, 280, -14), (0.42, 360, 4), (-0.5, 250, 170), (0.7, 300, -8)):
        p = cam_point(cam, u, 0, d)           # boats on the Ganga inside the river band of the frame
        w.put("boat_small", p.x, p.y, WATER_Z - 0.4, yaw + yb, 1.1)
    p = cam_point(cam, 0.05, 0, 400)
    w.put("barge", p.x, p.y, WATER_Z - 0.9, yaw + 4)
    p = cam_point(cam, -0.5, 0, 300)   # jal-mandir pavilion standing in the river, left third
    w.put("fg_chhatri", p.x, p.y, WATER_Z + 3.4, yaw + 12, 1.3)
    p = cam_point(cam, 1.06, 1.12, 13.0)
    w.put("fg_branch", p.x, p.y, p.z, yaw, 0.5)
    # street level, on the avenue toward the palace
    # river level: from a boat off the ghats, the quay and the river-gate gopura, with the palace above the city
    gc = dict(loc=(20.0, -182.0, WATER_Z + 3.4), target=(0.0, -70.0, 7.0), lens=26, shift_y=0.1, group="city",
              sun=(18, 236), exposure=0.35)
    CAMS["ghats"] = gc
    yaw_g = math.degrees(math.atan2(-(gc["target"][0] - gc["loc"][0]), gc["target"][1] - gc["loc"][1]))
    for u, v, d, yb, sc_ in ((-0.62, -0.55, 40.0, 80, 1.0), (0.66, -0.5, 46.0, 100, 1.0), (0.9, -0.6, 28.0, 75, 1.0)):
        p = cam_point(gc, u, v, d)
        w.put("boat_small", p.x, p.y, WATER_Z - 0.4, yaw_g + yb, sc_)
    # street level on the upper (L2) avenue: houses and toranas lead to the acropolis stair, gate and palace
    CAMS["city_street"] = dict(loc=(-3.5, 534, L2 + 1.7), target=(0, 818, 60), lens=24, shift_y=0.1, group="city",
                               sun=(24, 254), exposure=0.4)
    for x, y in ((-2, 556), (3, 562), (6.0, 571), (-5.5, 580), (1, 589), (-3, 598), (2.5, 607)):
        w.put("mannequin", x, y, L2, w.rng.uniform(0, 360))


def build_sabha(w):
    w.use_group("sabha")
    ox, oy = SX, SY
    w.add("sabha_shell", k_sabha_shell()); w.put("sabha_shell", ox, oy)
    w.add("sabha_jali", k_sabha_jali())
    for sx in (-1, 1):
        for wy in WIN_Y:
            w.put("sabha_jali", ox + sx * (HX + 1.0), oy + wy, WIN_Z0, 0 if sx < 0 else 180)
    w.add("sabha_column", k_sabha_column())
    w.add("sabha_arch", k_sabha_arch())
    ys = [-28 + 6 * i for i in range(9)]
    for x in (-14.0, -7.0, 7.0, 14.0):
        for y in ys:
            w.put("sabha_column", ox + x, oy + y)
    for x in (-7.0, 7.0, -14.0, 14.0):
        for y in ys[:-1]:
            w.put("sabha_arch", ox + x, oy + y + 3)
    w.add("sabha_dais", k_sabha_dais()); w.put("sabha_dais", ox, oy + HY - 6.5)
    w.add("sabha_throne", k_sabha_throne()); w.put("sabha_throne", ox, oy + HY - 3.8, 1.8)
    w.add("sabha_canopy", k_sabha_canopy()); w.put("sabha_canopy", ox, oy + HY - 3.8, 1.8)
    w.add("sabha_tier", k_sabha_tier())
    w.add("sabha_seat", k_sabha_seat())
    w.add("sabha_chair", k_sabha_chair())
    rng = random.Random(9)
    for y in ys[:-1]:
        yc = y + 3
        for sx in (-1, 1):
            yaw = 0 if sx > 0 else 180
            w.put("sabha_tier", ox + sx * 8.0, oy + yc, 0, yaw)
            for i in range(3):
                w.put("sabha_seat", ox + sx * (8.0 + 1.5 + i * 3.0), oy + yc, (i + 1) * 0.6, yaw)
                for j in range(3):
                    if rng.random() < 0.55:
                        w.put("mannequin_seated", ox + sx * (8.0 + 1.3 + i * 3.0), oy + yc - 1.4 + j * 1.4, (i + 1) * 0.6 + 0.74, yaw - 90 * sx)
            for dy in (-1.6, 1.6):
                w.put("sabha_chair", ox + sx * 7.3, oy + yc + dy, 0, yaw)
                if rng.random() < 0.5:
                    w.put("mannequin_seated", ox + sx * 7.25, oy + yc + dy, 0.8, yaw - 90 * sx)
    w.add("sabha_carpet", k_sabha_carpet()); w.put("sabha_carpet", ox, oy - 6.0)
    w.add("dice_board", k_dice_board()); w.put("dice_board", ox, oy + 12.0, 0.05)
    for sx in (-1, 1):
        w.put("mannequin_seated", ox + sx * 3.6, oy + 12.0, 0.41, -90 * sx)
    w.add("sabha_lamp", k_sabha_lamp())
    for x in (-3.5, 3.5):
        for y in ys[:-1]:
            w.put("sabha_lamp", ox + x, oy + y + 3)
    w.add("sabha_deepa", k_sabha_deepa())
    for sx in (-1, 1):
        w.put("sabha_deepa", ox + sx * 9.5, oy + HY - 12.5)
        w.put("sabha_deepa", ox + sx * 5.0, oy + HY - 6.0, 1.8)
    CAMS["sabha"] = dict(loc=(ox - 2.0, oy - 31.0, 3.2), target=(ox + 0.5, oy + 30.0, 4.2), lens=22, shift_y=0.06,
                         group="sabha", sun=(24, 272), exposure=0.3)


# ================================================================= materials, lights, render
def haze_gradient(near=(0.95, 0.82, 0.70), far=(0.62, 0.72, 0.90), dist=7000.0):
    """Aerial haze colour drifts from warm cream (mid ground) to pastel lapis (far ranges): painted depth layers."""
    for name in wl.SLOTS:
        mat = bpy.data.materials.get(name)
        if not mat or not mat.use_nodes:
            continue
        N, L = mat.node_tree.nodes, mat.node_tree.links
        em = next((n for n in N if n.type == "EMISSION"), None)
        cam = next((n for n in N if n.type == "CAMERA"), None)
        if not em or not cam:
            continue
        d = N.new("ShaderNodeMath"); d.operation = "DIVIDE"; d.inputs[1].default_value = -dist
        L.new(cam.outputs["View Distance"], d.inputs[0])
        e = N.new("ShaderNodeMath"); e.operation = "EXPONENT"
        L.new(d.outputs[0], e.inputs[0])
        inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
        L.new(e.outputs[0], inv.inputs[1])
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"
        mx.inputs[6].default_value = (*near, 1)
        mx.inputs[7].default_value = (*far, 1)
        L.new(inv.outputs[0], mx.inputs[0])
        L.new(mx.outputs[2], em.inputs["Color"])


def patch_materials():
    for name, mat in ((n, bpy.data.materials.get(n)) for n in ("MAT_Crystal", "MAT_Flame", "MAT_Water")):
        if not mat:
            continue
        p = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        if name == "MAT_Crystal":
            p.inputs["Transmission Weight"].default_value = 0.85
            p.inputs["Roughness"].default_value = 0.08
            p.inputs["IOR"].default_value = 1.45
        elif name == "MAT_Flame":
            p.inputs["Emission Color"].default_value = (1.0, 0.62, 0.22, 1)
            p.inputs["Emission Strength"].default_value = 25.0
        elif name == "MAT_Water":
            p.inputs["Roughness"].default_value = 0.04
            p.inputs["IOR"].default_value = 1.33


def sabha_lights(w):
    col = w.groups["sabha"]
    # warm lamp glow (point lights at the hanging lamps and deepas)
    for x in (-3.5, 3.5):
        for y in [-25 + 6 * i for i in range(8)]:
            ld = bpy.data.lights.new("SabhaLamp", "POINT")
            ld.energy = 35
            ld.color = (1.0, 0.62, 0.3)
            ld.shadow_soft_size = 0.4
            o = bpy.data.objects.new("SabhaLamp", ld)
            o.location = (SX + x, SY + y, HH - 0.6 - 5.0 + 0.4)
            col.objects.link(o)
    for x, y, z in ((-9.5, HY - 12.5, 4.8), (9.5, HY - 12.5, 4.8), (-5, HY - 6, 6.6), (5, HY - 6, 6.6)):
        ld = bpy.data.lights.new("SabhaDeepa", "POINT")
        ld.energy = 120
        ld.color = (1.0, 0.6, 0.28)
        ld.shadow_soft_size = 0.5
        o = bpy.data.objects.new("SabhaDeepa", ld)
        o.location = (SX + x, SY + y, z)
        col.objects.link(o)
    # warm key on the throne dais so the eye travels down the nave to Dhritarashtra's seat
    ld = bpy.data.lights.new("SabhaThroneKey", "SPOT")
    ld.energy = 9000
    ld.color = (1.0, 0.72, 0.40)
    ld.spot_size = math.radians(38)
    ld.spot_blend = 0.6
    ld.shadow_soft_size = 1.5
    o = bpy.data.objects.new("SabhaThroneKey", ld)
    o.location = (SX, SY + HY - 16.0, HH - 1.5)
    o.rotation_euler = (Vector((0, 12.0, -(HH - 2.0)))).to_track_quat("-Z", "Y").to_euler()
    col.objects.link(o)
    # cool sky bounce from above (blue shadow side)
    ld = bpy.data.lights.new("SabhaSkyFill", "AREA")
    ld.energy = 500
    ld.color = (0.55, 0.66, 0.95)
    ld.shape = "RECTANGLE"
    ld.size, ld.size_y = 30, 60
    o = bpy.data.objects.new("SabhaSkyFill", ld)
    o.location = (SX, SY, HH - 1.0)
    col.objects.link(o)
    # light-shaft haze: volume prisms swept from each west jali along the sun, so only the shafts scatter
    el, az = (math.radians(v) for v in CAMS["sabha"]["sun"])
    d = -Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
    vm = bpy.data.materials.new("MAT_SabhaShaft")
    vm.use_nodes = True
    nt = vm.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Density"].default_value = SHAFT_DENSITY
    pv.inputs["Color"].default_value = (1.0, 0.9, 0.75, 1)
    pv.inputs["Anisotropy"].default_value = 0.3
    nt.links.new(pv.outputs["Volume"], out.inputs["Volume"])
    me = bpy.data.meshes.new("SabhaShafts")
    bm = bmesh.new()
    for wy in WIN_Y:
        pts = []
        for yy in (wy - WIN_W / 2 - 0.2, wy + WIN_W / 2 + 0.2):
            for zz in (WIN_Z0 - 0.2, WIN_Z1 + 0.2):
                p0 = Vector((-HX - 2.5, yy, zz))
                pts += [p0, p0 + d * 60.0]
        vs = [bm.verts.new(p_) for p_ in pts]
        bmesh.ops.convex_hull(bm, input=vs)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(vm)
    o = bpy.data.objects.new("SabhaShafts", me)
    o.location = (SX, SY, 0)
    col.objects.link(o)


def paint_sky():
    """Replace worldlib's two-colour sky gradient with a painted ramp (peach horizon, pale gold, aqua, lapis zenith)
    and add soft horizontal cloud bands, so the sky reads as a pastel painted backdrop instead of grey."""
    wt = bpy.context.scene.world.node_tree
    N, L = wt.nodes, wt.links
    grad = next(n for n in N if n.type == "MIX" and n.inputs[0].is_linked and not n.inputs[6].is_linked
                and not n.inputs[7].is_linked)
    src = grad.inputs[0].links[0].from_socket
    ramp = N.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.interpolation = "EASE"
    stops = [(0.0, (1.0, 0.72, 0.50)), (0.05, (1.0, 0.86, 0.66)), (0.14, (0.74, 0.84, 0.93)), (0.30, (0.45, 0.63, 0.92)),
             (1.0, (0.20, 0.40, 0.84))]
    cr.elements[0].position, cr.elements[0].color = stops[0][0], (*stops[0][1], 1)
    cr.elements[1].position, cr.elements[1].color = stops[-1][0], (*stops[-1][1], 1)
    for p_, c_ in stops[1:-1]:
        e = cr.elements.new(p_)
        e.color = (*c_, 1)
    L.new(src, ramp.inputs["Fac"])
    # clouds: stretched noise on the view direction, only in a band above the horizon
    tc = next(n for n in N if n.type == "TEX_COORD")
    mp = N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 4.0)
    L.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.0
    nz.inputs["Detail"].default_value = 8
    nz.inputs["Roughness"].default_value = 0.55
    L.new(mp.outputs["Vector"], nz.inputs["Vector"])
    cm = N.new("ShaderNodeMapRange")
    cm.inputs["From Min"].default_value = 0.45
    cm.inputs["From Max"].default_value = 0.6
    L.new(nz.outputs["Fac"], cm.inputs["Value"])
    band = N.new("ShaderNodeMapRange")   # fade in above the horizon, out toward the zenith
    band.interpolation_type = "SMOOTHSTEP"
    band.inputs["From Min"].default_value = 0.0
    band.inputs["From Max"].default_value = 0.9
    band.inputs["To Min"].default_value = 0.0
    band.inputs["To Max"].default_value = 1.0
    L.new(src, band.inputs["Value"])
    bell = N.new("ShaderNodeMath"); bell.operation = "PINGPONG"; bell.inputs[1].default_value = 0.5
    L.new(band.outputs["Result"], bell.inputs[0])
    amt = N.new("ShaderNodeMath"); amt.operation = "MULTIPLY"
    L.new(cm.outputs["Result"], amt.inputs[0]); L.new(bell.outputs[0], amt.inputs[1])
    amt2 = N.new("ShaderNodeMath"); amt2.operation = "MULTIPLY"; amt2.inputs[1].default_value = 2.4
    L.new(amt.outputs[0], amt2.inputs[0])
    cmix = N.new("ShaderNodeMix"); cmix.data_type = "RGBA"; cmix.clamp_factor = True
    L.new(amt2.outputs[0], cmix.inputs[0])
    L.new(ramp.outputs["Color"], cmix.inputs[6])
    cmix.inputs[7].default_value = (1.0, 0.93, 0.84, 1)
    targets = [lk.to_socket for lk in grad.outputs[2].links]
    for lk in list(grad.outputs[2].links):
        L.remove(lk)
    for t_ in targets:
        L.new(cmix.outputs[2], t_)


def dim_sky_lighting(light_strength):
    """Camera rays see the painted sky at full strength; lighting rays get less, so the gold sun reads against cooler shadow."""
    wn = bpy.context.scene.world.node_tree
    bg = next(n for n in wn.nodes if n.type == "BACKGROUND")
    lp = wn.nodes.new("ShaderNodeLightPath")
    m = wn.nodes.new("ShaderNodeMath")
    m.operation = "MULTIPLY_ADD"
    m.inputs[1].default_value = 1.0 - light_strength
    m.inputs[2].default_value = light_strength
    wn.links.new(lp.outputs["Is Camera Ray"], m.inputs[0])
    wn.links.new(m.outputs[0], bg.inputs["Strength"])
    # lighting rays see a cool lapis ambient (bible: blue shadow #3E5A86) instead of the cream painted sky
    src = bg.inputs["Color"].links[0].from_socket
    mx = wn.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    mx.inputs[6].default_value = (0.30, 0.42, 0.68, 1)
    wn.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
    wn.links.new(src, mx.inputs[7])
    wn.links.new(mx.outputs[2], bg.inputs["Color"])


def set_view(w, view):
    c = CAMS[view]
    sc = bpy.context.scene
    cam = sc.camera
    cam.location = c["loc"]
    cam.rotation_euler = (Vector(c["target"]) - Vector(c["loc"])).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = c["lens"]
    cam.data.shift_y = c["shift_y"]
    cam.data.clip_start = 0.1
    for g, col in w.groups.items():
        col.hide_render = (g != c["group"])
    el, az = (math.radians(v) for v in c["sun"])
    spos = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
    sun = bpy.data.objects["Sun"]
    sun.rotation_euler = (-spos).to_track_quat("-Z", "Y").to_euler()
    sun.data.energy = 14.0 if c["group"] == "sabha" else 7.0
    sc.view_settings.exposure = c["exposure"]


def render(path, samples, pct):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 2
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.03
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except TypeError:
        pass
    sc.cycles.max_bounces = 6
    sc.cycles.volume_bounces = 0
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.sample_clamp_indirect = 8.0
    sc.render.resolution_x, sc.render.resolution_y = RES
    sc.render.resolution_percentage = pct
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Punchy"
    except TypeError:
        try:
            sc.view_settings.look = "Medium High Contrast"
        except TypeError:
            pass
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 88
    sc.render.filepath = path
    t = time.time()
    bpy.ops.render.render(write_still=True)
    return round(time.time() - t, 1)


def main():
    t0 = time.time()
    w = Hastinapur()
    # pastel aerial haze: cream-peach near the horizon, soft blue far
    w.mats = wl.materials(haze_rgb=(0.92, 0.80, 0.70), haze_dist=3500, haze_max=0.8, haze_strength=1.0)
    patch_materials()
    haze_gradient()
    build_city(w)
    place_city_cameras(w)
    build_sabha(w)
    sabha_lights(w)
    # painted sky: cream horizon, soft blue zenith, warm glow around the low sun
    w.sky(11, 255, zenith=(0.22, 0.42, 0.82), horizon=(1.0, 0.82, 0.66), glow=(1.0, 0.62, 0.32), glow_power=3,
          glow_strength=0.7, disc=False, sun_strength=5.5, sun_rgb=(1.0, 0.76, 0.48), ground=(0.3, 0.26, 0.22), curve=0.85)
    paint_sky()
    dim_sky_lighting(0.6)
    w.camera((0, 0, 10), (0, 100, 10), lens=30)
    build_s = round(time.time() - t0, 1)

    os.makedirs(OUT, exist_ok=True)
    renders = {}
    if not NO_RENDER:
        for v in VIEWS:
            if v not in CAMS:
                continue
            set_view(w, v)
            path = os.path.join(OUT, f"hastinapur_{v}.jpg")
            renders[v] = {"file": os.path.basename(path), "seconds": render(path, SAMPLES, PCT),
                          "samples": SAMPLES, "res": [RES[0] * PCT // 100, RES[1] * PCT // 100]}
            print("RENDERED", v, renders[v], flush=True)
    # leave the street view active in the saved file
    set_view(w, "city_street")

    # ---------- indices
    counts = {}
    for row in w.layout:
        counts[row["piece"]] = counts.get(row["piece"], 0) + 1
    pieces = []
    tri_unique = 0
    tri_inst = {"city": 0, "sabha": 0}
    for name, me in w.meshes.items():
        tris = sum(len(p.vertices) - 2 for p in me.polygons)
        n = counts.get(name, 0)
        g = w.piece_group.get(name, "city")
        tri_unique += tris
        groups_used = {}
        for row in w.layout:
            pass
        pieces.append({"name": name, "group": g, "tris": tris, "instances": n,
                       "size_m": [round(v, 1) for v in _dims(me)]})
    for row in w.layout:
        tri_inst[row["group"]] += next(p["tris"] for p in pieces if p["name"] == row["piece"])
    prev = {}
    idx_path = os.path.join(OUT, "world_index.json")
    if os.path.exists(idx_path):
        try:
            prev = json.load(open(idx_path)).get("renders", {})
        except Exception:
            prev = {}
    prev.update(renders)
    index = {
        "world": "Hastinapur",
        "built_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "build_seconds": build_s,
        "groups": {"city": "Kuru capital on the Ganga (origin = river gate)", "sabha": f"assembly hall interior at x={SX}"},
        "piece_count": len(pieces),
        "instance_count": len(w.layout),
        "instances_by_group": {g: sum(1 for r_ in w.layout if r_["group"] == g) for g in ("city", "sabha")},
        "triangles_unique": tri_unique,
        "triangles_instanced": tri_inst,
        "cameras": {k: {kk: (list(vv) if isinstance(vv, tuple) else vv) for kk, vv in v.items()} for k, v in CAMS.items()},
        "renders": prev,
        "blend": BLEND,
        "pieces": pieces,
    }
    _write_json(idx_path, index)
    _write_json(os.path.join(OUT, "layout.json"), {
        "world": "Hastinapur", "units": "metres, Z up, yaw degrees about Z, kit front = -Y",
        "terraces": {"L0": [L0, "y<%d" % Y1], "L1": [L1, "%d<=y<%d" % (Y1, Y2)], "L2": [L2, "y>=%d" % Y2],
                     "L3": [L3, "palace acropolis |x|<=%d, %d<=y<=%d" % (X3, Y3, Y3B)]},
        "summary": {k: v for k, v in sorted(counts.items())},
        "instances": w.layout,
    })
    if EXPORT_KIT:
        export_kit(w, EXPORT_KIT)
    os.makedirs(os.path.dirname(BLEND), exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=True)
    print("DONE pieces", len(pieces), "instances", len(w.layout), "tris unique", tri_unique, "build", build_s, "s", flush=True)


def export_kit(w, outdir):
    """One GLB per kit piece (plain material values, no image textures) plus kit_manifest.json."""
    os.makedirs(outdir, exist_ok=True)
    rows = []
    for name, me in w.meshes.items():
        ob = bpy.data.objects.new(f"SM_HST_{name}", me)
        bpy.context.scene.collection.objects.link(ob)
        path = os.path.join(outdir, f"SM_HST_{name}.glb")
        with bpy.context.temp_override(selected_objects=[ob], active_object=ob, object=ob):
            for o in bpy.context.view_layer.objects:
                o.select_set(o == ob)
            bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format="GLB", export_apply=False,
                                      export_yup=True, export_materials="EXPORT")
        rows.append({"piece": name, "glb": os.path.basename(path), "group": w.piece_group.get(name, "city"),
                     "tris": sum(len(p.vertices) - 2 for p in me.polygons), "size_m": [round(v, 1) for v in _dims(me)]})
        bpy.data.objects.remove(ob)
    _write_json(os.path.join(outdir, "kit_manifest.json"), rows)
    print("EXPORTED", len(rows), "pieces to", outdir, flush=True)


def _dims(me):
    xs = [v.co.x for v in me.vertices] or [0]
    ys = [v.co.y for v in me.vertices] or [0]
    zs = [v.co.z for v in me.vertices] or [0]
    return (max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs))


def _write_json(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(data, f, indent=1)
    os.replace(tmp, path)


if __name__ == "__main__":
    main()
