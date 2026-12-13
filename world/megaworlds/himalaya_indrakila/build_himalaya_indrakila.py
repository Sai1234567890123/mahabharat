"""L_Himalaya: Indrakila and Shatashringa -- a high Himalayan valley several km across (World 14, HIM).

Usage: mw_bpy.sh build_himalaya_indrakila.py -- <out_dir> [--no-render] [--samples N]

Layout (metres, Z up, Y north, valley floor ~2,400 m real altitude = model z 0..80):
  braided lapis-blue river down the valley axis; Indrakila spur peak on the west wall with Arjuna's penance rock and one
  pine on its east shoulder; snow-edged meadow bench on the east wall (Kirata fight); riverbank clay-image vedi;
  four Lokapala summits (E pyramid, N dome, SW horn, SE blade); Shatashringa glade in the south with leaf huts, rock
  shelf, flowering grove and a crest of 100 pinnacles; deodar / blue pine / birch belts by altitude; scree, glaciers,
  snow line; far ranges on a 40 km skirt fading into pastel haze. Everything is procedural, fixed seed.
"""
import json
import math
import os
import random
import sys
import time

import bpy
from mathutils import Vector, noise

REPO = "/home/claude/mahabharat"
sys.path.insert(0, os.path.join(REPO, "world", "cities"))
import worldlib as WL  # noqa: E402
from worldlib import Kit, World  # noqa: E402

SLUG = "himalaya_indrakila"
HERE = os.path.dirname(os.path.abspath(__file__))
BLEND_DIR = f"/mnt/project-files/megaworlds/{SLUG}"

# slot re-use for this world: Marble = snow, Sandstone = granite/gneiss rock, Blue = glacier ice,
# Saffron = birch leaves, Red = rhododendron bloom, Malachite = broadleaf green
WL.LOOK.update({
    "MAT_Marble": ((0.90, 0.89, 0.86), 0.55, 0.0, 0.05, 0.08),
    "MAT_Sandstone": ((0.30, 0.285, 0.275), 0.9, 0.0, 0.3, 0.35),
    "MAT_Blue": ((0.52, 0.68, 0.80), 0.25, 0.0, 0.08, 0.05),
    "MAT_Ground": ((0.40, 0.37, 0.33), 0.95, 0.0, 0.3, 0.35),
    "MAT_Grass": ((0.12, 0.26, 0.06), 0.9, 0.0, 0.35, 0.3),
    "MAT_Moss": ((0.30, 0.31, 0.15), 0.9, 0.0, 0.3, 0.3),
    "MAT_Foliage": ((0.025, 0.075, 0.045), 0.7, 0.0, 0.3, 0.4),
    "MAT_Saffron": ((0.32, 0.40, 0.10), 0.7, 0.0, 0.25, 0.3),
    "MAT_Red": ((0.62, 0.05, 0.13), 0.6, 0.0, 0.2, 0.2),
    "MAT_Malachite": ((0.07, 0.19, 0.045), 0.7, 0.0, 0.3, 0.3),
    "MAT_Water": ((0.02, 0.11, 0.40), 0.05, 0.0, 0.0, 0.0),
})
SNOW, ROCK, ICE, SCREE, GRASS, MEAD = WL.MARBLE, WL.SAND, WL.BLUE, WL.GROUND, WL.GRASS, WL.MOSS
FOL, BIRCHL, BLOOM, BROAD, BARK, WOOD, WATER = WL.FOLIAGE, WL.SAFF, WL.RED, WL.MALA, WL.BARK, WL.WOOD, WL.WATER

SIZE = 4000.0
RES = 260


# ------------------------------------------------------------------ terrain field
def fbm(x, y, f, oct=5, seed=0.0):
    a, s, tot = 1.0, 0.0, 0.0
    for _ in range(oct):
        s += a * noise.noise(Vector((x * f + seed, y * f - seed, seed * 0.37)))
        tot += a
        a *= 0.5
        f *= 2.03
    return s / tot


def ridged(x, y, f, oct=4, seed=0.0):
    a, s, tot = 1.0, 0.0, 0.0
    for _ in range(oct):
        n = 1.0 - abs(noise.noise(Vector((x * f + seed, y * f + seed, 1.7))))
        s += a * n * n
        tot += a
        a *= 0.5
        f *= 2.1
    return s / tot


def sstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def xc(y):
    return 100.0 + 250.0 * math.sin(y / 800.0)


