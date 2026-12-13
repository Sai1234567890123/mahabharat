#!/usr/bin/env python3
"""The Chakravyuha (wheel formation) on Kurukshetra -- S6E19 / S6E20 set (PLAN-070).

Usage: mw_bpy.sh build_chakravyuha.py -- <out_dir> [--no-render] [--samples N]

A circular battle array about 1.5 km across on the open Kurukshetra plain: a west gate funnel lined with the
red-bannered princes' cars, concentric rings of chariots (4-horse teams, banners), war elephants with howdahs,
cavalry horses and shield walls with spear hedges, an open inner ring of trodden dust, and Duryodhana's
white-umbrella knot at the centre. No human figures: troop positions read as banners, shields and standards.
Ring count and geometry are our design (Ganguli B07 5326-5353 gives positions only). Fixed seed.
Local frame: array centre at (0,0), Y north, gate faces west (-X). Writes <out_dir>/<slug>.blend and
renders/world_index.json next to this script.
"""
import json
import math
import os
import random
import sys
import time

import bpy  # noqa: I001  (bpy first: as a module it provides bmesh)
import bmesh
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "world", "cities"))
import worldlib as WL  # noqa: E402
from worldlib import (Kit, World, MARBLE, SAND, GOLD, MALA, SAFF, RED, WOOD, BRONZE,  # noqa: E402
                      FOLIAGE, BARK, MOSS, GROUND, GRASS, BLUE)

SLUG = "chakravyuha"
T0 = time.time()
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OUT = argv[0] if argv and not argv[0].startswith("--") else f"/mnt/project-files/megaworlds/{SLUG}"
NO_RENDER = "--no-render" in argv
SAMPLES = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 16

R_OUT = 760.0          # outer ring radius (m)
GATE_HALF = math.radians(4.0)   # half-angle of the west gate opening
DUST_IN, DUST_OUT = 120.0, 250.0
TERRAIN = 4400.0


def ground_z(x, y):
    """Flat alluvial plain, 1-2 m swells, trodden slightly lower in the dust ring."""
    z = 0.8 * math.sin(x * 0.0021 + 0.7) * math.cos(y * 0.0017) + 0.35 * math.sin(x * 0.011 + y * 0.008)
    return z + 1.5


def ell(k, c, r, m, sub=1):
    mat = Matrix.Translation(c) @ Matrix.Diagonal((r[0], r[1], r[2], 1))
    k._paint(bmesh.ops.create_icosphere(k.bm, subdivisions=sub, radius=1.0, matrix=mat)["verts"], m)


ROTX = Matrix.Rotation(math.pi / 2, 4, "X")
ROTY = Matrix.Rotation(math.pi / 2, 4, "Y")


# ------------------------------------------------------------------ kit (fronts face -Y)
def horse(k, x, y, s=1.0, cloth=RED):
    ell(k, (x, y, 1.35 * s), (0.32 * s, 0.85 * s, 0.38 * s), WOOD)              # barrel
    k.limb((x, y - 0.7 * s, 1.5 * s), (x, y - 1.15 * s, 2.05 * s), 0.2 * s, 0.14 * s, WOOD, 6)  # neck
    ell(k, (x, y - 1.35 * s, 2.0 * s), (0.13 * s, 0.32 * s, 0.14 * s), WOOD)    # head
    for dx in (-0.18, 0.18):
        for dy in (-0.55, 0.55):
            k.cyl((x + dx * s, y + dy * s, 0.6 * s), 0.07 * s, 0.05 * s, 1.2 * s, WOOD, 5)
    k.box((x, y + 0.05 * s, 1.55 * s), (0.7 * s, 0.9 * s, 0.25 * s), cloth)     # caparison
    k.limb((x, y + 0.8 * s, 1.5 * s), (x, y + 1.15 * s, 0.9 * s), 0.07 * s, 0.03 * s, WOOD, 4)  # tail


def flag(k, x, y, z, h, w, m, pole=WOOD):
    k.cyl((x, y, z + h / 2), 0.06, 0.04, h, pole, 5)
    k.box((x + w / 2, y, z + h - 0.6), (w, 0.04, 1.0), m)
    k.cyl((x, y, z + h + 0.12), 0.11, 0.0, 0.25, GOLD, 5)


