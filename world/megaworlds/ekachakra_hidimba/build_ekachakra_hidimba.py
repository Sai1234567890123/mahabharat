"""Hidimba's sal forest and Ekachakra (VNV forest parts, S2E06/S2E07) -- procedural megaworld.

Usage: mw_bpy.sh build_ekachakra_hidimba.py -- <out_dir> [--no-render] [--samples N]
  out_dir: where renders/ and world_index.json go (normally this folder). The .blend goes to
  /mnt/project-files/megaworlds/ekachakra_hidimba/ekachakra_hidimba.blend.

Layout (metres, Z up, Y north, origin = terrain centre, 4 km square):
  Ekachakra village centre (800,-900) inside an earth embankment + palisade, gate to the NW;
  cart track from the gate to Vaka's clearing at the forest edge (150,-250);
  lotus lake (-700,600) with the great banyan on its SE shore and Hidimba's emergent sal nearby;
  sal forest everywhere else (tens of thousands of trees, geometry-node instances of 4 sal variants).
"""
import json
import math
import os
import random
import sys
import time

import bpy
import bmesh
from mathutils import Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "cities"))
import worldlib as wl  # noqa: E402
from worldlib import Kit, World, SAND, GOLD, SAFF, RED, WOOD, WATER, FOLIAGE, BARK, MOSS, GROUND, GRASS, BLUE, MARBLE  # noqa: E402

SLUG = "ekachakra_hidimba"
BLEND_DIR = f"/mnt/project-files/megaworlds/{SLUG}"
T0 = time.time()

# local re-look of a few slots (runtime only; worldlib file untouched)
wl.LOOK["MAT_Saffron"] = ((0.50, 0.38, 0.19), 0.95, 0.0, 0.25, 0.45)   # thatch straw
wl.LOOK["MAT_Sandstone"] = ((0.55, 0.40, 0.27), 0.95, 0.0, 0.15, 0.3)  # mud plaster walls
wl.LOOK["MAT_Marble"] = ((0.86, 0.82, 0.72), 0.8, 0.0, 0.06, 0.1)      # lime wash bands / rice
wl.LOOK["MAT_Blue"] = ((0.90, 0.48, 0.58), 0.6, 0.0, 0.1, 0.05)        # lotus pink
wl.LOOK["MAT_Foliage"] = ((0.09, 0.19, 0.05), 0.7, 0.0, 0.4, 0.4)
wl.LOOK["MAT_Moss"] = ((0.26, 0.27, 0.10), 0.9, 0.0, 0.35, 0.4)       # dry-season olive crowns
wl.LOOK["MAT_Red"] = ((0.48, 0.20, 0.12), 0.9, 0.0, 0.15, 0.3)        # fired brick (well)
wl.LOOK["MAT_Water"] = ((0.05, 0.20, 0.20), 0.05, 0.0, 0.0, 0.0)


def args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = {"out": a[0] if a and not a[0].startswith("--") else HERE, "render": "--no-render" not in a, "samples": 16}
    if "--samples" in a:
        out["samples"] = int(a[a.index("--samples") + 1])
    return out


# ---------------- terrain ----------------
SIZE = 4000.0
VIL = Vector((800.0, -900.0))
VR = 170.0
GATE = Vector((VIL.x - VR * 0.72, VIL.y + VR * 0.72))
CLR = Vector((150.0, -250.0))
LAKE = Vector((-700.0, 600.0))
LRX, LRY = 170.0, 115.0
BANYAN = Vector((-530.0, 470.0))
HSAL = Vector((-440.0, 575.0))
LAKE_Z = -3.2


def lake_d(x, y):
    return math.sqrt(((x - LAKE.x) / LRX) ** 2 + ((y - LAKE.y) / LRY) ** 2)


def H(x, y):
    n = noise.noise(Vector((x / 900.0, y / 900.0, 0.3))) * 14.0 + noise.noise(Vector((x / 230.0, y / 230.0, 1.7))) * 3.5
    h = n + max(0.0, (y + 200) / 2000.0) * 18.0 + max(0.0, (-x - 400) / 1800.0) * 14.0  # rises to N and W
    # village terrace and fields flatten toward the south-east
    dv = (Vector((x, y)) - VIL).length
    f = min(1.0, max(0.0, (dv - 250) / 650.0))
    h = h * f + (1 - f) * (noise.noise(Vector((x / 400.0, y / 400.0, 5.0))) * 1.2)
    ld = lake_d(x, y)
    if ld < 1.6:
        t = smooth(1.6, 0.9, ld)
        h = h * (1 - t) + (LAKE_Z - 2.0) * t
    return h