def floor_z(y):
    return 0.02 * (y + 2000.0)


# (x, y, height, radius, sharpness, stretch_x, stretch_y)
PEAKS = {
    "Indrakila": (-1050, 380, 950, 620, 1.9, 1.0, 1.0),
    "Lokapala_E_Pyramid": (1750, 450, 1450, 850, 1.6, 1.0, 1.0),
    "Lokapala_N_Dome": (150, 1950, 1500, 1100, 1.15, 1.0, 1.0),
    "Lokapala_SW_Horn": (-1700, -1250, 1300, 560, 2.4, 1.0, 1.0),
    "Lokapala_SE_Blade": (1650, -1500, 1350, 760, 1.8, 0.45, 1.6),
}
MEADOW = [880, -380, 360.0]   # centre x, y, bench height (z reset to the natural slope below)
PENANCE = (-560, 300)
GLADE = (130, -1380)
CHANNELS = [(0, 34, 0.0, 0.0), (55, 26, 1.3, 0.004), (-60, 24, 2.6, 0.005), (110, 20, 4.1, 0.006), (-120, 18, 5.0, 0.007)]


def channel_depth(x, y):
    g = 0.0
    c0 = xc(y)
    for off, w, ph, fq in CHANNELS:
        c = c0 + off * math.sin(y * fq + ph) + 25 * math.sin(y / 170.0 + ph)
        q = abs(x - c) / w
        if q < 1:
            g = max(g, 1 - q * q)
    return g


def height(x, y, bench=True):
    fz = floor_z(y)
    d = abs(x - xc(y))
    t = sstep((d - 380.0) / 1300.0)
    wall = 1050.0 * t + 420.0 * t * ridged(x, y, 0.0011, 4, 3.0) + 60.0 * t * fbm(x, y, 0.004, 3, 9.0)
    wall += 600.0 * sstep((-1700.0 - y) / 330.0) + 700.0 * sstep((y - 1300.0) / 700.0)
    z = fz + wall
    for px, py, H, R, sh, sx, sy in PEAKS.values():
        r = math.hypot((x - px) / sx, (y - py) / sy)
        if r < R:
            z += H * (1 - r / R) ** sh * (1 + 0.12 * fbm(x, y, 0.006, 3, 4.0))
    # second horn on the SW summit
    r = math.hypot(x + 1560, y + 1130)
    if r < 300:
        z += 520 * (1 - r / 300) ** 2.2
    # floor detail + braided channels
    fl = 1 - sstep((d - 300.0) / 200.0)
    if fl > 0:
        z += fl * (1.2 + 1.4 * (fbm(x, y, 0.01, 3, 2.0) + 0.5))
        g = channel_depth(x, y)
        z -= fl * 4.0 * g
    # Kirata meadow bench (east wall)
    mx, my, mz = MEADOW
    r = math.hypot(x - mx, (y - my) * 0.8)
    w = sstep((330.0 - r) / 140.0) if bench else 0.0
    if w > 0:
        z = z * (1 - w) + (mz + 6 * fbm(x, y, 0.01, 2, 5.0)) * w
    return z


MEADOW[2] = height(MEADOW[0], MEADOW[1], bench=False)


def water_z(y):
    return floor_z(y) - 0.7


def kind_of(x, y, z, nz):
    """Surface class by altitude above the valley floor, slope and noise."""
    rel = z - floor_z(y)
    n = fbm(x, y, 0.004, 3, 11.0)
    snowline = 1120.0 + 140.0 * n
    d = abs(x - xc(y))
    if d < 300 and rel < 4.0:
        return "gravel" if channel_depth(x, y) > 0.05 else "grass"
    if rel > snowline:
        if nz < 0.42 and rel < snowline + 500:
            return "rock"
        if 0.6 < nz and rel < snowline + 260 and fbm(x, y, 0.003, 2, 21.0) > 0.12:
            return "ice"
        return "snow"
    if nz < 0.5 and rel > 60:
        return "rock"
    if rel > 1000:
        return "scree" if n > -0.05 else "meadow"
    if rel > 30:
        return "grass" if fbm(x, y, 0.006, 2, 6.0) > -0.25 else "meadow"
    return "grass"


MATK = {"snow": SNOW, "rock": ROCK, "ice": ICE, "scree": SCREE, "meadow": MEAD, "grass": GRASS, "gravel": SCREE}


