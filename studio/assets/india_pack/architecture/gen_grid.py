"""3 m grid connectors for the pillar kit: beams, ceiling coffers and floor slabs.

  Beam_3m        carved architrave 3.0 m long (X) x 0.45 m wide x 0.6 m high, base at z=0. Place its base on the
                 bracket tops of two pillars 3 m apart (z = 4.5 for the Kuru pillars, 3.0 for PillarSlender).
  Ceiling_3m     3 x 3 m ceiling panel, 0.25 m thick, base at z=0, with a stepped coffer and a hanging lotus;
                 place on top of four beams (z = 4.5 + 0.6).
  Floor_3m       3 x 3 m floor slab, 0.12 m thick, top at z=0.12: marble with black-enamel and gold inlay
                 (border, corner rosettes, central eight-petal lotus) or plain sandstone paving.

    python3 gen_grid.py [out_dir] [--only NAME,...] [--no-render]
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


def beam(v):
    S = sch(v)
    st, tr, ac = S["stone"], S["trim"], S["accent"]
    L, Wd, H = 3.0, 0.45, 0.6
    # core beam with stepped fascias on both long faces
    ipk.box("core", (L, Wd - 0.1, H), (0, 0, 0), st)
    for sy in (-1, 1):
        prof = [(0.0, 0.0), (0.02, 0.0), (0.02, 0.2), (0.045, 0.22), (0.045, 0.4), (0.07, 0.42), (0.07, 0.52),
                (0.1, 0.55), (0.1, 0.6), (0.0, 0.6)]
        A.moulding_run(f"f{sy}", L, prof, st, loc=(0, sy * (Wd / 2 - 0.05), 0), rot_z=0 if sy < 0 else math.pi)
        y = sy * (Wd / 2 - 0.05 + 0.045)
        # dentil course on the middle fascia
        n = 20
        for i in range(n):
            x = -L / 2 + (i + 0.5) * L / n
            ipk.box(f"d{sy}_{i}", (L / n * 0.55, 0.025, 0.08), (x, y + sy * 0.0125, 0.27), tr if tr == "gold" else st)
        # bead course on the lowest fascia
        for i in range(30):
            x = -L / 2 + (i + 0.5) * L / 30
            s = ipk.sphere(f"b{sy}_{i}", 0.018, (x, sy * (Wd / 2 - 0.05 + 0.02 + 0.006), 0.1), tr, segs=6, rings=4)
            ipk.smooth(s, 80)
        # central lotus medallion on the top fascia
        d = ipk.lathe(f"med{sy}", [(0, 0), (0.07, 0), (0.07, 0.012), (0.045, 0.025), (0, 0.03)], tr, segs=12,
                      loc=(0, sy * (Wd / 2 - 0.05 + 0.07), 0.47), rot=(-sy * math.pi / 2, 0, 0))
        ipk.smooth(d, 50)
    # soffit: recessed panel line (dark) to read from below
    ipk.box("sof", (L - 0.6, Wd - 0.2, 0.01), (0, 0, -0.005), ac)
    return ipk.finish(v["name"])


def ceiling(v):
    S = sch(v)
    st, tr, ac = S["stone"], S["trim"], S["accent"]
    C = 3.0
    T = 0.25
    # outer frame ring (solid) and stepped coffer, built from four-sided lathe profiles (open at the bottom)
    ipk.box("top", (C, C, 0.08), (0, 0, T - 0.08), st)
    for i, (a, z0) in enumerate(((1.5, 0.0), (1.15, 0.05), (0.85, 0.1))):
        # frame ring: four boxes forming a square frame of width 0.3
        w = 0.32
        for sx in (-1, 1):
            ipk.box(f"fx{i}{sx}", (w, 2 * a, T - 0.08 - z0), (sx * (a - w / 2), 0, z0), st if i != 1 else ac)
            ipk.box(f"fy{i}{sx}", (2 * a - 2 * w, w, T - 0.08 - z0), (0, sx * (a - w / 2), z0), st if i != 1 else ac)
    # carved bead border on the lowest frame inner edge
    for sx in (-1, 1):
        for j in range(12):
            u = -1.1 + j * 0.2
            for (x, y) in ((u, sx * 1.17), (sx * 1.17, u)):
                s = ipk.sphere(f"cb{sx}{j}{x}{y}", 0.03, (x, y, 0.0), tr, segs=6, rings=4)
                ipk.smooth(s, 80)
    # central hanging lotus (inverted) from the coffer
    A.rlathe("ros", [(0, T - 0.08), (0.5, T - 0.08), (0.5, T - 0.1), (0, T - 0.1)], ac, segs=24)
    for o in A.petal_ring("lp", 12, 0.15, T - 0.1, 0.42, 0.2, 165, tr, thick=0.2):
        pass
    for o in A.petal_ring("lp2", 8, 0.08, T - 0.14, 0.3, 0.16, 150, st, thick=0.2, phase=0.5):
        pass
    A.rlathe("bud", [(0, T - 0.1), (0.13, T - 0.1), (0.12, T - 0.25), (0.06, T - 0.36), (0, T - 0.4)], tr, segs=16)
    # corner rosettes in the outer frame
    for sx in (-1, 1):
        for sy in (-1, 1):
            d = ipk.lathe(f"cr{sx}{sy}", [(0, 0), (0.1, 0), (0.1, -0.015), (0.06, -0.03), (0, -0.035)], tr, segs=12,
                          loc=(sx * 1.32, sy * 1.32, 0.0))
            ipk.smooth(d, 50)
    return ipk.finish(v["name"])


def floor(v):
    C = 3.0
    T = 0.12
    if v.get("scheme") == "marble":
        ipk.box("slab", (C - 0.006, C - 0.006, T), (0, 0, 0), "marble", bevel=0.004)
        z = T + 0.002
        # black enamel border band with gold edges
        for sx in (-1, 1):
            ipk.box(f"bx{sx}", (0.12, C - 0.3, 0.004), (sx * (C / 2 - 0.21), 0, T - 0.002), "lacquer_blk")
            ipk.box(f"by{sx}", (C - 0.54, 0.12, 0.004), (0, sx * (C / 2 - 0.21), T - 0.002), "lacquer_blk")
            for e in (-1, 1):
                ipk.box(f"gx{sx}{e}", (0.015, C - 0.3 + 0.03 * (1 + e), 0.005), (sx * (C / 2 - 0.21) + e * 0.068, 0, T - 0.002),
                        "gold")
        # central eight-petal lotus inlay (flat petals) + circle
        n = 8
        for i in range(n):
            a = 2 * math.pi * i / n
            pts = []
            for k in range(13):
                t = k / 12
                w = 0.2 * math.sin(math.pi * t) ** 0.8
                r = 0.18 + 0.55 * t
                pts.append((r, w))
            outline = pts + [(r, -w) for (r, w) in reversed(pts[1:-1])]
            bm_pts = [(r * math.cos(a) - w * math.sin(a), r * math.sin(a) + w * math.cos(a)) for (r, w) in outline]
            # flat petal: extrude a thin polygon in XY (use extrude_profile in XZ then rotate flat)
            ob = ipk.extrude_profile(f"pt{i}", [(x, y) for x, y in bm_pts], 0.004, "lacquer_blk" if i % 2 else "gold",
                                     rot=(math.pi / 2, 0, 0))
            ob.location = (0, 0, T + 0.0)
        A.rlathe("ctr", [(0, T - 0.002), (0.2, T - 0.002), (0.2, T + 0.004), (0, T + 0.004)], "gold", segs=32)
        A.rlathe("ctr2", [(0, T + 0.003), (0.12, T + 0.003), (0.12, T + 0.006), (0, T + 0.006)], "lacquer_blk", segs=32)
        # corner rosettes
        for sx in (-1, 1):
            for sy in (-1, 1):
                A.rlathe(f"cr{sx}{sy}", [(0, T - 0.002), (0.09, T - 0.002), (0.09, T + 0.003), (0, T + 0.003)], "gold",
                         loc=(sx * (C / 2 - 0.21), sy * (C / 2 - 0.21), 0), segs=16)
        del z
    else:
        rng = random.Random(v.get("seed", 7))
        ipk.box("bed", (C - 0.02, C - 0.02, T - 0.06), (0, 0, 0), "sandstone_md")
        rows = 4
        for r in range(rows):
            y0 = -C / 2 + r * C / rows
            x = -C / 2
            k = 0
            while x < C / 2 - 1e-6:
                w = [0.75, 1.0, 0.5, 0.75][(k + r) % 4]
                x1 = min(C / 2, x + w)
                ipk.box(f"p{r}_{k}", (x1 - x - 0.012, C / rows - 0.012, 0.06), ((x + x1) / 2, y0 + C / rows / 2, T - 0.06),
                        rng.choice(["sandstone"] * 4 + ["sandstone_md"] * 3 + ["sandstone_lt"]), bevel=0.008)
                x = x1
                k += 1
    return ipk.finish(v["name"])


B = {}
for scheme, tag in (("sandstone", "Sand"), ("marble", "Marble")):
    nm = " Red-buff sandstone." if scheme == "sandstone" else " White marble, carved-gold dentils and beads."
    B[f"IPK_Arch_Beam_3m_{tag}"] = (beam, {"scheme": scheme, "name": f"IPK_Arch_Beam_3m_{tag}"},
                                    "Carved architrave 3.0 x 0.45 x 0.6 m (base z=0): stepped fascias with dentil and bead courses, lotus medallion, dark soffit panel. Spans two pillars on the 3 m grid; base sits on the bracket tops (4.5 m Kuru pillars, 3.0 m slender)." + nm)
    B[f"IPK_Arch_Ceiling_3m_{tag}"] = (ceiling, {"scheme": scheme, "name": f"IPK_Arch_Ceiling_3m_{tag}"},
                                       "Ceiling panel 3 x 3 m, 0.25 m thick (base z=0): three stepped coffer frames, bead border, corner rosettes, hanging inverted lotus (hangs 0.26 m below the bearing face z=0). Sits on four Beam_3m (z = pillar top + 0.6)." + nm)
B["IPK_Arch_Floor_3m_Marble"] = (floor, {"scheme": "marble", "name": "IPK_Arch_Floor_3m_Marble"},
                                 "Hastinapur sabha floor slab 3 x 3 m, 0.12 m thick: white marble with black-enamel border band edged in gold, gold corner rosettes and a central eight-petal lotus inlay (alternating gold and black petals). Tiles on the 3 m grid.")
B["IPK_Arch_Floor_3m_Sand"] = (floor, {"scheme": "sandstone", "name": "IPK_Arch_Floor_3m_Sand"},
                               "Sandstone paving slab 3 x 3 m, 0.12 m thick: four running-bond courses of dressed slabs in mixed buff tones. Tiles on the 3 m grid.")

if __name__ == "__main__":
    ipk.run_cli(B, HERE)
    if "--no-render" not in sys.argv:
        # ceilings are seen from below: redo their previews looking up
        import subprocess
        names = [n for n in B if "Ceiling" in n]
        if "--only" in sys.argv:
            names = [n for n in names if n in sys.argv[sys.argv.index("--only") + 1].split(",")]
        if names:
            subprocess.run([sys.executable, os.path.join(HERE, "preview_under.py")] + names, check=False)