def kit_chariot(banner, umbrella=False):
    k = Kit()
    for sx in (-1, 1):  # two spoked wheels
        k.cyl((sx * 1.05, 0.6, 0.85), 0.85, 0.85, 0.12, WOOD, 14, ROTY)
        k.cyl((sx * 1.05, 0.6, 0.85), 0.18, 0.18, 0.3, BRONZE, 8, ROTY)
    k.cyl((0, 0.6, 0.85), 0.06, 0.06, 2.3, WOOD, 6, ROTY)        # axle
    k.box((0, 0.6, 1.35), (1.7, 1.4, 0.7), WOOD)                  # car box
    k.box((0, 0.0, 1.75), (1.7, 0.12, 0.5), GOLD)                 # front rail
    k.limb((0, 0.0, 1.2), (0, -4.2, 1.5), 0.07, 0.06, WOOD, 6)    # pole
    k.box((0, -3.9, 1.6), (2.2, 0.12, 0.12), WOOD)                # yoke
    for i, hx in enumerate((-0.95, -0.32, 0.32, 0.95)):
        horse(k, hx, -3.4, 0.95, cloth=banner if i % 2 else RED)
    flag(k, 0.6, 1.1, 1.7, 7.5, 1.6, banner)                      # dhvaja
    if umbrella:  # white chhatra over the car
        k.cyl((-0.3, 0.7, 4.0), 0.05, 0.05, 4.6, GOLD, 6)
        k.lathe([(0.0, 0.0), (2.2, 0.0), (2.0, 0.35), (1.2, 0.8), (0.0, 1.0)], (-0.3, 0.7, 5.6), MARBLE, 20)
        k.lathe([(2.2, 0.0), (2.25, -0.35), (2.2, -0.36)], (-0.3, 0.7, 5.6), GOLD, 20)
    return k


def kit_elephant(cloth):
    k = Kit()
    ell(k, (0, 0.3, 2.35), (1.05, 1.75, 1.15), MOSS, 2)            # body
    ell(k, (0, -1.55, 2.75), (0.8, 0.75, 0.8), MOSS, 2)            # head
    for sx in (-1, 1):
        ell(k, (sx * 0.85, -1.3, 2.85), (0.12, 0.6, 0.7), MOSS, 1)  # ears
        k.limb((sx * 0.3, -2.05, 2.35), (sx * 0.4, -2.75, 2.2), 0.08, 0.03, MARBLE, 5)  # tusks
        for dy in (-0.8, 1.3):
            k.cyl((sx * 0.6, dy, 0.8), 0.34, 0.3, 1.6, MOSS, 8)     # legs
    k.limb((0, -2.15, 2.6), (0, -2.55, 1.4), 0.22, 0.14, MOSS, 7)   # trunk
    k.limb((0, -2.55, 1.4), (0, -2.45, 0.35), 0.14, 0.09, MOSS, 6)
    k.box((0, 0.2, 3.25), (2.4, 2.6, 0.9), cloth)                  # caparison
    k.box((0, 0.2, 4.0), (1.5, 1.9, 0.7), WOOD)                    # howdah
    k.box((0, 0.2, 4.4), (1.6, 2.0, 0.12), GOLD)
    for sx in (-0.7, 0.7):
        for sy in (-0.7, 1.1):
            k.cyl((sx, sy, 4.9), 0.04, 0.04, 1.0, GOLD, 4)
    k.box((0, 0.2, 5.45), (1.7, 2.1, 0.12), cloth)                 # canopy
    flag(k, 0.6, 1.2, 4.3, 4.5, 1.3, cloth)
    return k


def kit_cavalry(cloth):
    k = Kit()
    horse(k, 0, 0, 1.0, cloth)
    k.cyl((0.35, 0.2, 2.4), 0.03, 0.02, 3.6, WOOD, 4)              # lance in its socket
    k.box((0.55, 0.2, 3.9), (0.45, 0.03, 0.3), cloth)              # pennon
    return k


def kit_shieldwall(m):
    """10 m of planted tall shields with a spear hedge behind (no bearers)."""
    k = Kit()
    for i in range(12):
        x = -5 + i * 0.85
        k.box((x, 0, 0.8), (0.72, 0.12, 1.6), m if i % 2 else WOOD)
        k.cyl((x, 0, 1.0), 0.14, 0.14, 0.06, BRONZE, 8, ROTX)       # boss
        k.cyl((x + 0.4, 0.5, 2.2), 0.025, 0.02, 4.4, WOOD, 4)       # spear
        k.cyl((x + 0.4, 0.5, 4.5), 0.05, 0.0, 0.3, BRONZE, 4)
    return k


