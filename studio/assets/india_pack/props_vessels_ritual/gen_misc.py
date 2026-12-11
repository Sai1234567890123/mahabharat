"""Puja / ashram extras: water conch on stand, hand bell and temple bell, dhoop dani and incense stand,
marigold garlands, kamandalu, paduka.

python3 gen_misc.py [out_dir] [--only Name,..] [--no-render]
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vrlib as V  # noqa: E402
from vrlib import ipk  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ipk.PALETTE["flower_yellow"] = ((0.95, 0.68, 0.03), 0.7, 0.0)
ipk.PALETTE["gourd"] = ((0.30, 0.17, 0.07), 0.55, 0.0)      # dried gourd / coconut-shell kamandalu
ipk.PALETTE["incense"] = ((0.12, 0.07, 0.05), 0.9, 0.0)


def place(objs, M):
    ipk.bpy.context.view_layer.update()
    for o in objs:
        o.matrix_world = M @ o.matrix_world


# ------------------------------------------------------------------ conch
def conch_parts(tag, L=0.2):
    """Shankha: fusiform body (canal to spire) along +X with spiral whorls on the spire and an aperture lip."""
    prof = [(0, 0), (0.008, 0.02), (0.02, 0.06), (0.042, 0.11), (0.05, 0.13), (0.046, 0.15), (0.03, 0.17),
            (0.016, 0.185), (0.006, 0.196), (0, 0.2)]
    prof = [(r * L / 0.2, z * L / 0.2) for r, z in prof]
    body = V.solid(tag + "_body", V.spline(prof, 4), "shell", segs=28, angle=70)
    # subtle squash so it is not perfectly round
    for v in body.data.vertices:
        v.co.y *= 0.86
    parts = [body]
    # whorls: helix tube around the spire, shrinking toward the tip
    pts = []
    N = 90
    for i in range(N + 1):
        t = i / N
        z = (0.142 + 0.055 * t) * L / 0.2
        rr = V.r_at(V.spline(prof, 4), z) or 0.003
        a = t * 2 * math.pi * 3.2
        pts.append(((rr + 0.0015) * math.cos(a), (rr + 0.0015) * math.sin(a) * 0.86, z))
    w = ipk.tube(tag + "_whorl", pts, 0.0028 * L / 0.2, "shell", segs=6)
    ipk.smooth(w, 70)
    parts.append(w)
    # aperture: flare the body wall outward on the -Y side into a lip wing along the body (no separate part),
    # then lay a pink inner mouth just inside it
    z0, z1 = 0.03 * L / 0.2, 0.15 * L / 0.2
    for vv in body.data.vertices:
        if z0 < vv.co.z < z1:
            a = math.atan2(vv.co.y, vv.co.x)
            g = max(0.0, math.cos(a + math.pi / 2)) ** 3          # 1 at -Y, falls off to the sides
            t = (vv.co.z - z0) / (z1 - z0)
            f = math.sin(math.pi * t ** 0.8) * 0.45 * g
            vv.co.y *= 1 + f
            vv.co.x *= 1 + 0.25 * f
    ipk.PALETTE.setdefault("shell_pink", ((0.85, 0.55, 0.45), 0.3, 0.0))
    mouth = ipk.sphere(tag + "_mouth", 1.0, (0.0, -0.05 * L / 0.2, 0.1 * L / 0.2), "shell_pink", segs=16,
                       rings=10, scale=(0.012 * L / 0.2, 0.0055 * L / 0.2, 0.036 * L / 0.2))
    parts.append(mouth)
    # lay it along X
    place(parts, Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Translation((0, 0, -L / 2)))
    return parts


def conch_stand(v):
    m = v.get("metal", "brass")
    L = 0.2
    base = [(0, 0), (0.06, 0), (0.062, 0.006), (0.05, 0.014), (0.03, 0.02), (0.014, 0.03), (0.012, 0.05),
            (0.02, 0.058), (0.012, 0.064), (0, 0.064)]
    V.solid("base", V.spline(base, 3), m, segs=32)
    # T-bar and two U cradles holding the conch lengthwise along X
    ipk.cyl("bar", 0.006, 0.12, (-0.06, 0, 0.064), m, segs=10, rot=(0, math.pi / 2, 0))
    o = [o for o in ipk.bpy.context.scene.objects if o.name == "bar"][0]
    o.location = (-0.06, 0, 0.068)
    zc = 0.068 + 0.05
    for k, x in enumerate((-0.05, 0.05)):
        pts = []
        for i in range(13):
            a = math.pi + math.pi * i / 12
            pts.append((x, 0.047 * math.cos(a) * 0.95, zc + 0.047 * math.sin(a)))
        t = ipk.tube(f"cradle{k}", pts, 0.0045, m, segs=8)
        ipk.smooth(t, 70)
        for s in (-1, 1):
            ipk.sphere(f"knob{k}{s}", 0.007, (x, s * 0.045, zc), m, segs=10, rings=6)
    parts = conch_parts("conch", L)
    place(parts, Matrix.Translation((0, 0, zc + 0.002)))
    if v.get("water"):
        pass
    return ipk.finish(v["name"])


# ------------------------------------------------------------------ bells
def bell_body(tag, R, H, m, segs=40, wall=0.004):
    prof = [(R * 0.18, H), (R * 0.4, H * 0.97), (R * 0.58, H * 0.86), (R * 0.64, H * 0.65), (R * 0.7, H * 0.4),
            (R * 0.82, H * 0.2), (R * 0.97, H * 0.06), (R, 0.0)]
    inner_up = V._off2d(list(reversed(prof)), wall)
    full = [(0, H + 0.002)] + prof + [(R - wall * 0.3, -0.001)] + inner_up + [(0, H - wall)]
    o = ipk.lathe(tag, full, m, segs=segs)
    ipk.smooth(o, 50)
    return o


def hand_bell(v):
    """Puja ghanta: flared brass bell, knopped handle with lotus-bud and disc finial, clapper inside."""
    m = v.get("metal", "brass")
    R, H = 0.045, 0.085
    b = bell_body("bell", R, H, m)
    ipk.torus("lipring", R * 0.995, 0.0025, (0, 0, 0.002), m, segs=40, rsegs=6)
    ipk.torus("band", R * 0.68, 0.0018, (0, 0, H * 0.45), m, segs=40, rsegs=5)
    handle = [(0, H - 0.002), (0.012, H), (0.016, H + 0.008), (0.008, H + 0.014), (0.007, H + 0.03),
              (0.013, H + 0.036), (0.008, H + 0.042), (0.0075, H + 0.07), (0.014, H + 0.078), (0.016, H + 0.086),
              (0.009, H + 0.096), (0.0045, H + 0.108), (0, H + 0.112)]
    V.solid("handle", V.spline(handle, 2), m, segs=20)
    # small wheel (chakra) disc on the finial, edge-on to the front
    ipk.torus("disc", 0.012, 0.0022, (0, 0, H + 0.123), m, segs=20, rsegs=5, rot=(math.pi / 2, 0, 0))
    for i in range(6):
        a = math.pi * i / 6
        ipk.cyl(f"spoke{i}", 0.0012, 0.024, (0, 0, 0), m, segs=6).matrix_world = (
            Matrix.Translation((0, 0, H + 0.123)) @ Matrix.Rotation(a, 4, "Y") @ Matrix.Translation((0, 0, -0.012)))
    # clapper
    ipk.cyl("rod", 0.0015, H * 0.7, (0, 0, H * 0.2), "iron", segs=6)
    ipk.sphere("clapper", 0.008, (0, 0, H * 0.2), m, segs=12, rings=8)
    b.location.z = 0.0
    return ipk.finish(v["name"])


def temple_bell(v):
    """Large hanging temple bell on a chain with a ring top and a long clapper with a tassel-weight."""
    m = v.get("metal", "bronze")
    R, H = 0.16, 0.3
    z0 = 0.04
    b = bell_body("bell", R, H, m, segs=48, wall=0.008)
    b.location.z = z0
    ipk.torus("lipring", R * 0.995, 0.007, (0, 0, z0 + 0.004), m, segs=48, rsegs=6)
    for k, zz in enumerate((0.12, 0.2)):
        ipk.torus(f"band{k}", V.r_at([(R, 0), (R * 0.82, H * 0.2), (R * 0.7, H * 0.4), (R * 0.64, H * 0.65)], zz) or R * 0.7,
                  0.004, (0, 0, z0 + zz), m, segs=48, rsegs=5)
    ipk.torus("crown", 0.035, 0.012, (0, 0, z0 + H + 0.03), m, segs=24, rsegs=8, rot=(math.pi / 2, 0, 0))
    ipk.cyl("rod", 0.006, H * 0.85, (0, 0, z0 - 0.03), "iron", segs=8)
    V.solid("clapper", [(0, 0), (0.02, 0.01), (0.03, 0.04), (0.02, 0.07), (0, 0.08)], m, segs=16, loc=(0, 0, z0 - 0.04))
    # hanging chain to a hook above
    from gen_lamps import chain
    chain("ch", (0, 0, z0 + H + 0.06), (0, 0, z0 + H + 0.6), link=0.05, wire=0.006, material="iron")
    return ipk.finish(v["name"])


# ------------------------------------------------------------------ incense
def dhoop_dani(v):
    """Dhoop dani: footed brass bowl with a long flat handle, smouldering coals and resin smoke-less."""
    m = v.get("metal", "brass")
    foot = [(0, 0), (0.04, 0), (0.042, 0.006), (0.02, 0.02), (0.014, 0.05), (0.02, 0.056), (0, 0.056)]
    V.solid("foot", V.spline(foot, 2), m, segs=28)
    V.vessel("bowl", [(0, 0), (0.03, 0.002), (0.055, 0.02), (0.065, 0.045), (0.068, 0.05)], wall=0.003,
             material=m, segs=36).location = (0, 0, 0.052)
    # handle: flat strap rising out the back, scrolled end
    pts = [(0, 0.05, 0.096), (0, 0.1, 0.1), (0, 0.15, 0.115), (0, 0.19, 0.13), (0, 0.21, 0.14)]
    h = ipk.tube("handle", [(x, y, z / 0.45) for x, y, z in pts], 0.007, m, segs=8)
    h.scale = (1.4, 1, 0.45)       # flatten the strap; z pre-divided so it stays attached to the rim
    ipk.torus("scroll", 0.012, 0.004, (0, 0.222, 0.142), m, segs=16, rsegs=5, rot=(0, math.pi / 2, 0))
    # coals and resin lumps
    rnd = random.Random(4)
    V.solid("ash", [(0, 0.08), (0.05, 0.08), (0.03, 0.09), (0, 0.092)], "ash", segs=20)
    for k in range(9):
        a = rnd.uniform(0, 6.28)
        d = rnd.uniform(0, 0.03)
        e = ipk.sphere(f"coal{k}", rnd.uniform(0.008, 0.012), (d * math.cos(a), d * math.sin(a), 0.09),
                       "ember" if k % 3 else "teak_dark", segs=8, rings=5, scale=(1, 0.8, 0.6))
        ipk.smooth(e, 80)
    return ipk.finish(v["name"])


def incense_stand(v):
    """Agarbatti stand: small lotus dish with a central holder, five sticks with glowing tips."""
    m = v.get("metal", "brass")
    dish = [(0, 0), (0.05, 0), (0.06, 0.008), (0.065, 0.014)]
    o = V.vessel("dish", dish, wall=0.002, material=m, segs=40)
    for vv in o.data.vertices:
        a = math.atan2(vv.co.y, vv.co.x)
        r = math.hypot(vv.co.x, vv.co.y)
        k = 1 + 0.08 * abs(math.cos(4 * a)) * (r / 0.065) ** 3
        vv.co.x *= k
        vv.co.y *= k
    V.solid("holder", [(0, 0), (0.016, 0), (0.012, 0.012), (0.008, 0.03), (0.012, 0.034), (0, 0.036)], m, segs=20)
    for i in range(5):
        a = 2 * math.pi * i / 5
        tilt = 0.18
        d = Vector((math.sin(tilt) * math.cos(a), math.sin(tilt) * math.sin(a), math.cos(tilt)))
        p0 = Vector((0, 0, 0.02))
        p1 = p0 + d * 0.06
        p2 = p0 + d * 0.22
        ipk.tube(f"stick{i}", [tuple(p0), tuple(p1)], 0.0011, "bamboo", segs=5)
        ipk.tube(f"coat{i}", [tuple(p1), tuple(p2 - d * 0.004)], 0.0019, "incense", segs=6)
        ipk.tube(f"tip{i}", [tuple(p2 - d * 0.004), tuple(p2)], 0.0019, "ember", segs=6)
    # fallen ash
    for i in range(6):
        ipk.box(f"ashb{i}", (0.004, 0.012, 0.002), (0.02 * math.cos(i), 0.025 * math.sin(i * 1.7), 0.002), "ash",
                rot=(0, 0, i))
    return ipk.finish(v["name"])


# ------------------------------------------------------------------ garlands
def garland_path(kind, n):
    pts = []
    if kind == "hang":      # U-shaped hanging garland, ends at the top, 0.9 m drop
        for i in range(n):
            t = i / (n - 1)
            x = -0.22 + 0.44 * t
            z = 1.05 - 0.88 * math.sin(math.pi * t) ** 0.85
            pts.append(Vector((x * (1 + 0.3 * math.sin(math.pi * t)), 0, z)))
    else:                   # closed offering garland lying in an irregular loop
        for i in range(n):
            a = 2 * math.pi * i / n
            r = 0.16 * (1 + 0.06 * math.sin(3 * a))
            pts.append(Vector((r * math.cos(a) * 1.25, r * math.sin(a), 0.028)))
    return pts


def garland(v):
    rnd = random.Random(7)
    kind = v.get("kind", "hang")
    n = v.get("n", 64)
    pts = garland_path(kind, n)
    if kind == "hang":
        # tie cords at each end, up to a hook height
        for k, p in enumerate((pts[0], pts[-1])):
            ipk.tube(f"cord{k}", [tuple(p), tuple(p + Vector((0, 0, 0.06)))], 0.0015, "string_red", segs=5)
    cols = v.get("cols", ("flower_mari", "flower_mari", "flower_yellow"))
    for i, p in enumerate(pts):
        m = cols[(i // 2) % len(cols)]
        r = 0.022 if m != "jasmine" else 0.012
        o = V.marigold(f"f{i}", tuple(p + Vector((rnd.uniform(-0.003, 0.003), rnd.uniform(-0.003, 0.003), 0))),
                       r=r, material=m, seed=i)
        o.rotation_euler = (rnd.uniform(0, 3), rnd.uniform(0, 3), 0)
        if i % 8 == 0:
            d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
            side = d.cross(Vector((0, 1, 0))).normalized() if kind == "hang" else d.cross(Vector((0, 0, 1)))
            V.leaf(f"lf{i}", tuple(p), tuple(side + Vector((0, 0, -0.2))), 0.06, 0.025, droop=0.3, n=6)
    if kind == "hang":
        # bottom tassel bunch of marigolds and a red tassel
        b = pts[n // 2]
        V.solid("tassel", [(0, 0), (0.012, 0.0), (0.006, 0.05), (0.004, 0.06), (0, 0.062)], "string_red", segs=10,
                loc=(b.x, b.y, b.z - 0.085))
        V.marigold("fb", (b.x, b.y, b.z - 0.03), r=0.024, seed=99)
    return ipk.finish(v["name"])


# ------------------------------------------------------------------ kamandalu
def kamandalu(v):
    """Rishi's water pot: round body, short neck, forward spout, handle arching over the top."""
    m = v.get("mat", "gourd")
    prof = [(0, 0), (0.035, 0), (0.06, 0.012), (0.085, 0.045), (0.092, 0.08), (0.085, 0.115), (0.06, 0.145),
            (0.035, 0.16), (0.028, 0.168), (0.03, 0.176), (0.034, 0.18)]
    body = V.vessel("body", V.spline(prof, 3), wall=0.004, material=m, segs=36)
    if m == "gourd":
        V.handmade(body, 0.015, 3)
    # spout toward -Y (front), rising
    sp = [(0, -0.06, 0.1), (0, -0.095, 0.12), (0, -0.12, 0.145), (0, -0.135, 0.165)]
    rr = [0.012, 0.009, 0.007, 0.0055]
    bm = bmesh.new()
    rings = []
    for k, p in enumerate(sp):
        p = Vector(p)
        t = (Vector(sp[min(k + 1, 3)]) - Vector(sp[max(k - 1, 0)])).normalized()
        u = t.cross(Vector((1, 0, 0))).normalized()
        w = t.cross(u).normalized()
        rings.append([bm.verts.new(p + rr[k] * (math.cos(2 * math.pi * i / 12) * u + math.sin(2 * math.pi * i / 12) * w))
                      for i in range(12)])
    for k in range(3):
        for i in range(12):
            j = (i + 1) % 12
            bm.faces.new((rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]))
    bm.faces.new(list(reversed(rings[0])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = ipk.obj_from_bm("spout", bm, V.mat(m))
    ipk.smooth(o, 60)
    # handle arching over the mouth from front shoulder to back shoulder
    pts = []
    for i in range(17):
        a = math.pi * i / 16
        pts.append((0, -0.055 * math.cos(a), 0.17 + 0.1 * math.sin(a)))
    pts = [(0, -0.058, 0.14)] + pts[1:-1] + [(0, 0.058, 0.14)]
    h = ipk.tube("handle", pts, 0.006, m if m != "gourd" else "rope", segs=8)
    ipk.smooth(h, 70)
    if m == "gourd":
        # rope bindings where the handle meets the neck
        for k, y in enumerate((-0.05, 0.05)):
            ipk.torus(f"bind{k}", 0.033, 0.003, (0, 0, 0.165), "rope", segs=20, rsegs=5)
            break
    return ipk.finish(v["name"])


# ------------------------------------------------------------------ paduka
def foot_outline(L=0.27, W=0.1, n=32):
    """Rounded foot-shaped sole: superellipse, broad ball at the front (-Y), narrower heel."""
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        s, c = math.sin(a), math.cos(a)
        x = math.copysign(abs(s) ** 0.7, s) * W / 2
        y = -math.copysign(abs(c) ** 0.8, c) * L / 2
        k = 1.0 + 0.12 * (-c) + 0.05 * math.sin(a) * (-c)   # wider ball, tiny inward instep
        pts.append((x * k, y))
    return pts


def paduka_one(tag, x, mirror=1, m="teak", knob="brass"):
    import bmesh as bm_
    bm = bm_.new()
    outline = [(px * mirror + 0.012 * mirror * (py / 0.135) ** 2 * 0, py) for px, py in foot_outline()]
    H = 0.022
    bot = [bm.verts.new((px, py, 0.0)) for px, py in outline]
    top = [bm.verts.new((px, py, H)) for px, py in outline]
    bm.faces.new(list(reversed(bot)))
    bm.faces.new(top)
    n = len(outline)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot[i], bot[j], top[j], top[i]))
    bm_.ops.recalc_face_normals(bm, faces=bm.faces)
    sole = ipk.obj_from_bm(tag + "_sole", bm, V.mat(m))
    md = sole.modifiers.new("bev", "BEVEL")
    md.width = 0.004
    md.segments = 2
    sole.location.x = x
    # raised toe-post (knob) between big toe and second toe
    V.solid(tag + "_post", [(0, 0), (0.005, 0), (0.004, 0.018), (0.0085, 0.024), (0.009, 0.03), (0.005, 0.035),
                            (0, 0.036)], knob, segs=14, loc=(x - mirror * 0.018, -0.088, H))
    # carved heel ring, and two cross teeth (blocks) underneath that lift the sole
    ipk.torus(tag + "_heel", 0.03, 0.003, (x, 0.085, H), m, segs=20, rsegs=5)
    sole.location.z = 0.018
    for k, y in enumerate((-0.07, 0.075)):
        ipk.box(tag + f"_tooth{k}", (0.075 if k == 0 else 0.06, 0.03, 0.019), (x, y, 0), m, bevel=0.003)
    for o in ipk.bpy.context.scene.objects:
        if o.name.startswith(tag + "_post") or o.name.startswith(tag + "_heel"):
            o.location.z += 0.018
    return sole


