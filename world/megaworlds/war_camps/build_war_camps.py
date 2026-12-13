"""CMP: the Kurukshetra war camps (World 19) -- procedural megaworld.

Usage: mw_bpy.sh build_war_camps.py -- <out_dir> [--no-render] [--samples N]
  out_dir: renders/ and world_index.json go here (the .blend goes to /mnt/project-files/megaworlds/war_camps/).

Pandava camp (south, ~1.6 x 1.0 km, stockaded) on the Hiranwati, Kaurava camp (north, across the plain) with
Duryodhana's red war tent, the bed of arrows between them. Metres, Z up, Y north, kit fronts face -Y.
"""
import json
import math
import os
import random
import sys
import time

import bpy
from mathutils import Vector

REPO = "/home/claude/mahabharat"
sys.path.insert(0, os.path.join(REPO, "world/cities"))
import worldlib as wl  # noqa: E402
from worldlib import (Kit, World, MARBLE, SAND, GOLD, SAFF, RED, WOOD, BRONZE, WATER,  # noqa: E402
                      FOLIAGE, BARK, GROUND, GRASS)

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv and not argv[0].startswith("--") else os.path.join(REPO, "world/megaworlds/war_camps")
NO_RENDER = "--no-render" in argv
SAMPLES = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 16
BLEND_DIR = "/mnt/project-files/megaworlds/war_camps"

T0 = time.time()
SLUG = "war_camps"
TERRAIN = 7000.0

# extra material slots beyond worldlib's 15
TENTLIT, CHAR, REED, FLAME, CLOTH, ASH = 15, 16, 17, 18, 19, 20
EXTRA = ["MAT_TentLit", "MAT_Char", "MAT_Reed", "MAT_Flame", "MAT_Cloth", "MAT_Ash"]


def extra_materials():
    def mk(name):
        m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        return m, nt.nodes, nt.links, nt.nodes.new("ShaderNodeOutputMaterial")

    # lit tent cloth: translucent cream (takes a lamp shadow from inside) plus a warm inner glow
    m, N, L, o = mk("MAT_TentLit")
    p = N.new("ShaderNodeBsdfPrincipled")
    p.inputs["Base Color"].default_value = (0.85, 0.72, 0.52, 1)
    p.inputs["Roughness"].default_value = 0.85
    tr = N.new("ShaderNodeBsdfTranslucent")
    tr.inputs["Color"].default_value = (1.0, 0.62, 0.25, 1)
    em = N.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.52, 0.16, 1)
    em.inputs["Strength"].default_value = 0.8
    mx = N.new("ShaderNodeMixShader"); mx.inputs[0].default_value = 0.35
    L.new(p.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2])
    ad = N.new("ShaderNodeAddShader")
    L.new(mx.outputs[0], ad.inputs[0]); L.new(em.outputs[0], ad.inputs[1])
    L.new(ad.outputs[0], o.inputs["Surface"])
    m.diffuse_color = (1.0, 0.6, 0.25, 1)

    def plain(name, rgb, rough, emit=None, es=0.0):
        m, N, L, o = mk(name)
        p = N.new("ShaderNodeBsdfPrincipled")
        tc = N.new("ShaderNodeTexCoord")
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.8
        L.new(tc.outputs["Object"], nz.inputs["Vector"])
        rp = N.new("ShaderNodeValToRGB")
        rp.color_ramp.elements[0].color = (*[c * 0.75 for c in rgb], 1)
        rp.color_ramp.elements[1].color = (*[min(1, c * 1.2) for c in rgb], 1)
        L.new(nz.outputs["Fac"], rp.inputs["Fac"]); L.new(rp.outputs["Color"], p.inputs["Base Color"])
        p.inputs["Roughness"].default_value = rough
        if emit:
            p.inputs["Emission Color"].default_value = (*emit, 1)
            p.inputs["Emission Strength"].default_value = es
        L.new(p.outputs[0], o.inputs["Surface"])
        m.diffuse_color = (*rgb, 1)

    plain("MAT_Char", (0.025, 0.02, 0.018), 0.95)
    plain("MAT_Reed", (0.55, 0.45, 0.25), 0.9)
    plain("MAT_Cloth", (0.78, 0.70, 0.56), 0.9)
    plain("MAT_Ash", (0.16, 0.14, 0.13), 1.0)
    m, N, L, o = mk("MAT_Flame")
    em = N.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.55, 0.15, 1)
    em.inputs["Strength"].default_value = 30.0
    L.new(em.outputs[0], o.inputs["Surface"])


