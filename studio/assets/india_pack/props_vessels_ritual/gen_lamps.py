"""Oil lamps: tall brass samai, kuthu vilakku, hanging lamp, clay diyas, aarti thali set.

python3 gen_lamps.py [out_dir] [--only Name,..] [--no-render]
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vrlib as V  # noqa: E402
from vrlib import ipk  # noqa: E402
from mathutils import Vector  # noqa: E402
from gen_kalash import KALASH  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ipk.PALETTE["lamp_flame"] = ((1.0, 0.40, 0.05), 0.6, 0.0)
V.EMIT_FIX["lamp_flame"] = 2.2
ipk.EMISSIVE["lamp_flame"] = 3.0


def wick_and_flame(tag, p, out_dir, h=0.035, wick_len=0.018):
    """Cotton wick lying in a spout, tip lit with a teardrop flame."""
    p = Vector(p)
    d = Vector((out_dir[0], out_dir[1], 0)).normalized()
    a = p - d * wick_len * 0.8
    b = p + d * wick_len * 0.2 + Vector((0, 0, 0.004))
    w = ipk.tube(tag + "_wick", [tuple(a), tuple(a.lerp(b, 0.5)), tuple(b)], 0.0022, "wick", segs=6)
    ipk.smooth(w, 70)
    f = V.flame(tag + "_flame", (b.x, b.y, b.z - 0.002), h=h, material="lamp_flame")
    return w, f


def petal_dish(name, R, depth, n, metal="brass", spout=0.22, z=0.0, thick=0.004):
    """Shallow oil dish whose rim pushes out into n pointed wick spouts. Returns (obj, spout tips)."""
    prof = [(0, 0), (R * 0.35, 0.002), (R * 0.75, depth * 0.45), (R * 0.97, depth * 0.95), (R, depth)]
    ob = V.vessel(name, prof, wall=thick, material=metal, segs=n * 8)
    for v in ob.data.vertices:
        r = math.hypot(v.co.x, v.co.y)
        if r < 1e-5:
            continue
        a = math.atan2(v.co.y, v.co.x)
        lobe = max(0.0, math.cos(n * a / 2) ** 2) ** 3   # peaks at n directions
        k = 1 + spout * lobe * (r / R) ** 3
        v.co.x *= k
        v.co.y *= k
        v.co.z += depth * 0.25 * lobe * (r / R) ** 4
    ob.location.z = z
    tips = []
    for i in range(n):
        a = 2 * math.pi * i / n
        rr = R * (1 + spout) * 0.93
        tips.append(((rr * math.cos(a), rr * math.sin(a), z + depth * 1.05), (math.cos(a), math.sin(a))))
    return ob, tips


def oil(name, R, z):
    return V.solid(name, [(0, z), (R, z), (R, z + 0.0015), (0, z + 0.0016)], "ghee", segs=32)


def samai(v):
    """Tall floor samai: domed foot, knopped stem, stacked petal dishes with wicks, lotus-bud finial."""
    m = v.get("metal", "brass")
    H = v.get("H", 1.15)
    s = H / 1.15
    foot = [(0, 0), (0.17 * s, 0), (0.175 * s, 0.01 * s), (0.16 * s, 0.025 * s), (0.12 * s, 0.05 * s),
            (0.07 * s, 0.07 * s), (0.05 * s, 0.09 * s), (0.055 * s, 0.1 * s), (0.04 * s, 0.11 * s), (0, 0.11 * s)]
    V.solid("foot", V.spline(foot, 3), m, segs=40)
    # stem with knops (lathe), from 0.11 to the top
    tiers = v.get("tiers", [(0.42, 0.15, 8), (0.72, 0.115, 6), (0.98, 0.08, 5)])
    stem = [(0, 0.1 * s)]
    z = 0.11 * s
    knops = [0.2, 0.32, 0.55, 0.64, 0.85, 1.05]
    zz = 0.11
    while zz < 1.1:
        r = 0.016
        for k in knops:
            if abs(zz - k) < 0.025:
                r = 0.016 + 0.018 * math.cos((zz - k) / 0.025 * math.pi / 2)
        for t_z, t_r, _ in tiers:
            if abs(zz - t_z) < 0.03:
                r = max(r, 0.016 + 0.02 * math.cos((zz - t_z) / 0.03 * math.pi / 2))
        stem.append((r * s, zz * s))
        zz += 0.01
    stem.append((0, 1.1 * s))
    V.solid("stem", stem, m, segs=20)
    for i, (tz, tr, n) in enumerate(tiers):
        dish, tips = petal_dish(f"dish{i}", tr * s, 0.03 * s, n, m, z=tz * s)
        oil(f"oil{i}", tr * s * 0.85, tz * s + 0.02 * s)
        for j, (p, d) in enumerate(tips):
            if v.get("lit", True):
                wick_and_flame(f"w{i}_{j}", p, d, h=0.04 * s)
    # lotus-bud finial with petal collar
    fin = [(0, 1.09 * s), (0.03 * s, 1.1 * s), (0.04 * s, 1.115 * s), (0.032 * s, 1.13 * s), (0.02 * s, 1.135 * s),
           (0.03 * s, 1.15 * s), (0.026 * s, 1.17 * s), (0.012 * s, 1.19 * s), (0, 1.21 * s)]
    V.solid("finial", V.spline(fin, 3), m, segs=24)
    return ipk.finish(v["name"])


def kuthu(v):
    """Kuthu vilakku (table lamp): round foot, stem, five-spout dish, hamsa-less lotus finial."""
    m = v.get("metal", "brass")
    foot = [(0, 0), (0.09, 0), (0.092, 0.008), (0.08, 0.018), (0.05, 0.03), (0.03, 0.045), (0.028, 0.06), (0, 0.06)]
    V.solid("foot", V.spline(foot, 3), m, segs=36)
    stem = [(0, 0.055), (0.014, 0.055), (0.016, 0.08), (0.028, 0.1), (0.014, 0.12), (0.012, 0.26), (0.024, 0.28),
            (0.012, 0.3), (0.012, 0.32), (0.022, 0.335), (0, 0.34)]
    V.solid("stem", V.spline(stem, 3), m, segs=20)
    dish, tips = petal_dish("dish", 0.085, 0.03, 5, m, z=0.32, spout=0.3)
    oil("oil", 0.07, 0.34)
    for j, (p, d) in enumerate(tips):
        wick_and_flame(f"w{j}", p, d, h=0.035)
    # central post with lotus bud
    fin = [(0, 0.33), (0.009, 0.33), (0.008, 0.4), (0.02, 0.41), (0.025, 0.425), (0.016, 0.445), (0, 0.46)]
    V.solid("finial", V.spline(fin, 3), m, segs=20)
    return ipk.finish(v["name"])


def chain(tag, p0, p1, link=0.022, wire=0.0022, material="brass"):
    p0, p1 = Vector(p0), Vector(p1)
    L = (p1 - p0).length
    n = max(2, int(L / (link * 0.78)))
    d = (p1 - p0).normalized()
    out = []
    for i in range(n):
        c = p0 + d * (i + 0.5) * L / n
        o = ipk.torus(f"{tag}{i}", link * 0.5, wire, tuple(c), material, segs=10, rsegs=4)
        o.scale = (0.6, 1.0, 1.0)      # oval link, long axis along local Y
        # orient long axis along the chain direction; alternate links turn 90 degrees
        q = d.to_track_quat("Y", "Z")
        o.rotation_mode = "QUATERNION"
        from mathutils import Quaternion
        o.rotation_quaternion = q @ Quaternion((0, 1, 0), (math.pi / 2) * (i % 2))
        out.append(o)
    return out


def hanging(v):
    """Hanging lamp (thoogu vilakku): five-spout dish hung by three chains from a ring and a hook chain."""
    m = v.get("metal", "brass")
    zd = 0.0
    dish, tips = petal_dish("dish", 0.1, 0.035, 5, m, z=zd + 0.04, spout=0.28)
    oil("oil", 0.085, zd + 0.06)
    # drop finial under the dish
    V.solid("drop", V.spline([(0, 0.0), (0.012, 0.01), (0.02, 0.03), (0.016, 0.045), (0, 0.046)], 3), m, segs=16)
    for j, (p, d) in enumerate(tips):
        wick_and_flame(f"w{j}", p, d, h=0.035)
    top = Vector((0, 0, 0.6))
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.3
        pr = Vector((0.095 * math.cos(a), 0.095 * math.sin(a), 0.078))
        ipk.torus(f"lug{k}", 0.007, 0.0025, tuple(pr), m, segs=10, rsegs=4,
                  rot=(math.pi / 2, 0, a + math.pi / 2))
        chain(f"c{k}_", pr + Vector((0, 0, 0.008)), top - Vector((0, 0, 0.012)), material=m)
    ipk.torus("hub", 0.014, 0.003, tuple(top), m, segs=14, rsegs=5)
    chain("hc", top + Vector((0, 0, 0.01)), top + Vector((0, 0, 0.32)), material=m)
    # hook with a small parrot-less bud
    hook = [(0, 0, 0.93), (0, 0, 0.96), (0.02, 0, 0.985), (0.04, 0, 0.965), (0.035, 0, 0.945)]
    o = ipk.tube("hook", hook, 0.004, m, segs=8)
    ipk.smooth(o, 70)
    return ipk.finish(v["name"])


def diya_mesh(tag, loc=(0, 0, 0), s=1.0, material="terracotta", lit=True, rot=0.0, seed=0):
    """Hand-pinched clay diya: shallow round bowl with one pinched spout (toward +X before rot)."""
    prof = [(0, 0), (0.018 * s, 0), (0.022 * s, 0.003 * s), (0.033 * s, 0.014 * s), (0.036 * s, 0.02 * s)]
    ob = V.vessel(tag, prof, wall=0.0035 * s, material=material, segs=28)
    for vv in ob.data.vertices:
        a = math.atan2(vv.co.y, vv.co.x)
        lobe = max(0.0, math.cos(a)) ** 6
        r = math.hypot(vv.co.x, vv.co.y)
        k = 1 + 0.45 * lobe * (r / (0.036 * s)) ** 2
        vv.co.x *= k
        vv.co.y *= 1 - 0.25 * lobe * (r / (0.036 * s)) ** 2
        vv.co.z += 0.004 * s * lobe * (r / (0.036 * s)) ** 3
    V.handmade(ob, 0.02, seed)
    ob.rotation_euler = (0, 0, rot)
    ob.location = loc
    parts = [ob]
    oilp = V.solid(tag + "_oil", [(0, 0.008 * s), (0.026 * s, 0.008 * s), (0.026 * s, 0.009 * s), (0, 0.0092 * s)],
                   "ghee", segs=20, loc=loc)
    parts.append(oilp)
    if lit:
        tip = Vector((0.046 * s, 0, 0.018 * s))
        tip.rotate(__import__("mathutils").Euler((0, 0, rot)))
        d = (math.cos(rot), math.sin(rot))
        parts += list(wick_and_flame(tag + "w", Vector(loc) + tip, d, h=0.03 * s, wick_len=0.02 * s))
    return parts


def diya(v):
    diya_mesh("diya", s=v.get("s", 1.0), lit=v.get("lit", True))
    return ipk.finish(v["name"])


def diya_row(v):
    rnd = random.Random(2)
    n = v.get("n", 7)
    for i in range(n):
        x = (i - (n - 1) / 2) * 0.11
        diya_mesh(f"d{i}", (x, rnd.uniform(-0.01, 0.01), 0), rot=-math.pi / 2 + rnd.uniform(-0.3, 0.3), seed=i)
    return ipk.finish(v["name"])


def thali(v):
    """Aarti thali: brass plate with engraved rings, two lit diyas, a small kalash, marigolds, kumkum, rice."""
    rnd = random.Random(4)
    m = v.get("metal", "brass")
    R = 0.18
    plate = [(0, 0), (R * 0.9, 0), (R * 0.95, 0.002), (R, 0.012), (R + 0.006, 0.016), (R + 0.004, 0.018),
             (R - 0.004, 0.012), (R * 0.93, 0.005), (R * 0.6, 0.004), (R * 0.59, 0.0052), (R * 0.57, 0.004),
             (R * 0.3, 0.004), (R * 0.29, 0.0052), (R * 0.28, 0.004), (0, 0.004)]
    V.solid("plate", plate, m, segs=56, angle=40)
    # small kalash at the back
    sk = 0.42
    kprof = [(r * sk, z * sk + 0.004) for r, z in KALASH]
    V.vessel("kalash", kprof, wall=0.002, material=m, segs=32)
    lip_r, lip_z = kprof[-1]
    for i in range(5):
        a = 2 * math.pi * i / 5
        V.leaf(f"leaf{i}", (math.cos(a) * 0.01, math.sin(a) * 0.01, lip_z + 0.002),
               (math.cos(a), math.sin(a), 0.6), 0.07, 0.022, droop=0.9, n=7)
    V.coconut("coco", (0, 0, lip_z + 0.02), r=0.022)
    for o in [o for o in ipk.bpy.context.scene.objects if o.name.startswith(("kalash", "leaf", "coco"))]:
        o.location.y += 0.07
    # two lit diyas at the front
    diya_mesh("dA", (-0.07, -0.06, 0.004), s=0.85, rot=-math.pi / 2, seed=1)
    diya_mesh("dB", (0.07, -0.06, 0.004), s=0.85, rot=-math.pi / 2, seed=2)
    # marigolds heaped left and right, loose petals
    for k in range(18):
        side = -1 if k < 9 else 1
        a = rnd.uniform(0, 6.28)
        d = rnd.uniform(0, 0.03)
        V.marigold(f"mg{k}", (side * 0.11 + d * math.cos(a), 0.02 + d * math.sin(a), 0.016 + (0.012 if d < 0.012 else 0)),
                   r=0.017, seed=k)
    # kumkum and turmeric mounds in tiny bowls, rice heap
    for k, (x, mtl) in enumerate(((-0.03, "vermilion"), (0.03, "turmeric"))):
        V.vessel(f"bowl{k}", [(0, 0), (0.012, 0), (0.02, 0.008), (0.022, 0.012)], wall=0.0015, material=m,
                 segs=20).location = (x, -0.11, 0.004)
        V.solid(f"powder{k}", [(0, 0.006), (0.019, 0.009), (0.008, 0.016), (0, 0.017)], mtl, segs=16,
                loc=(x, -0.11, 0.004))
    V.solid("rice", [(0, 0), (0.03, 0), (0.015, 0.012), (0, 0.014)], "rice", segs=20, loc=(0.0, 0.0, 0.004))
    return ipk.finish(v["name"])


B = {}


def add(name, fn, var, notes):
    B[name] = (fn, dict(var, name=name), notes)


add("IPK_Rit_Samai_Tall_Brass", samai, {},
    "Tall floor samai lamp (1.2 m), brass: domed foot, knopped stem, three petal dishes with 8/6/5 lit wicks "
    "(emissive teardrop flames), lotus-bud finial.")
add("IPK_Rit_Samai_Tall_Unlit", samai, {"lit": False, "H": 0.9},
    "Smaller 0.95 m samai, wicks out: oil dishes only.")
add("IPK_Rit_Samai_Bronze_Five", samai, {"metal": "bronze", "H": 1.4, "tiers": [(0.38, 0.17, 10), (0.6, 0.14, 8),
                                                                                (0.8, 0.11, 6), (0.98, 0.08, 5)]},
    "Temple samai in dark bronze, 1.45 m, four tiers (10/8/6/5 wicks), lit.")
add("IPK_Rit_KuthuVilakku", kuthu, {},
    "Kuthu vilakku table lamp (0.46 m), five-spout dish, five lit wicks, lotus finial.")
add("IPK_Rit_HangingLamp", hanging, {},
    "Hanging lamp: five-spout brass dish on three chains joined at a hub, hook chain to a ceiling hook (~1 m drop).")
add("IPK_Rit_Diya_Clay", diya, {},
    "Hand-pinched terracotta diya with oil, cotton wick and emissive flame (~9 cm long).")
add("IPK_Rit_Diya_Clay_Unlit", diya, {"lit": False},
    "Clay diya, unlit, with oil.")
add("IPK_Rit_DiyaRow7", diya_row, {},
    "Row of seven lit clay diyas (~0.75 m) for ledges, steps and ghats.")
add("IPK_Rit_AartiThali", thali, {},
    "Brass aarti thali (0.37 m): two lit diyas, small purna-kalash, marigold heaps, kumkum and turmeric bowls, rice.")

if __name__ == "__main__":
    ipk.run_cli(B, HERE)
