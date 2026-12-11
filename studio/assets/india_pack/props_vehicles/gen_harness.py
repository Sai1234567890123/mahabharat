"""Horse harness for the rathas: stand-alone yokes (yuga) and a stable tack rack with bridle, plume, breastband
with bells, reins and a folded caparison. Our own period design; static meshes.

    python3 gen_harness.py [out_dir] [--only IPK_Veh_Yuga_Royal4] [--no-render]
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vlib  # noqa: E402
from vlib import ipk, bpy, bmesh, Vector, rod, lotus_bud, rosette, band  # noqa


def strap(name, pts, w, t, material="leather", normal=(0, -1, 0)):
    """Flat strap of width w, thickness t swept along a polyline; its broad face turns toward `normal`."""
    bm = bmesh.new()
    N = Vector(normal).normalized()
    rings = []
    for k, p in enumerate(pts):
        p = Vector(p)
        a = Vector(pts[max(k - 1, 0)])
        b = Vector(pts[min(k + 1, len(pts) - 1)])
        T = (b - a).normalized()
        S = T.cross(N)
        if S.length < 1e-4:
            S = T.cross(Vector((0, 0, 1)))
        S.normalize()
        F = S.cross(T).normalized()
        rings.append([bm.verts.new(p + S * sx * w / 2 + F * fz * t / 2)
                      for sx, fz in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for k in range(len(rings) - 1):
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]))
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return ipk.obj_from_bm(name, bm, material)


def bell(name, r, loc, material="brass"):
    """Small cast bell hanging from loc (top of its loop)."""
    L = Vector(loc)
    parts = [ipk.smooth(ipk.torus(name + "_loop", r * 0.35, r * 0.09, loc=tuple(L - Vector((0, 0, r * 0.35))),
                                  material=material, segs=10, rsegs=4, rot=(math.pi / 2, 0, 0)))]
    prof = [(0, 0), (r * 0.35, 0), (r * 0.55, -r * 0.25), (r * 0.70, -r * 0.80), (r * 0.95, -r * 1.35),
            (r * 1.0, -r * 1.45), (r * 0.85, -r * 1.42), (r * 0.6, -r * 0.9), (0, -r * 0.6)]
    parts.append(ipk.smooth(ipk.lathe(name, prof, material, segs=14, loc=tuple(L - Vector((0, 0, r * 0.65))))))
    parts.append(ipk.smooth(ipk.sphere(name + "_clap", r * 0.22, loc=tuple(L - Vector((0, 0, r * 1.95))),
                                       material="iron", segs=8, rings=4)))
    return parts


def catenary(a, b, sag, n=16):
    a, b = Vector(a), Vector(b)
    return [tuple(a + (b - a) * (i / n) - Vector((0, 0, sag * 4 * (i / n) * (1 - i / n)))) for i in range(n + 1)]


# ------------------------------------------------------------------ yoke (yuga)
def yuga(v):
    p = []
    W = v["W"]                # half length of the beam
    n = v["horses"]
    m = v["mat"]
    drop = 0.34               # saddle fork drop below the beam
    zb = drop + 0.05          # beam height when the yoke rests on its forks
    pts = [(x, 0, zb + 0.06 * (x / W) ** 2) for x in [W * (i / 12 - 1) for i in range(25)]]
    p.append(ipk.smooth(ipk.tube("beam", pts, v["beam_r"], m["beam"], segs=12)))
    for s in (-1, 1):
        if v.get("finials", True):
            p.append(lotus_bud(f"end{s}", v["beam_r"] * 0.95, (s * W, 0, zb + 0.06 + v["beam_r"] * 0.6), m["trim"]))
        else:
            p.append(ipk.smooth(ipk.sphere(f"end{s}", v["beam_r"] * 1.15, loc=(s * W, 0, zb + 0.06), material=m["beam"],
                                           segs=10, rings=6)))
    # decorative bands along the beam
    for x in [W * (k / 4 - 1) for k in range(9) if k not in (4,)]:
        zx = zb + 0.06 * (x / W) ** 2
        p.append(band(f"bb{x:.2f}", (x, 0, zx), (x + 1, 0, zx), v["beam_r"] * 1.12, m["trim"]))
    xs = [W * ((2 * i + 1) / n - 1) * 0.92 for i in range(n)]
    for i, xc in enumerate(xs):
        zc = zb + 0.06 * (xc / W) ** 2
        sad = [(xc - 0.17, 0, zc - drop), (xc - 0.155, 0, zc - drop * 0.55), (xc - 0.10, 0, zc - 0.03),
               (xc, 0, zc + 0.03), (xc + 0.10, 0, zc - 0.03), (xc + 0.155, 0, zc - drop * 0.55),
               (xc + 0.17, 0, zc - drop)]
        p.append(ipk.smooth(ipk.tube(f"sad{i}", sad, 0.028, m["saddle"], segs=8)))
        # leather pad under the saddle crown and a throat strap hanging between the fork tips
        p.append(strap(f"pad{i}", [(xc - 0.13, 0, zc - drop * 0.45), (xc - 0.07, 0, zc - 0.07), (xc, 0, zc - 0.045),
                                   (xc + 0.07, 0, zc - 0.07), (xc + 0.13, 0, zc - drop * 0.45)], 0.09, 0.02,
                       "leather", normal=(0, 0, 1)))
        for s in (-1, 1):
            p.append(ipk.smooth(ipk.sphere(f"sk{i}{s}", 0.036, loc=(xc + s * 0.17, 0, zc - drop + 0.035),
                                           material=m["saddle"], segs=10, rings=5)))
        tr = ipk.torus(f"terret{i}", 0.05, 0.011, loc=(xc, 0, zc + v["beam_r"] + 0.05), material=m["trim"], segs=16,
                       rsegs=5, rot=(math.pi / 2, 0, 0))
        p.append(ipk.smooth(tr))
        # lashing binding saddle to beam
        p.append(ipk.smooth(ipk.torus(f"lash{i}", v["beam_r"] * 1.25, 0.012, loc=(xc, 0, zc), material="rope", segs=14,
                                      rsegs=5, rot=(0, math.pi / 2, 0))))
        if v.get("bells"):
            for s in (-1, 1):
                p += bell(f"bell{i}{s}", 0.035, (xc + s * 0.09, -0.04, zc - 0.05), m["trim"])
    # pole socket at the centre: a ferrule toward +Y where the isha is lashed, rope binding
    p.append(rod("socket", (0, 0.02, zb - 0.02), (0, 0.34, zb - 0.08), v["beam_r"] * 1.05, m["beam"], segs=12))
    p.append(ipk.smooth(ipk.lathe("socketcap", [(0, 0), (v["beam_r"] * 1.25, 0), (v["beam_r"] * 1.25, 0.05), (0, 0.05)],
                                  m["trim"], segs=12, loc=(0, 0.34, zb - 0.08), rot=tuple(vlib.rot_to((0, 1, -0.18))))))
    for k in range(3):
        p.append(ipk.smooth(ipk.torus(f"plash{k}", v["beam_r"] * 1.35, 0.014, loc=(0, 0.0, zb - 0.01 + 0.0),
                                      material="rope", segs=16, rsegs=5,
                                      rot=(0, math.pi / 2 + (k - 1) * 0.5, 0))))
    if v.get("sun"):
        p += vlib.emblem_sun("sun", 0.11, (0, -v["beam_r"] - 0.012, zb + 0.02), (0, -1, 0), m["trim"])
    return vlib.join_static(v["name"], p)


# ------------------------------------------------------------------ tack rack
def tack_rack(v):
    p = []
    X = 0.95
    # frame: two posts on splayed feet, top rail, middle rail, pegs
    for s in (-1, 1):
        p.append(ipk.box(f"post{s}", (0.10, 0.10, 1.80), (s * X, 0, 0), "teak", bevel=0.008))
        p.append(ipk.box(f"foot{s}", (0.14, 0.70, 0.10), (s * X, 0, 0), "teak", bevel=0.01))
        for t in (-1, 1):
            p.append(rod(f"brace{s}{t}", (s * X, t * 0.30, 0.10), (s * X, t * 0.04, 0.55), 0.025, "teak", segs=6))
        p.append(ipk.smooth(ipk.lathe(f"cap{s}", [(0, 0), (0.07, 0), (0.08, 0.04), (0.05, 0.08), (0.06, 0.12),
                                                  (0.02, 0.18), (0, 0.20)], "brass", segs=12, loc=(s * X, 0, 1.80))))
    p.append(rod("toprail", (-X - 0.08, 0, 1.62), (X + 0.08, 0, 1.62), 0.040, "teak", segs=12))
    p.append(rod("midrail", (-X, 0, 0.98), (X, 0, 0.98), 0.035, "teak", segs=12))
    pegx = (-0.58, 0.58)
    for x in pegx:
        p.append(rod(f"peg{x}", (x, 0.0, 1.62), (x, -0.20, 1.66), 0.018, "teak", segs=8))
        p.append(ipk.smooth(ipk.sphere(f"pegk{x}", 0.026, loc=(x, -0.20, 1.66), material="brass", segs=10, rings=5)))

    # --- bridle on the left peg: crownpiece loop, browband with studs, cheekpieces, noseband, bit rings, reins
    bx, by, bz = pegx[0], -0.13, 1.66
    crown = [(bx - 0.10, by, bz - 0.05), (bx - 0.05, by, bz), (bx, by, bz + 0.018), (bx + 0.05, by, bz),
             (bx + 0.10, by, bz - 0.05)]
    p.append(strap("crown", crown, 0.035, 0.008, "leather", normal=(0, 0, 1)))
    for s in (-1, 1):
        cheek = [(bx + s * 0.10, by, bz - 0.05), (bx + s * 0.115, by - 0.01, bz - 0.25), (bx + s * 0.105, by - 0.02, bz - 0.50)]
        p.append(strap(f"cheek{s}", cheek, 0.03, 0.008, "leather", normal=(0, -1, 0)))
        p.append(ipk.smooth(ipk.torus(f"bit{s}", 0.040, 0.008, loc=(bx + s * 0.105, by - 0.02, bz - 0.54), material="brass",
                                      segs=16, rsegs=5, rot=(0, math.pi / 2, 0))))
        p.append(rosette(f"cheekro{s}", 0.03, (bx + s * 0.112, by - 0.02, bz - 0.17), (0, -1, 0), "gold", petals=8))
    p.append(rod("bitbar", (bx - 0.10, by - 0.02, bz - 0.54), (bx + 0.10, by - 0.02, bz - 0.54), 0.007, "iron", segs=6))
    brow = [(bx - 0.11, by - 0.012, bz - 0.13), (bx, by - 0.03, bz - 0.15), (bx + 0.11, by - 0.012, bz - 0.13)]
    p.append(strap("brow", brow, 0.032, 0.01, "silk_red", normal=(0, -1, 0)))
    for k in range(5):
        t = k / 4
        x = bx - 0.08 + 0.16 * t
        p.append(ipk.smooth(ipk.sphere(f"stud{k}", 0.010, loc=(x, by - 0.04, bz - 0.14 - 0.01 * (1 - (2 * t - 1) ** 2)),
                                       material="gold", segs=8, rings=4)))
    nose = [(bx - 0.11, by - 0.02, bz - 0.40), (bx, by - 0.045, bz - 0.42), (bx + 0.11, by - 0.02, bz - 0.40)]
    p.append(strap("nose", nose, 0.03, 0.008, "leather", normal=(0, -1, 0)))
    # forehead plate (gold, pointed) with a ruby and the plume socket on the crown
    plate = vlib.disc("plate", 0.05, (bx, by - 0.04, bz - 0.24), (0, -1, 0), "gold", depth=0.012, segs=6)
    plate.scale = (0.8, 1.6, 1.0)
    p.append(plate)
    p.append(ipk.smooth(ipk.sphere("ruby", 0.016, loc=(bx, by - 0.05, bz - 0.24), material="ruby", segs=10, rings=5)))
    sock = Vector((bx, by - 0.01, bz + 0.03))
    p.append(ipk.smooth(ipk.lathe("plumesock", [(0, 0), (0.016, 0), (0.022, 0.03), (0.014, 0.08), (0.02, 0.10),
                                                (0, 0.10)], "gold", segs=10, loc=tuple(sock))))
    # yak-hair plume (kalgi): fan of tapered strands
    for k in range(13):
        a = (k - 6) / 6 * 0.55
        tip = sock + Vector((math.sin(a) * 0.16, -0.02 + 0.03 * math.cos(k), 0.10 + math.cos(a) * 0.30))
        mid = sock + Vector((math.sin(a) * 0.06, 0, 0.10 + 0.14))
        p.append(ipk.smooth(ipk.tube(f"plume{k}", [tuple(sock + Vector((0, 0, 0.09))), tuple(mid), tuple(tip)],
                                     0.010 - 0.0003 * abs(k - 6), "yak_hair", segs=5)))
    # reins: from the bit rings, looping down to ~0.62 and back up over the middle rail
    for s in (-1, 1):
        r0 = Vector((bx + s * 0.105, by - 0.02, bz - 0.58))
        rp = [tuple(r0), (bx + s * 0.12, by - 0.03, 0.95), (bx + s * 0.10 + 0.03, by - 0.02, 0.70),
              (bx + s * 0.08 + 0.07, by + 0.01, 0.60), (bx + s * 0.06 + 0.11, by + 0.05, 0.72),
              (bx + s * 0.05 + 0.14, -0.045, 0.98 + 0.04), (bx + s * 0.05 + 0.15, 0.03, 0.98 + 0.035),
              (bx + s * 0.05 + 0.155, 0.05, 0.88)]
        p.append(strap(f"rein{s}", rp, 0.022, 0.006, "leather", normal=(0, -1, 0)))

    # --- breastband with bells hanging from the right peg (folded loop) and from the top rail
    cx = pegx[1]
    loopA = catenary((cx - 0.30, -0.05, 1.60), (cx + 0.30, -0.05, 1.60), 0.42, n=18)
    p.append(strap("breast", loopA, 0.07, 0.012, "silk_red", normal=(0, -1, 0)))
    for k, q in enumerate(loopA):
        if 1 <= k <= len(loopA) - 2 and k % 2 == 1:
            p.append(ipk.smooth(ipk.sphere(f"bstud{k}", 0.012, loc=(q[0], q[1] - 0.012, q[2]), material="gold",
                                           segs=8, rings=4)))
        if 2 <= k <= len(loopA) - 3 and k % 2 == 0:
            p += bell(f"bb{k}", 0.034, (q[0], q[1] - 0.03, q[2] - 0.03), "brass")
    mid = Vector(loopA[len(loopA) // 2])
    p += vlib.emblem_sun("bsun", 0.07, tuple(mid + Vector((0, -0.02, 0.03))), (0, -1, 0), "gold", rays=12)
    for s in (-1, 1):   # buckle ends wrapping over the rail
        p.append(ipk.box(f"buckle{s}", (0.05, 0.02, 0.06), (cx + s * 0.30, -0.065, 1.56), "brass"))

    # --- caparison (jhul) folded over the middle rail: red silk with a gold border, tassels at the corners
    L, Wd, xc0 = 1.10, 0.012, 0.32

    def jhul(u, w):
        # u along X (0..1), w across the fold: 0 = front hem (-Y), 1 = back hem (+Y)
        x = xc0 - L / 2 + u * L
        if w < 0.45:
            t = w / 0.45
            y = -0.045 - 0.03 * (1 - t) + 0.008 * math.sin(u * 9)
            z = 0.42 + t * (0.98 + 0.035 - 0.42)
        elif w < 0.55:
            t = (w - 0.45) / 0.10
            a = math.pi * (1 - t)
            y = 0.045 * math.cos(a)
            z = 0.98 + 0.045 * math.sin(a)
        else:
            t = (w - 0.55) / 0.45
            y = 0.045 + 0.03 * t + 0.008 * math.sin(u * 7 + 1)
            z = 0.98 + 0.035 - t * (0.98 + 0.035 - 0.48)
        return (x, y, z)
    p.append(vlib.cloth_grid("jhul", jhul, 16, 24, "silk_red", thick=Wd))
    for wv0, wv1, nm in ((0.0, 0.07, "jb0"), (0.93, 1.0, "jb1")):
        p.append(vlib.cloth_grid(nm, lambda u, w, a=wv0, b=wv1: tuple(Vector(jhul(u, a + (b - a) * w)) +
                                                                       Vector((0, -0.006 if a < 0.5 else 0.006, 0))),
                                 16, 2, "gold", thick=Wd))
    for u in (0.0, 1.0):
        for w in (0.0, 1.0):
            q = Vector(jhul(u, w))
            p.append(ipk.smooth(ipk.lathe(f"tas{u}{w}", [(0, 0), (0.025, 0.02), (0.03, 0.10), (0.012, 0.13), (0.015, 0.15),
                                                         (0, 0.16)], "fringe_gold", segs=10,
                                          loc=(q.x, q.y, q.z - 0.16))))
    # a spare coil of rope hanging on the right post
    for k in range(5):
        p.append(ipk.smooth(ipk.torus(f"coil{k}", 0.16 - 0.004 * k, 0.012, loc=(X + 0.07 + 0.012 * k, 0, 1.20),
                                      material="rope", segs=24, rsegs=5, rot=(0, math.pi / 2, 0))))
    p.append(rod("coilpeg", (X + 0.05, 0, 1.33), (X + 0.15, 0, 1.36), 0.016, "teak", segs=6))
    return vlib.join_static(v["name"], p)


MAT_Y_ROYAL = dict(beam="enamel_blk", saddle="bronze", trim="gold")
MAT_Y_PLAIN = dict(beam="sal_wood", saddle="sal_wood", trim="iron")

BUILDERS = {
    "IPK_Veh_Yuga_Royal4": (yuga, dict(name="IPK_Veh_Yuga_Royal4", W=1.45, horses=4, beam_r=0.05, mat=MAT_Y_ROYAL,
                                       bells=True, sun=True),
                            "Royal four-horse yoke (yuga) as on the rigged rathas, unhitched and resting on its saddle "
                            "forks: black-enamel beam 2.9 m with gold bands and lotus finials, four bronze yoke saddles "
                            "with leather pads, gold terrets (rein rings), brass bells, sun boss, rope-bound pole socket "
                            "toward +Y."),
    "IPK_Veh_Yuga_Plain2": (yuga, dict(name="IPK_Veh_Yuga_Plain2", W=0.75, horses=2, beam_r=0.045, mat=MAT_Y_PLAIN,
                                       finials=False, bells=False, sun=False),
                            "Plain two-horse yoke for the wooden ratha or a supply chariot: sal-wood beam 1.5 m, two "
                            "wooden saddle forks, iron rein rings, rope lashings."),
    "IPK_Prop_TackRack_Harness": (tack_rack, dict(name="IPK_Prop_TackRack_Harness"),
                                  "Stable tack rack (teak, 1.9 m wide) holding one chariot horse's harness: bridle "
                                  "with red browband, gold forehead plate and white yak-hair plume (kalgi), bit and "
                                  "reins; red breastband with brass bells and a sun medallion; red-and-gold caparison "
                                  "(jhul) folded over the rail; coil of rope."),
}

if __name__ == "__main__":
    ipk.run_cli(BUILDERS, HERE)