def kit_terrain():
    k = Kit()
    k.terrain(SIZE, RES, height, GRASS)
    k.bm.normal_update()
    mx, my, _ = MEADOW
    for f in k.bm.faces:
        c = f.calc_center_median()
        kind = kind_of(c.x, c.y, c.z, f.normal.z)
        r = math.hypot(c.x - mx, (c.y - my) * 0.8)
        if 255 < r < 330 and fbm(c.x, c.y, 0.02, 2, 3.0) > 0.0:
            kind = "snow"   # snow-edged meadow
        f.material_index = MATK[kind]
    return k


def far_height(x, y):
    h = SIZE / 2 - 2.0
    cx, cy = max(-h, min(h, x)), max(-h, min(h, y))
    out = math.hypot(x - cx, y - cy)
    if out < 1.0:
        return height(cx, cy) - 40.0
    base = height(cx, cy)
    grow = 1800.0 * sstep((out - 400.0) / 6000.0) * (0.55 + 0.9 * ridged(x, y, 0.00025, 4, 7.0))
    fade = sstep((out - 11000.0) / 6000.0)
    return (base + grow) * (1 - 0.7 * fade)


def kit_far():
    k = Kit()
    k.terrain(40000.0, 220, far_height, ROCK)
    k.bm.normal_update()
    for f in k.bm.faces:
        c = f.calc_center_median()
        rel = c.z - floor_z(max(-2000, min(2000, c.y)))
        nz = f.normal.z
        if rel > 1150 + 200 * fbm(c.x, c.y, 0.0007, 2, 2.0):
            f.material_index = SNOW if nz > 0.35 else ROCK
        elif nz < 0.55:
            f.material_index = ROCK
        else:
            f.material_index = FOL if rel < 900 else MEAD
    return k


def kit_water():
    k = Kit()
    bm = k.bm
    ny, nx = 260, 24
    rows = []
    for j in range(ny + 1):
        y = -1950 + 3900 * j / ny
        row = []
        for i in range(nx + 1):
            x = xc(y) - 330 + 660 * i / nx
            row.append(bm.verts.new((x, y, water_z(y))))
        rows.append(row)
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i])).material_index = WATER
    k.open_surface = True
    return k


# ------------------------------------------------------------------ vegetation and rock kit
def kit_deodar(rng, h=32.0):
    k = Kit()
    k.cyl((0, 0, h * 0.45), h * 0.03, h * 0.012, h * 0.9, BARK, 6)
    tiers = 6
    for i in range(tiers):
        z = h * (0.18 + 0.74 * i / tiers)
        r = h * (0.30 - 0.042 * i) * rng.uniform(0.9, 1.1)
        k.cyl((rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), z), r, r * 0.25, h * 0.15, FOL, 9)
    k.cyl((0, 0, h * 0.97), h * 0.05, 0.0, h * 0.12, FOL, 6)
    return k


def kit_bluepine(rng, h=26.0):
    k = Kit()
    k.cyl((0, 0, h * 0.45), h * 0.028, h * 0.012, h * 0.9, BARK, 6)
    for i in range(5):
        z = h * (0.35 + 0.13 * i)
        r = h * (0.2 - 0.03 * i)
        a = rng.uniform(0, 6.28)
        k.blob((math.cos(a) * r * 0.3, math.sin(a) * r * 0.3, z), r, FOL, 1, 0.3, 0.55, rng)
    k.cyl((0, 0, h * 1.0), h * 0.07, 0.0, h * 0.14, FOL, 6)
    return k


def kit_birch(rng, h=14.0):
    k = Kit()
    k.limb((0, 0, -0.3), (rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), h * 0.75), h * 0.025, h * 0.012, SNOW, 6)
    for _ in range(4):
        c = (rng.uniform(-1.6, 1.6), rng.uniform(-1.6, 1.6), h * rng.uniform(0.55, 0.85))
        k.blob(c, h * rng.uniform(0.14, 0.2), BIRCHL, 1, 0.3, 0.8, rng)
    return k


def kit_rhodo(rng, h=7.0):
    k = Kit()
    k.limb((0, 0, -0.2), (0, 0, h * 0.45), 0.16, 0.1, BARK, 6)
    for _ in range(6):
        c = (rng.uniform(-1.8, 1.8), rng.uniform(-1.8, 1.8), h * rng.uniform(0.45, 0.85))
        k.blob(c, h * rng.uniform(0.16, 0.24), BLOOM if rng.random() < 0.6 else FOL, 1, 0.3, 0.75, rng)
    return k


