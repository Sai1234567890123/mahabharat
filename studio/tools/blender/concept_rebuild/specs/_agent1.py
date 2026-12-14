"""Agent 1 helpers for concept rebuild specs."""
import math
import random

from mathutils import Vector


def embers(k, center, spread, n=120, color=(1.0, 0.45, 0.12), strength=14.0, seed=0, name="embers", length=(0.15, 0.5),
           width=(0.02, 0.05), dir=(0, 0, 1), up=(0, 1, 0)):
    """rising embers: small glowing streaks pointing up (2D ember look)"""
    rnd = random.Random(seed)
    m = k.emission(name + "_m", color, strength)
    out = []
    for i in range(n):
        p0 = Vector(center) + Vector([rnd.uniform(-s, s) for s in spread])
        d = (Vector(dir).normalized() + Vector((rnd.uniform(-0.15, 0.15), rnd.uniform(-0.1, 0.1), rnd.uniform(-0.1, 0.1)))
             ).normalized() * rnd.uniform(*length)
        out.append(k.ribbon(f"{name}{i}", [p0, p0 + d], [rnd.uniform(*width), 0.0], m, up=up))
    o = k.join(out, name)
    o.visible_shadow = False
    return o


def ash_splinters(k, center, spread, n=60, color=(0.05, 0.04, 0.035), seed=1, name="ash", size=(0.2, 0.6)):
    """dark ash flakes / wood splinters tumbling up"""
    rnd = random.Random(seed)
    m = k.mat(name + "_m", color, rough=0.9)
    out = []
    for i in range(n):
        p0 = Vector(center) + Vector([rnd.uniform(-s, s) for s in spread])
        d = Vector([rnd.uniform(-1, 1) for _ in range(3)]).normalized() * rnd.uniform(*size)
        out.append(k.ribbon(f"{name}{i}", [p0, p0 + d], [rnd.uniform(0.03, 0.08), 0.005], m, up=(0, 1, 0)))
    o = k.join(out, name)
    return o


def broken_wheel(k, loc, r=1.4, face=0.0, tilt=(0, 0, 0), keep=0.65, m=None, name="broken_wheel", spokes=12, seed=0):
    """chariot wheel with missing spokes and a broken rim arc (keep = fraction of rim left)"""
    rnd = random.Random(seed)
    P = []
    seg = 36
    n_keep = int(seg * keep)
    pts = [(0, math.cos(2 * math.pi * i / seg) * r, math.sin(2 * math.pi * i / seg) * r) for i in range(n_keep + 1)]
    rim = k.ribbon(name + "_rim", pts, [r * 0.12] * len(pts), m, up=(1, 0, 0))
    sol = rim.modifiers.new("sol", "SOLIDIFY"); sol.thickness = r * 0.08
    P.append(rim)
    P.append(k.cyl(name + "_hub", r * 0.16, r * 0.5, (0, 0, 0), m, rot=(0, 90, 0), seg=16))
    for i in range(spokes):
        if rnd.random() < 0.3:
            continue
        a = 360 * i / spokes
        L = r if (i / spokes) < keep else r * rnd.uniform(0.3, 0.7)
        sp = k.cyl(name + f"_sp{i}", r * 0.035, L, (0, 0, 0), m, seg=6, r2=r * 0.02)
        sp.rotation_euler = (math.radians(a - 90), 0, 0)
        sp.location = (0, math.cos(math.radians(a)) * L / 2, math.sin(math.radians(a)) * L / 2)
        P.append(sp)
    w = k.join(P, name)
    w.location = loc
    w.rotation_euler = (math.radians(tilt[0]), math.radians(tilt[1]), math.radians(face + tilt[2]))
    return w


def ring_of_soldiers(k, center, radius, a0, a1, n, kind="krk_kaurava_soldier", m=None, seed=0, tag_name="crowd", scale=1.0):
    """soldiers on an arc around center, facing inward"""
    rnd = random.Random(seed)
    c = Vector(center)
    roots = []
    src = None
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * i / max(1, n - 1) + rnd.uniform(-2, 2))
        rr = radius * rnd.uniform(0.92, 1.08)
        p = c + Vector((math.cos(a) * rr, math.sin(a) * rr, 0))
        d = c - p
        face = math.degrees(math.atan2(d.x, -d.y))  # front is -Y: face toward center
        if src is None:
            src = k.kit(kind, p, face, scale * rnd.uniform(0.95, 1.05), m)
            roots.append(src)
        else:
            roots.append(k.instance(src, p, face, scale * rnd.uniform(0.93, 1.05)))
    for r in roots:
        k.tag(r, tag_name)
    return roots


def raised_hands_figure(k, loc, m, face=0.0, h=1.75, seed=0, name="praying"):
    """cheap low-poly silhouette of a soldier with both arms lifted (reverent awe), seen from any side"""
    rnd = random.Random(seed)
    x, y, z = loc
    s = h / 1.75
    P = [k.cyl(name + "_legs", 0.16 * s, 0.85 * s, (0, 0, 0), m, seg=8, r2=0.2 * s),
         k.cyl(name + "_torso", 0.21 * s, 0.6 * s, (0, 0, 0.85 * s), m, seg=8, r2=0.24 * s),
         k.sphere(name + "_head", 0.12 * s, (0, 0, 1.6 * s), m, seg=10),
         k.cyl(name + "_helmet", 0.11 * s, 0.14 * s, (0, 0, 1.66 * s), m, seg=8, r2=0.02 * s)]
    for sx in (-1, 1):
        spread = rnd.uniform(0.25, 0.55)
        a = Vector((sx * spread, rnd.uniform(-0.2, 0.1), 1.0)).normalized()
        sh = Vector((sx * 0.24 * s, 0, 1.4 * s))
        arm = k.cyl(name + f"_arm{sx}", 0.05 * s, 0.68 * s, (0, 0, 0), m, seg=6, r2=0.04 * s)
        arm.location = sh
        arm.rotation_euler = a.to_track_quat("Z", "Y").to_euler()
        P.append(arm)
        P.append(k.sphere(name + f"_hand{sx}", 0.055 * s, tuple(sh + a * 0.7 * s), m, seg=8))
    if rnd.random() < 0.5:   # spear held up in one hand
        P.append(k.cyl(name + "_spear", 0.015 * s, 2.6 * s, (sx * 0.3 * s, 0, 0.2 * s), m, seg=5))
    o = k.join(P, name)
    o.location = (x, y, z)
    o.rotation_euler = (0, 0, math.radians(face))
    return o


def mashal(k, top, m_pole, flame_m, h=1.6, lean=(0, 0, 0), name="mashal", light=True, energy=60.0,
           color=(1.0, 0.55, 0.18)):
    """flaming mashal torch: pole ending at `top`, rag head and a tall flame tongue; optional warm point light"""
    t = Vector(top)
    d = Vector((lean[0], lean[1], 1.0)).normalized()
    base = t - d * h
    P = [k.cyl(name + "_pole", 0.03, h, (0, 0, 0), m_pole, seg=6)]
    P[0].location = base
    P[0].rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    P.append(k.sphere(name + "_rag", 0.08, tuple(t), m_pole, seg=8, scale=(1, 1, 1.4)))
    fl = []
    for j, (r, hh, off) in enumerate(((0.13, 0.55, 0.0), (0.08, 0.38, 0.06), (0.07, 0.3, -0.05))):
        c = k.cyl(name + f"_flame{j}", r, hh, (t.x + off, t.y, t.z + 0.05), flame_m, seg=8, r2=0.0)
        fl.append(c)
    flame = k.join(fl, name + "_flame")
    flame.visible_shadow = False
    pole = k.join(P, name + "_pole")
    if light:
        k.light("POINT", (t.x, t.y, t.z + 0.35), color=color, energy=energy, size=0.25)
    return pole, flame


def torch_bearer(k, loc, m, face=0.0, h=1.75, seed=0, name="bearer", hand="R", robe=True):
    """low-poly silhouette figure (priest/warrior) with one arm raised forward holding a torch; returns (obj, hand_pt)"""
    rnd = random.Random(seed)
    s = h / 1.75
    P = [k.cyl(name + "_legs", 0.17 * s if not robe else 0.3 * s, 0.85 * s, (0, 0, 0), m, seg=10, r2=0.2 * s),
         k.cyl(name + "_torso", 0.21 * s, 0.6 * s, (0, 0, 0.85 * s), m, seg=8, r2=0.24 * s),
         k.sphere(name + "_head", 0.12 * s, (0, 0, 1.6 * s), m, seg=10)]
    if rnd.random() < 0.5:
        P.append(k.cyl(name + "_tuft", 0.07 * s, 0.12 * s, (0, 0, 1.7 * s), m, seg=8, r2=0.0))
    else:
        P.append(k.cyl(name + "_helmet", 0.11 * s, 0.16 * s, (0, 0, 1.66 * s), m, seg=8, r2=0.02 * s))
    sx = 1 if hand == "R" else -1
    sh = Vector((sx * 0.24 * s, 0, 1.4 * s))
    a = Vector((sx * 0.2, -0.35, 0.9)).normalized()
    arm = k.cyl(name + "_arm", 0.05 * s, 0.62 * s, (0, 0, 0), m, seg=6, r2=0.04 * s)
    arm.location = sh
    arm.rotation_euler = a.to_track_quat("Z", "Y").to_euler()
    P.append(arm)
    hand_l = sh + a * 0.62 * s
    o_sh = Vector((-sx * 0.24 * s, 0, 1.4 * s))
    b = Vector((-sx * 0.15, 0.1, -1.0)).normalized()
    arm2 = k.cyl(name + "_arm2", 0.05 * s, 0.6 * s, (0, 0, 0), m, seg=6, r2=0.04 * s)
    arm2.location = o_sh
    arm2.rotation_euler = b.to_track_quat("Z", "Y").to_euler()
    P.append(arm2)
    o = k.join(P, name)
    rot = math.radians(face)
    import mathutils
    R = mathutils.Matrix.Rotation(rot, 4, "Z")
    o.location = loc
    o.rotation_euler = (0, 0, rot)
    return o, Vector(loc) + (R @ hand_l)


def open_rays(k, apex, target, n=12, length=60, spread=8.0, width=(0.5, 4.0), color=(1, 0.8, 0.4), strength=3.0, seed=0,
              name="rays"):
    """like k.light_rays but open-ended cones (no cap disc at the wide end, which reads as a flat disc facing the camera)"""
    import bmesh
    from mathutils import Matrix
    rnd = random.Random(seed)
    apex, target = Vector(apex), Vector(target)
    axis = (target - apex).normalized()
    m = k.glow_falloff(name + "_m", color, strength, 2.5)
    out = []
    for i in range(n):
        d = (axis + Vector([rnd.uniform(-1, 1) for _ in range(3)]) * math.tan(math.radians(spread))).normalized()
        L = length * rnd.uniform(0.6, 1.0)
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=False, cap_tris=False, segments=16, radius1=rnd.uniform(*width), radius2=0.02,
                              depth=L, matrix=Matrix.Translation((0, 0, L / 2)))
        o = k.mesh_obj(f"{name}{i}", bm, m, smooth=True)
        o.location = apex + d * L
        o.rotation_euler = (-d).to_track_quat("Z", "Y").to_euler()
        o.visible_shadow = False
        out.append(o)
    return out


# ------------------------------------------------------------------ wave 2 helpers (CON-0023..0029, REF-0007..0011)
def bone_pt(h, names, end="head"):
    """world position of the first pose bone found in names (head or tail)"""
    import bpy
    bpy.context.view_layer.update()
    for n in names:
        pb = h.pb.get(n) if hasattr(h.pb, "get") else None
        if pb is not None:
            return h.rig.matrix_world @ (pb.head if end == "head" else pb.tail)
    return None


def bird(k, loc, span, m, face=0.0, flap=0.3, pitch=0.0, bank=0.0, name="bird", feathers=0, tail=True):
    """bird seen from any side: ellipsoid body, two swept tapered wings (flap = wingtip lift as fraction of span),
    optional primary feather fingers. Flies along +Y before rotation (back to a camera at -Y)."""
    s = span
    P = [k.sphere(name + "_body", s * 0.07, (0, 0, 0), m, seg=12, scale=(0.8, 2.6, 0.8)),
         k.sphere(name + "_head", s * 0.045, (0, s * 0.2, s * 0.02), m, seg=10)]
    for sx in (-1, 1):
        pts = [(sx * s * 0.04, 0.0, 0), (sx * s * 0.2, -s * 0.02, s * flap * 0.25), (sx * s * 0.36, -s * 0.06, s * flap * 0.6),
               (sx * s * 0.5, -s * 0.14, s * flap)]
        P.append(k.ribbon(name + f"_w{sx}", pts, [s * 0.26, s * 0.24, s * 0.18, s * 0.06], m, up=(0, 0, 1)))
        for j in range(feathers):
            a = j / max(1, feathers - 1)
            p0 = Vector((sx * s * (0.36 + 0.12 * a), -s * (0.06 + 0.06 * a), s * flap * (0.6 + 0.4 * a)))
            p1 = p0 + Vector((sx * s * 0.08, -s * (0.06 + 0.08 * a), s * flap * 0.1))
            P.append(k.ribbon(name + f"_f{sx}{j}", [p0, p1], [s * 0.035, s * 0.008], m, up=(0, 0, 1)))
    if tail:
        P.append(k.ribbon(name + "_tail", [(0, -s * 0.15, 0), (0, -s * 0.3, -s * 0.01)], [s * 0.05, s * 0.14], m, up=(0, 0, 1)))
    o = k.join(P, name)
    o.location = loc
    o.rotation_euler = (math.radians(pitch), math.radians(bank), math.radians(face))
    return o


def flock(k, center, spread, n, span=(0.6, 1.4), m=None, seed=0, name="flock", spiral=0.0, face_mode="random"):
    """many small birds joined into one object; spiral>0 arranges them on a rising helix around center"""
    rnd = random.Random(seed)
    c = Vector(center)
    B = []
    for i in range(n):
        if spiral:
            t = i / n
            a = t * spiral * 2 * math.pi + rnd.uniform(-0.3, 0.3)
            r = spread[0] * (0.4 + 0.6 * rnd.random())
            p = c + Vector((math.cos(a) * r, math.sin(a) * r * spread[1] / spread[0], (t - 0.5) * 2 * spread[2] + rnd.uniform(-1, 1)))
            f = math.degrees(a) + 180
        else:
            p = c + Vector([rnd.uniform(-x, x) for x in spread])
            f = rnd.uniform(0, 360)
        B.append(bird(k, tuple(p), rnd.uniform(*span), m, face=f, flap=rnd.uniform(-0.15, 0.4), bank=rnd.uniform(-30, 30),
                      name=f"{name}{i}", tail=False))
    return k.join(B, name)


def bolt(k, p0, p1, m, width=0.15, jag=0.12, segs=14, seed=0, branches=3, name="bolt", up=(0, 1, 0)):
    """jagged lightning ribbon from p0 to p1 with a few forks"""
    rnd = random.Random(seed)
    p0, p1 = Vector(p0), Vector(p1)
    L = (p1 - p0).length
    def path(a, b, n, w):
        pts = [a]
        for i in range(1, n):
            t = i / n
            pts.append(a.lerp(b, t) + Vector([rnd.uniform(-1, 1) for _ in range(3)]) * (a - b).length * jag)
        pts.append(b)
        return pts, [w * (1 - 0.6 * i / n) for i in range(n + 1)]
    pts, ws = path(p0, p1, segs, width)
    out = [k.ribbon(name, pts, ws, m, up=up)]
    for j in range(branches):
        a = pts[rnd.randint(2, segs - 3)]
        b = a + ((p1 - p0).normalized() + Vector([rnd.uniform(-1, 1) for _ in range(3)])).normalized() * L * rnd.uniform(0.15, 0.3)
        bp, bw = path(a, b, 6, width * 0.5)
        out.append(k.ribbon(name + f"_br{j}", bp, bw, m, up=up))
    o = k.join(out, name)
    o.visible_shadow = False
    return o


def cracks(k, center, n=9, r=3.0, m=None, z=0.012, seed=0, name="cracks", width=0.05, gen=3):
    """spiderweb black-ink fissures: branching random walks out from center, flat on the ground"""
    rnd = random.Random(seed)
    c = Vector(center)
    out = []
    def walk(p, ang, L, w, g, idx):
        pts, ws = [p.copy()], [w]
        steps = 7
        for i in range(steps):
            ang += rnd.uniform(-0.45, 0.45)
            p = p + Vector((math.cos(ang), math.sin(ang), 0)) * L / steps
            pts.append(Vector((p.x, p.y, z))); ws.append(w * (1 - (i + 1) / (steps + 1)) + 0.004)
            if g > 0 and rnd.random() < 0.25:
                walk(p.copy(), ang + rnd.choice((-1, 1)) * rnd.uniform(0.5, 1.1), L * 0.5, ws[-1] * 0.8, g - 1, len(out))
        out.append(k.ribbon(f"{name}{len(out)}", pts, ws, m, up=(0, 0, 1)))
    for i in range(n):
        a = 2 * math.pi * i / n + rnd.uniform(-0.25, 0.25)
        walk(Vector((c.x, c.y, z)), a, r * rnd.uniform(0.6, 1.2), width, gen, i)
    return k.join(out, name)


def cloud_cards(k, center, spread, n, r=(4, 10), c1=(0.9, 0.6, 0.5), c2=(1.0, 0.85, 0.7), strength=0.6, seed=0,
                name="clouds", squash=0.35, power=1.6):
    """cheap cloud banks: flattened soft-glow spheres (no volume)"""
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        p = Vector(center) + Vector([rnd.uniform(-x, x) for x in spread])
        rr = rnd.uniform(*r)
        t = rnd.random()
        col = tuple(c1[j] * (1 - t) + c2[j] * t for j in range(3))
        s = k.sphere(f"{name}{i}", rr, tuple(p), k.glow_falloff(f"{name}_m{i}", col, strength, power), seg=20,
                     scale=(1.0, 1.0, squash))
        s.visible_shadow = False
        out.append(s)
    return out


