"""Torana gateways and palace gateway arches.

Free-standing torana: two carved square posts on moulded bases, purnaghata-bell capitals with die
blocks, two or three curved architraves with spiral end volutes, dies and balusters between the
architraves, kalash finials and a sun wheel on top. Centre of the opening at the origin, passage
along Y, front toward -Y.

Palace gateway: two moulded piers with a horseshoe (chaitya) arch, spandrels, cornice and eave
(chhajja), parapet with kalash finials; marble variant carries closed studded teak doors.

    python3 gen_gateways.py [out_dir] [--only NAME,...] [--no-render]
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import archlib as A  # noqa: E402
import ipk  # noqa: E402


def panel_post(name, a, z0, z1, n_panels, st, tr, medallions=True):
    """Square post of half-width a from z0 to z1, divided into recessed panels by bands."""
    prof = []
    ph = (z1 - z0) / n_panels
    for i in range(n_panels):
        zb = z0 + i * ph
        prof += [(a * 1.06, zb), (a * 1.06, zb + 0.07), (a * 0.95, zb + 0.09), (a * 0.95, zb + ph - 0.02),
                 (a * 1.06, zb + ph)]
    prof.append((a * 1.06, z1 + 0.06))
    post = A.plathe(name, prof, 4, st)
    out = [post]
    if medallions:
        for i in range(n_panels):
            zc = z0 + (i + 0.55) * ((z1 - z0) / n_panels)
            for k, (x, y) in enumerate(((0, -a * 0.95), (0, a * 0.95), (-a * 0.95, 0), (a * 0.95, 0))):
                rz = 0 if k < 2 else math.pi / 2
                rx = math.pi / 2 if k in (0, 3) else -math.pi / 2
                if k >= 2:
                    rx = math.pi / 2
                    rz = math.pi / 2 if k == 3 else -math.pi / 2
                if i % 2 == 0:
                    d = ipk.lathe(f"{name}m{i}{k}",
                                  [(0, 0), (a * 0.55, 0), (a * 0.55, 0.02), (a * 0.4, 0.035), (a * 0.2, 0.05), (0, 0.05)],
                                  tr, segs=16, loc=(x, y, zc), rot=(rx, 0, rz))
                    ipk.smooth(d, 50)
                    out.append(d)
                else:
                    # vedika railing motif: three horizontal rails across the panel face
                    for r in range(3):
                        zr = zc - 0.18 + r * 0.18
                        sz = (a * 1.5, 0.03, 0.07) if k < 2 else (0.03, a * 1.5, 0.07)
                        off = (0, -0.015 if k == 0 else 0.015, 0) if k < 2 else (-0.015 if k == 2 else 0.015, 0, 0)
                        out.append(ipk.box(f"{name}r{i}{k}{r}", sz, (x + off[0], y + off[1], zr), tr, bevel=0.01))
    return out


def sun_wheel(name, x, y, z, R, m):
    """Upright sun wheel facing -Y: rim, hub and 16 spokes; centre at height z."""
    ipk.torus(name + "rim", R, R * 0.08, (x, y, z), m, segs=32, rsegs=8, rot=(math.pi / 2, 0, 0))
    ipk.torus(name + "rim2", R * 0.8, R * 0.04, (x, y, z), m, segs=32, rsegs=6, rot=(math.pi / 2, 0, 0))
    h = ipk.cyl(name + "hub", R * 0.18, R * 0.24, (x, y + R * 0.12, z), m, segs=16, rot=(math.pi / 2, 0, 0))
    for i in range(16):
        a = 2 * math.pi * i / 16
        ipk.box(f"{name}sp{i}", (R * 0.05, R * 0.06, R * 0.86), (x, y, z), m, rot=(0, a, 0))
    for i in range(16):
        a = 2 * math.pi * (i + 0.5) / 16
        s = ipk.sphere(f"{name}pt{i}", R * 0.07, (x + math.sin(a) * R * 1.12, y, z + math.cos(a) * R * 1.12), m, segs=8, rings=5)
        ipk.smooth(s, 80)
    ipk.smooth(h, 40)


def torana(v):
    S = A.SCHEMES[v.get("scheme", "sandstone")]
    st, tr = S["stone"], S["trim"]
    span = v.get("span", 3.6)          # post centre to centre
    a = v.get("post", 0.26)            # post half-width
    hp = v.get("post_h", 5.0)          # top of post shaft
    beams = v.get("beams", 3)
    bd = v.get("beam_depth", 0.42)
    bt = v.get("beam_t", 0.38)
    gap = v.get("gap", 0.5)
    over = v.get("overhang", 0.9)      # architrave overhang beyond post centre
    L = span + 2 * over
    xs = (-span / 2, span / 2)
    for k, x in enumerate(xs):
        b = A.moulded_plinth(f"base{k}", a * 3.4, 0.5, st)
        b.location.x = x
        for o in panel_post(f"post{k}", a, 0.5, hp - 0.55, v.get("panels", 4), st, tr):
            o.location.x += x
        # bell capital and die block
        c = A.rlathe(f"bell{k}", [(0, 0), (a * 1.0, 0), (a * 1.1, 0.08), (a * 1.35, 0.28), (a * 1.42, 0.36),
                                  (a * 1.2, 0.4), (a * 1.2, 0.45), (0, 0.45)], st, loc=(x, 0, hp - 0.49), segs=32)
        for o in A.petal_ring(f"cpet{k}", 14, a * 0.95, hp - 0.06, 0.32, 0.14, 160, tr, thick=0.3):
            o.location.x += x
        A.plathe(f"die{k}", [(a * 1.5, hp - 0.04), (a * 1.6, hp), (a * 1.6, hp + 0.3), (a * 1.5, hp + 0.34)],
                 4, st, loc=(x, 0, 0))
        del c
    z = hp + 0.34
    for i in range(beams):
        rise = 0.1 + 0.02 * i
        droop = 0.16
        zc = z + bt / 2
        A.arc_band(f"beam{i}", L, zc, rise, bt, bd, st, n=32, droop=droop)
        # carved border fillets on both faces of the architrave
        A.arc_band(f"beamF{i}", L - 1.0, zc + 0.0, rise, bt * 0.55, bd + 0.05, tr, n=24, droop=droop * 0.3)
        # volutes at both ends, both faces
        for sx in (-1, 1):
            xv = sx * (L / 2 - 0.2)
            zv = zc - droop * 0.75
            for sy in (-1, 1):
                yv = sy * (bd / 2 + 0.03)
                A.spiral_tube(f"vol{i}{sx}{sy}", xv, zv, yv, 0.17, turns=2.3, r_tube=0.022, material=tr, flip=sx)
                cap = ipk.cyl(f"vdisc{i}{sx}{sy}", 0.2, 0.025, (xv, sy * bd / 2, zv), st, segs=20,
                              rot=(-sy * math.pi / 2, 0, 0))
                ipk.smooth(cap, 40)
        z += bt + rise
        if i < beams - 1:
            # dies above the posts and balusters between
            for k, x in enumerate(xs):
                A.plathe(f"d{i}{k}", [(a * 1.3, z - 0.05), (a * 1.3, z + gap + 0.03)], 4, st, loc=(x, 0, 0))
                for o in A.dentils(f"dd{i}{k}", a * 1.36, z + gap * 0.5 - 0.04, 0.08, 3, 0.03, tr):
                    o.location.x += x
            nb = v.get("balusters", 3)
            for j in range(nb):
                xb = -span / 2 + span * (j + 1) / (nb + 1)
                A.rlathe(f"bal{i}{j}", [(0, 0), (0.1, 0), (0.1, 0.05), (0.07, 0.08), (0.12, gap * 0.45),
                                        (0.07, gap * 0.8), (0.1, gap * 0.92), (0.1, gap + 0.05), (0, gap + 0.05)],
                         st, loc=(xb, 0, z - 0.03), segs=16)
            z += gap
    # crown: kalash finials over posts and the sun wheel in the middle
    for x in xs:
        A.plathe(f"ped{x}", [(0.16, z - 0.05), (0.2, z + 0.1), (0.16, z + 0.16)], 8, st, loc=(x, 0, 0))
        A.kalash(f"kal{x}", x, 0, z + 0.14, 0.9, tr)
    R = v.get("wheel_r", 0.6)
    A.plathe("wped", [(0.3, z - 0.05), (0.3, z + 0.18), (0.22, z + 0.24)], 4, st)
    sun_wheel("wheel", 0, 0, z + 0.24 + R * 1.2, R, tr)
    ipk.box("wpost", (0.12, 0.12, R * 0.3), (0, 0, z + 0.2), tr)
    for x in (-L / 2 + 0.35, L / 2 - 0.35):
        A.kalash(f"endk{x}", x, 0, z - 0.06, 0.6, tr)
    return ipk.finish(v["name"])


# ---------------------------------------------------------------- palace gateway with chaitya arch
def gateway(v):
    S = A.SCHEMES[v.get("scheme", "sandstone")]
    st, tr = S["stone"], S["trim"]
    W = v.get("opening", 4.0)          # clear opening width
    spring = v.get("spring", 3.6)      # springing height of the arch
    D = v.get("depth", 2.0)            # passage depth (along Y)
    pw = v.get("pier_w", 1.6)          # pier width
    Ht = v.get("height", 7.6)          # top of entablature
    R = W / 2
    # horseshoe arch: arc from angle -15 deg to 195 deg; centre raised so the feet meet the jamb
    over = math.radians(16)
    cz = spring + R * math.sin(over)
    rin = R / math.cos(over)          # radius so that the horseshoe feet touch the jambs at spring
    # piers with moulded base, carved bands
    for sx in (-1, 1):
        x = sx * (W / 2 + pw / 2)
        b = A.moulded_plinth(f"pb{sx}", 1.0, 0.9, st)
        b.scale = (pw * 1.15, D * 1.15, 1.0)
        b.location = (x, 0, 0)
        prof = [(0.5, 0.9)]
        z = 0.9
        while z < Ht - 1.5:
            prof += [(0.5, z + 0.7), (0.53, z + 0.72), (0.53, z + 0.8), (0.5, z + 0.82)]
            z += 0.82
        prof.append((0.5, Ht - 0.6))
        p = A.plathe(f"pier{sx}", prof, 4, st)
        p.scale = (pw, D, 1.0)
        p.location = (x, 0, 0)
        # pilaster strips flanking the opening on the front and back faces
        for sy in (-1, 1):
            ipk.box(f"pil{sx}{sy}", (0.3, 0.08, spring - 0.9), (sx * (W / 2 + 0.2), sy * (D / 2 + 0.04), 0.9), tr, bevel=0.015)
            ipk.box(f"pilc{sx}{sy}", (0.42, 0.14, 0.16), (sx * (W / 2 + 0.2), sy * (D / 2 + 0.06), spring - 0.16), tr,
                    bevel=0.02)
            # pier panel: recessed niche frame with small horseshoe hood
            xn = sx * (W / 2 + pw * 0.62)
            ipk.box(f"nf{sx}{sy}", (0.62, 0.06, 1.6), (xn, sy * (D / 2 + 0.03), 1.6), st, bevel=0.02)
            ipk.box(f"nb{sx}{sy}", (0.44, 0.08, 1.4), (xn, sy * (D / 2 + 0.05), 1.7), S["accent"])
            hood = []
            for i in range(17):
                t = math.pi * i / 16
                hood.append((xn + 0.34 * math.cos(t), sy * (D / 2 + 0.06), 3.2 + 0.34 * math.sin(t)))
            ipk.smooth(ipk.tube(f"nh{sx}{sy}", hood, 0.04, tr, segs=6), 80)
    # arch ring (horseshoe band) and spandrel infill
    n = 40
    inner, outer = [], []
    thick = 0.5
    for i in range(n + 1):
        t = -over + (math.pi + 2 * over) * i / n
        inner.append((rin * math.cos(t), cz + rin * math.sin(t)))
        outer.append(((rin + thick) * math.cos(t), cz + (rin + thick) * math.sin(t)))
    band = inner + list(reversed(outer))
    A.ipk.extrude_profile("archring", band, D + 0.16, tr if v.get("gold_ring") else st)
    # spandrel: rectangle from spring to Ht-0.6 minus the arch outer curve
    top = Ht - 0.6
    # walk outer curve from right foot to left foot (outer foot sits beyond jamb; clip to jamb)
    pts = [(-W / 2, top), (W / 2, top)]
    for (x, z) in outer:  # t from -over (right) to pi+over (left)
        xx = max(-W / 2 + 0.001, min(W / 2 - 0.001, x))
        pts.append((xx, min(top - 0.05, z)))
    clean = []
    for p in pts:
        if not clean or (abs(p[0] - clean[-1][0]) > 1e-4 or abs(p[1] - clean[-1][1]) > 1e-4):
            clean.append(p)
    ipk.extrude_profile("spandrel", clean, D, st)
    # keystone lotus boss on the arch crown, both faces
    for sy in (-1, 1):
        d = ipk.lathe(f"key{sy}", [(0, 0), (0.3, 0), (0.3, 0.04), (0.22, 0.08), (0.1, 0.12), (0, 0.12)], tr, segs=20,
                      loc=(0, sy * (D / 2 + 0.08), cz + rin + thick * 0.5), rot=(-sy * math.pi / 2, 0, 0))
        ipk.smooth(d, 50)
        del d
    # entablature: architrave band, frieze with dentils, cornice, chhajja eave
    total_w = W + 2 * pw
    z = top
    A.plathe("arch_band", [(0.5, z), (0.5, z + 0.25), (0.52, z + 0.27), (0.52, z + 0.35)], 4, st).scale = (total_w + 0.1, D + 0.1, 1)
    fr = ipk.box("frieze", (total_w + 0.04, D + 0.04, 0.4), (0, 0, z + 0.35), S["accent"])
    del fr
    for sy in (-1, 1):
        for j in range(int(total_w / 0.3)):
            x = -total_w / 2 + 0.15 + j * 0.3
            ipk.box(f"fd{sy}{j}", (0.16, 0.06, 0.28), (x, sy * (D / 2 + 0.04), z + 0.41), tr)
    z += 0.75
    A.plathe("cornice", [(0.5, z), (0.53, z + 0.06), (0.53, z + 0.14), (0.56, z + 0.18)], 4, st).scale = (total_w + 0.2, D + 0.2, 1)
    z += 0.18
    # sloping chhajja (eave) as a frustum ring
    ch = A.plathe("chhajja", [(0.5, z), (0.5, z + 0.02), (0.62, z - 0.25), (0.62, z - 0.3), (0.5, z - 0.1)], 4, st)
    ch.scale = (total_w + 0.2, D + 0.2, 1)
    # parapet with merlons and kalash finials
    A.plathe("parapet", [(0.5, z), (0.5, z + 0.5), (0.52, z + 0.52), (0.52, z + 0.6)], 4, st).scale = (total_w - 0.2, D - 0.1, 1)
    z += 0.6
    nm = 7
    for j in range(nm):
        x = -total_w / 2 + 0.6 + j * (total_w - 1.2) / (nm - 1)
        m = A.plathe(f"mer{j}", [(0.22, z), (0.22, z + 0.35), (0.14, z + 0.5), (0.06, z + 0.6)], 4, st)
        m.location.x = x
        m.scale.y = (D - 0.2) / 0.44
    # central chaitya gable on top with kalash
    gw = W * 0.55
    gab = []
    for i in range(25):
        t = -over + (math.pi + 2 * over) * i / 24
        gab.append((gw / 2 * math.cos(t), z + 0.5 + gw / 2 * math.sin(t)))
    gab = [(gw / 2 * math.cos(-over), z)] + gab + [(gw / 2 * math.cos(math.pi + over), z)]
    ipk.extrude_profile("gable", gab, 0.6, st)
    ring = []
    for i in range(25):
        t = -over + (math.pi + 2 * over) * i / 24
        ring.append((gw / 2 * 0.75 * math.cos(t), -0.32, z + 0.5 + gw / 2 * 0.75 * math.sin(t)))
    ipk.smooth(ipk.tube("gring", ring, 0.06, tr, segs=8), 80)
    ipk.box("gwin", (gw * 0.45, 0.05, gw * 0.45), (0, -0.3, z + 0.35), S["accent"])
    A.kalash("gkal", 0, 0, z + 0.5 + gw / 2 + 0.02, 1.2, tr)
    for sx in (-1, 1):
        A.kalash(f"ck{sx}", sx * (total_w / 2 - 0.3), 0, z, 1.0, tr)
    # doors (closed, studded teak) in the marble variant
    if v.get("doors"):
        for sx in (-1, 1):
            dw = W / 2 - 0.05
            x = sx * (dw / 2 + 0.02)
            ipk.box(f"door{sx}", (dw, 0.12, spring), (x, 0.3, 0.0), "teak", bevel=0.01)
            for r in range(6):
                for c in range(3):
                    s = ipk.sphere(f"stud{sx}{r}{c}", 0.035, (x - dw * 0.3 + c * dw * 0.3, 0.235, 0.45 + r * 0.55), "brass",
                                   segs=8, rings=5)
                    ipk.smooth(s, 80)
            for r in range(3):
                ipk.box(f"strap{sx}{r}", (dw * 0.94, 0.02, 0.08), (x, 0.235, 0.7 + r * 1.1), "iron")
        # tympanum infill above doors within the arch
        tym = [(rin * math.cos(-over + (math.pi + 2 * over) * i / 32), cz + rin * math.sin(-over + (math.pi + 2 * over) * i / 32))
               for i in range(33)]
        t = ipk.extrude_profile("tymp", tym, 0.1, "teak_dark", loc=(0, 0.3, 0))
        del t
    return ipk.finish(v["name"])


B = {
    "IPK_Arch_Torana_Kuru3_Sand": (torana, {"scheme": "sandstone", "name": "IPK_Arch_Torana_Kuru3_Sand"},
                                   "Free-standing torana: panelled posts with medallion/railing reliefs, bell capitals, three curved architraves with spiral end volutes, balusters between, kalash finials and sun wheel. Opening 3.6 m (post centres), ~9.6 m tall. Sandstone."),
    "IPK_Arch_Torana_Kuru3_Marble": (torana, {"scheme": "marble", "name": "IPK_Arch_Torana_Kuru3_Marble"},
                                     "Same torana in Hastinapur white marble with carved-gold volutes, reliefs and finials."),
    "IPK_Arch_Torana_Shrine2_Sand": (torana, {"scheme": "sandstone", "name": "IPK_Arch_Torana_Shrine2_Sand", "span": 2.4,
                                              "post": 0.2, "post_h": 3.6, "beams": 2, "beam_t": 0.3, "beam_depth": 0.34,
                                              "gap": 0.42, "overhang": 0.6, "panels": 3, "balusters": 2, "wheel_r": 0.42},
                                     "Small shrine / garden torana: two architraves, 2.4 m post centres, ~6.4 m tall. Sandstone."),
    "IPK_Arch_Gateway_Palace_Sand": (gateway, {"scheme": "sandstone", "name": "IPK_Arch_Gateway_Palace_Sand"},
                                     "Palace gateway: moulded piers with niches, horseshoe (chaitya) arch 4 m clear, spandrels, dentil frieze, eave, merlon parapet, chaitya gable and kalash finials. Open passage 2 m deep. Sandstone."),
    "IPK_Arch_Gateway_Palace_Marble": (gateway, {"scheme": "marble", "name": "IPK_Arch_Gateway_Palace_Marble", "doors": True,
                                                 "gold_ring": True},
                                       "Palace gateway in white marble with a gold arch ring and closed studded teak doors with brass bosses."),
}

if __name__ == "__main__":
    ipk.run_cli(B, HERE)
