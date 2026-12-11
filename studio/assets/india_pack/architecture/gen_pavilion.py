"""Panchala swayamvara pavilion (mandapa): raised moulded square platform with front and back stairs,
16 pillars on the perimeter of a 5 x 5 grid of 3 m bays (12 m clear centre, no interior pillars),
ring beam, coffered ceiling with a lotus rosette, four-tier pyramidal roof with eaves, bell top,
amalaka and kalash. Origin at the platform centre, ground level; front stair toward -Y.

Pieces: full pavilion (sandstone, Panchala), full pavilion (marble + gold, Hastinapur), roof-only
module (same footprint, sits on any 4.5 m pillars at z = platform + 4.5).

    python3 gen_pavilion.py [out_dir] [--only NAME,...] [--no-render]
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import archlib as A  # noqa: E402
import ipk  # noqa: E402

BAY = 3.0
N = 5            # grid points per side (4 bays)
HALF = BAY * (N - 1) / 2   # 6.0: pillar centre line half-width
PH = 4.5         # pillar height (top of bracket)
PLAT = 1.2       # platform height


def mandapa_pillar(st, tr, z0=0.0):
    """Medium-detail pillar (~1.5k tris): moulded base, square->octagon->16 shaft, pot capital with
    drooping leaves, abacus, cross bracket. Top of bracket at z0 + PH."""
    parts = []
    parts.append(A.moulded_plinth("pp", 0.78, 0.45, st, loc=(0, 0, z0)))
    a = 0.24
    parts.append(A.plathe("ps", [(a, 0.45), (a, 1.45), (a * 1.08, 1.47), (a * 1.08, 1.55), (a, 1.57), (a, 1.62)],
                          4, st, loc=(0, 0, z0)))
    parts.append(A.plathe("po", [(a * 0.97, 1.62), (a * 0.93, 1.68), (a * 0.93, 2.9), (a * 1.0, 2.94), (a * 1.0, 3.0)],
                          8, st, loc=(0, 0, z0)))
    parts.append(A.plathe("p16", [(a * 0.9, 3.0), (a * 0.88, 3.04), (a * 0.88, 3.3), (a * 0.95, 3.34)], 16, st,
                          loc=(0, 0, z0)))
    parts.append(A.rlathe("pot", [(0, 3.34), (0.2, 3.34), (0.29, 3.45), (0.31, 3.55), (0.24, 3.65), (0.2, 3.7),
                                  (0.25, 3.74), (0.25, 3.78), (0, 3.78)], st, loc=(0, 0, z0), segs=20))
    for o in A.petal_ring("pl", 10, 0.27, 3.77, 0.26, 0.13, 160, tr, thick=0.35, segs=6):
        o.location.z += z0
        parts.append(o)
    parts.append(A.plathe("pa", [(0.29, 3.78), (0.32, 3.8), (0.32, 3.92), (0.3, 3.95)], 4, st, loc=(0, 0, z0)))
    for o in A.cross_bracket("pb", 0.75, PH - 3.95, 0.32, 3.95, st, rolls=2, base_w=0.3):
        o.location.z += z0
        parts.append(o)
    return ipk.finish("tmp_pillar", parts)


def platform(st, tr, ac, stairs=(-1, 1)):
    W = 2 * HALF + 2.2   # 14.2 m
    A.moulded_plinth("plat", W, PLAT, st)
    # dentil course under the top band and a band of inlaid panels on the kumuda
    A.dentils("pd", W / 2 * 0.96 + 0.01, PLAT * 0.62, 0.08, 28, 0.035, tr)
    # stairs: 4 risers of 0.3, 3.0 wide, with parapet cheeks capped by kalash
    for sy in stairs:
        for i in range(1, 4):
            h = PLAT - 0.3 * i
            d = 0.4
            y = sy * (W / 2 + 0.4 * (i - 1) + d / 2)
            ipk.box(f"st{sy}{i}", (3.0, d + 0.02, h), (0, y - sy * 0.01, 0), st, bevel=0.01)
        for sx in (-1, 1):
            cheek = [(0, 0), (1.4, 0), (1.4, 0.3), (0.15, PLAT + 0.45), (0, PLAT + 0.45)]
            ob = ipk.extrude_profile(f"ch{sy}{sx}", cheek, 0.4, st, loc=(sx * 1.7, sy * W / 2 - sy * 0.15, 0),
                                     rot=(0, 0, sy * math.pi / 2))
            del ob
            A.kalash(f"chk{sy}{sx}", sx * 1.7, sy * (W / 2 + 1.12), 0.4, 0.45, tr)
    return W


def roof(st, tr, ac, z):
    """Ring beam, ceiling, pyramidal tiers. z = top of the brackets."""
    outer = HALF + 0.9
    # ring beam (frame of four beams)
    bw, bh = 0.5, 0.55
    for sx in (-1, 1):
        ipk.box(f"bx{sx}", (bw, 2 * outer, bh), (sx * HALF, 0, z), st, bevel=0.01)
        ipk.box(f"by{sx}", (2 * outer - 0.02, bw, bh), (0, sx * HALF, z), st, bevel=0.01)
    # beam soffit fillets in trim
    for sx in (-1, 1):
        ipk.box(f"fx{sx}", (bw + 0.08, 2 * outer + 0.04, 0.08), (sx * HALF, 0, z + bh - 0.12), tr)
        ipk.box(f"fy{sx}", (2 * outer + 0.04, bw + 0.08, 0.08), (0, sx * HALF, z + bh - 0.12), tr)
    zc = z + bh
    # entablature band all round, then eave (chhajja)
    A.plathe("ent", [(outer, zc), (outer, zc + 0.45), (outer + 0.06, zc + 0.48), (outer + 0.06, zc + 0.6)], 4, st)
    A.dentils("ed", outer + 0.06, zc + 0.12, 0.18, 30, 0.05, tr)
    zc += 0.6
    # ceiling slab (underside visible from inside) with coffers and central lotus
    ipk.box("ceil", (2 * HALF - bw, 2 * HALF - bw, 0.2), (0, 0, z + bh - 0.2), st)
    for i in range(4):
        for j in range(4):
            if 1 <= i <= 2 and 1 <= j <= 2:
                continue
            cx, cy = -HALF + BAY * (i + 0.5), -HALF + BAY * (j + 0.5)
            ipk.box(f"cof{i}{j}", (BAY - 0.7, BAY - 0.7, 0.05), (cx, cy, z + bh - 0.25), ac)
    A.rlathe("ros", [(0, -0.02), (1.3, -0.02), (1.3, 0), (0.0, 0)], ac, loc=(0, 0, z + bh - 0.2), segs=32)
    for o in A.petal_ring("rp", 16, 0.4, z + bh - 0.22, 0.9, 0.35, 172, tr, thick=0.2, segs=6):
        pass
    A.rlathe("rbud", [(0, 0), (0.35, 0), (0.3, -0.2), (0.15, -0.38), (0, -0.45)], tr, loc=(0, 0, z + bh - 0.22), segs=20)
    # eave
    A.plathe("eave", [(outer, zc), (outer + 0.75, zc - 0.4), (outer + 0.8, zc - 0.4), (outer + 0.8, zc - 0.33),
                      (outer + 0.1, zc + 0.12), (outer - 0.3, zc + 0.12)], 4, st)
    zc += 0.12
    # four tiers stepping in: each a vertical wall band with kudu arches, a small eave and a set-back
    halves = [outer - 0.7, outer - 1.95, outer - 3.15, outer - 4.3]
    th = 1.15
    for k, a in enumerate(halves):
        A.plathe(f"tier{k}", [(a, zc), (a, zc + th * 0.6), (a + 0.06, zc + th * 0.62), (a + 0.06, zc + th * 0.7),
                              (a + 0.32, zc + th * 0.6), (a + 0.34, zc + th * 0.64), (a + 0.08, zc + th * 0.86),
                              (a - 0.05, zc + th * 0.88), (a - 0.05, zc + th), (a - 0.5, zc + th)], 4, st)
        # miniature corner shrines (kalash on a little pedestal) and kudu arches on each face
        for sx in (-1, 1):
            for sy in (-1, 1):
                A.plathe(f"tp{k}{sx}{sy}", [(0.14, 0), (0.14, 0.12), (0.1, 0.16)], 4, st,
                         loc=(sx * (a - 0.2), sy * (a - 0.2), zc + th))
                A.kalash(f"tk{k}{sx}{sy}", sx * (a - 0.2), sy * (a - 0.2), zc + th + 0.15, 0.75 - 0.08 * k, tr)
            for axis in (0, 1):
                for off in ((-a * 0.45, 0.0, a * 0.45) if a > 3 else (0.0,)):
                    x, y = (sx * (a + 0.02), off) if axis == 0 else (off, sx * (a + 0.02))
                    kd = []
                    for i in range(13):
                        t = math.radians(-20) + math.radians(220) * i / 12
                        u = 0.42 * math.cos(t)
                        kd.append((x + (0 if axis == 0 else u), y + (u if axis == 0 else 0), zc + th * 0.18 + 0.34 * math.sin(t)))
                    ipk.smooth(ipk.tube(f"kd{k}{sx}{axis}{off}", kd, 0.07, tr, segs=6), 80)
        zc += th
    # bell-shaped crown, amalaka, kalash
    top = halves[-1] - 0.4
    A.plathe("neck", [(top, zc), (top * 0.7, zc + 0.25), (top * 0.7, zc + 0.4)], 8, st)
    A.rlathe("bell", [(0, zc + 0.4), (top * 0.9, zc + 0.4), (top * 0.85, zc + 0.7), (top * 0.65, zc + 1.2),
                      (top * 0.35, zc + 1.5), (top * 0.2, zc + 1.6), (0, zc + 1.6)], st, segs=32)
    A.amalaka("am", 0, 0, zc + 1.6, top * 0.45, st, ribs=24)
    A.kalash("crown", 0, 0, zc + 1.6 + top * 0.45 * 0.4, 1.4, tr)


def pavilion(v):
    S = A.SCHEMES[v.get("scheme", "sandstone")]
    st, tr = S["stone"], S["trim"]
    ac = "sandstone_dk" if v.get("scheme", "sandstone") == "sandstone" else "lacquer_blk"
    roof_only = v.get("roof_only", False)
    z0 = 0.0 if roof_only else PLAT
    if not roof_only:
        p = mandapa_pillar(st, tr, z0)
        pts = [(-HALF + BAY * i, -HALF + BAY * j) for i in range(N) for j in range(N)
               if i in (0, N - 1) or j in (0, N - 1)]
        for k, (x, y) in enumerate(pts):
            if k == 0:
                p.location = (x, y, 0)
            else:
                ipk.dup(p, loc=(x, y, 0))
        platform(st, tr, ac)
    roof(st, tr, ac, z0 + PH)
    if roof_only:
        # roof module rests on beams; shift so its base sits on z=0
        for o in ipk.bpy.context.scene.objects:
            if o.type == "MESH":
                o.location.z -= PH
    return ipk.finish(v["name"])


B = {
    "IPK_Arch_Mandapa16_Panchala_Sand": (pavilion, {"scheme": "sandstone", "name": "IPK_Arch_Mandapa16_Panchala_Sand"},
                                         "Swayamvara pavilion: 14.2 m moulded platform 1.2 m high with dentil course, stairs front and back with kalash cheeks, 16 perimeter pillars on a 3 m grid (12 m clear centre), ring beam, coffered ceiling with hanging lotus, four-tier pyramidal roof with eaves, kudu arches and corner kalash, bell crown with amalaka. Sandstone."),
    "IPK_Arch_Mandapa16_Hastina_Marble": (pavilion, {"scheme": "marble", "name": "IPK_Arch_Mandapa16_Hastina_Marble"},
                                          "Same pavilion in white marble with gold finials, kudu arches and ceiling lotus, black-enamel coffers."),
    "IPK_Arch_MandapaRoof_Module_Sand": (pavilion, {"scheme": "sandstone", "name": "IPK_Arch_MandapaRoof_Module_Sand",
                                                    "roof_only": True},
                                         "Roof-only module of the pavilion (ring beam, ceiling, tiered roof); bearing face of the ring beam at z=0 (the ceiling lotus hangs 0.56 m below): set it on any 4 x 4-bay ring of 4.5 m kit pillars (pillar centres at +-6 m)."),
}

if __name__ == "__main__":
    ipk.run_cli(B, HERE)