def chakra(k, loc, r, m_gold, m_glow, face_to=None, name="chakra", spokes=12):
    """Sudarshana discus: glowing rim + toothed blades + spokes, faced to face_to"""
    P = [k.torus(name + "_rim", r, r * 0.07, (0, 0, 0), m_gold, rot=(90, 0, 0), seg=64, minor=8),
         k.torus(name + "_glow", r * 1.08, r * 0.035, (0, 0, 0), m_glow, rot=(90, 0, 0), seg=64, minor=6),
         k.cyl(name + "_hub", r * 0.18, r * 0.1, (0, 0, 0), m_gold, rot=(90, 0, 0), seg=16)]
    for i in range(spokes):
        a = 2 * math.pi * i / spokes
        P.append(k.ribbon(name + f"_s{i}", [(0, 0, 0), (math.cos(a) * r, 0, math.sin(a) * r)], [r * 0.08, r * 0.04], m_gold,
                          up=(0, 1, 0)))
        b = a + math.pi / spokes
        P.append(k.ribbon(name + f"_t{i}", [(math.cos(a) * r, 0, math.sin(a) * r), (math.cos(b) * r * 1.25, 0, math.sin(b) * r * 1.25)],
                          [r * 0.1, 0.0], m_glow, up=(0, 1, 0)))
    o = k.join(P, name)
    o.location = loc
    if face_to is not None:
        o.rotation_euler = (Vector(face_to) - Vector(loc)).to_track_quat("-Y", "Z").to_euler()
    return o


def calf(k, loc, face=0.0, scale=1.0, name="calf"):
    """small cream-and-brown spotted calf from primitives (no calf rig exists)"""
    cream = k.mat_noise(name + "_cream", (0.85, 0.75, 0.6), (0.4, 0.22, 0.12), scale=3.5, rough=0.8, bump=0.05)
    s = scale
    brown = k.mat(name + "_brown", (0.28, 0.14, 0.07), 0.8)
    P = [k.sphere(name + "_body", 0.26 * s, (0, 0, 0.62 * s), cream, seg=16, scale=(0.7, 1.5, 0.75)),
         k.sphere(name + "_head", 0.13 * s, (0, -0.5 * s, 0.9 * s), cream, seg=12, scale=(0.8, 1.25, 0.85)),
         k.cyl(name + "_neck", 0.09 * s, 0.32 * s, (0, -0.28 * s, 0.62 * s), cream, rot=(-50, 0, 0), seg=10)]
    for j, (x, y, z, r) in enumerate(((0.12, 0.1, 0.7, 0.09), (-0.1, -0.15, 0.66, 0.08), (0.05, 0.3, 0.6, 0.07))):
        P.append(k.sphere(name + f"_spot{j}", r * s, (x * s, y * s, z * s), brown, seg=10, scale=(0.9, 1.3, 0.9)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            P.append(k.cyl(name + f"_leg{sx}{sy}", 0.032 * s, 0.5 * s, (sx * 0.1 * s, sy * 0.25 * s, 0.0), cream, seg=8,
                           r2=0.026 * s))
            P.append(k.cyl(name + f"_hoof{sx}{sy}", 0.034 * s, 0.05 * s, (sx * 0.1 * s, sy * 0.25 * s, 0.0), brown, seg=8))
        P.append(k.sphere(name + f"_ear{sx}", 0.05 * s, (sx * 0.12 * s, -0.47 * s, 0.98 * s), brown, seg=8, scale=(1.6, 0.4, 0.6)))
    P.append(k.cyl(name + "_tail", 0.015 * s, 0.35 * s, (0, 0.36 * s, 0.7 * s), cream, rot=(160, 0, 0), seg=6))
    o = k.join(P, name)
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(face))
    return o


def sunset_causeway(k, length=60, width=1.6, seed=0, sun_elev=4.0, clouds=True):
    """golden-hour Yamuna: mirror-still river, narrow weathered stone causeway along +Y from y=-10, low sun ahead,
    violet-gold cloud banks. Returns dict of tagged object lists."""
    import bpy
    rnd = random.Random(seed)
    sd = Vector((0.05, 1.0, math.tan(math.radians(sun_elev)))).normalized()
    k.world_sky(zenith=(0.16, 0.12, 0.3), horizon=(1.0, 0.55, 0.22), ground=(0.3, 0.15, 0.1), strength=1.1, sun_dir=sd,
                sun_color=(1.0, 0.7, 0.35), sun_glow=5.0, glow_size=0.012)
    k.sun(azimuth=178, elevation=sun_elev + 2, color=(1.0, 0.62, 0.3), strength=4.0)
    k.light("AREA", (0, -30, 15), color=(0.55, 0.45, 0.7), energy=6e3, size=25, target=(0, 0, 0))   # soft violet sky fill
    out = {"water": [], "causeway": [], "clouds": []}
    water = k.mat("river", (0.05, 0.035, 0.03), 0.015, spec=0.6)
    out["water"].append(k.plane("river", 800, 800, (0, 100, 0), water))
    stone = k.mat_noise("causeway_stone", (0.42, 0.33, 0.24), (0.62, 0.5, 0.36), scale=3, rough=0.85, bump=0.5)
    moss = k.mat_noise("causeway_moss", (0.12, 0.14, 0.06), (0.3, 0.28, 0.14), scale=5, rough=0.9, bump=0.5)
    y = -10.0
    i = 0
    while y < length:
        L = rnd.uniform(0.7, 1.2)
        b = k.box(f"slab{i}", (width + rnd.uniform(-0.1, 0.1), L - 0.04, 0.25), (rnd.uniform(-0.03, 0.03), y + L / 2, 0.3),
                  stone, rot=(rnd.uniform(-1, 1), rnd.uniform(-1.5, 1.5), rnd.uniform(-2, 2)))
        out["causeway"].append(b)
        if i % 3 == 0:
            for sx in (-1, 1):
                out["causeway"].append(k.box(f"pier{i}{sx}", (0.35, 0.5, 0.6), (sx * (width / 2 - 0.1), y + L / 2, -0.15),
                                             moss))
        y += L
        i += 1
    if clouds:
        out["clouds"] += cloud_cards(k, (0, 300, 55), (260, 60, 30), 40, r=(15, 35), c1=(0.45, 0.22, 0.5),
                                     c2=(1.0, 0.6, 0.3), strength=1.2, seed=seed + 3, squash=0.3, power=3.0)
    # far tree line on the banks
    bank = k.mat("far_bank", (0.08, 0.05, 0.06), 0.9)
    for sx in (-1, 1):
        for j in range(14):
            x = sx * rnd.uniform(25, 200)
            rr = rnd.uniform(4, 9)
            out["causeway"].append(k.sphere(f"bank_tree{sx}{j}", rr, (x, rnd.uniform(205, 235), rr * 0.6), bank,
                                            seg=12, scale=(1.6, 1, 0.8)))
        out["causeway"].append(k.box(f"bank{sx}", (190, 40, 1.2), (sx * 112, 220, 0.3), bank))
    return out


def garuda(k, loc, span=14.0, face=0.0, pitch=20.0, bank=0.0, flap=0.25, name="garuda"):
    """colossal eagle Garuda from primitives: espresso feathers, layered primaries with backlit amber (fake SSS) edges,
    gold crown and collar. Flies along +Y (back to a camera at -Y). No Garuda rig exists."""
    s = span
    dark = k.mat_noise(name + "_feather", (0.035, 0.022, 0.014), (0.11, 0.07, 0.04), scale=8, rough=0.7, bump=0.4)
    edge = k.mat(name + "_edge", (0.35, 0.16, 0.05), 0.6, emit=(1.0, 0.45, 0.15), emit_strength=1.2)
    gold = k.mat(name + "_gold", (0.9, 0.62, 0.2), 0.3, metal=1.0)
    P = [bird(k, (0, 0, 0), s, dark, flap=flap, name=name + "_core", feathers=0, tail=True)]
    for sx in (-1, 1):
        for j in range(9):
            a = j / 8
            p0 = Vector((sx * s * (0.18 + 0.32 * a), -s * (0.02 + 0.12 * a ** 2), s * flap * (0.25 + 0.75 * a)))
            L = s * (0.1 + 0.07 * a)
            p1 = p0 + Vector((sx * L * (0.3 + 0.6 * a), -L, s * flap * 0.05))
            P.append(k.ribbon(name + f"_pf{sx}{j}", [p0, p0.lerp(p1, 0.6), p1], [s * 0.045, s * 0.04, s * 0.012],
                              edge if j % 2 else dark, up=(0, 0, 1)))
    P.append(k.torus(name + "_collar", s * 0.06, s * 0.008, (0, s * 0.14, s * 0.01), gold, rot=(80, 0, 0), seg=32, minor=6))
    P.append(k.cyl(name + "_crown", s * 0.022, s * 0.05, (0, s * 0.2, s * 0.05), gold, seg=10, r2=s * 0.004))
    o = k.join(P, name)
    o.location = loc
    o.rotation_euler = (math.radians(pitch), math.radians(bank), math.radians(face))
    return o


# ------------------------------------------------------------------ wave 8 helpers (CON-0033..0035, REF-0015..0017)
def gopuram(k, loc, w=14.0, d=8.0, h=40.0, tiers=9, m=None, m_dark=None, face=0.0, name="gopuram", seed=0):
    """Dravidian gateway tower: tall plinth with a dark doorway, stacked shrinking storeys each ringed with small
    kudu niches, barrel-vault crown (shala) with a row of kalasha finials"""
    rnd = random.Random(seed)
    P = []
    base_h = h * 0.2
    P.append(k.box(name + "_base", (w, d, base_h), (0, 0, base_h / 2), m))
    if m_dark is not None:
        P.append(k.box(name + "_door", (w * 0.22, 0.3, base_h * 0.75), (0, -d / 2 - 0.05, base_h * 0.375), m_dark))
    z = base_h
    th = h * 0.68 / tiers
    for i in range(tiers):
        f = 1 - 0.55 * i / tiers
        ww, dd = w * f, d * (1 - 0.35 * i / tiers)
        P.append(k.box(name + f"_t{i}", (ww, dd, th * 0.7), (0, 0, z + th * 0.35), m))
        P.append(k.box(name + f"_c{i}", (ww * 1.04, dd * 1.06, th * 0.18), (0, 0, z + th * 0.79), m))
        n = max(3, int(ww / 2.2))
        for j in range(n):
            x = -ww / 2 + ww * (j + 0.5) / n
            P.append(k.box(name + f"_k{i}_{j}", (ww / n * 0.5, 0.5, th * 0.45), (x, -dd / 2 - 0.2, z + th * 0.35),
                           m_dark if (m_dark is not None and j % 2) else m))
        z += th
    P.append(k.cyl(name + "_shala", d * 0.28, w * 0.5, (-w * 0.25, 0, z + d * 0.12), m, rot=(0, 90, 0), seg=16))
    for j in range(7):
        x = -w * 0.21 + w * 0.42 * j / 6
        P.append(k.sphere(name + f"_kal{j}", 0.35 * w / 14, (x, 0, z + d * 0.42), m, seg=8, scale=(1, 1, 1.4)))
    o = k.join(P, name)
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(face))
    return o


def hip_roof(k, loc, w, d, wall_h, roof_h, m_wall, m_roof, face=0.0, name="roof", eave=1.2):
    """Kerala-style pavilion: walls + steep hipped tiled roof with a ridge beam along local X"""
    P = [k.box(name + "_walls", (w, d, wall_h), (0, 0, wall_h / 2), m_wall)]
    from mathutils import Matrix
    r = k.cyl(name + "_hip", 1.0, roof_h, (0, 0, wall_h), m_roof, seg=4, r2=0.3, smooth=False)
    r.data.transform(Matrix.Rotation(math.radians(45), 4, "Z"))
    r.scale = ((w / 2 + eave) * 1.414, (d / 2 + eave) * 1.414, 1)
    P.append(r)
    P.append(k.box(name + "_ridge", (w * 0.55, 0.25, 0.25), (0, 0, wall_h + roof_h), m_roof))
    o = k.join(P, name)
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(face))
    return o


def limb(k, p0, p1, p2, m, r=0.06, name="limb"):
    """tapered two-segment arm (upper arm p0->p1, forearm p1->p2) with a hand ball"""
    P = []
    for j, (a, b, rr) in enumerate(((p0, p1, r), (p1, p2, r * 0.8))):
        a, b = Vector(a), Vector(b)
        c = k.cyl(name + f"_s{j}", rr, (b - a).length, (0, 0, 0), m, seg=10, r2=rr * 0.85)
        c.location = a
        c.rotation_euler = (b - a).normalized().to_track_quat("Z", "Y").to_euler()
        P.append(c)
        P.append(k.sphere(name + f"_j{j}", rr * 0.95, tuple(b), m, seg=10))
    P.append(k.sphere(name + "_hand", r * 1.2, tuple(Vector(p2) + (Vector(p2) - Vector(p1)).normalized() * r), m, seg=10,
                      scale=(1, 1, 1.3)))
    return k.join(P, name)


def leaves(k, center, spread, n=80, colors=((0.55, 0.06, 0.03), (0.8, 0.3, 0.05), (0.7, 0.45, 0.08)), size=0.12, seed=0,
           name="leaves"):
    """drifting autumn leaves: small tumbling quads in crimson/orange/amber"""
    rnd = random.Random(seed)
    mats = [k.mat(f"{name}_m{i}", c, 0.6) for i, c in enumerate(colors)]
    out = []
    for i in range(n):
        p = Vector(center) + Vector([rnd.uniform(-s, s) for s in spread])
        s = size * rnd.uniform(0.7, 1.3)
        q = k.plane(f"{name}{i}", s, s * 0.6, tuple(p), rnd.choice(mats),
                    rot=(rnd.uniform(0, 180), rnd.uniform(0, 180), rnd.uniform(0, 180)))
        out.append(q)
    return k.join(out, name)


# ------------------------------------------------------------------ wave 9 helpers (CON-0036..0038, REF-0018..0020)
def lotus(k, loc, r=0.7, name="lotus"):
    """pink lotus pedestal from primitives (two petal rings around a gold pod)"""
    pink = k.mat(name + "_pink", (0.95, 0.48, 0.58), 0.6)
    pale = k.mat(name + "_pale", (1.0, 0.8, 0.82), 0.6)
    P = [k.cyl(name + "_pod", r * 0.55, r * 0.25, (0, 0, r * 0.15), k.mat(name + "_podm", (0.9, 0.7, 0.3), 0.6), seg=16)]
    for ring, (n, rr, tilt, m) in enumerate(((10, r * 0.75, 70, pink), (8, r * 0.5, 45, pale))):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * ring) / n
            p = k.sphere(name + f"_pet{ring}{i}", r * 0.32, (math.cos(a) * rr, math.sin(a) * rr, r * 0.2), m, seg=12,
                         scale=(0.45, 1.0, 0.25))
            p.rotation_euler = (math.radians(tilt), 0, a - math.pi / 2)
            P.append(p)
    o = k.join(P, name)
    o.location = loc
    return o


def boulder(k, loc, size, m, seed=0, name="boulder"):
    """weathered rock: dense icosphere with baked scale, then displaced"""
    import bpy
    o = k.sphere(name, 1.0, (0, 0, 0), m, seg=24)
    o.scale = size
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.select_set(False)
    k.displace(o, strength=min(size) * 0.35, size=min(size) * 0.6, seed=seed)
    o.location = loc
    return o


