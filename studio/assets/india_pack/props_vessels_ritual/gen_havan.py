"""Havan kund (Vedic fire altar) and yajna implements: sruk, sruva, ghee pot, kusha mat, samidh bundle.

python3 gen_havan.py [out_dir] [--only Name,..] [--no-render]
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vrlib as V  # noqa: E402
from vrlib import ipk  # noqa: E402
from mathutils import Vector  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def brick_course(tag, W, P, z, h, bl=0.22, bw=0.11, gap=0.004, offset=0.0, material="brick", rnd=None):
    """One course of bricks filling the square ring between outer width W and pit width P."""
    out = []
    y = -W / 2
    row = 0
    while y < W / 2 - 1e-4:
        y1 = min(y + bw, W / 2)
        in_pit_band = (y1 > -P / 2 + 1e-4) and (y < P / 2 - 1e-4)
        x = -W / 2 - ((offset + row * 0.5) % 1.0) * bl
        while x < W / 2 - 1e-4:
            x0, x1 = max(x, -W / 2), min(x + bl, W / 2)
            spans = [(x0, x1)]
            if in_pit_band:
                spans = [(a, min(b, -P / 2)) for a, b in spans if a < -P / 2] + \
                        [(max(a, P / 2), b) for a, b in spans if b > P / 2]
            for a, b in spans:
                if b - a > 0.02:
                    jz = rnd.uniform(-0.002, 0.002) if rnd else 0
                    o = ipk.box(f"{tag}_{len(out)}", (b - a - gap, y1 - y - gap, h - gap + jz),
                                ((a + b) / 2, (y + y1) / 2, z), material, bevel=0.006)
                    o.modifiers["bev"].segments = 1
                    out.append(o)
            x += bl
        y = y1
        row += 1
    return out


def stone_tier(tag, W, P, z, h, material="sandstone"):
    """Dressed-stone square ring tier: four slabs, bevelled."""
    t = (W - P) / 2
    out = [ipk.box(tag + "_n", (W, t, h), (0, (W - t) / 2, z), material, bevel=0.012),
           ipk.box(tag + "_s", (W, t, h), (0, -(W - t) / 2, z), material, bevel=0.012),
           ipk.box(tag + "_e", (t, P, h), ((W - t) / 2, 0, z), material, bevel=0.012),
           ipk.box(tag + "_w", (t, P, h), (-(W - t) / 2, 0, z), material, bevel=0.012)]
    return out


def stick(name, p0, p1, r=0.012, material="wood_pale", bend=0.01, seed=0):
    rnd = random.Random(seed)
    p0, p1 = Vector(p0), Vector(p1)
    mid = p0.lerp(p1, 0.5) + Vector((rnd.uniform(-bend, bend), rnd.uniform(-bend, bend), rnd.uniform(-bend, bend)))
    pts = [p0, p0.lerp(mid, 0.5), mid, mid.lerp(p1, 0.5), p1]
    o = ipk.tube(name, [tuple(p) for p in pts], r, material, segs=6)
    ipk.smooth(o, 70)
    return o


def fire_core(cx, cy, z, spread, lit=True, seed=7, scale=1.0, fh=1.0):
    """Ash bed, crossed samidh sticks, ember lumps and flame tongues."""
    rnd = random.Random(seed)
    s = scale
    ash = V.solid("ash", [(0, z), (spread * 0.62, z), (spread * 0.5, z + 0.025 * s), (0, z + 0.035 * s)], "ash", segs=24)
    ash.location = (cx, cy, 0)
    # samidh crib: two crossing layers plus a few leaning sticks
    for layer in range(3):
        for k in range(3):
            off = (k - 1) * spread * 0.3
            L = spread * 0.95
            zz = z + 0.03 * s + layer * 0.022 * s
            m = "teak_dark" if lit else "wood_pale"
            if layer % 2 == 0:
                stick(f"st{layer}_{k}", (cx - L / 2, cy + off, zz), (cx + L / 2, cy + off, zz), 0.01 * s, m, seed=rnd.randint(0, 999))
            else:
                stick(f"st{layer}_{k}", (cx + off, cy - L / 2, zz), (cx + off, cy + L / 2, zz), 0.01 * s, m, seed=rnd.randint(0, 999))
    if not lit:
        return
    for k in range(14):
        a = rnd.uniform(0, 6.28)
        d = rnd.uniform(0, spread * 0.38)
        e = ipk.sphere(f"ember{k}", rnd.uniform(0.012, 0.022) * s,
                       (cx + d * math.cos(a), cy + d * math.sin(a), z + 0.035 * s), "ember", segs=8, rings=5,
                       scale=(1, rnd.uniform(0.6, 1.0), 0.6))
        ipk.smooth(e, 80)
    # flame tongues: a cluster of thin curling tongues, tallest in the middle, yellow cores inside
    for k in range(15):
        a = 2 * math.pi * k / 15 + rnd.uniform(-0.25, 0.25)
        d = 0 if k == 0 else rnd.uniform(spread * 0.06, spread * 0.3)
        tall = 1.0 - d / (spread * 0.34)
        h = (0.3 if k == 0 else 0.1 + 0.18 * tall * rnd.uniform(0.7, 1.1)) * s * fh
        p = (cx + d * math.cos(a), cy + d * math.sin(a), z + 0.035 * s)
        f = V.flame(f"flame{k}", p, h=h, material="fire", lean=rnd.uniform(-0.35, 0.35),
                    wave=0.09, seed=k)
        f.scale = (0.75, 0.6, 1.0)
        f.rotation_euler = (0, 0, a)
        if k < 6:
            c = V.flame(f"core{k}", (p[0], p[1], p[2] + 0.004 * s), h=h * 0.5, material="fire_core", seed=k + 3)
            c.scale = (0.85, 0.7, 1.0)
            c.rotation_euler = (0, 0, a)


def havan_kund(v):
    rnd = random.Random(3)
    tiers = v.get("tiers", [(1.0, 0.09), (0.84, 0.09), (0.68, 0.09)])
    P = v.get("pit", 0.44)
    z = 0.0
    for i, (W, h) in enumerate(tiers):
        if v.get("stone"):
            stone_tier(f"t{i}", W, P, z, h, v.get("stone"))
        else:
            n_course = 2
            for c in range(n_course):
                brick_course(f"b{i}_{c}", W, P, z + c * h / n_course, h / n_course, offset=0.37 * (i + c), rnd=rnd)
        z += h
    # pit floor (packed earth) just above ground, below the fire
    fz = v.get("fill", 0.12)
    ipk.box("pitfloor", (P + 0.01, P + 0.01, fz), (0, 0, 0), "mud")
    fire_core(0, 0, fz, P * 0.9, lit=v.get("fire", True), fh=v.get("fh", 1.5), scale=v.get("fs", 1.0))
    return ipk.finish(v["name"])


def copper_kund(v):
    """Portable household havan kund: inverted stepped pyramid in copper on four small feet."""
    m = v.get("metal", "copper")
    steps = [(0.30, 0.14), (0.25, 0.155), (0.2, 0.17)]   # (outer width, top z) rim steps
    # inverted pyramid bowl as a square lathe: build with 4-segment lathe rotated 45 deg
    prof = [(0.0, 0.03), (0.06, 0.03), (0.15, 0.12), (0.16, 0.12), (0.16, 0.13), (0.125, 0.13), (0.125, 0.145),
            (0.105, 0.145), (0.105, 0.16), (0.095, 0.16), (0.05, 0.05), (0.0, 0.045)]
    body = ipk.lathe("bowl", [(r * math.sqrt(2), z) for r, z in prof], m, segs=4, rot=(0, 0, math.pi / 4))
    body.data.materials.clear()
    body.data.materials.append(V.mat(m))
    for i, (sx, sy) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
        ipk.cyl(f"foot{i}", 0.012, 0.03, (sx * 0.06, sy * 0.06, 0), m, segs=10)
    del steps
    if v.get("fire", True):
        fire_core(0, 0, 0.1, 0.12, lit=True, scale=0.45, seed=11)
    return ipk.finish(v["name"])


def ladle(v):
    """Sruk (juhu: long ladle with a beak-spouted bowl) or sruva (smaller, round cup)."""
    m = v.get("mat", "teak")
    kind = v["kind"]
    if kind == "sruk":
        L, bowl_r, bowl_d = 0.62, 0.045, 0.03
    else:
        L, bowl_r, bowl_d = 0.42, 0.028, 0.02
    hz = 0.012
    # handle along +X from x=0 (bowl end) to L, lying flat; slight taper, knob end
    hprof = [(0, 0), (0.007, 0), (0.008, 0.02), (0.0065, L * 0.5), (0.0075, L - 0.03), (0.011, L - 0.015),
             (0.009, L), (0, L + 0.002)]
    h = V.solid("handle", hprof, m, segs=10)
    h.rotation_euler = (0, math.pi / 2, 0)
    h.location = (bowl_r * 0.8, 0, hz)
    # bowl: hollow lathe cup, stretched into a beak for the sruk
    cup = [(0, 0), (bowl_r * 0.6, 0.002), (bowl_r * 0.95, bowl_d * 0.45), (bowl_r, bowl_d)]
    c = V.vessel("bowl", cup, wall=0.004, material=m, segs=28)
    c.location = (0, 0, 0)
    if kind == "sruk":
        for vv in c.data.vertices:
            if vv.co.x < 0:
                vv.co.x *= 1 + 0.9 * (-vv.co.x / bowl_r) ** 2 * (1 - abs(vv.co.y) / bowl_r)
                vv.co.z += 0.008 * (-vv.co.x / bowl_r) ** 2 * (vv.co.z / bowl_d)
        # carved collar
        ipk.torus("collar", 0.0095, 0.003, (bowl_r * 0.8 + 0.03, 0, hz), m, segs=16, rsegs=6, rot=(0, math.pi / 2, 0))
    if v.get("ghee"):
        V.solid("ghee", [(0, bowl_d * 0.4), (bowl_r * 0.86, bowl_d * 0.62), (0, bowl_d * 0.64)], "ghee", segs=28)
    for o in ipk.bpy.context.scene.objects:
        if o.type == "MESH":
            ipk.smooth(o, 55)
    return ipk.finish(v["name"])


def ghee_pot(v):
    """Ajyasthali: small brass ghee pot with ghee inside and a sruva resting across it."""
    m = v.get("metal", "brass")
    prof = [(0, 0), (0.04, 0), (0.043, 0.004), (0.04, 0.008), (0.06, 0.02), (0.07, 0.045), (0.066, 0.07),
            (0.058, 0.082), (0.06, 0.09), (0.066, 0.095)]
    V.vessel("pot", V.spline(prof, 3), wall=0.0025, material=m, segs=36)
    V.solid("ghee", [(0, 0.06), (0.062, 0.06), (0.0625, 0.0625), (0, 0.063)], "ghee", segs=36)
    if v.get("spoon", True):
        # small sruva resting across the rim
        hprof = [(0, 0), (0.006, 0), (0.0055, 0.3), (0.008, 0.315), (0, 0.32)]
        h = V.solid("handle", hprof, "teak", segs=8)
        h.rotation_euler = (0, math.pi / 2 - 0.22, 0.5)
        h.location = (0.0, 0.0, 0.07)
        cup = V.vessel("cup", [(0, 0), (0.016, 0.001), (0.022, 0.012)], wall=0.003, material="teak", segs=20)
        cup.location = (-0.012, -0.006, 0.066)
    for o in ipk.bpy.context.scene.objects:
        if o.type == "MESH":
            ipk.smooth(o, 55)
    return ipk.finish(v["name"])


def kusha_mat(v):
    """Kushasana: seat mat of laid kusha grass stalks bound by cross-ties, frayed ends."""
    rnd = random.Random(5)
    W, D = v.get("w", 0.62), v.get("d", 0.62)
    n = 70
    for i in range(n):
        x = -W / 2 + W * (i + 0.5) / n
        y0 = -D / 2 - rnd.uniform(0, 0.03)
        y1 = D / 2 + rnd.uniform(0, 0.03)
        z = 0.004 + rnd.uniform(0, 0.003)
        o = ipk.tube(f"blade{i}", [(x, y0, z * 0.6), (x + rnd.uniform(-0.004, 0.004), 0, z),
                                   (x + rnd.uniform(-0.006, 0.006), y1, z * 0.6)], 0.0042, "kusha", segs=4)
        o.scale = (1, 1, 0.6)
    for j in range(5):
        y = -D / 2 + D * (j + 0.5) / 5
        ipk.box(f"tie{j}", (W + 0.012, 0.012, 0.009), (0, y, 0.0005), "rope")
    for o in ipk.bpy.context.scene.objects:
        if o.type == "MESH":
            ipk.smooth(o, 60)
    return ipk.finish(v["name"])


def samidh_bundle(v):
    """Bundle of samidh (palasha / ashvattha twigs) tied with two bands of string."""
    rnd = random.Random(9)
    L = 0.36
    for i in range(19):
        a = rnd.uniform(0, 6.28)
        d = math.sqrt(rnd.random()) * 0.03
        y, z = d * math.cos(a), d * math.sin(a) + 0.034
        dx = rnd.uniform(-0.02, 0.02)
        stick(f"s{i}", (-L / 2 + dx, y, z), (L / 2 + dx, y + rnd.uniform(-0.005, 0.005), z),
              rnd.uniform(0.004, 0.006), "wood_pale" if i % 3 else "sal_wood", bend=0.004, seed=i)
    for k, x in enumerate((-0.09, 0.09)):
        ipk.torus(f"tie{k}", 0.033, 0.0028, (x, 0, 0.034), "string_red", segs=24, rsegs=5, rot=(0, math.pi / 2, 0))
    return ipk.finish(v["name"])


def kusha_bundle(v):
    """Bundle of kusha grass (darbha) tied in the middle, ends splayed, for pavitri / sprinkling."""
    rnd = random.Random(13)
    L = 0.5
    for i in range(26):
        a = rnd.uniform(0, 6.28)
        d = math.sqrt(rnd.random()) * 0.012
        y, z = d * math.cos(a), d * math.sin(a) + 0.014
        sp = rnd.uniform(0.01, 0.05)
        pts = [(-L / 2, y * 3 + rnd.uniform(-sp, sp), max(0.003, z - 0.01)), (-0.04, y, z), (0.04, y, z),
               (L / 2, y * 3 + rnd.uniform(-sp, sp), max(0.003, z - 0.008 + rnd.uniform(0, 0.01)))]
        o = ipk.tube(f"g{i}", pts, 0.0018, "kusha", segs=4)
        o.scale = (1, 1, 0.5)
    ipk.torus("knot", 0.015, 0.003, (0, 0, 0.014), "kusha", segs=18, rsegs=5, rot=(0, math.pi / 2, 0))
    return ipk.finish(v["name"])


def yupa(v):
    """Yupa: Vedic sacrificial post (Ashvamedha / soma yajna). Octagonal tapering wooden shaft on a square
    earthen footing, a ring-shaped chashala capital near the top, a kusha-grass girdle (rashana) at navel height
    and a red cloth band."""
    H = v.get("H", 3.2)
    m = v.get("wood", "sal_wood")
    ipk.box("footing", (0.6, 0.6, 0.12), (0, 0, 0), "mud", bevel=0.02)
    ipk.box("footing2", (0.44, 0.44, 0.06), (0, 0, 0.12), "mud", bevel=0.015)
    z0 = 0.18
    shaft = ipk.cyl("shaft", 0.11, H - 0.45, (0, 0, z0), m, segs=8, r2=0.085)
    shaft.rotation_euler = (0, 0, math.pi / 8)
    zt = z0 + H - 0.45
    # chashala: thick ring capital, then a short tapered tip above it
    V.solid("chashala", [(0, zt - 0.02), (0.12, zt - 0.02), (0.16, zt + 0.04), (0.16, zt + 0.1), (0.12, zt + 0.15),
                         (0, zt + 0.15)], m, segs=24, angle=35)
    V.solid("tip", [(0, zt + 0.15), (0.07, zt + 0.15), (0.05, zt + 0.25), (0, zt + 0.27)], m, segs=8, angle=20)
    # kusha girdle: three twisted turns at ~1.1 m (navel height of the sacrificer)
    zg = 1.1
    rg = 0.11 - (0.11 - 0.085) * (zg - z0) / (H - 0.45) + 0.008
    for k in range(3):
        ipk.torus(f"girdle{k}", rg, 0.011, (0, 0, zg + k * 0.022), "kusha", segs=32, rsegs=6)
    pts = bez = None
    del pts, bez
    for k, a in enumerate((-0.4, 0.3)):
        ipk.tube(f"tail{k}", [(rg * math.cos(a - 1.6), rg * math.sin(a - 1.6), zg),
                              (0.16 * math.cos(a - 1.6), 0.16 * math.sin(a - 1.6), zg - 0.15),
                              (0.2 * math.cos(a - 1.6), 0.2 * math.sin(a - 1.6), zg - 0.42)], 0.008, "kusha", segs=6)
    # red cloth band below the capital
    zr = zt - 0.25
    rr = 0.11 - (0.11 - 0.085) * (zr - z0) / (H - 0.45) + 0.004
    ipk.cyl("cloth", rr, 0.09, (0, 0, zr), "silk_red", segs=16)
    return ipk.finish(v["name"])


def vedi(v):
    """Vedi: low raised earthen yajna altar, waisted (broad at both ends, narrow middle), edged with a clay kerb,
    strewn with kusha grass, with a small square havan pit at the east end."""
    rnd = random.Random(8)
    L, Wb, Wn, h = v.get("L", 2.4), 1.4, 0.9, 0.16
    # outline in plan (x along length): waisted shape
    pts = []
    N = 24
    for i in range(N + 1):
        t = i / N
        x = -L / 2 + L * t
        w = Wn / 2 + (Wb - Wn) / 2 * (2 * t - 1) ** 2
        pts.append((x, w))
    outline = [(x, -w) for x, w in pts] + [(x, w) for x, w in reversed(pts)]
    import bmesh as bm_
    bm = bm_.new()
    bot = [bm.verts.new((x, y, 0)) for x, y in outline]
    top = [bm.verts.new((x * 0.985, y * 0.96, h)) for x, y in outline]
    n = len(outline)
    bm.faces.new(list(reversed(bot)))
    bm.faces.new(top)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot[i], bot[j], top[j], top[i]))
    bm_.ops.recalc_face_normals(bm, faces=bm.faces)
    plat = ipk.obj_from_bm("platform", bm, V.mat("mud"))
    md = plat.modifiers.new("bev", "BEVEL")
    md.width = 0.025
    md.segments = 2
    md.limit_method = "ANGLE"
    # clay kerb round the edge
    kerb = [(x * 0.99, y * 0.97, h + 0.012) for x, y in outline] + [(outline[0][0] * 0.99, outline[0][1] * 0.97, h + 0.012)]
    ipk.tube("kerb", kerb, 0.022, "clay_buff", segs=6)
    # kusha strewn on top (laid roughly along the length, eastward tips)
    for i in range(240):
        x = rnd.uniform(-L * 0.42, L * 0.28)
        tw = Wn / 2 + (Wb - Wn) / 2 * (2 * ((x + L / 2) / L) - 1) ** 2
        y = rnd.uniform(-tw * 0.8, tw * 0.8)
        a = rnd.uniform(-0.25, 0.25)
        l = rnd.uniform(0.25, 0.45)
        p0 = (x, y, h + 0.004)
        p1 = (x + l * math.cos(a), y + l * math.sin(a), h + 0.004)
        o = ipk.tube(f"k{i}", [p0, ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, h + 0.008 + 0.006 * rnd.random()), p1],
                     0.005, "kusha", segs=4)
        o.scale = (1, 1, 1)
    # square fire pit at the east (+X) end, small lit fire
    px = L / 2 - 0.36
    ipk.box("pitrim", (0.4, 0.4, 0.05), (px, 0, h), "brick", bevel=0.008)
    ipk.box("pitin", (0.3, 0.3, 0.052), (px, 0, h + 0.001), "ash")
    if v.get("fire", True):
        fire_core(px, 0, h + 0.05, 0.26, lit=True, scale=0.6, seed=21, fh=1.2)
    return ipk.finish(v["name"])


B = {}


def add(name, fn, var, notes):
    B[name] = (fn, dict(var, name=name), notes)


add("IPK_Rit_HavanKund_Brick_Lit", havan_kund, {},
    "Vedic havan kund, 1.0 m square: three stepped brick tiers (mekhala) round a 0.44 m pit; ash bed, "
    "samidh crib, emissive embers and flame tongues.")
add("IPK_Rit_HavanKund_Stone_Unlit", havan_kund, {"stone": "sandstone", "fire": False},
    "Havan kund in dressed Kuru sandstone, three tiers, unlit: ash bed and laid samidh sticks.")
add("IPK_Rit_HavanKund_Large_Lit", havan_kund, {"tiers": [(1.6, 0.12), (1.34, 0.12), (1.08, 0.12)], "pit": 0.7, "fill": 0.18, "fs": 1.5, "fh": 1.4},
    "Large royal yajna altar (1.6 m, 0.36 m tall), brick, lit: for Rajasuya / Ashvamedha scenes.")
add("IPK_Rit_HavanKund_Copper", copper_kund, {},
    "Portable copper havan kund: inverted stepped pyramid on four feet, small lit fire (~0.36 m incl. flames).")
add("IPK_Rit_Sruk", ladle, {"kind": "sruk"},
    "Sruk (juhu) offering ladle: 0.7 m carved wooden handle, beak-spouted bowl for pouring ghee into the fire.")
add("IPK_Rit_Sruva", ladle, {"kind": "sruva", "ghee": True},
    "Sruva: smaller wooden ladle with a round cup (ghee in it), used to take ghee from the pot.")
add("IPK_Rit_GheePot", ghee_pot, {},
    "Ajyasthali: brass ghee pot filled with ghee, a sruva resting across the rim.")
add("IPK_Rit_KushaMat", kusha_mat, {},
    "Kushasana: square seat mat of laid kusha grass stalks bound by five rope ties.")
add("IPK_Rit_SamidhBundle", samidh_bundle, {},
    "Bundle of samidh twigs (fire sticks) tied with red thread.")
add("IPK_Rit_KushaBundle", kusha_bundle, {},
    "Darbha / kusha grass bundle tied in the middle, ends splayed.")

add("IPK_Rit_Yupa_Post", yupa, {},
    "Yupa sacrificial post (3.3 m): octagonal tapering sal shaft on an earthen footing, chashala ring capital, "
    "kusha girdle, red cloth band (Ashvamedha / yajna grounds).")
add("IPK_Rit_Vedi_Altar", vedi, {},
    "Vedi: waisted raised earthen yajna altar (2.4 x 1.4 m) with clay kerb, strewn kusha and a lit brick fire pit "
    "at the east end.")

if __name__ == "__main__":
    ipk.run_cli(B, HERE)