def piece(w, name, k):
    me = w.piece(name, k)
    for n in EXTRA:
        me.materials.append(bpy.data.materials[n])
    return me


# ---------- kit helpers ----------

def prism(k, c, wx, dy, h, m):
    """Triangular ridge roof along X, base at c (z), ridge height h."""
    x, y, z = c
    bm = k.bm
    a = [bm.verts.new((x - wx / 2, y - dy / 2, z)), bm.verts.new((x + wx / 2, y - dy / 2, z)),
         bm.verts.new((x + wx / 2, y + dy / 2, z)), bm.verts.new((x - wx / 2, y + dy / 2, z))]
    r = [bm.verts.new((x - wx / 2, y, z + h)), bm.verts.new((x + wx / 2, y, z + h))]
    for f in ((a[0], a[1], r[1], r[0]), (a[2], a[3], r[0], r[1]), (a[1], a[2], r[1]), (a[3], a[0], r[0]),
              (a[3], a[2], a[1], a[0])):
        bm.faces.new(f).material_index = m


def pyramid(k, c, s, h, m):
    x, y, z = c
    bm = k.bm
    a = [bm.verts.new((x + sx * s / 2, y + sy * s / 2, z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    t = bm.verts.new((x, y, z + h))
    for i in range(4):
        bm.faces.new((a[i], a[(i + 1) % 4], t)).material_index = m
    bm.faces.new(list(reversed(a))).material_index = m


def ridge_tent(k, w, d, wall, roof, m_wall, m_roof, stripes=None):
    if stripes:
        n = 6
        for i in range(n):
            k.box((-w / 2 + w * (i + 0.5) / n, 0, wall / 2), (w / n, d, wall), stripes[i % 2])
    else:
        k.box((0, 0, wall / 2), (w, d, wall), m_wall)
    prism(k, (0, 0, wall), w + 0.4, d + 0.5, roof, m_roof)
    for sx in (-1, 1):
        k.cyl((sx * w / 2, 0, (wall + roof + 0.6) / 2), 0.06, 0.05, wall + roof + 0.6, WOOD, 6)
    k.box((0, -d / 2 - 0.02, wall * 0.42), (w * 0.22, 0.04, wall * 0.84), BRONZE)  # door flap shadow


def pavilion(k, s, wall, roof, m_wall, m_roof, finial=GOLD, flag=SAFF):
    k.box((0, 0, wall / 2), (s, s, wall), m_wall)
    pyramid(k, (0, 0, wall), s + 0.8, roof, m_roof)
    k.cyl((0, 0, wall + roof + 1.2), 0.08, 0.06, 2.6, WOOD, 6)
    k.blob((0, 0, wall + roof + 0.4), 0.35, finial, 1, 0.0)
    k.box((0.6, 0, wall + roof + 2.1), (1.2, 0.04, 0.7), flag)


def build_kit(w):
    rng = random.Random(11)
    # common soldiers' ridge tents
    k = Kit(); ridge_tent(k, 5.0, 3.6, 1.4, 1.6, CLOTH, CLOTH); piece(w, "tent_cream", k)
    k = Kit(); ridge_tent(k, 5.0, 3.6, 1.4, 1.6, TENTLIT, TENTLIT); piece(w, "tent_lit", k)
    k = Kit(); ridge_tent(k, 5.0, 3.6, 1.4, 1.6, CLOTH, SAFF, stripes=(SAFF, CLOTH)); piece(w, "tent_stripe", k)
    k = Kit(); ridge_tent(k, 5.0, 3.6, 1.4, 1.6, CLOTH, RED, stripes=(RED, CLOTH)); piece(w, "tent_redstripe", k)
    # royal tent (row of five): striped saffron/lit walls, gold finials
    k = Kit(); ridge_tent(k, 9.0, 6.0, 2.2, 2.6, TENTLIT, SAFF, stripes=(SAFF, TENTLIT))
    for sx in (-1, 1):
        k.blob((sx * 4.5, 0, 5.7), 0.3, GOLD, 1, 0.0)
    k.box((0, -3.6, 0.08), (10, 1.6, 0.16), WOOD)
    piece(w, "tent_royal", k)
    # Dhrishtadyumna's larger tent (with low bed inside under the cloth)
    k = Kit(); pavilion(k, 12.0, 3.0, 4.5, TENTLIT, SAFF)
    k.box((0, 2.0, 0.35), (2.2, 1.0, 0.7), WOOD); k.box((0, 2.0, 0.75), (2.0, 0.9, 0.12), CLOTH)
    piece(w, "tent_commander", k)
    # council tent
    k = Kit(); pavilion(k, 9.0, 2.6, 3.4, CLOTH, CLOTH, GOLD, RED); piece(w, "tent_council", k)
    # Duryodhana's red war tent
    k = Kit(); pavilion(k, 18.0, 4.0, 7.0, RED, RED, GOLD, GOLD)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl((sx * 9.6, sy * 9.6, 4.5), 0.18, 0.15, 9.0, GOLD, 8)
    piece(w, "tent_war_red", k)
    k = Kit(); pavilion(k, 9.0, 2.6, 3.4, RED, RED, GOLD, GOLD); piece(w, "tent_kaurava_council", k)
    # stockade section: 10 m of posts with cloth screen, -Y face outward
    k = Kit()
    for i in range(11):
        k.cyl((-5 + i, 0, 1.9), 0.13, 0.11, 3.8, WOOD, 6)
        k.cyl((-5 + i, 0, 3.9), 0.0, 0.12, 0.3, WOOD, 6)
    k.box((0, 0.05, 2.4), (10, 0.05, 1.6), CLOTH)
    k.box((0, 0, 3.3), (10, 0.12, 0.12), WOOD); k.box((0, 0, 1.4), (10, 0.12, 0.12), WOOD)
    k.box((0, -3.0, -0.6), (10, 2.4, 1.2), ASH)  # ditch shadow strip
    piece(w, "stockade", k)
    # gate arch (timber torana + cloth banners + torches)
    k = Kit(); k.torana(0, 0, 0, 10.0, 9.0, WOOD, 3, 1.8)
    for sx in (-1, 1):
        k.box((sx * 3.4, -0.95, 5.0), (1.0, 0.05, 3.2), SAFF)
        k.cyl((sx * 7.5, -1.5, 1.5), 0.07, 0.05, 3.0, WOOD, 6)
        k.blob((sx * 7.5, -1.5, 3.25), 0.28, FLAME, 1, 0.2, 1.6, rng)
    piece(w, "gate", k)
    # torch stand
    k = Kit(); k.cyl((0, 0, 1.4), 0.06, 0.04, 2.8, WOOD, 6); k.cyl((0, 0, 2.85), 0.16, 0.1, 0.18, BRONZE, 8)
    k.blob((0, 0, 3.15), 0.24, FLAME, 1, 0.25, 1.7, rng); piece(w, "torch", k)
    # cooking fire
    k = Kit()
    for i in range(8):
        a = i * math.pi / 4
        k.blob((math.cos(a) * 0.8, math.sin(a) * 0.8, 0.12), 0.2, ASH, 1, 0.2)
    k.blob((0, 0, 0.35), 0.45, FLAME, 1, 0.3, 1.4, rng); piece(w, "fire", k)
    # chariot (no driver): box body, two spoked-disc wheels, pole, standard
    k = Kit()
    k.box((0, 0, 1.4), (1.8, 1.5, 1.0), WOOD); k.box((0, 0.2, 2.0), (1.8, 0.1, 0.5), GOLD)
    for sx in (-1, 1):
        k.cyl((sx * 1.05, 0, 0.75), 0.75, 0.75, 0.12, WOOD, 14, wl.Matrix.Rotation(math.pi / 2, 4, "Y"))
    k.limb((0, -0.7, 1.0), (0, -4.2, 0.9), 0.07, 0.06, WOOD, 6)
    k.limb((0.6, 0.6, 1.8), (0.6, 0.6, 5.0), 0.04, 0.04, WOOD, 5); k.box((0.95, 0.6, 4.6), (0.7, 0.03, 0.5), SAFF)
    for sx in (-1, 1):
        k.box((sx * 1.05, -0.5, 0.1), (0.2, 0.3, 0.2), WOOD)  # wheel chocks
    piece(w, "chariot", k)
    # horse proxy
    k = Kit()
    k.box((0, 0, 1.35), (0.55, 1.6, 0.6), BARK)
    k.limb((0, -0.75, 1.5), (0, -1.15, 2.1), 0.18, 0.12, BARK, 6)
    k.box((0, -1.35, 2.05), (0.24, 0.55, 0.26), BARK)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl((sx * 0.18, sy * 0.62, 0.55), 0.07, 0.05, 1.1, BARK, 5)
    k.limb((0, 0.8, 1.5), (0, 1.05, 0.8), 0.06, 0.03, BARK, 4)
    piece(w, "horse", k)
    # horse-line tether post + rope rail (10 m)
    k = Kit(); k.box((0, 0, 1.0), (10, 0.05, 0.05), WOOD)
    for sx in (-1, 1):
        k.cyl((sx * 5, 0, 0.6), 0.08, 0.08, 1.2, WOOD, 6)
    k.box((0, 1.4, 0.25), (9, 0.8, 0.5), REED)  # fodder trough
    piece(w, "tether", k)
    # elephant proxy
    k = Kit()
    k.blob((0, 0, 2.3), 1.3, ASH, 2, 0.05, 0.85, rng)
    k.box((0, 0, 2.3), (2.0, 3.4, 1.8), ASH)
    k.blob((0, -1.9, 2.8), 0.85, ASH, 2, 0.05, 1.0, rng)
    k.limb((0, -2.5, 2.6), (0, -2.8, 0.5), 0.25, 0.12, ASH, 6)
    for sx in (-1, 1):
        k.box((sx * 0.75, -2.0, 2.9), (0.15, 0.9, 1.1), ASH)
        for sy in (-1, 1):
            k.cyl((sx * 0.65, sy * 1.1, 0.8), 0.3, 0.28, 1.6, ASH, 8)
    k.box((0, 0, 3.4), (1.8, 2.2, 0.1), RED)  # caparison
    piece(w, "elephant", k)
    # elephant stall shed (thatch roof on posts), 8 m bay
    k = Kit()
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl((sx * 4, sy * 3.5, 2.6), 0.15, 0.13, 5.2, WOOD, 6)
    prism(k, (0, 0, 5.2), 8.6, 8.0, 2.0, REED)
    piece(w, "stall", k)
    # supply heap (fodder / fuel)
    k = Kit(); k.blob((0, 0, 0.6), 2.2, REED, 2, 0.15, 0.45, rng); k.blob((2.2, 0.6, 0.4), 1.4, WOOD, 1, 0.2, 0.4, rng)
    piece(w, "heap", k)
    # burned tent frame: charred poles, ridge pole fallen at one end, scraps of cloth
    k = Kit()
    k.cyl((-2.5, 0, 1.4), 0.08, 0.05, 2.8, CHAR, 6)
    k.limb((2.5, 0.1, 0.0), (2.2, 0.4, 1.3), 0.08, 0.05, CHAR, 6)
    k.limb((-2.5, 0, 2.8), (2.2, 0.4, 1.3), 0.06, 0.05, CHAR, 6)
    k.limb((-2.5, 0, 2.8), (-2.4, -1.9, 0.0), 0.03, 0.02, CHAR, 4)
    k.box((-1.0, 0.9, 0.02), (2.6, 1.8, 0.04), ASH)
    k.box((-2.3, -1.0, 0.45), (0.5, 0.03, 0.9), CHAR)
    piece(w, "tent_burned", k)
    k = Kit(); k.cyl((0, 0, 1.6), 0.1, 0.07, 3.2, CHAR, 6); k.cyl((0, 0, 0.03), 4.5, 4.5, 0.06, ASH, 12)
    for i in range(6):
        a = i * math.pi / 3 + 0.3
        k.limb((0, 0, 3.1), (math.cos(a) * 4.2, math.sin(a) * 4.2, rng.uniform(0.0, 1.2)), 0.05, 0.04, CHAR, 4)
    piece(w, "pavilion_burned", k)
    k = Kit(); k.cyl((0, 0, 0), 6.0, 6.0, 0.08, ASH, 10); k.cyl((1.5, 1.0, 0.03), 3.0, 3.0, 0.08, CHAR, 8)
    piece(w, "ashpatch", k)
    # empty reed sleeping mats, a row of six
    k = Kit()
    for i in range(6):
        k.box((-4.5 + i * 1.8, rng.uniform(-0.15, 0.15), 0.025), (0.9, 2.0, 0.05), REED, rng.uniform(-0.08, 0.08))
    piece(w, "mats", k)
    # the bed of arrows (empty plate): raised bed of standing shafts, three-shaft pillow
    k = Kit()
    for i in range(160):
        x = rng.uniform(-1.0, 1.0); y = rng.uniform(-0.4, 0.4)
        k.limb((x, y, 0.0), (x + rng.uniform(-0.08, 0.08), y + rng.uniform(-0.08, 0.08), 1.1 + rng.uniform(-0.05, 0.05)),
               0.012, 0.01, WOOD, 3)
    for i in range(3):
        k.limb((1.15, -0.15 + i * 0.15, 0), (1.2, -0.15 + i * 0.15, 1.35), 0.015, 0.012, WOOD, 3)
    for i in range(12):
        a = i * math.pi / 6
        k.box((math.cos(a) * 6.5, math.sin(a) * 6.5, -0.3), (1.6, 0.6, 0.6), ASH, a + math.pi / 2)
    piece(w, "arrow_bed", k)
    # trees (three variants)
    for i in range(3):
        k = Kit(); wl.tree(k, 0, 0, 0, 14 + 4 * i, random.Random(40 + i), 1.0 + 0.15 * i, FOLIAGE, banyan=(i == 2))
        piece(w, f"tree{i}", k)
    # far painted ridge card (low hills band), 400 m wide
    k = Kit()
    bm = k.bm
    pts = [(-200 + 400 * i / 24, (26 + 14 * math.sin(i * 0.45) + 5 * math.sin(i * 1.3)) * math.sin(math.pi * i / 24) ** 0.4) for i in range(25)]
    lo = [bm.verts.new((x, 0, -5)) for x, _ in pts]
    hi = [bm.verts.new((x, 0, z)) for x, z in pts]
    for i in range(24):
        bm.faces.new((lo[i], lo[i + 1], hi[i + 1], hi[i])).material_index = GRASS
    k.open_surface = True
    piece(w, "ridge", k)


# ---------- terrain ----------

def river_x(y):
    return 1150 + 120 * math.sin(y / 420.0) + 50 * math.sin(y / 150.0 + 1.0)


def height(x, y):
    h = 1.4 * math.sin(x / 210.0) * math.cos(y / 260.0) + 0.8 * math.sin(x / 95.0 + y / 130.0)
    h += min(45.0, 0.00005 * max(0.0, math.hypot(x, y) - 2600) ** 2)  # gentle rim, capped  # rise at far edges
    d = abs(x - river_x(y))
    if d < 60:
        h -= 3.5 * (1 - (d / 60) ** 2)
    return h


def main():
    w = World(SLUG, seed=19)
    wl.materials(haze_rgb=(0.30, 0.22, 0.32), haze_dist=2200.0, haze_max=0.75, haze_strength=0.3,
                 water_rgb=(0.05, 0.08, 0.14))
    extra_materials()
    # earthier ground for the plain
    build_kit(w)
    rng = w.rng
    k = Kit(); k.terrain(TERRAIN, 280, height, GRASS); piece(w, "terrain", k)
    w.put("terrain")
    k = Kit(); k.plane((0, 0, 0), 600, TERRAIN, WATER); piece(w, "river", k)
    w.put("river", 1150, 0, -1.6)

    counts = {}

    def put(name, x, y, yaw=0.0, s=1.0, dz=0.0):
        counts[name] = counts.get(name, 0) + 1
        return w.put(name, x, y, height(x, y) + dz, yaw, s)

    # ---- Pandava camp: x [-800, 800], y [-1200, -200]
    X0, X1, Y0, Y1 = -800, 800, -1200, -200
    burned = lambda x, y: x < -430 and y < -880                      # noqa: E731
    royal = lambda x, y: abs(x) < 190 and y > -560                    # noqa: E731
    animals = lambda x, y: x > 470 or x < -620                        # noqa: E731
    avenue = lambda x, y: abs(x) < 9 or abs(y + 700) < 9             # noqa: E731
    lights = []
    # stockade + gates
    gates = [(0, Y1, 0), (0, Y0, 180), (X0, -700, 90), (X1, -700, 270)]
    for (ax, ay, bx, by, yaw) in ((X0, Y1, X1, Y1, 0), (X1, Y0, X0, Y0, 180), (X0, Y0, X0, Y1, 270), (X1, Y1, X1, Y0, 90)):
        L = math.hypot(bx - ax, by - ay); n = int(L / 10)
        for i in range(n):
            t = (i + 0.5) / n
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            if any(math.hypot(x - gx, y - gy) < 8 for gx, gy, _ in gates):
                continue
            # local -Y faces outward
            out_yaw = {0: 180, 180: 0, 270: 270, 90: 90}[yaw]
            put("stockade", x, y, out_yaw)
    for gx, gy, gyaw in gates:
        put("gate", gx, gy, gyaw + 180 if gyaw in (0, 180) else gyaw)
        for sx in (-12, 12):
            put("torch", gx + (sx if gyaw in (0, 180) else 0), gy + (sx if gyaw in (90, 270) else 0))
    lights.append((0, Y1 - 3, 4.0, 400))

    # soldiers' tents in blocks
    y = Y0 + 14
    row = 0
    while y < Y1 - 12:
        row += 1
        if row % 7 == 0:
            y += 10; continue
        x = X0 + 12
        col = 0
        while x < X1 - 10:
            col += 1
            if col % 12 == 0 or avenue(x, y) or royal(x, y) or animals(x, y):
                x += 8.5; continue
            jx, jy = rng.uniform(-0.7, 0.7), rng.uniform(-0.6, 0.6)
            if burned(x, y):
                r = rng.random()
                if r < 0.55:
                    put("tent_burned", x + jx, y + jy, rng.uniform(-12, 12) + (180 if row % 2 else 0))
                elif r < 0.9:
                    put("mats", x + jx, y + jy, 90 + rng.uniform(-5, 5))
            else:
                r = rng.random()
                nm = "tent_lit" if r < 0.38 else ("tent_stripe" if r < 0.5 else "tent_cream")
                put(nm, x + jx, y + jy, rng.uniform(-4, 4) + (180 if row % 2 else 0))
                if col % 9 == 4 and row % 3 == 1:
                    put("fire", x + 4.2, y + 4.5)
            x += 8.5
        y += 10.5
    # supply heaps along the cross avenue
    for x in range(-760, 470, 40):
        if abs(x) > 30:
            put("heap", x, -700 + rng.choice((-16, 16)), rng.uniform(0, 360), rng.uniform(0.8, 1.3))
    # burned zone extras: blackened pavilions, ash ground
    for i in range(260):
        put("ashpatch", rng.uniform(-775, -440), rng.uniform(-1185, -885), rng.uniform(0, 360), rng.uniform(0.7, 1.6), 0.06)
    for i in range(10):
        put("pavilion_burned", rng.uniform(-760, -460), rng.uniform(-1160, -900), rng.uniform(0, 360))
    # royal compound: five royal tents in a row, Dhrishtadyumna's tent, council tents, torch ring
    for i in range(5):
        put("tent_royal", -60 + 30 * i, -290, 180)
        lights.append((-60 + 30 * i, -297, 3.0, 120))
    put("tent_commander", -140, -330, 180)
    lights.append((-140, -340, 4.0, 200))
    for i, (cx, cy) in enumerate(((60, -440), (100, -470), (140, -440), (-60, -470))):
        put("tent_council", cx, cy, 180 + rng.uniform(-5, 5))
    for i in range(40):
        a = 2 * math.pi * i / 40
        put("torch", 100 + 58 * math.cos(a), -455 + 58 * math.sin(a))
    lights.append((100, -455, 6.0, 600))
    for i in range(12):
        put("tent_stripe", -170 + 14 * (i % 6), -400 - 14 * (i // 6), 180)
    # chariot parks (east)
    for bx in (520, 650):
        for by in range(-1150, -260, 110):
            for i in range(8):
                for j in range(9):
                    put("chariot", bx + i * 6.5 + rng.uniform(-0.3, 0.3), by + j * 8.5, 180 + rng.uniform(-6, 6))
    # horse lines (east, between parks)
    for lx in (595, 745):
        for ly in range(-1170, -230, 14):
            put("tether", lx, ly, 0)
            for i in range(5):
                put("horse", lx - 4 + i * 2.0 + rng.uniform(-0.2, 0.2), ly - 1.0, 180 + rng.uniform(-15, 15))
    # elephant stalls (west)
    for sx in (-760, -690):
        for sy in range(-860, -230, 10):
            put("stall", sx, sy, 90)
            put("elephant", sx, sy, 90 + rng.uniform(-8, 8))
    # torches along the avenues
    for t in range(-1180, -210, 30):
        put("torch", 12, t); put("torch", -12, t)
    for t in range(-780, 790, 30):
        put("torch", t, -688); put("torch", t, -712)

    # ---- Kaurava camp: x [-750, 750], y [1150, 1950]
    for yy in range(1180, 1940, 11):
        for xx in range(-740, 740, 9):
            if abs(xx) < 10 or (abs(xx) < 110 and yy < 1320) or (xx // 9) % 13 == 0:
                continue
            r = rng.random()
            nm = "tent_lit" if r < 0.25 else ("tent_redstripe" if r < 0.45 else "tent_cream")
            put(nm, xx + rng.uniform(-0.7, 0.7), yy + rng.uniform(-0.6, 0.6), rng.uniform(-4, 4))
    put("tent_war_red", 0, 1230, 0)
    lights.append((0, 1214, 5.0, 900))
    for i, cx in enumerate((-60, 60, -90, 90)):
        put("tent_kaurava_council", cx, 1265 + 30 * (i // 2), 0)
    for i in range(28):
        a = 2 * math.pi * i / 28
        put("torch", 42 * math.cos(a), 1240 + 42 * math.sin(a))
    for bx in range(-700, 700, 140):
        for i in range(6):
            for j in range(4):
                put("chariot", bx + i * 6.5, 1140 - j * 9, rng.uniform(-6, 6))

    # ---- between the camps: the bed of arrows with its torch ring
    put("arrow_bed", 320, 420, 30)
    for i in range(10):
        a = 2 * math.pi * i / 10
        put("torch", 320 + 9 * math.cos(a), 420 + 9 * math.sin(a))
    lights.append((320, 420, 3.0, 300))

    # ---- river belt trees and scattered groves
    for i in range(700):
        yy = rng.uniform(-2400, 2400)
        side = rng.choice((-1, 1))
        xx = river_x(yy) + side * rng.uniform(70, 260)
        put(f"tree{rng.randrange(3)}", xx, yy, rng.uniform(0, 360), rng.uniform(0.7, 1.3), -0.3)
    for g in range(25):
        gx, gy = rng.uniform(-2300, 900), rng.choice((rng.uniform(-2400, -1350), rng.uniform(-100, 1000), rng.uniform(2050, 2400)))
        for i in range(rng.randint(8, 25)):
            put(f"tree{rng.randrange(3)}", gx + rng.gauss(0, 50), gy + rng.gauss(0, 50), rng.uniform(0, 360), rng.uniform(0.7, 1.2), -0.3)
    # far ridges ring (painted band)
    for i in range(36):
        a = 2 * math.pi * i / 36
        R = 3300 + rng.uniform(-120, 120)
        ob = w.put("ridge", R * math.cos(a), R * math.sin(a), height(R * math.cos(a), R * math.sin(a)) - 4, math.degrees(a) + 90, rng.uniform(1.6, 2.4))
        counts["ridge"] = counts.get("ridge", 0) + 1

    # ---- point lights (lamp glow pools at hero areas, torches are emissive)
    for i, (lx, ly, lz, en) in enumerate(lights):
        ld = bpy.data.lights.new(f"Lamp{i}", "POINT"); ld.energy = en * 40; ld.color = (1.0, 0.6, 0.25); ld.shadow_soft_size = 0.5
        lo = bpy.data.objects.new(f"Lamp{i}", ld); lo.location = (lx, ly, height(lx, ly) + lz)
        bpy.context.scene.collection.objects.link(lo)

    # ---- dusk sky: sun just below the western horizon, violet-blue zenith
    w.sky(sun_elev=1.5, sun_azim=285, zenith=(0.02, 0.05, 0.16), horizon=(0.55, 0.26, 0.16), glow=(1.0, 0.42, 0.12),
          glow_power=14.0, glow_strength=1.3, disc=False, ground=(0.04, 0.035, 0.035), sun_strength=0.5,
          sun_rgb=(1.0, 0.5, 0.25), curve=0.28)
    return w, counts


def tri_count(me):
    return sum(len(p.vertices) - 2 for p in me.polygons)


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
    except Exception:
        pass
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    sc.render.resolution_percentage = 100
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    sc.view_settings.exposure = 0.2
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 85


if __name__ == "__main__":
    w, counts = main()
    sc = bpy.context.scene
    cams = {
        "wide": w.camera((1500, -2000, 260), (-150, 150, 0), lens=26),
        "hero": w.camera((-380, -1300, 34), (-560, -930, 2), lens=30),
    }
    for nm, c in cams.items():
        c.name = f"Cam_{nm}"
    os.makedirs(BLEND_DIR, exist_ok=True)
    t_build = time.time() - T0
    setup_render(sc, SAMPLES)
    sc.camera = cams["wide"]
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BLEND_DIR, f"{SLUG}.blend"), compress=True)
    rsec = {}
    if not NO_RENDER:
        os.makedirs(os.path.join(OUT, "renders"), exist_ok=True)
        for nm in ("wide", "hero"):
            t = time.time()
            sc.camera = cams[nm]
            sc.render.filepath = os.path.join(OUT, "renders", f"WarCamps_{nm}.jpg")
            try:
                bpy.ops.render.render(write_still=True)
            except RuntimeError:
                sc.cycles.use_denoising = False
                bpy.ops.render.render(write_still=True)
            rsec[nm] = round(time.time() - t, 1)
            print("rendered", nm, rsec[nm])
    inst = sum(counts.values())
    uniq = {n: tri_count(me) for n, me in w.meshes.items()}
    inst_tris = sum(uniq[n] * c for n, c in counts.items()) + uniq["terrain"] + uniq["river"]
    idx = {
        "world": SLUG, "name": "CMP: the Kurukshetra war camps", "nb3_section": "World 19 (CMP)",
        "episodes": ["s5e18_bed_of_arrows", "s6e19_the_wheel_formation", "s6e21_the_anjalika", "s7e23_the_night_raid"],
        "pieces": {n: {"tris": uniq[n], "instances": counts.get(n, 1)} for n in uniq},
        "instance_count": inst, "unique_triangles": sum(uniq.values()), "instanced_triangles": inst_tris,
        "terrain_size_m": TERRAIN, "point_lights": len([o for o in bpy.data.objects if o.type == "LIGHT"]) - 1,
        "cameras": {nm: {"loc": [round(v, 1) for v in c.location], "lens": c.data.lens} for nm, c in cams.items()},
        "build_seconds": round(t_build, 1), "render_seconds": rsec, "samples": SAMPLES,
        "blend": os.path.join(BLEND_DIR, f"{SLUG}.blend"),
    }
    json.dump(idx, open(os.path.join(OUT, "world_index.json"), "w"), indent=1)
    print(json.dumps({k: idx[k] for k in ("instance_count", "unique_triangles", "instanced_triangles", "build_seconds", "render_seconds")}))