def paper_card(k, y, x0, x1, z0, top, m, name="paper", seed=0, n=24, rough=0.15):
    """flat 2.5D paper cut-out in the XZ plane at depth y: bottom edge z0, wavy top from a list of control heights"""
    import bpy
    rnd = random.Random(seed)
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    zs = []
    for i in range(n + 1):
        t = i / n * (len(top) - 1)
        j = min(int(t), len(top) - 2)
        f = t - j
        f = f * f * (3 - 2 * f)
        zs.append(top[j] * (1 - f) + top[j + 1] * f + rnd.uniform(-rough, rough))
    verts = [(x, y, z0) for x in xs] + [(x, y, z) for x, z in zip(xs, zs)]
    faces = [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    if m is not None:
        o.data.materials.append(m)
    return o


# ------------------------------------------------------------------ wave 10 helpers (CON-0039..0041, REF-0021..0023)
def woman(k, loc, face=0.0, h=1.6, pose="kneel", saree=None, border=None, skin=None, hair=None, name="woman",
          veil=True, hands=None):
    """woman from primitives (no female rig): saree body, torso, head + bun, optional pallu veil over the head.
    pose: kneel (folded legs, anjali hands raised) or seat (cross-legged, one hand raised in abhaya, one in lap).
    Faces -Y before rotation. Returns (obj, world point between the hands)."""
    import mathutils
    s = h / 1.6
    saree = saree or k.mat(name + "_saree", (0.9, 0.85, 0.74), 0.6)
    border = border or k.mat(name + "_border", (0.85, 0.6, 0.22), 0.35, metal=0.8)
    skin = skin or k.mat(name + "_skin", (0.55, 0.32, 0.2), 0.5)
    hair = hair or k.mat(name + "_hair", (0.03, 0.02, 0.02), 0.5)
    base = 0.0
    P = []
    if pose == "kneel":
        P.append(k.sphere(name + "_legs", 0.3 * s, (0, 0.05 * s, 0.17 * s), saree, seg=20, scale=(1.0, 1.35, 0.6)))
        P.append(k.torus(name + "_hem", 0.3 * s, 0.02 * s, (0, 0.05 * s, 0.05 * s), border, seg=32, minor=6, scale=(1, 1.35, 1)))
        base = 0.3 * s
    else:   # seat: wide crossed-leg drape
        P.append(k.sphere(name + "_legs", 0.42 * s, (0, -0.05 * s, 0.14 * s), saree, seg=24, scale=(1.0, 0.75, 0.42)))
        P.append(k.torus(name + "_hem", 0.4 * s, 0.022 * s, (0, -0.05 * s, 0.06 * s), border, seg=40, minor=6, scale=(1, 0.75, 1)))
        base = 0.22 * s
    P.append(k.cyl(name + "_waist", 0.15 * s, 0.25 * s, (0, 0, base), saree, seg=16, r2=0.13 * s))
    P.append(k.cyl(name + "_torso", 0.13 * s, 0.3 * s, (0, 0, base + 0.25 * s), skin, seg=16, r2=0.15 * s))
    # pallu across the chest
    P.append(k.ribbon(name + "_pallu", [(-0.14 * s, -0.12 * s, base + 0.22 * s), (0.02 * s, -0.15 * s, base + 0.4 * s),
                                        (0.15 * s, -0.08 * s, base + 0.56 * s)], [0.12 * s, 0.13 * s, 0.1 * s], saree,
                      up=(0, 1, 0)))
    nz = base + 0.55 * s
    P.append(k.cyl(name + "_neck", 0.045 * s, 0.1 * s, (0, 0, nz), skin, seg=10))
    hz = nz + 0.17 * s
    P.append(k.sphere(name + "_head", 0.095 * s, (0, -0.01 * s, hz), skin, seg=16, scale=(0.9, 1.0, 1.15)))
    P.append(k.sphere(name + "_hair", 0.1 * s, (0, 0.02 * s, hz + 0.02 * s), hair, seg=16, scale=(0.95, 1.0, 1.1)))
    P.append(k.sphere(name + "_bun", 0.06 * s, (0, 0.11 * s, hz - 0.04 * s), hair, seg=10))
    if veil:
        P.append(k.sphere(name + "_veil", 0.115 * s, (0, 0.065 * s, hz + 0.03 * s), saree, seg=16, scale=(0.98, 1.05, 1.1)))
        P.append(k.ribbon(name + "_veil_tail", [(0, 0.1 * s, hz), (0, 0.16 * s, nz), (0, 0.18 * s, base + 0.2 * s)],
                          [0.2 * s, 0.26 * s, 0.3 * s], saree, up=(0, 1, 0)))
    shz = nz - 0.03 * s
    if pose == "kneel":
        hands_pt = Vector((0, -0.3 * s, hz - 0.05 * s))
        for sx in (-1, 1):
            P.append(limb(k, (sx * 0.15 * s, 0, shz), (sx * 0.17 * s, -0.17 * s, shz - 0.15 * s),
                          (sx * 0.025 * s, -0.27 * s, hz - 0.12 * s), skin, r=0.035 * s, name=name + f"_arm{sx}"))
    else:
        hands_pt = Vector((0.3 * s, -0.2 * s, hz))
        P.append(limb(k, (0.15 * s, 0, shz), (0.3 * s, -0.08 * s, shz - 0.2 * s), (0.3 * s, -0.18 * s, hz - 0.05 * s), skin,
                      r=0.035 * s, name=name + "_armR"))
        P.append(limb(k, (-0.15 * s, 0, shz), (-0.25 * s, -0.08 * s, shz - 0.24 * s), (-0.1 * s, -0.25 * s, base + 0.05 * s),
                      skin, r=0.035 * s, name=name + "_armL"))
        for j in range(3):   # bangles on the raised wrist
            P.append(k.torus(name + f"_bangle{j}", 0.04 * s, 0.008 * s, (0.3 * s, -0.17 * s, hz - 0.15 * s + j * 0.02 * s),
                             border, seg=16, minor=4))
    o = k.join(P, name)
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(face))
    R = mathutils.Matrix.Rotation(math.radians(face), 4, "Z")
    return o, Vector(loc) + R @ hands_pt


def fish(k, loc, L=0.4, m=None, face=0.0, name="fish", bend=0.2):
    """small koi-like fish: ellipsoid body, fan tail, two fins; swims along -Y before rotation"""
    P = [k.sphere(name + "_b", L * 0.2, (0, 0, 0), m, seg=12, scale=(0.55, 1.6, 0.8))]
    P.append(k.ribbon(name + "_tail", [(0, L * 0.28, 0), (bend * L * 0.3, L * 0.55, 0)], [L * 0.05, L * 0.3], m, up=(1, 0, 0)))
    for sx in (-1, 1):
        P.append(k.ribbon(name + f"_fin{sx}", [(sx * L * 0.08, -L * 0.05, -L * 0.03), (sx * L * 0.2, L * 0.05, -L * 0.08)],
                          [L * 0.08, L * 0.02], m, up=(0, 0, 1)))
    o = k.join(P, name)
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(face))
    return o


def rakshasa(k, loc, s=1.0, face=0.0, name="rakshasa", reach=(0.6, -1.2, 0.2)):
    """giant rakshasa bust from primitives: hunched teal-green body, big head with open tusked jaw, magenta hair
    clumps, one huge clawed hand lunging toward reach (local, multiplied by s). Faces -Y before rotation."""
    import mathutils
    skin = k.mat_noise(name + "_skin", (0.07, 0.28, 0.22), (0.16, 0.42, 0.3), scale=3, rough=0.6, bump=0.4)
    dark = k.mat(name + "_mouth", (0.18, 0.02, 0.03), 0.6)
    ivory = k.mat(name + "_tusk", (0.85, 0.8, 0.65), 0.4)
    hair = k.mat(name + "_hair", (0.75, 0.05, 0.45), 0.5)
    eye = k.emission(name + "_eye", (1.0, 0.75, 0.2), 4.0)
    P = [k.sphere(name + "_body", 1.6 * s, (0, 0.6 * s, 1.2 * s), skin, seg=24, scale=(1.1, 0.9, 1.0)),
         k.sphere(name + "_head", 0.95 * s, (0, -0.6 * s, 2.5 * s), skin, seg=24, scale=(1.05, 0.95, 0.9)),
         k.sphere(name + "_jaw", 0.8 * s, (0, -0.9 * s, 1.8 * s), skin, seg=20, scale=(1.1, 0.9, 0.55)),
         k.sphere(name + "_mouth", 0.55 * s, (0, -1.35 * s, 2.0 * s), dark, seg=16, scale=(1.1, 0.5, 0.7))]
    for sx in (-1, 1):
        P.append(k.cyl(name + f"_tusk{sx}", 0.14 * s, 0.9 * s, (sx * 0.42 * s, -1.6 * s, 1.6 * s), ivory, seg=10, r2=0.0,
                       rot=(-20, sx * 15, 0)))
        P.append(k.sphere(name + f"_eye{sx}", 0.12 * s, (sx * 0.35 * s, -1.38 * s, 2.75 * s), eye, seg=10))
        P.append(k.sphere(name + f"_brow{sx}", 0.22 * s, (sx * 0.38 * s, -1.3 * s, 2.95 * s), skin, seg=12, scale=(1.3, 0.6, 0.5)))
    rnd = random.Random(3)
    for j in range(14):   # magenta hair clumps on the crown and shoulders
        a = rnd.uniform(-2.6, 2.6)
        p = Vector((math.sin(a) * 0.85 * s, -0.4 * s + math.cos(a) * 0.5 * s, 3.0 * s + rnd.uniform(-0.3, 0.2) * s))
        q = p + Vector((math.sin(a) * 0.6, 0.6, rnd.uniform(-0.4, 0.5))) * s
        P.append(k.ribbon(name + f"_hair{j}", [p, p.lerp(q, 0.5) + Vector((0, 0, 0.2 * s)), q], [0.35 * s, 0.28 * s, 0.02],
                          hair, up=(0, 1, 0)))
    # lunging arm + clawed hand
    sh = Vector((1.3 * s, -0.2 * s, 2.0 * s))
    hand = Vector(reach) * s
    el = sh.lerp(hand, 0.5) + Vector((0.4 * s, 0, -0.5 * s))
    P.append(limb(k, sh, el, hand, skin, r=0.35 * s, name=name + "_arm"))
    d = (hand - el).normalized()
    for j in range(4):
        side = Vector((-d.y, d.x, 0)).normalized()
        base = hand + d * 0.35 * s + side * (j - 1.5) * 0.22 * s
        P.append(k.cyl(name + f"_claw{j}", 0.07 * s, 0.5 * s, (0, 0, 0), ivory, seg=8, r2=0.0))
        P[-1].location = base
        P[-1].rotation_euler = (d + Vector((0, 0, -0.4))).normalized().to_track_quat("Z", "Y").to_euler()
    o = k.join(P, name)
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(face))
    return o


def tint_hero(h, color, fac=0.6, blend="COLOR", skip=("FACE_",)):
    """re-tint a rigged hero whose skin and costume share one baked texture (Material_0_detail): insert a Mix node
    (blend COLOR keeps the texture's values, takes the hue/sat of `color`) before every Principled Base Color"""
    done = set()
    for o in h.rig.children_recursive:
        if o.type != "MESH":
            continue
        for sl in o.material_slots:
            m = sl.material
            if m is None or m.name in done or any(m.name.startswith(s) for s in skip) or not m.use_nodes:
                continue
            done.add(m.name)
            nt = m.node_tree
            for n in list(nt.nodes):
                if n.type != "BSDF_PRINCIPLED":
                    continue
                inp = n.inputs["Base Color"]
                mx = nt.nodes.new("ShaderNodeMix")
                mx.data_type = "RGBA"
                mx.blend_type = blend
                mx.inputs["Factor"].default_value = fac
                mx.inputs["B"].default_value = (*color[:3], 1)
                if inp.is_linked:
                    nt.links.new(inp.links[0].from_socket, mx.inputs["A"])
                else:
                    mx.inputs["A"].default_value = inp.default_value
                nt.links.new(mx.outputs["Result"], inp)
    return sorted(done)


# ------------------------------------------------------------------ wave 11 helpers (CON-0043/0044, REF-0026)
def gada(k, loc, length, m_gold, dir=(0, 0, 1), name="gada", m_band=None):
    """golden mace: grip at loc, shaft along dir, fluted ribbed head + finial at the far end"""
    from mathutils import Vector as V
    d = V(dir).normalized()
    L = length
    P = [k.cyl(name + "_shaft", L * 0.03, L * 0.72, (0, 0, 0), m_gold, seg=10)]
    P.append(k.sphere(name + "_pommel", L * 0.05, (0, 0, -L * 0.02), m_gold, seg=10))
    for j, z in enumerate((0.12, 0.3, 0.5, 0.66)):
        P.append(k.torus(name + f"_band{j}", L * 0.038, L * 0.012, (0, 0, L * z), m_band or m_gold, seg=16, minor=6))
    P.append(k.sphere(name + "_head", L * 0.17, (0, 0, L * 0.84), m_gold, seg=20, scale=(1, 1, 1.15)))
    for j in range(8):
        a = 2 * math.pi * j / 8
        P.append(k.sphere(name + f"_flute{j}", L * 0.06, (math.cos(a) * L * 0.15, math.sin(a) * L * 0.15, L * 0.84), m_band or m_gold,
                          seg=10, scale=(1, 1, 2.2)))
    P.append(k.torus(name + "_collar", L * 0.1, L * 0.025, (0, 0, L * 0.7), m_band or m_gold, seg=24, minor=6))
    P.append(k.cyl(name + "_finial", L * 0.04, L * 0.14, (0, 0, L * 1.02), m_gold, seg=10, r2=0.0))
    o = k.join(P, name)
    o.location = loc
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return o


def flying_hanuman(k, loc, s=1.0, face=0.0, pitch=0.0, bank=0.0, name="hanuman", gada_obj=True):
    """Hanuman from primitives (no rig) in horizontal Superman flight along local +Y: right fist forward, left hand
    gripping a golden gada at his side, legs trailing, tail curling up, red dhoti, gold crown and armlets.
    Returns (body, gada) as separate objects."""
    from mathutils import Vector as V
    skin = k.mat_noise(name + "_skin", (0.55, 0.24, 0.07), (0.8, 0.42, 0.14), scale=6, rough=0.55, bump=0.2)
    red = k.mat(name + "_dhoti", (0.6, 0.05, 0.03), 0.6)
    gold = k.mat(name + "_gold", (0.95, 0.65, 0.2), 0.25, metal=1.0)
    P = [k.sphere(name + "_torso", 1.0, (0, 0, 0), skin, seg=16, scale=(0.24 * s, 0.42 * s, 0.19 * s)),
         k.sphere(name + "_chest", 1.0, (0, 0.24 * s, 0.03 * s), skin, seg=16, scale=(0.32 * s, 0.2 * s, 0.2 * s)),
         k.sphere(name + "_hips", 1.0, (0, -0.33 * s, 0), red, seg=14, scale=(0.22 * s, 0.17 * s, 0.17 * s)),
         k.sphere(name + "_head", 0.13 * s, (0, 0.55 * s, 0.14 * s), skin, seg=14),
         k.sphere(name + "_muzzle", 0.07 * s, (0, 0.64 * s, 0.1 * s), k.mat(name + "_muzzle", (0.85, 0.6, 0.35), 0.6), seg=10)]
    cr = k.cyl(name + "_crown", 0.1 * s, 0.2 * s, (0, 0, 0), gold, seg=12, r2=0.02 * s)
    cr.location = (0, 0.5 * s, 0.24 * s)
    cr.rotation_euler = (math.radians(-55), 0, 0)
    P.append(cr)
    P.append(limb(k, (0.27 * s, 0.3 * s, 0.06 * s), (0.3 * s, 0.62 * s, 0.12 * s), (0.22 * s, 0.95 * s, 0.14 * s), skin, r=0.065 * s,
                  name=name + "_armR"))
    hand = V((-0.36 * s, -0.12 * s, -0.08 * s))
    P.append(limb(k, (-0.27 * s, 0.26 * s, 0.02 * s), (-0.38 * s, 0.05 * s, -0.08 * s), tuple(hand), skin, r=0.065 * s,
                  name=name + "_armL"))
    for sx in (-1, 1):
        P.append(limb(k, (sx * 0.11 * s, -0.38 * s, 0), (sx * 0.15 * s, -0.8 * s, 0.05 * s), (sx * 0.13 * s, -1.18 * s, 0.12 * s), skin,
                      r=0.085 * s, name=name + f"_leg{sx}"))
        P.append(k.torus(name + f"_armlet{sx}", 0.075 * s, 0.018 * s, (sx * 0.29 * s, 0.38 * s if sx > 0 else 0.17 * s, 0.07 * s),
                         gold, rot=(90, 0, 0), seg=16, minor=6))
    tail = [V((0, -0.42 * s, 0.1 * s)), V((0, -0.75 * s, 0.35 * s)), V((0.05 * s, -1.0 * s, 0.7 * s)), V((0.15 * s, -0.95 * s, 1.0 * s)),
            V((0.05 * s, -0.8 * s, 1.12 * s))]
    P.append(k.ribbon(name + "_tail", tail, [0.07 * s, 0.06 * s, 0.05 * s, 0.045 * s, 0.03 * s], skin, up=(1, 0, 0)))
    P[-1].modifiers.new("sol", "SOLIDIFY").thickness = 0.05 * s
    body = k.join(P, name)
    g = None
    if gada_obj:
        g = gada(k, tuple(hand + V((0, 0.12 * s, 0))), 1.3 * s, gold, dir=(0, -1, 0.05), name=name + "_gada")
        g.parent = body
    body.location = loc
    body.rotation_euler = (math.radians(pitch), math.radians(bank), math.radians(face))
    return body, g