def paduka(v):
    paduka_one("L", -0.07, -1, v.get("mat", "teak"), v.get("knob", "brass"))
    paduka_one("R", 0.07, 1, v.get("mat", "teak"), v.get("knob", "brass"))
    return ipk.finish(v["name"])


B = {}


def add(name, fn, var, notes):
    B[name] = (fn, dict(var, name=name), notes)


add("IPK_Rit_Conch_OnStand", conch_stand, {},
    "Water shankha (0.2 m conch, whorled spire, flared aperture lip) resting on a brass cradle stand.")
add("IPK_Rit_Ghanta_Hand", hand_bell, {},
    "Puja hand bell (ghanta), brass, 0.22 m: flared bell, knopped handle, wheel finial, clapper.")
add("IPK_Rit_Ghanta_Temple", temple_bell, {},
    "Large bronze temple bell (0.32 m dia) hung on an iron chain, iron clapper rod.")
add("IPK_Rit_DhoopDani", dhoop_dani, {},
    "Dhoop dani censer: footed brass bowl with a scrolled strap handle, ash and glowing coals.")
add("IPK_Rit_IncenseStand", incense_stand, {},
    "Agarbatti stand: lotus-edged brass dish, central holder, five incense sticks with glowing tips.")
add("IPK_Rit_Garland_Hanging", garland, {"kind": "hang", "n": 120},
    "Hanging marigold garland (~1 m drop): orange and yellow marigolds with mango leaves, red tassel.")
add("IPK_Rit_Garland_Offering", garland, {"kind": "loop", "n": 84, "cols": ("flower_mari", "rose", "jasmine")},
    "Closed offering garland lying flat: marigold, rose and jasmine with leaves (~0.42 m).")
add("IPK_Rit_Kamandalu_Gourd", kamandalu, {"mat": "gourd"},
    "Rishi's kamandalu of dried gourd: round body, forward spout, rope handle arching over the mouth.")
add("IPK_Rit_Kamandalu_Brass", kamandalu, {"mat": "brass"},
    "Brass kamandalu with spout and arched brass handle.")
add("IPK_Rit_Paduka_Wood", paduka, {},
    "Pair of wooden paduka (toe-post sandals), teak with brass toe knobs (0.27 m).")
add("IPK_Rit_Paduka_Royal", paduka, {"mat": "silver", "knob": "gold"},
    "Royal paduka pair in silver with gold toe knobs.")

if __name__ == "__main__":
    ipk.run_cli(B, HERE)