def smooth(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


# cart track polyline (gate -> clearing), gentle S curve
TRACK = []
for i in range(41):
    t = i / 40
    p = GATE.lerp(CLR, t) + Vector((-1, -1)).normalized() * math.sin(t * math.pi) * 60.0 * (1 if t < 1 else 0)
    TRACK.append(p)


def track_d(x, y):
    p = Vector((x, y))
    best = 1e9
    for a, b in zip(TRACK, TRACK[1:]):
        ab = b - a
        t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
        best = min(best, (p - (a + ab * t)).length)
    return best


def forest_density(x, y):
    """0..1 probability of a sal tree."""
    dv = (Vector((x, y)) - VIL).length
    d = smooth(520, 760, dv)
    d *= smooth(1.15, 1.45, lake_d(x, y))
    d *= smooth(45, 75, (Vector((x, y)) - BANYAN).length)
    d *= smooth(55, 95, (Vector((x, y)) - CLR).length)
    if d > 0 and abs(x - CLR.x) < 900 and abs(y - CLR.y) < 900:
        d *= smooth(9, 22, track_d(x, y))
    # natural gaps
    d *= smooth(-0.35, -0.1, noise.noise(Vector((x / 160.0, y / 160.0, 9.0))))
    return d


# ---------------- kit ----------------
def roof_hip(k, cx, cy, z, w, d, h, over=0.6, m=SAFF):
    w2, d2 = w / 2 + over, d / 2 + over
    r = max(0.2, w2 - d2)
    bm = k.bm
    a = [bm.verts.new((cx + sx * w2, cy + sy * d2, z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    t1 = bm.verts.new((cx - r, cy, z + h))
    t2 = bm.verts.new((cx + r, cy, z + h))
    for f in ((a[0], a[1], t2, t1), (a[1], a[2], t2), (a[2], a[3], t1, t2), (a[3], a[0], t1), (a[3], a[2], a[1], a[0])):
        bm.faces.new(f).material_index = m


def k_house(rng, w, d):
    k = Kit()
    k.box((0, 0, 1.3), (w, d, 2.6), SAND)
    k.box((0, 0, 0.18), (w + 0.2, d + 0.2, 0.36), GROUND)          # plinth
    k.box((0, -d / 2 - 0.02, 0.55), (w + 0.04, 0.06, 0.35), MARBLE)  # lime band
    k.box((rng.uniform(-w / 4, w / 4), -d / 2 - 0.03, 0.95), (0.9, 0.08, 1.75), WOOD)  # door
    roof_hip(k, 0, 0, 2.55, w, d, 2.2 + d * 0.15)
    return k


def k_round_hut():
    k = Kit()
    k.cyl((0, 0, 1.2), 2.4, 2.4, 2.4, SAND, 14)
    k.box((0, -2.35, 0.9), (0.8, 0.3, 1.7), WOOD)
    k.lathe([(3.1, 0), (1.2, 1.6), (0.05, 3.0)], (0, 0, 2.35), SAFF, 14)
    return k


def k_wall_seg():
    k = Kit()
    k.box((0, 0, 0.75), (6.0, 0.45, 1.5), SAND)
    k.box((0, 0, 1.55), (6.1, 0.6, 0.12), SAFF)
    return k


def k_pen():
    k = Kit()
    n = 14
    pts = [(math.cos(2 * math.pi * i / n) * 7, math.sin(2 * math.pi * i / n) * 7) for i in range(n)]
    for i, (x, y) in enumerate(pts):
        k.cyl((x, y, 0.75), 0.08, 0.07, 1.5, WOOD, 5)
        x2, y2 = pts[(i + 1) % n]
        if i != 0:
            for zz in (0.6, 1.15):
                k.limb((x, y, zz), (x2, y2, zz), 0.04, 0.04, WOOD, 4)
    k.box((-5.5, 4, 1.6), (3, 2.5, 0.15), SAFF)  # shade roof
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl((-5.5 + sx * 1.3, 4 + sy * 1.0, 0.8), 0.07, 0.07, 1.6, WOOD, 5)
    return k


def k_cow(rng):
    k = Kit()
    k.box((0, 0, 1.0), (0.6, 1.7, 0.7), MARBLE if rng.random() < 0.6 else GROUND)
    k.box((0, -1.0, 1.15), (0.36, 0.5, 0.42), MARBLE)
    k.box((0, 0.15, 1.42), (0.35, 0.35, 0.2), MARBLE)  # hump
    for sx in (-0.2, 0.2):
        for sy in (-0.65, 0.65):
            k.box((sx, sy, 0.35), (0.13, 0.13, 0.7), MARBLE)
        k.limb((sx * 0.6, -1.1, 1.35), (sx * 1.6, -1.1, 1.7), 0.04, 0.01, BARK, 4)
    return k


def k_well():
    k = Kit()
    k.lathe([(1.4, 0), (1.4, 0.8), (1.1, 0.8), (1.1, 0.1)], (0, 0, 0), RED, 16)
    k.plane((0, 0, 0.3), 2.0, 2.0, WATER)
    for sx in (-1, 1):
        k.cyl((sx * 1.6, 0, 1.4), 0.09, 0.08, 2.8, WOOD, 6)
    k.limb((-1.6, 0, 2.7), (1.6, 0, 2.7), 0.07, 0.07, WOOD, 6)
    k.box((0, 0, -0.05), (5, 5, 0.1), MARBLE)  # lime-plastered apron
    return k


def k_lamp():
    k = Kit()
    k.cyl((0, 0, 0.45), 0.1, 0.14, 0.9, SAND, 8)
    k.lathe([(0.03, 0), (0.12, 0.05), (0.13, 0.08)], (0, 0, 0.9), RED, 8)
    return k


def k_cart():
    k = Kit()
    k.box((0, 0, 1.0), (1.6, 3.0, 0.12), WOOD)
    for sx in (-0.82, 0.82):
        k.box((sx, 0, 1.25), (0.06, 3.0, 0.4), WOOD)
        k.cyl((sx * 1.12, 0.3, 0.75), 0.75, 0.75, 0.12, WOOD, 14, wl.Matrix.Rotation(math.pi / 2, 4, "Y"))
    k.limb((0, -1.5, 1.0), (0, -4.2, 1.1), 0.08, 0.06, WOOD, 6)
    k.blob((0, 0.1, 1.35), 1.0, MARBLE, 2, 0.15, 0.55)  # cart-load of rice
    return k


def k_palisade():
    k = Kit()
    for i in range(8):
        h = 3.2 + (i % 3) * 0.3
        k.cyl((-2.8 + i * 0.8, 0, h / 2), 0.17, 0.12, h, WOOD, 6)
    k.limb((-3.2, 0.2, 2.4), (3.2, 0.2, 2.4), 0.06, 0.06, WOOD, 4)
    return k


def k_rampart():
    k = Kit()
    # earth bank segment (trapezoid prism), 8 m long
    bm = k.bm
    prof = [(-4.5, 0), (-1.2, 3.0), (1.2, 3.0), (4.5, 0)]
    a = [bm.verts.new((-4.2, p[0], p[1])) for p in prof]
    b = [bm.verts.new((4.2, p[0], p[1])) for p in prof]
    for i in range(3):
        bm.faces.new((a[i], a[i + 1], b[i + 1], b[i])).material_index = GROUND
    bm.faces.new(list(reversed(a))).material_index = GROUND
    bm.faces.new(b).material_index = GROUND
    return k


def k_gate():
    k = Kit()
    for sx in (-3, 3):
        k.box((sx, 0, 3.5), (0.7, 0.7, 7.0), WOOD)
    k.box((0, 0, 7.2), (8.0, 1.2, 0.6), WOOD)
    roof_hip(k, 0, 0, 7.5, 8.0, 1.6, 1.6, 0.5)
    for sx in (-1.4, 1.4):
        k.box((sx, -0.2, 2.6), (2.6, 0.2, 5.2), WOOD)
    return k


def k_sal(rng, h, olive=False):
    k = Kit()
    tr = h * 0.017
    k.limb((0, 0, -1.0), (0, 0, h * 0.78), tr, tr * 0.45, BARK, 7)
    crown_z = h * 0.68
    for i in range(7):
        a = 2 * math.pi * i / 7 + rng.uniform(-0.3, 0.3)
        rr = h * rng.uniform(0.08, 0.15)
        c = (math.cos(a) * rr, math.sin(a) * rr, crown_z + rng.uniform(-h * 0.08, h * 0.12))
        k.limb((0, 0, crown_z - h * 0.1), c, tr * 0.35, tr * 0.15, BARK, 5)
        m = MOSS if (olive and rng.random() < 0.6) else FOLIAGE
        k.blob(c, h * rng.uniform(0.12, 0.165), m, 1, 0.3, 0.7, rng)
    k.blob((0, 0, h * 0.86), h * 0.17, MOSS if olive else FOLIAGE, 1, 0.3, 0.8, rng)
    return k


def k_shrub(rng):
    k = Kit()
    for _ in range(3):
        k.blob((rng.uniform(-1.2, 1.2), rng.uniform(-1.2, 1.2), 1.0), rng.uniform(1.0, 1.6), GRASS, 1, 0.3, 0.7, rng)
    return k


def k_banyan(rng):
    k = Kit()
    wl.tree(k, 0, 0, 0, 30, rng, spread=2.1, banyan=True)
    for _ in range(40):  # curtain of aerial-root pillars
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(6, 26)
        x, y = math.cos(a) * r, math.sin(a) * r
        k.limb((x, y, -0.3), (x * 1.02, y * 1.02, rng.uniform(13, 19)), rng.uniform(0.15, 0.45), 0.08, BARK, 6)
    return k


def k_fallen(rng):
    k = Kit()
    k.limb((0, 0, 0.8), (0, 22, 1.2), 0.55, 0.25, BARK, 8)
    for _ in range(6):  # root plate
        a = rng.uniform(0, 2 * math.pi)
        k.limb((0, -0.3, 0.8), (math.cos(a) * 2.6, -0.8, 0.8 + math.sin(a) * 2.6), 0.2, 0.05, BARK, 5)
    k.box((0, -0.8, 0.9), (4.2, 0.6, 3.6), GROUND)
    for i in range(3):
        k.blob((rng.uniform(-2, 2), 18 + i * 2, 2.5), 3.0, MOSS, 1, 0.3, 0.7, rng)
    return k


def k_lotus(rng):
    k = Kit()
    for _ in range(9):
        x, y = rng.uniform(-6, 6), rng.uniform(-6, 6)
        k.cyl((x, y, 0.04), rng.uniform(0.35, 0.7), rng.uniform(0.35, 0.7), 0.04, GRASS, 9)
        if rng.random() < 0.35:
            k.lathe([(0.05, 0), (0.28, 0.15), (0.16, 0.4)], (x + 0.3, y, 0.1), BLUE, 7)
    return k


def k_reeds(rng):
    k = Kit()
    for _ in range(14):
        x, y = rng.uniform(-2, 2), rng.uniform(-2, 2)
        k.limb((x, y, -0.2), (x + rng.uniform(-0.4, 0.4), y + rng.uniform(-0.4, 0.4), rng.uniform(1.4, 2.6)), 0.05, 0.01, MOSS, 4)
    return k


def k_bund():
    k = Kit()
    k.box((0, 0, 0.15), (40, 0.8, 0.4), GROUND)
    return k


def tris(me):
    return sum(len(p.vertices) - 2 for p in me.polygons)


# ---------------- geometry-node scatter ----------------
def scatter(name, proto_me, pts, rots, scls):
    """One points object instancing proto_me at every point (GN Instance on Points)."""
    proto = bpy.data.objects.new(f"PROTO_{name}", proto_me)
    proto.location = (0, 0, -5000)
    bpy.context.scene.collection.objects.link(proto)
    me = bpy.data.meshes.new(f"PTS_{name}")
    me.from_pydata(pts, [], [])
    for nm, vals in (("rot", rots), ("scl", scls)):
        at = me.attributes.new(nm, "FLOAT", "POINT")
        at.data.foreach_set("value", vals)
    ob = bpy.data.objects.new(f"SCATTER_{name}", me)
    bpy.context.scene.collection.objects.link(ob)
    ng = bpy.data.node_groups.new(f"GN_{name}", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = ng.nodes, ng.links
    gi, go = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
    iop = N.new("GeometryNodeInstanceOnPoints")
    oi = N.new("GeometryNodeObjectInfo")
    oi.inputs["Object"].default_value = proto
    oi.transform_space = "ORIGINAL"
    nr = N.new("GeometryNodeInputNamedAttribute"); nr.data_type = "FLOAT"; nr.inputs["Name"].default_value = "rot"
    ns = N.new("GeometryNodeInputNamedAttribute"); ns.data_type = "FLOAT"; ns.inputs["Name"].default_value = "scl"
    cx = N.new("ShaderNodeCombineXYZ")
    e2r = N.new("FunctionNodeEulerToRotation")
    L.new(nr.outputs["Attribute"], cx.inputs["Z"])
    L.new(cx.outputs["Vector"], e2r.inputs[0])
    L.new(gi.outputs[0], iop.inputs["Points"])
    L.new(oi.outputs["Geometry"], iop.inputs["Instance"])
    L.new(e2r.outputs[0], iop.inputs["Rotation"])
    L.new(ns.outputs["Attribute"], iop.inputs["Scale"])
    L.new(iop.outputs["Instances"], go.inputs[0])
    mod = ob.modifiers.new("Scatter", "NODES")
    mod.node_group = ng
    return len(pts)


def far_ridges(k, rng):
    """Painted forested ridges in a band 2.2-7 km out (north and west higher)."""
    nr, na = 10, 140
    rings = []
    for j in range(nr + 1):
        r = 2100 + 5000 * (j / nr) ** 1.3
        ring = []
        for i in range(na):
            a = 2 * math.pi * i / na
            x, y = math.cos(a) * r, math.sin(a) * r
            north = max(0.0, (y - x * 0.4) / r)
            amp = 40 + 260 * north * (j / nr)
            z = H(max(-1999, min(1999, x)), max(-1999, min(1999, y))) if j == 0 else \
                amp * (0.55 + 0.45 * noise.noise(Vector((x / 1400.0, y / 1400.0, 3.3)))) + j * 6
            ring.append(k.bm.verts.new((x, y, z - (8 if j == 0 else 0))))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(na):
            jx = (i + 1) % na
            k.bm.faces.new((a[i], a[jx], b[jx], b[i])).material_index = FOLIAGE
    k.open_surface = True


def main():
    cli = args()
    rng = random.Random(1707)
    W = World(SLUG, seed=1707)
    W.mats = wl.materials(haze_rgb=(0.88, 0.70, 0.56), haze_dist=3800.0, haze_max=0.72, haze_strength=0.42)
    counts = {}

    def put(name, x, y, yaw=0.0, s=1.0, dz=0.0):
        W.put(name, x, y, H(x, y) + dz, yaw, s)
        counts[name] = counts.get(name, 0) + 1

    # terrain
    k = Kit()
    k.terrain(SIZE, 220, H, GROUND)
    for f in k.bm.faces:  # paint forest floor and fields
        c = f.calc_center_median()
        dv = (Vector((c.x, c.y)) - VIL).length
        if lake_d(c.x, c.y) < 1.25:
            continue
        if forest_density(c.x, c.y) > 0.25:
            f.material_index = MOSS
        elif VR + 30 < dv < 560 and track_d(c.x, c.y) > 6:
            f.material_index = GRASS
    W.piece("terrain", k)
    W.put("terrain")
    k = Kit(); far_ridges(k, rng); W.piece("far_ridges", k); W.put("far_ridges")
    # lake
    k = Kit(); k.plane((0, 0, 0), LRX * 2.3, LRY * 2.3, WATER); W.piece("lake", k); W.put("lake", LAKE.x, LAKE.y, LAKE_Z - 0.4)

    # kit pieces
    for i in range(4):
        W.piece(f"house_{i}", k_house(rng, rng.uniform(5.5, 8.5), rng.uniform(3.8, 5.0)))
    for name, fn in (("round_hut", k_round_hut), ("wall_seg", k_wall_seg), ("pen", k_pen), ("well", k_well),
                     ("lamp", k_lamp), ("cart", k_cart), ("palisade", k_palisade), ("rampart", k_rampart),
                     ("gate", k_gate), ("bund", k_bund)):
        W.piece(name, fn())
    for i in range(2):
        W.piece(f"cow_{i}", k_cow(rng))
    W.piece("banyan", k_banyan(rng))
    W.piece("fallen_tree", k_fallen(rng))
    W.piece("lotus", k_lotus(rng))
    W.piece("reeds", k_reeds(rng))
    W.piece("hidimba_sal", k_sal(rng, 60))
    sal_meshes = [W.piece(f"sal_{i}", k_sal(rng, 30, olive=(i == 3))) for i in range(4)]
    shrub_me = W.piece("shrub", k_shrub(rng))

    # ---- Ekachakra: rampart, palisade, gate ----
    gate_a = math.atan2(GATE.y - VIL.y, GATE.x - VIL.x)
    nseg = int(2 * math.pi * VR / 8.0)
    for i in range(nseg):
        a = 2 * math.pi * i / nseg
        if abs((a - gate_a + math.pi) % (2 * math.pi) - math.pi) < 0.05:
            continue
        x, y = VIL.x + math.cos(a) * VR, VIL.y + math.sin(a) * VR
        put("rampart", x, y, math.degrees(a) + 90, 1.0, -0.4)
        px, py = VIL.x + math.cos(a) * (VR - 0.2), VIL.y + math.sin(a) * (VR - 0.2)
        put("palisade", px, py, math.degrees(a) + 90, 1.0, 2.6)
    put("gate", GATE.x, GATE.y, math.degrees(gate_a) + 90, 1.0, 0.0)

    # courtyard compounds on a loose grid of lanes
    hero_court = None
    courts = []
    for gx in range(-6, 7):
        for gy in range(-6, 7):
            cx, cy = VIL.x + gx * 24 + rng.uniform(-3, 3), VIL.y + gy * 24 + rng.uniform(-3, 3)
            dv = (Vector((cx, cy)) - VIL).length
            if dv > VR - 22 or (gx == 0 and gy == 0) or rng.random() < 0.12:
                continue
            courts.append((cx, cy))
    for ci, (cx, cy) in enumerate(courts):
        yaw0 = rng.choice((0, 90, 180, 270)) + rng.uniform(-6, 6)
        a0 = math.radians(yaw0)
        nh = rng.choice((2, 3, 3, 4))
        for j in range(nh):
            ang = a0 + j * math.pi / 2
            hx, hy = cx + math.sin(ang) * 7.5, cy - math.cos(ang) * 7.5
            if rng.random() < 0.18:
                put("round_hut", hx, hy, math.degrees(ang) + 180)
            else:
                put(f"house_{rng.randrange(4)}", hx, hy, math.degrees(ang) + 180)  # fronts face the courtyard
        # compound walls on the open sides
        for j in range(nh, 4):
            ang = a0 + j * math.pi / 2
            put("wall_seg", cx + math.sin(ang) * 8.5, cy - math.cos(ang) * 8.5, math.degrees(ang))
        if rng.random() < 0.45:
            put("lamp", cx + rng.uniform(-2, 2), cy + rng.uniform(-2, 2))
        courts[ci] = (cx, cy, yaw0)
    # village square: well, lamps
    put("well", VIL.x, VIL.y)
    for i in range(10):
        a = 2 * math.pi * i / 10
        put("lamp", VIL.x + math.cos(a) * 6, VIL.y + math.sin(a) * 6)
    hero_court = min(courts, key=lambda c: (Vector((c[0], c[1])) - (VIL + (GATE - VIL) * 0.45)).length)
    # cattle pens inside and just outside the wall
    for i in range(14):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(VR + 25, VR + 90) if i % 2 else rng.uniform(VR - 30, VR - 18)
        px, py = VIL.x + math.cos(a) * r, VIL.y + math.sin(a) * r
        if (Vector((px, py)) - GATE).length < 40:
            continue
        put("pen", px, py, rng.uniform(0, 360))
        for _ in range(rng.randint(3, 6)):
            put(f"cow_{rng.randrange(2)}", px + rng.uniform(-4, 4), py + rng.uniform(-4, 4), rng.uniform(0, 360))
    # fields with bunds, south and east of the village
    for fx in range(-14, 15):
        for fy in range(-12, 13):
            x, y = VIL.x + fx * 40 + 20, VIL.y + fy * 40 + 20
            dv = (Vector((x, y)) - VIL).length
            if VR + 40 < dv < 520 and track_d(x, y) > 12 and abs(x) < 1990 and abs(y) < 1990:
                put("bund", x, y - 20, 0, 1.0, -0.1)
                put("bund", x - 20, y, 90, 1.0, -0.1)
    # grazing cattle in the fields
    for _ in range(60):
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(VR + 60, 480)
        put(f"cow_{rng.randrange(2)}", VIL.x + math.cos(a) * r, VIL.y + math.sin(a) * r, rng.uniform(0, 360))

    # ---- cart track: ruts as flattened bare strips + palisade-free; Vaka's clearing ----
    k = Kit()
    for a, b in zip(TRACK, TRACK[1:]):
        for off in (-1.1, 1.1):
            d = (b - a)
            nrm = Vector((-d.y, d.x)).normalized() * off
            p0, p1 = a + nrm, b + nrm
            k.limb((p0.x, p0.y, H(p0.x, p0.y) + 0.02), (p1.x, p1.y, H(p1.x, p1.y) + 0.02), 0.35, 0.35, GROUND, 4)
    W.piece("cart_track", k); W.put("cart_track")
    k = Kit(); k.cyl((0, 0, 0), 55, 50, 0.6, GROUND, 28); W.piece("trampled", k); put("trampled", CLR.x, CLR.y, 0, 1.0, -0.15)
    put("cart", CLR.x + 14, CLR.y - 10, 135)
    for i in range(7):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(25, 50)
        put("fallen_tree", CLR.x + math.cos(a) * r, CLR.y + math.sin(a) * r, rng.uniform(0, 360), rng.uniform(0.8, 1.2))
    put("cart", GATE.x - 12, GATE.y + 6, 140)  # tribute cart leaving the gate

    # ---- lake, banyan, Hidimba's sal ----
    put("banyan", BANYAN.x, BANYAN.y, 30)
    put("hidimba_sal", HSAL.x, HSAL.y, 0)
    for _ in range(90):
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(0.15, 0.85)
        x, y = LAKE.x + math.cos(a) * LRX * r, LAKE.y + math.sin(a) * LRY * r
        W.put("lotus", x, y, LAKE_Z - 0.38, rng.uniform(0, 360)); counts["lotus"] = counts.get("lotus", 0) + 1
    for _ in range(140):
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(0.95, 1.12)
        x, y = LAKE.x + math.cos(a) * LRX * r, LAKE.y + math.sin(a) * LRY * r
        W.put("reeds", x, y, max(H(x, y), LAKE_Z - 0.6), rng.uniform(0, 360)); counts["reeds"] = counts.get("reeds", 0) + 1
    for _ in range(6):
        a = rng.uniform(0, 2 * math.pi)
        x, y = BANYAN.x + math.cos(a) * 70, BANYAN.y + math.sin(a) * 70
        put("fallen_tree", x, y, rng.uniform(0, 360), 1.3)

    # ---- the sal forest: GN scatter ----
    pts = [[] for _ in range(4)]
    rots = [[] for _ in range(4)]
    scls = [[] for _ in range(4)]
    sp, spt, sr, ss = [], [], [], []
    step = 12.5
    n = int(SIZE / step)
    for i in range(n):
        for j in range(n):
            x = -SIZE / 2 + (i + 0.5) * step + rng.uniform(-5.5, 5.5)
            y = -SIZE / 2 + (j + 0.5) * step + rng.uniform(-5.5, 5.5)
            if abs(x) > SIZE / 2 - 3 or abs(y) > SIZE / 2 - 3:
                continue
            d = forest_density(x, y)
            if rng.random() < d:
                v = rng.randrange(4) if rng.random() < 0.85 else 3
                pts[v].append((x, y, H(x, y)))
                rots[v].append(rng.uniform(0, 2 * math.pi))
                scls[v].append(rng.uniform(0.8, 1.27))
            elif 0.05 < d < 0.6 and rng.random() < 0.5 or (d > 0.5 and rng.random() < 0.18):
                sp.append((x + 4, y + 3, H(x + 4, y + 3)))
                sr.append(rng.uniform(0, 6.28)); ss.append(rng.uniform(0.7, 1.4))
    n_gn = 0
    for v in range(4):
        n_gn += scatter(f"sal_{v}", sal_meshes[v], pts[v], rots[v], scls[v])
        counts[f"sal_{v}"] = len(pts[v])
    n_gn += scatter("shrub", shrub_me, sp, sr, ss)
    counts["shrub"] = len(sp)
    print(f"forest: {sum(len(p) for p in pts)} sal + {len(sp)} shrubs; build {time.time() - T0:.1f}s", flush=True)

    # ---- dusk lights for the hero courtyard and the square ----
    def plight(x, y, z, e, col=(1.0, 0.55, 0.22), r=0.3):
        ld = bpy.data.lights.new("Lamp", "POINT"); ld.energy = e; ld.color = col; ld.shadow_soft_size = r
        lo = bpy.data.objects.new("Lamp", ld); lo.location = (x, y, z); bpy.context.scene.collection.objects.link(lo)
    hx, hy, _ = hero_court
    for i in range(6):
        a = 2 * math.pi * i / 6
        lx, ly = hx + math.cos(a) * 3.5, hy + math.sin(a) * 3.5
        put("lamp", lx, ly)
        plight(lx, ly, H(lx, ly) + 1.1, 70)
    plight(VIL.x, VIL.y, H(VIL.x, VIL.y) + 3, 400)

    # ---- sky, cameras ----
    W.sky(sun_elev=7, sun_azim=258, zenith=(0.20, 0.27, 0.52), horizon=(1.0, 0.68, 0.45), glow=(1.0, 0.62, 0.32),
          glow_power=6.0, glow_strength=2.2, ground=(0.22, 0.18, 0.14), sun_strength=3.2, sun_rgb=(1.0, 0.70, 0.45), curve=0.55)
    cams = {
        "Wide": (Vector((1450, -1500, 210)), Vector((-350, 300, -10)), 26),
        "Hero": None,
    }
    hz = H(hx, hy)
    toward = (CLR - Vector((hx, hy))).normalized()
    hloc = Vector((hx, hy)) - toward * 22
    cams["Hero"] = (Vector((hloc.x, hloc.y, hz + 9.5)), Vector((hx + toward.x * 60, hy + toward.y * 60, hz + 5)), 24)

    # ---- stats ----
    uniq = {nm: tris(me) for nm, me in W.meshes.items()}
    inst_count = sum(1 for _ in W.layout) + n_gn
    inst_tris = sum(uniq[r["piece"]] for r in W.layout) + sum(uniq[f"sal_{v}"] * len(pts[v]) for v in range(4)) + uniq["shrub"] * len(sp)
    os.makedirs(BLEND_DIR, exist_ok=True)
    out = cli["out"]
    os.makedirs(os.path.join(out, "renders"), exist_ok=True)
    build_s = time.time() - T0
    print(f"instances {inst_count}, unique tris {sum(uniq.values())}, instanced tris {inst_tris}, build {build_s:.1f}s", flush=True)

    rsec = {}
    for nm, (loc, tgt, lens) in cams.items():
        co = W.camera(tuple(loc), tuple(tgt), lens)
        co.name = f"Cam_{nm}"
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BLEND_DIR, f"{SLUG}.blend"), compress=True)
    if cli["render"]:
        sc = bpy.context.scene
        sc.render.engine = "CYCLES"
        sc.cycles.device = "CPU"
        sc.render.threads_mode = "FIXED"
        sc.render.threads = 1
        sc.cycles.samples = cli["samples"]
        sc.cycles.use_adaptive_sampling = True
        sc.cycles.max_bounces = 4
        try:
            sc.cycles.use_denoising = True
            sc.cycles.denoiser = "OPENIMAGEDENOISE"
        except Exception:
            sc.cycles.use_denoising = False
        sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 960, 540, 100
        try:
            sc.view_settings.view_transform = "AgX"
            sc.view_settings.look = "AgX - Medium High Contrast"
        except TypeError:
            sc.view_settings.view_transform = "Standard"
        sc.render.image_settings.file_format = "JPEG"
        sc.render.image_settings.quality = 85
        for nm in cams:
            sc.camera = bpy.data.objects[f"Cam_{nm}"]
            t = time.time()
            sc.render.filepath = os.path.join(out, "renders", f"EkachakraHidimba_{nm}.jpg")
            bpy.ops.render.render(write_still=True)
            rsec[nm] = round(time.time() - t, 1)
            print(f"render {nm}: {rsec[nm]}s", flush=True)
    idx = {
        "world": SLUG, "name": "Hidimba's sal forest and Ekachakra", "nb3": "World 7 (VNV, forest parts)",
        "episodes": ["s2e06_the_house_of_lac", "s2e07_the_swayamvara"],
        "terrain_size_m": SIZE, "far_ridges_radius_m": 7100,
        "pieces": {nm: {"tris": uniq[nm], "instances": counts.get(nm, 1 if nm in ("terrain", "far_ridges", "lake", "cart_track") else 0)} for nm in uniq},
        "instance_count": inst_count, "gn_instances": n_gn, "linked_duplicates": len(W.layout),
        "unique_tris": sum(uniq.values()), "instanced_tris": inst_tris,
        "landmarks": {"village": list(VIL), "gate": list(GATE), "vaka_clearing": list(CLR), "lake": list(LAKE),
                      "banyan": list(BANYAN), "hidimba_sal": list(HSAL), "hero_courtyard": [round(hx, 1), round(hy, 1)]},
        "cameras": {nm: {"loc": [round(c, 1) for c in v[0]], "target": [round(c, 1) for c in v[1]], "lens": v[2]} for nm, v in cams.items()},
        "build_seconds": round(build_s, 1), "render_seconds": rsec, "samples": cli["samples"],
        "blend": os.path.join(BLEND_DIR, f"{SLUG}.blend"),
    }
    json.dump(idx, open(os.path.join(out, "world_index.json"), "w"), indent=1)
    print("done", round(time.time() - T0, 1), flush=True)


if __name__ == "__main__":
    main()