# ------------------------------------------------------------------ wave 13 helpers (CON-0048..0050, REF-0030..0032)
def rim_outline_mat(name, core=(0.0, 0.0, 0.0), rim=(1.0, 0.22, 0.05), edge=(1.0, 0.95, 0.85), strength=6.0,
                    lo=0.55, mid=0.72, hi=0.86):
    """emission-only graphic-outline look for a silhouette: black inside, vermilion band toward the silhouette edge,
    white-hot line at the very edge (Layer Weight Facing -> colour ramp). Ignores lights."""
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    r = nt.nodes.new("ShaderNodeValToRGB")
    cr = r.color_ramp
    cr.interpolation = "CONSTANT"
    cr.elements[0].position = 0.0
    cr.elements[0].color = (*core, 1)
    cr.elements[1].position = lo
    cr.elements[1].color = (*rim, 1)
    e = cr.elements.new(hi)
    e.color = (*edge, 1)
    e2 = cr.elements.new(mid)
    e2.color = (*core, 1)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    nt.links.new(lw.outputs["Facing"], r.inputs["Fac"])
    nt.links.new(r.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def bronze_verdigris(name, bronze=(0.55, 0.33, 0.14), verd=(0.16, 0.42, 0.36), hammer=18.0, amount=0.5, ao_dist=0.25,
                     rough=(0.32, 0.85), patch_scale=3.0):
    """aged hammered bronze with teal-green verdigris settling in recesses: AO (crevices) x noise patches pick the
    patina, voronoi dimples give the hammered bump, fine noise scratches modulate roughness"""
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = ao_dist
    ao.samples = 8
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    L(ao.outputs["AO"], inv.inputs[1])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = patch_scale; nz.inputs["Detail"].default_value = 8
    L(tc.outputs["Object"], nz.inputs["Vector"])
    add = nt.nodes.new("ShaderNodeMath"); add.operation = "MULTIPLY_ADD"
    add.inputs[1].default_value = amount * 0.8
    L(nz.outputs["Fac"], add.inputs[0])
    L(inv.outputs[0], add.inputs[2])
    rp = nt.nodes.new("ShaderNodeMapRange")
    rp.inputs["From Min"].default_value = 0.42
    rp.inputs["From Max"].default_value = 0.62
    L(add.outputs[0], rp.inputs["Value"])
    # base colour: bronze <-> verdigris
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    nz2 = nt.nodes.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 9.0; nz2.inputs["Detail"].default_value = 6
    L(tc.outputs["Object"], nz2.inputs["Vector"])
    bc = nt.nodes.new("ShaderNodeValToRGB")
    bc.color_ramp.elements[0].color = (bronze[0] * 0.55, bronze[1] * 0.5, bronze[2] * 0.45, 1)
    bc.color_ramp.elements[1].color = (*bronze, 1)
    L(nz2.outputs["Fac"], bc.inputs["Fac"])
    L(rp.outputs[0], mix.inputs["Factor"])
    L(bc.outputs["Color"], mix.inputs["A"])
    mix.inputs["B"].default_value = (*verd, 1)
    L(mix.outputs["Result"], b.inputs["Base Color"])
    # metal 1 -> 0 under patina, roughness low -> high
    mt = nt.nodes.new("ShaderNodeMath"); mt.operation = "SUBTRACT"; mt.inputs[0].default_value = 1.0
    L(rp.outputs[0], mt.inputs[1])
    L(mt.outputs[0], b.inputs["Metallic"])
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value = rough[0]
    rr.inputs["To Max"].default_value = rough[1]
    L(rp.outputs[0], rr.inputs["Value"])
    L(rr.outputs[0], b.inputs["Roughness"])
    # hammered dimples + scratches
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.feature = "F1"; vo.inputs["Scale"].default_value = hammer
    L(tc.outputs["Object"], vo.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.02
    L(vo.outputs["Distance"], bp.inputs["Height"])
    L(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def curled_horn(k, base, out_dir, m, r0=0.09, L=0.55, curl=1.4, n=10, name="horn"):
    """ram/boar-style curling horn from a chain of tapered segments (base = root point, out_dir = initial direction)"""
    d = Vector(out_dir).normalized()
    up = Vector((0, 0, 1))
    ax = d.cross(up)
    if ax.length < 1e-3:
        ax = Vector((1, 0, 0))
    ax.normalize()
    from mathutils import Matrix
    P, p = [], Vector(base)
    seg = L / n
    for i in range(n):
        r = r0 * (1 - i / n) + 0.008
        q = p + d * seg
        c = k.cyl(f"{name}_{i}", r, seg * 1.15, (0, 0, 0), m, seg=10, r2=max(0.006, r0 * (1 - (i + 1) / n) + 0.008))
        c.location = p
        c.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        P.append(c)
        d = (Matrix.Rotation(curl / n, 3, ax) @ d).normalized()
        p = q
    return k.join(P, name)


def lion_statue(k, loc, s=1.0, face=0.0, m=None, m_plinth=None, name="lion"):
    """seated guardian lion (simha) on a plinth from primitives; faces -Y before rotation; ~2.2 m tall at s=1"""
    P = []
    if m_plinth is not None:
        P.append(k.box(name + "_plinth", (1.4 * s, 2.0 * s, 0.9 * s), (0, 0, 0.45 * s), m_plinth))
        P.append(k.box(name + "_cap", (1.6 * s, 2.2 * s, 0.12 * s), (0, 0, 0.96 * s), m_plinth))
    z = 1.02 * s
    P.append(k.sphere(name + "_haunch", 0.5 * s, (0, 0.45 * s, z + 0.4 * s), m, seg=16, scale=(1.0, 1.1, 0.8)))
    P.append(k.sphere(name + "_chest", 0.45 * s, (0, -0.15 * s, z + 0.85 * s), m, seg=16, scale=(0.95, 0.8, 1.3)))
    P.append(k.sphere(name + "_mane", 0.52 * s, (0, -0.3 * s, z + 1.4 * s), m, seg=16, scale=(1.1, 0.8, 1.05)))
    P.append(k.sphere(name + "_head", 0.32 * s, (0, -0.62 * s, z + 1.42 * s), m, seg=16, scale=(0.95, 1.0, 0.9)))
    P.append(k.sphere(name + "_snout", 0.2 * s, (0, -0.88 * s, z + 1.32 * s), m, seg=12, scale=(0.9, 0.9, 0.7)))
    for sx in (-1, 1):
        P.append(k.cyl(name + f"_leg{sx}", 0.13 * s, 0.85 * s, (sx * 0.25 * s, -0.5 * s, z), m, seg=10))
        P.append(k.sphere(name + f"_paw{sx}", 0.16 * s, (sx * 0.25 * s, -0.6 * s, z + 0.06 * s), m, seg=10, scale=(1, 1.3, 0.6)))
        P.append(k.sphere(name + f"_ear{sx}", 0.09 * s, (sx * 0.24 * s, -0.55 * s, z + 1.72 * s), m, seg=8))
    P.append(k.cyl(name + "_tail", 0.06 * s, 0.9 * s, (0, 0.85 * s, z + 0.15 * s), m, seg=8, rot=(-30, 0, 0)))
    o = k.join(P, name)
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(face))
    return o


def hanging_banner(k, top, w, h, m, face=0.0, sway=0.25, seed=0, name="banner", n=8, m_pole=None):
    """vertical cloth banner hanging from a crossbar at `top`, rippled by a sine wave (wind sway); faces -Y"""
    import bmesh
    rnd = random.Random(seed)
    bm = bmesh.new()
    cols, rows = 6, n
    ph = rnd.uniform(0, 6.28)
    V = []
    for j in range(rows + 1):
        row = []
        t = j / rows
        for i in range(cols + 1):
            u = i / cols - 0.5
            x = u * w
            y = math.sin(u * 5.0 + ph + t * 2.0) * sway * 0.4 * (0.3 + t) + t * t * sway
            row.append(bm.verts.new((x, y, -t * h)))
        V.append(row)
    for j in range(rows):
        for i in range(cols):
            bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]))
    o = k.mesh_obj(name, bm, m, smooth=True)
    P = [o]
    if m_pole is not None:
        P.append(k.cyl(name + "_bar", 0.04, w * 1.2, (-w * 0.6, 0, 0.03), m_pole, seg=8, rot=(0, 90, 0)))
    o = k.join(P, name) if len(P) > 1 else o
    o.location = top
    o.rotation_euler = (0, 0, math.radians(face))
    return o


def jag_stroke(k, pts, width, m, amp=0.08, seed=0, name="jag", up=(0, -1, 0)):
    """jagged hand-drawn energy contour through pts: zigzag jitter perpendicular to the path, tapered ends"""
    rnd = random.Random(seed)
    upv = Vector(up).normalized()
    out = []
    P = [Vector(p) for p in pts]
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)])
        side = t.cross(upv).normalized() if t.length > 1e-6 else Vector((1, 0, 0))
        out.append(p + side * amp * (1 if i % 2 else -1) * rnd.uniform(0.4, 1.0))
    n = len(out)
    ws = [width * min(1.0, 4 * (i / (n - 1)) * (1 - i / (n - 1)) + 0.15) for i in range(n)]
    return k.ribbon(name, out, ws, m, up=tuple(upv))


# ------------------------------------------------------------------ wave 13 helpers (REF-0328..0333)
def flute_pose(h):
    """Krishna's venu pose: both hands raised to the mouth, flute held out to his right (world -x for face=0).
    Call after k.hero(..., pose_name="stand"); keys the pose."""
    import bpy
    from moves import arm
    arm(h, "L", (0.25, -0.55, -0.75), (-0.75, -0.55, 0.45), (-0.9, -0.3, 0.1))
    arm(h, "R", (0.55, -0.25, -0.75), (0.35, -0.75, 0.6), (0.8, -0.35, 0.1))
    h.fingers("L", 25, spread=8); h.fingers("R", 25, spread=8)
    h.turn("head", "Z", -10)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()


def flute(k, h, m, extra=0.18, name="flute"):
    """bamboo flute through both hands, extended past the right hand; returns the object"""
    l = bone_pt(h, ["hand_fk.L"], "tail") or bone_pt(h, ["hand.L"], "tail")
    r = bone_pt(h, ["hand_fk.R"], "tail") or bone_pt(h, ["hand.R"], "tail")
    if l is None or r is None:
        return None
    d = (r - l).normalized()
    p0, p1 = l - d * 0.12, r + d * extra
    o = k.cyl(name, 0.014, (p1 - p0).length, (0, 0, 0), m, seg=10)
    o.location = p0
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return o


def serpent_neck(k, pts, radii, m, name="neck", seg=14):
    """thick tapered serpent body through pts (list of Vectors) with radii per point: cones + joint spheres, joined"""
    P = []
    for i in range(len(pts) - 1):
        a, b = Vector(pts[i]), Vector(pts[i + 1])
        d = b - a
        c = k.cyl(f"{name}_s{i}", radii[i], d.length, (0, 0, 0), m, seg=seg, r2=radii[i + 1])
        c.location = a
        c.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        P.append(c)
        P.append(k.sphere(f"{name}_j{i}", radii[i + 1], tuple(b), m, seg=seg))
    return k.join(P, name)


def naga_hood(k, base, top, r, m, belly_m, eye_m, face_to, name="hood", seed=0):
    """one cobra head: neck from base to top (Vectors), a wide flat hood fanned behind the head, a pale belly plate
    on the front, a blunt head leaning forward with two glowing slit eyes. Faces face_to. Returns (body, eyes)."""
    base, top = Vector(base), Vector(top)
    neck = serpent_neck(k, [base, base.lerp(top, 0.35) + Vector((0, 0.3 * r, 0)), base.lerp(top, 0.75), top],
                        [r * 0.8, r * 0.7, r * 0.6, r * 0.55], m, name=name + "_neck")
    fwd = (Vector(face_to) - top)
    fwd.z = 0
    fwd = fwd.normalized()
    hood = k.sphere(name + "_hood", 1.0, (0, 0, 0), m, seg=24, scale=(r * 1.8, r * 0.3, r * 2.1))
    belly = k.sphere(name + "_belly", 1.0, (0, 0, 0), belly_m, seg=16, scale=(r * 0.7, r * 0.2, r * 1.5))
    head = k.sphere(name + "_head", 1.0, (0, 0, 0), m, seg=18, scale=(r * 0.95, r * 1.5, r * 0.6))
    rot = fwd.to_track_quat("-Y", "Z")
    hood.location = top + Vector((0, 0, r * 1.3)) - fwd * r * 0.3
    hood.rotation_euler = rot.to_euler()
    belly.location = top + Vector((0, 0, r * 0.9)) + fwd * r * 0.05
    belly.rotation_euler = rot.to_euler()
    hc = top + Vector((0, 0, r * 2.5)) + fwd * r * 0.9
    head.location = hc
    head.rotation_euler = rot.to_euler()
    side = fwd.cross(Vector((0, 0, 1))).normalized()
    eyes = []
    for sx in (-1, 1):
        e = k.sphere(f"{name}_eye{sx}", r * 0.16, tuple(hc + side * sx * r * 0.5 + fwd * r * 0.9 + Vector((0, 0, r * 0.4))),
                     eye_m, seg=10, scale=(1.0, 0.6, 0.45))
        eyes.append(e)
    body = k.join([neck, hood, belly, head], name)
    return body, k.join(eyes, name + "_eyes")


def peacock_feather(k, base, h=0.32, lean=(0.15, 0.05), name="feather"):
    """small emerald/blue peacock feather with an eye, standing up from base (crown)"""
    base = Vector(base)
    tip = base + Vector((lean[0] * h, lean[1] * h, h))
    vane = k.ribbon(name + "_vane", [base, base.lerp(tip, 0.6), tip], [0.01, 0.07, 0.03],
                    k.mat(name + "_vm", (0.05, 0.4, 0.2), 0.4, emit=(0.05, 0.4, 0.2), emit_strength=0.5), up=(0, 1, 0))
    eye = k.sphere(name + "_eye", 0.03, tuple(base.lerp(tip, 0.82) + Vector((0, -0.01, 0))),
                   k.mat(name + "_em", (0.02, 0.1, 0.6), 0.3, emit=(0.05, 0.2, 0.9), emit_strength=1.0), seg=8, scale=(1, 0.4, 1.3))
    return k.join([vane, eye], name)


def drawn_bow(k, h, tag_name="arjuna"):
    """attach the Gandiva bow to a bow_full_draw hero, string drawn to his hand; returns (grip, string_point) Vectors"""
    import bpy
    import moves
    from bows import Bow
    f = bpy.context.scene.frame_current
    bow = Bow.gandiva(); bow.attach(h); bow.draw_to(moves.bow_string_point(h), f)
    k.tag(bow.obj, tag_name)
    bpy.context.view_layer.update()
    return Vector(bow.grip_world()), Vector(moves.bow_string_point(h))


def streaked_stone(k, name, c1, c2, streak=(0.05, 0.045, 0.04), scale=0.08, stretch=0.04, amount=0.6, rough=0.85,
                   bump=0.5):
    """granite with vertical dark water-stain streaks: mat_noise base, multiplied by a noise stretched along Z"""
    m = k.mat_noise(name, c1, c2, scale=scale * 40, rough=rough, bump=bump)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    base_link = b.inputs["Base Color"].links[0]
    base_out = base_link.from_socket
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale * stretch)
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 6.0
    n.inputs["Detail"].default_value = 4.0
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].position = 0.45
    r.color_ramp.elements[1].position = 0.62
    r.color_ramp.elements[0].color = (*streak, 1)
    r.color_ramp.elements[1].color = (1, 1, 1, 1)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = amount
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
    nt.links.new(n.outputs["Fac"], r.inputs["Fac"])
    nt.links.new(base_out, mix.inputs[6])
    nt.links.new(r.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    return m


def canopy_blobs(k, center, extent, n, r=(1.5, 3.5), m=None, seed=0, avoid=(), name="canopy", z=0.0):
    """cheap jungle canopy seen from the air: many squashed icospheres in one mesh; avoid = [(x, y, radius)]"""
    import bmesh
    from mathutils import Matrix
    rnd = random.Random(seed)
    bm = bmesh.new()
    placed = 0
    tries = 0
    while placed < n and tries < n * 6:
        tries += 1
        x = center[0] + rnd.uniform(-extent[0], extent[0])
        y = center[1] + rnd.uniform(-extent[1], extent[1])
        if any((x - ax) ** 2 + (y - ay) ** 2 < ar ** 2 for ax, ay, ar in avoid):
            continue
        rr = rnd.uniform(*r)
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rr,
                                   matrix=Matrix.Translation((x, y, z + rr * 0.4)) @ Matrix.Diagonal((1, 1, 0.7, 1)))
        placed += 1
    return k.mesh_obj(name, bm, m)


def _tube(k, pts, radii, m, upv, name, seg=28):
    """one smooth closed tube through pts with radii (rings + rounded caps)"""
    import bmesh
    bm = bmesh.new()
    rings = []
    n = len(pts)
    for i in range(n):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        side = t.cross(upv).normalized()
        u = side.cross(t).normalized()
        rings.append([bm.verts.new(pts[i] + (u * math.cos(2 * math.pi * j / seg) + side * math.sin(2 * math.pi * j / seg)) * radii[i])
                      for j in range(seg)])
    for i in range(n - 1):
        for j in range(seg):
            a, b = rings[i][j], rings[i][(j + 1) % seg]
            c, d = rings[i + 1][(j + 1) % seg], rings[i + 1][j]
            bm.faces.new((a, b, c, d))
    for idx, sgn in ((0, -1), (n - 1, 1)):
        t = (pts[min(idx + 1, n - 1)] - pts[max(idx - 1, 0)]).normalized() * sgn
        tip = bm.verts.new(pts[idx] + t * radii[idx] * 0.8)
        r = rings[idx]
        for j in range(seg):
            f = (r[j], r[(j + 1) % seg], tip) if sgn > 0 else (r[(j + 1) % seg], r[j], tip)
            bm.faces.new(f)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = k.mesh_obj(name, bm, m, smooth=True)
    sub = o.modifiers.new("sub", "SUBSURF")
    sub.levels = sub.render_levels = 1
    return o


def sky_whale(k, pts, r_max, m, spot_m=None, name="whale", seed=0, spots=60, up=(0, 0, 1), fluke=True):
    """colossal spotted whale along pts (head first, tail last): tapered body, pectoral fins, tail flukes and pale
    spots; returns the joined object. pts are Vectors/tuples, r_max the girth radius."""
    rnd = random.Random(seed)
    pts = [Vector(p) for p in pts]
    n = len(pts)
    prof = []
    for i in range(n):
        t = i / (n - 1)
        prof.append(r_max * (0.6 + 0.4 * t / 0.25) if t < 0.25 else r_max * max(0.08, 1.0 - ((t - 0.25) / 0.75) ** 1.2 * 0.92))
    upv = Vector(up)
    P = [_tube(k, pts, prof, m, upv, name + "_body")]

    def frame(i):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        side = t.cross(upv).normalized()
        u = side.cross(t).normalized()
        return t, side, u
    i = max(1, int(n * 0.08))
    t, side, u = frame(i)
    eye_m = k.mat(name + "_eye", (0.02, 0.02, 0.03), 0.2)
    for sx in (-1, 1):
        P.append(k.sphere(f"{name}_eye{sx}", prof[i] * 0.09, tuple(pts[i] + side * sx * prof[i] * 0.93 - u * prof[i] * 0.2), eye_m, seg=10))
    # pectoral fins
    i = int(n * 0.3)
    t, side, u = frame(i)
    for sx in (-1, 1):
        c = pts[i] + side * sx * prof[i] * 1.2 - u * prof[i] * 0.4 - t * prof[i] * 0.3
        f = k.sphere(f"{name}_fin{sx}", prof[i] * 0.9, tuple(c), m, seg=16, scale=(1.0, 0.35, 0.12))
        f.rotation_euler = (side * sx - t * 0.6 - u * 0.3).to_track_quat("X", "Z").to_euler()
        P.append(f)
    if fluke:
        t, side, u = frame(n - 1)
        for sx in (-1, 1):
            c = pts[-1] + side * sx * r_max * 0.75 + t * r_max * 0.35
            f = k.sphere(f"{name}_fluke{sx}", r_max * 0.8, tuple(c), m, seg=16, scale=(1.0, 0.4, 0.1))
            f.rotation_euler = (side * sx + t * 0.5).to_track_quat("X", "Z").to_euler()
            P.append(f)
    # dorsal ridge
    i = int(n * 0.55)
    t, side, u = frame(i)
    d = k.sphere(name + "_dorsal", prof[i] * 0.45, tuple(pts[i] + u * prof[i] * 0.95), m, seg=12, scale=(1.0, 0.25, 0.6))
    d.rotation_euler = t.to_track_quat("X", "Z").to_euler()
    P.append(d)
    if spot_m is not None:
        for s in range(spots):
            i = rnd.randint(1, n - 2)
            t, side, u = frame(i)
            a = math.radians(rnd.uniform(-110, 110))
            nrm = (u * math.cos(a) + side * math.sin(a)).normalized()
            rr = prof[i] * rnd.uniform(0.06, 0.13)
            sp = k.sphere(f"{name}_spot{s}", rr, tuple(pts[i] + nrm * prof[i] * 0.97), spot_m, seg=8, scale=(1, 1, 0.3))
            sp.rotation_euler = nrm.to_track_quat("Z", "Y").to_euler()
            P.append(sp)
    return k.join(P, name)


