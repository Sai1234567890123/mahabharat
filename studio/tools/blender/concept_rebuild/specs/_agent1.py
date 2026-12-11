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
