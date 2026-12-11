"""Palace sabha throne set: stepped dais, lion-legged simhasana with backrest and chhatra, courtiers'
seats (bhadrasana with back and arms; low asana platform seat), and the dais with throne assembled.

Throne front faces -Y; dais back edge flush at +Y so it can be pushed against a wall.

    python3 gen_throne.py [out_dir] [--only NAME,...] [--no-render]
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import archlib as A  # noqa: E402
import ipk  # noqa: E402


def _shift(objs, dx=0.0, dy=0.0, dz=0.0):
    for o in objs:
        o.location.x += dx
        o.location.y += dy
        o.location.z += dz
    return objs


def _new_objs(before):
    return [o for o in ipk.bpy.context.scene.objects if o.name not in before]


def dais(v, ox=0.0, oy=0.0):
    S = A.SCHEMES[v.get("scheme", "marble")]
    st, tr = S["stone"], S["trim"]
    ac = "lacquer_blk" if v.get("scheme", "marble") == "marble" else "sandstone_dk"
    W0, D0, th = v.get("w", 7.2), v.get("d", 5.4), v.get("tier_h", 0.35)
    tiers = v.get("tiers", 3)
    back = D0 / 2
    z = 0.0
    for i in range(tiers):
        W, D = W0 - 1.2 * i, D0 - 0.6 * i
        cy = back - D / 2
        prof = [(0.5, 0), (0.5, th * 0.15), (0.492, th * 0.2), (0.492, th * 0.8), (0.5, th * 0.86),
                (0.503, th * 0.9), (0.503, th)]
        t = A.plathe(f"tier{i}", [(a, z + h) for a, h in prof], 4, st)
        t.scale = (W, D, 1)
        t.location = (ox, oy + cy, 0)
        # carved riser: alternating inlaid panels and rosettes on the front and the two sides
        n = int(W / 0.6)
        for j in range(n):
            x = ox - W / 2 + (j + 0.5) * W / n
            yf = oy + cy - D * 0.492 - 0.005
            if j % 2 == 0:
                ipk.box(f"pan{i}_{j}", (W / n * 0.62, 0.02, th * 0.42), (x, yf, z + th * 0.29), ac)
            else:
                d = ipk.lathe(f"ros{i}_{j}", [(0, 0), (0.07, 0), (0.07, 0.012), (0.045, 0.025), (0, 0.03)], tr, segs=12,
                              loc=(x, yf, z + th * 0.5), rot=(math.pi / 2, 0, 0))
                ipk.smooth(d, 50)
        nside = int(D / 0.6)
        for sx in (-1, 1):
            for j in range(nside):
                yy = oy + cy - D / 2 + (j + 0.5) * D / nside
                xf = ox + sx * (W * 0.492 + 0.005)
                if j % 2 == 0:
                    ipk.box(f"spn{i}{sx}{j}", (0.02, D / nside * 0.62, th * 0.42), (xf, yy, z + th * 0.29), ac)
        # gilded nosing band on the tread edge
        ipk.box(f"nose{i}", (W * 1.006 + 0.01, 0.04, 0.03), (ox, oy + cy - D * 0.503 - 0.005, z + th - 0.03), tr)
        z += th
    # front stair cheek lions? keep plain: two lotus-bud corner finials at the top tier front corners
    Wt, Dt = W0 - 1.2 * (tiers - 1), D0 - 0.6 * (tiers - 1)
    for sx in (-1, 1):
        A.rlathe(f"cf{sx}", [(0, 0), (0.14, 0), (0.14, 0.06), (0.1, 0.1), (0.13, 0.2), (0.1, 0.32), (0.05, 0.4), (0, 0.45)],
                 tr, loc=(ox + sx * (Wt / 2 - 0.25), oy + back - Dt + 0.25, z), segs=16)
    return z, back - Dt / 2  # top height, top tier centre y


def lion_leg(name, x, y, z0, h, m, head=True, face=-1):
    """Stylised lion leg: paw with toes, turned leg, and a lion head protome on top facing `face` (Y)."""
    paw = ipk.sphere(name + "paw", 0.09, (x, y, z0 + 0.05), m, segs=12, rings=6, scale=(1, 1.15, 0.6))
    ipk.smooth(paw, 80)
    for k in (-1, 0, 1):
        t = ipk.sphere(f"{name}toe{k}", 0.035, (x + k * 0.05, y + face * 0.085, z0 + 0.03), m, segs=8, rings=5)
        ipk.smooth(t, 80)
    A.rlathe(name + "leg", [(0, 0), (0.07, 0), (0.06, h * 0.15), (0.075, h * 0.35), (0.055, h * 0.6), (0.07, h * 0.8),
                            (0.08, h * 0.9), (0.06, h), (0, h)], m, loc=(x, y, z0 + 0.06), segs=16)
    if head:
        zh = z0 + 0.06 + h + 0.08
        hd = ipk.sphere(name + "head", 0.1, (x, y + face * 0.05, zh), m, segs=14, rings=8, scale=(1, 1.1, 1.05))
        ipk.smooth(hd, 80)
        # mane ring (torus facing forward) with curl beads
        ipk.smooth(ipk.torus(name + "mane", 0.12, 0.045, (x, y + face * 0.02, zh), m, segs=20, rsegs=8,
                             rot=(math.pi / 2, 0, 0)), 80)
        for k in range(10):
            a = 2 * math.pi * k / 10
            b = ipk.sphere(f"{name}curl{k}", 0.035, (x + 0.16 * math.cos(a), y + face * 0.0, zh + 0.16 * math.sin(a)), m,
                           segs=8, rings=5)
            ipk.smooth(b, 80)
        ipk.box(name + "snout", (0.09, 0.08, 0.07), (x, y + face * 0.15, zh - 0.06), m, bevel=0.02)
        for sx in (-1, 1):
            e = ipk.sphere(f"{name}eye{sx}", 0.018, (x + sx * 0.04, y + face * 0.135, zh + 0.03), "lacquer_blk", segs=8,
                           rings=5)
            ipk.smooth(e, 80)
            ear = ipk.sphere(f"{name}ear{sx}", 0.03, (x + sx * 0.08, y + face * 0.04, zh + 0.1), m, segs=8, rings=5)
            ipk.smooth(ear, 80)


def simhasana(v, ox=0.0, oy=0.0, oz=0.0, chhatra=True):
    g, enamel = "gold", "lacquer_blk"
    cush = v.get("cushion", "silk_red")
    Wt, Dt, hs = 1.4, 0.95, 0.5
    # four lion legs (heads on the front two)
    for sx in (-1, 1):
        for sy in (-1, 1):
            lion_leg(f"lg{sx}{sy}", ox + sx * (Wt / 2 - 0.1), oy + sy * (Dt / 2 - 0.1), oz, hs - 0.2, g, head=(sy < 0))
    # seat frame: moulded box with enamel panel band
    fr = A.plathe("seat", [(0.5, 0), (0.5, 0.04), (0.48, 0.05), (0.48, 0.13), (0.51, 0.15), (0.51, 0.18)], 4, g)
    fr.scale = (Wt, Dt, 1)
    fr.location = (ox, oy, oz + hs - 0.18 + 0.06)
    ipk.box("seatband", (Wt * 0.9, Dt * 0.97 + 0.002, 0.06), (ox, oy, oz + hs - 0.08), enamel)
    for j in range(7):
        x = ox - Wt * 0.39 + j * Wt * 0.13
        s = ipk.sphere(f"gem{j}", 0.022, (x, oy - Dt * 0.485 - 0.01, oz + hs - 0.05), "ruby" if j % 2 else g, segs=8, rings=5)
        ipk.smooth(s, 80)
    # cushion and bolster
    c = ipk.box("cushion", (Wt * 0.92, Dt * 0.88, 0.12), (ox, oy - 0.02, oz + hs + 0.06), cush, bevel=0.04)
    del c
    bol = ipk.cyl("bolster", 0.11, Wt * 0.86, (ox - Wt * 0.43, oy + Dt * 0.3, oz + hs + 0.28), cush, segs=16,
                  rot=(0, math.pi / 2, 0))
    ipk.smooth(bol, 60)
    for sx in (-1, 1):
        ipk.smooth(ipk.torus(f"bcap{sx}", 0.09, 0.025, (ox + sx * Wt * 0.43, oy + Dt * 0.3, oz + hs + 0.28), g, segs=16,
                             rsegs=6, rot=(0, math.pi / 2, 0)), 80)
    # armrests with scroll ends
    for sx in (-1, 1):
        x = ox + sx * (Wt / 2 - 0.05)
        ipk.box(f"arm{sx}", (0.1, Dt * 0.8, 0.08), (x, oy + 0.02, oz + hs + 0.3), g, bevel=0.02)
        ipk.box(f"armp{sx}", (0.08, 0.08, 0.3), (x, oy - Dt * 0.35, oz + hs), g, bevel=0.015)
        A.spiral_tube(f"scroll{sx}", x, oz + hs + 0.3, oy - Dt * 0.42, 0.09, turns=1.8, r_tube=0.025, material=g, flip=sx)
        ipk.box(f"armb{sx}", (0.1, 0.12, 0.32), (x, oy + Dt * 0.4, oz + hs), g, bevel=0.015)
    # backrest: horseshoe-topped panel, gold frame with black enamel field and a gold sun halo
    bw, bh = Wt * 0.95, 1.25
    yb = oy + Dt / 2 - 0.06
    zb = oz + hs + 0.06
    over = math.radians(20)
    R = bw / 2

    def outline(scale, inset):
        pts = [(-R * scale, 0 + inset), (R * scale, 0 + inset)]
        cz = bh - R
        for i in range(25):
            t = -over + (math.pi + 2 * over) * i / 24
            pts.append(((R * scale) * math.cos(t) / math.cos(over), cz + (R * scale) * math.sin(t) / math.cos(over)))
        return [(x, z) for x, z in pts]

    o1 = outline(1.0, 0.0)
    ipk.extrude_profile("back", [(x, z + zb) for x, z in o1], 0.1, g, loc=(ox, yb, 0))
    o2 = outline(0.82, 0.08)
    ipk.extrude_profile("backin", [(x, z + zb) for x, z in o2], 0.12, enamel, loc=(ox, yb - 0.005, 0))
    # halo disc with rays
    cz = zb + bh - R
    ipk.smooth(ipk.torus("halo", 0.3, 0.025, (ox, yb - 0.08, cz), g, segs=32, rsegs=6, rot=(math.pi / 2, 0, 0)), 80)
    h = ipk.cyl("halod", 0.14, 0.04, (ox, yb - 0.06, cz), g, segs=24, rot=(math.pi / 2, 0, 0))
    ipk.smooth(h, 40)
    for i in range(16):
        a = 2 * math.pi * i / 16
        ipk.box(f"ray{i}", (0.02, 0.02, 0.12), (ox + 0.2 * math.sin(a), yb - 0.08, cz + 0.2 * math.cos(a) - 0.06), g,
                rot=(0, a, 0))
    # crest: makara-like scrolls and kalash on top of the backrest
    ztop = zb + bh - R + R / math.cos(over)
    A.kalash("crest", ox, yb, ztop - 0.02, 0.4, g)
    for sx in (-1, 1):
        A.spiral_tube(f"crs{sx}", ox + sx * 0.25, ztop - 0.12, yb - 0.06, 0.1, turns=1.7, r_tube=0.02, material=g, flip=-sx)
    # bead rim around the backrest edge
    for i in range(25):
        t = -over + (math.pi + 2 * over) * i / 24
        s = ipk.sphere(f"rimb{i}", 0.025, (ox + R / math.cos(over) * math.cos(t) * 1.0, yb - 0.055,
                                            zb + bh - R + R / math.cos(over) * math.sin(t)), g, segs=8, rings=5)
        ipk.smooth(s, 80)
    if chhatra:
        # chhatra: staff behind the backrest carrying a domed parasol with fringe and finial
        ys = yb + 0.12
        ipk.smooth(ipk.cyl("staff", 0.035, 3.3, (ox, ys, oz), g, segs=12), 50)
        top = oz + 3.3
        rr = 0.9
        A.rlathe("parasol", [(0, top - 0.02), (rr, top - 0.02), (rr * 0.98, top + 0.04), (rr * 0.8, top + 0.16),
                             (rr * 0.5, top + 0.27), (rr * 0.2, top + 0.32), (0, top + 0.33)], v.get("chhatra_cloth", "silk_white"),
                 loc=(ox, ys, 0), segs=32)
        ipk.smooth(ipk.torus("prim", rr, 0.025, (ox, ys, top - 0.01), g, segs=40, rsegs=6), 80)
        ipk.smooth(ipk.torus("pband", rr * 0.6, 0.02, (ox, ys, top + 0.22), g, segs=32, rsegs=6), 80)
        for i in range(24):
            a = 2 * math.pi * i / 24
            px, py = ox + rr * math.cos(a), ys + rr * math.sin(a)
            ipk.cyl(f"tas{i}", 0.006, 0.12, (px, py, top - 0.13), g, segs=4)
            p = ipk.sphere(f"pearl{i}", 0.025, (px, py, top - 0.15), "shell" if i % 2 else g, segs=8, rings=5)
            ipk.smooth(p, 80)
        A.kalash("pfin", ox, ys, top + 0.32, 0.35, g)
        # valance skirt hanging under the rim
        A.rlathe("valance", [(rr * 0.99, top - 0.02), (rr * 0.99, top - 0.1), (rr * 0.97, top - 0.1), (rr * 0.97, top - 0.02)],
                 v.get("valance", "silk_red"), loc=(ox, ys, 0), segs=32)


def build_dais(v):
    dais(v)
    return ipk.finish(v["name"])


def build_throne(v):
    simhasana(v)
    return ipk.finish(v["name"])


def build_assembled(v):
    ztop, ytop = dais(v)
    simhasana(v, 0.0, ytop + 0.4, ztop)
    # two courtier asanas flanking on the lowest tier front
    return ipk.finish(v["name"])


def bhadrasana(v):
    """Courtier's seat with low back and arm rails: carved teak frame, turned legs, gold caps, cushion."""
    wd, gd = v.get("wood", "teak"), v.get("trim", "gold")
    W, D, hs = 0.8, 0.7, 0.42
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (W / 2 - 0.05), sy * (D / 2 - 0.05)
            A.rlathe(f"leg{sx}{sy}", [(0, 0), (0.045, 0), (0.035, 0.05), (0.05, 0.12), (0.03, 0.22), (0.045, 0.3),
                                      (0.035, hs - 0.06), (0, hs - 0.06)], wd, loc=(x, y, 0), segs=12)
            ipk.smooth(ipk.torus(f"lc{sx}{sy}", 0.04, 0.012, (x, y, 0.3), gd, segs=12, rsegs=5), 80)
    fr = A.plathe("frame", [(0.5, hs - 0.08), (0.5, hs - 0.02), (0.52, hs - 0.01), (0.52, hs)], 4, wd)
    fr.scale = (W, D, 1)
    ipk.box("apron", (W * 0.96, D * 0.96, 0.08), (0, 0, hs - 0.16), wd)
    for j in range(5):
        s = ipk.sphere(f"boss{j}", 0.018, (-W * 0.32 + j * W * 0.16, -D * 0.48 - 0.005, hs - 0.12), gd, segs=8, rings=5)
        ipk.smooth(s, 80)
    ipk.box("cushion", (W * 0.9, D * 0.88, 0.09), (0, -0.01, hs), v.get("cushion", "silk_saffron"), bevel=0.03)
    if v.get("back", True):
        for sx in (-1, 1):
            # arm rails on turned spindles
            for yy in (-D / 2 + 0.08, D / 2 - 0.08):
                A.rlathe(f"sp{sx}{yy}", [(0, 0), (0.025, 0), (0.03, 0.08), (0.02, 0.16), (0.025, 0.22), (0, 0.22)], wd,
                         loc=(sx * (W / 2 - 0.05), yy, hs), segs=10)
            ipk.box(f"rail{sx}", (0.07, D * 0.92, 0.05), (sx * (W / 2 - 0.05), 0, hs + 0.22), wd, bevel=0.012)
            A.kalash(f"rk{sx}", sx * (W / 2 - 0.05), -D / 2 + 0.06, hs + 0.27, 0.12, gd)
        # back panel with a small lattice and horseshoe crest
        ipk.box("bpanel", (W * 0.9, 0.05, 0.42), (0, D / 2 - 0.04, hs + 0.06), wd, bevel=0.01)
        for j in range(4):
            ipk.box(f"bl{j}", (0.02, 0.06, 0.3), (-W * 0.27 + j * W * 0.18, D / 2 - 0.07, hs + 0.12), gd)
        crest = []
        for i in range(17):
            t = math.radians(-15) + math.radians(210) * i / 16
            crest.append((0.22 * math.cos(t), hs + 0.48 + 0.22 * math.sin(t)))
        ipk.extrude_profile("crest", crest, 0.044, wd, loc=(0, D / 2 - 0.037, 0))
        ipk.smooth(ipk.torus("crr", 0.14, 0.015, (0, D / 2 - 0.07, hs + 0.5), gd, segs=20, rsegs=5, rot=(math.pi / 2, 0, 0)), 80)
    return ipk.finish(v["name"])