def kit_standard(m, h=14.0):
    k = Kit()
    k.box((0, 0, 0.3), (1.2, 1.2, 0.6), WOOD)
    k.cyl((0, 0, h / 2), 0.12, 0.08, h, GOLD, 6)
    k.box((1.6, 0, h - 1.5), (3.2, 0.05, 2.2), m)
    k.box((1.6, 0, h - 3.0), (2.4, 0.05, 0.4), GOLD)
    k.lathe([(0.0, 0.0), (0.35, 0.1), (0.2, 0.5), (0.0, 0.8)], (0, 0, h), GOLD, 10)
    return k


def kit_drum_cart():
    k = Kit()
    for sx in (-1, 1):
        k.cyl((sx * 1.2, 0, 0.7), 0.7, 0.7, 0.12, WOOD, 12, ROTY)
    k.box((0, 0, 1.2), (2.2, 2.6, 0.4), WOOD)
    k.cyl((0, 0, 2.2), 0.9, 0.9, 1.6, RED, 14, ROTY)
    k.cyl((0, 0, 2.2), 0.95, 0.95, 0.1, GOLD, 14, ROTY)
    return k


def kit_tuft(rng):
    k = Kit()
    for _ in range(7):
        a = rng.uniform(0, 6.28)
        r = rng.uniform(0, 0.3)
        b = (math.cos(a) * r, math.sin(a) * r, 0)
        t = (b[0] + rng.uniform(-0.2, 0.2), b[1] + rng.uniform(-0.2, 0.2), rng.uniform(0.4, 0.9))
        k.limb(b, t, 0.04, 0.005, GRASS, 3)
    return k


def kit_dust(rng):
    k = Kit()
    ell(k, (0, 0, 0.0), (rng.uniform(6, 10), rng.uniform(4, 7), 0.35), SAND, 1)
    return k


def kit_tree(seed, banyan=False):
    r = random.Random(seed)
    k = Kit()
    WL.tree(k, 0, 0, 0, r.uniform(11, 16), r, 1.1, FOLIAGE, banyan)
    return k


def tris(me):
    return sum(len(p.vertices) - 2 for p in me.polygons)


# ------------------------------------------------------------------ build
W = World(SLUG, seed=1319)
rng = W.rng
WL.materials(haze_rgb=(0.84, 0.78, 0.68), haze_dist=5200.0, haze_max=0.6, haze_strength=0.55)
# warm the ground and sand slots toward Kurukshetra's dry ochre
for nm, col in (("MAT_Ground", (0.40, 0.33, 0.21)), ("MAT_Sandstone", (0.60, 0.48, 0.33)), ("MAT_Moss", (0.30, 0.28, 0.27))):
    m = bpy.data.materials[nm]
    for n in m.node_tree.nodes:
        if n.type == "VALTORGB":
            n.color_ramp.elements[0].color = (*[c * 0.85 for c in col], 1)
            n.color_ramp.elements[1].color = (*[min(1, c * 1.12) for c in col], 1)

# terrain: displaced grid, dust ring and gate approach painted as trodden earth
tk = Kit()
tk.terrain(TERRAIN, 220, ground_z, GROUND)
for f in tk.bm.faces:
    c = f.calc_center_median()
    r = math.hypot(c.x, c.y)
    if DUST_IN < r < DUST_OUT or (c.x < -R_OUT + 40 and c.x > -R_OUT - 500 and abs(c.y) < 45 + (-R_OUT - c.x) * 0.15):
        f.material_index = SAND
    elif r > R_OUT + 120 and math.sin(c.x * 0.004 + 1.3) * math.cos(c.y * 0.005) + 0.5 * math.sin(c.x * 0.013 + c.y * 0.009) > 0.75:
        f.material_index = GRASS
W.piece("Terrain", tk)
W.put("Terrain")

BANNERS = {"gold": GOLD, "saff": SAFF, "red": RED, "blue": BLUE, "white": MARBLE, "green": MALA}
for key, m in BANNERS.items():
    W.piece(f"Chariot_{key}", kit_chariot(m))