# ------------------------------------------------------------------ wave 17 helpers (REF-0065/0074/0077/0079/0080/0082)
def beam(k, p0, p1, w, m, thick=None, name="beam", taper=1.0):
    """straight bar / blade / staff from p0 to p1: width w across, thickness thick (default w), optional taper at p1"""
    import bmesh
    from mathutils import Matrix
    p0, p1 = Vector(p0), Vector(p1)
    L = (p1 - p0).length
    t = thick if thick is not None else w
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=0.5, radius2=0.5 * taper, depth=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * w * 1.414, v.co.y * t * 1.414, (v.co.z + 0.5) * L))
    o = k.mesh_obj(name, bm, m)
    o.location = p0
    o.rotation_euler = (p1 - p0).normalized().to_track_quat("Z", "Y").to_euler()
    return o


def armored_giant(k, loc, s=1.0, face=0.0, armor=None, iron=None, skin=None, eye_m=None, grip=(0.55, -0.55, 3.35),
                  tip=(1.9, -0.9, 5.6), blade_m=None, name="giant", horns=True):
    """towering horned armoured warrior (rakshasa / maharathi boss) from primitives, ~3.4 m at s=1, facing -Y before
    rotation; both hands on one huge cleaver-sword: grip and tip are local points (x out to his left = +X)"""
    armor = armor or k.mat(name + "_armor", (0.6, 0.06, 0.02), 0.4, 0.3)
    iron = iron or k.mat(name + "_iron", (0.05, 0.05, 0.055), 0.45, 0.8)
    skin = skin or k.mat(name + "_skin", (0.08, 0.06, 0.06), 0.6)
    eye_m = eye_m or k.emission(name + "_eye", (1.0, 0.45, 0.1), 6.0)
    blade_m = blade_m or k.mat(name + "_blade", (0.55, 0.58, 0.62), 0.25, 1.0)
    P = []
    for sx in (-1, 1):
        P.append(k.cyl(name + f"_leg{sx}", 0.24, 1.45, (sx * 0.36, 0.05 * sx, 0), iron, seg=12, r2=0.3))
        P.append(k.cyl(name + f"_greave{sx}", 0.27, 0.6, (sx * 0.36, 0.05 * sx, 0.1), armor, seg=12, r2=0.25))
        P.append(k.box(name + f"_foot{sx}", (0.32, 0.5, 0.16), (sx * 0.36, -0.12 + 0.05 * sx, 0.08), iron))
    P.append(k.cyl(name + "_skirt", 0.72, 0.75, (0, 0, 1.0), armor, seg=16, r2=0.5))
    P.append(k.sphere(name + "_torso", 0.75, (0, 0.05, 2.25), armor, seg=20, scale=(1.0, 0.68, 0.95)))
    P.append(k.sphere(name + "_belly", 0.55, (0, -0.1, 1.7), iron, seg=16, scale=(1.0, 0.7, 0.6)))
    for z in (2.0, 2.3, 2.6):    # lamellar bands
        P.append(k.torus(name + f"_band{z}", 0.68 * (1.0 - abs(z - 2.25) * 0.5), 0.035, (0, 0.05, z), iron,
                         scale=(1.0, 0.7, 1.0), seg=32, minor=6))
    for sx in (-1, 1):
        P.append(k.sphere(name + f"_pauldron{sx}", 0.42, (sx * 0.82, 0.05, 2.75), armor, seg=16, scale=(1.1, 0.9, 0.7)))
        P.append(k.sphere(name + f"_spike{sx}", 0.18, (sx * 0.95, 0.05, 3.05), iron, seg=8, scale=(0.5, 0.5, 1.4)))
    P.append(k.sphere(name + "_head", 0.27, (0, -0.08, 3.22), skin, seg=16, scale=(0.9, 1.0, 1.05)))
    P.append(k.sphere(name + "_helm", 0.32, (0, 0.0, 3.32), armor, seg=16, scale=(1.0, 1.0, 0.8)))
    P.append(k.box(name + "_mask", (0.36, 0.08, 0.2), (0, -0.33, 3.15), iron))
    for sx in (-1, 1):
        P.append(k.sphere(name + f"_eye{sx}", 0.045, (sx * 0.09, -0.38, 3.2), eye_m, seg=8))
        if horns:
            P.append(curled_horn(k, (sx * 0.24, -0.02, 3.45), (sx * 0.8, -0.1, 0.6), iron, r0=0.09, L=0.75, curl=1.6,
                                 name=name + f"_horn{sx}"))
    g = Vector(grip)
    for sx in (-1, 1):
        sh = Vector((sx * 0.85, 0.0, 2.65))
        hand = g + Vector((sx * 0.08, 0, -0.12 * (sx + 1) / 2))
        el = sh.lerp(hand, 0.5) + Vector((sx * 0.35, 0.15, -0.35))
        P.append(limb(k, sh, el, hand, armor if sx > 0 else skin, r=0.17, name=name + f"_arm{sx}"))
    t = Vector(tip)
    d = (t - g).normalized()
    P.append(beam(k, g - d * 0.4, g + d * 0.25, 0.07, iron, name=name + "_hilt"))
    P.append(beam(k, g + d * 0.25, g + d * 0.33, 0.45, armor, thick=0.1, name=name + "_guard"))
    P.append(beam(k, g + d * 0.33, t, 0.34, blade_m, thick=0.04, taper=1.35, name=name + "_blade"))
    o = k.join(P, name)
    o.scale = (s, s, s)
def sss_feather_mat(k, name, color=(0.35, 0.14, 0.1), sss_radius=(1.0, 0.42, 0.22), sss_weight=0.75, rough=0.38):
    """Principled BSDF with thin-sheet subsurface scattering for backlit feathers."""
    m = k.mat(name, color, rough=rough, metal=0.0, spec=0.45)
    b = m.node_tree.nodes["Principled BSDF"]
    for key, val in (("Subsurface Weight", sss_weight), ("Subsurface Scale", 0.08),
                     ("Subsurface Radius", sss_radius), ("Coat Weight", 0.15)):
        if key in b.inputs:
            b.inputs[key].default_value = val
    return m


def lightning_bolt(k, p0, p1, m, segments=12, jitter=0.35, width=0.09, seed=0, forks=3, name="bolt"):
    """Jagged anime lightning arc from p0 to p1 with sharp branching forks."""
    rnd = random.Random(seed)
    p0, p1 = Vector(p0), Vector(p1)
    pts = []
    for i in range(segments + 1):
        t = i / segments
        p = p0.lerp(p1, t)
        if 0 < i < segments:
            p += Vector((rnd.uniform(-jitter, jitter) * 0.4, rnd.uniform(-jitter, jitter) * 0.4, rnd.uniform(-jitter, jitter)))
        pts.append(p)
    ws = [width * (0.5 + 0.7 * math.sin(math.pi * i / segments)) for i in range(segments + 1)]
    P = [k.ribbon(name + "_main", pts, ws, m, up=(0, 1, 0))]
    for f in range(forks):
        idx = rnd.randint(2, max(2, segments - 2))
        bp = pts[idx]
        d = (p1 - p0).normalized()
        side = Vector((rnd.uniform(-0.8, 0.8), rnd.uniform(-0.3, 0.3), rnd.choice((-1, 1)) * rnd.uniform(0.5, 1.2))).normalized()
        fpts = [bp, bp + (d * 0.5 + side * 0.8) * jitter * 1.4, bp + (d * 0.9 + side * 1.5) * jitter * 2.2]
        P.append(k.ribbon(f"{name}_fork{f}", fpts, [width * 0.65, width * 0.35, 0.0], m, up=(0, 1, 0)))
    o = k.join(P, name)
    o.visible_shadow = False
    return o


def kiritamukuta_crown(k, loc, gold_m, gem_m, scale=1.0, name="crown"):
    """Tapered classical Indian Kiritamukuta crown with tiered lotus bands and finial."""
    s = scale
    P = [
        k.torus(name + "_base", 0.115 * s, 0.018 * s, (0, 0, 0.01 * s), gold_m, seg=32, minor=8),
        k.cyl(name + "_t1", 0.11 * s, 0.10 * s, (0, 0, 0.02 * s), gold_m, seg=16, r2=0.088 * s),
        k.torus(name + "_b1", 0.095 * s, 0.013 * s, (0, 0, 0.11 * s), gem_m, seg=24, minor=6),
        k.cyl(name + "_t2", 0.085 * s, 0.11 * s, (0, 0, 0.12 * s), gold_m, seg=16, r2=0.055 * s),
        k.torus(name + "_b2", 0.062 * s, 0.01 * s, (0, 0, 0.22 * s), gem_m, seg=24, minor=6),
        k.cyl(name + "_t3", 0.052 * s, 0.10 * s, (0, 0, 0.23 * s), gold_m, seg=12, r2=0.022 * s),
        k.sphere(name + "_kalasha", 0.028 * s, (0, 0, 0.35 * s), gold_m, seg=12, scale=(1, 1, 1.3)),
        k.cyl(name + "_spire", 0.012 * s, 0.08 * s, (0, 0, 0.38 * s), gold_m, seg=8, r2=0.002 * s),
    ]
    c = k.join(P, name)
    c.location = loc
    return c


def bronze_verdigris_mat(k, name="aged_bronze"):
    """PBR hammered bronze with teal-green verdigris oxidation in crevices."""
    m = k.mat(name, (0.45, 0.30, 0.14), rough=0.45, metal=0.88)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 9.0
    nz.inputs["Detail"].default_value = 10.0
    nz.inputs["Roughness"].default_value = 0.65
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.36
    ramp.color_ramp.elements[0].color = (0.11, 0.38, 0.32, 1.0)
    ramp.color_ramp.elements[1].position = 0.60
    ramp.color_ramp.elements[1].color = (0.56, 0.38, 0.17, 1.0)
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.72
    mr.inputs["To Max"].default_value = 0.24
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.55
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def rakshasa_armor_kit(k, loc, bronze_m, sash_m, horn_m, face=0.0, scale=1.0, name="rakshasa_armor"):
    """Cross-chest bronze harness, central carved medallion, asymmetric pauldron, horned helm, and crimson waist sash."""
    s = scale
    P = [
        k.ribbon(name + "_strap1", [(-0.22 * s, -0.14 * s, 1.48 * s), (0.0, -0.18 * s, 1.24 * s), (0.20 * s, -0.13 * s, 1.02 * s)],
                 [0.065 * s, 0.075 * s, 0.065 * s], bronze_m, up=(0, -1, 0)),
        k.ribbon(name + "_strap2", [(0.22 * s, -0.14 * s, 1.48 * s), (0.0, -0.18 * s, 1.24 * s), (-0.20 * s, -0.13 * s, 1.02 * s)],
                 [0.065 * s, 0.075 * s, 0.065 * s], bronze_m, up=(0, -1, 0)),
        k.disc(name + "_med_disc", 0.11 * s, (0.0, -0.19 * s, 1.24 * s), bronze_m, rot=(85, 0, 0), seg=24),
        k.torus(name + "_med_rim", 0.11 * s, 0.022 * s, (0.0, -0.19 * s, 1.24 * s), bronze_m, rot=(85, 0, 0), seg=28, minor=8),
        k.sphere(name + "_pauldron", 0.18 * s, (0.28 * s, 0.0, 1.48 * s), bronze_m, seg=18, scale=(1.15, 0.95, 0.72)),
        k.torus(name + "_pauldron_lip", 0.16 * s, 0.024 * s, (0.29 * s, 0.0, 1.44 * s), bronze_m, rot=(10, 28, 0), seg=24, minor=6),
        k.cyl(name + "_pauldron_spike", 0.03 * s, 0.16 * s, (0.36 * s, 0.0, 1.56 * s), bronze_m, seg=8, r2=0.004 * s, rot=(0, -35, 0)),
        k.sphere(name + "_helm", 0.145 * s, (0.0, 0.0, 1.71 * s), bronze_m, seg=20, scale=(0.95, 1.05, 1.05)),
        k.torus(name + "_brow", 0.135 * s, 0.02 * s, (0.0, -0.02 * s, 1.67 * s), bronze_m, rot=(12, 0, 0), seg=24, minor=6),
        k.torus(name + "_sash_belt", 0.21 * s, 0.048 * s, (0.0, 0.0, 0.98 * s), sash_m, seg=28, minor=8),
        k.ribbon(name + "_sash_drop", [(-0.08 * s, -0.20 * s, 0.96 * s), (-0.11 * s, -0.23 * s, 0.56 * s), (-0.13 * s, -0.25 * s, 0.34 * s)],
                 [0.11 * s, 0.13 * s, 0.14 * s], sash_m, up=(0, -1, 0)),
    ]
    for sx in (-1, 1):
        h_pts = [(sx * 0.11 * s, -0.01 * s, 1.74 * s), (sx * 0.24 * s, 0.03 * s, 1.84 * s), (sx * 0.28 * s, -0.05 * s, 1.97 * s)]
        P.append(k.ribbon(f"{name}_horn{sx}", h_pts, [0.055 * s, 0.035 * s, 0.008 * s], horn_m, up=(0, 1, 0)))
    o = k.join(P, name)
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(face))
    return o


