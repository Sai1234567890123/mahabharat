"""Kuru / Hastinapur carved pillars (stambha), four styles x sandstone / marble.

Every pillar: centre at the origin, base (pitha) on Z=0, top of the cross bracket exactly at the
nominal height H (4.5 m for the Kuru styles, 3.0 m for the pavilion column), bracket arms along
X and Y, so beams on a 3 m grid sit straight on the bracket tops.

    python3 gen_pillars.py [out_dir] [--only NAME,...] [--no-render]
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import archlib as A  # noqa: E402
import ipk  # noqa: E402


def sch(v):
    return A.SCHEMES[v.get("scheme", "sandstone")]


def pitha_square(w, h, m):
    return A.moulded_plinth("pitha", w, h, m)


# ---------------------------------------------------------------- style A: purnaghata
def pillar_purnaghata(v):
    S = sch(v)
    st, tr = S["stone"], S["trim"]
    H = 4.5
    pitha_square(0.92, 0.55, st)
    # square lower shaft with recessed panel and corner bands
    sq = 0.27
    A.plathe("sq", [(sq, 0.55), (sq, 0.62), (sq - 0.015, 0.64), (sq - 0.015, 1.55), (sq, 1.57), (sq, 1.75)],
             4, st)
    # carved lotus medallion bosses on each face of the square
    for k, (x, y, rz) in enumerate(((0, -sq, 0), (sq, 0, 1), (0, sq, 2), (-sq, 0, 3))):
        d = ipk.lathe(f"med{k}", [(0, 0), (0.13, 0.0), (0.13, 0.02), (0.09, 0.035), (0.05, 0.05), (0, 0.05)],
                      tr, segs=16, loc=(x, y, 1.1), rot=(math.pi / 2, 0, rz * math.pi / 2))
        ipk.smooth(d, 50)
    # chamfer transition square -> octagon -> sixteen -> round
    A.plathe("tr8", [(sq, 1.75), (sq * 0.96, 1.82), (sq * 0.96, 2.55), (sq, 2.6), (sq, 2.68)], 8, st)
    A.plathe("tr16", [(sq * 0.95, 2.68), (sq * 0.92, 2.72), (sq * 0.92, 3.1), (sq * 0.98, 3.14), (sq * 0.98, 3.2)],
             16, st)
    # ghanta-mala: chains with bells hanging below the octagon band, on the 4 axis faces
    for k in range(8):
        a = 2 * math.pi * k / 8 + math.pi / 8
        x0, y0 = math.cos(a) * sq * 1.0, math.sin(a) * sq * 1.0
        a2 = a + 2 * math.pi / 8
        x1, y1 = math.cos(a2) * sq * 1.0, math.sin(a2) * sq * 1.0
        pts = []
        for i in range(9):
            t = i / 8
            rr = sq * 1.03
            aa = a + (a2 - a) * t
            pts.append((math.cos(aa) * rr, math.sin(aa) * rr, 2.6 - 0.16 * math.sin(math.pi * t)))
        g = ipk.tube(f"chain{k}", pts, 0.012, tr, segs=6)
        ipk.smooth(g, 80)
        am = a + (a2 - a) / 2
        bx, by = math.cos(am) * sq * 1.04, math.sin(am) * sq * 1.04
        ipk.tube(f"bstem{k}", [(bx, by, 2.44), (bx, by, 2.36)], 0.008, tr, segs=4)
        b = ipk.lathe(f"bell{k}", [(0.0, 0.0), (0.045, 0.0), (0.04, 0.03), (0.025, 0.07), (0.0, 0.085)], tr,
                      segs=10, loc=(bx, by, 2.28))
        ipk.smooth(b, 60)
    # round neck with bead course
    A.rlathe("neck", [(0.0, 3.2), (0.24, 3.2), (0.22, 3.26), (0.22, 3.33), (0.0, 3.33)], st, segs=32)
    A.bead_ring("bead", 28, 0.235, 3.23, 0.022, tr)
    # purnaghata: vase of plenty
    A.rlathe("ghata", [(0.0, 3.33), (0.2, 3.33), (0.23, 3.36), (0.32, 3.47), (0.34, 3.56), (0.3, 3.65),
                       (0.2, 3.7), (0.18, 3.74), (0.25, 3.77), (0.25, 3.8), (0.0, 3.8)], st, segs=32)
    # foliage spilling from the mouth over the shoulders (drooping petals) + corner leaf curls
    A.petal_ring("leafA", 12, 0.29, 3.79, 0.3, 0.15, 158, tr, thick=0.35)
    A.petal_ring("leafB", 12, 0.27, 3.78, 0.22, 0.11, 168, st, thick=0.35, phase=0.5)
    # abacus (phalaka) and dentils
    A.plathe("abacus", [(0.3, 3.8), (0.33, 3.82), (0.33, 3.9), (0.35, 3.92), (0.35, 3.98)], 4, st)
    A.dentils("dent", 0.36, 3.84, 0.06, 6, 0.03, tr)
    # cross bracket (taranga potika), top at H
    A.cross_bracket("brk", 0.8, H - 3.98, 0.34, 3.98, st, rolls=3, base_w=0.32)
    # tip bosses (lotus buds) under the bracket ends
    for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        b = ipk.lathe(f"bud{sx}{sy}", [(0, 0), (0.045, 0.03), (0.06, 0.08), (0.05, 0.12)], tr, segs=10,
                      loc=(sx * 0.7, sy * 0.7, H - 0.52 * 0.38 - 0.11))
        ipk.smooth(b, 60)
    return ipk.finish(v["name"])


# ---------------------------------------------------------------- style B: fluted round with lotus capital
def pillar_fluted_lotus(v):
    S = sch(v)
    st, tr = S["stone"], S["trim"]
    H = 4.5
    pitha_square(0.9, 0.45, st)
    # round moulded base (kumbha) on the square plinth
    A.rlathe("base", [(0.0, 0.45), (0.36, 0.45), (0.36, 0.5), (0.32, 0.52), (0.34, 0.58), (0.36, 0.64),
                      (0.34, 0.7), (0.28, 0.73), (0.27, 0.78), (0.3, 0.8), (0.3, 0.84), (0.0, 0.84)], st, segs=40)
    A.petal_ring("blotus", 16, 0.26, 0.84, 0.16, 0.1, 25, tr, thick=0.3)
    A.fluted("shaft", 0.255, 0.225, 2.5, nfl=20, depth=0.03, material=st, loc=(0, 0, 0.84))
    # banded ring mid-shaft
    A.rlathe("band", [(0.0, 2.0), (0.27, 2.0), (0.28, 2.04), (0.28, 2.1), (0.27, 2.14), (0.0, 2.14)], st, segs=40)
    A.bead_ring("bbead", 26, 0.28, 2.07, 0.022, tr)
    A.bead_ring("nbead", 24, 0.235, 3.36, 0.022, tr)
    # bell-shaped inverted lotus capital (drooping petals on a bell)
    A.rlathe("bell", [(0.0, 3.34), (0.23, 3.34), (0.24, 3.4), (0.3, 3.55), (0.36, 3.68), (0.37, 3.72),
                      (0.0, 3.72)], st, segs=40)
    A.petal_ring("lotus1", 16, 0.2, 3.74, 0.4, 0.14, 152, tr, thick=0.3)
    A.petal_ring("lotus2", 16, 0.18, 3.74, 0.32, 0.11, 160, st, thick=0.3, phase=0.5)
    # amalaka cushion, then square abacus
    A.amalaka("amal", 0, 0, 3.72, 0.34, st, ribs=20)
    A.plathe("abacus", [(0.31, 3.86), (0.33, 3.88), (0.33, 3.96), (0.31, 3.98), (0.31, 4.0)], 4, st)
    A.cross_bracket("brk", 0.72, H - 4.0, 0.3, 4.0, st, rolls=2, base_w=0.3)
    return ipk.finish(v["name"])


# ---------------------------------------------------------------- style C: banded shaft with kirtimukha bracket
def kirtimukha(name, y_face, z, s, m, flip=1):
    """Blocky stylised glory-mask boss on a face at y = y_face, facing -Y*flip. Size s ~ width."""
    f = -flip
    parts = []
    # backing plate
    parts.append(ipk.box(name + "plate", (s, 0.05, s * 0.8), (0, y_face + f * 0.025, z - s * 0.4), m, bevel=0.01))
    # brow ridge
    parts.append(ipk.box(name + "brow", (s * 0.8, 0.07, s * 0.1), (0, y_face + f * 0.08, z + s * 0.08), m, bevel=0.012))
    # bulging eye bosses
    for sx in (-1, 1):
        e = ipk.sphere(name + f"eye{sx}", s * 0.11, (sx * s * 0.2, y_face + f * 0.07, z), m, segs=10, rings=6,
                       scale=(1, 0.7, 0.8))
        ipk.smooth(e, 80)
        # horn curls at the top corners
        A.spiral_tube(name + f"horn{sx}", sx * s * 0.36, z + s * 0.2, y_face + f * 0.06, s * 0.12, turns=1.6,
                      r_tube=0.018, material=m, flip=sx)
        # cheek scrolls
        A.spiral_tube(name + f"cheek{sx}", sx * s * 0.33, z - s * 0.25, y_face + f * 0.06, s * 0.1, turns=1.5,
                      r_tube=0.016, material=m, flip=-sx)
    # nose
    parts.append(ipk.box(name + "nose", (s * 0.12, 0.1, s * 0.16), (0, y_face + f * 0.09, z - s * 0.17), m, bevel=0.015))
    # open mouth: upper lip bar and fangs
    parts.append(ipk.box(name + "lip", (s * 0.56, 0.08, s * 0.06), (0, y_face + f * 0.08, z - s * 0.32), m, bevel=0.01))
    for sx in (-1, -0.33, 0.33, 1):
        c = ipk.cyl(name + f"fang{sx}", s * 0.035, s * 0.12, (sx * s * 0.22, y_face + f * 0.08, z - s * 0.32), m,
                    segs=6, r2=0.0, rot=(math.pi, 0, 0))
    return parts


def pillar_banded_kirti(v):
    S = sch(v)
    st, tr = S["stone"], S["trim"]
    H = 4.5
    pitha_square(0.95, 0.6, st)
    a = 0.26
    # alternating square / octagonal sections with projecting bands (each band has a dentil course)
    z = 0.6
    secs = [(4, 0.5), (8, 0.45), (4, 0.35), (8, 0.45), (4, 0.35), (16, 0.3)]
    for i, (sides, h) in enumerate(secs):
        A.plathe(f"sec{i}", [(a, z), (a, z + h)], sides, st)
        z += h
        # band
        A.plathe(f"band{i}", [(a * 0.98, z), (a * 1.1, z + 0.02), (a * 1.1, z + 0.09), (a * 0.98, z + 0.11)],
                 4 if sides == 4 else sides, st)
        if sides == 4:
            A.dentils(f"dent{i}", a * 1.14, z + 0.025, 0.06, 5, 0.04, tr)
        z += 0.11
    # z now ~ 3.96 : square bulbous cushion capital (kumbha on square plan)
    zc = z
    A.plathe("cushion", [(a, zc), (a * 1.25, zc + 0.08), (a * 1.38, zc + 0.18), (a * 1.25, zc + 0.27), (a * 1.05, zc + 0.3),
                         (a * 1.05, zc + 0.32)], 4, st)
    zb = zc + 0.32
    # heavy block bracket (two rolls) with kirtimukha masks on front and back
    hb = H - zb
    # deep block bracket along X (0.6 deep), short stub arms along Y
    A.cross_bracket("brk", 0.8, hb, 0.6, zb, st, rolls=2, base_w=0.36, both=False)
    A.plathe("stub", [(0.36, zb + hb * 0.35), (0.36, H - 0.006)], 4, st)
    kirtimukha("kmF", -0.36, zb + hb * 0.6, 0.48, tr, flip=1)
    kirtimukha("kmB", 0.36, zb + hb * 0.6, 0.48, tr, flip=-1)
    return ipk.finish(v["name"])


# ---------------------------------------------------------------- style D: slender pavilion column
def pillar_slender(v):
    S = sch(v)
    st, tr = S["stone"], S["trim"]
    H = 3.0
    A.plathe("plinth", [(0.3, 0.0), (0.3, 0.12), (0.28, 0.14), (0.28, 0.2), (0.26, 0.22)], 4, st)
    # vase base (kalasha) on a lathe
    A.rlathe("vase", [(0.0, 0.22), (0.24, 0.22), (0.24, 0.26), (0.2, 0.28), (0.22, 0.34), (0.23, 0.42), (0.19, 0.5),
                      (0.12, 0.56), (0.11, 0.6), (0.15, 0.62), (0.15, 0.65), (0.0, 0.65)], st, segs=32)
    A.bead_ring("vb", 18, 0.15, 0.635, 0.016, tr)
    # slender shaft: 16-sided with a mid ring band
    A.plathe("shaft1", [(0.115, 0.65), (0.105, 1.55)], 16, st)
    A.rlathe("ring", [(0.0, 1.55), (0.13, 1.55), (0.14, 1.58), (0.13, 1.61), (0.14, 1.64), (0.13, 1.67), (0.0, 1.67)],
             tr, segs=24)
    A.plathe("shaft2", [(0.105, 1.67), (0.095, 2.42)], 16, st)
    # upright lotus capital
    A.rlathe("neck", [(0.0, 2.42), (0.12, 2.42), (0.12, 2.46), (0.0, 2.46)], tr, segs=24)
    A.rlathe("cup", [(0.0, 2.46), (0.1, 2.46), (0.16, 2.56), (0.2, 2.66), (0.21, 2.7), (0.0, 2.7)], st, segs=32)
    A.petal_ring("lot", 12, 0.09, 2.47, 0.24, 0.1, 30, tr, thick=0.3)
    A.plathe("abacus", [(0.2, 2.7), (0.22, 2.72), (0.22, 2.78), (0.2, 2.8)], 4, st)
    A.cross_bracket("brk", 0.5, H - 2.8, 0.2, 2.8, st, rolls=2, base_w=0.2)
    return ipk.finish(v["name"])


B = {}
for style, fn, note in (
        ("Purnaghata", pillar_purnaghata,
         "Kuru pillar: square->octagon->16-sided shaft, medallions, bell chains, vase-of-plenty capital, wave-roll cross bracket. Bracket top at 4.5 m, arms 1.6 m."),
        ("FlutedLotus", pillar_fluted_lotus,
         "Fluted round shaft on a round moulded base, bead bands, bell-shaped inverted-lotus capital with amalaka, cross bracket. Top 4.5 m."),
        ("BandedKirti", pillar_banded_kirti,
         "Banded shaft (square/octagon/16 sections with dentil bands), square cushion capital, heavy block bracket with stylised glory-mask bosses front and back. Top 4.5 m."),
        ("Slender", pillar_slender,
         "Slender pavilion column: vase base, 16-sided shaft with ring band, upright lotus capital, light bracket. Top 3.0 m.")):
    for scheme, tag in (("sandstone", "Sand"), ("marble", "Marble")):
        name = f"IPK_Arch_Pillar{style}_{tag}"
        B[name] = (fn, {"scheme": scheme, "name": name},
                   note + (" Red-buff Kuru sandstone." if scheme == "sandstone" else " White marble with carved-gold trim."))

if __name__ == "__main__":
    ipk.run_cli(B, HERE)