def asana(v):
    """Low platform seat: square carved top on six short turned legs, cushion and bolster."""
    wd, gd = v.get("wood", "teak_dark"), "gold"
    W, D, hs = 1.1, 0.8, 0.22
    for sx in (-1, 0, 1):
        for sy in (-1, 1):
            A.rlathe(f"leg{sx}{sy}", [(0, 0), (0.04, 0), (0.05, 0.05), (0.03, 0.1), (0.04, hs - 0.06), (0, hs - 0.06)], wd,
                     loc=(sx * (W / 2 - 0.06), sy * (D / 2 - 0.06), 0), segs=12)
    fr = A.plathe("top", [(0.5, hs - 0.07), (0.5, hs - 0.02), (0.51, hs - 0.01), (0.51, hs)], 4, wd)
    fr.scale = (W, D, 1)
    for sx in (-1, 1):
        ipk.box(f"inl{sx}", (W * 0.4, 0.01, 0.025), (sx * W * 0.23, -D * 0.5 - 0.003, hs - 0.05), gd)
    ipk.box("mat", (W * 0.94, D * 0.92, 0.08), (0, 0, hs), v.get("cushion", "silk_green"), bevel=0.03)
    b = ipk.cyl("bolster", 0.1, W * 0.88, (-W * 0.44, D * 0.32, hs + 0.17), v.get("bolster", "silk_saffron"), segs=16,
                rot=(0, math.pi / 2, 0))
    ipk.smooth(b, 60)
    for sx in (-1, 1):
        ipk.smooth(ipk.torus(f"bc{sx}", 0.08, 0.02, (sx * W * 0.44, D * 0.32, hs + 0.17), gd, segs=14, rsegs=5,
                             rot=(0, math.pi / 2, 0)), 80)
    return ipk.finish(v["name"])


