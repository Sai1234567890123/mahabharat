"""Fortification and base modules: curtain wall with merlon parapet, corner tower, round bastion,
parapet run, adhishthana (moulded plinth) run and corner, stairway with balustrade.

Grid: everything snaps to the 3 m kit grid.
  Wall_Straight   6.0 m long (X), 1.2 m thick (y -0.6..0.6, outer face -Y), wall-walk at 5.0 m,
                  parapet with lotus-bud merlons (kanguras) on the outer edge, top ~6.6 m.
  Wall_CornerTower 2.4 x 2.4 m square pier, slightly taller; straight walls butt into its sides.
  Bastion_Round   round battered tower (burj), 7.2 m diameter at the foot, walk at 7.0 m.
  Parapet_Run     3.0 m parapet strip (0.5 m thick) for roof edges and terraces, back face at y=0.
  Plinth_Run      3.0 m adhishthana moulding run, 1.5 m high; back (building side) at y=0,
                  mouldings project toward -Y up to 1.0 m. Top is the floor level.
  Plinth_Corner   outer-corner pier for the plinth run (same profile on all four faces).
  Stair_Balustrade 3.0 m wide x 3.0 m deep, 10 risers of 0.15 m (top 1.5 m = plinth top), with
                  sloping balustrades (turned balusters, rail) and kalash newels. Climbs toward +Y.

    python3 gen_fort.py [out_dir] [--only NAME,...] [--no-render]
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


def sch(v):
    return A.SCHEMES[v.get("scheme", "sandstone")]


def stones(v):
    if v.get("scheme", "sandstone") == "marble":
        return ["marble"] * 6 + ["marble_vein"] * 2
    return ["sandstone"] * 5 + ["sandstone_md"] * 4 + ["sandstone_lt"]


# ---------------------------------------------------------------- masonry helpers
def ashlar_face(name, x0, x1, z0, z1, y_face, rng, mats, course_h=0.6, block=1.2, depth=0.25, axis="X", sign=-1):
    """Face of dressed blocks (staggered joints) from x0..x1, z0..z1, outer face at y_face, blocks
    `depth` deep going inward (sign=-1: face toward -Y). axis='Y' lays the face along Y (x_face)."""
    out = []
    nc = max(1, int(round((z1 - z0) / course_h)))
    ch = (z1 - z0) / nc
    for c in range(nc):
        cuts = [x0]
        p = x0 + (block * 0.5 if c % 2 else block)
        while p < x1 - 0.35:
            cuts.append(p)
            p += block
        cuts.append(x1)
        for k in range(len(cuts) - 1):
            u0, u1 = cuts[k] + 0.008, cuts[k + 1] - 0.008
            zc = z0 + c * ch + 0.008
            if axis == "X":
                sz = (u1 - u0, depth, ch - 0.016)
                loc = ((u0 + u1) / 2, y_face - sign * depth / 2, zc)
            else:
                sz = (depth, u1 - u0, ch - 0.016)
                loc = (y_face - sign * depth / 2, (u0 + u1) / 2, zc)
            out.append(ipk.box(f"{name}{c}_{k}", sz, loc, rng.choice(mats), bevel=0.02))
    return out


def merlon(name, x, y, z, w, h, t, m, rot_z=0.0):
    """Lotus-bud merlon (kangura): rectangular shank, swelling bud ending in a point."""
    pts = [(-w / 2, 0), (w / 2, 0), (w / 2, h * 0.42)]
    n = 8
    for i in range(1, n + 1):           # right flank: bulge out then curve to the tip
        t_ = i / n
        xx = w / 2 * (1 + 0.12 * math.sin(math.pi * t_)) * (1 - t_ ** 1.6)
        pts.append((xx, h * 0.42 + h * 0.58 * t_))
    pts[-1] = (0.0, h)
    left = [(-px, pz) for px, pz in reversed(pts[2:-1])]
    pts += left
    ob = ipk.extrude_profile(name, pts, t, m, loc=(x, y, z), rot=(0, 0, rot_z))
    return ob


def merlon_row(name, x0, x1, y, z, m, pitch=0.9, w=0.62, h=0.85, t=0.42, axis="X"):
    out = []
    n = max(1, int(round((x1 - x0) / pitch)))
    p = (x1 - x0) / n
    for i in range(n):
        u = x0 + (i + 0.5) * p
        if axis == "X":
            out.append(merlon(f"{name}{i}", u, y, z, w, h, t, m))
        else:
            out.append(merlon(f"{name}{i}", y, u, z, w, h, t, m, rot_z=math.pi / 2))
    return out


def parapet(name, x0, x1, y_out, z, st, tr, axis="X", sign=-1, thick=0.5, low=0.65, loopholes=True):
    """Low parapet wall with coping, merlons and loophole slots along one edge. y_out = outer face."""
    yc = y_out - sign * thick / 2
    L = x1 - x0
    if axis == "X":
        ipk.box(f"{name}w", (L, thick, low), ((x0 + x1) / 2, yc, z), st, bevel=0.015)
        ipk.box(f"{name}c", (L, thick + 0.08, 0.08), ((x0 + x1) / 2, yc, z + low), tr)
    else:
        ipk.box(f"{name}w", (thick, L, low), (yc, (x0 + x1) / 2, z), st, bevel=0.015)
        ipk.box(f"{name}c", (thick + 0.08, L, 0.08), (yc, (x0 + x1) / 2, z + low), tr)
    merlon_row(f"{name}m", x0, x1, yc, z + low + 0.08, st, axis=axis)
    if loopholes:  # dark slots on the outer face, under every second merlon gap
        n = max(1, int(round(L / 0.9)))
        p = L / n
        for i in range(n):
            u = x0 + (i + 0.5) * p
            if axis == "X":
                ipk.box(f"{name}lh{i}", (0.08, 0.02, 0.3), (u, y_out - sign * 0.005, z + 0.18), "lacquer_blk")
            else:
                ipk.box(f"{name}lh{i}", (0.02, 0.08, 0.3), (y_out - sign * 0.005, u, z + 0.18), "lacquer_blk")


# ---------------------------------------------------------------- wall
WALL_H, WALL_T, WALL_L = 5.0, 1.2, 6.0


def wall_straight(v):
    S = sch(v)
    st, tr, ac = S["stone"], S["trim"], S["accent"]
    rng = random.Random(v.get("seed", 11))
    mats = stones(v)
    L, T, H = v.get("L", WALL_L), WALL_T, WALL_H
    # core (hidden) + ashlar faces front and back
    ipk.box("core", (L, T - 0.5, H - 0.42), (0, 0, 0), "sandstone_md" if st == "sandstone" else st)
    # battered footing course
    A.moulding_run("footF", L, [(0.0, 0.0), (0.22, 0.0), (0.22, 0.35), (0.12, 0.45), (0.0, 0.5)], st,
                   loc=(0, -T / 2, 0))
    A.moulding_run("footB", L, [(0.0, 0.0), (0.12, 0.0), (0.12, 0.3), (0.0, 0.4)], st,
                   loc=(0, T / 2, 0), rot_z=math.pi)
    ashlar_face("af", -L / 2, L / 2, 0.0, H - 0.4, -T / 2, rng, mats)
    ashlar_face("ab", -L / 2, L / 2, 0.0, H - 0.4, T / 2, rng, mats, sign=1)
    # string course + walkway slab
    A.moulding_run("strF", L, [(0.0, H - 0.4), (0.08, H - 0.38), (0.14, H - 0.3), (0.14, H - 0.12), (0.06, H - 0.06),
                               (0.0, H)], tr, loc=(0, -T / 2, 0))
    ipk.box("walk", (L, T - 0.02, 0.4), (0, 0, H - 0.4), st)
    ipk.box("walkB", (L, 0.12, 0.08), (0, T / 2 - 0.04, H), tr)
    parapet("pp", -L / 2, L / 2, -T / 2 - 0.02, H, st, tr)
    # drain spouts (makara-less plain stone gargoyles) on the outer face
    for x in (-L / 4, L / 4):
        ipk.box(f"sp{x}", (0.18, 0.45, 0.16), (x, -T / 2 - 0.2, H - 0.62), tr, bevel=0.02)
    return ipk.finish(v["name"])


def corner_tower(v):
    S = sch(v)
    st, tr = S["stone"], S["trim"]
    rng = random.Random(v.get("seed", 12))
    mats = stones(v)
    a = 1.2  # half width
    H = WALL_H + 0.9
    ipk.box("core", (2 * a - 0.5, 2 * a - 0.5, H - 0.42), (0, 0, 0), st)
    A.plathe("foot", [(a + 0.22, 0.0), (a + 0.22, 0.35), (a + 0.12, 0.45), (a, 0.5)], 4, st)
    ashlar_face("f0", -a, a, 0.0, H - 0.4, -a, rng, mats)
    ashlar_face("f1", -a, a, 0.0, H - 0.4, a, rng, mats, sign=1)
    ashlar_face("f2", -a + 0.25, a - 0.25, 0.0, H - 0.4, -a, rng, mats, axis="Y")
    ashlar_face("f3", -a + 0.25, a - 0.25, 0.0, H - 0.4, a, rng, mats, axis="Y", sign=1)
    A.plathe("str", [(a, H - 0.4), (a + 0.08, H - 0.38), (a + 0.14, H - 0.3), (a + 0.14, H - 0.12), (a + 0.06, H - 0.06),
                     (a, H)], 4, tr)
    ipk.box("deck", (2 * a - 0.02, 2 * a - 0.02, 0.44), (0, 0, H - 0.42), st)
    o = a + 0.02
    parapet("p0", -o, o, -o, H, st, tr)
    parapet("p1", -o, o, o, H, st, tr, sign=1)
    parapet("p2", -o + 0.5, o - 0.5, -o, H, st, tr, axis="Y", loopholes=True)
    parapet("p3", -o + 0.5, o - 0.5, o, H, st, tr, axis="Y", sign=1, loopholes=True)
    # corner finials
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.kalash(f"k{sx}{sy}", sx * (o - 0.25), sy * (o - 0.25), H + 0.73, 0.5, tr)
    return ipk.finish(v["name"])


def bastion(v):
    S = sch(v)
    st, tr = S["stone"], S["trim"]
    R0, R1, H = 3.6, 3.25, 7.0
    segs = 48
    # battered drum with course lines: stack of slightly offset rings (each course 0.7 m)
    nc = 10
    for c in range(nc):
        z0, z1 = H * c / nc, H * (c + 1) / nc - 0.012
        r0 = R0 + (R1 - R0) * c / nc
        r1 = R0 + (R1 - R0) * (c + 1) / nc
        m = st if c % 3 else ("sandstone_md" if st == "sandstone" else "marble_vein")
        ob = A.rlathe(f"drum{c}", [(0, z0), (r0, z0), (r0 + 0.012, z0 + 0.02), (r1 + 0.012, z1 - 0.02), (r1, z1), (0, z1)],
                      m, segs=segs, angle=20)
        ipk.smooth(ob, 20)
    # plinth ring
    A.rlathe("plinth", [(0, 0), (R0 + 0.35, 0), (R0 + 0.35, 0.4), (R0 + 0.2, 0.55), (0, 0.55)], st, segs=segs, angle=20)
    # string course + corbelled machicolation ring
    A.rlathe("str", [(0, H - 0.6), (R1 + 0.05, H - 0.6), (R1 + 0.3, H - 0.3), (R1 + 0.32, H), (0, H)], tr, segs=segs,
             angle=20)
    # corbels under the ring
    for i in range(24):
        a = 2 * math.pi * i / 24
        cb = ipk.box(f"cb{i}", (0.3, 0.2, 0.45), (0, 0, 0), st, bevel=0.02)
        cb.location = ((R1 + 0.08) * math.cos(a), (R1 + 0.08) * math.sin(a), H - 1.05)
        cb.rotation_euler = (0, 0, a)
    # parapet ring + merlons
    Rp = R1 + 0.32
    A.ring_wall("pw", Rp - 0.5, Rp, H, H + 0.65, 0, 2 * math.pi, st, segs=segs)
    A.ring_wall("pc", Rp - 0.54, Rp + 0.04, H + 0.65, H + 0.73, 0, 2 * math.pi, tr, segs=segs)
    nm = 26
    for i in range(nm):
        a = 2 * math.pi * (i + 0.5) / nm
        merlon(f"m{i}", (Rp - 0.25) * math.cos(a), (Rp - 0.25) * math.sin(a), H + 0.73, 0.62, 0.85, 0.42, st,
               rot_z=a + math.pi / 2)
        ipk.box(f"lh{i}", (0.08, 0.03, 0.3), (Rp * math.cos(a), Rp * math.sin(a), H + 0.18), "lacquer_blk",
                rot=(0, 0, a + math.pi / 2))
    # floor deck and a small domed lookout chhatri post at the centre? keep a flagpole socket
    A.rlathe("deck", [(0, H - 0.01), (Rp - 0.45, H - 0.01), (Rp - 0.45, H + 0.05), (0, H + 0.05)], st, segs=segs)
    A.rlathe("socket", [(0, H), (0.3, H), (0.3, H + 0.4), (0.2, H + 0.5), (0, H + 0.5)], tr, segs=16)
    # arrow-slit windows up the drum (dark inset slots)
    for lvl, z in enumerate((2.2, 4.6)):
        for i in range(6):
            a = 2 * math.pi * (i + 0.5 * lvl) / 6 - math.pi / 2
            r = R0 + (R1 - R0) * (z / H) + 0.005
            ipk.box(f"sl{lvl}{i}", (0.12, 0.03, 0.8), (r * math.cos(a), r * math.sin(a), z), "lacquer_blk",
                    rot=(0, 0, a + math.pi / 2))
    return ipk.finish(v["name"])


def parapet_run(v):
    S = sch(v)
    st, tr = S["stone"], S["trim"]
    L = 3.0
    ipk.box("base", (L, 0.6, 0.12), (0, -0.3, 0), tr)
    parapet("pp", -L / 2, L / 2, -0.55, 0.12, st, tr, thick=0.5)
    return ipk.finish(v["name"])


# ---------------------------------------------------------------- plinth (adhishthana)
PL_H = 1.5
# (projection beyond the core face, z) from bottom to top; core face is 0.55 m in front of the back
PL_PROF = [(0.45, 0.0), (0.45, 0.16), (0.40, 0.18), (0.40, 0.34), (0.43, 0.36), (0.43, 0.42),  # upana, jagati
           (0.36, 0.46), (0.40, 0.52), (0.44, 0.58), (0.45, 0.64), (0.44, 0.70), (0.40, 0.76), (0.36, 0.80),  # kumuda
           (0.32, 0.82), (0.20, 0.84), (0.20, 1.10), (0.32, 1.12),  # kantha recess
           (0.36, 1.16), (0.36, 1.26), (0.42, 1.30), (0.42, 1.38), (0.30, 1.42), (0.30, 1.5)]  # pattika, prati
PL_CORE = 0.55


def plinth_run(v):
    S = sch(v)
    st, tr, ac = S["stone"], S["trim"], S["accent"]
    L = 3.0
    prof = [(PL_CORE + p, z) for p, z in PL_PROF]
    A.moulding_run("run", L, prof, st, loc=(0, 0, 0))
    yk = -(PL_CORE + 0.20)  # kantha face
    # kantha: small pilasters (kampa) every 0.5 m with recessed panels between, gilt/dark accents
    n = 6
    for i in range(n + 1):
        x = -L / 2 + i * L / n
        w = 0.1 if 0 < i < n else 0.05
        xx = x + (w / 2 if i == 0 else -w / 2 if i == n else 0)
        ipk.box(f"kp{i}", (w, 0.1, 0.26), (xx, yk - 0.05, 0.84), st)
        if i < n:
            ipk.box(f"kpn{i}", (L / n - 0.2, 0.012, 0.14), (x + L / n / 2, yk - 0.006, 0.9), ac)
            # small rosette on the panel
            d = ipk.lathe(f"kr{i}", [(0, 0), (0.05, 0), (0.05, 0.01), (0.03, 0.02), (0, 0.025)], tr, segs=12,
                          loc=(x + L / n / 2, yk - 0.012, 0.97), rot=(math.pi / 2, 0, 0))
            ipk.smooth(d, 50)
    # lotus-petal course on the jagati (upright petals in low relief)
    yj = -(PL_CORE + 0.40)
    m = 20
    for i in range(m):
        x = -L / 2 + (i + 0.5) * L / m
        s = ipk.sphere(f"lp{i}", 1.0, (x, yj, 0.26), st, segs=8, rings=5, scale=(0.065, 0.025, 0.07))
        ipk.smooth(s, 80)
    # bead course under the pattika
    yp = -(PL_CORE + 0.36)
    for i in range(30):
        x = -L / 2 + (i + 0.5) * L / 30
        s = ipk.sphere(f"bd{i}", 0.022, (x, yp - 0.005, 1.15), tr, segs=6, rings=4)
        ipk.smooth(s, 80)
    return ipk.finish(v["name"])


def plinth_corner(v):
    S = sch(v)
    st, tr = S["stone"], S["trim"]
    a = PL_CORE  # pier half-width at the core face
    A.plathe("pier", [(a + p, z) for p, z in PL_PROF], 4, st)
    # corner pilaster at the kantha and a corner lotus boss on the kumuda
    for sx in (-1, 1):
        for sy in (-1, 1):
            k = (a + 0.2)
            ipk.box(f"cp{sx}{sy}", (0.14, 0.14, 0.26), (sx * k, sy * k, 0.84), st)
    # lotus-petal course on the jagati and bead course under the pattika, on all four faces
    for side in range(4):
        rz = side * math.pi / 2
        c, s_ = math.cos(rz - math.pi / 2), math.sin(rz - math.pi / 2)
        tx, ty = -s_, c
        for i in range(8):
            u = -a - 0.3 + (i + 0.5) * (2 * a + 0.6) / 8
            ap = a + 0.40
            p = ipk.sphere(f"lp{side}_{i}", 1.0, (ap * c + u * tx, ap * s_ + u * ty, 0.26), st, segs=8, rings=5,
                           scale=(0.065, 0.025, 0.07))
            p.rotation_euler = (0, 0, rz)
            ipk.smooth(p, 80)
        for i in range(12):
            u = -a - 0.2 + (i + 0.5) * (2 * a + 0.4) / 12
            ap = a + 0.355
            b = ipk.sphere(f"bd{side}_{i}", 0.022, (ap * c + u * tx, ap * s_ + u * ty, 1.15), tr, segs=6, rings=4)
            ipk.smooth(b, 80)
    return ipk.finish(v["name"])


# ---------------------------------------------------------------- stairway with balustrade
def stair_balustrade(v):
    S = sch(v)
    st, tr = S["stone"], S["trim"]
    W, NR, RISE, RUN = 3.0, 10, 0.15, 0.30
    D = NR * RUN
    # flight: first riser at y = -D/2, climbing toward +Y
    for i in range(NR):
        h = RISE * (i + 1)
        y0 = -D / 2 + i * RUN
        ipk.box(f"s{i}", (W - 0.6, RUN + 0.01, h), (0, y0 + RUN / 2, 0), st, bevel=0.008)
        # nosing in trim
        ipk.box(f"n{i}", (W - 0.6, 0.03, 0.025), (0, y0 - 0.01, h - 0.025), tr)
    # balustrade cheeks (sloping walls) on both sides, 0.3 m thick
    for sx in (-1, 1):
        x = sx * (W / 2 - 0.15)
        pts = [(-D / 2 - 0.3, 0), (D / 2, 0), (D / 2, NR * RISE + 0.25), (-D / 2 + 0.3, 0.3), (-D / 2 - 0.3, 0.3)]
        A.ipk.extrude_profile(f"ch{sx}", pts, 0.3, st, loc=(x, 0, 0), rot=(0, 0, math.pi / 2))
        # moulded band on the cheek's outer face (gilt / light trim)
        # balusters along the slope
        nb = 9
        for b in range(nb):
            t = (b + 0.5) / nb
            y = -D / 2 + 0.3 + (D - 0.3) * t
            zb = 0.3 + (NR * RISE - 0.05) * t * (D - 0.3) / (D - 0.3)
            prof = [(0, 0), (0.07, 0), (0.07, 0.05), (0.045, 0.08), (0.06, 0.2), (0.075, 0.3), (0.05, 0.42),
                    (0.035, 0.5), (0.05, 0.55), (0.05, 0.6), (0, 0.6)]
            A.rlathe(f"bl{sx}{b}", prof, st, loc=(x, y, zb), segs=12)
        # sloped rail (beam) on top of balusters
        run_l, rise_l = D - 0.3, NR * RISE - 0.05
        L = math.hypot(run_l, rise_l) + 0.15
        rail = ipk.box(f"rl{sx}", (0.22, L, 0.12), (0, 0, 0), tr if v.get("scheme") == "marble" else "sandstone_lt",
                       bevel=0.02)
        rail.location = (x, -D / 2 + 0.3 + run_l / 2, 0.3 + 0.6 + rise_l / 2 - 0.03)
        rail.rotation_euler = (math.atan2(rise_l, run_l), 0, 0)
        # newel posts with kalash: bottom and top
        for (y, z) in ((-D / 2 - 0.15, 0.0), (D / 2 - 0.15, NR * RISE)):
            A.plathe(f"nw{sx}{y}", [(0.22, z), (0.22, z + 0.12), (0.18, z + 0.16), (0.17, z + 0.95), (0.21, z + 1.0),
                                    (0.21, z + 1.08), (0.17, z + 1.1)], 4, st, loc=(x, y, 0))
            A.kalash(f"nk{sx}{y}", x, y, z + 1.1, 0.42, tr)
    # top landing slab to plinth level
    return ipk.finish(v["name"])


B = {}
for scheme, tag in (("sandstone", "Sand"), ("marble", "Marble")):
    note_m = " Red-buff Kuru sandstone." if scheme == "sandstone" else " Hastinapur white marble, carved-gold trim."
    B[f"IPK_Arch_Wall_Straight_{tag}"] = (
        wall_straight, {"scheme": scheme, "name": f"IPK_Arch_Wall_Straight_{tag}"},
        "Curtain wall module 6.0 m long x 1.2 m thick, wall-walk at 5.0 m, ashlar faces with staggered joints, "
        "battered footing, string course, parapet with lotus-bud merlons and loophole slots on the outer (-Y) face. "
        "Tiles along X; butts into Wall_CornerTower." + note_m)
    B[f"IPK_Arch_Plinth_Run_{tag}"] = (
        plinth_run, {"scheme": scheme, "name": f"IPK_Arch_Plinth_Run_{tag}"},
        "Adhishthana moulded plinth run, 3.0 m long, 1.5 m high (top = floor level): upana, jagati with lotus-petal "
        "course, rounded kumuda, kantha recess with pilasters and inlaid panels, bead course, pattika. Back face at "
        "y=0, projects 1.0 m toward -Y. Tiles along X." + note_m)
    B[f"IPK_Arch_Plinth_Corner_{tag}"] = (
        plinth_corner, {"scheme": scheme, "name": f"IPK_Arch_Plinth_Corner_{tag}"},
        "Outer-corner pier for Plinth_Run (same profile on four faces, 2.0 m square). Place at the corner; runs butt "
        "into its sides." + note_m)
    B[f"IPK_Arch_Stair_Balustrade_{tag}"] = (
        stair_balustrade, {"scheme": scheme, "name": f"IPK_Arch_Stair_Balustrade_{tag}"},
        "Stairway 3.0 x 3.0 m, 10 risers x 0.15 m (top 1.5 m = Plinth_Run top), climbing toward +Y; sloping "
        "balustrades with turned balusters, rail, newel posts with kalash finials." + note_m)
B["IPK_Arch_Wall_CornerTower_Sand"] = (
    corner_tower, {"scheme": "sandstone", "name": "IPK_Arch_Wall_CornerTower_Sand"},
    "Square corner tower 2.4 x 2.4 m (walk 5.9 m) with merlons on four sides and kalash corner finials; Wall_Straight "
    "modules butt into its faces. Red-buff sandstone.")
B["IPK_Arch_Bastion_Round_Sand"] = (
    bastion, {"scheme": "sandstone", "name": "IPK_Arch_Bastion_Round_Sand"},
    "Round fort bastion (burj), 7.2 m at the foot, battered drum in courses, arrow slits, corbelled ring, merlon "
    "parapet ring, walk at 7.0 m. Red-buff sandstone.")
B["IPK_Arch_Parapet_Run_Sand"] = (
    parapet_run, {"scheme": "sandstone", "name": "IPK_Arch_Parapet_Run_Sand"},
    "Parapet strip 3.0 m with coping, lotus-bud merlons and loopholes, for roofs and terraces; back at y=0.")
B["IPK_Arch_Parapet_Run_Marble"] = (
    parapet_run, {"scheme": "marble", "name": "IPK_Arch_Parapet_Run_Marble"},
    "Parapet strip 3.0 m, white marble with gold coping, lotus-bud merlons; back at y=0.")

if __name__ == "__main__":
    ipk.run_cli(B, HERE)