W.piece("Chariot_Umbrella", kit_chariot(MARBLE, umbrella=True))
for key in ("red", "saff", "blue"):
    W.piece(f"Elephant_{key}", kit_elephant(BANNERS[key]))
for key in ("red", "gold", "blue", "white"):
    W.piece(f"Cavalry_{key}", kit_cavalry(BANNERS[key]))
for key in ("red", "saff", "gold"):
    W.piece(f"ShieldWall_{key}", kit_shieldwall(BANNERS[key]))
for key in ("gold", "red", "white", "saff"):
    W.piece(f"Standard_{key}", kit_standard(BANNERS[key]))
W.piece("Standard_Tall", kit_standard(GOLD, 22.0))
W.piece("DrumCart", kit_drum_cart())
for i in range(3):
    W.piece(f"Tuft{i}", kit_tuft(random.Random(50 + i)))
for i in range(3):
    W.piece(f"Dust{i}", kit_dust(random.Random(80 + i)))
for i in range(3):
    W.piece(f"Tree{i}", kit_tree(100 + i, banyan=(i == 2)))


def in_gate(a):
    d = (a - math.pi + math.pi) % (2 * math.pi) - math.pi
    return abs(d) < GATE_HALF


def put_g(name, x, y, yaw, s=1.0):
    W.put(name, x, y, ground_z(x, y), yaw, s)


def ring(kind, r, spacing, keys, rows=1, row_gap=0.0, jitter=0.6, gate_extra=0.0, phase=0.0):
    """Units on a circle facing outward (front = -Y in the kit, so yaw points -Y along the radius)."""
    for row in range(rows):
        rr = r + row * row_gap
        n = int(2 * math.pi * rr / spacing)
        for i in range(n):
            a = 2 * math.pi * (i + phase + 0.5 * (row % 2)) / n
            dg = abs((a - math.pi + math.pi) % (2 * math.pi) - math.pi)
            if dg < GATE_HALF * (R_OUT / rr) + gate_extra:
                continue
            x = math.cos(a) * rr + rng.uniform(-jitter, jitter)
            y = math.sin(a) * rr + rng.uniform(-jitter, jitter)
            yaw = math.degrees(a) + 90.0 + rng.uniform(-6, 6)   # kit -Y now points outward
            put_g(f"{kind}_{rng.choice(keys)}", x, y, yaw)


# Ring design (outside in). Each ring faces outward; the gate gap runs through every ring at the west.
ring("ShieldWall", R_OUT + 8, 10.4, ["red", "saff", "gold"], rows=1, jitter=0.2)              # outer shield wall
ring("Chariot", R_OUT - 12, 14.0, ["gold", "saff", "red", "white"], rows=2, row_gap=-14, jitter=1.0)
ring("Elephant", R_OUT - 62, 13.0, ["red", "saff", "blue"], rows=1, jitter=1.0)
ring("Cavalry", R_OUT - 90, 4.2, ["red", "gold", "blue", "white"], rows=3, row_gap=-5, jitter=0.6)
ring("ShieldWall", R_OUT - 118, 10.4, ["gold", "red"], rows=1, jitter=0.2)
ring("Chariot", R_OUT - 150, 13.0, ["blue", "green", "white", "gold"], rows=2, row_gap=-14, jitter=1.0)
ring("Elephant", R_OUT - 205, 12.0, ["saff", "red"], rows=1, jitter=1.0)
ring("Cavalry", R_OUT - 232, 4.4, ["white", "gold"], rows=2, row_gap=-5, jitter=0.6)
ring("ShieldWall", R_OUT - 260, 10.4, ["saff", "gold"], rows=1, jitter=0.2)
ring("Chariot", R_OUT - 290, 12.0, ["gold", "red", "saff"], rows=2, row_gap=-13, jitter=1.0)
ring("Elephant", R_OUT - 345, 11.0, ["red", "blue"], rows=1, jitter=0.8)
ring("ShieldWall", R_OUT - 372, 10.4, ["red", "gold"], rows=1, jitter=0.2)
ring("Chariot", DUST_OUT + 8, 11.0, ["gold", "white"], rows=1, jitter=0.6)                   # inner rim of the dust ring
# standards spaced around each ring band
for r in (R_OUT - 40, R_OUT - 180, R_OUT - 318):
    n = int(2 * math.pi * r / 60)
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        if abs((a - math.pi + math.pi) % (2 * math.pi) - math.pi) < GATE_HALF * 2:
            continue
        put_g(f"Standard_{rng.choice(['gold', 'red', 'white', 'saff'])}", math.cos(a) * r, math.sin(a) * r,
              math.degrees(a) + 90)