def kit_broadleaf(rng, h=16.0):
    k = Kit()
    WL.tree(k, 0, 0, 0, h, rng, 1.0, BROAD)
    return k


def kit_boulder(rng, r=3.0):
    k = Kit()
    k.blob((0, 0, r * 0.3), r, ROCK, 1, 0.35, 0.6, rng)
    if rng.random() < 0.6:
        k.blob((r * 0.8, r * 0.3, r * 0.1), r * 0.55, ROCK, 1, 0.35, 0.7, rng)
    return k


def kit_spire(rng, h=55.0):
    """One of Shatashringa's hundred pinnacles: a jagged rock fang with a snow cap."""
    k = Kit()
    k.cyl((0, 0, h * 0.3), h * 0.16, h * 0.09, h * 0.6, ROCK, 7)
    k.cyl((h * 0.02, 0, h * 0.75), h * 0.09, h * 0.01, h * 0.4, ROCK, 6)
    k.cyl((h * 0.02, 0, h * 0.86), h * 0.045, h * 0.0, h * 0.16, SNOW, 6)
    for v in k.bm.verts:
        v.co.x += rng.uniform(-0.4, 0.4) * h * 0.03
        v.co.y += rng.uniform(-0.4, 0.4) * h * 0.03
    return k


def kit_flowers(rng):
    k = Kit()
    for _ in range(5):
        k.blob((rng.uniform(-1.5, 1.5), rng.uniform(-1.5, 1.5), 0.15), rng.uniform(0.25, 0.45),
               rng.choice((BLOOM, BLOOM, BIRCHL, SNOW)), 0, 0.2, 0.6, rng)
    return k


def kit_penance_rock(rng):
    """Arjuna's penance rock: a bare boss of gneiss with a flat open shelf on top (nothing to lean on)."""
    k = Kit()
    for i in range(7):
        a = i * 0.9
        k.blob((math.cos(a) * 9, math.sin(a) * 7, -4 + i * 1.2), rng.uniform(9, 13), ROCK, 2, 0.2, 0.8, rng)
    k.blob((0, 0, 6), 12, ROCK, 2, 0.15, 0.9, rng)
    k.box((0, 0, 15.0), (16, 10, 2.4), ROCK, 0.2)
    k.box((-1.5, 0.5, 16.3), (7, 4.5, 0.25), SCREE, 0.2)  # worn, ashy standing patch
    return k


def kit_clay_vedi(rng):
    """Riverbank clay image: a raised earthen vedi with an unfired clay mound and flower offerings (no figure)."""
    k = Kit()
    k.box((0, 0, 0.3), (5.0, 5.0, 0.9), SCREE)
    k.box((0, 0, 0.85), (3.4, 3.4, 0.35), WL.GROUND)
    k.lathe([(0.9, 0), (0.85, 0.4), (0.6, 0.9), (0.3, 1.2), (0.05, 1.3)], (0, 0, 1.0), SCREE, 12)
    for i in range(14):
        a = 2 * math.pi * i / 14
        k.blob((math.cos(a) * 1.4, math.sin(a) * 1.4, 1.1), 0.18, BLOOM if i % 2 else BIRCHL, 0, 0.2, 0.7, rng)
    for i in range(10):
        a = 2 * math.pi * i / 10
        k.blob((math.cos(a) * 2.9, math.sin(a) * 2.9, 0.4), 0.35, ROCK, 0, 0.3, 0.6, rng)
    return k


def kit_leaf_hut(rng):
    """Parnashala: pole frame, wattle-and-daub walls, steep leaf-thatch roof. Front faces -Y."""
    k = Kit()
    w, d, h = 4.2, 3.4, 1.9
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl((sx * w / 2, sy * d / 2, h / 2), 0.09, 0.08, h, WOOD, 6)
    k.box((0, d / 2, h / 2), (w, 0.15, h), WL.GROUND)
    for sx in (-1, 1):
        k.box((sx * w / 2, 0, h / 2), (0.15, d, h), WL.GROUND)
    k.box((-w * 0.3, -d / 2, h / 2), (w * 0.4, 0.15, h), WL.GROUND)
    k.box((w * 0.3, -d / 2, h / 2), (w * 0.4, 0.15, h), WL.GROUND)
    bm = k.bm
    ov = 0.6
    pts = [(-w / 2 - ov, -d / 2 - ov, h), (w / 2 + ov, -d / 2 - ov, h), (w / 2 + ov, d / 2 + ov, h), (-w / 2 - ov, d / 2 + ov, h)]
    ridge = [(-w / 2 - ov * 0.5, 0, h + 1.9), (w / 2 + ov * 0.5, 0, h + 1.9)]
    v = [bm.verts.new(p) for p in pts]
    r = [bm.verts.new(p) for p in ridge]
    for f in ((v[0], v[1], r[1], r[0]), (v[2], v[3], r[0], r[1]), (v[1], v[2], r[1]), (v[3], v[0], r[0])):
        bm.faces.new(f).material_index = MEAD
    return k


