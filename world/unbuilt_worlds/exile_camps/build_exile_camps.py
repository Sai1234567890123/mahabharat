#!/usr/bin/env python3
"""Exile camps: the Pandavas' forest camp in the Kamyaka / Dvaita forest (the twelve years of exile).

A forest clearing on the shore of a lake: leaf-and-bamboo parnashala huts, a fire pit, a stepped
earthen vedi (sacrificial altar), a cloth-drying line, a woodpile, tall sal trees, a great banyan,
reeds and lotus pads on the lake, and low mist cards.

Usage:
  python3 build_exile_camps.py <out_dir> [--samples N] [--pct P] [--shots dusk,morning,aerial] [--no-render]
  blender -b --factory-startup -P build_exile_camps.py -- <out_dir> [--samples N] [--pct P]

Writes <out_dir>/layout.json, world_index.json and renders/<shot>.jpg. Every kit piece is one
function below (kit_*); the layout places linked duplicates of those meshes.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import uwkit as U  # noqa: E402
from uwkit import S  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
WATER_Z = -0.45
LAKE_C = (14.0, 58.0)
LAKE_R = (42.0, 26.0)


# ------------------------------------------------------------------ terrain
def lake_f(x, y):
    """<1 inside the lake ellipse."""
    return ((x - LAKE_C[0]) / LAKE_R[0]) ** 2 + ((y - LAKE_C[1]) / LAKE_R[1]) ** 2


def ground_z(x, y):
    n = 0.35 * math.sin(x * 0.11) * math.cos(y * 0.13) + 0.2 * math.sin(x * 0.31 + y * 0.17)
    r = math.hypot(x, y)
    z = n + max(0.0, r - 60) * 0.06  # gentle rise toward the forest edge
    f = lake_f(x, y)
    if f < 1.6:
        t = max(0.0, min(1.0, (1.6 - f) / 0.75))
        z = z * (1 - t) + (-2.2) * t * t + (WATER_Z + 0.25) * t * (1 - t)
    return z


def kit_terrain(k):
    k.terrain(260, 170, ground_z, S["GROUND"])
    # a grassier band: same sheet, recolour faces away from the trodden clearing
    for f in k.bm.faces:
        c = f.calc_center_median()
        r = math.hypot(c.x, c.y - 2) + 3.0 * math.sin(c.x * 0.7) * math.cos(c.y * 0.6)
        if r > 27 and lake_f(c.x, c.y) > 1.15:
            f.material_index = S["GRASS"]
        elif lake_f(c.x, c.y) <= 1.15:
            f.material_index = S["MOSS"]


def kit_lake(k):
    k.plane((LAKE_C[0], LAKE_C[1], WATER_Z), LAKE_R[0] * 2.6, LAKE_R[1] * 2.8, S["WATER"])
    k.open_surface = True


# ------------------------------------------------------------------ helpers
def tri_prism(k, a, b, c, depth_vec, m):
    """Closed triangular prism: triangle a,b,c extruded by depth_vec."""
    bm = k.bm
    d = Vector(depth_vec)
    v0 = [bm.verts.new(Vector(p)) for p in (a, b, c)]
    v1 = [bm.verts.new(Vector(p) + d) for p in (a, b, c)]
    faces = [v0, list(reversed(v1))]
    for i in range(3):
        j = (i + 1) % 3
        faces.append([v0[i], v1[i], v1[j], v0[j]])
    for f in faces:
        bm.faces.new(f).material_index = m


def pole(k, x, y, z0, z1, r=0.07, m=None):
    k.cyl((x, y, (z0 + z1) / 2), r, r * 0.85, z1 - z0, S["BAMBOO"] if m is None else m, 8)


# ------------------------------------------------------------------ kit pieces
def kit_parnashala(k, w=5.0, d=3.8, wall_h=1.7, roof_h=2.1, porch=True):
    """Rectangular leaf-and-bamboo hut: mud plinth, bamboo frame, woven leaf walls, steep thatch gable."""
    pl = 0.3
    k.box((0, 0, pl / 2), (w + 0.6, d + 0.6, pl), S["GROUND"])
    if porch:
        k.box((0, -d / 2 - 0.9, pl * 0.35), (w * 0.9, 1.4, pl * 0.7), S["GROUND"])
    z0 = pl
    # posts
    for x in (-w / 2, -w / 6, w / 6, w / 2):
        for y in (-d / 2, d / 2):
            pole(k, x, y, z0, z0 + wall_h + 0.1, 0.08)
    # woven leaf/bamboo wall panels (door gap at front centre)
    wt = 0.08
    for y in (-d / 2, d / 2):
        for i in range(3):
            x0 = -w / 2 + i * w / 3
            if y < 0 and i == 1:
                k.box((x0 + w / 6, y, z0 + wall_h - 0.2), (w / 3, wt, 0.4), S["THATCH"])  # lintel panel
                continue
            k.box((x0 + w / 6, y, z0 + wall_h / 2), (w / 3 - 0.06, wt, wall_h), S["THATCH"] if i % 2 == 0 else S["LEAF"])
            # horizontal bamboo ties
            for t in (0.35, 0.75):
                k.box((x0 + w / 6, y - math.copysign(0.06, y) * -1, z0 + wall_h * t), (w / 3, 0.05, 0.05), S["BAMBOO"])
    for x in (-w / 2, w / 2):
        k.box((x, 0, z0 + wall_h / 2), (wt, d - 0.06, wall_h), S["LEAF"])
        for t in (0.35, 0.75):
            k.box((x + math.copysign(0.06, x), 0, z0 + wall_h * t), (0.05, d, 0.05), S["BAMBOO"])
    # doorway shadow (dark inner curtain) and threshold
    k.box((0, -d / 2 + 0.25, z0 + (wall_h - 0.4) / 2), (w / 3 - 0.1, 0.04, wall_h - 0.4), S["ENAMEL"])
    # gable end triangles
    ez = z0 + wall_h
    for x in (-w / 2 - 0.02, w / 2 - 0.06):
        tri_prism(k, (x, -d / 2, ez), (x, d / 2, ez), (x, 0, ez + roof_h - 0.1), (0.08, 0, 0), S["LEAF"])
    # thatch roof: base slab + three overlapping leaf courses per side + ridge bundle
    U.gable_roof(k, (0, 0, ez), w, d, roof_h, over=0.55, thick=0.22, m=S["THATCH"])
    half = d / 2 + 0.55
    ang = math.atan2(roof_h, half)
    for s in (-1, 1):
        for i in range(3):
            t = 0.12 + i * 0.3
            yy = s * half * (1 - t)
            zz = ez + roof_h * t + 0.16
            mat = Matrix.Translation((0, yy, zz)) @ Matrix.Rotation(s * ang, 4, "X")
            L = math.hypot(half, roof_h) * 0.3
            res = __import__("bmesh").ops.create_cube(k.bm, size=1, matrix=mat @ Matrix.Diagonal((w + 1.2, L, 0.12, 1)))
            k._paint(res["verts"], S["THATCH"] if i % 2 else S["REED"])
    k.limb((-w / 2 - 0.6, 0, ez + roof_h + 0.05), (w / 2 + 0.6, 0, ez + roof_h + 0.05), 0.16, 0.16, S["THATCH"], 8)
    for x in (-w / 2 - 0.4, w / 2 + 0.4):  # crossed ridge poles at gables
        k.limb((x, -0.3, ez + roof_h - 0.15), (x, 0.3, ez + roof_h + 0.4), 0.04, 0.03, S["BAMBOO"], 6)
        k.limb((x, 0.3, ez + roof_h - 0.15), (x, -0.3, ez + roof_h + 0.4), 0.04, 0.03, S["BAMBOO"], 6)
    if porch:  # leaf lean-to over the door on two bamboo poles
        for x in (-w * 0.32, w * 0.32):
            pole(k, x, -d / 2 - 1.5, 0, ez - 0.25, 0.06)
        mat = Matrix.Translation((0, -d / 2 - 0.85, ez - 0.05)) @ Matrix.Rotation(-0.32, 4, "X")
        res = __import__("bmesh").ops.create_cube(k.bm, size=1, matrix=mat @ Matrix.Diagonal((w * 0.8, 1.9, 0.12, 1)))
        k._paint(res["verts"], S["LEAF"])


def kit_round_hut(k, r=2.3, wall_h=1.6, roof_h=2.8):
    """Round mud-and-wattle hut with conical leaf thatch."""
    k.lathe([(r + 0.35, 0), (r + 0.35, 0.25), (0.01, 0.25)], (0, 0, 0), S["GROUND"], 24)
    k.lathe([(r, 0.2), (r * 0.98, 0.2 + wall_h), (r * 0.92, 0.2 + wall_h), (r * 0.94, 0.2)], (0, 0, 0), S["PLASTER"], 24)
    k.box((0, -r + 0.05, 0.2 + 0.75), (0.9, 0.3, 1.5), S["ENAMEL"])  # doorway
    for a in range(12):
        ang = 2 * math.pi * a / 12
        pole(k, (r + 0.05) * math.cos(ang), (r + 0.05) * math.sin(ang), 0.2, 0.2 + wall_h, 0.06)
    z = 0.2 + wall_h
    k.lathe([(r + 0.8, -0.35), (r + 0.75, -0.15), (r * 0.6, roof_h * 0.45), (0.25, roof_h * 0.92), (0.01, roof_h)], (0, 0, z), S["THATCH"], 20)
    k.lathe([(r + 0.95, -0.5), (r + 0.85, -0.38), (r * 0.7, roof_h * 0.32), (r * 0.55, roof_h * 0.36)], (0, 0, z), S["REED"], 20)
    k.cyl((0, 0, z + roof_h + 0.3), 0.05, 0.03, 0.7, S["BAMBOO"], 6)


def flame(k, base, h, r, lean=(0.0, 0.0), seg=10, rings=9, m=None):
    """One flame tongue: bulb near the base tapering to a curling tip that leans by `lean` (m at the tip)."""
    m = S["FIRE"] if m is None else m
    bx, by, bz = base
    prev = None
    for j in range(rings + 1):
        t = j / rings
        rad = r * (math.sin(math.pi * (0.18 + 0.82 * t)) ** 0.8) * (1 - t) ** 0.35 + 0.004
        cx = bx + lean[0] * t * t
        cy = by + lean[1] * t * t
        ring = [k.bm.verts.new((cx + rad * math.cos(2 * math.pi * i / seg), cy + rad * math.sin(2 * math.pi * i / seg), bz + h * t))
                for i in range(seg)]
        if prev:
            for i in range(seg):
                ii = (i + 1) % seg
                k.bm.faces.new((prev[i], prev[ii], ring[ii], ring[i])).material_index = m
        else:
            k.bm.faces.new(list(reversed(ring))).material_index = m
        prev = ring
    k.bm.faces.new(prev).material_index = m


def flame_material(strength=7.0):
    """MAT_Fire as soft flame: hot yellow core fading to deep orange and transparent toward the tips
    (object height) and at grazing edges (layer weight), additive so it never darkens."""
    bpy = U.bpy
    mat = bpy.data.materials["MAT_Fire"]
    nt = mat.node_tree
    nt.nodes.clear()
    N, L = nt.nodes, nt.links
    o = N.new("ShaderNodeOutputMaterial")
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.25; mr.inputs["From Max"].default_value = 2.0
    L.new(sep.outputs["Z"], mr.inputs["Value"])
    ramp = N.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position = 0.0; e[0].color = (1.0, 0.62, 0.16, 1)
    e[1].position = 1.0; e[1].color = (0.9, 0.12, 0.01, 1)
    L.new(mr.outputs["Result"], ramp.inputs["Fac"])
    inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    L.new(mr.outputs["Result"], inv.inputs[1])
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.4
    f1 = N.new("ShaderNodeMath"); f1.operation = "SUBTRACT"; f1.inputs[0].default_value = 1.0
    L.new(lw.outputs["Facing"], f1.inputs[1])
    a = N.new("ShaderNodeMath"); a.operation = "MULTIPLY"
    L.new(inv.outputs[0], a.inputs[0]); L.new(f1.outputs[0], a.inputs[1])
    st = N.new("ShaderNodeMath"); st.operation = "MULTIPLY"; st.inputs[1].default_value = strength
    L.new(a.outputs[0], st.inputs[0])
    em = N.new("ShaderNodeEmission")
    L.new(ramp.outputs["Color"], em.inputs["Color"]); L.new(st.outputs[0], em.inputs["Strength"])
    tr = N.new("ShaderNodeBsdfTransparent")
    ad = N.new("ShaderNodeAddShader")
    L.new(tr.outputs[0], ad.inputs[0]); L.new(em.outputs[0], ad.inputs[1])
    L.new(ad.outputs[0], o.inputs["Surface"])


def kit_fire_pit(k):
    """Stone ring, ash bed, teepee logs, flames (emissive) and embers."""
    rng = U.random.Random(3)
    k.cyl((0, 0, 0.03), 1.05, 1.0, 0.06, S["ASH"], 20)
    for i in range(13):
        a = 2 * math.pi * i / 13
        k.blob((1.15 * math.cos(a), 1.15 * math.sin(a), 0.12), 0.22, S["STONE"], 1, 0.2, 0.7, rng)
    for i in range(7):
        a = 2 * math.pi * i / 7 + 0.3
        k.limb((0.95 * math.cos(a), 0.95 * math.sin(a), 0.05), (0.12 * math.cos(a), 0.12 * math.sin(a), 0.95), 0.07, 0.05, S["BARK"], 6)
    k.blob((0, 0, 0.12), 0.55, S["EMBER"], 1, 0.3, 0.35, rng)
    for i in range(9):
        a = 2 * math.pi * i / 8 + rng.uniform(-0.2, 0.2)
        rr = rng.uniform(0.18, 0.4) if i else 0.0
        h = rng.uniform(0.7, 1.3) if i else 1.75
        lean = (rng.uniform(-0.25, 0.25) + 0.15 * math.cos(a), rng.uniform(-0.25, 0.25) + 0.15 * math.sin(a))
        flame(k, (rr * math.cos(a), rr * math.sin(a), 0.18), h, 0.24 if i else 0.36, lean)


def kit_vedi(k):
    """Stepped earthen fire altar (vedi) with a square kunda, ladle rest and kusha grass edging."""
    steps = [(2.6, 0.25), (2.1, 0.25), (1.6, 0.25)]
    z = 0
    for w, h in steps:
        k.box((0, 0, z + h / 2), (w, w, h), S["PLASTER"])
        k.box((0, 0, z + h - 0.02), (w + 0.04, w + 0.04, 0.04), S["TERRACOTTA"])
        z += h
    k.box((0, 0, z - 0.06), (0.8, 0.8, 0.1), S["ENAMEL"])
    k.blob((0, 0, z - 0.02), 0.3, S["EMBER"], 1, 0.3, 0.3)
    for i in range(4):
        a = 2 * math.pi * i / 4
        flame(k, (0.12 * math.cos(a), 0.12 * math.sin(a), z), 0.55 + 0.1 * (i % 2), 0.12, (0.05 * math.cos(a), 0.05 * math.sin(a)), 8, 6)
    # clay pots at the corners of the lowest step
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.lathe([(0.14, 0), (0.2, 0.1), (0.21, 0.2), (0.12, 0.32), (0.13, 0.36), (0.01, 0.36)],
                    (sx * 1.15, sy * 1.15, 0.25), S["TERRACOTTA"], 12)
    # kusha grass mat in front (east side, priest seat)
    k.box((0, -2.0, 0.02), (1.2, 0.8, 0.04), S["REED"])
    # fence of four sacred sticks with a cord
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl((sx * 1.6, sy * 1.6, 0.45), 0.03, 0.025, 0.9, S["BAMBOO"], 6)
    for (a, b) in (((-1.6, -1.6), (1.6, -1.6)), ((1.6, -1.6), (1.6, 1.6)), ((1.6, 1.6), (-1.6, 1.6)), ((-1.6, 1.6), (-1.6, -1.6))):
        k.limb((a[0], a[1], 0.8), (b[0], b[1], 0.8), 0.012, 0.012, S["ROPE"], 4)


def kit_cloth_line(k, span=6.5):
    """Two bamboo poles, a sagging rope, and hanging drying cloths (saffron, white, red)."""
    h = 2.3
    for x in (-span / 2, span / 2):
        pole(k, x, 0, 0, h + 0.2, 0.06)
    n = 10
    pts = []
    for i in range(n + 1):
        t = i / n
        x = -span / 2 + span * t
        pts.append(Vector((x, 0, h - 0.35 * math.sin(math.pi * t))))
    for a, b in zip(pts, pts[1:]):
        k.limb(a, b, 0.015, 0.015, S["ROPE"], 4)
    cloths = [(0.18, 1.0, 1.5, "CLOTHSAFFRON"), (0.42, 1.3, 1.1, "CLOTHWHITE"), (0.66, 0.9, 1.6, "CLOTHRED"), (0.86, 0.7, 1.0, "CLOTHWHITE")]
    for t, cw, ch, m in cloths:
        x = -span / 2 + span * t
        z = h - 0.35 * math.sin(math.pi * t)
        # folded over the rope: two slightly separated panels with a gentle bulge
        for s, ln in ((-1, ch), (1, ch * 0.8)):
            segs = 4
            for j in range(segs):
                z0 = z - ln * j / segs
                z1 = z - ln * (j + 1) / segs
                bulge = 0.05 * math.sin(math.pi * (j + 0.5) / segs)
                k.box((x, s * (0.03 + bulge), (z0 + z1) / 2), (cw, 0.02, ln / segs + 0.01), S[m])


def kit_woodpile(k):
    """Stacked split logs under a small leaf lean-to, with a chopping stump."""
    rng = U.random.Random(5)
    for layer in range(4):
        n = 7 - layer
        for i in range(n):
            y = (i - (n - 1) / 2) * 0.26
            z = 0.13 + layer * 0.23
            L = 1.6 + rng.uniform(-0.1, 0.1)
            k.limb((-L / 2, y, z), (L / 2, y + rng.uniform(-0.04, 0.04), z), 0.12, 0.11, S["BARK"], 7)
    for x in (-1.0, 1.0):
        pole(k, x, 0.7, 0, 1.6, 0.06)
        pole(k, x, -0.9, 0, 1.2, 0.06)
    mat = Matrix.Translation((0, -0.1, 1.45)) @ Matrix.Rotation(0.25, 4, "X")
    res = __import__("bmesh").ops.create_cube(k.bm, size=1, matrix=mat @ Matrix.Diagonal((2.4, 2.0, 0.1, 1)))
    k._paint(res["verts"], S["LEAF"])
    k.cyl((1.6, -0.6, 0.25), 0.3, 0.28, 0.5, S["BARK"], 12)
    k.cyl((1.6, -0.6, 0.505), 0.27, 0.27, 0.01, S["WOOD"], 12)


def kit_sal(k, h=26.0, seed=1):
    """Sal tree (Shorea robusta): tall straight trunk, small high crown of clustered foliage."""
    rng = U.random.Random(seed)
    tr = h * 0.016
    top = Vector((rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), h * 0.62))
    k.limb((0, 0, -0.5), top, tr, tr * 0.55, S["BARK"], 9)
    k.cyl((0, 0, 0.15), tr * 1.5, tr, 0.6, S["BARK"], 9)
    tips = []
    for i in range(5):
        a = 2 * math.pi * i / 5 + rng.uniform(-0.4, 0.4)
        L = h * rng.uniform(0.12, 0.2)
        base = top - Vector((0, 0, rng.uniform(0, h * 0.12)))
        tip = base + Vector((math.cos(a) * L, math.sin(a) * L, h * rng.uniform(0.1, 0.22)))
        k.limb(base, tip, tr * 0.4, tr * 0.15, S["BARK"], 6)
        tips.append(tip)
    for t in tips:
        for _ in range(5):
            c = t + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.3, 0.8))) * h * 0.07
            k.blob(c, h * rng.uniform(0.05, 0.085), S["FOLIAGE"] if rng.random() < 0.7 else S["LEAF"], 3, 0.22, 0.7, rng)
    k.blob(top + Vector((0, 0, h * 0.3)), h * 0.1, S["FOLIAGE"], 3, 0.2, 0.8, rng)
    # a few low epiphyte tufts on the trunk
    for i in range(2):
        z = h * rng.uniform(0.3, 0.5)
        f = z / (h * 0.62)
        k.blob((top.x * f + 0.4, top.y * f, z), 0.9, S["LEAF"], 1, 0.3, 0.6, rng)


def kit_banyan(k, h=19.0):
    """Great banyan: buttress trunk, wide spreading limbs, clumped umbrella crown, curtain of aerial roots."""
    rng = U.random.Random(11)
    top = Vector((0, 0, h * 0.42))
    k.limb((0, 0, -0.5), top, 1.5, 1.1, S["BARK"], 12)
    for i in range(7):  # buttress flare
        a = 2 * math.pi * i / 7
        k.limb((0, 0, 3.5), (2.6 * math.cos(a), 2.6 * math.sin(a), -0.3), 0.75, 0.35, S["BARK"], 8)
    tips = []
    for i in range(8):
        a = 2 * math.pi * i / 8 + rng.uniform(-0.25, 0.25)
        L = h * rng.uniform(0.45, 0.62)
        mid = top + Vector((math.cos(a) * L * 0.5, math.sin(a) * L * 0.5, h * rng.uniform(0.12, 0.2)))
        tip = top + Vector((math.cos(a) * L, math.sin(a) * L, h * rng.uniform(0.18, 0.3)))
        k.limb(top, mid, 0.7, 0.45, S["BARK"], 8)
        k.limb(mid, tip, 0.45, 0.18, S["BARK"], 7)
        tips.append((mid, tip))
        for j in range(4):  # hanging aerial roots, a few reach the ground as pillars
            p = top + (tip - top) * rng.uniform(0.35, 0.95)
            if j == 0:
                k.limb(p, (p.x, p.y, -0.3), 0.18, 0.28, S["BARK"], 7)
            else:
                k.limb(p, (p.x, p.y, p.z * rng.uniform(0.25, 0.7)), 0.05, 0.02, S["BARK"], 4)
    for mid, tip in tips:
        for c0 in (mid, tip):
            for _ in range(4):
                c = c0 + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0.1, 0.8))) * h * 0.12
                k.blob(c, h * rng.uniform(0.1, 0.15), S["FOLIAGE"] if rng.random() < 0.75 else S["LEAF"], 3, 0.22, 0.6, rng)
    k.blob(top + Vector((0, 0, h * 0.45)), h * 0.3, S["FOLIAGE"], 3, 0.2, 0.55, rng)


def kit_bush(k, seed=2, r=1.4):
    rng = U.random.Random(seed)
    for _ in range(5):
        k.blob((rng.uniform(-r, r) * 0.6, rng.uniform(-r, r) * 0.6, r * rng.uniform(0.3, 0.7)), r * rng.uniform(0.45, 0.7),
               S["LEAF"] if rng.random() < 0.5 else S["FOLIAGE"], 1, 0.35, 0.7, rng)


def kit_reeds(k, seed=4):
    rng = U.random.Random(seed)
    for _ in range(26):
        x, y = rng.uniform(-1.4, 1.4), rng.uniform(-1.4, 1.4)
        h = rng.uniform(1.2, 2.4)
        lean = Vector((rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25), 0))
        k.limb((x, y, -0.3), Vector((x, y, h)) + lean, 0.025, 0.004, S["REED"], 4)


def kit_lotus_pads(k, seed=6):
    rng = U.random.Random(seed)
    for _ in range(14):
        x, y = rng.uniform(-4, 4), rng.uniform(-3, 3)
        r = rng.uniform(0.25, 0.5)
        k.cyl((x, y, 0.01), r, r, 0.02, S["GRASS"], 12)
    for _ in range(4):
        x, y = rng.uniform(-3, 3), rng.uniform(-2, 2)
        for i in range(8):
            a = 2 * math.pi * i / 8
            k.limb((x, y, 0.03), (x + 0.16 * math.cos(a), y + 0.16 * math.sin(a), 0.2), 0.05, 0.015, S["PINK"], 5)
        k.blob((x, y, 0.08), 0.06, S["SAFFRON"], 1, 0.1, 1.0, rng)


def kit_rock(k, seed=8, r=1.0):
    rng = U.random.Random(seed)
    k.blob((0, 0, r * 0.25), r, S["STONE"], 2, 0.3, 0.55, rng)
    k.blob((r * 0.7, r * 0.3, r * 0.1), r * 0.5, S["STONE"], 1, 0.3, 0.6, rng)


def kit_ferns(k, seed=9):
    """Foreground framing: a clump of fern fronds and a few wild flowers."""
    rng = U.random.Random(seed)
    for i in range(14):
        a = 2 * math.pi * i / 14 + rng.uniform(-0.2, 0.2)
        L = rng.uniform(0.7, 1.3)
        mid = Vector((math.cos(a) * L * 0.5, math.sin(a) * L * 0.5, L * 0.55))
        tip = Vector((math.cos(a) * L, math.sin(a) * L, L * 0.35))
        k.limb((0, 0, 0), mid, 0.06, 0.05, S["LEAF"], 4)
        k.limb(mid, tip, 0.05, 0.01, S["LEAF"], 4)
    for _ in range(5):
        x, y = rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6)
        h = rng.uniform(0.5, 0.9)
        k.limb((x, y, 0), (x, y, h), 0.008, 0.006, S["REED"], 4)
        k.blob((x, y, h), 0.06, S["SAFFRON"], 1, 0.2, 0.8, rng)


def kit_grass_tuft(k, seed=12):
    """Clump of wild grass blades for breaking up the trodden ground."""
    rng = U.random.Random(seed)
    for _ in range(18):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(0, 0.25)
        x, y = r * math.cos(a), r * math.sin(a)
        h = rng.uniform(0.25, 0.6)
        tip = Vector((x + math.cos(a) * h * 0.4, y + math.sin(a) * h * 0.4, h))
        k.limb((x, y, -0.05), tip, 0.02, 0.003, S["GRASS"] if rng.random() < 0.6 else S["REED"], 3)


def kit_mist(k, w=60.0, d=30.0):
    U.card(k, (0, 0, 0), w, d, S["MIST"], rx=0)


def kit_mist_wall(k, w=50.0, h=10.0):
    U.card(k, (0, 0, h / 2), w, h, S["MIST"], rx=90)


def kit_skins_seat(k):
    """Bark-cloth / deerskin seat with a water pot and a bow rack (exile life), near the fire."""
    k.box((0, 0, 0.12), (1.8, 0.6, 0.24), S["BARK"])          # log bench
    k.box((0, 0, 0.25), (1.2, 0.7, 0.02), S["PLANETC"])        # hide rug (tan)
    k.lathe([(0.12, 0), (0.22, 0.12), (0.22, 0.24), (0.1, 0.36), (0.12, 0.42), (0.01, 0.42)], (1.2, 0.2, 0), S["TERRACOTTA"], 12)
    for x in (-1.4, -0.7):  # rack
        pole(k, x, 0.6, 0, 1.6, 0.04, S["WOOD"])
    k.limb((-1.5, 0.6, 1.45), (-0.6, 0.6, 1.45), 0.035, 0.035, S["WOOD"], 6)
    # an unstrung bow leaning on the rack (curved limb)
    pts = [Vector((-1.05 + 0.12 * math.sin(math.pi * t), 0.5, 0.05 + 1.7 * t)) for t in (0, 0.25, 0.5, 0.75, 1.0)]
    for a, b in zip(pts, pts[1:]):
        k.limb(a, b, 0.025, 0.02, S["WOOD"], 6)


# ------------------------------------------------------------------ layout
def build(world):
    W = world
    W.piece("Exile_Terrain", kit_terrain)
    W.piece("Exile_Lake", kit_lake)
    W.piece("Exile_Parnashala_A", kit_parnashala)
    W.piece("Exile_Parnashala_B", kit_parnashala, 3.8, 3.0, 1.5, 1.8, False)
    W.piece("Exile_RoundHut", kit_round_hut)
    W.piece("Exile_FirePit", kit_fire_pit)
    W.piece("Exile_Vedi", kit_vedi)
    W.piece("Exile_ClothLine", kit_cloth_line)
    W.piece("Exile_Woodpile", kit_woodpile)
    W.piece("Exile_Seat", kit_skins_seat)
    for i, h in enumerate((24.0, 28.0, 31.0)):
        W.piece(f"Exile_Sal_{'ABC'[i]}", kit_sal, h, 1 + i)
    W.piece("Exile_Banyan", kit_banyan)
    W.piece("Exile_Bush_A", kit_bush, 2, 1.4)
    W.piece("Exile_Bush_B", kit_bush, 7, 2.2)
    W.piece("Exile_Reeds", kit_reeds)
    W.piece("Exile_LotusPads", kit_lotus_pads)
    W.piece("Exile_Rock", kit_rock)
    W.piece("Exile_Ferns", kit_ferns)
    W.piece("Exile_GrassTuft", kit_grass_tuft)
    W.piece("Exile_Mist", kit_mist)
    W.piece("Exile_MistWall", kit_mist_wall)

    rng = W.rng
    W.put("Exile_Terrain")
    W.put("Exile_Lake")
    g = ground_z
    # camp: fire at origin; huts on an arc toward the lake; vedi to the east of the fire
    W.put("Exile_FirePit", 0, 0, g(0, 0) - 0.02)
    huts = [("Exile_Parnashala_A", -9.5, 9.0, -20), ("Exile_Parnashala_A", 3.0, 13.0, 5),
            ("Exile_RoundHut", 13.0, 7.0, 35), ("Exile_Parnashala_B", -17.0, 1.0, -55),
            ("Exile_RoundHut", -3.5, 19.5, 0)]
    for n, x, y, yaw in huts:
        W.put(n, x, y, g(x, y) - 0.15, yaw)
    W.put("Exile_Vedi", 8.0, -3.5, g(8, -3.5) - 0.05, 10)
    W.put("Exile_ClothLine", -8.0, -4.0, g(-8, -4) - 0.05, 75)
    W.put("Exile_Woodpile", 8.5, 12.0, g(8.5, 12) - 0.05, -20)
    W.put("Exile_Seat", -2.6, -1.4, g(-2.6, -1.4) - 0.02, 60)
    W.put("Exile_Seat", 2.4, 2.2, g(2.4, 2.2) - 0.02, 230)
    W.put("Exile_Banyan", -24.0, 18.0, g(-24, 18) - 0.2, 30)
    # forest ring of sal trees (keep the lake side and a view lane open)
    placed = []
    tries = 0
    while len(placed) < 230 and tries < 6000:
        tries += 1
        x, y = rng.uniform(-125, 125), rng.uniform(-125, 125)
        r = math.hypot(x, y - 4)
        if r < 24 or lake_f(x, y) < 1.25:
            continue
        if math.hypot(x + 24, y - 18) < 12 or math.hypot(x + 19, y - 63) < 22:
            continue
        if any((x - px) ** 2 + (y - py) ** 2 < 36 for px, py in placed):
            continue
        placed.append((x, y))
        W.put(f"Exile_Sal_{rng.choice('ABC')}", x, y, g(x, y) - 0.3, rng.uniform(0, 360), rng.uniform(0.85, 1.15))
    # understory bushes
    for _ in range(140):
        x, y = rng.uniform(-110, 110), rng.uniform(-110, 110)
        if math.hypot(x, y - 4) < 19 or lake_f(x, y) < 1.15:
            continue
        W.put(rng.choice(["Exile_Bush_A", "Exile_Bush_B"]), x, y, g(x, y) - 0.2, rng.uniform(0, 360), rng.uniform(0.7, 1.3))
    # lake edge: reeds and rocks on the shoreline ring, lotus pads on the water
    for i in range(70):
        a = rng.uniform(0, 2 * math.pi)
        f = rng.uniform(0.92, 1.12)
        x = LAKE_C[0] + LAKE_R[0] * f * math.cos(a)
        y = LAKE_C[1] + LAKE_R[1] * f * math.sin(a)
        W.put("Exile_Reeds", x, y, max(g(x, y), WATER_Z - 0.2), rng.uniform(0, 360), rng.uniform(0.8, 1.3))
    for i in range(16):
        a = rng.uniform(0, 2 * math.pi)
        x = LAKE_C[0] + LAKE_R[0] * 1.05 * math.cos(a)
        y = LAKE_C[1] + LAKE_R[1] * 1.05 * math.sin(a)
        W.put("Exile_Rock", x, y, g(x, y) - 0.3, rng.uniform(0, 360), rng.uniform(0.6, 1.6))
    for i in range(9):
        a = rng.uniform(0, 2 * math.pi)
        f = rng.uniform(0.35, 0.8)
        x = LAKE_C[0] + LAKE_R[0] * f * math.cos(a)
        y = LAKE_C[1] + LAKE_R[1] * f * math.sin(a)
        W.put("Exile_LotusPads", x, y, WATER_Z + 0.005, rng.uniform(0, 360))
    # clearing dressing
    for x, y in ((-13, -6), (15, -2), (-6, 14), (17, 15), (-20, 10)):
        W.put("Exile_Rock", x, y, g(x, y) - 0.25, rng.uniform(0, 360), rng.uniform(0.3, 0.6))
    for x, y in ((-12, 15), (11, 17), (18, 2), (-19, -7), (6, -11)):
        W.put("Exile_Ferns", x, y, g(x, y) - 0.05, rng.uniform(0, 360), rng.uniform(1.0, 1.6))
    for _ in range(600):
        x, y = rng.uniform(-45, 45), rng.uniform(-40, 40)
        if math.hypot(x, y - 3) < 5 or lake_f(x, y) < 1.05:
            continue
        W.put("Exile_GrassTuft", x, y, g(x, y), rng.uniform(0, 360), rng.uniform(0.7, 1.8))
    # mist: low sheets over the lake and between tree layers
    W.put("Exile_Mist", LAKE_C[0], LAKE_C[1], WATER_Z + 0.6, 0)
    W.put("Exile_Mist", LAKE_C[0] - 10, LAKE_C[1] + 4, WATER_Z + 1.6, 20, s=1.2)
    W.put("Exile_Mist", 0, 0, 3.5, 10, s=2.6)
    for x, y, yaw in ((0, 95, 0), (-60, 40, 80), (70, 30, -80), (0, -70, 0), (-50, -40, 45), (55, -40, -45), (30, 110, 10)):
        W.put("Exile_MistWall", x, y, g(x, y) - 0.5, yaw, s=1.4)


# ------------------------------------------------------------------ shots
def clear_lights():
    for o in list(U.bpy.data.objects):
        if o.type == "LIGHT":
            U.bpy.data.objects.remove(o)


def shot_dusk(W):
    clear_lights()
    W.lights = []
    U.build_materials({
        "MAT_Mist": ("mist", (0.55, 0.52, 0.62), 0, 0, 0, 0, {"density": 0.35, "self_lit": 0.05}),
        "MAT_Fire": ("emit", (1.0, 0.36, 0.06), 0, 0, 0, 0, {"strength": 9.0}),
        "MAT_Ember": ("emit", (1.0, 0.18, 0.02), 0, 0, 0, 0, {"strength": 5.0}),
    }, haze=((0.30, 0.20, 0.26), 160.0, 0.7, 0.45))
    W.sky(2.0, -8.0, zenith=(0.012, 0.025, 0.09), horizon=(0.50, 0.18, 0.09), glow=(1.0, 0.40, 0.10),
          glow_power=30.0, glow_strength=1.2, ground=(0.03, 0.025, 0.025), sun_strength=1.5, sun_rgb=(1.0, 0.45, 0.2), curve=0.35)
    flame_material(7.0)
    U.add_bloom(threshold=1.0, strength=0.5, size=0.55)
    W.light("POINT", (0, 0, 1.4), 1800, (1.0, 0.5, 0.18), 0.6, name="L_Fire")
    W.light("POINT", (8.0, -3.5, 1.6), 350, (1.0, 0.55, 0.2), 0.3, name="L_Vedi")
    W.light("AREA", (0, -30, 30), 1500, U.hexrgb("#3E5A86"), 40, rot=(45, 0, 0), name="L_BlueFill")
    W.exposure = -0.3
    W.clear_cameras()
    W.camera((12.5, -15.5, 1.7), (1.0, 9.0, 4.6), lens=26)


def shot_morning(W):
    clear_lights()
    W.lights = []
    U.build_materials({
        "MAT_Mist": ("mist", (0.95, 0.88, 0.78), 0, 0, 0, 0, {"density": 0.35, "self_lit": 0.3}),
        "MAT_Water": ("pbr", (0.02, 0.10, 0.12), 0.04, 0.0, 0.0, 0.0, {"ripple": 1.5}),
    }, haze=((0.95, 0.83, 0.66), 170.0, 0.6, 0.85))
    W.sky(7.0, 122.0, disc=True, disc_strength=25.0, zenith=(0.30, 0.45, 0.75), horizon=(0.98, 0.86, 0.66), glow=(1.0, 0.78, 0.45),
          glow_power=14.0, glow_strength=1.4, ground=(0.3, 0.28, 0.24), sun_strength=4.0, sun_rgb=U.hexrgb("#FFC27A"), curve=0.55)
    W.light("AREA", (0, 60, 40), 2500, U.hexrgb("#7F93B8"), 60, rot=(0, 0, 0), name="L_SkyFill")
    flame_material(4.0)
    U.bpy.context.scene.render.use_compositing = False
    W.exposure = 0.0
    W.clear_cameras()
    W.camera((-19.0, 63.0, 1.4), (11.0, 23.0, 5.0), lens=30)


def shot_aerial(W):
    """Bonus: high establishing view of the clearing and the lake in morning light (layout review)."""
    shot_morning(W)
    W.clear_cameras()
    W.camera((16.0, 80.0, 24.0), (1.0, 4.0, 0.0), lens=28)


SHOTS = {"dusk": ("Exile_camp_dusk.jpg", shot_dusk), "morning": ("Exile_lake_morning.jpg", shot_morning),
         "aerial": ("Exile_clearing_aerial.jpg", shot_aerial)}


def main():
    cli = U.parse_cli(HERE)
    out = cli["out"]
    W = U.UWorld("ExileCamps", seed=12)
    U.build_materials()
    t0 = U.time.time()
    build(W)
    build_s = round(U.time.time() - t0, 1)
    renders = []
    if not cli["no_render"]:
        os.makedirs(os.path.join(out, "renders"), exist_ok=True)
        for key, (fn, setup) in SHOTS.items():
            if cli["shots"] and key not in cli["shots"]:
                continue
            setup(W)
            path = os.path.join(out, "renders", fn)
            sec = W.render(path, 1280, 720, cli["samples"], cli["pct"])
            renders.append({"shot": key, "file": "renders/" + fn, "seconds": sec, "samples": cli["samples"],
                            "res": [1280 * cli["pct"] // 100, 720 * cli["pct"] // 100]})
            print("rendered", key, sec, "s")
    prev = os.path.join(out, "world_index.json")
    if (cli["shots"] or cli["no_render"]) and os.path.exists(prev):  # partial re-render: keep the other shots' records
        import json
        done = {r["shot"] for r in renders}
        renders = [r for r in json.load(open(prev)).get("renders", []) if r["shot"] not in done] + renders
    idx = W.write_index(out, renders, {"build_s": build_s, "notes": "Kamyaka / Dvaita forest exile camp blockout"})
    print("pieces", idx["piece_count"], "placements", idx["placement_count"], "placed tris", idx["placed_tris"])


if __name__ == "__main__":
    main()
