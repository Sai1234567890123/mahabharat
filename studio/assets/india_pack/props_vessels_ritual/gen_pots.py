"""Matka / ghada / lota / storage jar family plus pot stands (ring, tripod).

python3 gen_pots.py [out_dir] [--only Name,..] [--no-render]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vrlib as V  # noqa: E402
from vrlib import ipk  # noqa: E402
from mathutils import Vector  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

# body control points (monotone z) + rim points, (r, z) in metres
SHAPES = {
    "matka": ([(0, 0), (0.05, 0.004), (0.11, 0.03), (0.155, 0.085), (0.172, 0.15), (0.166, 0.2),
               (0.142, 0.248), (0.104, 0.283), (0.078, 0.297)],
              [(0.073, 0.305), (0.074, 0.318), (0.086, 0.330), (0.094, 0.337), (0.091, 0.343)]),
    "handi": ([(0, 0), (0.07, 0.004), (0.13, 0.03), (0.158, 0.075), (0.163, 0.115), (0.15, 0.155),
               (0.125, 0.185), (0.112, 0.196)],
              [(0.109, 0.203), (0.114, 0.213), (0.124, 0.221), (0.121, 0.228)]),
    "ghada": ([(0, 0), (0.078, 0), (0.09, 0.008), (0.115, 0.03), (0.143, 0.07), (0.156, 0.118),
               (0.150, 0.162), (0.122, 0.2), (0.075, 0.228), (0.056, 0.248), (0.050, 0.268)],
              [(0.052, 0.285), (0.062, 0.300), (0.078, 0.309), (0.082, 0.314), (0.079, 0.318)]),
    "jar": ([(0, 0), (0.12, 0), (0.15, 0.015), (0.21, 0.085), (0.275, 0.24), (0.305, 0.43),
             (0.29, 0.62), (0.245, 0.76), (0.19, 0.835), (0.165, 0.858)],
            [(0.163, 0.872), (0.178, 0.888), (0.196, 0.9), (0.2, 0.915), (0.188, 0.924)]),
    "lota": ([(0, 0), (0.034, 0), (0.038, 0.004), (0.035, 0.009), (0.040, 0.013), (0.054, 0.026),
              (0.061, 0.043), (0.058, 0.060), (0.046, 0.075), (0.032, 0.085), (0.028, 0.092)],
             [(0.029, 0.100), (0.035, 0.107), (0.042, 0.111), (0.041, 0.115)]),
}


def pot_profile(kind, s=1.0, grooves=(), ridges=(), gdepth=0.0022, gw=0.004, n=5):
    body, rim = SHAPES[kind]
    dense = V.spline([(r * s, z * s) for r, z in body], n=n)
    if grooves:
        dense = V.with_grooves(dense, [g * s for g in grooves], depth=gdepth * s, w=gw * s)
    if ridges:
        dense = V.with_grooves(dense, [g * s for g in ridges], depth=gdepth * s, w=gw * s, ridge=True)
    return dense + [(r * s, z * s) for r, z in rim]


def twisted_band(name, R, z, r=0.006, k=40, material="terracotta"):
    """Applied twisted-rope clay band: two intertwined strands round a ring."""
    out = []
    for strand in range(2):
        pts = []
        N = 4 * k
        for i in range(N + 1):
            a = 2 * math.pi * i / N
            ph = k * a + strand * math.pi
            rr = R + r * 0.55 * math.cos(ph)
            pts.append((rr * math.cos(a), rr * math.sin(a), z + r * 0.55 * math.sin(ph)))
        o = ipk.tube(f"{name}_{strand}", pts, r * 0.62, material, segs=5)
        ipk.smooth(o, 70)
        out.append(o)
    return out


def painted_ring(name, prof, z, material, w=0.006):
    r = V.r_at(prof, z)
    o = ipk.torus(name, r + 0.0002, w / 2, (0, 0, z), material, segs=48, rsegs=4)
    o.scale = (1, 1, 0.5)
    return o


def lid(prefix, r, z, material="terracotta"):
    """Shallow clay lid (dhakkan) with a knob, sitting on a rim of radius r at height z."""
    prof = [(0, z + 0.018), (r * 0.5, z + 0.014), (r * 0.95, z + 0.004), (r * 1.08, z - 0.002),
            (r * 1.1, z + 0.002), (r * 0.98, z + 0.009), (r * 0.5, z + 0.022), (0.016, z + 0.026),
            (0.018, z + 0.034), (0.012, z + 0.042), (0, z + 0.043)]
    return V.solid(prefix + "lid", prof, material, segs=40)


def pot(v):
    kind = v["kind"]
    s = v.get("scale", 1.0)
    m = v.get("mat", "terracotta")
    prof = pot_profile(kind, s, v.get("grooves", ()), v.get("ridges", ()), v.get("gdepth", 0.0022), n=v.get("n", 5))
    body = V.vessel("body", prof, wall=v.get("wall", 0.006) * s, material=m, segs=v.get("segs", 48))
    if v.get("hand", True) and m not in ("brass", "copper", "copper_old"):
        V.handmade(body, 0.006, seed=len(kind))
    if v.get("hammered"):
        import random
        rnd = random.Random(3)
        for vv in body.data.vertices:
            if vv.co.z > 0.01 * s:
                k = 1 + rnd.uniform(-0.004, 0.004)
                vv.co.x *= k
                vv.co.y *= k
    for i, z in enumerate(v.get("paint", ())):
        painted_ring(f"paint{i}", prof, z * s, v.get("paint_mat", "plaster"), w=v.get("paint_w", 0.006) * s)
    for i, z in enumerate(v.get("ropes", ())):
        twisted_band(f"rope{i}", V.r_at(prof, z * s) + 0.004 * s, z * s, r=0.008 * s, k=48)
    if v.get("lid"):
        r_rim, z_rim = SHAPES[kind][1][-1]
        lid("", r_rim * s * 0.98, z_rim * s + 0.001, m)
    if v.get("bands"):
        for i, z in enumerate(v["bands"]):
            r = V.r_at(prof, z * s)
            ipk.torus(f"band{i}", r, 0.0022 * s, (0, 0, z * s), m, segs=48, rsegs=6)
    for o in ipk.bpy.context.scene.objects:
        if o.type == "MESH":
            ipk.smooth(o, 55)
    return ipk.finish(v["name"])


# ------------------------------------------------------------------ stands
def ring_stand(v):
    """Coiled grass-rope pot ring (indhoni) or a turned clay ring stand."""
    if v.get("clay"):
        prof = [(0.07, 0), (0.105, 0), (0.108, 0.006), (0.09, 0.03), (0.092, 0.05), (0.1, 0.056),
                (0.09, 0.058), (0.072, 0.05), (0.064, 0.03), (0.06, 0.006), (0.07, 0)]
        o = ipk.lathe("ring", prof, "terracotta", segs=40, cap=False)
        ipk.smooth(o, 55)
        V.handmade(o, 0.01, 4)
    else:
        R, r = 0.085, 0.022
        # grass coil bound with a spiral wrap: one torus whose surface carries slanted ridges
        import bmesh
        bm = bmesh.new()
        segs, rsegs, turns = 192, 10, 48
        rows = []
        for i in range(segs):
            a = 2 * math.pi * i / segs
            row = []
            for j in range(rsegs):
                b = 2 * math.pi * j / rsegs
                rr = r * (1 + 0.09 * max(0.0, math.cos(turns * a - b)) ** 2 - 0.04)
                x = (R + rr * math.cos(b)) * math.cos(a)
                y = (R + rr * math.cos(b)) * math.sin(a)
                row.append(bm.verts.new((x, y, r * 0.85 + rr * 0.85 * math.sin(b))))
            rows.append(row)
        for i in range(segs):
            for j in range(rsegs):
                bm.faces.new((rows[i][j], rows[(i + 1) % segs][j], rows[(i + 1) % segs][(j + 1) % rsegs],
                              rows[i][(j + 1) % rsegs]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        ipk.obj_from_bm("coil", bm, "kusha")
    for o in ipk.bpy.context.scene.objects:
        if o.type == "MESH":
            ipk.smooth(o, 55)
    return ipk.finish(v["name"])


def tripod(v, with_pot=False):
    """Three splayed wooden legs lashed to a top ring, for a water matka."""
    H = 0.5
    R_top, R_foot = 0.11, 0.2
    parts = []
    for i in range(3):
        a = 2 * math.pi * i / 3 + math.pi / 2
        foot = Vector((R_foot * math.cos(a), R_foot * math.sin(a), 0))
        top = Vector((R_top * 1.05 * math.cos(a), R_top * 1.05 * math.sin(a), H + 0.02))
        leg = ipk.tube(f"leg{i}", [foot + Vector((0, 0, 0.0)), foot.lerp(top, 0.5), top], 0.017, "sal_wood", segs=8)
        parts.append(leg)
        # lashing at the ring
        c = foot.lerp(top, 0.955)
        for k in range(4):
            ipk.torus(f"lash{i}_{k}", 0.021, 0.0025, (c.x, c.y, c.z - 0.01 - k * 0.006), "rope", segs=12, rsegs=4)
    ipk.torus("topring", R_top, 0.013, (0, 0, H), "sal_wood", segs=36, rsegs=8)
    # lower brace ring
    zb = 0.16
    Rb = R_foot + (R_top * 1.05 - R_foot) * (zb / (H + 0.02))
    ipk.torus("brace", Rb, 0.009, (0, 0, zb), "sal_wood", segs=36, rsegs=6)
    if with_pot:
        prof = pot_profile("matka", 1.0, grooves=(0.19, 0.2, 0.21, 0.245))
        body = V.vessel("pot", prof, wall=0.006, material="terracotta", segs=48)
        V.handmade(body, 0.006, 5)
        # pot sits in the top ring: find height where pot radius = ring inner radius
        z_seat = 0
        for r, z in prof:
            if r >= R_top - 0.01:
                z_seat = z
                break
        body.location = (0, 0, H + 0.008 - z_seat)
        lid("", 0.091 * 0.98, 0.343 + body.location.z + 0.001, "terracotta")
    for o in ipk.bpy.context.scene.objects:
        if o.type == "MESH":
            ipk.smooth(o, 55)
    return ipk.finish(v["name"])


B = {}


def add(name, fn, var, notes):
    B[name] = (fn, dict(var, name=name), notes)


add("IPK_Ves_Matka_Terracotta_A", pot, {"kind": "matka", "grooves": (0.19, 0.2, 0.21, 0.245, 0.11)},
    "Terracotta water matka (~0.34 m), round body, rolled rim, incised bands on the shoulder; hollow.")
add("IPK_Ves_Matka_Terracotta_Painted", pot, {"kind": "matka", "grooves": (0.245,), "paint": (0.12, 0.14, 0.2, 0.215),
                                              "paint_mat": "plaster", "lid": True},
    "Terracotta matka with white lime-painted bands and a clay lid.")
add("IPK_Ves_Matka_BlackClay", pot, {"kind": "handi", "mat": "clay_black", "grooves": (0.165, 0.175)},
    "Black burnished clay pot (handi form, wide mouth) with two incised shoulder lines.")
add("IPK_Ves_Ghada_Copper", pot, {"kind": "ghada", "mat": "copper", "wall": 0.0025, "hammered": True,
                                   "bands": (0.118, 0.2)},
    "Copper water ghada: flat foot, broad shoulder, tall flared neck; hammered surface, two applied rings.")
add("IPK_Ves_Ghada_Brass", pot, {"kind": "ghada", "mat": "brass", "wall": 0.0025, "bands": (0.118,)},
    "Brass water ghada (gagar) for carrying water; polished.")
add("IPK_Ves_StorageJar_Large", pot, {"kind": "jar", "wall": 0.014, "ropes": (0.43, 0.7), "grooves": (0.22, 0.6),
                                       "gdepth": 0.003, "segs": 56},
    "Large terracotta storage jar (~0.92 m) for grain/water, applied twisted-rope bands, thick rolled rim.")
add("IPK_Ves_StorageJar_Lidded", pot, {"kind": "jar", "scale": 0.8, "wall": 0.012, "ropes": (0.43,), "lid": True,
                                        "paint": (0.62, 0.66), "paint_mat": "vermilion", "segs": 56},
    "Medium storage jar (~0.75 m) with a clay lid, one rope band and red ochre painted lines.")
add("IPK_Ves_Lota_Brass", pot, {"kind": "lota", "mat": "brass", "wall": 0.0018, "segs": 36, "n": 3, "bands": (0.043,)},
    "Small brass lota (~0.115 m) for achamana and offerings.")
add("IPK_Ves_Lota_Copper", pot, {"kind": "lota", "mat": "copper", "wall": 0.0018, "segs": 36, "n": 3},
    "Small copper lota.")
add("IPK_Ves_PotRing_Rope", ring_stand, {},
    "Coiled grass pot ring (indhoni) wound with rope, ~0.21 m: seats a round-bottomed matka.")
add("IPK_Ves_PotRing_Clay", ring_stand, {"clay": True},
    "Turned terracotta ring stand for round-bottomed pots.")
add("IPK_Ves_PotTripod", tripod, {},
    "Wooden tripod water-pot stand: three splayed sal-wood legs, top ring, brace ring, rope lashings (~0.53 m).")
add("IPK_Ves_PotTripod_WithMatka", lambda v: tripod(v, True), {},
    "Tripod stand with a lidded terracotta matka seated in its ring (set-dressing composite).")

if __name__ == "__main__":
    ipk.run_cli(B, HERE)