def kit_rock_shelf(rng):
    k = Kit()
    for i in range(5):
        k.box((i * 5.5 - 11, rng.uniform(-1, 1), 0.3 + i * 0.15), (6.0, 7.5, 0.8 + i * 0.3), ROCK, rng.uniform(-0.1, 0.1))
    k.blob((-16, 2, 0.5), 3.5, ROCK, 1, 0.3, 0.6, rng)
    return k


# ------------------------------------------------------------------ build
def slope_nz(x, y, e=6.0):
    dzx = (height(x + e, y) - height(x - e, y)) / (2 * e)
    dzy = (height(x, y + e) - height(x, y - e)) / (2 * e)
    return 1.0 / math.sqrt(1 + dzx * dzx + dzy * dzy)


def build(W):
    rng = W.rng
    t0 = time.time()
    W.piece("terrain", kit_terrain())
    W.put("terrain")
    W.piece("far_ranges", kit_far())
    W.put("far_ranges")
    W.piece("river", kit_water())
    W.put("river")
    print("terrain", round(time.time() - t0, 1), "s")

    for i in range(3):
        W.piece(f"deodar{i}", kit_deodar(rng))
    for i in range(3):
        W.piece(f"bluepine{i}", kit_bluepine(rng))
    for i in range(2):
        W.piece(f"birch{i}", kit_birch(rng))
    for i in range(3):
        W.piece(f"rhodo{i}", kit_rhodo(rng))
    for i in range(2):
        W.piece(f"broadleaf{i}", kit_broadleaf(rng))
    for i in range(3):
        W.piece(f"boulder{i}", kit_boulder(rng))
    for i in range(3):
        W.piece(f"spire{i}", kit_spire(rng))
    for i in range(2):
        W.piece(f"flowers{i}", kit_flowers(rng))
    W.piece("penance_rock", kit_penance_rock(rng))
    W.piece("clay_vedi", kit_clay_vedi(rng))
    W.piece("leaf_hut", kit_leaf_hut(rng))
    W.piece("rock_shelf", kit_rock_shelf(rng))

    places = {}
    # penance rock + its single pine
    px, py = PENANCE
    pz = height(px, py)
    W.put("penance_rock", px, py, pz - 3.0, 20)
    places["penance_rock"] = [px, py, round(pz + 13.0, 1)]
    W.put("bluepine1", px + 6.5, py + 4.0, pz + 13.2, 40, 0.8)

    # clay image on the riverbank, a little west of the main channel
    vy = -650.0
    vx = xc(vy) - 175.0
    W.put("clay_vedi", vx, vy, height(vx, vy) - 0.3, 15)
    places["clay_image_riverbank"] = [round(vx, 1), vy, round(height(vx, vy), 1)]

    # Shatashringa glade
    gx, gy = GLADE
    for i in range(9):
        a = 2 * math.pi * i / 9 + 0.3
        hx, hy = gx + math.cos(a) * 42, gy + math.sin(a) * 34
        yaw = math.degrees(math.atan2(gy - hy, gx - hx)) - 90 + 180
        W.put("leaf_hut", hx, hy, height(hx, hy) - 0.2, yaw, rng.uniform(0.9, 1.15))
    sx, sy = gx + 95, gy - 55
    W.put("rock_shelf", sx, sy, height(sx, sy) - 0.4, 25)
    places["shatashringa_glade"] = [gx, gy, round(height(gx, gy), 1)]
    places["rock_shelf"] = [sx, sy, round(height(sx, sy), 1)]
    grove = 0
    for _ in range(170):
        fx, fy = gx + rng.uniform(-70, 120), gy + rng.uniform(60, 190)
        if channel_depth(fx, fy) > 0:
            continue
        W.put(f"rhodo{rng.randrange(3)}", fx, fy, height(fx, fy) - 0.2, rng.uniform(0, 360), rng.uniform(0.8, 1.4))
        grove += 1
    places["flowering_grove"] = [gx + 25, gy + 125]

    # the hundred peaks: pinnacles along the south crest above the glade
    for i in range(100):
        x = -1250 + 2500 * i / 99 + rng.uniform(-8, 8)
        best = None
        for yy in range(-2000, -1640, 20):
            z = height(x, yy)
            if best is None or z > best[1]:
                best = (yy, z)
        y = best[0] + rng.uniform(-30, 30)
        W.put(f"spire{rng.randrange(3)}", x, y, height(x, y) - 6, rng.uniform(0, 360), rng.uniform(0.5, 1.5))

    # forest belts, boulders, meadow flowers
    mx, my, _ = MEADOW
    counts = {"deodar": 0, "bluepine": 0, "birch": 0, "broadleaf": 0, "rhodo": 0, "boulder": 0, "flowers": 0}
    tries = 0
    while tries < 26000:
        tries += 1
        x, y = rng.uniform(-1980, 1980), rng.uniform(-1980, 1980)
        z = height(x, y)
        rel = z - floor_z(y)
        d = abs(x - xc(y))
        if math.hypot(x - px, y - py) < 40 or math.hypot(x - gx, y - gy) < 60:
            continue
        nz = slope_nz(x, y)
        dens = fbm(x, y, 0.003, 3, 13.0)
        inmeadow = math.hypot(x - mx, (y - my) * 0.8) < 330
        if inmeadow:
            if rng.random() < 0.35:
                W.put(f"flowers{rng.randrange(2)}", x, y, z, rng.uniform(0, 360), rng.uniform(0.8, 1.6))
                counts["flowers"] += 1
            elif rng.random() < 0.05:
                W.put(f"boulder{rng.randrange(3)}", x, y, z - 0.5, rng.uniform(0, 360), rng.uniform(0.5, 1.4))
                counts["boulder"] += 1
            continue
        if d < 300 and rel < 4.5:
            if channel_depth(x, y) > 0:
                continue
            r = rng.random()
            if r < 0.22:
                W.put(f"broadleaf{rng.randrange(2)}", x, y, z - 0.3, rng.uniform(0, 360), rng.uniform(0.8, 1.3))
                counts["broadleaf"] += 1
            elif r < 0.3:
                W.put(f"rhodo{rng.randrange(3)}", x, y, z - 0.2, rng.uniform(0, 360), rng.uniform(0.7, 1.2))
                counts["rhodo"] += 1
            elif r < 0.62:
                W.put(f"flowers{rng.randrange(2)}", x, y, z, rng.uniform(0, 360), rng.uniform(0.8, 1.5))
                counts["flowers"] += 1
            continue
        if nz < 0.5 or rel > 1060:
            if rel < 1300 and nz > 0.45 and rng.random() < 0.12:
                W.put(f"boulder{rng.randrange(3)}", x, y, z - 0.6, rng.uniform(0, 360), rng.uniform(0.6, 2.2))
                counts["boulder"] += 1
            continue
        if dens < -0.18:   # clearings
            if rng.random() < 0.15:
                W.put(f"boulder{rng.randrange(3)}", x, y, z - 0.5, rng.uniform(0, 360), rng.uniform(0.5, 1.5))
                counts["boulder"] += 1
            continue
        jitter = 60 * fbm(x, y, 0.01, 2, 17.0)
        r = rel + jitter
        s = rng.uniform(0.75, 1.25)
        if r < 470:
            name = f"deodar{rng.randrange(3)}"
            counts["deodar"] += 1
        elif r < 820:
            name = f"bluepine{rng.randrange(3)}"
            counts["bluepine"] += 1
        elif r < 1020:
            name = f"birch{rng.randrange(2)}"
            counts["birch"] += 1
        else:
            continue
        if r < 650 and rng.random() < 0.07:
            name = f"rhodo{rng.randrange(3)}"
            counts["rhodo"] += 1
        W.put(name, x, y, z - 0.4, rng.uniform(0, 360), s)
    counts["rhodo"] += grove
    counts["spire"] = 100
    places["kirata_meadow"] = [mx, my, MEADOW[2]]
    for k_, (x, y, H, *_r) in PEAKS.items():
        places[k_] = [x, y, round(height(x, y), 1)]
    print("scatter", counts, round(time.time() - t0, 1), "s")
    return places, counts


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
        pass
    sc.view_settings.exposure = 0.15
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
    out = argv[0] if argv and not argv[0].startswith("--") else HERE
    no_render = "--no-render" in argv
    samples = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 16
    shots = argv[argv.index("--shots") + 1].split(",") if "--shots" in argv else None

    t0 = time.time()
    W = World(SLUG, seed=14)
    WL.materials(haze_rgb=(0.66, 0.76, 0.90), haze_dist=9000.0, haze_max=0.72, haze_strength=0.55,
                 water_rgb=(0.02, 0.11, 0.40))
    places, counts = build(W)
    W.sky(36, 115, zenith=(0.16, 0.38, 0.75), horizon=(0.68, 0.78, 0.90), glow=(1.0, 0.86, 0.65),
          glow_power=16, glow_strength=0.5, sun_strength=4.2, sun_rgb=(1.0, 0.95, 0.86))

    # cameras
    wy = 1700.0
    wx = xc(wy) + 120
    wz = height(wx, wy) + 260.0
    cams = {}
    cw = W.camera((wx, wy, wz), (40, -1600, 620), lens=26)
    cw.name = "CAM_Wide"
    cams["Wide"] = {"loc": [round(wx, 1), wy, round(wz, 1)], "target": [40, -1600, 620], "lens": 26}
    px, py = PENANCE
    pz = height(px, py) + 13.0
    hx_, hy_ = px - 70, py + 30
    hloc = (hx_, hy_, max(height(hx_, hy_) + 8.0, pz + 25.0))
    htgt = (px + 600, py - 260, pz - 230)
    hz_ground = height(hloc[0], hloc[1])
    if hloc[2] < hz_ground + 10:
        hloc = (hloc[0], hloc[1], hz_ground + 12)
    ch = W.camera(hloc, htgt, lens=20)
    ch.name = "CAM_Hero"
    cams["Hero"] = {"loc": [round(v, 1) for v in hloc], "target": [round(v, 1) for v in htgt], "lens": 20}
    build_s = round(time.time() - t0, 1)

    os.makedirs(BLEND_DIR, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BLEND_DIR, f"{SLUG}.blend"), compress=True)

    renders = {}
    if not no_render:
        os.makedirs(os.path.join(out, "renders"), exist_ok=True)
        for name, cam in (("Wide", cw), ("Hero", ch)):
            if shots and name not in shots:
                continue
            bpy.context.scene.camera = cam
            p = os.path.join(out, "renders", f"Himalaya_Indrakila_{name}.jpg")
            renders[name] = {"file": f"renders/{os.path.basename(p)}", "seconds": render(p, samples)}
            print("rendered", name, renders[name])

    tri = {n: sum(len(p.vertices) - 2 for p in me.polygons) for n, me in W.meshes.items()}
    inst = {}
    for row in W.layout:
        inst[row["piece"]] = inst.get(row["piece"], 0) + 1
    idx_path = os.path.join(out, "world_index.json")
    prev = json.load(open(idx_path)) if os.path.exists(idx_path) else {}
    if not renders:
        renders = prev.get("renders", {})
    elif shots:
        renders = {**prev.get("renders", {}), **renders}
    idx = {
        "world": "L_Himalaya: Indrakila and Shatashringa", "slug": SLUG, "nb3": "World 14 (HIM)",
        "episodes": ["s4e11_the_hunter", "s1e04_born_of_gods", "s3e09_the_hall_of_illusions"],
        "terrain_size_m": [SIZE, SIZE], "far_skirt_m": 40000, "terrain_res": RES, "seed": 14,
        "pieces": {n: {"tris": tri[n], "instances": inst.get(n, 0)} for n in W.meshes},
        "piece_count": len(W.meshes), "instance_count": len(W.layout),
        "unique_tris": sum(tri.values()), "instanced_tris": sum(tri[r["piece"]] for r in W.layout),
        "scatter_counts": counts, "places": places, "cameras": cams,
        "build_seconds": build_s, "renders": renders,
        "blend": os.path.join(BLEND_DIR, f"{SLUG}.blend"),
    }
    json.dump(idx, open(idx_path, "w"), indent=1)
    print("instances", idx["instance_count"], "unique tris", idx["unique_tris"], "instanced tris", idx["instanced_tris"])


if __name__ == "__main__":
    main()
