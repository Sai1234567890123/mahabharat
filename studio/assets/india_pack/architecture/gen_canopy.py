"""Royal canopy (baldachin / vitana) over the sabha throne.

  ThroneCanopy_Gold    stand-alone canopy: four turned gold posts on lotus bases (3.2 x 2.6 m), gold frame,
                       red silk domed canopy with a saffron scalloped valance, pearl swags, crown kalash.
                       Origin at the centre of its footprint on the floor; fits the top tier of SabhaDais_Marble.
  ThroneDais_Canopy    SabhaDais_Marble + Simhasana (without the umbrella) + ThroneCanopy, assembled.

    python3 gen_canopy.py [out_dir] [--only NAME,...] [--no-render]
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import archlib as A  # noqa: E402
import ipk  # noqa: E402
import gen_throne as T  # noqa: E402

ipk.PALETTE.setdefault("pearl", ((0.93, 0.91, 0.86), 0.25, 0.0))


def canopy(ox=0.0, oy=0.0, oz=0.0, W=3.2, D=2.6, H=3.6):
    g = "gold"
    # posts
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = ox + sx * W / 2, oy + sy * D / 2
            for pt in A.petal_ring(f"pb{sx}{sy}", 8, 0.12, oz + 0.02, 0.2, 0.12, 105, g, thick=0.3):
                pt.location.x += x
                pt.location.y += y
            A.rlathe(f"post{sx}{sy}", [(0, oz), (0.14, oz), (0.14, oz + 0.06), (0.09, oz + 0.12), (0.12, oz + 0.25),
                                       (0.13, oz + 0.38), (0.08, oz + 0.5), (0.06, oz + 0.56), (0.075, oz + 0.6),
                                       (0.05, oz + 0.66), (0.045, oz + H * 0.5), (0.07, oz + H * 0.5 + 0.04),
                                       (0.045, oz + H * 0.5 + 0.08), (0.04, oz + H - 0.3), (0.07, oz + H - 0.22),
                                       (0.09, oz + H - 0.12), (0.06, oz + H - 0.06), (0.08, oz + H), (0, oz + H)],
                     g, loc=(x, y, 0), segs=16)
    # frame
    z = oz + H
    fh = 0.16
    for sy in (-1, 1):
        ipk.box(f"fx{sy}", (W + 0.2, 0.1, fh), (ox, oy + sy * D / 2, z), g, bevel=0.015)
    for sx in (-1, 1):
        ipk.box(f"fy{sx}", (0.1, D - 0.1, fh), (ox + sx * W / 2, oy, z), g, bevel=0.015)
    # domed silk canopy (four-sided cushion dome)
    a = 0.5
    prof = [(a, 0.0), (a * 1.02, 0.05), (a * 0.98, 0.14), (a * 0.85, 0.26), (a * 0.62, 0.36), (a * 0.32, 0.42),
            (0.0, 0.44)]
    dm = A.plathe("dome", prof, 4, "silk_red")
    dm.scale = (W + 0.1, D + 0.05, 1.6)
    dm.location = (ox, oy, z + fh - 0.02)
    ipk.smooth(dm, 50)
    # gold ribs over the dome along the diagonals and axes
    for i in range(8):
        ang = 2 * math.pi * i / 8
        pts = []
        for (r, h) in prof:
            px = (r + 0.008) * math.cos(ang) * (W + 0.1)
            py = (r + 0.008) * math.sin(ang) * (D + 0.05)
            k = 1 / max(abs(math.cos(ang)), abs(math.sin(ang)))  # reach the square's edge on diagonals
            pts.append((ox + px * k, oy + py * k, z + fh - 0.02 + h * 1.6 + 0.012))
        rib = ipk.tube(f"rib{i}", pts[:-1] + [(ox, oy, pts[-1][2])], 0.018, g, segs=5)
        ipk.smooth(rib, 80)
    zt = z + fh - 0.02 + 0.44 * 1.6
    A.petal_ring("cr", 10, 0.05, zt - 0.03, 0.22, 0.12, 110, g, thick=0.3)
    A.kalash("ck", ox, oy, zt, 0.6, g)
    # scalloped valance: saffron silk panels with a pointed-scallop lower edge, on all four sides
    def valance(name, L, cx, cy, rz):
        n = max(3, int(L / 0.32))
        pts = [(-L / 2, 0.0)]
        for i in range(n):
            x0 = -L / 2 + L * i / n
            for s in range(1, 7):
                t = s / 6
                pts.append((x0 + L / n * t, -0.32 + 0.12 * (2 * abs(t - 0.5)) ** 0.7 * 1.0 - 0.0))
        pts[-1] = (L / 2, -0.2)
        pts += [(L / 2, 0.0)]
        ob = ipk.extrude_profile(name, pts, 0.02, "silk_saffron", loc=(cx, cy, z - 0.01), rot=(0, 0, rz))
        # gold border band at the top
        bd = ipk.box(name + "b", (L, 0.03, 0.05), (0, 0, 0), g)
        bd.location = ob.location.copy()
        bd.rotation_euler = ob.rotation_euler.copy()
        return ob
    valance("vf", W + 0.18, ox, oy - D / 2 - 0.07, 0)
    valance("vb", W + 0.18, ox, oy + D / 2 + 0.07, 0)
    valance("vl", D + 0.1, ox - W / 2 - 0.07, oy, math.pi / 2)
    valance("vr", D + 0.1, ox + W / 2 + 0.07, oy, math.pi / 2)
    # pearl and gold swags between posts on the front and sides
    for (x0, y0, x1, y1) in ((-W / 2, -D / 2, W / 2, -D / 2), (-W / 2, -D / 2, -W / 2, D / 2), (W / 2, -D / 2, W / 2, D / 2)):
        for k, (sag, m) in enumerate(((0.55, "pearl"), (0.38, g))):
            pts = []
            for i in range(17):
                t = i / 16
                pts.append((ox + x0 + (x1 - x0) * t, oy + y0 + (y1 - y0) * t - 0.09 * (x1 != x0),
                            z - 0.36 - sag * math.sin(math.pi * t) + 0.12 * k))
            pts = [(p[0], p[1] if x0 != x1 else p[1], p[2]) for p in pts]
            if x0 == x1:
                pts = [(p[0] + (0.09 if x0 < 0 else -0.09) * -1, p[1], p[2]) for p in pts]
            ipk.smooth(ipk.tube(f"sw{x0}{y0}{x1}{k}", pts, 0.02 if m == "pearl" else 0.014, m, segs=6), 80)


def build_canopy(v):
    canopy()
    return ipk.finish(v["name"])


def build_assembled(v):
    ztop, ytop = T.dais(v)
    T.simhasana(v, 0.0, ytop + 0.4, ztop, chhatra=False)
    canopy(0.0, ytop + 0.35, ztop)
    return ipk.finish(v["name"])


B = {
    "IPK_Arch_ThroneCanopy_Gold": (build_canopy, {"name": "IPK_Arch_ThroneCanopy_Gold"},
                                   "Royal throne canopy (baldachin): four turned gold posts on lotus bases (3.2 x 2.6 m, 3.6 m to the frame), gold frame, red silk cushion-dome with gold ribs and crown kalash, saffron scalloped valance, pearl and gold swags. Sits over Simhasana_Gold on the SabhaDais top tier."),
    "IPK_Arch_ThroneDais_Canopy": (build_assembled, {"scheme": "marble", "name": "IPK_Arch_ThroneDais_Canopy"},
                                   "Assembled sabha throne: 3-tier marble dais, gold simhasana (no umbrella) and the gold-and-silk canopy over it."),
}

if __name__ == "__main__":
    ipk.run_cli(B, HERE)
