"""Shared helpers for the vessels / ritual generators (props_vessels_ritual).

Builds on studio/assets/india_pack/lib/ipk.py (read-only import). Everything is procedural.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import ipk  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

# extra palette entries (plain PBR values, no textures)
ipk.PALETTE.update({
    "coir":        ((0.20, 0.11, 0.045), 0.95, 0.0),   # coconut husk
    "mango_leaf":  ((0.06, 0.24, 0.04), 0.45, 0.0),   # glossy mango leaf
    "kusha":       ((0.36, 0.31, 0.12), 0.85, 0.0),   # dry kusha grass
    "brick":       ((0.55, 0.25, 0.14), 0.90, 0.0),   # fired brick
    "clay_buff":   ((0.72, 0.50, 0.32), 0.90, 0.0),   # unfired / buff clay
    "ghee":        ((0.95, 0.78, 0.35), 0.35, 0.0),
    "wick":        ((0.92, 0.88, 0.78), 0.90, 0.0),
    "vermilion":   ((0.75, 0.05, 0.02), 0.70, 0.0),   # kumkum
    "turmeric":    ((0.95, 0.62, 0.05), 0.80, 0.0),
    "bone":        ((0.88, 0.82, 0.66), 0.45, 0.0),
    "copper_old":  ((0.55, 0.28, 0.17), 0.45, 1.0),
    "jasmine":     ((0.95, 0.94, 0.88), 0.70, 0.0),
    "rose":        ((0.62, 0.04, 0.08), 0.65, 0.0),
    "sandal_paste": ((0.85, 0.70, 0.45), 0.85, 0.0),
    "rice":        ((0.93, 0.91, 0.84), 0.75, 0.0),
    "wood_pale":   ((0.55, 0.40, 0.24), 0.75, 0.0),  # samidh / unvarnished twigs
    "string_red":  ((0.60, 0.08, 0.05), 0.85, 0.0),  # mauli thread
})


ipk.PALETTE.update({
    "fire":       ((1.00, 0.30, 0.03), 0.80, 0.0),   # havan flame tongue (emissive)
    "fire_core":  ((1.00, 0.72, 0.30), 0.80, 0.0),   # inner bright core (emissive)
})
ipk.EMISSIVE.update({"fire": 1.6, "fire_core": 2.6})


def mat(n):
    m = ipk.mat(n)
    m.use_backface_culling = False
    return m


def _off2d(pts, wall):
    """Offset a (r, z) profile inward by wall along 2D normals."""
    out = []
    n = len(pts)
    for i, (r, z) in enumerate(pts):
        a = pts[max(i - 1, 0)]
        b = pts[min(i + 1, n - 1)]
        dr, dz = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dr, dz) or 1.0
        nr, nz = dz / L, -dr / L            # outward normal (to +r side when going up)
        out.append((max(r - wall * nr, 0.0015), z - wall * nz))
    return out


def vessel(name, outer, wall=0.004, material="brass", segs=40, lip=True, inner_floor=None):
    """Hollow turned vessel. `outer` = (r, z) list from the base centre (r=0) up to the lip.
    The wall is offset inward and the inside closes at r=0 at the floor."""
    body = outer[1:] if outer[0][0] == 0 else outer
    inner = _off2d(body, wall)
    rl, zl = outer[-1]
    prof = list(outer)
    if lip:
        prof.append((rl - wall * 0.5, zl + wall * 0.45))
    inner = [p for p in inner if p[1] > (inner_floor if inner_floor is not None else outer[0][1] + wall)]
    prof += list(reversed(inner))
    floor = inner_floor if inner_floor is not None else outer[0][1] + wall
    prof.append((0.0, floor))
    ob = ipk.lathe(name, prof, material, segs=segs)
    ipk.smooth(ob, 50)
    return ob


def solid(name, prof, material, segs=32, angle=50, loc=(0, 0, 0)):
    ob = ipk.lathe(name, prof, material, segs=segs, loc=loc)
    ipk.smooth(ob, angle)
    return ob


def curve_pts(p0, d0, length, droop, n):
    """Spine points from p0 heading d0 (unit-ish), bending down by droop (fraction of length)."""
    p0, d0 = Vector(p0), Vector(d0).normalized()
    return [p0 + d0 * length * (i / (n - 1)) + Vector((0, 0, -droop * length * (i / (n - 1)) ** 2))
            for i in range(n)]


def leaf(name, base, direction, length, width, droop=0.3, material="mango_leaf", n=8, fold=0.25,
         twist=0.0, thick=0.0012):
    """Lanceolate leaf (mango / peepal-ish) along a drooping spine; slight V fold at the midrib.
    Two-sided thin solid (top and bottom sheets joined at the edge)."""
    spine = curve_pts(base, direction, length, droop, n)
    bm = bmesh.new()
    rows = []
    for i, p in enumerate(spine):
        t = i / (n - 1)
        a = spine[max(i - 1, 0)]
        b = spine[min(i + 1, n - 1)]
        tan = (b - a).normalized()
        side = tan.cross(Vector((0, 0, 1)))
        if side.length < 1e-4:
            side = Vector((1, 0, 0))
        side.normalize()
        up = side.cross(tan).normalized()
        if twist:
            side = (side * math.cos(twist * t) + up * math.sin(twist * t)).normalized()
            up = side.cross(tan).normalized()
        w = width * 0.5 * (math.sin(math.pi * min(t, 1.0) ** 0.75) if t < 1 else 0.0)
        w = max(w, 0.0)
        f = w * fold
        L = bm.verts.new(p - side * w + up * f)
        M_top = bm.verts.new(p + up * thick)
        M_bot = bm.verts.new(p - up * thick)
        R = bm.verts.new(p + side * w + up * f)
        rows.append((L, M_top, R, M_bot))
    for i in range(n - 1):
        L0, T0, R0, B0 = rows[i]
        L1, T1, R1, B1 = rows[i + 1]
        for f in ((L0, T0, T1, L1), (T0, R0, R1, T1), (R0, B0, B1, R1), (B0, L0, L1, B1)):
            try:
                bm.faces.new(f)
            except ValueError:
                pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = ipk.obj_from_bm(name, bm, mat(material))
    ipk.smooth(ob, 70)
    return ob


def flame(name, loc, h=0.03, material="ghee_flame", lean=0.0, wave=0.0, seed=0):
    """Teardrop flame (emissive) standing on loc: round base, pointed curling tip."""
    rb = h * 0.2
    prof = [(0, 0)]
    for i in range(1, 5):                      # round bottom (quarter circle)
        a = -math.pi / 2 + (math.pi / 2) * i / 4
        prof.append((rb * math.cos(a), rb + rb * math.sin(a)))
    for i in range(1, 9):                      # taper to the tip
        t = i / 9
        prof.append((max(rb * (1 - t) ** 1.4 * (1 + 0.25 * math.sin(math.pi * t)), 0.0003), rb + (h - rb) * t))
    prof.append((0, h))
    ob = solid(name, prof, material, segs=12, angle=80, loc=loc)
    if lean or wave:
        for v in ob.data.vertices:
            t = v.co.z / h
            v.co.x += lean * h * t * t + wave * h * math.sin(t * 5 + seed) * t
    return ob


def marigold(name, loc, r=0.02, material="flower_mari", seed=0):
    """Ruffled pom-pom flower head."""
    rnd = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=7, radius=r)
    for v in bm.verts:
        k = 1 + 0.12 * math.sin(v.co.x / r * 9 + v.co.y / r * 7) * math.cos(v.co.z / r * 8) + rnd.uniform(-0.05, 0.05)
        v.co *= k
        v.co.z *= 0.8
    ob = ipk.obj_from_bm(name, bm, mat(material))
    ob.location = loc
    ipk.smooth(ob, 80)
    return ob


def coconut(name, loc, r=0.055, tuft=True):
    """Husked coconut (coir) with a fibre tuft on top: ellipsoid lathe."""
    prof = [(0, -r * 1.0)]
    for i in range(1, 12):
        a = -math.pi / 2 + math.pi * i / 12
        rr = r * 0.92 * math.cos(a)
        zz = r * 1.18 * math.sin(a)
        if zz > 0:
            rr *= 1 - 0.18 * (zz / (r * 1.18)) ** 2
        prof.append((rr, zz))
    prof.append((0.0, r * 1.18))
    ob = solid(name, prof, "coir", segs=18, angle=60)
    ob.location = loc
    parts = [ob]
    if tuft:
        for k in range(7):
            a = 2 * math.pi * k / 7
            p0 = Vector(loc) + Vector((0, 0, r * 1.12))
            d = Vector((math.cos(a) * 0.5, math.sin(a) * 0.5, 1.0))
            parts.append(ipk.tube(name + f"_tuft{k}", curve_pts(p0, d, r * 0.55, 0.5, 4), r * 0.05, "coir", segs=5))
    return parts


def ring_of(fn, count, radius, z, **kw):
    out = []
    for i in range(count):
        a = 2 * math.pi * i / count
        out.append(fn(i, a, Vector((radius * math.cos(a), radius * math.sin(a), z)), **kw))
    return out


def thread_wrap(name, r, z, turns=3, pitch=0.004, thick=0.0012, material="string_red"):
    """Mauli thread wound around a neck of radius r at height z."""
    pts = []
    n = 24 * turns
    for i in range(n + 1):
        a = 2 * math.pi * i / 24
        pts.append((r * math.cos(a), r * math.sin(a), z + pitch * i / 24))
    return ipk.tube(name, pts, thick, material, segs=5)


def incise_bands(ob, bands, depth=0.0015):
    """Push vertices inward in thin z-bands (bands = list of (z0, z1)) to fake incised grooves.
    Works on lathe objects whose rings sit at those heights (add matching profile points)."""
    me = ob.data
    for v in me.vertices:
        for z0, z1 in bands:
            if z0 <= v.co.z <= z1:
                r = math.hypot(v.co.x, v.co.y)
                if r > 1e-4:
                    s = (r - depth) / r
                    v.co.x *= s
                    v.co.y *= s


def set_mat(ob, name):
    ob.data.materials.clear()
    ob.data.materials.append(mat(name))
    return ob


def bend_box(name, size, loc, material, rot=(0, 0, 0), bevel=0.0):
    return ipk.box(name, size, loc, material, rot=rot, bevel=bevel)


def run(builders, here):
    ipk.run_cli(builders, here)


def spline(ctrl, n=5):
    """Catmull-Rom through (r, z) control points; n samples per segment."""
    P = [ctrl[0]] + list(ctrl) + [ctrl[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    out.append(tuple(ctrl[-1]))
    return [(max(r, 0.0), z) for r, z in out]


def r_at(prof, z):
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        if z0 <= z <= z1 and z1 > z0:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return None


def with_grooves(body, grooves, depth=0.002, w=0.004, ridge=False):
    """body: monotone-z (r, z) list. grooves: list of z centres. Inserts a V groove (or a raised
    ridge if ridge=True) of width w at each z. Returns new profile."""
    zs = {round(z, 6) for _, z in body}
    extra = {}
    for zc in grooves:
        for dz, k in ((-w, 0), (-w / 2, 0.6), (0, 1.0), (w / 2, 0.6), (w, 0)):
            extra[round(zc + dz, 6)] = max(extra.get(round(zc + dz, 6), 0), k)
    pts = []
    for z in sorted(zs | set(extra)):
        r = r_at(body, z) if z not in zs else dict((round(zz, 6), rr) for rr, zz in body)[z]
        if r is None:
            continue
        k = extra.get(z, 0)
        r = r + (depth * k if ridge else -depth * k)
        pts.append((r, z))
    if body[0][0] == 0 and pts[0][0] != 0:
        pts.insert(0, body[0])
    return pts


def handmade(ob, amp=0.006, seed=1):
    """Small irregular wobble for wheel-thrown clay."""
    import random as _r
    rnd = _r.Random(seed)
    ph = [rnd.uniform(0, 6.28) for _ in range(3)]
    for v in ob.data.vertices:
        a = math.atan2(v.co.y, v.co.x)
        k = 1 + amp * (math.sin(2 * a + ph[0] + v.co.z * 9) * 0.6 + math.sin(3 * a + ph[1]) * 0.4)
        v.co.x *= k
        v.co.y *= k


# ------------------------------------------------------------------ emissive look fix
# Fire / flame materials: dark base colour so the sun does not wash them out, and a stronger
# saturated emission (AgX keeps it orange instead of pale peach). Patched into ipk.mat so every
# lathe/sphere/tube built with a palette name gets it.
ipk.PALETTE["fire"] = ((1.00, 0.12, 0.0), 1.0, 0.0)
ipk.PALETTE["fire_core"] = ((1.00, 0.36, 0.02), 1.0, 0.0)
ipk.PALETTE["ember"] = ((1.00, 0.12, 0.0), 0.8, 0.0)
ipk.PALETTE["ghee_flame"] = ((1.00, 0.36, 0.03), 0.5, 0.0)
EMIT_FIX = {"fire": 1.5, "fire_core": 2.6, "ember": 1.2, "ghee_flame": 2.2}
_ipk_mat = ipk.mat


def _mat_fixed(name):
    m = _ipk_mat(name)
    if name in EMIT_FIX and not m.get("vr_fixed"):
        b = m.node_tree.nodes.get("Principled BSDF")
        col = ipk.PALETTE[name][0]
        b.inputs["Base Color"].default_value = (col[0] * 0.25, col[1] * 0.25, col[2] * 0.25, 1)
        b.inputs["Emission Color"].default_value = (*col, 1)
        b.inputs["Emission Strength"].default_value = EMIT_FIX[name]
        m["vr_fixed"] = 1
    return m


ipk.mat = _mat_fixed
