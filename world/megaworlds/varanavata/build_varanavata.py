#!/usr/bin/env python3
"""L_Varanavata: the house of lac (NB3 World 7, VNV; S2E06 "The House of Lac").

Usage:
  mw_bpy.sh build_varanavata.py -- <out_dir> [--no-render] [--samples N] [--state day|burnt] [--tunnel-lid]

A kilometre-scale festival town on a raised mound: earth rampart with timber palisade and moat, a timber
gatehouse to the south, a street grid of brick-and-timber and daub-and-thatch houses, a festival street with
bunting, lamps and timber toranas, a market square, the brick arsenal enclosure in the north-east with the
two-storey lac palace built hard against its south rampart (day state; burnt-out state in its own collection,
toggled with --state), Vidura's miner's tunnel from the palace floor north under the ramparts to the forest edge
(shown as a cutaway; terrain lid in its own collection, --tunnel-lid to close it), sal forest beyond, fields
all round, and the Ganga crossing (ghat, ferry boats) 1.2 km north.

Layout origin: town centre (market square) at (0,0); Y north, Z up, metres. Kit fronts face -Y.
Saves <blend_dir>/varanavata.blend, writes world_index.json and renders/*.jpg beside this script.
"""
import json
import math
import os
import random
import sys
import time

sys.path.insert(0, "/home/claude/mahabharat/world/cities")
import bpy  # noqa: E402
import worldlib as WL  # noqa: E402
from worldlib import Kit, World, tree  # noqa: E402
from worldlib import (MARBLE, SAND, GOLD, SAFF, RED, WOOD, BRONZE, WATER, FOLIAGE, BARK,  # noqa: E402
                      MOSS, GROUND, GRASS, BLUE)
from mathutils import Vector  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
BLEND_DIR = "/mnt/project-files/megaworlds/varanavata"
THATCH = MOSS     # MAT_Moss recoloured to straw thatch
LAC = RED         # MAT_Red made glossy lac red #A2332A
CHAR = BLUE       # MAT_Blue recoloured to charcoal (burnt state)
PLASTER = MARBLE  # lime plaster

RX, RY = 420.0, 320.0          # town rampart ellipse
TERR = 3200.0                  # terrain sheet size
WATER_Z = -1.5
PALACE = (245.0, 95.0)         # lac palace centre; back (north) wall abuts arsenal rampart at y=110
ARS = (160.0, 330.0, 110.0, 250.0)  # arsenal enclosure x0,x1,y0,y1
TUN_X = 245.0
TUN_Y0, TUN_Y1 = 112.0, 430.0  # cutaway corridor (palace back wall to forest-edge mouth)
GANGA_Y0, GANGA_Y1 = 1150.0, 1460.0


def args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    cli = {"out": a[0] if a and not a[0].startswith("--") else HERE, "render": "--no-render" not in a,
           "samples": 16, "state": "day", "lid": "--tunnel-lid" in a}
    for i, t in enumerate(a):
        if t == "--samples":
            cli["samples"] = int(a[i + 1])
        if t == "--state":
            cli["state"] = a[i + 1]
    return cli


def sstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def ground_z(x, y):
    n = 0.45 * math.sin(x * 0.013) * math.cos(y * 0.011) + 0.25 * math.sin(x * 0.041 + y * 0.029)
    s = (x / RX) ** 2 + (y / RY) ** 2
    z = n + 6.0 * (1 - sstep(1.0, 1.16, s))                  # the town mound
    moat = sstep(1.17, 1.22, s) * (1 - sstep(1.30, 1.36, s)) * (1 - sstep(140, 220, y))
    z -= 7.5 * moat
    if y > GANGA_Y0 - 120:                                     # Ganga: low bank, channel, far bank
        t = sstep(GANGA_Y0 - 120, GANGA_Y0, y) * (1 - sstep(GANGA_Y1, GANGA_Y1 + 100, y))
        z = z * (1 - t) - 4.5 * t
    # village tank south-west
    d = math.hypot(x + 620, y + 520)
    z -= 5.0 * (1 - sstep(40, 70, d))
    return z


def in_corridor(x, y, w=9.0):
    return abs(x - TUN_X) < w and TUN_Y0 < y < TUN_Y1