# west gate funnel: the red-robed princes' cars (red banners) lining the approach, Drona at the head
gx = -R_OUT
for i in range(14):
    for side in (-1, 1):
        x = gx - 20 - i * 16
        y = side * (26 + i * 2.6)
        put_g("Chariot_red", x, y, -90 + side * 8 + rng.uniform(-5, 5))
        put_g("Cavalry_red", x - 7, y + side * 8, -90 + rng.uniform(-8, 8))
        if i % 3 == 0:
            put_g("Standard_red", x + 3, y + side * 14, -90)
for i in range(10):  # red shield walls running into the gate mouth
    for side in (-1, 1):
        put_g("ShieldWall_red", gx + 20 - i * 30, side * (40 + i * 4.5), 90 + side * 8)
put_g("Chariot_gold", gx - 270, 0, -90)              # Drona's car at the head of the array
put_g("Standard_Tall", gx - 262, 10, -90)
put_g("Standard_Tall", gx - 262, -10, -90)
for i in range(6):
    put_g("DrumCart", gx - 230 + i * 12, (-1) ** i * 62, -90)
# Jayadratha and the thirty sons just inside the gate (they close it in E19-07)
put_g("Chariot_blue", gx + 55, 22, -90)
put_g("Standard_Tall", gx + 60, 34, -90)
for i in range(30):
    a = math.pi + math.radians(rng.uniform(5, 14)) * (1 if i % 2 else -1)
    r = R_OUT - 70 - (i // 2) * 7
    put_g("Chariot_gold", math.cos(a) * r, math.sin(a) * r, -90 + rng.uniform(-10, 10))

# inner dust ring: scuffed patches, a few scattered wheels' worth of debris left out on purpose
for i in range(260):
    a = rng.uniform(0, 2 * math.pi)
    r = rng.uniform(DUST_IN + 5, DUST_OUT - 5)
    put_g(f"Dust{rng.randrange(3)}", math.cos(a) * r, math.sin(a) * r, rng.uniform(0, 360), rng.uniform(0.8, 1.6))

for i in range(90):
    x = rng.uniform(-R_OUT - 300, -R_OUT + 30)
    y = rng.uniform(-35, 35)
    put_g(f"Dust{rng.randrange(3)}", x, y, rng.uniform(0, 360), rng.uniform(0.6, 1.2))

# centre knot: Duryodhana under the white umbrella, ringed by Karna, Duhshasana, Kripa and the king's guard
put_g("Chariot_Umbrella", 0, 0, -90)
for name, a in (("Chariot_gold", 150), ("Chariot_red", 210), ("Chariot_white", 30)):
    put_g(name, 18 * math.cos(math.radians(a)), 18 * math.sin(math.radians(a)), -90)
ring("Chariot", 45, 10.0, ["gold", "white", "saff"], jitter=0.4)
ring("Elephant", 78, 11.0, ["saff", "red"], jitter=0.4)
ring("ShieldWall", DUST_IN - 8, 10.4, ["gold", "saff"], jitter=0.1)
for i in range(8):
    a = 2 * math.pi * i / 8
    put_g("Standard_Tall", 30 * math.cos(a), 30 * math.sin(a), math.degrees(a) + 90)

# grass tufts near the gate (for the low view) and open plain
for i in range(1800):
    x = rng.uniform(-R_OUT - 420, -R_OUT + 20)
    y = rng.uniform(-260, 260)
    if abs(y) < 45 + (-R_OUT - x) * 0.15 and x > -R_OUT - 500:
        continue
    put_g(f"Tuft{rng.randrange(3)}", x, y, rng.uniform(0, 360), rng.uniform(0.7, 1.4))
# scattered trees and groves on the plain beyond the array
for i in range(420):
    a = rng.uniform(0, 2 * math.pi)
    r = rng.uniform(R_OUT + 250, TERRAIN / 2 - 30)
    x, y = math.cos(a) * r, math.sin(a) * r
    if x < -R_OUT - 150 and abs(y) < 300:
        continue
    put_g(f"Tree{rng.randrange(3)}", x, y, rng.uniform(0, 360), rng.uniform(0.8, 1.3))
# far tree belt beyond the terrain edge (cheap horizon)
for i in range(360):
    a = 2 * math.pi * i / 360 + rng.uniform(-0.005, 0.005)
    r = TERRAIN / 2 + rng.uniform(-40, 60)
    W.put(f"Tree{rng.randrange(3)}", math.cos(a) * r, math.sin(a) * r, ground_z(0, 0), rng.uniform(0, 360), rng.uniform(1.6, 2.4))
# skirt of far ground so the horizon is not a cliff
sk = Kit()
sk.terrain(16000, 8, lambda x, y: 0.2, GROUND)
W.piece("FarPlain", sk)
W.put("FarPlain")

# ------------------------------------------------------------------ sky, cameras, stats
W.sky(sun_elev=30, sun_azim=135, zenith=(0.30, 0.45, 0.70), horizon=(0.92, 0.85, 0.74), glow=(1.0, 0.82, 0.55),
      glow_power=10.0, glow_strength=0.6, ground=(0.5, 0.42, 0.3), sun_strength=3.6, sun_rgb=(1.0, 0.9, 0.76))
W.exposure = 0.0

counts = {}
for row in W.layout:
    counts[row["piece"]] = counts.get(row["piece"], 0) + 1
uniq = {n: tris(m) for n, m in W.meshes.items()}
inst_tris = sum(uniq[n] * c for n, c in counts.items())
build_s = round(time.time() - T0, 1)
print(f"instances {len(W.layout)} unique_tris {sum(uniq.values())} instanced_tris {inst_tris} build {build_s}s")

CAMS = {
    "AerialWide": dict(loc=(-1250.0, -950.0, 700.0), target=(-100.0, 60.0, 0.0), lens=24),
    "WestGate": dict(loc=(-R_OUT - 175.0, -38.0, 3.8), target=(-R_OUT + 200.0, 8.0, 12.0), lens=30),
}
os.makedirs(OUT, exist_ok=True)
W.save(OUT)

render_s = {}
if not NO_RENDER:
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 1
    sc.cycles.samples = SAMPLES
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.max_bounces = 4
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except TypeError:
        pass
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 960, 540, 100
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        sc.view_settings.view_transform = "Standard"
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 85
    for name, c in CAMS.items():
        W.camera(c["loc"], c["target"], c["lens"])
        sc.camera.data.clip_end = 30000
        t = time.time()
        sc.render.filepath = os.path.join(HERE, "renders", f"Chakravyuha_{name}.jpg")
        try:
            bpy.ops.render.render(write_still=True)
        except RuntimeError as e:  # denoiser unavailable
            print("render retry without denoise:", e)
            sc.cycles.use_denoising = False
            bpy.ops.render.render(write_still=True)
        render_s[name] = round(time.time() - t, 1)
        print("rendered", name, render_s[name])

idx = {
    "world": SLUG, "name": "The Chakravyuha (wheel formation) on Kurukshetra",
    "episodes": ["s6e19_the_wheel_formation", "s6e20_night_battle"],
    "pieces": {n: {"tris": uniq[n], "instances": counts.get(n, 0)} for n in uniq},
    "instance_count": len(W.layout), "unique_tris": sum(uniq.values()), "instanced_tris": inst_tris,
    "terrain_size_m": TERRAIN, "array_diameter_m": round(2 * (R_OUT + 8)),
    "frame": "array centre (0,0); Y north; gate at west (-X); Z up; metres",
    "cameras": {n: {"loc": c["loc"], "target": c["target"], "lens": c["lens"]} for n, c in CAMS.items()},
    "build_seconds": build_s, "render_seconds": render_s, "samples": SAMPLES,
    "blend": os.path.join(OUT, f"{SLUG}.blend"),
}
if NO_RENDER and os.path.exists(os.path.join(HERE, "world_index.json")):
    pass
json.dump(idx, open(os.path.join(HERE, "world_index.json"), "w"), indent=1)
print("done", round(time.time() - T0, 1))