def star_mat(name, base=(0.02, 0.01, 0.06), glow=(0.25, 0.12, 0.6), star=(1.0, 0.95, 1.0), scale=60.0,
             strength=2.0, star_strength=12.0, nebula_scale=2.5):
    """'internal starfield' body shader: emission only, deep indigo base with violet nebula noise + sharp white stars
    (voronoi points), plus a fresnel rim in the nebula colour"""
    import bpy
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (1, 1, 1, 1)
    ramp.color_ramp.elements[1].position = 0.06
    ramp.color_ramp.elements[1].color = (0, 0, 0, 1)
    nt.links.new(vor.outputs["Distance"], ramp.inputs["Fac"])
    noi = nt.nodes.new("ShaderNodeTexNoise")
    noi.inputs["Scale"].default_value = nebula_scale
    noi.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], noi.inputs["Vector"])
    neb = nt.nodes.new("ShaderNodeValToRGB")
    neb.color_ramp.elements[0].position = 0.35
    neb.color_ramp.elements[0].color = (*base, 1)
    neb.color_ramp.elements[1].position = 0.75
    neb.color_ramp.elements[1].color = (*glow, 1)
    nt.links.new(noi.outputs["Fac"], neb.inputs["Fac"])
    fr = nt.nodes.new("ShaderNodeLayerWeight")
    fr.inputs["Blend"].default_value = 0.35
    rim = nt.nodes.new("ShaderNodeMix")
    rim.data_type = "RGBA"
    rim.blend_type = "ADD"
    nt.links.new(fr.outputs["Facing"], rim.inputs["Factor"])
    nt.links.new(neb.outputs["Color"], rim.inputs["A"])
    rim.inputs["B"].default_value = (*glow, 1)
    st = nt.nodes.new("ShaderNodeMix")
    st.data_type = "RGBA"
    st.blend_type = "ADD"
    st.inputs["Factor"].default_value = 1.0
    nt.links.new(rim.outputs["Result"], st.inputs["A"])
    sc = nt.nodes.new("ShaderNodeMix")
    sc.data_type = "RGBA"
    sc.blend_type = "MULTIPLY"
    sc.inputs["Factor"].default_value = 1.0
    nt.links.new(ramp.outputs["Color"], sc.inputs["A"])
    sc.inputs["B"].default_value = tuple(c * star_strength / max(strength, 1e-3) for c in star) + (1,)
    nt.links.new(sc.outputs["Result"], st.inputs["B"])
    nt.links.new(st.outputs["Result"], em.inputs["Color"])
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def checker_mat(name, c1=(0.32, 0.4, 0.42), c2=(0.18, 0.24, 0.26), scale=40.0, emit=0.0, rough=0.9):
    """viewport-style checkerboard (diffuse, optional self-glow so it reads inside a dome)"""
    import bpy
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    ch = nt.nodes.new("ShaderNodeTexChecker")
    ch.inputs["Scale"].default_value = scale
    ch.inputs["Color1"].default_value = (*c1, 1)
    ch.inputs["Color2"].default_value = (*c2, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Generated"], ch.inputs["Vector"])
    nt.links.new(ch.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    if emit > 0:
        nt.links.new(ch.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit
    return m


def colossal_hand(k, wrist, s, m, name="hand", curl=0.25, spread=0.12, face=0.0, tilt=0.0):
    """open upturned palm from primitives: wrist at local origin, palm + four fingers reach along local +Y, thumb on -X,
    fingers cupped upward by `curl` (radians per joint). s = palm length. Rotated by face (Z) then tilt (X)."""
    P = [k.sphere(name + "_palm", 0.5 * s, (0, 0.5 * s, 0), m, seg=24, scale=(0.95, 1.05, 0.32)),
         k.cyl(name + "_wrist", 0.33 * s, 1.6 * s, (0, -0.05 * s, 0), m, seg=20, rot=(90, 0, 0), r2=0.42 * s)]
    lens = (0.38, 0.42, 0.4, 0.32)
    for i, L in enumerate(lens):
        x = (-0.27 + i * 0.18) * s
        p = Vector((x, 0.95 * s, 0.03 * s))
        d = Vector((math.sin(spread * (i - 1.5)), 1, 0)).normalized()
        r = 0.085 * s * (1.0 if i < 3 else 0.85)
        for j in range(3):
            seg = L * s * (0.45, 0.33, 0.27)[j] * 1.25
            q = p + d * seg
            c = k.cyl(name + f"_f{i}{j}", r, seg, (0, 0, 0), m, seg=12, r2=r * 0.88)
            c.location = p
            c.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
            P.append(c)
            P.append(k.sphere(name + f"_k{i}{j}", r * 0.95, tuple(q), m, seg=12))
            ax = Vector((1, 0, 0))
            from mathutils import Matrix
            d = (Matrix.Rotation(curl, 3, ax) @ d).normalized()
            r *= 0.88
            p = q
    # thumb
    p = Vector((-0.42 * s, 0.25 * s, 0.0))
    d = Vector((-0.6, 0.8, 0.25)).normalized()
    r = 0.11 * s
    for j in range(2):
        q = p + d * 0.3 * s
        c = k.cyl(name + f"_t{j}", r, 0.3 * s, (0, 0, 0), m, seg=12, r2=r * 0.85)
        c.location = p
        c.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        P.append(c)
        P.append(k.sphere(name + f"_tk{j}", r * 0.9, tuple(q), m, seg=12))
        d = (d + Vector((0.5, 0.2, 0.15))).normalized()
        r *= 0.85
        p = q
    o = k.join(P, name)
    o.location = wrist
    o.rotation_euler = (math.radians(tilt), 0, math.radians(face))
    return o


def galaxy(k, center, r, m_core, m_arm, face_to=None, arms=3, n=160, seed=0, name="galaxy"):
    """miniature spiral galaxy: glowing core sphere + small emissive specks on log-spiral arms, faced to face_to"""
    rnd = random.Random(seed)
    P = [k.sphere(name + "_core", r * 0.18, (0, 0, 0), m_core, seg=16)]
    for i in range(n):
        a_arm = 2 * math.pi * (i % arms) / arms
        t = rnd.random()
        ang = a_arm + t * 4.2 + rnd.uniform(-0.25, 0.25)
        rr = r * (0.15 + 0.85 * t)
        p = (math.cos(ang) * rr, 0, math.sin(ang) * rr)
        P.append(k.sphere(name + f"_s{i}", r * rnd.uniform(0.012, 0.035) * (1.3 - t), p, m_arm if t > 0.25 else m_core,
                          seg=6))
    o = k.join(P, name)
    o.location = center
    if face_to is not None:
        o.rotation_euler = (Vector(face_to) - Vector(center)).to_track_quat("-Y", "Z").to_euler()
    o.visible_shadow = False
def chest_strap_harness(k, loc, leather_m, bronze_m, cloth_m, face=0.0, scale=1.0, name="harness"):
    """Sleeveless crossed leather/bronze chest-strap harness + bracers + waist wrap."""
    s = scale
    P = [
        k.ribbon(name + "_x1", [(-0.18 * s, -0.14 * s, 1.46 * s), (0.0, -0.17 * s, 1.24 * s), (0.17 * s, -0.13 * s, 1.02 * s)],
                 [0.05 * s, 0.055 * s, 0.05 * s], leather_m, up=(0, -1, 0)),
        k.ribbon(name + "_x2", [(0.18 * s, -0.14 * s, 1.46 * s), (0.0, -0.17 * s, 1.24 * s), (-0.17 * s, -0.13 * s, 1.02 * s)],
                 [0.05 * s, 0.055 * s, 0.05 * s], leather_m, up=(0, -1, 0)),
        k.disc(name + "_buckle", 0.065 * s, (0.0, -0.175 * s, 1.24 * s), bronze_m, rot=(85, 0, 0), seg=20),
        k.torus(name + "_belt", 0.19 * s, 0.032 * s, (0.0, 0.0, 0.99 * s), leather_m, seg=28, minor=6),
        k.cyl(name + "_kilt", 0.21 * s, 0.44 * s, (0.0, 0.0, 0.56 * s), cloth_m, seg=18, r2=0.185 * s),
    ]
    for sx in (-1, 1):
        P.append(k.cyl(name + f"_bracer{sx}", 0.052 * s, 0.20 * s, (sx * 0.24 * s, -0.05 * s, 0.92 * s), bronze_m, seg=12, r2=0.044 * s))
    o = k.join(P, name)
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(face))
    return o


def gripping_hand_arm(k, loc, skin_m, bracer_m, sleeve_m, rot=(0, 0, 0), scale=1.0, name="grip_hand"):
    """Macro muscular forearm with bronze bracer and 5 articulated fingers gripping a knotted rope."""
    s = scale
    P = [
        k.cyl(name + "_forearm", 0.095 * s, 0.55 * s, (-0.45 * s, 0.0, 0.0), skin_m, seg=16, r2=0.072 * s, rot=(0, 90, 0)),
        k.cyl(name + "_bracer", 0.088 * s, 0.26 * s, (-0.28 * s, 0.0, 0.0), bracer_m, seg=16, r2=0.078 * s, rot=(0, 90, 0)),
        k.torus(name + "_bracer_rim", 0.082 * s, 0.012 * s, (-0.04 * s, 0.0, 0.0), bracer_m, rot=(0, 90, 0), seg=24, minor=6),
        k.box(name + "_palm", (0.13 * s, 0.11 * s, 0.055 * s), (0.08 * s, 0.0, 0.0), skin_m),
        k.sphere(name + "_sh_pad", 0.16 * s, (-0.52 * s, 0.0, 0.04 * s), sleeve_m, seg=14, scale=(1.1, 1.0, 0.85)),
    ]
    for i, yy in enumerate((-0.042, -0.014, 0.014, 0.042)):
        P.append(k.cyl(f"{name}_f{i}a", 0.018 * s, 0.075 * s, (0.14 * s, yy * s, 0.0), skin_m, seg=8, r2=0.015 * s, rot=(0, 82, 0)))
        P.append(k.cyl(f"{name}_f{i}b", 0.015 * s, 0.065 * s, (0.20 * s, yy * s, -0.01 * s), skin_m, seg=8, r2=0.012 * s, rot=(0, 145, 0)))
    P.append(k.cyl(name + "_thumb", 0.021 * s, 0.085 * s, (0.09 * s, 0.055 * s, 0.02 * s), skin_m, seg=8, r2=0.015 * s, rot=(55, 65, 0)))
    o = k.join(P, name)
    o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    return o


def royal_devi_portrait(k, loc, silk_m, blouse_m, skin_m, gold_m, pearl_m, bangle_m, hair_m, name="devi"):
    """Sculpted classical royal woman portrait bust: crimson zari saree, emerald blouse, bangles, pearl nath, crown."""
    P = [
        k.cyl(name + "_waist", 0.16, 0.28, (0, 0, 0.92), blouse_m, seg=18, r2=0.19),
        k.sphere(name + "_chest", 0.21, (0, -0.02, 1.20), blouse_m, seg=20, scale=(1.08, 0.78, 0.95)),
        k.ribbon(name + "_saree_drape", [(-0.22, 0.04, 1.36), (-0.06, -0.18, 1.18), (0.14, -0.19, 1.02), (0.24, 0.02, 0.88)],
                 [0.16, 0.20, 0.22, 0.24], silk_m, up=(0, -1, 0)),
        k.ribbon(name + "_zari_border", [(-0.18, 0.03, 1.37), (-0.02, -0.19, 1.20), (0.18, -0.20, 1.04)],
                 [0.035, 0.04, 0.04], gold_m, up=(0, -1, 0)),
        k.cyl(name + "_neck", 0.058, 0.14, (0, 0, 1.34), skin_m, seg=14, r2=0.052),
        k.sphere(name + "_head", 0.115, (0, -0.01, 1.54), skin_m, seg=24, scale=(0.88, 0.96, 1.10)),
        k.sphere(name + "_hair", 0.135, (0.01, 0.04, 1.55), hair_m, seg=18, scale=(1.05, 1.05, 1.18)),
        k.ribbon(name + "_hair_flow", [(0.08, 0.06, 1.52), (0.20, 0.08, 1.28), (0.28, 0.10, 0.98)], [0.16, 0.20, 0.22], hair_m, up=(0, -1, 0)),
        kiritamukuta_crown(k, (0.0, -0.01, 1.63), gold_m, k.mat(name + "_ruby", (0.85, 0.10, 0.12), 0.2), scale=0.95, name=name + "_crown"),
        k.torus(name + "_choker", 0.072, 0.014, (0, -0.01, 1.38), gold_m, rot=(18, 0, 0), seg=24, minor=6),
        k.torus(name + "_haram", 0.115, 0.016, (0, -0.04, 1.28), gold_m, rot=(32, 0, 0), seg=28, minor=6),
        k.torus(name + "_nath", 0.024, 0.004, (-0.028, -0.108, 1.515), pearl_m, rot=(0, 82, 12), seg=20, minor=6),
        k.cyl(name + "_uarmL", 0.044, 0.26, (0.20, -0.02, 1.16), blouse_m, seg=10, rot=(18, -28, 0)),
        k.cyl(name + "_farmL", 0.036, 0.25, (0.29, -0.10, 1.26), skin_m, seg=10, rot=(-16, 14, 0)),
        k.sphere(name + "_handL", 0.042, (0.26, -0.15, 1.52), skin_m, seg=10, scale=(0.75, 0.5, 1.3)),
    ]
    for b in range(4):
        P.append(k.torus(name + f"_bangle{b}", 0.042, 0.006, (0.275, -0.125, 1.43 + b * 0.016), bangle_m, rot=(12, 0, 0), seg=20, minor=6))
    for sx in (-1, 1):
        P.append(k.sphere(name + f"_jhumka{sx}", 0.018, (sx * 0.10, -0.01, 1.49), gold_m, seg=10, scale=(1, 1, 1.4)))
    o = k.join(P, name)
    o.location = loc
    return o


def rakshasa_maw_claws(k, loc, skin_m, tusk_m, horn_m, scale=1.0, rot=(0, 0, 0), name="rakshasa_maw"):
    """Giant tusked Rakshasa maw & lunging clawed hands for jungle monster peril shots."""
    s = scale
    P = [
        k.sphere(name + "_cranium", 0.85 * s, (0, 0, 0.7 * s), skin_m, seg=18, scale=(1.15, 1.25, 0.9)),
        k.box(name + "_jaw_lo", (1.25 * s, 1.1 * s, 0.45 * s), (0, -0.45 * s, 0.25 * s), skin_m, rot=(22, 0, 0)),
        k.sphere(name + "_brow", 0.65 * s, (0, -0.45 * s, 1.15 * s), skin_m, seg=14, scale=(1.35, 0.8, 0.55)),
    ]
    for sx in (-1, 1):
        P.append(k.cyl(name + f"_tusk{sx}", 0.11 * s, 0.75 * s, (sx * 0.46 * s, -0.82 * s, 0.38 * s), tusk_m, seg=10, r2=0.01 * s, rot=(-38, 12 * sx, 0)))
        P.append(k.ribbon(name + f"_horn{sx}", [(sx * 0.55 * s, 0.0, 1.1 * s), (sx * 1.1 * s, 0.2 * s, 1.45 * s), (sx * 1.3 * s, -0.1 * s, 1.9 * s)],
                          [0.18 * s, 0.11 * s, 0.02 * s], horn_m, up=(0, 1, 0)))
        P.append(k.cyl(name + f"_arm{sx}", 0.28 * s, 1.8 * s, (sx * 1.35 * s, -0.3 * s, 0.3 * s), skin_m, seg=12, r2=0.22 * s, rot=(55, -24 * sx, 0)))
        P.append(k.sphere(name + f"_palm{sx}", 0.35 * s, (sx * 1.15 * s, -1.35 * s, 1.35 * s), skin_m, seg=12))
        for c in range(3):
            P.append(k.cyl(name + f"_claw{sx}_{c}", 0.06 * s, 0.45 * s, (sx * (0.95 + c * 0.2) * s, -1.55 * s, 1.55 * s),
                           tusk_m, seg=8, r2=0.005 * s, rot=(40, 0, 0)))
    o = k.join(P, name)
    o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    return o


def hollow_trunk_frame(k, loc, bark_m, moss_m, name="hollow_trunk"):
    """Huge curved hollow tree trunk mouth enclosing foreground camera and looking out into forest."""
    P = []
    segs = 18
    for i in range(segs):
        a = 2 * math.pi * i / segs
        x = math.cos(a) * 3.1
        z = math.sin(a) * 2.2 + 1.4
        r = 0.72 + 0.18 * math.sin(i * 2.3)
        P.append(k.cyl(f"{name}_rib{i}", r, 5.2, (x, -2.2, z), bark_m, seg=10, r2=r * 0.9, rot=(-90, 0, 0)))
        if i % 2 == 0:
            P.append(k.sphere(f"{name}_moss{i}", 0.45, (x * 0.92, 1.8, z * 0.95), moss_m, seg=10, scale=(1.2, 1.4, 0.7)))
    o = k.join(P, name)
    o.location = loc
    return o


# ------------------------------------------------------------------ redo helpers (14 Dec)
def body_front(h, x, z, y0=-2.0, default=-0.12):
    """y of the hero's front surface at world (x, z): ray-cast toward +Y onto the posed meshes (hero faces -Y)"""
    import bpy
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    hit, loc, nrm, idx, ob, mtx = bpy.context.scene.ray_cast(dg, Vector((x, y0, z)), Vector((0, 1, 0)))
    return loc.y if hit else default


def fitted_rakshasa_kit(k, h, bronze_m, sash_m, horn_m, eye_m=None, name="kit", off=0.018):
    """rakshasa armour fitted to a posed hero facing -Y (build it before any other geometry: it ray-casts the body):
    cross-chest straps hugging the chest, carved medallion, layered left pauldron, open-face horned helm, cloth sash.
    Returns (armor_parts, eye_objs)."""
    import bpy
    from mathutils import Matrix
    bpy.context.view_layer.update()
    hd = h.rig.matrix_world @ h.pb["head"].head
    sc = h.rig.scale[0]
    zc, zsh, zw = 1.2 * sc, 1.42 * sc, 1.0 * sc
    P = []

    def strap(a, b, w, nm, n=9):
        pts = []
        for i in range(n):
            t = i / (n - 1)
            x = a[0] + (b[0] - a[0]) * t
            z = a[1] + (b[1] - a[1]) * t
            pts.append((x, body_front(h, x, z) - off, z))
        o = k.ribbon(nm, pts, [w] * n, bronze_m, up=(0, -1, 0))
        md = o.modifiers.new("solid", "SOLIDIFY")
        md.thickness = 0.014
        return o

    P.append(strap((-0.19 * sc, zsh - 0.02), (0.17 * sc, zw), 0.075 * sc, name + "_strapA"))
    P.append(strap((0.19 * sc, zsh - 0.02), (-0.17 * sc, zw), 0.075 * sc, name + "_strapB"))
    # studs along straps
    for sx in (-1, 1):
        for i in range(1, 6):
            t = i / 6
            x = -sx * 0.19 * sc + (sx * 0.17 * sc + sx * 0.19 * sc) * t
            z = (zsh - 0.02) + (zw - zsh + 0.02) * t
            if abs(x) < 0.05:
                continue
            P.append(k.sphere(f"{name}_stud{sx}{i}", 0.012 * sc, (x, body_front(h, x, z) - off - 0.014, z), bronze_m, seg=8))
    # medallion at the crossing
    zm = (zsh - 0.02 + zw) / 2
    ym = body_front(h, 0.0, zm) - off - 0.02
    P.append(k.cyl(name + "_med", 0.10 * sc, 0.03, (0, ym + 0.02, zm), bronze_m, seg=32, rot=(90, 0, 0)))
    P.append(k.torus(name + "_med_rim", 0.10 * sc, 0.016 * sc, (0, ym - 0.012, zm), bronze_m, rot=(90, 0, 0), seg=32, minor=8))
    # carved boar face on the medallion: snout + brow + tusks
    P.append(k.sphere(name + "_snout", 0.034 * sc, (0, ym - 0.025, zm - 0.015), bronze_m, seg=12, scale=(1.0, 0.8, 0.8)))
    P.append(k.sphere(name + "_brow", 0.05 * sc, (0, ym - 0.016, zm + 0.035), bronze_m, seg=12, scale=(1.3, 0.5, 0.45)))
    for sx in (-1, 1):
        P.append(curled_horn(k, (sx * 0.025 * sc, ym - 0.03, zm - 0.03), (sx * 0.6, -0.3, 0.7), horn_m, r0=0.012 * sc,
                             L=0.07 * sc, curl=1.6, n=5, name=f"{name}_tusk{sx}"))
    # layered pauldron on the hero's left shoulder (+X)
    for i in range(3):
        P.append(k.sphere(f"{name}_paul{i}", (0.15 - 0.022 * i) * sc, (0.24 * sc + 0.02 * i, 0.0, zsh + 0.02 - 0.075 * i),
                          bronze_m, seg=20, scale=(1.0, 1.05, 0.55)))
    for j in range(3):
        P.append(k.cyl(f"{name}_spike{j}", 0.022 * sc, 0.13 * sc, (0.22 * sc + 0.06 * j, -0.02 + 0.03 * (j - 1), zsh + 0.07),
                       bronze_m, seg=8, r2=0.003, rot=(0, 30 + 12 * j, 0)))
    # right shoulder: a single strap buckle only (asymmetric)
    P.append(k.sphere(name + "_rbuckle", 0.04 * sc, (-0.19 * sc, body_front(h, -0.19 * sc, zsh - 0.02) - off - 0.01, zsh - 0.02),
                      bronze_m, seg=12, scale=(1, 0.5, 1)))
    # open-face helm: dome above the brow, brow ridge, cheek plates, crest, curled horns
    hz = hd.z + 0.20 * sc
    P.append(k.sphere(name + "_helm", 0.135 * sc, (hd.x, hd.y + 0.01, hz + 0.02), bronze_m, seg=28, scale=(1.0, 1.1, 0.78)))
    yb = body_front(h, 0.0, hz - 0.05, default=hd.y - 0.11)
    P.append(k.torus(name + "_brow_ridge", 0.13 * sc, 0.02 * sc, (hd.x, hd.y + 0.005, hz - 0.045), bronze_m, seg=32, minor=8,
                     scale=(1.0, 1.12, 1.0)))
    P.append(k.ribbon(name + "_crest", [(0, hd.y + 0.14, hz + 0.08), (0, hd.y + 0.02, hz + 0.14), (0, yb - 0.02, hz + 0.02)],
                      [0.02, 0.05, 0.03], bronze_m, up=(1, 0, 0)))
    P[-1].modifiers.new("solid", "SOLIDIFY").thickness = 0.03
    for sx in (-1, 1):
        P.append(curled_horn(k, (sx * 0.11 * sc, hd.y + 0.0, hz + 0.02), (sx * 0.85, -0.1, 0.5), horn_m, r0=0.05 * sc,
                             L=0.46 * sc, curl=2.6, n=12, name=f"{name}_horn{sx}"))
    # sash: crimson cloth band around the waist + two hanging tails
    band = []
    rx, ry = 0.17 * sc, 0.0
    yf = body_front(h, 0.0, zw - 0.02)
    ry = abs(yf) + 0.03
    for i in range(33):
        a = 2 * math.pi * i / 32
        band.append((math.sin(a) * (rx + 0.03), -math.cos(a) * ry, zw - 0.03 + 0.015 * math.sin(3 * a)))
    sash = k.ribbon(name + "_sash", band, [0.11 * sc] * 33, sash_m, up=(0, 0, 1))
    sash.modifiers.new("solid", "SOLIDIFY").thickness = 0.02
    tails = []
    for j, x in enumerate((-0.06, 0.03)):
        pts = [(x * sc, yf - 0.05, zw - 0.06), (x * sc - 0.02, yf - 0.07, zw - 0.3), (x * sc - 0.035 + 0.02 * j, yf - 0.08, zw - 0.55)]
        t = k.ribbon(f"{name}_tail{j}", pts, [0.1 * sc, 0.12 * sc, 0.13 * sc], sash_m, up=(0, -1, 0))
        t.modifiers.new("solid", "SOLIDIFY").thickness = 0.012
        tails.append(t)
    eyes = []
    if eye_m is not None:
        for sx in (-1, 1):
            ex, ez = sx * 0.035 * sc, hd.z + 0.10 * sc
            eyes.append(k.sphere(f"{name}_eye{sx}", 0.013 * sc, (ex, body_front(h, ex, ez, default=hd.y - 0.1) - 0.006, ez), eye_m, seg=10,
                                 scale=(1.3, 0.6, 0.7)))
    return P + [sash] + tails, eyes


def moss_top_mat(name, bark=((0.07, 0.05, 0.03), (0.17, 0.12, 0.07)), moss=((0.06, 0.2, 0.04), (0.2, 0.42, 0.08)),
                 up=0.15, soft=0.35, scale=6.0, bump=0.6):
    """bark everywhere, cushion moss on up-facing surfaces (geometry normal z above `up`), noisy border"""
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.92
    L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    L(geo.outputs["Normal"], sep.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 8
    L(tc.outputs["Object"], nz.inputs["Vector"])
    add = nt.nodes.new("ShaderNodeMath"); add.operation = "ADD"
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 0.5
    L(nz.outputs["Fac"], mul.inputs[0]); L(sep.outputs["Z"], add.inputs[0]); L(mul.outputs[0], add.inputs[1])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = up + 0.25; mr.inputs["From Max"].default_value = up + 0.25 + soft
    L(add.outputs[0], mr.inputs["Value"])
    rb = nt.nodes.new("ShaderNodeValToRGB")
    rb.color_ramp.elements[0].color = (*bark[0], 1); rb.color_ramp.elements[1].color = (*bark[1], 1)
    rm = nt.nodes.new("ShaderNodeValToRGB")
    rm.color_ramp.elements[0].color = (*moss[0], 1); rm.color_ramp.elements[1].color = (*moss[1], 1)
    nz2 = nt.nodes.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = scale * 5; nz2.inputs["Detail"].default_value = 6
    L(tc.outputs["Object"], nz2.inputs["Vector"])
    L(nz2.outputs["Fac"], rb.inputs["Fac"]); L(nz2.outputs["Fac"], rm.inputs["Fac"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    L(mr.outputs["Result"], mx.inputs["Factor"]); L(rb.outputs["Color"], mx.inputs["A"]); L(rm.outputs["Color"], mx.inputs["B"])
    L(mx.outputs["Result"], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump
    L(nz2.outputs["Fac"], bp.inputs["Height"]); L(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def lit_windows_mat(name, wall=(0.12, 0.12, 0.22), lit=(1.0, 0.62, 0.25), scale=0.7, frac=0.35, strength=2.5, seed_scale=3.0):
    """night city facade: wall colour + a grid of small emissive windows, about `frac` of them lit (object coords)"""
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*wall, 1)
    b.inputs["Roughness"].default_value = 0.8
    L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = scale
    br.inputs["Mortar Size"].default_value = 0.08
    br.inputs["Row Height"].default_value = 0.35
    br.inputs["Color1"].default_value = (1, 1, 1, 1); br.inputs["Color2"].default_value = (1, 1, 1, 1)
    br.inputs["Mortar"].default_value = (0, 0, 0, 1)
    L(tc.outputs["Object"], br.inputs["Vector"])
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = scale * seed_scale
    L(tc.outputs["Object"], vo.inputs["Vector"])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "LESS_THAN"; gt.inputs[1].default_value = frac
    L(vo.outputs["Color"], gt.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    L(br.outputs["Color"], mul.inputs[0]); L(gt.outputs[0], mul.inputs[1])
    sm = nt.nodes.new("ShaderNodeMath"); sm.operation = "MULTIPLY"; sm.inputs[1].default_value = strength
    L(mul.outputs[0], sm.inputs[0])
    b.inputs["Emission Color"].default_value = (*lit, 1)
    L(sm.outputs[0], b.inputs["Emission Strength"])
    return m


def snow_ground_mat(name, slate=(0.05, 0.055, 0.065), snow=(0.55, 0.58, 0.62), cover=0.45, scale=1.2):
    """slate paving dusted with snow: noise patches of rough white over dark wet stone"""
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 10
    L(tc.outputs["Object"], nz.inputs["Vector"])
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].position = cover; rp.color_ramp.elements[1].position = cover + 0.08
    rp.color_ramp.elements[0].color = (*slate, 1); rp.color_ramp.elements[1].color = (*snow, 1)
    L(nz.outputs["Fac"], rp.inputs["Fac"]); L(rp.outputs["Color"], b.inputs["Base Color"])
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = 0.35; rr.inputs["To Max"].default_value = 0.9
    rr.inputs["From Min"].default_value = cover; rr.inputs["From Max"].default_value = cover + 0.08
    L(nz.outputs["Fac"], rr.inputs["Value"]); L(rr.outputs["Result"], b.inputs["Roughness"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.3
    L(nz.outputs["Fac"], bp.inputs["Height"]); L(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def snow_lane(k, y0=-3.0, y1=24.0, half_w=2.8, h=(5.5, 8.0), seed=0, lamp=True):
    """narrow snow-dusted night lane of an old town: slate paving with snow, charcoal stone house walls both sides with
    dark doors, wooden balconies and snow on ledges, a faint cool lamp at the far end. Returns (ground, [wall parts])."""
    rnd = random.Random(seed)
    g = k.plane("lane_ground", 2 * half_w + 8, y1 - y0 + 10, (0, (y0 + y1) / 2, 0), snow_ground_mat("lane_snow"))
    wall_m = k.mat_noise("lane_wall", (0.035, 0.035, 0.04), (0.08, 0.08, 0.09), scale=2.5, rough=0.9, bump=0.6)
    wood_m = k.mat_noise("lane_wood", (0.04, 0.03, 0.022), (0.09, 0.065, 0.045), scale=8, rough=0.8, bump=0.3)
    snow_m = k.mat("lane_snow_ledge", (0.62, 0.65, 0.7), rough=0.9)
    door_m = k.mat("lane_door", (0.012, 0.012, 0.015), rough=0.9)
    P = []
    for sx in (-1, 1):
        y = y0
        while y < y1:
            w = rnd.uniform(3.5, 6.0)
            hh = rnd.uniform(*h)
            x = sx * (half_w + 1.5 + rnd.uniform(-0.15, 0.15))
            P.append(k.box(f"house{sx}_{y:.0f}", (3.0, w - 0.1, hh), (x, y + w / 2, hh / 2), wall_m))
            P.append(k.box(f"roofsnow{sx}_{y:.0f}", (3.2, w, 0.12), (x, y + w / 2, hh + 0.06), snow_m))
            P.append(k.box(f"door{sx}_{y:.0f}", (0.08, 1.0, 2.1), (sx * (half_w - 0.02), y + w * 0.4, 1.05), door_m))
            if rnd.random() < 0.6:
                bz = rnd.uniform(2.6, 3.4)
                P.append(k.box(f"balc{sx}_{y:.0f}", (0.7, w * 0.6, 0.12), (sx * (half_w - 0.35), y + w / 2, bz), wood_m))
                P.append(k.box(f"balcsnow{sx}_{y:.0f}", (0.7, w * 0.6, 0.05), (sx * (half_w - 0.35), y + w / 2, bz + 0.085), snow_m))
                P.append(k.box(f"rail{sx}_{y:.0f}", (0.05, w * 0.6, 0.6), (sx * (half_w - 0.68), y + w / 2, bz + 0.36), wood_m))
            y += w
    P.append(k.box("lane_end", (2 * half_w + 6, 1.0, 9.0), (0, y1 + 0.5, 4.5), wall_m))
    if lamp:
        lm = k.emission("lane_lamp", (0.55, 0.7, 1.0), 4.0)
        P.append(k.sphere("lane_lamp", 0.12, (half_w - 0.4, y1 - 1.0, 3.2), lm, seg=10))
        L = k.light("POINT", (half_w - 0.6, y1 - 1.2, 3.1), color=(0.5, 0.65, 1.0), energy=120, size=0.3)
        L.visible_camera = False
    return g, P


def snow_flakes(k, center, spread, n=200, seed=0, size=(0.012, 0.03), streak=0.06, strength=0.9, name="snow"):
    """falling snow as tiny camera-facing streak cards (one mesh), soft white emission so they read in the dark"""
    import bmesh
    rnd = random.Random(seed)
    bm = bmesh.new()
    for i in range(n):
        x = center[0] + rnd.uniform(-spread[0], spread[0])
        y = center[1] + rnd.uniform(-spread[1], spread[1])
        z = center[2] + rnd.uniform(-spread[2], spread[2])
        w = rnd.uniform(*size)
        hgt = w + streak * rnd.uniform(0.3, 1.0)
        dx = rnd.uniform(-0.3, 0.3) * hgt
        vs = [bm.verts.new((x - w / 2, y, z)), bm.verts.new((x + w / 2, y, z)),
              bm.verts.new((x + w / 2 + dx, y, z + hgt)), bm.verts.new((x - w / 2 + dx, y, z + hgt))]
        bm.faces.new(vs)
    o = k.mesh_obj(name, bm, k.emission(name + "_m", (0.9, 0.95, 1.0), strength))
    o.visible_shadow = False
    return o


# ---------------------------------------------------------------- redo wave (agent 1, 14 Dec)
def lathe_pillar(k, loc, h, r, m, name="lathe", seed=0):
    """Hoysala lathe-turned pillar: square plinth, then stacked bells, discs and cushions (one joined mesh, base at loc)"""
    x, y, z = loc
    P = [k.box(name + "_plinth", (r * 2.6, r * 2.6, h * 0.08), (x, y, z + h * 0.04), m)]
    zc = z + h * 0.08
    # (kind, height fraction, radius factor)
    prof = [("cyl", 0.06, 1.15), ("tor", 0.0, 1.1), ("bell", 0.14, 0.75), ("disc", 0.03, 1.2), ("cush", 0.08, 1.15),
            ("cyl", 0.16, 0.62), ("tor", 0.0, 0.7), ("disc", 0.03, 1.05), ("bell", 0.12, 0.7), ("cush", 0.07, 1.25),
            ("disc", 0.025, 1.0), ("cyl", 0.08, 0.6), ("disc", 0.03, 1.3), ("bell", 0.06, 0.95), ("box", 0.05, 1.6)]
    for i, (kind, hf, rf) in enumerate(prof):
        hh = hf * h
        rr = rf * r
        if kind == "cyl":
            P.append(k.cyl(f"{name}_c{i}", rr, hh, (x, y, zc), m, seg=32))
        elif kind == "bell":
            P.append(k.cyl(f"{name}_b{i}", rr * 1.35, hh, (x, y, zc), m, seg=32, r2=rr * 0.7))
        elif kind == "disc":
            P.append(k.cyl(f"{name}_d{i}", rr, hh, (x, y, zc), m, seg=40))
        elif kind == "cush":
            P.append(k.sphere(f"{name}_s{i}", rr, (x, y, zc + hh / 2), m, seg=32, scale=(1, 1, hh / (2 * rr))))
        elif kind == "tor":
            P.append(k.torus(f"{name}_t{i}", rr, r * 0.07, (x, y, zc), m, seg=40, minor=8))
        elif kind == "box":
            P.append(k.box(f"{name}_cap{i}", (rr * 2, rr * 2, hh), (x, y, zc + hh / 2), m))
        zc += hh
    return k.join(P, name)


def frieze_wall(k, cx, w, y, z0, z1, m, m_relief, name="frieze", seed=0, depth=0.5):
    """stone wall block (front face at y) carved with horizontal Hoysala bands: protruding mouldings and rows of
    small relief figures / beads that throw micro-shadows under grazing light. Returns one joined mesh."""
    rnd = random.Random(seed)
    P = [k.box(name + "_core", (w, depth, z1 - z0), (cx, y + depth / 2, (z0 + z1) / 2), m)]
    z = z0
    band = 0
    while z < z1 - 0.15:
        bh = rnd.choice((0.16, 0.22, 0.3, 0.38))
        bh = min(bh, z1 - z)
        P.append(k.box(f"{name}_mould{band}", (w, 0.06, 0.04), (cx, y - 0.03, z + 0.02), m))
        kind = band % 3
        n = int(w / (0.14 if kind == 0 else 0.22))
        for j in range(n):
            xx = cx - w / 2 + (j + 0.5) * w / n
            if kind == 0:          # bead / scroll row
                P.append(k.sphere(f"{name}_bead{band}_{j}", bh * 0.3, (xx, y - 0.02, z + bh * 0.5), m_relief, seg=10,
                                  scale=(1, 0.5, 1)))
            elif kind == 1:        # figure row: body + head in a shallow niche
                fh = bh * 0.72
                P.append(k.box(f"{name}_fig{band}_{j}", (0.07, 0.05, fh * 0.7), (xx, y - 0.025, z + 0.05 + fh * 0.35), m_relief))
                P.append(k.sphere(f"{name}_head{band}_{j}", 0.04, (xx, y - 0.03, z + 0.05 + fh * 0.8), m_relief, seg=8))
            else:                  # elephant / horse frieze: blocky beasts
                P.append(k.box(f"{name}_beast{band}_{j}", (0.16, 0.06, bh * 0.45), (xx, y - 0.03, z + bh * 0.45), m_relief))
                P.append(k.box(f"{name}_leg{band}_{j}", (0.12, 0.05, bh * 0.2), (xx, y - 0.025, z + bh * 0.13), m_relief))
        P.append(k.box(f"{name}_lip{band}", (w, 0.08, 0.03), (cx, y - 0.04, z + bh - 0.015), m))
        z += bh
        band += 1
    return k.join(P, name)


def chalukya_pillar(k, loc, h, w, m, m_relief=None, name="chalukya", face_y=-1):
    """Badami-style rock-cut pillar: square carved base block with a relief panel, octagonal shaft, bead band,
    square medallion block, squashed kalasha cushion, abacus, and a wide bracket capital with angled corbels.
    Base at loc; returns one joined mesh."""
    m_relief = m_relief or m
    x, y, z = loc
    P = []
    zc = z

    def blk(nm, sx, sy, hh, mm=m):
        nonlocal zc
        P.append(k.box(f"{name}_{nm}", (sx, sy, hh), (x, y, zc + hh / 2), mm))
        zc += hh
    blk("plinth", w * 1.15, w * 1.15, h * 0.05)
    z_panel = zc
    blk("base", w, w, h * 0.3)
    for sx, sy in ((0, face_y), (1, 0), (-1, 0)):      # inset relief panels on three faces: frame + figure
        fx, fy = x + sx * (w / 2 + 0.01), y + sy * (w / 2 + 0.01)
        along = (0.7 * w, 0.03) if sx == 0 else (0.03, 0.7 * w)
        for dz in (0.06, h * 0.3 - 0.06):
            P.append(k.box(f"{name}_pf{sx}{sy}{dz:.2f}", (along[0], along[1], 0.04), (fx, fy, z_panel + dz), m_relief))
        P.append(k.box(f"{name}_fig{sx}{sy}", (along[0] * 0.25 + 0.03, along[1] * 0.25 + 0.03, h * 0.16),
                       (fx, fy, z_panel + h * 0.13), m_relief))
        P.append(k.sphere(f"{name}_fh{sx}{sy}", w * 0.06, (fx, fy, z_panel + h * 0.235), m_relief, seg=10))
    P.append(k.cyl(f"{name}_oct", w * 0.46, h * 0.2, (x, y, zc), m, seg=8, smooth=False))
    zc += h * 0.2
    P.append(k.torus(f"{name}_beads", w * 0.47, w * 0.05, (x, y, zc), m_relief, seg=16, minor=6))
    blk("med", w * 0.9, w * 0.9, h * 0.12)
    for sx, sy in ((0, face_y), (1, 0), (-1, 0)):
        rot = (90, 0, 0) if sx == 0 else (0, 90, 0)
        P.append(k.cyl(f"{name}_medal{sx}{sy}", w * 0.3, 0.04, (x + sx * w * 0.45, y + sy * w * 0.45 - (0.02 if sx == 0 else 0), zc - h * 0.06),
                       m_relief, seg=20, rot=rot))
    P.append(k.sphere(f"{name}_kalasha", w * 0.62, (x, y, zc + h * 0.05), m, seg=24, scale=(1, 1, 0.45)))
    zc += h * 0.1
    blk("abacus", w * 1.1, w * 1.1, h * 0.05)
    # bracket: corbels angled out along +-X (along the colonnade beam) and a top block
    for sx in (-1, 1):
        P.append(k.box(f"{name}_corbel{sx}", (w * 0.9, w * 0.7, h * 0.07), (x + sx * w * 0.55, y, zc + h * 0.035), m,
                       rot=(0, -sx * 18, 0)))
    zc += h * 0.07
    blk("cap", w * 2.2, w * 0.8, h * 0.06)
    return k.join(P, name)


def mudi_crown(k, w, h, gold, crim, frond, name="mudi", n_fronds=44, seed=0):
    """Theyyam-style tall oval mudi headdress built in the XZ plane (faces -Y) around the origin, bottom edge at z=0:
    bead ellipses in gold and crimson, radiating pale palm-frond strips with gaps (never a solid disc), a fringe of
    frond tips past the rim, a centre boss and a short spire. Returns one joined mesh at the origin (set .location)."""
    rnd = random.Random(seed)
    P = []
    cz = h / 2
    def ell(rx, rz, n, r, m, tag):
        for i in range(n):
            a = 2 * math.pi * i / n
            P.append(k.sphere(f"{name}_{tag}{i}", r, (rx * math.cos(a), 0.0, cz + rz * math.sin(a)), m, seg=8))
    ell(w * 0.5, h * 0.5, 64, w * 0.022, gold, "rim")
    ell(w * 0.36, h * 0.36, 44, w * 0.026, crim, "mid")
    ell(w * 0.2, h * 0.2, 26, w * 0.022, gold, "in")
    for i in range(n_fronds):
        a = 2 * math.pi * (i + 0.5) / n_fronds
        p0 = Vector((w * 0.2 * math.cos(a), 0.01, cz + h * 0.2 * math.sin(a)))
        ext = rnd.uniform(1.06, 1.2)
        p1 = Vector((w * 0.5 * ext * math.cos(a), 0.01, cz + h * 0.5 * ext * math.sin(a)))
        if p1.z < h * 0.12:          # leave the bottom open where the head sits
            continue
        P.append(k.ribbon(f"{name}_frond{i}", [p0, (p0 + p1) / 2, p1], [w * 0.03, w * 0.026, w * 0.004], frond, up=(0, 1, 0)))
    P.append(k.sphere(f"{name}_boss", w * 0.09, (0, -0.02, cz), gold, seg=16, scale=(1, 0.5, 1)))
    P.append(k.cyl(f"{name}_spire", w * 0.05, h * 0.2, (0, 0, h * 1.02), gold, seg=10, r2=0.0))
    return k.join(P, name)


# ------------------------------------------------------------------ look redo 2 helpers (CON-0227..)
def wash_mat(name, top=(0.08, 0.08, 0.09), bottom=(0.86, 0.79, 0.64), strength=1.0, fade=(0.0, 0.7), streak=0.0,
             axis="Z"):
    """emission-only ink wash: Generated-coord gradient along axis from `bottom` (paper/mist) to `top` (ink), with
    optional noise streaks (dry wash). Light-independent: use for ink ridges, paper, washes."""
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    g = sep.outputs[axis]
    if streak > 0:
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 6.0
        n.inputs["Detail"].default_value = 8.0
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1.0, 1.0, 14.0) if axis != "Z" else (14.0, 1.0, 1.0)
        nt.links.new(tc.outputs["Generated"], mp.inputs[0])
        nt.links.new(mp.outputs[0], n.inputs["Vector"])
        add = nt.nodes.new("ShaderNodeMath"); add.operation = "MULTIPLY_ADD"
        nt.links.new(n.outputs["Fac"], add.inputs[0]); add.inputs[1].default_value = streak
        nt.links.new(g, add.inputs[2])
        sub = nt.nodes.new("ShaderNodeMath"); sub.operation = "SUBTRACT"
        nt.links.new(add.outputs[0], sub.inputs[0]); sub.inputs[1].default_value = streak * 0.5
        g = sub.outputs[0]
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = fade[0]
    mr.inputs["From Max"].default_value = fade[1]
    nt.links.new(g, mr.inputs["Value"])
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].color = (*bottom[:3], 1)
    r.color_ramp.elements[1].color = (*top[:3], 1)
    nt.links.new(mr.outputs["Result"], r.inputs["Fac"])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    nt.links.new(r.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def radial_paper_mat(name, center_uv=(0.7, 0.62), inner=(1.0, 0.82, 0.52), outer=(0.80, 0.73, 0.60), radius=0.55,
                     strength=1.0, grain=0.04):
    """emission backdrop: warm soft radial glow (no hard edge) over cream rice paper with faint fibre grain;
    centre in Generated XY of the plane (0..1)"""
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sub = nt.nodes.new("ShaderNodeVectorMath"); sub.operation = "SUBTRACT"
    sub.inputs[1].default_value = (center_uv[0], center_uv[1], 0.5)
    nt.links.new(tc.outputs["Generated"], sub.inputs[0])
    mul = nt.nodes.new("ShaderNodeVectorMath"); mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = (1.0, 0.56, 0.0)
    nt.links.new(sub.outputs[0], mul.inputs[0])
    ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"
    nt.links.new(mul.outputs[0], ln.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Max"].default_value = radius
    mr.interpolation_type = "SMOOTHSTEP"
    nt.links.new(ln.outputs["Value"], mr.inputs["Value"])
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].color = (*inner[:3], 1)
    r.color_ramp.elements[1].color = (*outer[:3], 1)
    nt.links.new(mr.outputs["Result"], r.inputs["Fac"])
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 90.0
    n.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Generated"], n.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"
    mx.inputs["Factor"].default_value = grain
    nt.links.new(r.outputs["Color"], mx.inputs["A"])
    nt.links.new(n.outputs["Fac"], mx.inputs["B"])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    nt.links.new(mx.outputs["Result"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def brush_stroke(k, ctrl, width, mats, y=None, bristles=14, seed=0, name="stroke", taper=(0.15, 0.35), dry=0.45,
                 n=40):
    """calligraphic dry-brush stroke in the XZ plane (faces -Y): a smooth curve through `ctrl` points, built from
    many bristle ribbons offset across the width; each bristle starts/ends at random so the tail breaks into
    dry-brush streaks. `mats` = list of materials (dark core first). Returns the list of ribbons."""
    rnd = random.Random(seed)
    P = [Vector(c) for c in ctrl]
    if y is not None:
        P = [Vector((p.x, y, p.z)) for p in P]

    def cr(t):
        s = t * (len(P) - 1)
        i = min(int(s), len(P) - 2)
        f = s - i
        p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        return 0.5 * ((2 * p1) + (-p0 + p2) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (-p0 + 3 * p1 - 3 * p2 + p3) * f ** 3)

    curve = [cr(i / n) for i in range(n + 1)]
    out = []
    for b in range(bristles):
        off = (b + 0.5) / bristles - 0.5           # -0.5..0.5 across the brush
        core = abs(off) < 0.32
        t0 = rnd.uniform(0, taper[0]) * (1.0 if core else 2.0)
        t1 = 1.0 - rnd.uniform(0, dry) * (abs(off) * 2 + 0.2)
        pts, ws = [], []
        for i in range(n + 1):
            t = i / n
            if t < t0 or t > t1:
                continue
            p = curve[i]
            tg = (curve[min(i + 1, n)] - curve[max(i - 1, 0)]).normalized()
            nrm = Vector((-tg.z, 0, tg.x))
            # pressure: swell in the first third, thin to the tail
            press = math.sin(min(1.0, t / taper[1]) * math.pi / 2) * (1.0 - 0.88 * max(0.0, (t - 0.45) / 0.55))
            pts.append(p + nrm * off * width * press)
            ws.append(max(0.004, width / bristles * rnd.uniform(0.7, 1.7) * (0.5 + 0.5 * press)))
        if len(pts) < 2:
            continue
        m = mats[0] if core or len(mats) == 1 else mats[rnd.randrange(len(mats))]
        rb = k.ribbon(f"{name}_b{b}", pts, ws, m, up=(0, -1, 0))
        rb.visible_shadow = False
        rb.location.y -= b * 0.002
        out.append(rb)
    return out


def snow_peak_mat(name, rock=(0.05, 0.08, 0.2), rock2=(0.12, 0.15, 0.3), snow=(0.92, 0.94, 1.0), line=0.55, soft=0.08,
                  noise_amt=0.18, scale=3.0, rough=0.85):
    """mountain material: cobalt rock below, snow above `line` (Generated Z, 0 base .. 1 top) with a ragged noisy
    snowline and a little bump; lit (Principled), so a low sun rakes it"""
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.2
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = 10.0
    nt.links.new(tc.outputs["Generated"], n.inputs["Vector"])
    add = nt.nodes.new("ShaderNodeMath"); add.operation = "MULTIPLY_ADD"
    nt.links.new(n.outputs["Fac"], add.inputs[0]); add.inputs[1].default_value = noise_amt
    nt.links.new(sep.outputs["Z"], add.inputs[2])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = line + noise_amt * 0.5 - soft
    mr.inputs["From Max"].default_value = line + noise_amt * 0.5 + soft
    nt.links.new(add.outputs[0], mr.inputs["Value"])
    rr = nt.nodes.new("ShaderNodeValToRGB")
    rr.color_ramp.elements[0].color = (*rock[:3], 1)
    rr.color_ramp.elements[1].color = (*rock2[:3], 1)
    nt.links.new(n.outputs["Fac"], rr.inputs["Fac"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    nt.links.new(mr.outputs["Result"], mx.inputs["Factor"])
    nt.links.new(rr.outputs["Color"], mx.inputs["A"])
    mx.inputs["B"].default_value = (*snow[:3], 1)
    nt.links.new(mx.outputs["Result"], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35
    nt.links.new(n.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def prayer_flags(k, p0, p1, n=16, sag=0.5, size=(0.26, 0.34), name="lungta", seed=0,
                 colors=((0.1, 0.25, 0.75), (0.9, 0.9, 0.85), (0.8, 0.1, 0.08), (0.1, 0.5, 0.2), (0.95, 0.75, 0.1))):
    """a sagging cord of five-colour prayer flags between two points; returns [cord, flags...]"""
    rnd = random.Random(seed)
    p0, p1 = Vector(p0), Vector(p1)
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append(p0.lerp(p1, t) - Vector((0, 0, sag * 4 * t * (1 - t))))
    cord_m = k.mat(name + "_cord", (0.25, 0.2, 0.15), rough=0.9)
    out = [k.ribbon(name + "_cord", pts, [0.025] * len(pts), cord_m, up=(0, -1, 0))]
    mats = [k.mat(f"{name}_c{j}", c, rough=0.8) for j, c in enumerate(colors)]
    d = (p1 - p0).normalized()
    for i in range(1, n):
        top = pts[i]
        w, h = size
        a = top - d * w * 0.5
        b = top + d * w * 0.5
        sw = Vector((rnd.uniform(-0.06, 0.06), rnd.uniform(-0.08, 0.08), 0))
        f = k.ribbon(f"{name}_f{i}", [(a + b) / 2, (a + b) / 2 - Vector((0, 0, h)) + sw], [w, w * 0.95],
                     mats[i % len(mats)], up=(d.y, -d.x, 0) if abs(d.z) < 0.9 else (0, -1, 0))
        out.append(f)
    return out


def height_mesh(k, name, fn, x0, x1, y0, y1, nx, ny, m=None):
    """smooth-shaded grid terrain z = fn(x, y) in world coordinates (no modifiers, no hidden scale)"""
    import bpy
    verts = []
    for j in range(ny + 1):
        y = y0 + (y1 - y0) * j / ny
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx
            verts.append((x, y, fn(x, y)))
    faces = []
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.shade_smooth()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    if m is not None:
        o.data.materials.append(m)
    return o


def slope_mat(name, flat=((0.05, 0.14, 0.03), (0.16, 0.26, 0.06)), steep=((0.07, 0.07, 0.075), (0.22, 0.21, 0.19)),
              lo=0.55, hi=0.8, scale=0.04, strata=0.0, rough=0.9, bump=0.5):
    """terrain material by slope: steep faces (normal z < lo) get streaked basalt, gentle ones (z > hi) mottled
    green; noise in world space (scale per metre); strata > 0 adds horizontal basalt banding on the cliffs"""
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.15
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], sep.inputs[0])
    sl = nt.nodes.new("ShaderNodeMapRange")
    sl.inputs["From Min"].default_value = lo; sl.inputs["From Max"].default_value = hi
    sl.interpolation_type = "SMOOTHSTEP"
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = scale; n1.inputs["Detail"].default_value = 12
    nt.links.new(geo.outputs["Position"], n1.inputs["Vector"])
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = scale * 12; n2.inputs["Detail"].default_value = 6
    nt.links.new(geo.outputs["Position"], n2.inputs["Vector"])
    # perturb the slope mask so the cliff/grass edge is ragged
    pert = nt.nodes.new("ShaderNodeMath"); pert.operation = "MULTIPLY_ADD"
    nt.links.new(n2.outputs["Fac"], pert.inputs[0]); pert.inputs[1].default_value = 0.25
    nt.links.new(sep.outputs["Z"], pert.inputs[2])
    nt.links.new(pert.outputs[0], sl.inputs["Value"])
    rg = nt.nodes.new("ShaderNodeValToRGB")
    rg.color_ramp.elements[0].color = (*flat[0][:3], 1); rg.color_ramp.elements[1].color = (*flat[1][:3], 1)
    nt.links.new(n2.outputs["Fac"], rg.inputs["Fac"])
    rs = nt.nodes.new("ShaderNodeValToRGB")
    rs.color_ramp.elements[0].color = (*steep[0][:3], 1); rs.color_ramp.elements[1].color = (*steep[1][:3], 1)
    if strata > 0:
        mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.15, 0.15, 6.0)
        nt.links.new(geo.outputs["Position"], mp.inputs[0])
        n3 = nt.nodes.new("ShaderNodeTexNoise"); n3.inputs["Scale"].default_value = scale * 6; n3.inputs["Detail"].default_value = 8
        nt.links.new(mp.outputs[0], n3.inputs["Vector"])
        mx0 = nt.nodes.new("ShaderNodeMix"); mx0.data_type = "FLOAT"; mx0.inputs["Factor"].default_value = strata
        nt.links.new(n1.outputs["Fac"], mx0.inputs["A"]); nt.links.new(n3.outputs["Fac"], mx0.inputs["B"])
        nt.links.new(mx0.outputs["Result"], rs.inputs["Fac"])
        hgt = mx0.outputs["Result"]
    else:
        nt.links.new(n1.outputs["Fac"], rs.inputs["Fac"])
        hgt = n1.outputs["Fac"]
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    nt.links.new(sl.outputs["Result"], mx.inputs["Factor"])
    nt.links.new(rs.outputs["Color"], mx.inputs["A"])
    nt.links.new(rg.outputs["Color"], mx.inputs["B"])
    nt.links.new(mx.outputs["Result"], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump
    add = nt.nodes.new("ShaderNodeMath"); add.operation = "ADD"
    nt.links.new(hgt, add.inputs[0]); nt.links.new(n2.outputs["Fac"], add.inputs[1])
    nt.links.new(add.outputs[0], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def blob_trees(k, pts, r=(2.0, 4.0), m=None, seed=0, name="trees", seg=8):
    """one mesh of squashed low-poly canopy blobs at the given ground points (cheap forest scatter for aerials)"""
    import bmesh
    from mathutils import Matrix
    rnd = random.Random(seed)
    bm = bmesh.new()
    for (x, y, z) in pts:
        rr = rnd.uniform(*r)
        mat = Matrix.Translation((x, y, z + rr * 0.8)) @ Matrix.Diagonal((rr, rr, rr * rnd.uniform(0.8, 1.2), 1))
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=mat)
    o = k.mesh_obj(name, bm, m)
    return o


def palm_tree(k, loc, h, bark_m, leaf_m, seed=0, name="palm", fronds=11, lean=(0.0, 0.0)):
    """coconut palm: slightly curved tapering trunk and drooping arched fronds (each a folded ribbon)"""
    rnd = random.Random(seed)
    x, y, z = loc
    pts, rs = [], []
    for i in range(9):
        t = i / 8
        pts.append(Vector((x + lean[0] * h * t * t, y + lean[1] * h * t * t, z + h * t)))
        rs.append(0.018 * h * (1.0 - 0.45 * t))
    P = []
    for i in range(8):
        a, b = pts[i], pts[i + 1]
        c = k.cyl(f"{name}_t{i}", rs[i], (b - a).length, (0, 0, 0), bark_m, seg=7, r2=rs[i + 1], smooth=True)
        c.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
        c.location = a
        P.append(c)
    top = pts[-1]
    L = h * 0.36
    for j in range(fronds):
        a = 2 * math.pi * j / fronds + rnd.uniform(-0.2, 0.2)
        up = rnd.uniform(-0.1, 0.5)
        d = Vector((math.cos(a), math.sin(a), 0))
        fp = []
        for s in range(6):
            t = s / 5
            fp.append(top + d * L * t + Vector((0, 0, L * (up * t - 0.9 * t * t))))
        P.append(k.ribbon(f"{name}_f{j}", fp, [0.05 * L, 0.24 * L, 0.26 * L, 0.2 * L, 0.12 * L, 0.01], leaf_m, up=(0, 0, 1)))
    return k.join(P, name)