# ------------------------------------------------------------------ helpers
def hip(k, cx, cy, z, w, d, h, m, over=0.8):
    """Hipped roof on a w x d plan (ridge along X)."""
    w2, d2 = w / 2 + over, d / 2 + over
    r = max(0.0, w2 - d2)
    bm = k.bm
    v = [bm.verts.new((cx + a * w2, cy + b * d2, z)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    t = [bm.verts.new((cx - r, cy, z + h)), bm.verts.new((cx + r, cy, z + h))]
    fs = [(v[0], v[1], t[1], t[0]), (v[2], v[3], t[0], t[1]), (v[1], v[2], t[1]), (v[3], v[0], t[0]), (v[3], v[2], v[1], v[0])]
    for f in fs:
        if len(set(f)) == len(f):
            bm.faces.new(f).material_index = m


def gable(k, cx, cy, z, w, d, h, m, over=0.6):
    """Gabled thatch: ridge along X, slab-thick slopes."""
    w2, d2 = w / 2 + over, d / 2 + over
    bm = k.bm
    v = [bm.verts.new((cx + a * w2, cy + b * d2, z)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    t = [bm.verts.new((cx - w2, cy, z + h)), bm.verts.new((cx + w2, cy, z + h))]
    for f in ((v[0], v[1], t[1], t[0]), (v[2], v[3], t[0], t[1]), (v[1], v[2], t[1]), (v[3], v[0], t[0]), (v[3], v[2], v[1], v[0])):
        bm.faces.new(f).material_index = m


def pot(k, x, y, z, s=1.0, m=GROUND):
    k.lathe([(0.12 * s, 0), (0.28 * s, 0.15 * s), (0.3 * s, 0.32 * s), (0.18 * s, 0.5 * s), (0.12 * s, 0.56 * s), (0.15 * s, 0.6 * s)], (x, y, z), m, 10)


# ------------------------------------------------------------------ kit
def kit_terrain(lid=False):
    k = Kit()
    k.terrain(TERR, 220, ground_z, GROUND)
    rng = random.Random(3)
    cell = {}
    dead = []
    for f in k.bm.faces:
        c = f.calc_center_median()
        s = (c.x / RX) ** 2 + (c.y / RY) ** 2
        if in_corridor(c.x, c.y):
            dead.append(f)
            continue
        if s < 1.0:
            f.material_index = GROUND                       # trodden town ground
        elif c.y > GANGA_Y0 - 60 and c.y < GANGA_Y1 + 40:
            f.material_index = GROUND if c.y < GANGA_Y0 + 10 or c.y > GANGA_Y1 - 10 else GROUND
        elif abs(c.x) < 9 and c.y < -RY:
            f.material_index = GROUND                       # south road
        elif 300 < c.y < GANGA_Y0 - 140 and abs(c.x) < 1400:
            f.material_index = MOSS if rng.random() < 0.15 else GRASS   # forest floor
        else:
            key = (int((c.x + 2000) // 90), int((c.y + 2000) // 60))    # strip fields
            if key not in cell:
                cell[key] = rng.choice((GRASS, GRASS, GROUND, THATCH))
            f.material_index = cell[key]
    if lid:
        return k
    bmesh_delete(k, dead)
    return k


def bmesh_delete(k, faces):
    import bmesh
    bmesh.ops.delete(k.bm, geom=faces, context="FACES_ONLY")


def kit_lid():
    """Only the terrain faces over the tunnel corridor (toggle to close the cutaway)."""
    k = kit_terrain(lid=True)
    keep = [f for f in k.bm.faces if not in_corridor(*f.calc_center_median().xy)]
    bmesh_delete(k, keep)
    return k


def kit_water():
    k = Kit()
    k.plane((0, 0, WATER_Z), TERR, TERR, WATER)
    k.plane((0, (GANGA_Y0 + GANGA_Y1) / 2, WATER_Z), 24000, GANGA_Y1 - GANGA_Y0 + 120, WATER)
    return k


def kit_outer():
    """Flat painted plain around the terrain sheet, leaving the Ganga band open."""
    k = Kit()
    H = TERR / 2
    k.plane((0, H + 5000, -0.3), 24000, 10000, GRASS)
    k.plane((0, -H - 5000, -0.3), 24000, 10000, GRASS)
    for sx in (-1, 1):
        for y0, y1 in ((-H, GANGA_Y0 - 140), (GANGA_Y1 + 110, H)):
            k.plane((sx * (H + 5000), (y0 + y1) / 2, -0.3), 10000, y1 - y0, GRASS)
    return k


def kit_rampart():
    k = Kit()
    for i, (w, z0, h) in enumerate(((16, 0, 2.0), (12, 2.0, 2.0), (8, 4.0, 2.0))):
        k.box((0, 0, z0 + h / 2 - 1.0), (16.4, w, h), GROUND)
    for i in range(27):
        x = -8 + 0.6 * i + 0.3
        k.cyl((x, -2.6, 5.0 + 2.4), 0.22, 0.16, 4.8, WOOD, 6)
    k.box((0, -2.6, 8.3), (16.4, 0.5, 0.3), WOOD)
    k.box((0, 0.4, 5.1), (16.4, 3.0, 0.2), WOOD)       # wall walk
    return k


def kit_watchtower():
    k = Kit()
    k.box((0, 0, 2.5), (7, 7, 9), SAND)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl((sx * 2.6, sy * 2.6, 10.5), 0.25, 0.22, 7, WOOD, 8)
    k.box((0, 0, 9.6), (7.4, 7.4, 0.4), WOOD)
    for sx in (-1, 1):
        k.box((sx * 3.5, 0, 10.4), (0.2, 7, 1.2), WOOD)
        k.box((0, sx * 3.5, 10.4), (7, 0.2, 1.2), WOOD)
    hip(k, 0, 0, 14.0, 6.6, 6.6, 3.4, THATCH, 1.0)
    k.cyl((0, 0, 18.4), 0.04, 0.04, 2.0, WOOD, 4)
    k.box((0.5, 0, 19.0), (1.0, 0.04, 0.6), SAFF)
    return k


def kit_gate():
    k = Kit()
    for sx in (-1, 1):
        k.box((sx * 9, 0, 4.5), (8, 12, 15), SAND)
        k.box((sx * 9, 0, 12.4), (8.6, 12.6, 0.6), WOOD)
        hip(k, sx * 9, 0, 12.7, 8, 12, 4.0, THATCH, 1.0)
    k.box((0, 0, 11.0), (10.5, 10, 1.0), WOOD)            # lintel and gallery
    for i in range(7):
        k.cyl((-4.5 + i * 1.5, -5.0, 13.0), 0.18, 0.18, 3.0, WOOD, 6)
    hip(k, 0, 0, 14.5, 10, 10, 3.2, THATCH, 0.8)
    for sx in (-1, 1):                                    # open door leaves
        k.box((sx * 4.6, -3.0, 4.5), (0.4, 4.6, 9), WOOD, sx * 0.9)
    k.torana(0, -9.0, 0.0, 9.0, 8.0, WOOD, 2, 0.8)       # festival torana outside the gate
    for i in range(14):
        k.box((-4.5 + i * 0.7, -9.0, 7.0 - 0.5 * math.sin(i / 13 * math.pi)), (0.35, 0.05, 0.5), SAFF if i % 2 else RED)
    return k


def kit_house_brick(rng):
    """Two storeys: brick ground floor, timber-and-plaster upper, tiled hip roof, front veranda."""
    k = Kit()
    w, d = rng.uniform(8, 11), rng.uniform(7, 9)
    k.box((0, 0, 1.8), (w, d, 3.6), SAND)
    k.box((0, 0, 3.7), (w + 0.4, d + 0.4, 0.25), WOOD)
    k.box((0, 0, 5.4), (w, d, 3.2), PLASTER)
    for i in range(int(w / 2) + 1):
        k.box((-w / 2 + i * w / int(w / 2), -d / 2 - 0.08, 5.4), (0.25, 0.2, 3.2), WOOD)
    k.box((0, -d / 2 - 0.1, 1.3), (1.4, 0.2, 2.6), WOOD)
    k.box((-w * 0.3, -d / 2 - 0.1, 5.4), (1.0, 0.2, 1.2), WOOD)
    k.box((w * 0.3, -d / 2 - 0.1, 5.4), (1.0, 0.2, 1.2), WOOD)
    hip(k, 0, 0, 7.0, w, d, 2.6, RED if rng.random() < 0.5 else THATCH, 0.9)
    for sx in (-1, 1):
        k.cyl((sx * w * 0.42, -d / 2 - 1.4, 1.8), 0.15, 0.15, 3.6, WOOD, 6)
    k.box((0, -d / 2 - 1.4, 3.7), (w, 2.9, 0.15), THATCH)
    return k


def kit_house_daub(rng):
    """Single storey wattle-and-daub hut with gabled thatch."""
    k = Kit()
    w, d = rng.uniform(5.5, 8), rng.uniform(4.5, 6)
    k.box((0, 0, 0.25), (w + 0.6, d + 0.6, 0.5), GROUND)
    k.box((0, 0, 1.6), (w, d, 2.7), PLASTER if rng.random() < 0.6 else GROUND)
    k.box((0, -d / 2 - 0.06, 1.3), (1.0, 0.15, 2.0), WOOD)
    gable(k, 0, 0, 2.9, w, d, 2.4, THATCH, 0.7)
    return k


def kit_house_court(rng):
    """Courtyard house: four ranges round an open court."""
    k = Kit()
    W = rng.uniform(13, 16)
    for (cx, cy, w, d) in ((0, -W / 2 + 2, W, 4), (0, W / 2 - 2, W, 4), (-W / 2 + 2, 0, 4, W - 8), (W / 2 - 2, 0, 4, W - 8)):
        k.box((cx, cy, 1.7), (w, d, 3.4), SAND if rng.random() < 0.5 else PLASTER)
        if w > d:
            gable(k, cx, cy, 3.4, w, d, 1.8, THATCH, 0.5)
        else:
            k.box((cx, cy, 3.6), (w + 0.6, d, 0.4), THATCH)
    k.box((0, -W / 2 - 0.05, 1.3), (1.6, 0.2, 2.6), WOOD)
    k.box((0, 0, 0.05), (W - 8, W - 8, 0.1), GROUND)
    tree(k, 0, 0, 0, 7, rng, 0.8)
    return k


def kit_stall(rng):
    k = Kit()
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl((sx * 1.6, sy * 1.2, 1.3), 0.07, 0.07, 2.6, WOOD, 6)
    k.box((0, 0, 2.7), (3.8, 3.0, 0.08), rng.choice((SAFF, RED, PLASTER)), 0.0)
    k.box((0, -0.6, 0.45), (3.0, 1.2, 0.9), WOOD)
    for i in range(5):
        pot(k, -1.2 + i * 0.6, -0.6, 0.9, 0.7, rng.choice((GROUND, BRONZE, SAFF)))
    return k


def kit_festival_span():
    """Two poles across a street with a sagging string of saffron and red pennants and a clay lamp each."""
    k = Kit()
    for sx in (-1, 1):
        k.cyl((sx * 6.5, 0, 3.5), 0.1, 0.08, 7.0, WOOD, 6)
        k.box((sx * 6.5, 0, 7.1), (0.3, 0.3, 0.2), GOLD)
        k.box((sx * 6.5, 0, 1.0), (0.6, 0.6, 0.15), GROUND)
        pot(k, sx * 6.5, 0, 1.08, 0.5, GROUND)
    n = 22
    for i in range(n):
        t = (i + 0.5) / n
        x = -6.5 + 13 * t
        z = 6.6 - 1.6 * math.sin(t * math.pi)
        k.box((x, 0, z), (13 / n, 0.03, 0.03), WOOD)
        k.box((x, 0, z - 0.3), (0.38, 0.03, 0.55), SAFF if i % 2 else RED)
    return k


def kit_torana_street():
    k = Kit()
    k.torana(0, 0, 0, 10.0, 8.5, WOOD, 3, 0.9)
    for i in range(16):
        k.box((-5 + i * 0.66, -0.5, 7.8 - 0.6 * math.sin(i / 15 * math.pi)), (0.4, 0.05, 0.5), SAFF if i % 2 else GOLD)
    return k


def kit_lamp_pillar():
    k = Kit()
    k.box((0, 0, 0.3), (1.0, 1.0, 0.6), SAND)
    k.cyl((0, 0, 2.2), 0.18, 0.12, 3.2, WOOD, 8)
    for a in range(4):
        x, y = math.cos(a * math.pi / 2) * 0.5, math.sin(a * math.pi / 2) * 0.5
        k.box((x / 2, y / 2, 3.2), (abs(x) + 0.08, abs(y) + 0.08, 0.06), WOOD)
        pot(k, x, y, 3.25, 0.35, GROUND)
    return k


def kit_granary():
    k = Kit()
    k.box((0, 0, 0.4), (20, 8, 0.8), SAND)
    k.box((0, 0, 2.8), (19, 7, 4.0), GROUND)
    gable(k, 0, 0, 4.8, 19, 7, 3.0, THATCH, 0.8)
    for i in range(4):
        k.box((-7 + i * 4.6, -3.6, 2.0), (1.4, 0.2, 2.4), WOOD)
    return k


def kit_arsenal_wall():
    k = Kit()
    k.box((0, 0, 4.0), (12.2, 3.0, 8.0), SAND)
    k.box((0, 0, 8.2), (12.6, 3.4, 0.4), WOOD)
    for i in range(6):
        k.box((-5 + i * 2, 0, 8.9), (1.0, 3.0, 1.0), SAND)
    return k


def palace_shell(k, burnt=False):
    """Lac palace, 46 x 28 m, two storeys, front -Y, back wall at local y=+14 (against the rampart)."""
    W, D = 46.0, 28.0
    rng = random.Random(11)
    # vented plinth with straw packed in the openings (17147-17152)
    k.box((0, 0, 0.7), (W + 4, D + 2, 1.4), SAND if not burnt else CHAR)
    for i in range(14):
        x = -W / 2 + 2 + i * (W - 4) / 13
        k.box((x, -D / 2 - 1.02, 0.7), (1.2, 0.1, 0.6), THATCH if not burnt else CHAR)
    k.box((0, -D / 2 - 3, 0.45), (14, 4, 0.9), SAND)  # front steps
    k.box((0, -D / 2 - 4.5, 0.2), (12, 2, 0.4), SAND)
    if burnt:
        # charred stumps of posts, collapsed beams, ash and melted-lac crust; tunnel hatch open
        for i in range(12):
            for j in range(3):
                x, y = -W / 2 + i * W / 11, -D / 2 + j * D / 2
                h = rng.uniform(0.5, 4.5)
                k.box((x, y, 1.4 + h / 2), (0.55, 0.55, h), CHAR)
        for j in range(9):
            a = rng.uniform(-0.6, 0.6)
            k.box((rng.uniform(-18, 18), rng.uniform(-10, 10), 1.8 + rng.uniform(0, 1.2)), (rng.uniform(6, 14), 0.4, 0.4), CHAR, a)
        k.box((0, 0, 1.55), (W - 1, D - 1, 0.3), CHAR)
        for j in range(30):
            k.blob((rng.uniform(-20, 20), rng.uniform(-11, 11), 1.6), rng.uniform(0.8, 2.2), GROUND, 1, 0.3, 0.3, rng)
        for j in range(8):
            k.blob((rng.uniform(-20, 20), -D / 2 + rng.uniform(-0.5, 1), 1.6), rng.uniform(0.4, 0.9), LAC, 1, 0.4, 0.4, rng)
        k.box((0, 0, 1.5), (2.2, 2.2, 0.35), GROUND)       # opened tunnel mouth (dark pit edge)
        k.box((0, 0, 1.3), (1.6, 1.6, 0.4), CHAR)
        k.box((14.5, 0, 1.4 + 3.5), (7, 6, 7), SAND)        # brick hearth stack survives
        return
    # ground storey: lac-plastered walls with timber posts and carved screens
    k.box((0, 0, 1.4 + 2.4), (W, D, 4.8), LAC)
    for i in range(16):
        x = -W / 2 + i * W / 15
        for sy in (-1, 1):
            k.box((x, sy * (D / 2 + 0.12), 3.8), (0.45, 0.3, 4.8), WOOD)
    for i in range(14):
        x = -W / 2 + (i + 0.5) * W / 14 + W / 15 * 0.0
        if abs(x) < 3:
            continue
        for g in range(5):                                   # jali lattice
            k.box((x, -D / 2 - 0.2, 2.6 + g * 0.45), (1.6, 0.08, 0.07), WOOD)
        for g in range(4):
            k.box((x - 0.6 + g * 0.4, -D / 2 - 0.2, 3.5), (0.07, 0.08, 1.9), WOOD)
        pot(k, x, -D / 2 - 0.35, 1.55, 0.3, GOLD)            # clay lamp per bay
    k.box((0, -D / 2 - 0.2, 3.2), (3.0, 0.3, 3.6), WOOD)     # door
    k.torana(0, -D / 2 - 0.9, 1.4, 4.0, 5.2, WOOD, 2, 0.6)
    # floor band and upper storey with veranda
    k.box((0, 0, 6.35), (W + 3, D + 3, 0.5), WOOD)
    k.box((0, 1.0, 6.6 + 2.0), (W - 4, D - 4, 4.0), LAC)
    for i in range(18):
        x = -W / 2 - 1 + i * (W + 2) / 17
        k.cyl((x, -D / 2 - 1.2, 8.6), 0.18, 0.16, 4.0, WOOD, 8)
    k.box((0, -D / 2 - 1.2, 7.3), (W + 2, 0.15, 0.9), WOOD)   # veranda rail
    for i in range(40):
        k.box((-W / 2 + i * W / 39, -D / 2 - 1.2, 7.1), (0.08, 0.1, 0.8), WOOD)
    k.box((0, 0, 10.7), (W + 4, D + 4, 0.3), WOOD)
    hip(k, 0, 0, 10.85, W + 2, D + 2, 6.5, RED, 1.2)          # lacquered shingle roof
    hip(k, 0, -2, 15.5, 14, 8, 4.5, RED, 0.8)                 # raised central pavilion
    for x in (-8, 0, 8):
        k.kalash(x, -2, 19.6 if x == 0 else 17.8, 0.55, GOLD)
    # ghee pots stacked under the east eave and a hidden niche of straw and resin pots
    for i in range(4):
        for j in range(3 - (i % 2)):
            pot(k, W / 2 + 1.6, -8 + i * 1.2, 1.4 + j * 0.55, 0.85, GROUND)
    for i in range(6):
        k.box((-W / 2 - 1.5, -10 + i * 2.2, 2.0), (1.4, 1.8, 1.2), THATCH)
    # tunnel mouth: planks flush with the floor at the centre (17401-17402)
    for i in range(6):
        k.box((-0.75 + i * 0.3, 0, 1.43), (0.27, 2.0, 0.06), WOOD)


def kit_palace(burnt=False):
    k = Kit()
    palace_shell(k, burnt)
    return k


def kit_tunnel_seg():
    """10 m cutaway of the miner's tunnel: earth block with a 1.5 x 1.7 m channel, roof cut away, roots and a lamp.
    Local top at z=0 (ground), channel floor at z=-5.5."""
    k = Kit()
    rng = random.Random(5)
    k.box((0, 0, -6.5), (18, 10.2, 2.0), GROUND)            # below floor
    for sx in (-1, 1):
        k.box((sx * (0.75 + 4.25), 0, -2.75), (8.5, 10.2, 5.5), GROUND)
    k.box((0, 0, -5.45), (1.5, 10.2, 0.1), MOSS)             # trodden floor
    # remaining roof shoulders show the arch line of the cut
    for sx in (-1, 1):
        k.box((sx * 0.55, 0, -3.75), (0.4, 10.2, 0.25), GROUND)
    for i in range(7):                                       # hanging roots
        x = rng.uniform(-0.7, 0.7)
        y = rng.uniform(-4.8, 4.8)
        k.limb((x, y, -3.6), (x + rng.uniform(-0.2, 0.2), y + rng.uniform(-0.3, 0.3), -4.4 - rng.uniform(0, 0.4)), 0.04, 0.01, BARK, 5)
    pot(k, 0.65, 0, -5.4, 0.35, GROUND)                      # clay lamp in a niche
    return k


def kit_tunnel_mouth():
    """Exit at the forest edge: a low pit with an earth lip, brush and planks."""
    k = Kit()
    rng = random.Random(8)
    k.box((0, 0, -0.6), (4.5, 4.5, 1.4), GROUND)
    k.box((0, 0, -0.1), (2.0, 2.4, 0.4), BARK)
    for i in range(5):
        k.box((-0.8 + i * 0.4, 1.8, 0.15), (0.35, 2.2, 0.06), WOOD, rng.uniform(-0.2, 0.2))
    for i in range(6):
        k.blob((rng.uniform(-2.5, 2.5), rng.uniform(-2.5, 2.5), 0.3), rng.uniform(0.6, 1.0), FOLIAGE, 1, 0.3, 0.6, rng)
    return k


def kit_sal(seed, h):
    k = Kit()
    rng = random.Random(seed)
    k.limb((0, 0, -0.5), (0, 0, h * 0.72), h * 0.022, h * 0.012)
    for i in range(6):
        a = rng.uniform(0, 6.28)
        z = h * rng.uniform(0.6, 0.95)
        r = h * rng.uniform(0.08, 0.16)
        k.blob((math.cos(a) * r, math.sin(a) * r, z), h * rng.uniform(0.11, 0.16), FOLIAGE, 1, 0.3, 0.75, rng)
    k.blob((0, 0, h * 0.95), h * 0.13, FOLIAGE, 1, 0.3, 0.8, rng)
    return k


def kit_tree(seed, h, banyan=False):
    k = Kit()
    tree(k, 0, 0, 0, h, random.Random(seed), 1.0 if not banyan else 1.3, FOLIAGE, banyan)
    return k


def kit_haystack():
    k = Kit()
    k.lathe([(2.0, 0), (2.1, 1.6), (1.4, 3.0), (0.1, 4.0)], (0, 0, 0), THATCH, 12)
    return k


def kit_boat(L=12):
    k = Kit()
    k.box((0, 0, 0.35), (2.4, L, 0.7), WOOD)
    for sy in (-1, 1):
        k.box((0, sy * (L / 2 + 0.6), 0.6), (1.6, 1.4, 0.6), WOOD)
    k.box((0, 0, 1.3), (2.2, 3.5, 0.08), THATCH)
    for sx in (-1, 1):
        k.cyl((sx * 0.9, 0, 1.0), 0.05, 0.05, 0.7, WOOD, 4)
    return k


def kit_ghat():
    k = Kit()
    for i in range(8):
        k.box((0, i * 1.4, -0.4 - i * 0.6 + 2.5), (40, 1.4, 1.0), SAND)
    for i in range(10):                                      # timber landing jetty
        k.cyl((-2 + (i % 2) * 4, 12 + (i // 2) * 4, -1.0), 0.2, 0.2, 4.0, WOOD, 6)
    k.box((0, 20, 0.6), (5, 22, 0.3), WOOD)
    k.cyl((14, 2, 5), 0.12, 0.1, 10, WOOD, 6)
    k.box((15, 2, 9.4), (2.0, 0.04, 1.0), SAFF)
    tree(k, -24, -6, 2, 16, random.Random(4), 1.3, FOLIAGE, True)
    return k


def kit_reeds():
    k = Kit()
    rng = random.Random(2)
    for i in range(30):
        x, y = rng.uniform(-6, 6), rng.uniform(-3, 3)
        k.limb((x, y, -0.5), (x + rng.uniform(-0.4, 0.4), y, rng.uniform(1.5, 3.0)), 0.04, 0.01, GRASS, 4)
    return k


def kit_hamlet_hut():
    k = Kit()
    k.lathe([(2.6, 0), (2.6, 2.2)], (0, 0, 0), GROUND, 12)
    k.lathe([(3.3, 0), (0.15, 2.8)], (0, 0, 2.1), THATCH, 12)
    return k


# ------------------------------------------------------------------ material tweaks
def tune_materials():
    def recolor(name, rgb, rough=None):
        m = bpy.data.materials[name]
        for n in m.node_tree.nodes:
            if n.type == "VALTORGB":
                n.color_ramp.elements[0].color = (*[c * 0.85 for c in rgb], 1)
                n.color_ramp.elements[1].color = (*[min(1, c * 1.15) for c in rgb], 1)
            if n.type == "BSDF_PRINCIPLED" and rough is not None:
                n.inputs["Roughness"].default_value = rough
        m.diffuse_color = (*rgb, 1)
    srgb = lambda h: tuple(((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (0, 2, 4))  # noqa: E731
    recolor("MAT_Red", srgb("A2332A"), 0.18)      # glossy lac
    recolor("MAT_Moss", (0.52, 0.40, 0.20), 0.95)  # straw thatch / ripe barley
    recolor("MAT_Blue", (0.025, 0.022, 0.02), 0.9)  # charcoal
    recolor("MAT_Marble", (0.80, 0.74, 0.62), 0.8)  # lime plaster, matte
    recolor("MAT_Sandstone", (0.55, 0.30, 0.18), 0.9)  # fired brick


# ------------------------------------------------------------------ layout
def build(cli):
    W = World("L_Varanavata", seed=7)
    WL.materials(haze_rgb=(0.86, 0.80, 0.74), haze_dist=3200.0, haze_max=0.6, haze_strength=0.45)
    tune_materials()
    rng = random.Random(7)
    cols = {}

    def col(name, hidden=False):
        if name not in cols:
            c = bpy.data.collections.new(name)
            W.col.children.link(c)
            c.hide_render = hidden
            c.hide_viewport = hidden
            cols[name] = c
        return cols[name]

    def put(piece, x, y, z=None, yaw=0.0, s=1.0, c="VNV_Town"):
        if z is None:
            z = ground_z(x, y)
        ob = W.put(piece, x, y, z, yaw, s)
        W.col.objects.unlink(ob)
        col(c).objects.link(ob)
        return ob

    # pieces
    W.piece("terrain", kit_terrain())
    W.piece("terrain_lid", kit_lid())
    W.piece("water", kit_water())
    W.piece("outer_plain", kit_outer())
    W.piece("rampart", kit_rampart())
    W.piece("watchtower", kit_watchtower())
    W.piece("gate", kit_gate())
    hr = random.Random(21)
    for i in range(3):
        W.piece(f"house_brick_{i}", kit_house_brick(hr))
        W.piece(f"house_daub_{i}", kit_house_daub(hr))
    for i in range(2):
        W.piece(f"house_court_{i}", kit_house_court(hr))
        W.piece(f"stall_{i}", kit_stall(hr))
    W.piece("festival_span", kit_festival_span())
    W.piece("torana_street", kit_torana_street())
    W.piece("lamp_pillar", kit_lamp_pillar())
    W.piece("granary", kit_granary())
    W.piece("arsenal_wall", kit_arsenal_wall())
    W.piece("lac_palace_day", kit_palace(False))
    W.piece("lac_palace_burnt", kit_palace(True))
    W.piece("tunnel_seg", kit_tunnel_seg())
    W.piece("tunnel_mouth", kit_tunnel_mouth())
    for i in range(3):
        W.piece(f"sal_{i}", kit_sal(30 + i, 24 + 4 * i))
    W.piece("tree_kadamba", kit_tree(41, 13))
    W.piece("tree_banyan", kit_tree(42, 16, True))
    W.piece("haystack", kit_haystack())
    W.piece("boat", kit_boat())
    W.piece("ghat", kit_ghat())
    W.piece("reeds", kit_reeds())
    W.piece("hamlet_hut", kit_hamlet_hut())

    put("terrain", 0, 0, 0, c="VNV_Terrain")
    put("terrain_lid", 0, 0, 0, c="VNV_TunnelLid")
    put("water", 0, 0, 0, c="VNV_Terrain")
    put("outer_plain", 0, 0, 0, c="VNV_Terrain")
    col("VNV_TunnelLid").hide_render = not cli["lid"]
    col("VNV_TunnelLid").hide_viewport = not cli["lid"]

    # rampart ring with gate at the south
    per = math.pi * (3 * (RX + RY) - math.sqrt((3 * RX + RY) * (RX + 3 * RY)))
    n = int(per / 15.5)
    for i in range(n):
        t = 2 * math.pi * i / n
        x, y = RX * math.cos(t), RY * math.sin(t)
        if abs(x) < 16 and y < 0:
            continue
        nx, ny = math.cos(t) / RX, math.sin(t) / RY
        yaw = math.degrees(math.atan2(nx, -ny))
        put("watchtower" if i % 9 == 0 else "rampart", x, y, ground_z(x, y) - 0.5, yaw, c="VNV_Walls")
    put("gate", 0, -RY, ground_z(0, -RY) - 0.3, 0, c="VNV_Walls")

    # arsenal enclosure (brick rampart) and its granaries
    x0, x1, y0, y1 = ARS
    for side in range(4):
        if side in (0, 1):
            yy = y0 if side == 0 else y1
            for j in range(int((x1 - x0) / 12)):
                xx = x0 + 6 + j * 12
                put("arsenal_wall", xx, yy, 6.0, 0, c="VNV_Arsenal")
        else:
            xx = x0 if side == 2 else x1
            for j in range(int((y1 - y0) / 12)):
                yy = y0 + 6 + j * 12
                if side == 2 and abs(yy - 180) < 7:
                    continue  # arsenal gate on the town side
                put("arsenal_wall", xx, yy, 6.0, 90, c="VNV_Arsenal")
    for gx, gy in ((200, 150), (290, 150), (200, 215), (290, 215)):
        put("granary", gx, gy, 6.0, 0, c="VNV_Arsenal")

    # lac palace: day state visible, burnt state in a toggle collection at the same spot
    burnt = cli["state"] == "burnt"
    put("lac_palace_day", PALACE[0], PALACE[1], 6.0, 0, c="VNV_LacPalace_Day")
    put("lac_palace_burnt", PALACE[0], PALACE[1], 6.0, 0, c="VNV_LacPalace_Burnt")
    for name, hid in (("VNV_LacPalace_Day", burnt), ("VNV_LacPalace_Burnt", not burnt)):
        col(name).hide_render = hid
        col(name).hide_viewport = hid

    # the miner's tunnel: cutaway run from the palace floor north to the forest edge
    y = TUN_Y0 - 5
    while y < TUN_Y1 + 5:
        put("tunnel_seg", TUN_X, y + 5, min(ground_z(TUN_X - 10, y + 5), ground_z(TUN_X + 10, y + 5)) + 0.2, 0, c="VNV_Tunnel")
        y += 10
    put("tunnel_mouth", TUN_X, TUN_Y1 + 6, c="VNV_Tunnel")

    # festival street (gate to square) and market square
    for yy in range(int(-RY) + 20, -40, 14):
        put("festival_span", 0, yy, ground_z(0, yy), 0, c="VNV_Festival")
    for yy in range(int(-RY) + 30, -40, 70):
        put("torana_street", 0, yy + 7, ground_z(0, yy + 7), 0, c="VNV_Festival")
    for yy in range(int(-RY) + 24, -40, 28):
        for sx in (-1, 1):
            put("lamp_pillar", sx * 7.5, yy, c="VNV_Festival")
    srng = random.Random(9)
    for i in range(6):
        for j in range(5):
            x, y = -40 + i * 16 + srng.uniform(-2, 2), -28 + j * 13 + srng.uniform(-2, 2)
            if abs(x) < 6:
                continue
            put(f"stall_{(i + j) % 2}", x, y, yaw=srng.choice((0, 90, 180, 270)), c="VNV_Market")
    put("tree_banyan", 0, 8, c="VNV_Market")

    # houses on a jittered grid between streets (every 48 m, 9 m wide; festival street 15 m)
    houses = 0
    pal_x0, pal_x1, pal_y0, pal_y1 = 175, 315, 55, 112
    for gy in range(int(-RY), int(RY), 13):
        for gx in range(int(-RX), int(RX), 13):
            x, y = gx + rng.uniform(-2, 2), gy + rng.uniform(-2, 2)
            if (x / (RX - 22)) ** 2 + (y / (RY - 22)) ** 2 > 1:
                continue
            mx, my = (x + 24) % 48, (y + 24) % 48
            if mx < 6 or mx > 42 or my < 6 or my > 42:
                continue
            if abs(x) < 14 and y < 0:
                continue
            if -55 < x < 55 and -40 < y < 40:
                continue
            if x0 - 8 < x < x1 + 8 and y0 - 8 < y < y1 + 8:
                continue
            if pal_x0 < x < pal_x1 and pal_y0 - 45 < y < pal_y1:
                continue
            if abs(x - TUN_X) < 14 and y > y1:
                continue
            r = rng.random()
            dx = min(mx, 48 - mx)
            dy = min(my, 48 - my)
            if dx < dy:
                yaw = 90 if mx < 24 else 270
            else:
                yaw = 0 if my < 24 else 180
            if abs(x) < 30 and y < 0:
                yaw = 90 if x < 0 else 270  # face the festival street
            piece = (f"house_brick_{rng.randrange(3)}" if r < 0.42 else
                     f"house_court_{rng.randrange(2)}" if r < 0.52 else f"house_daub_{rng.randrange(3)}")
            if r > 0.97:
                piece = "tree_kadamba"
            put(piece, x, y, yaw=yaw + rng.uniform(-3, 3), c="VNV_Town")
            houses += 1

    # palace garden trees
    for i in range(10):
        put("tree_kadamba", (pal_x0 + 4) if i % 2 else (pal_x1 - 4), pal_y0 - 30 + (i // 2) * 16, yaw=rng.uniform(0, 360), s=rng.uniform(0.8, 1.1), c="VNV_LacPalace_Grounds")

    # forest beyond the north wall: sal belt thickening toward the Ganga
    trees = 0
    for i in range(5200):
        x = rng.uniform(-1500, 1500)
        y = rng.uniform(300, GANGA_Y0 - 150)
        s = (x / RX) ** 2 + (y / RY) ** 2
        if s < 1.45:
            continue
        dens = sstep(300, 520, y) * (1 - 0.6 * sstep(900, 1500, abs(x)))
        if rng.random() > dens:
            continue
        if abs(x - TUN_X) < 10 and y < TUN_Y1 + 12:
            continue
        p = rng.random()
        piece = f"sal_{rng.randrange(3)}" if p < 0.82 else ("tree_kadamba" if p < 0.95 else "tree_banyan")
        put(piece, x, y, ground_z(x, y) - 0.3, rng.uniform(0, 360), rng.uniform(0.8, 1.2), c="VNV_Forest")
        trees += 1
    # far bank tree line beyond the Ganga
    for i in range(420):
        x = rng.uniform(-1600, 1600)
        y = rng.uniform(GANGA_Y1 + 60, 1590)
        put(f"sal_{rng.randrange(3)}", x, y, ground_z(x, y) - 0.3, rng.uniform(0, 360), rng.uniform(0.9, 1.3), c="VNV_FarBank")
        trees += 1

    # fields: haystacks, field trees, hamlets
    for i in range(900):
        x, y = rng.uniform(-1550, 1550), rng.uniform(-1550, 300)
        s = (x / RX) ** 2 + (y / RY) ** 2
        if s < 1.5 or abs(x) < 14 or math.hypot(x + 620, y + 520) < 75:
            continue
        p = rng.random()
        piece = "haystack" if p < 0.55 else ("tree_kadamba" if p < 0.85 else "tree_banyan")
        put(piece, x, y, ground_z(x, y) - 0.2, rng.uniform(0, 360), rng.uniform(0.8, 1.2), c="VNV_Fields")
    for hx, hy in ((-900, -700), (850, -450), (-1100, 150), (1000, -1100), (-300, -1250)):
        for j in range(14):
            x, y = hx + rng.uniform(-45, 45), hy + rng.uniform(-45, 45)
            put("hamlet_hut", x, y, ground_z(x, y) - 0.2, rng.uniform(0, 360), c="VNV_Fields")

    # Ganga crossing: ghat and landing, ferry boats, reeds along both banks
    gx = -150.0
    put("ghat", gx, GANGA_Y0 - 30, ground_z(gx, GANGA_Y0 - 30) - 1.0, 0, c="VNV_Ganga")
    for (bx, by, yaw) in ((gx + 6, GANGA_Y0 + 2, 5), (gx - 8, GANGA_Y0 + 4, -10), (gx + 40, GANGA_Y0 + 120, 80), (gx - 200, GANGA_Y0 + 70, 100)):
        put("boat", bx, by, WATER_Z - 0.1, yaw, c="VNV_Ganga")
    for i in range(160):
        x = rng.uniform(-1550, 1550)
        y = rng.choice((GANGA_Y0 + rng.uniform(-10, 20), GANGA_Y1 + rng.uniform(-20, 10)))
        if abs(x - gx) < 40 and y < GANGA_Y0 + 30:
            continue
        put("reeds", x, y, WATER_Z, rng.uniform(0, 360), c="VNV_Ganga")
    for i in range(40):
        a = rng.uniform(0, 6.28)
        put("reeds", -620 + 55 * math.cos(a), -520 + 55 * math.sin(a), WATER_Z, rng.uniform(0, 360), 0.7, c="VNV_Fields")
    return W, houses, trees


def setup_render(sc, samples):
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
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 85
    try:
        sc.view_settings.view_transform = "Standard"
        sc.view_settings.look = "Medium High Contrast"
    except TypeError:
        sc.view_settings.view_transform = "Standard"


def main():
    cli = args()
    t0 = time.time()
    W, houses, trees = build(cli)
    W.sky(16, 245, zenith=(0.22, 0.42, 0.80), horizon=(0.92, 0.84, 0.74), glow=(1.0, 0.78, 0.55),
          glow_power=10.0, glow_strength=0.9, ground=(0.45, 0.40, 0.30), sun_strength=3.2, sun_rgb=(1.0, 0.88, 0.72))
    cams = {
        "wide": ((-170.0, -860.0, 150.0), (110.0, 230.0, 0.0), 28),
        "hero": ((318.0, -20.0, 48.0), (248.0, 160.0, 2.0), 30),
    }
    cam_objs = {}
    for key, (loc, tgt, lens) in cams.items():
        co = W.camera(loc, tgt, lens)
        co.name = f"CAM_VNV_{key}"
        cam_objs[key] = co
    build_s = time.time() - t0

    # stats
    tris = {n: sum(len(p.vertices) - 2 for p in me.polygons) for n, me in W.meshes.items()}
    inst = {}
    for row in W.layout:
        inst[row["piece"]] = inst.get(row["piece"], 0) + 1
    hidden_pieces = {"terrain_lid", "lac_palace_burnt" if cli["state"] == "day" else "lac_palace_day"}
    instanced = sum(tris[p] * c for p, c in inst.items() if p not in hidden_pieces)

    os.makedirs(BLEND_DIR, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BLEND_DIR, "varanavata.blend"), compress=True)

    renders = []
    idx_path = os.path.join(HERE, "world_index.json")
    json.dump({"instance_count": len(W.layout), "unique_tris": sum(tris.values()), "instanced_tris": instanced}, open(idx_path, "w"))
    print("built", len(W.layout), "instances", round(build_s, 1), "s", flush=True)
    if cli["render"]:
        sc = bpy.context.scene
        setup_render(sc, cli["samples"])
        os.makedirs(os.path.join(HERE, "renders"), exist_ok=True)
        for key, co in cam_objs.items():
            sc.camera = co
            path = os.path.join(HERE, "renders", f"L_Varanavata_{key}.jpg")
            sc.render.filepath = path
            t1 = time.time()
            bpy.ops.render.render(write_still=True)
            renders.append({"view": key, "file": f"renders/L_Varanavata_{key}.jpg", "seconds": round(time.time() - t1, 1)})
            print("rendered", key, round(time.time() - t1, 1), flush=True)

    idx = {
        "world": "L_Varanavata", "name": "L_Varanavata: the house of lac", "nb3": "World 7 (VNV)",
        "episode": "s2e06_the_house_of_lac", "seed": 7, "state": cli["state"], "tunnel_lid": cli["lid"],
        "terrain_size_m": TERR, "town_rampart_ellipse_m": [2 * RX, 2 * RY],
        "pieces": [{"name": n, "tris": tris[n], "instances": inst.get(n, 0)} for n in W.meshes],
        "instance_count": len(W.layout), "houses": houses, "trees": trees,
        "unique_tris": sum(tris.values()), "instanced_tris": instanced,
        "collections": sorted(bpy.data.collections.keys()),
        "toggles": {"VNV_LacPalace_Day/VNV_LacPalace_Burnt": "--state day|burnt", "VNV_TunnelLid": "--tunnel-lid"},
        "cameras": {k: {"loc": v[0], "target": v[1], "lens": v[2]} for k, v in cams.items()},
        "build_seconds": round(build_s, 1), "renders": renders,
        "blend": os.path.join(BLEND_DIR, "varanavata.blend"),
    }
    json.dump(idx, open(os.path.join(HERE, "world_index.json"), "w"), indent=1)
    print("instances", len(W.layout), "houses", houses, "trees", trees, "instanced tris", instanced, "build s", round(build_s, 1))


main()
