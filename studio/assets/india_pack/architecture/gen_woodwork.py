"""Carved woodwork: pierced jali screen panels (three patterns) and a carved door frame (dvara)
with stepped bands, bead courses, lintel medallion, threshold and moonstone.

Jali panels: 1.2 m wide, 2.3 m tall to the crest, 0.12 m deep frame, base at z=0, panel in the XZ
plane facing -Y. Door frame: 1.2 x 2.25 m clear opening, front toward -Y.

    python3 gen_woodwork.py [out_dir] [--only NAME,...] [--no-render]
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import archlib as A  # noqa: E402
import ipk  # noqa: E402


def hole_diamond(t):
    return 0.8 / (abs(math.cos(t)) + abs(math.sin(t)))


def hole_lotus(t):
    return 0.56 + 0.28 * math.cos(4 * t) ** 2 * (1 if math.cos(4 * t) > 0 else 0.4)


def hole_star(t):
    k = int(round(t * 16 / (2 * math.pi)))
    return 0.86 if k % 2 == 0 else 0.4


def hole_rosette(t):
    return 0.5 + 0.4 * abs(math.cos(3 * t))


PATTERNS = {"rosette": (hole_rosette, 0.2, 36), "geometric": (hole_diamond, 0.12, 16), "lotus": (hole_lotus, 0.15, 32), "star": (hole_star, 0.13, 16)}


def jali(v):
    wd, tr = v.get("wood", "teak"), v.get("trim", "teak_dark")
    W, H = 1.2, 2.1
    fw = 0.1            # frame width
    fd = 0.12           # frame depth
    fn, cell, n = PATTERNS[v["pattern"]]
    iw, ih = W - 2 * fw, H - 2 * fw - 0.1
    nx = max(1, round(iw / cell))
    nz = max(1, round(ih / cell))
    A.pattern_panel("lattice", iw, ih, cell, fn, 0.05, wd, n=n, loc=(0, 0, fw + 0.1))
    # stiles and rails, with an inner moulded fillet
    ipk.box("rail_b", (W, fd, fw + 0.1), (0, 0, 0), wd, bevel=0.012)
    ipk.box("rail_t", (W, fd, fw), (0, 0, H - fw), wd, bevel=0.012)
    for sx in (-1, 1):
        ipk.box(f"stile{sx}", (fw, fd, H - 2 * fw - 0.1), (sx * (W - fw) / 2, 0, fw + 0.1), wd, bevel=0.012)
    for sy in (-1, 1):
        y = sy * (fd / 2 - 0.01)
        ipk.box(f"fil_b{sy}", (iw, 0.03, 0.03), (0, y + sy * 0.005, fw + 0.085), tr)
        ipk.box(f"fil_t{sy}", (iw, 0.03, 0.03), (0, y + sy * 0.005, H - fw - 0.015), tr)
        for sx in (-1, 1):
            ipk.box(f"fil_s{sx}{sy}", (0.03, 0.03, ih), (sx * (iw / 2 + 0.015), y + sy * 0.005, fw + 0.1), tr)
    # bead course on the bottom rail front
    for j in range(9):
        s = ipk.sphere(f"bead{j}", 0.02, (-0.4 + j * 0.1, -fd / 2 - 0.008, 0.1), tr, segs=8, rings=5)
        ipk.smooth(s, 80)
    # crest: horseshoe cresting with a lotus boss and finial
    over = math.radians(18)
    R = 0.34
    crest = [(R * math.cos(-over + (math.pi + 2 * over) * i / 20) / math.cos(over),
              H + R * math.tan(over) + R * math.sin(-over + (math.pi + 2 * over) * i / 20) / math.cos(over) - 0.02)
             for i in range(21)]
    crest = [(R, H - 0.02)] + crest + [(-R, H - 0.02)]
    clean = []
    for p in crest:
        if not clean or abs(p[0] - clean[-1][0]) + abs(p[1] - clean[-1][1]) > 1e-4:
            clean.append(p)
    ipk.extrude_profile("crest", clean, 0.08, wd)
    d = ipk.lathe("boss", [(0, 0), (0.13, 0), (0.13, 0.015), (0.09, 0.03), (0.04, 0.045), (0, 0.05)], tr, segs=16,
                  loc=(0, -0.04, H + 0.16), rot=(math.pi / 2, 0, 0))
    ipk.smooth(d, 50)
    A.kalash("fin", 0, 0, H + 0.36 + R * 0.25, 0.22, tr)
    return ipk.finish(v["name"])


def door_frame(v):
    S = v.get("scheme", "teak")
    if S == "teak":
        wd, tr, bd = "teak", "brass", "teak_dark"
    else:
        wd, tr, bd = "sandstone", "sandstone_lt", "sandstone_dk"
    OW, OH = 1.2, 2.25
    sill = 0.15
    # stepped bands (sakhas): (width, depth, material)
    bands = [(0.12, 0.42, wd), (0.12, 0.36, bd), (0.14, 0.3, wd), (0.1, 0.24, bd)]
    x = OW / 2
    ztop = OH + sill
    for k, (w, dpt, m) in enumerate(bands):
        for sx in (-1, 1):
            ipk.box(f"jamb{k}{sx}", (w, dpt, ztop - sill), (sx * (x + w / 2), dpt / 2 - 0.21, sill), m, bevel=0.008)
        ipk.box(f"lint{k}", (2 * (x + w), dpt, w), (0, dpt / 2 - 0.21, ztop), m, bevel=0.008)
        # bead course down the 2nd band, lotus-petal rosettes down the 3rd
        if k == 1:
            for sx in (-1, 1):
                for j in range(int((ztop - sill) / 0.09)):
                    s = ipk.sphere(f"bd{sx}{j}", 0.028, (sx * (x + w / 2), -0.21 - 0.012, sill + 0.05 + j * 0.09), tr,
                                   segs=8, rings=5)
                    ipk.smooth(s, 80)
        if k == 2:
            for sx in (-1, 1):
                for j in range(int((ztop - sill) / 0.28)):
                    d = ipk.lathe(f"ro{sx}{j}", [(0, 0), (0.055, 0), (0.055, 0.01), (0.035, 0.02), (0, 0.025)], tr, segs=10,
                                  loc=(sx * (x + w / 2), -0.21 + 0.06 - 0.0, sill + 0.14 + j * 0.28), rot=(math.pi / 2, 0, 0))
                    ipk.smooth(d, 50)
        x += w
        ztop += w if k < len(bands) - 1 else 0
    outer = x
    # projecting lintel cornice with block ends and central medallion
    zl = OH + sill + sum(b[0] for b in bands[:-1]) + bands[-1][0]
    A.plathe("cornice", [(0.5, zl), (0.52, zl + 0.04), (0.52, zl + 0.16), (0.56, zl + 0.2), (0.56, zl + 0.26)], 4, wd).scale = (
        2 * outer + 0.3, 0.5, 1)
    for sx in (-1, 1):
        ipk.box(f"lend{sx}", (0.22, 0.4, 0.42), (sx * (outer + 0.04), -0.0, zl - 0.2), wd, bevel=0.015)
        A.spiral_tube(f"vol{sx}", sx * (outer + 0.04), zl - 0.02, -0.21, 0.09, turns=1.8, r_tube=0.018, material=tr, flip=sx)
    ipk.box("lalata", (0.4, 0.06, 0.34), (0, -0.21 - 0.03, OH + sill + 0.03), wd, bevel=0.012)
    m = ipk.lathe("lmed", [(0, 0), (0.12, 0), (0.12, 0.02), (0.08, 0.04), (0.035, 0.055), (0, 0.06)], tr, segs=16,
                  loc=(0, -0.27, OH + sill + 0.2), rot=(math.pi / 2, 0, 0))
    ipk.smooth(m, 50)
    # crest of five kalash on the cornice
    for j in range(5):
        A.kalash(f"ck{j}", -outer + 0.1 + j * (2 * outer - 0.2) / 4, 0, zl + 0.26, 0.28 if j != 2 else 0.4, tr)
    # threshold (udumbara) with a raised sill and a half-moon step (chandrashila) in front
    ipk.box("sill", (2 * outer + 0.1, 0.5, sill), (0, 0.0, 0), wd if S != "teak" else "teak_dark", bevel=0.01)
    moon = [(0.75 * math.cos(math.pi * i / 24), 0.75 * math.sin(math.pi * i / 24)) for i in range(25)]
    ipk.extrude_profile("moon", moon, 0.08, "sandstone_lt" if S == "teak" else "sandstone", loc=(0, -0.25, 0),
                        rot=(math.pi / 2, 0, 0)).location = (0, -0.25, 0.04)
    for k, r in enumerate((0.62, 0.45)):
        arc = [(r * math.cos(math.pi * i / 20), -0.25 - r * math.sin(math.pi * i / 20), 0.085) for i in range(21)]
        ipk.smooth(ipk.tube(f"moonr{k}", arc, 0.02, "sandstone" if S == "teak" else "sandstone_dk", segs=6), 80)
    # pot-of-plenty bases at the jamb feet
    for sx in (-1, 1):
        A.rlathe(f"pg{sx}", [(0, 0), (0.1, 0), (0.15, 0.08), (0.15, 0.14), (0.1, 0.2), (0.12, 0.24), (0, 0.24)], tr,
                 loc=(sx * (OW / 2 + 0.06), -0.25, sill), segs=16)
    if v.get("leaves"):
        for sx in (-1, 1):
            lw = OW / 2 - 0.01
            ang = math.radians(70)
            leaf = ipk.box(f"leaf{sx}", (lw, 0.06, OH - 0.02), (0, 0, 0), "teak", bevel=0.006)
            hx = sx * (OW / 2)
            leaf.location = (hx - sx * lw / 2 * math.cos(ang), 0.05 + lw / 2 * math.sin(ang), sill + 0.01)
            leaf.rotation_euler = (0, 0, -sx * ang)
    return ipk.finish(v["name"])


B = {
    "IPK_Arch_Jali_Geometric": (jali, {"name": "IPK_Arch_Jali_Geometric", "pattern": "geometric"},
                                "Carved teak jali screen 1.2 x 2.1 m (+ horseshoe crest): pierced diagonal lattice (diamond piercings), moulded frame with dark fillets, bead course, lotus boss and finial."),
    "IPK_Arch_Jali_LotusGrid": (jali, {"name": "IPK_Arch_Jali_LotusGrid", "pattern": "lotus"},
                                "Teak jali screen with a lotus grid (four-lobed piercings leaving rosette bars)."),
    "IPK_Arch_Jali_Star": (jali, {"name": "IPK_Arch_Jali_Star", "pattern": "star", "wood": "sal_wood"},
                           "Sal-wood jali screen with eight-point star piercings."),
    "IPK_Arch_Jali_Rosette_Marble": (jali, {"name": "IPK_Arch_Jali_Rosette_Marble", "pattern": "rosette", "wood": "marble",
                                             "trim": "gold"},
                                     "White marble stone jali screen for Hastinapur palace windows and terraces: six-lobed rosette piercings on a 0.2 m grid, gold fillets, boss and finial. Same 1.2 x 2.1 m frame as the teak screens."),
    "IPK_Arch_DoorFrame_Teak": (door_frame, {"name": "IPK_Arch_DoorFrame_Teak", "scheme": "teak", "leaves": True},
                                "Carved teak door frame (dvara): four stepped bands with bead and rosette courses, lintel medallion, projecting cornice with volute ends and kalash crest, pot bases, threshold and half-moon step; two plank leaves standing open. Opening 1.2 x 2.25 m."),
    "IPK_Arch_DoorFrame_Sand": (door_frame, {"name": "IPK_Arch_DoorFrame_Sand", "scheme": "sand"},
                                "Same carved doorway in sandstone (shrine / palace stone doorway), no leaves."),
}

if __name__ == "__main__":
    ipk.run_cli(B, HERE)
