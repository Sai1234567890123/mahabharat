"""Household / Vrindavan / ashram extras: spouted water pitcher (jhari), grain baskets and winnowing tray,
wooden ulukhal mortar with musal pestle, stone khal-batta, butter churn (mathani in a dahi pot, tied to a post),
chheenka rope sling with butter pot, bansuri flute, peacock feathers.

python3 gen_extras.py [out_dir] [--only Name,..] [--no-render]
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vrlib as V  # noqa: E402
from vrlib import ipk  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402
from gen_pots import pot_profile  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ipk.PALETTE.update({
    "cane":        ((0.58, 0.42, 0.20), 0.80, 0.0),   # split bamboo / cane weave
    "cane_dk":     ((0.40, 0.27, 0.12), 0.85, 0.0),
    "wheat":       ((0.78, 0.58, 0.28), 0.85, 0.0),
    "lentil":      ((0.80, 0.42, 0.10), 0.80, 0.0),
    "butter":      ((0.98, 0.92, 0.70), 0.45, 0.0),
    "curd":        ((0.95, 0.94, 0.88), 0.50, 0.0),
    "stone_grey":  ((0.36, 0.34, 0.32), 0.85, 0.0),
    "peacock_blue": ((0.02, 0.05, 0.30), 0.30, 0.0),
    "peacock_teal": ((0.02, 0.38, 0.40), 0.30, 0.0),
    "peacock_bronze": ((0.45, 0.30, 0.06), 0.35, 0.0),
    "peacock_green": ((0.12, 0.32, 0.06), 0.40, 0.0),
    "peacock_gold": ((0.55, 0.48, 0.10), 0.40, 0.0),
    "quill":       ((0.75, 0.68, 0.52), 0.55, 0.0),
})


def ttube(name, pts, radii, material, segs=12, cap0=True, cap1=True):
    """Tapered tube along a polyline with per-point radius."""
    bm = bmesh.new()
    rings = []
    prev_u = None
    for k, p in enumerate(pts):
        p = Vector(p)
        t = (Vector(pts[min(k + 1, len(pts) - 1)]) - Vector(pts[max(k - 1, 0)])).normalized()
        if prev_u is None:
            ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
            u = t.cross(ref).normalized()
        else:
            u = (prev_u - t * prev_u.dot(t)).normalized()
        prev_u = u
        w = t.cross(u).normalized()
        r = radii[k]
        rings.append([bm.verts.new(p + r * (math.cos(2 * math.pi * i / segs) * u + math.sin(2 * math.pi * i / segs) * w))
                      for i in range(segs)])
    for k in range(len(rings) - 1):
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]))
    if cap0:
        bm.faces.new(list(reversed(rings[0])))
    if cap1:
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = ipk.obj_from_bm(name, bm, V.mat(material))
    ipk.smooth(o, 60)
    return o


def bezier(p0, p1, p2, p3, n):
    P = [Vector(p) for p in (p0, p1, p2, p3)]
    out = []
    for i in range(n):
        t = i / (n - 1)
        out.append(tuple((1 - t) ** 3 * P[0] + 3 * (1 - t) ** 2 * t * P[1] + 3 * (1 - t) * t * t * P[2] + t ** 3 * P[3]))
    return out


# ------------------------------------------------------------------ jhari (spouted pitcher)
def jhari(v):
    """Jhari / gindi: footed round pitcher, tall neck with a domed bud lid, long S-curved spout from the belly
    and a loop handle at the back. Used to pour water for achamana and abhisheka."""
    m = v.get("metal", "brass")
    body = V.spline([(0, 0), (0.045, 0), (0.05, 0.006), (0.04, 0.014), (0.045, 0.022), (0.075, 0.05),
                     (0.088, 0.09), (0.082, 0.13), (0.06, 0.16), (0.035, 0.18), (0.028, 0.2), (0.03, 0.24),
                     (0.036, 0.255), (0.042, 0.262)], 4)
    V.vessel("body", body, wall=0.003, material=m, segs=40)
    for z, r in ((0.09, 0.0885), (0.163, 0.0575), (0.205, 0.0287)):
        ipk.torus(f"band{z}", r, 0.0022, (0, 0, z), m, segs=40, rsegs=5)
    # lid: domed cap with lotus bud knob, sitting in the mouth
    V.solid("lid", V.spline([(0, 0.253), (0.04, 0.253), (0.041, 0.258), (0.03, 0.272), (0.012, 0.28),
                             (0.008, 0.29), (0.012, 0.298), (0.006, 0.31), (0, 0.314)], 3), m, segs=28)
    # spout from the front belly (-Y), S-curve up to above the rim level
    pts = bezier((0, -0.07, 0.085), (0, -0.13, 0.1), (0, -0.13, 0.2), (0, -0.19, 0.25), 14)
    radii = [0.016 - 0.011 * (i / 13) ** 0.8 for i in range(14)]
    ttube("spout", pts, radii, m, segs=12, cap0=False, cap1=False)
    ipk.torus("spout_lip", 0.0052, 0.0014, pts[-1], m, segs=12, rsegs=4, rot=(math.radians(-50), 0, 0))
    # back loop handle
    hp = bezier((0, 0.07, 0.13), (0, 0.15, 0.15), (0, 0.13, 0.25), (0, 0.035, 0.235), 14)
    h = ipk.tube("handle", hp, 0.005, m, segs=8)
    ipk.smooth(h, 70)
    return ipk.finish(v["name"])


# ------------------------------------------------------------------ baskets
def woven(ob, n_w=28, n_h=10, amp=0.003, zmin=0.0):
    """Basket-weave bumps: alternating in/out checkerboard on a lathe surface."""
    for vv in ob.data.vertices:
        r = math.hypot(vv.co.x, vv.co.y)
        if r < 1e-4 or vv.co.z < zmin:
            continue
        a = math.atan2(vv.co.y, vv.co.x)
        k = math.sin(a * n_w) * math.sin(vv.co.z * n_h * 2 * math.pi)
        s = (r + amp * (1 if k > 0 else -1) * min(abs(k) * 3, 1)) / r
        vv.co.x *= s
        vv.co.y *= s


def grain_basket(v):
    """Round woven cane basket heaped with grain (rice / wheat / lentils), bound rim."""
    R, H = v.get("R", 0.22), v.get("H", 0.16)
    outer = [(0, 0), (R * 0.55, 0), (R * 0.75, H * 0.12), (R * 0.9, H * 0.45), (R * 0.97, H * 0.8), (R, H)]
    prof = V.spline(outer, 8)
    b = V.vessel("basket", prof, wall=0.006, material="cane", segs=96, lip=False)
    woven(b, n_w=24, n_h=1 / 0.022, amp=0.0025, zmin=0.004)
    ipk.torus("rim", R + 0.002, 0.009, (0, 0, H), "cane_dk", segs=48, rsegs=8)
    # binding wraps on the rim
    pts = []
    N = 400
    for i in range(N + 1):
        a = 2 * math.pi * i / N
        ph = a * 60
        rr = R + 0.002 + 0.0105 * math.cos(ph)
        pts.append((rr * math.cos(a), rr * math.sin(a), H + 0.0105 * math.sin(ph)))
    ipk.tube("wrap", pts, 0.0018, "cane_dk", segs=4)
    return ipk.finish(v["name"])


def heap_profile(R, H, dome):
    return V.spline([(0, H + dome), (R * 0.5, H + dome * 0.78), (R * 0.85, H + dome * 0.25), (R * 0.97, H - 0.012)], 5)


def grain_basket2(v):
    """Wrapper: woven basket plus a properly closed grain heap."""
    R, H, dome = v.get("R", 0.22), v.get("H", 0.16), v.get("dome", 0.06)
    v = dict(v)
    fill = v.pop("fill", None)
    grain_basket(dict(v, name="_tmp"))
    ob = [o for o in ipk.bpy.context.scene.objects if o.type == "MESH"][0]
    if fill:
        hp = heap_profile(R, H, dome)
        prof = [(0, H - 0.03)] + list(reversed(hp))[:-1] + [hp[0]]
        prof = [(0, H - 0.03), (R * 0.96, H - 0.03)] + list(reversed(hp))
        V.solid("heap", prof, fill, segs=48, angle=70)
        rnd = random.Random(5)
        for k in range(36):
            a = rnd.uniform(0, 6.28)
            d = rnd.uniform(0, R * 0.75)
            zz = H + dome * (1 - (d / (R * 0.97)) ** 2) * 0.97
            g = ipk.sphere(f"g{k}", 0.0045, (d * math.cos(a), d * math.sin(a), zz), fill, segs=6, rings=4,
                           scale=(1.0, 0.55, 0.5))
            g.rotation_euler = (0, 0, rnd.uniform(0, 3))
    ob.name = "basket_joined"
    return ipk.finish(v["name"])


def winnow(v):
    """Soop / supa winnowing tray: flat woven cane scoop, open front lip, raised back and tapering sides,
    bamboo-strip rim binding."""
    W, D = 0.5, 0.45
    # floor: rows of woven strips (alternating heights) over a thin base sheet, tilted up toward the back
    bm = bmesh.new()
    NX, NY = 40, 36
    grid = []
    for j in range(NY + 1):
        y = -D / 2 + D * j / NY
        t = j / NY
        sa = min(t, 0.9999) ** (1 / 0.6)               # follow the curved back wall exactly
        ca = math.sqrt(max(0.0, 1 - sa * sa))
        half = max(W / 2 * ca * (1 - 0.18 * sa * sa), 0.004)
        row = []
        for i in range(NX + 1):
            x = -half + 2 * half * i / NX
            z = 0.008 + 0.03 * t ** 2 + 0.0018 * math.sin(i * math.pi / 2 + (j % 2) * math.pi) * math.sin(j * 1.3)
            z += 0.012 * (abs(x) / half) ** 4           # curl up at the sides
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for j in range(NY):
        for i in range(NX):
            bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
    ret = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
    newv = [e for e in ret["geom"] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=Vector((0, 0, -0.004)), verts=newv)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    fl = ipk.obj_from_bm("floor", bm, V.mat("cane"))
    ipk.smooth(fl, 50)
    # raised back wall and side walls (one curved band), plus rim binding
    pts = []
    for k in range(25):
        t = k / 24
        a = math.pi * t                                   # from left front, round the back, to right front
        x = -W / 2 * math.cos(a) * (1 - 0.18 * math.sin(a) ** 2)
        y = -D / 2 + (D) * math.sin(a) ** 0.6
        pts.append((x, y, 0.0))
    wall_h = lambda t: 0.02 + 0.09 * math.sin(math.pi * t) ** 1.5
    bm = bmesh.new()
    lo, hi = [], []
    for k, (x, y, _) in enumerate(pts):
        t = k / 24
        zb = 0.008 + 0.03 * ((y + D / 2) / D) ** 2
        lo.append(bm.verts.new((x, y, zb)))
        hi.append(bm.verts.new((x, y, zb + wall_h(t))))
    for k in range(24):
        bm.faces.new((lo[k], lo[k + 1], hi[k + 1], hi[k]))
    ret = bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.005)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    wl = ipk.obj_from_bm("wall", bm, V.mat("cane"))
    rim = []
    for k, (x, y, _) in enumerate(pts):
        t = k / 24
        zb = 0.008 + 0.03 * ((y + D / 2) / D) ** 2
        rim.append((x, y, zb + wall_h(t)))
    ipk.tube("rimtop", rim, 0.007, "cane_dk", segs=8)
    ipk.tube("rimfront", [(-W / 2, -D / 2, 0.012), (0, -D / 2 - 0.004, 0.006), (W / 2, -D / 2, 0.012)], 0.005,
             "cane_dk", segs=8)
    if v.get("fill"):
        rnd = random.Random(2)
        heap = ipk.sphere("heap", 1.0, (0.0, 0.05, 0.025), v["fill"], segs=24, rings=10, scale=(0.13, 0.1, 0.03))
        ipk.smooth(heap, 70)
        for k in range(30):
            a = rnd.uniform(0, 6.28)
            d = rnd.uniform(0.0, 0.16)
            ipk.sphere(f"g{k}", 0.004, (d * math.cos(a), 0.0 + d * math.sin(a) * 0.9, 0.02 + 0.0 * k), v["fill"],
                       segs=6, rings=4, scale=(1, 0.55, 0.5))
    return ipk.finish(v["name"])


# ------------------------------------------------------------------ mortars
def ulukhal(v):
    """Ulukhal: big wooden mortar (waisted drum, deep cup) with a long musal pestle with iron end rings leaning
    in it. The mortar Yashoda tied Krishna to in Vrindavan."""
    m = v.get("wood", "sal_wood")
    prof = V.spline([(0, 0), (0.2, 0), (0.205, 0.04), (0.17, 0.1), (0.14, 0.2), (0.15, 0.3), (0.19, 0.4),
                     (0.2, 0.46)], 4)
    o = V.vessel("drum", prof, wall=0.06, material=m, segs=40, inner_floor=0.26)
    V.handmade(o, 0.012, 9)
    for z, r in ((0.035, 0.204), (0.44, 0.199)):
        ipk.torus(f"band{z}", r, 0.008, (0, 0, z), "iron", segs=40, rsegs=6)
    if v.get("rope"):
        # rope tied round the waist with a trailing end (Damodara lila)
        ipk.torus("ropering", 0.143, 0.009, (0, 0, 0.2), "rope", segs=40, rsegs=6)
        ipk.tube("ropeend", bezier((0.0, -0.15, 0.2), (0.0, -0.3, 0.2), (0.05, -0.45, 0.01), (0.25, -0.6, 0.01), 14),
                 0.009, "rope", segs=6)
    if v.get("pestle", True):
        L = 1.45
        a = math.radians(14)
        base = Vector((0.0, 0.0, 0.27))
        d = Vector((0.0, math.sin(a), math.cos(a)))
        top = base + d * L
        ipk.tube("musal", [tuple(base), tuple(base + d * L * 0.5), tuple(top)], 0.032, m, segs=14)
        for k, t in enumerate((0.02, 0.98)):
            p = base + d * L * t
            ipk.torus(f"ring{k}", 0.033, 0.006, tuple(p), "iron", segs=20, rsegs=5,
                      rot=(-a, 0, 0))
    return ipk.finish(v["name"])


def khal_batta(v):
    """Stone khal-batta: squat round stone mortar with a thick rim and a rounded stone pestle; spices inside."""
    prof = V.spline([(0, 0), (0.08, 0), (0.095, 0.02), (0.1, 0.06), (0.095, 0.09), (0.088, 0.1)], 3)
    o = V.vessel("mortar", prof, wall=0.025, material="stone_grey", segs=36, inner_floor=0.04)
    V.handmade(o, 0.01, 4)
    V.solid("spice", [(0, 0.04), (0.05, 0.04), (0.04, 0.05), (0, 0.054)], v.get("spice", "turmeric"), segs=20)
    pts = [(0.0, -0.01, 0.05), (0.0, 0.03, 0.1), (0.0, 0.07, 0.16)]
    ttube("pestle", bezier((0.0, -0.01, 0.055), (0.0, 0.02, 0.1), (0.0, 0.05, 0.14), (0.0, 0.07, 0.17), 8),
          [0.02, 0.019, 0.017, 0.016, 0.0155, 0.015, 0.0145, 0.014], "stone_grey", segs=14)
    del pts
    ipk.sphere("pestle_end", 0.0205, (0.0, -0.01, 0.055), "stone_grey", segs=14, rings=8)
    ipk.sphere("pestle_top", 0.0142, (0.0, 0.07, 0.17), "stone_grey", segs=14, rings=8)
    return ipk.finish(v["name"])


# ------------------------------------------------------------------ butter churn
def churn(v):
    """Vrindavan butter churn: wide terracotta dahi pot with curd, a mathani churning staff (star head inside the
    pot), churning rope wound round the staff with two hanging ends, staff top held by a rope loop to a post."""
    s = 1.15
    prof = pot_profile("handi", s=s, grooves=(0.06, 0.1, 0.14))
    pot = V.vessel("pot", prof, wall=0.006, material="terracotta", segs=48)
    V.handmade(pot, 0.006, 6)
    top = 0.228 * s
    V.solid("curd", [(0, top - 0.05), (0.13 * s, top - 0.05), (0.128 * s, top - 0.04), (0.07, top - 0.035),
                     (0, top - 0.033)], "curd", segs=32)
    # staff
    m = "wood_pale"
    H = 1.05
    ipk.cyl("staff", 0.016, H - 0.04, (0, 0, 0.04), m, segs=12)
    ipk.sphere("staffknob", 0.024, (0, 0, H), m, segs=12, rings=8, scale=(1, 1, 1.3))
    # star head (4 fins) near the pot floor
    for k in range(4):
        f = ipk.box(f"fin{k}", (0.11, 0.012, 0.07), (0, 0, 0.05), m, bevel=0.003)
        f.rotation_euler = (0, 0, k * math.pi / 4)
    ipk.cyl("hub", 0.03, 0.08, (0, 0, 0.045), m, segs=12)
    # churning rope wound round the staff above the pot, two ends hanging to the front
    z0 = top + 0.12
    pts = []
    for i in range(3 * 16 + 1):
        a = 2 * math.pi * i / 16
        pts.append((0.022 * math.cos(a), 0.022 * math.sin(a), z0 + 0.012 * i / 16))
    ipk.tube("wind", pts, 0.0045, "rope", segs=6)
    for sx in (-1, 1):
        ipk.tube(f"rend{sx}", bezier((sx * 0.022, -0.004, z0 + 0.02), (sx * 0.07, -0.05, z0 + 0.02),
                                     (sx * 0.08, -0.17, z0 - 0.02), (sx * 0.075, -0.2, z0 - 0.2), 12),
                 0.0045, "rope", segs=6)
        ipk.sphere(f"knot{sx}", 0.009, (sx * 0.075, -0.2, z0 - 0.205), "rope", segs=8, rings=5)
    # wooden post behind with a rope loop holding the staff upright
    py = 0.3
    ipk.box("post", (0.1, 0.1, 1.25), (0, py, 0), "teak", bevel=0.006)
    ipk.box("postcap", (0.13, 0.13, 0.04), (0, py, 1.25), "teak", bevel=0.006)
    zl = 0.85
    loop = []
    for i in range(25):
        a = 2 * math.pi * i / 24
        loop.append((0.04 * math.cos(a), py * 0.5 + (py * 0.5 + 0.02) * math.sin(a) * -1 * -1, zl))
    loop = [(0.065 * math.cos(2 * math.pi * i / 24), (py / 2) + (py / 2 + 0.035) * math.sin(2 * math.pi * i / 24), zl)
            for i in range(25)]
    ipk.tube("holder", loop, 0.006, "rope", segs=6)
    return ipk.finish(v["name"])


def chheenka(v):
    """Chheenka: rope sling hanging from a ceiling hook, cradling a lidded butter pot out of reach."""
    s = 0.8
    prof = pot_profile("handi", s=s, grooves=(0.08, 0.12))
    pot = V.vessel("pot", prof, wall=0.006, material=v.get("pot", "terracotta"), segs=40)
    V.handmade(pot, 0.006, 8)
    rimz = 0.228 * s
    # cloth-tied lid with a butter lump peeking out
    V.solid("lid", [(0, rimz - 0.002), (0.105 * s, rimz - 0.002), (0.11 * s, rimz + 0.006), (0.07 * s, rimz + 0.018),
                    (0, rimz + 0.022)], "cotton", segs=32)
    if v.get("butter", True):
        b = ipk.sphere("butter", 0.035, (0.02, -0.02, rimz + 0.025), "butter", segs=14, rings=8, scale=(1, 0.9, 0.6))
        ipk.smooth(b, 80)
    # sling: ring under the pot, 4 ropes up to a knot and a hook
    R = 0.13 * s * 1.0
    ipk.torus("base_ring", 0.07, 0.006, (0, 0, 0.012), "rope", segs=24, rsegs=6)
    ipk.torus("mid_ring", 0.152 * s, 0.006, (0, 0, 0.1 * s), "rope", segs=36, rsegs=6)
    knot = Vector((0, 0, 0.75))
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        c, sn = math.cos(a), math.sin(a)
        pts = [(0.07 * c, 0.07 * sn, 0.012), (0.12 * c, 0.12 * sn, 0.04), (0.152 * s * c, 0.152 * s * sn, 0.1 * s),
               (0.15 * s * c, 0.15 * s * sn, 0.16 * s), (0.11 * c, 0.11 * sn, rimz + 0.04), tuple(knot)]
        ipk.tube(f"rope{k}", pts, 0.005, "rope", segs=6)
    ipk.sphere("knot", 0.018, tuple(knot), "rope", segs=10, rings=6)
    ipk.tube("hang", [tuple(knot), tuple(knot + Vector((0, 0, 0.2)))], 0.006, "rope", segs=6)
    ipk.torus("hook", 0.025, 0.005, tuple(knot + Vector((0, 0, 0.225))), "iron", segs=16, rsegs=5,
              rot=(math.pi / 2, 0, 0))
    return ipk.finish(v["name"])


# ------------------------------------------------------------------ bansuri
def bansuri(v):
    """Bamboo transverse flute: 6 finger holes and an embouchure hole, node rings, silk thread bindings;
    optional silk tassel (Krishna's flute)."""
    L, r = v.get("L", 0.5), 0.0125
    ax = Matrix.Rotation(math.pi / 2, 4, "Y")
    # tube with a slight node bulge every ~third
    prof = [(0, 0)]
    for i in range(0, 41):
        z = L * i / 40
        bulge = 0.0012 * max(0.0, 1 - abs((z / L) % 0.33 - 0.165) / 0.02) if 0.05 < z < L - 0.05 else 0
        prof.append((r + bulge - 0.0006 * z / L, z))
    prof.append((0, L))
    body = V.solid("tube", prof, "bamboo", segs=20, angle=40)
    holes = [0.06] + [L * t for t in (0.52, 0.58, 0.64, 0.72, 0.78, 0.84)]
    parts = [body]
    for k, z in enumerate(holes):
        hr = 0.0052 if k == 0 else 0.0042
        hole = ipk.cyl(f"hole{k}", hr, 0.003, (0, -r + 0.0012, z), "teak_dark", segs=12, rot=(math.pi / 2, 0, 0))
        parts.append(hole)
    for k, z in enumerate((0.015, 0.11, L - 0.06, L - 0.015)):
        parts.append(ipk.torus(f"bind{k}", r + 0.0006, 0.0011, (0, 0, z), v.get("thread", "silk_red"),
                               segs=24, rsegs=4))
        parts.append(ipk.torus(f"bindb{k}", r + 0.0006, 0.0011, (0, 0, z + 0.004), "gold", segs=24, rsegs=4))
    ipk.bpy.context.view_layer.update()
    for o in parts:
        o.matrix_world = Matrix.Translation((-L / 2, 0, r)) @ ax @ o.matrix_world
    if v.get("tassel"):
        # silk cord tied at the binding near the blowing end, dropping to the ground with a tassel lying in front
        th = v.get("thread", "silk_red")
        x0 = -L / 2 + 0.11
        ipk.tube("tcord", bezier((x0, -r * 0.9, r), (x0, -r - 0.012, r * 0.9), (x0 + 0.01, -0.03, 0.003),
                                 (x0 + 0.02, -0.06, 0.004), 10), 0.0012, th, segs=5)
        ipk.sphere("tbead", 0.0055, (x0 + 0.02, -0.062, 0.0055), "gold", segs=10, rings=6)
        t = V.solid("tassel", [(0, 0), (0.0045, 0.002), (0.007, 0.02), (0.01, 0.05), (0, 0.052)], th, segs=12)
        t.matrix_world = Matrix.Translation((x0 + 0.022, -0.064, 0.0102)) @ Matrix.Rotation(math.radians(-15), 4, "Z") @ \
            Matrix.Rotation(math.radians(90), 4, "X")
    return ipk.finish(v["name"])


# ------------------------------------------------------------------ peacock feather
def feather_parts(tag, L=0.9, M=None, eye=True, seed=0):
    """One peacock tail feather lying along +Y from the origin (quill end), rachis slightly curved; a
    fringed vane widening toward the tip and the ocellus (eye) as stacked thin ovals."""
    rnd = random.Random(seed)
    M = M or Matrix()
    parts = []
    N = 40
    spine = [Vector((0.02 * math.sin(math.pi * i / N) * 0.5, L * i / N, 0.01 * math.sin(math.pi * i / N)))
             for i in range(N + 1)]
    parts.append(ttube(tag + "_rachis", [tuple(p) for p in spine], [0.0028 * (1 - 0.7 * i / N) for i in range(N + 1)],
                       "quill", segs=6))
    # vane: barbs from the spine at an angle, as a fringed sheet; sparse near the quill, dense and wide at the eye
    bm = bmesh.new()
    for i in range(6, N + 1):
        t = i / N
        p = spine[i]
        w = 0.012 + 0.07 * math.sin(math.pi * min(1, (t - 0.12) / 0.88)) ** 0.8 if t < 0.97 else 0.02
        if t > 0.72:
            w = max(w, 0.06 * (1 - (t - 0.72) / 0.3) + 0.03)
        for side in (-1, 1):
            q = p + Vector((side * w, 0.03 + rnd.uniform(-0.006, 0.006), 0.0))
            mid = p.lerp(q, 0.5) + Vector((0, 0, -0.004))
            a = bm.verts.new(p + Vector((0, 0, 0.0005)))
            b = bm.verts.new(mid + Vector((0, 0.003, 0)))
            c = bm.verts.new(q)
            d = bm.verts.new(mid + Vector((0, -0.003, 0)))
            bm.faces.new((a, b, c, d))
    vane = ipk.obj_from_bm(tag + "_vane", bm, V.mat("peacock_green"))
    parts.append(vane)
    if eye:
        ec = spine[int(N * 0.86)]
        for k, (m, rx, ry, dz) in enumerate((("peacock_gold", 0.06, 0.075, 0.001), ("peacock_bronze", 0.045, 0.058, 0.002),
                                             ("peacock_teal", 0.032, 0.042, 0.003), ("peacock_blue", 0.019, 0.026, 0.004))):
            e = ipk.cyl(f"{tag}_eye{k}", 1.0, 0.0012, (ec.x, ec.y + 0.008 * k, ec.z + dz), m, segs=28)
            e.scale = (rx, ry, 1.0)
            parts.append(e)
    ipk.bpy.context.view_layer.update()
    for o in parts:
        o.matrix_world = M @ o.matrix_world
    return parts


def feather_single(v):
    parts = feather_parts("f", L=v.get("L", 0.9))
    ipk.bpy.context.view_layer.update()
    lo, hi = ipk.bounds(parts)
    for o in parts:
        o.location.z -= lo.z
        o.location.y -= (lo.y + hi.y) / 2
    return ipk.finish(v["name"])


def feather_bunch(v):
    """Morpankh bunch: several feathers fanned in a small brass vase (or tied with a red thread for Krishna's
    crown when crown=True)."""
    if v.get("vase", True):
        V.vessel("vase", V.spline([(0, 0), (0.035, 0), (0.05, 0.03), (0.055, 0.07), (0.035, 0.11), (0.028, 0.15),
                                   (0.034, 0.17)], 3), wall=0.003, material="brass", segs=32)
        z0 = 0.06
    else:
        z0 = 0.0
    n = v.get("n", 7)
    for k in range(n):
        a = math.radians(-36 + 72 * k / (n - 1))
        L = 0.85 + 0.12 * math.cos(a * 2)
        M = (Matrix.Translation((0, 0, z0)) @ Matrix.Rotation(a, 4, "Y") @ Matrix.Rotation(-math.pi / 2 + 0.0, 4, "X")
             @ Matrix.Rotation(math.pi, 4, "X"))
        # feather along +Y -> rotate so it points up (+Z), then fan around Y
        M = Matrix.Translation((0, 0.004 * k, z0)) @ Matrix.Rotation(a, 4, "Y") @ Matrix.Rotation(math.pi / 2, 4, "X")
        feather_parts(f"f{k}", L=L, M=M, seed=k)
    return ipk.finish(v["name"])


def crown_feather(v):
    """Single peacock feather tucked in a small gold crown band (mukut ornament) — Krishna's morpankh."""
    ipk.torus("band", 0.09, 0.008, (0, 0, 0.02), "gold", segs=40, rsegs=6)
    ipk.torus("band2", 0.09, 0.005, (0, 0, 0.05), "gold", segs=40, rsegs=6)
    for k in range(16):
        a = 2 * math.pi * k / 16
        ipk.cyl(f"post{k}", 0.003, 0.03, (0.09 * math.cos(a), 0.09 * math.sin(a), 0.02), "gold", segs=6)
        if k % 2 == 0:
            ipk.sphere(f"gem{k}", 0.006, (0.096 * math.cos(a), 0.096 * math.sin(a), 0.036),
                       "ruby" if k % 4 == 0 else "malachite", segs=8, rings=5)
    # front lotus plaque
    V.solid("plaque", [(0, 0), (0.025, 0.0), (0.018, 0.02), (0.008, 0.04), (0, 0.05)], "gold", segs=12,
            loc=(0, -0.093, 0.01))
    M = Matrix.Translation((0.0, -0.075, 0.03)) @ Matrix.Rotation(math.radians(-12), 4, "Y") @ \
        Matrix.Rotation(math.radians(80), 4, "X")
    feather_parts("f", L=0.38, M=M, seed=3)
    return ipk.finish(v["name"])


# ------------------------------------------------------------------ dining thali
def dining_thali(v):
    """Brass bhojan thali: wide rimmed plate with three katori bowls, a tumbler and (optionally) food:
    rice mound, dal, curd, a stack of rotis and a banana-leaf piece."""
    m = v.get("metal", "brass")
    R = 0.18
    plate = V.vessel("plate", [(0, 0), (R * 0.82, 0), (R * 0.9, 0.006), (R * 0.97, 0.016), (R, 0.02)], wall=0.0025,
                     material=m, segs=56)
    del plate
    ipk.torus("rim", R, 0.003, (0, 0, 0.0205), m, segs=56, rsegs=5)
    kat = [(0, 0), (0.028, 0), (0.033, 0.004), (0.038, 0.02), (0.04, 0.034)]
    fills = v.get("fills", (None, None, None))
    for k, a in enumerate((math.radians(60), math.radians(105), math.radians(150))):
        p = (0.12 * math.cos(a), 0.12 * math.sin(a), 0.0025)
        o = V.vessel(f"katori{k}", kat, wall=0.0018, material=m, segs=32)
        o.location = p
        if fills[k]:
            V.solid(f"fill{k}", [(0, 0.004), (0.035, 0.004), (0.036, 0.026), (0, 0.028)], fills[k], segs=24, loc=p)
    tum = [(0, 0), (0.03, 0), (0.033, 0.006), (0.036, 0.1), (0.038, 0.105)]
    V.vessel("tumbler", tum, wall=0.0018, material=m, segs=32).location = (R + 0.07, 0.08, 0)
    if v.get("food"):
        rice = V.solid("rice", V.spline([(0, 0.055), (0.03, 0.05), (0.055, 0.025), (0.065, 0.004)][::-1], 4)[::-1]
                       if False else [(0, 0.003), (0.05, 0.003), (0.042, 0.018), (0.022, 0.032), (0, 0.036)],
                       "rice", segs=24, angle=70, loc=(0.03, -0.07, 0))
        del rice
        for k in range(4):
            r = ipk.cyl(f"roti{k}", 0.06, 0.003, (-0.08, -0.04, 0.003 + k * 0.0032), "wheat", segs=24)
            r.rotation_euler = (0.03 * (k % 2), 0.02 * k, 0)
        ipk.PALETTE.setdefault("banana_leaf", ((0.08, 0.30, 0.05), 0.45, 0.0))
        leaf = ipk.box("leafbit", (0.1, 0.05, 0.002), (0.07, -0.1, 0.003), "banana_leaf", rot=(0, 0, 0.5))
        del leaf
        for k in range(3):
            ipk.sphere(f"laddu{k}", 0.016, (0.1 + 0.03 * (k % 2), -0.02 + 0.03 * (k // 2), 0.018), "turmeric",
                       segs=12, rings=8)
    for o in ipk.bpy.context.scene.objects:
        if o.type == "MESH" and o.name.startswith(("roti", "laddu", "rim")):
            ipk.smooth(o, 60)
    return ipk.finish(v["name"])


B = {}


def add(name, fn, var, notes):
    B[name] = (fn, dict(var, name=name), notes)


add("IPK_Ves_Jhari_Brass", jhari, {},
    "Jhari / gindi spouted water pitcher, brass, 0.31 m: footed round body, S-curved spout, bud lid, loop handle.")
add("IPK_Ves_Jhari_Copper", jhari, {"metal": "copper"}, "Copper jhari spouted pitcher (same form).")
add("IPK_Hh_GrainBasket_Rice", grain_basket2, {"fill": "rice"},
    "Round woven cane basket (0.45 m) heaped with rice; checker-weave relief, bound rim.")
add("IPK_Hh_GrainBasket_Wheat", grain_basket2, {"fill": "wheat", "R": 0.18, "H": 0.2, "dome": 0.05},
    "Taller woven basket heaped with wheat grain.")
add("IPK_Hh_GrainBasket_Lentil", grain_basket2, {"fill": "lentil", "R": 0.15, "H": 0.1, "dome": 0.035},
    "Small shallow woven basket of red lentils (masoor).")
add("IPK_Hh_GrainBasket_Empty", grain_basket2, {"R": 0.26, "H": 0.3},
    "Large empty woven cane basket (0.52 m dia, 0.31 m tall).")
add("IPK_Hh_Winnow_Soop", winnow, {},
    "Soop winnowing tray: woven cane scoop with a raised back wall, open front lip, bound rim (0.5 m).")
add("IPK_Hh_Winnow_Soop_Rice", winnow, {"fill": "rice"}, "Soop winnowing tray with a heap of rice.")
add("IPK_Hh_Ulukhal_Musal", ulukhal, {},
    "Ulukhal wooden mortar (0.46 m, iron bands) with a 1.45 m musal pestle leaning in it.")
add("IPK_Hh_Ulukhal_Damodara", ulukhal, {"rope": True, "pestle": False},
    "Ulukhal mortar with a rope tied round its waist and trailing (Yashoda binds Krishna, Damodara lila).")
add("IPK_Hh_KhalBatta_Stone", khal_batta, {},
    "Stone khal-batta mortar and pestle (0.2 m dia) with ground turmeric inside.")
add("IPK_Hh_ButterChurn", churn, {},
    "Vrindavan butter churn: terracotta dahi pot of curd, mathani staff with star head, churning rope, "
    "rope loop to a wooden post (1.29 m).")
add("IPK_Hh_Chheenka_ButterPot", chheenka, {},
    "Chheenka rope sling from a ceiling hook cradling a cloth-covered butter pot (makhan matki), ~1 m drop.")
add("IPK_Rit_Bansuri", bansuri, {},
    "Bamboo bansuri flute (0.5 m): embouchure + 6 finger holes, red silk and gold thread bindings.")
add("IPK_Rit_Bansuri_Tassel", bansuri, {"tassel": True, "L": 0.55, "thread": "silk_saffron"},
    "Krishna's bansuri: 0.55 m, saffron silk bindings and a hanging silk tassel with a gold bead.")
add("IPK_Rit_PeacockFeather", feather_single, {},
    "Single peacock tail feather (0.9 m): tapering quill, fringed green vane, gold/bronze/teal/blue eye.")
add("IPK_Rit_PeacockFeather_Vase", feather_bunch, {},
    "Fan of seven peacock feathers standing in a small brass vase (~1 m).")
add("IPK_Rit_Mukut_Morpankh", crown_feather, {},
    "Krishna's small gold head band with gems and a lotus plaque, a peacock feather tucked in at the front.")

add("IPK_Ves_Thali_Dining", dining_thali, {},
    "Brass bhojan thali (0.36 m) with three katori bowls and a tumbler, empty.")
add("IPK_Ves_Thali_Dining_Served", dining_thali, {"food": True, "fills": ("lentil", "curd", "ghee")},
    "Served brass thali: rice mound, rotis, laddus, dal, curd and ghee katoris, tumbler (feast scenes).")

if __name__ == "__main__":
    ipk.run_cli(B, HERE)
