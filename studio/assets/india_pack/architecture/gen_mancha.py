"""Swayamvara spectator galleries (mancha): tiered seating for the assembled kings around Drupada's arena.

  Mancha_Gallery_Sand    6.0 m module (X), 4.5 m deep, three 0.75 m tiers rising toward +Y (arena side -Y):
                         carved sandstone tier fronts with panels and rosettes, gilt front rail on turned
                         balusters, silk seat cushions and bolsters, gilt poles carrying a red silk canopy with a
                         saffron border with a scalloped valance. Modules tile along X.
  Mancha_Gallery_Marble  same in white marble and gold with a white canopy bordered in green (Kuru / Hastinapur stands).

    python3 gen_mancha.py [out_dir] [--only NAME,...] [--no-render]
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import archlib as A  # noqa: E402
import ipk  # noqa: E402


def gallery(v):
    S = A.SCHEMES[v.get("scheme", "sandstone")]
    st, tr, ac = S["stone"], S["trim"], S["accent"]
    gold = "gold"
    c1, c2 = v.get("cloth", ("silk_red", "silk_saffron"))
    cush = v.get("cushion", "silk_red")
    L, TD, TR, NT = 6.0, 1.5, 0.75, 3
    y0 = -TD * NT / 2
    for k in range(NT):
        h = TR * (k + 1)
        yk = y0 + TD * k
        ipk.box(f"tier{k}", (L, TD, h), (0, yk + TD / 2, 0), st)
        # front fascia: cornice lip and panel band with rosettes
        ipk.box(f"lip{k}", (L, 0.08, 0.06), (0, yk - 0.03, h - 0.06), tr if tr == "gold" else st)
        n = 10
        for j in range(n):
            x = -L / 2 + (j + 0.5) * L / n
            ipk.box(f"pn{k}_{j}", (L / n * 0.7, 0.02, TR * 0.45), (x, yk - 0.01, h - TR * 0.78), ac)
            d = ipk.lathe(f"ro{k}_{j}", [(0, 0), (0.06, 0), (0.06, 0.012), (0.035, 0.022), (0, 0.026)], tr, segs=12,
                          loc=(x, yk - 0.02, h - TR * 0.55), rot=(math.pi / 2, 0, 0))
            ipk.smooth(d, 50)
        # seat cushion (long mattress) and round bolster against the riser behind
        ipk.box(f"cu{k}", (L - 0.3, 0.8, 0.12), (0, yk + 0.55, h), cush, bevel=0.04)
        if k < NT - 1:
            b = ipk.cyl(f"bo{k}", 0.12, L - 0.4, (-(L - 0.4) / 2, yk + TD - 0.16, h + 0.12), cush, segs=14,
                        rot=(0, math.pi / 2, 0))
            ipk.smooth(b, 60)
    # top-tier back screen with small merlon-like lotus buds
    zt = TR * NT
    ipk.box("back", (L, 0.2, 0.9), (0, -y0 - 0.1, zt), st)
    ipk.box("backc", (L, 0.26, 0.06), (0, -y0 - 0.1, zt + 0.9), tr if tr == "gold" else st)
    b = ipk.cyl("bo_top", 0.12, L - 0.4, (-(L - 0.4) / 2, -y0 - 0.36, zt + 0.12), cush, segs=14, rot=(0, math.pi / 2, 0))
    ipk.smooth(b, 60)
    # front rail on turned balusters along the lowest tier edge
    zr = TR
    for i in range(13):
        x = -L / 2 + 0.15 + i * (L - 0.3) / 12
        A.rlathe(f"bl{i}", [(0, 0), (0.05, 0), (0.05, 0.04), (0.03, 0.07), (0.045, 0.2), (0.03, 0.34), (0.04, 0.4),
                            (0, 0.4)], st if tr != "gold" else gold, loc=(x, y0 + 0.08, zr), segs=10)
    ipk.box("rail", (L, 0.1, 0.07), (0, y0 + 0.08, zr + 0.4), gold, bevel=0.015)
    # poles: front row on the lowest tier, back row behind the top tier
    H = 5.2
    poles = [(x, y0 + 0.08, TR) for x in (-L / 2 + 0.1, 0.0, L / 2 - 0.1)] + \
            [(x, -y0 + 0.12, 0.0) for x in (-L / 2 + 0.1, 0.0, L / 2 - 0.1)]
    for i, (x, y, z) in enumerate(poles):
        top = H if y < 0 else H + 1.0
        A.rlathe(f"po{i}", [(0, z), (0.09, z), (0.09, z + 0.12), (0.06, z + 0.2), (0.05, top - 0.15), (0.07, top - 0.1),
                            (0.05, top), (0, top)], gold, loc=(x, y, 0), segs=12)
        A.kalash(f"pk{i}", x, y, top, 0.32, gold)
    # silk canopy sloping from the back poles down to the front poles
    zf, zb = H - 0.05, H + 0.95
    yf, yb = y0 - 0.25, -y0 + 0.2
    run = yb - yf
    ang = math.atan2(zb - zf, run)
    Lc = math.hypot(run, zb - zf)
    def slab(name, x, w, v0, v1, th, m, lift=0.0):
        """Panel lying in the awning plane from fraction v0 to v1 of its slope length."""
        ob = ipk.box(name, (w, Lc * (v1 - v0), th), (0, 0, 0), m)
        vm = (v0 + v1) / 2
        ob.location = (x, yf + run * vm + math.sin(ang) * lift * 0, zf + (zb - zf) * vm - 0.015 + lift)
        ob.rotation_euler = (ang, 0, 0)
        return ob
    W = L + 0.4
    slab("aw", 0, W, 0, 1, 0.03, c1)                                   # plain silk vitana
    slab("awb", 0, W, 0.0, 0.1, 0.012, c2, lift=0.03)                  # broad border at the front edge
    for sx in (-1, 1):
        slab(f"aws{sx}", sx * (W / 2 - 0.15), 0.3, 0.1, 1.0, 0.012, c2, lift=0.03)
    slab("awg", 0, W, 0.105, 0.12, 0.012, "gold", lift=0.035)        # gold line inside the border
    for i in range(5):                                               # gold lotus roundels on the cloth
        x = -W / 2 + (i + 0.5) * W / 5
        ipk.cyl(f"awr{i}", 0.2, 0.012, (x, yf + run * 0.5, zf + (zb - zf) * 0.5 + 0.02), "gold", segs=20,
                rot=(ang, 0, 0))
    # scalloped valance along the front edge
    n = 16
    pts = [(-(L + 0.4) / 2, 0.0)]
    for i in range(n):
        x0 = -(L + 0.4) / 2 + (L + 0.4) * i / n
        for s in range(1, 7):
            t = s / 6
            pts.append((x0 + (L + 0.4) / n * t, -0.3 + 0.12 * (2 * abs(t - 0.5)) ** 0.7))
    pts[-1] = ((L + 0.4) / 2, -0.18)
    pts.append(((L + 0.4) / 2, 0.0))
    ipk.extrude_profile("val", pts, 0.02, c2, loc=(0, yf + 0.01, zf - 0.02))
    ipk.box("valb", (L + 0.4, 0.04, 0.06), (0, yf + 0.01, zf - 0.06), gold)
    # ridge bar at the back
    ipk.box("rb", (L + 0.4, 0.08, 0.08), (0, yb, zb - 0.05), gold)
    return ipk.finish(v["name"])


B = {
    "IPK_Arch_Mancha_Gallery_Sand": (gallery, {"scheme": "sandstone", "name": "IPK_Arch_Mancha_Gallery_Sand"},
                                     "Swayamvara spectator gallery (mancha) module 6.0 x 4.5 m: three 0.75 m sandstone tiers rising toward +Y (arena on the -Y side) with carved panel-and-rosette fronts, gilt rail on turned balusters, red silk cushions and bolsters, gilt poles with kalash tops carrying a red silk canopy with a saffron border, gold line and roundels, with a scalloped valance. Tiles along X."),
    "IPK_Arch_Mancha_Gallery_Marble": (gallery, {"scheme": "marble", "name": "IPK_Arch_Mancha_Gallery_Marble",
                                                 "cloth": ("silk_white", "silk_green"), "cushion": "silk_green"},
                                       "Marble-and-gold version of the mancha gallery with green silk cushions and a white silk canopy bordered in green."),
}

if __name__ == "__main__":
    ipk.run_cli(B, HERE)
