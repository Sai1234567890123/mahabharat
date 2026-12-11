"""Kiosks, shrines, balconies and stepwell modules.

  Chhatri_4_Sand      square domed kiosk on a 3.0 m moulded plinth, 4 pillars, eave (chhajja), ribbed dome
  Chhatri_6_Marble    hexagonal marble kiosk, 6 pillars, gold trim (fits inside a 3 m grid cell x 1.15)
  Shrine_Shikhara     small curvilinear-tower shrine: moulded plinth, sanctum with ratha offsets and a dark
                      doorway, curved tower of 9 storeys with corner amalakas, crown amalaka + kalash, 2-pillar porch
  Jharokha_Sand/Marble projecting palace window balcony: back face at y=0 (mount on a wall), projects to -Y;
                      corbel brackets, jali parapet, 4 slender columns, chhajja, curved bangla roof
  Kund_Corner/Straight stepwell (kund) terraces: 6 x 6 m modules, four terraces of 1.2 m with staggered
                      flights of 4 steps that zigzag down toward -Y (and -X for the corner)

    python3 gen_kiosks.py [out_dir] [--only NAME,...] [--no-render]
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import archlib as A  # noqa: E402
import ipk  # noqa: E402

ipk.PALETTE.setdefault("sandstone_md", ((0.56, 0.38, 0.25), 0.88, 0.0))
ipk.PALETTE.setdefault("sandstone_wet", ((0.33, 0.24, 0.17), 0.45, 0.0))


def sch(v):
    return A.SCHEMES[v.get("scheme", "sandstone")]


def small_pillar(name, x, y, z0, H, st, tr):
    """Compact kiosk pillar (~400 tris): square base, octagonal shaft with a ring, cushion capital,
    square abacus. Top exactly at z0 + H."""
    A.plathe(name + "b", [(0.17, z0), (0.17, z0 + 0.1), (0.15, z0 + 0.13), (0.15, z0 + 0.3), (0.12, z0 + 0.33)], 4, st,
             loc=(x, y, 0))
    A.plathe(name + "s", [(0.105, z0 + 0.33), (0.095, z0 + H - 0.42)], 8, st, loc=(x, y, 0))
    A.rlathe(name + "r", [(0, z0 + H * 0.5), (0.12, z0 + H * 0.5), (0.125, z0 + H * 0.5 + 0.04), (0.12, z0 + H * 0.5 + 0.08),
                          (0, z0 + H * 0.5 + 0.08)], tr, loc=(x, y, 0), segs=16)
    A.rlathe(name + "c", [(0, z0 + H - 0.42), (0.11, z0 + H - 0.42), (0.17, z0 + H - 0.32), (0.18, z0 + H - 0.24),
                          (0.13, z0 + H - 0.17), (0, z0 + H - 0.17)], st, loc=(x, y, 0), segs=16)
    A.plathe(name + "a", [(0.17, z0 + H - 0.17), (0.2, z0 + H - 0.1), (0.2, z0 + H)], 4, tr if tr == "gold" else st,
             loc=(x, y, 0))


# ---------------------------------------------------------------- chhatri
def chhatri(v):
    chhatri_parts(v)
    return ipk.finish(v["name"])


def chhatri_parts(v):
    S = sch(v)
    st, tr, ac = S["stone"], S["trim"], S["accent"]
    n = v.get("n", 4)
    ap = v.get("ap", 1.5)          # plinth apothem
    k = 1 / math.cos(math.pi / n)
    PH = 0.6
    # plinth
    f = [(1.00, 0.00), (1.00, 0.15), (0.96, 0.18), (0.96, 0.30), (0.99, 0.34), (0.99, 0.42), (0.95, 0.47),
         (0.95, 0.52), (0.98, 0.55), (0.98, 0.6)]
    A.plathe("plinth", [(ap * a, PH * b) for a, b in f], n, st)
    # pillars at polygon vertices of apothem pa
    pa = ap - 0.35
    H = 2.4
    zt = PH + H
    for i in range(n):
        th = math.pi / n + 2 * math.pi * i / n
        small_pillar(f"p{i}", pa * k * math.cos(th), pa * k * math.sin(th), PH, H, st, tr)
    # architrave/ceiling slab, dentils, eave
    A.plathe("arch", [(pa + 0.22, zt), (pa + 0.22, zt + 0.3), (pa + 0.27, zt + 0.32), (pa + 0.27, zt + 0.42)], n, st)
    if n == 4:
        A.dentils("dn", pa + 0.27, zt + 0.08, 0.12, 10, 0.04, tr)
    z = zt + 0.42
    A.plathe("eave", [(pa + 0.2, z - 0.05), (pa + 0.95, z - 0.5), (pa + 1.0, z - 0.5), (pa + 1.0, z - 0.42),
                      (pa + 0.3, z + 0.06), (pa - 0.1, z + 0.06)], n, st)
    # brackets under the eave at each pillar (sloping struts)
    for i in range(n):
        th = math.pi / n + 2 * math.pi * i / n
        r = pa * k + 0.25
        b = ipk.box(f"br{i}", (0.14, 0.65, 0.12), (0, 0, 0), st, bevel=0.01)
        b.location = (r * math.cos(th), r * math.sin(th), zt - 0.35)
        b.rotation_euler = (math.radians(-40), 0, th + math.pi / 2)
    z += 0.06
    # drum with a parapet band of tiny merlon-like lotus buds
    dr = pa - 0.05
    A.plathe("drum", [(dr, z), (dr, z + 0.35), (dr + 0.05, z + 0.37), (dr + 0.05, z + 0.45), (dr - 0.1, z + 0.45)], n, st)
    z += 0.45
    # dome: slightly bulbous, ribbed
    R = dr * 0.95
    prof = [(0, z), (R * 0.92, z), (R * 1.0, z + R * 0.25), (R * 0.97, z + R * 0.55), (R * 0.8, z + R * 0.85),
            (R * 0.5, z + R * 1.08), (R * 0.2, z + R * 1.18), (0, z + R * 1.2)]
    A.rlathe("dome", prof, st, segs=40, angle=50)
    A.petal_ring("dl", 16, R * 0.9, z - 0.02, 0.32, R * 0.36, 100, tr, thick=0.25)
    nr = 16
    for i in range(nr):
        a = 2 * math.pi * i / nr
        pts = [((rr + 0.02) * math.cos(a), (rr + 0.02) * math.sin(a), zz) for rr, zz in prof[1:-1]]
        rib = ipk.tube(f"rib{i}", pts, 0.025, st, segs=5)
        ipk.smooth(rib, 80)
    zc = z + R * 1.2
    A.petal_ring("cl", 12, 0.06, zc - 0.05, 0.28, 0.14, 120, tr, thick=0.3)
    A.amalaka("am", 0, 0, zc - 0.02, 0.2, st if tr != "gold" else tr, ribs=12)
    A.kalash("ks", 0, 0, zc + 0.06, 0.65, tr)



# ---------------------------------------------------------------- shikhara shrine
def shrine(v):
    S = sch(v)
    st, tr, ac = S["stone"], S["trim"], S["accent"]
    # plinth 4.6 m square, 0.9 m high
    A.moulded_plinth("pl", 4.6, 0.9, st)
    z = 0.9
    a = 1.6   # sanctum half-width
    WH = 2.6
    # wall: base mouldings, plain wall, cornice
    A.plathe("wall", [(a + 0.12, z), (a + 0.12, z + 0.2), (a + 0.04, z + 0.25), (a + 0.04, z + 0.4), (a, z + 0.45),
                      (a, z + WH - 0.35), (a + 0.08, z + WH - 0.3), (a + 0.2, z + WH - 0.12), (a + 0.2, z + WH),
                      (a - 0.05, z + WH)], 4, st)
    # central ratha offsets (bhadra) with a niche on the 3 closed faces, doorway on the front (-Y)
    for side in range(4):
        rz = side * math.pi / 2
        c, s = math.cos(rz - math.pi / 2), math.sin(rz - math.pi / 2)  # side 0 faces -Y
        bw = 1.1
        cx, cy = (a + 0.06) * c, (a + 0.06) * s
        sz = (bw, 0.12, WH - 0.8) if side % 2 == 0 else (0.12, bw, WH - 0.8)
        ipk.box(f"bh{side}", sz, (cx, cy, z + 0.45), st)
        if side == 0:
            continue
        nsz = (0.5, 0.04, 0.9) if side % 2 == 0 else (0.04, 0.5, 0.9)
        ipk.box(f"ni{side}", nsz, ((a + 0.12) * c, (a + 0.12) * s, z + 0.85), ac)
        # little pediment over the niche
        A.kalash(f"nk{side}", (a + 0.14) * c, (a + 0.14) * s, z + 1.8, 0.3, tr)
    # doorway: dark opening framed by trim
    ipk.box("door", (0.85, 0.05, 1.7), (0, -a - 0.13, z + 0.45), "lacquer_blk")
    for sx in (-1, 1):
        ipk.box(f"dj{sx}", (0.14, 0.12, 1.85), (sx * 0.5, -a - 0.14, z + 0.45), tr)
    ipk.box("dl", (1.3, 0.14, 0.18), (0, -a - 0.15, z + 2.3), tr)
    # steps to the door
    for i in range(3):
        ipk.box(f"st{i}", (1.4, 0.32, 0.9 - 0.3 * i), (0, -2.3 - 0.16 - 0.3 * i, 0), st, bevel=0.01)
    # curvilinear tower (rekha shikhara): 9 storeys, half-width follows a curve
    z += WH
    TH = 4.6
    ns = 9
    zs = z
    prev_h = a + 0.1
    for i in range(ns):
        t0, t1 = i / ns, (i + 1) / ns
        h0 = (a + 0.1) * (1 - 0.62 * t0 ** 1.5)
        h1 = (a + 0.1) * (1 - 0.62 * t1 ** 1.5)
        z0, z1 = zs + TH * t0, zs + TH * t1
        A.plathe(f"sk{i}", [(h0, z0), (h1 + 0.01, z1 - 0.1), (h1 + 0.06, z1 - 0.08), (h1 + 0.06, z1), (h1 - 0.02, z1)], 4,
                 st)
        # central projection band (latā) on each face, slightly darker, carrying a mesh of kudu arches
        bw = h0 * 0.5
        for side in range(4):
            rz = side * math.pi / 2
            c, s = math.cos(rz - math.pi / 2), math.sin(rz - math.pi / 2)
            sz = (bw, 0.1, z1 - z0 - 0.02) if side % 2 == 0 else (0.1, bw, z1 - z0 - 0.02)
            off = (h0 + h1) / 2 + 0.03
            ipk.box(f"lt{i}{side}", sz, (off * c, off * s, z0), ac if st == "sandstone" else st, bevel=0.01)
        # corner bhumi-amalakas every third storey
        if i % 3 == 2:
            for sx in (-1, 1):
                for sy in (-1, 1):
                    A.amalaka(f"ba{i}{sx}{sy}", sx * (h1 - 0.12), sy * (h1 - 0.12), z1 - 0.02, 0.2, st, ribs=10)
        prev_h = h1
    ztop = zs + TH
    A.plathe("neck", [(prev_h - 0.05, ztop), (prev_h * 0.6, ztop + 0.15), (prev_h * 0.55, ztop + 0.25)], 8, st)
    A.amalaka("am", 0, 0, ztop + 0.22, prev_h * 0.95, st, ribs=24)
    zt = ztop + 0.22 + prev_h * 0.95 * 0.4
    A.rlathe("cap", [(0, zt), (prev_h * 0.6, zt), (prev_h * 0.4, zt + 0.12), (0, zt + 0.15)], st, segs=24)
    A.kalash("crown", 0, 0, zt + 0.12, 0.9, tr)
    # front porch: two pillars and a flat roof with an eave, in front of the door
    py = -2.1
    for sx in (-1, 1):
        small_pillar(f"pp{sx}", sx * 0.95, py, 0.9, 2.6, st, tr)
    ipk.box("pb", (2.4, 1.0, 0.25), (0, py + 0.35, 3.5), st, bevel=0.01)
    pts = [(-1.4, 0.0), (1.4, 0.0), (1.4, 0.06), (1.2, 0.35), (-1.2, 0.35), (-1.4, 0.06)]
    ipk.extrude_profile("pr", pts, 1.2, st, loc=(0, py + 0.3, 3.75))
    A.kalash("pk", 0, py + 0.3, 4.08, 0.45, tr)
    return ipk.finish(v["name"])


# ---------------------------------------------------------------- jharokha balcony
def jharokha(v):
    S = sch(v)
    st, tr, ac = S["stone"], S["trim"], S["accent"]
    W, D = 2.4, 1.0          # width (X), projection (-Y)
    zf = 1.42                # floor top; the corbel finials hang down to z=0
    # back plate (mounting face against the wall) with a dark window opening
    ipk.box("bp", (W + 0.4, 0.12, 3.6), (0, -0.06, zf - 1.2), st)
    ipk.box("win", (1.1, 0.03, 1.7), (0, -0.125, zf + 0.15), "lacquer_blk")
    # corbel brackets: stepped stacks
    for x in (-W / 2 + 0.25, 0, W / 2 - 0.25):
        for j in range(4):
            dep = 0.25 + 0.22 * j
            ipk.box(f"cb{x}{j}", (0.28 - 0.02 * j, dep, 0.2), (x, -0.12 - dep / 2, zf - 1.15 + 0.2 * j), st, bevel=0.015)
        A.kalash(f"cbk{x}", x, -0.12 - 0.15, zf - 1.42, 0.3, tr)
    # floor slab with a moulded edge
    ipk.box("fl", (W, D, 0.2), (0, -0.12 - D / 2, zf - 0.35), st)
    A.plathe("fle", [(0.5, 0), (0.5, 0.06), (0.52, 0.1), (0.5, 0.15)], 4, tr, loc=(0, -0.12 - D / 2, zf - 0.15)).scale = (
        W / 1.0 + 0.04, (D + 0.04) / 1.0, 1)
    # lotus-petal band on the slab underside edge
    for i in range(14):
        s = ipk.sphere(f"lb{i}", 1.0, (-W / 2 + (i + 0.5) * W / 14, -0.12 - D - 0.005, zf - 0.27), st, segs=8, rings=5,
                       scale=(0.07, 0.03, 0.08))
        ipk.smooth(s, 80)
    # jali parapet panels (front and sides), 0.75 m high
    holes = lambda t: 0.62 * (0.72 + 0.28 * math.cos(4 * t))   # noqa: E731
    A.pattern_panel("jf", W - 0.2, 0.6, 0.15, holes, 0.06, st, n=16, loc=(0, -0.12 - D + 0.08, zf))
    for sx in (-1, 1):
        jp = A.pattern_panel(f"js{sx}", D - 0.25, 0.6, 0.15, holes, 0.06, st, n=16,
                             loc=(sx * (W / 2 - 0.08), -0.12 - D / 2 + 0.02, zf))
        jp.rotation_euler = (0, 0, math.pi / 2)
    ipk.box("rail", (W, 0.12, 0.09), (0, -0.12 - D + 0.08, zf + 0.6), tr)
    for sx in (-1, 1):
        ipk.box(f"rs{sx}", (0.12, D - 0.08, 0.09), (sx * (W / 2 - 0.08), -0.12 - D / 2 + 0.04, zf + 0.6), tr)
    # columns: 4 on the front edge
    for x in (-W / 2 + 0.1, -W / 6, W / 6, W / 2 - 0.1):
        A.plathe(f"cl{x}", [(0.06, zf + 0.69), (0.05, zf + 1.85)], 8, st, loc=(x, -0.12 - D + 0.08, 0))
        A.rlathe(f"cc{x}", [(0, zf + 1.85), (0.06, zf + 1.85), (0.1, zf + 1.92), (0.08, zf + 2.0), (0, zf + 2.0)], tr,
                 loc=(x, -0.12 - D + 0.08, 0), segs=12)
        A.rlathe(f"cbz{x}", [(0, zf), (0.08, zf), (0.08, zf + 0.69), (0, zf + 0.69)], st, loc=(x, -0.12 - D + 0.08, 0),
                 segs=8)
    # cusped arch fill between the middle columns (scalloped valance)
    for i, (x0, x1) in enumerate(((-W / 2 + 0.1, -W / 6), (-W / 6, W / 6), (W / 6, W / 2 - 0.1))):
        A.garland(f"arc{i}", x0 + 0.05, x1 - 0.05, zf + 2.0, 0.28, -0.12 - D + 0.08, 0.035, tr, n=14)
    # lintel, chhajja eave
    ipk.box("lin", (W + 0.1, D, 0.18), (0, -0.12 - D / 2, zf + 2.0), st)
    z = zf + 2.18
    eave = [(0.0, 0.0), (D + 0.35, -0.3), (D + 0.4, -0.3), (D + 0.4, -0.22), (0.05, 0.12), (0.0, 0.12)]
    e = ipk.extrude_profile("eave", eave, W + 0.7, st, loc=(0, -0.12, z), rot=(0, 0, -math.pi / 2))
    del e
    # curved bangla roof (drooping ends) as an arched slab over the balcony
    rb = A.arc_band("roof", W + 0.3, z + 0.28, 0.25, 0.22, D + 0.1, st, n=24, droop=0.12)
    rb.location = (0, -0.12 - D / 2, 0)
    rc = A.arc_band("roofc", W + 0.1, z + 0.42, 0.25, 0.08, 0.12, tr, n=24, droop=0.1)
    rc.location = (0, -0.12 - D / 2, 0)
    ipk.box("rfill", (W - 0.1, D, 0.2), (0, -0.12 - D / 2, z + 0.06), st)
    for x in (-W / 2 + 0.1, 0, W / 2 - 0.1):
        A.kalash(f"rk{x}", x, -0.12 - D / 2, z + 0.55 if x == 0 else z + 0.4, 0.4 if x == 0 else 0.28, tr)
    return ipk.finish(v["name"])


# ---------------------------------------------------------------- stepwell (kund)
LV, LD, NL = 1.2, 1.5, 4   # terrace rise, terrace depth, number of terraces


def _mat(rng, k):
    if k == 0:
        return "sandstone_wet"
    return rng.choice(["sandstone"] * 5 + ["sandstone_md"] * 4 + ["sandstone_lt"])


def flight(name, x, y0, z0, w, steps, rise, run, m, axis="Y"):
    """Small flight climbing toward +axis starting at y0 (or x0), sitting on z0."""
    for i in range(steps):
        h = rise * (i + 1)
        if axis == "Y":
            ipk.box(f"{name}{i}", (w, run, h), (x, y0 + run * (i + 0.5), z0), m, bevel=0.01)
        else:
            ipk.box(f"{name}{i}", (run, w, h), (y0 + run * (i + 0.5), x, z0), m, bevel=0.01)


def kund(v):
    rng = random.Random(v.get("seed", 21))
    corner = v.get("corner", False)
    W = 6.0
    for k in range(NL):
        c0, c1 = -W / 2 + LD * k, -W / 2 + LD * (k + 1)
        h = LV * (k + 1)
        m = _mat(rng, k)
        x_lo = c0 if corner else -W / 2
        # band facing -Y
        ipk.box(f"by{k}", (W / 2 - x_lo, LD, h), ((x_lo + W / 2) / 2, (c0 + c1) / 2, 0), m, bevel=0.02)
        # coping strip on the band edge
        ipk.box(f"cy{k}", (W / 2 - x_lo, 0.18, 0.06), ((x_lo + W / 2) / 2, c0 + 0.09, h), "sandstone_lt")
        if corner and W / 2 - c1 > 0.01:
            ipk.box(f"bx{k}", (LD, W / 2 - c1, h), ((c0 + c1) / 2, (c1 + W / 2) / 2, 0), m, bevel=0.02)
            ipk.box(f"cx{k}", (0.18, W / 2 - c0 - 0.18, 0.06), (c0 + 0.09, (c0 + 0.18 + W / 2) / 2, h), "sandstone_lt")
        # flights from this terrace (top h - LV ... ) up to h: sit on the terrace below (k-1), against face c0
        if k == 0:
            continue
        zb = LV * k
        steps, rise, run = 4, LV / 4, 0.3
        pitch = 2.0
        off = 0.0 if k % 2 else 1.0
        xs = []
        x = x_lo + 0.7 + off if corner else -W / 2 + 0.5 + off
        while x + 0.5 < W / 2 - 0.1:
            xs.append(x)
            x += pitch
        for j, xc in enumerate(xs):
            flight(f"fy{k}_{j}", xc, c0 - run * steps, zb, 1.0, steps, rise, run, _mat(rng, k))
        if corner:
            ys = []
            y = c1 + 0.2 + off
            while y + 0.5 < W / 2 - 0.1:
                ys.append(y)
                y += pitch
            for j, yc in enumerate(ys):
                flight(f"fx{k}_{j}", yc, c0 - run * steps, zb, 1.0, steps, rise, run, _mat(rng, k), axis="X")
    # top edge: kerb and small lamp niches
    top = LV * NL
    if corner:
        c = -W / 2 + LD * (NL - 1)
        ipk.box("kerbY", (W / 2 - c, 0.35, 0.3), ((c + W / 2) / 2, W / 2 - 0.175, top), "sandstone_lt", bevel=0.02)
        ipk.box("kerbX", (0.35, W / 2 - c - 0.35, 0.3), (W / 2 - 0.175, (c + W / 2 - 0.35) / 2, top), "sandstone_lt",
                bevel=0.02)
    else:
        ipk.box("kerbY", (W, 0.35, 0.3), (0, W / 2 - 0.175, top), "sandstone_lt", bevel=0.02)
    return ipk.finish(v["name"])


def kund_inner(v):
    """Inner (concave) corner of a sunken kund: terrace height follows max(x, y); flights climb toward +X and +Y."""
    rng = random.Random(v.get("seed", 23))
    W = 6.0
    for k in range(NL):
        c0, c1 = -W / 2 + LD * k, -W / 2 + LD * (k + 1)
        h = LV * (k + 1)
        m = _mat(rng, k)
        ipk.box(f"ba{k}", (LD, c1 + W / 2, h), ((c0 + c1) / 2, (c1 - W / 2) / 2, 0), m, bevel=0.02)
        if c0 > -W / 2 + 1e-6:
            ipk.box(f"bb{k}", (c0 + W / 2, LD, h), ((c0 - W / 2) / 2, (c0 + c1) / 2, 0), m, bevel=0.02)
        # coping along the top edges facing the tank
        ipk.box(f"ca{k}", (0.18, c1 + W / 2, 0.06), (c0 + 0.09, (c1 - W / 2) / 2, h), "sandstone_lt")
        if c0 > -W / 2 + 1e-6:
            ipk.box(f"cb{k}", (c0 + W / 2 - 0.01, 0.18, 0.06), ((c0 - W / 2) / 2 - 0.005, c0 + 0.09, h), "sandstone_lt")
        if k == 0:
            continue
        zb = LV * k
        steps, rise, run = 4, LV / 4, 0.3
        off = 0.0 if k % 2 else 1.0
        # face x = c0 (for y < c0): flights on terrace k-1 climbing toward +X
        y = -W / 2 + 0.3 + off
        j = 0
        while y + 1.0 < c0 - 0.1:
            flight(f"fa{k}_{j}", y + 0.5, c0 - run * steps, zb, 1.0, steps, rise, run, _mat(rng, k), axis="X")
            y += 2.0
            j += 1
        # face y = c0 (for x < c0): flights climbing toward +Y
        x = -W / 2 + 0.3 + (1.0 - off)
        j = 0
        while x + 1.0 < c0 - 0.1:
            flight(f"fb{k}_{j}", x + 0.5, c0 - run * steps, zb, 1.0, steps, rise, run, _mat(rng, k))
            x += 2.0
            j += 1
    top = LV * NL
    ipk.box("kerbX", (0.35, W, 0.3), (W / 2 - 0.175, 0, top), "sandstone_lt", bevel=0.02)
    ipk.box("kerbY", (W - 0.35, 0.35, 0.3), (-0.175, W / 2 - 0.175, top), "sandstone_lt", bevel=0.02)
    return ipk.finish(v["name"])


B = {
    "IPK_Arch_Chhatri_4_Sand": (chhatri, {"scheme": "sandstone", "n": 4, "ap": 1.5, "name": "IPK_Arch_Chhatri_4_Sand"},
                                "Square chhatri kiosk on a 3.0 m moulded plinth: 4 pillars (2.4 m), architrave with dentils, sloping eave on struts, drum, ribbed dome with a lotus-petal collar, amalaka and kalash. Red-buff sandstone."),
    "IPK_Arch_Chhatri_6_Marble": (chhatri, {"scheme": "marble", "n": 6, "ap": 1.7, "name": "IPK_Arch_Chhatri_6_Marble"},
                                  "Hexagonal chhatri kiosk, 6 pillars, white marble with carved-gold capitals, collar and kalash; ribbed dome. Plinth apothem 1.7 m."),
    "IPK_Arch_Shrine_Shikhara_Sand": (shrine, {"scheme": "sandstone", "name": "IPK_Arch_Shrine_Shikhara_Sand"},
                                      "Small curvilinear-tower (rekha) shrine: 4.6 m moulded plinth, sanctum with central offsets and niches, dark doorway with trim, 9-storey curved tower with central bands and corner amalakas, crown amalaka and kalash, 2-pillar front porch and steps. Door faces -Y."),
    "IPK_Arch_Shrine_Shikhara_Marble": (shrine, {"scheme": "marble", "name": "IPK_Arch_Shrine_Shikhara_Marble"},
                                        "Marble version of the shikhara shrine with gold door frame, niche finials and crown kalash."),
    "IPK_Arch_Jharokha_Sand": (jharokha, {"scheme": "sandstone", "name": "IPK_Arch_Jharokha_Sand"},
                               "Jharokha projecting window balcony, 2.4 m wide, projects 1.1 m: back plate at y=0 to mount on a wall; balcony floor at z=1.42 (base z=0 is the tip of the corbel finials), stepped corbels, jali parapet, 4 slender columns with cusped valance, eave and curved roof with kalash."),
    "IPK_Arch_Jharokha_Marble": (jharokha, {"scheme": "marble", "name": "IPK_Arch_Jharokha_Marble"},
                                 "Marble jharokha balcony with gold rail, capitals, valance and roof crest."),
    "IPK_Arch_Kund_Corner": (kund, {"corner": True, "name": "IPK_Arch_Kund_Corner"},
                             "Stepwell (kund) outer-corner module 6 x 6 m: four 1.2 m terraces (1.5 m deep) stepping down toward -X and -Y with staggered 4-step flights that zigzag, coping on every edge, water-stained lowest course, top kerb at 4.8 m."),
    "IPK_Arch_Kund_InnerCorner": (kund_inner, {"name": "IPK_Arch_Kund_InnerCorner"},
                                  "Stepwell (kund) inner corner 6 x 6 m, for the four corners of a sunken square tank: terraces step down toward -X and -Y into the corner with staggered flights on both faces; joins Kund_Straight runs on its -X side (as is) and -Y side (turned 90 degrees)."),
    "IPK_Arch_Kund_Straight": (kund, {"corner": False, "name": "IPK_Arch_Kund_Straight", "seed": 22},
                               "Stepwell (kund) straight module 6 x 6 m: four terraces stepping down toward -Y with staggered flights; tiles along X and meets Kund_Corner."),
}

if __name__ == "__main__":
    ipk.run_cli(B, HERE)