B = {
    "IPK_Arch_SabhaDais_Marble": (build_dais, {"scheme": "marble", "name": "IPK_Arch_SabhaDais_Marble"},
                                  "Three-tier throne dais 7.2 x 5.4 m, 1.05 m high, 0.6 m treads front and sides, back flush; carved risers with inlay panels and gold rosettes, gilded nosings, lotus-bud corner finials. White marble."),
    "IPK_Arch_SabhaDais_Sand": (build_dais, {"scheme": "sandstone", "name": "IPK_Arch_SabhaDais_Sand", "tiers": 2, "w": 6.0, "d": 4.8},
                                "Two-tier dais 6.0 x 4.8 m in Kuru sandstone (lesser court / council hall)."),
    "IPK_Arch_Simhasana_Gold": (build_throne, {"name": "IPK_Arch_Simhasana_Gold"},
                                "Lion-legged throne: four turned legs with lion paws, lion-head protomes on the front legs, gold seat frame with black-enamel band and rubies, red silk cushion and bolster, scroll armrests, horseshoe backrest with enamel field and gold sun halo, chhatra parasol on a staff (3.6 m high overall)."),
    "IPK_Arch_ThroneDais_Assembled": (build_assembled, {"scheme": "marble", "name": "IPK_Arch_ThroneDais_Assembled"},
                                      "Marble three-tier dais with the gold simhasana and chhatra placed at the back of the top tier, ready to drop into the sabha."),
    "IPK_Arch_Bhadrasana_Teak": (bhadrasana, {"name": "IPK_Arch_Bhadrasana_Teak"},
                                 "Courtier's bhadrasana: teak frame with turned legs and gold rings, saffron cushion, arm rails with kalash caps, low lattice back with horseshoe crest. Seat 0.42 m."),
    "IPK_Arch_Asana_Low": (asana, {"name": "IPK_Arch_Asana_Low"},
                           "Low courtier asana (dice-hall / assembly seat): dark teak platform on six turned legs, gold inlay, green silk mat, saffron bolster. Seat 0.3 m."),
}

if __name__ == "__main__":
    ipk.run_cli(B, HERE)
