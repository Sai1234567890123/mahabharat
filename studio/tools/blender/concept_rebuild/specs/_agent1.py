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


def sss_feather_mat(k, name, color=(0.35, 0.14, 0.1), sss_radius=(1.0, 0.42, 0.22), sss_weight=0.75, rough=0.38):
    """Principled BSDF with thin-sheet subsurface scattering for backlit feathers."""
    m = k.mat(name, color, rough=rough, metal=0.0, spec=0.45)
    b = m.node_tree.nodes["Principled BSDF"]
    for key, val in (("Subsurface Weight", sss_weight), ("Subsurface Scale", 0.08),
                     ("Subsurface Radius", sss_radius), ("Coat Weight", 0.15)):
        if key in b.inputs:
            b.inputs[key].default_value = val
    return m


def feather_wing(k, loc, span=4.5, side=1, m=None, rot=(0, 0, 0), flap=15.0, name="wing", primaries=14, secondaries=10):
    """Sculpted wing with overlapping primary & secondary feathers along a curved leading-edge bone."""
    import bmesh
    bm = bmesh.new()
    # primary + secondary feathers arranged from root (t=0) to wingtip (t=1)
    total = secondaries + primaries
    for i in range(total):
        t = i / max(1, total - 1)
        x = side * (0.25 + t * span)
        y_lead = -0.35 * math.sin(math.pi * t * 0.7)
        z_camber = math.sin(math.radians(flap)) * t * span * 0.35 + 0.12 * math.sin(math.pi * t)
        # feather length & sweep increase toward primaries then taper at tip (trail toward +Y tail)
        flen = (1.35 + 1.15 * math.sin(math.pi * min(1.0, t * 1.1))) * (span / 4.5)
        fwidth = (0.22 - 0.08 * t) * (span / 4.5)
        splay = side * (0.05 + 0.42 * max(0.0, (t - 0.45) / 0.55))
        dir_v = Vector((splay, 1.0 - 0.2 * t, -0.08 * (1 - t))).normalized()
        perp = Vector((dir_v.y, -dir_v.x, 0.0)).normalized()
        root = Vector((x, y_lead, z_camber))
        # 4-segment curved feather blade with slight overlap stagger
        z_off = (i % 3) * 0.012
        rows = []
        for j in range(5):
            u = j / 4.0
            w = fwidth * math.sin(math.pi * (0.15 + 0.8 * u)) * (1.0 - 0.35 * u)
            p = root + dir_v * (flen * u) + Vector((0, 0, z_off - 0.06 * u * u))
            rows.append((bm.verts.new(p - perp * w), bm.verts.new(p + perp * w)))
        for j in range(4):
            bm.faces.new((rows[j][0], rows[j][1], rows[j + 1][1], rows[j + 1][0]))
    o = k.mesh_obj(name, bm, m, smooth=True)
    o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    return o


def bird_silhouette(k, loc, span=0.9, m=None, rot=(0, 0, 0), flap=0.25, name="bird"):
    """Lightweight V-wing bird mesh for dense flocks and celestial trails."""
    import bmesh
    bm = bmesh.new()
    s = span * 0.5
    pts = [
        (0, -0.28 * s, 0.02 * s),
        (0, 0.32 * s, -0.02 * s),
        (-0.45 * s, 0.02 * s, flap * 0.28 * s),
        (-1.0 * s, 0.22 * s, flap * 0.12 * s),
        (0.45 * s, 0.02 * s, flap * 0.28 * s),
        (1.0 * s, 0.22 * s, flap * 0.12 * s),
        (-0.18 * s, 0.36 * s, -0.02 * s),
        (0.18 * s, 0.36 * s, -0.02 * s),
    ]
    vs = [bm.verts.new(p) for p in pts]
    bm.faces.new((vs[0], vs[2], vs[1]))
    bm.faces.new((vs[0], vs[1], vs[4]))
    bm.faces.new((vs[2], vs[3], vs[1]))
    bm.faces.new((vs[4], vs[1], vs[5]))
    bm.faces.new((vs[1], vs[6], vs[7]))
    o = k.mesh_obj(name, bm, m)
    o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    return o


def garuda_figure(k, loc, wing_m, body_m, gold_m=None, face=0.0, flap=16.0, bank=(12, -10, 0), name="garuda"):
    """Colossal mythic Garuda: eagle-crowned warrior torso, tail fan, and twin articulated SSS feather wings."""
    P = [
        k.sphere(name + "_chest", 0.55, (0, 0, 0), body_m, seg=18, scale=(1.1, 0.75, 1.35)),
        k.cyl(name + "_waist", 0.36, 0.9, (0, 0.2, -0.85), body_m, seg=14, r2=0.48, rot=(25, 0, 0)),
        k.sphere(name + "_head", 0.28, (0, -0.22, 0.85), body_m, seg=16, scale=(0.85, 1.1, 1.05)),
        k.cyl(name + "_beak", 0.11, 0.36, (0, -0.45, 0.82), gold_m or body_m, seg=8, r2=0.01, rot=(95, 0, 0)),
        k.cyl(name + "_crest", 0.14, 0.52, (0, -0.1, 1.05), gold_m or body_m, seg=8, r2=0.02, rot=(-25, 0, 0)),
    ]
    for sx in (-1, 1):
        P.append(k.cyl(name + f"_leg{sx}", 0.14, 1.15, (sx * 0.25, 0.45, -1.55), body_m, seg=10, r2=0.08, rot=(35, -6 * sx, 0)))
        P.append(feather_wing(k, (sx * 0.3, 0.0, 0.28), span=4.8, side=sx, m=wing_m, rot=(0, -flap * sx * 0.3, 0),
                              flap=flap, name=f"{name}_w{sx}"))
    # broad tail fan
    P.append(feather_wing(k, (0, 0.55, -0.95), span=1.5, side=1, m=wing_m, rot=(-20, 0, 72), flap=4, name=f"{name}_tl",
                          primaries=6, secondaries=4))
    P.append(feather_wing(k, (0, 0.55, -0.95), span=1.5, side=-1, m=wing_m, rot=(-20, 0, -72), flap=4, name=f"{name}_tr",
                          primaries=6, secondaries=4))
    g = k.join(P, name)
    g.location = loc
    g.rotation_euler = (math.radians(bank[0]), math.radians(bank[1]), math.radians(face + bank[2]))
    return g


def yantra_floor(k, center, r=3.2, glow_m=None, gold_m=None, name="yantra"):
    """Sacred circular floor yantra: concentric rings, 8 lotus petals, and interlocking Sri-yantra triangles."""
    P = []
    for i, (rr, th, m) in enumerate(((r, 0.045, glow_m), (r * 0.86, 0.03, gold_m or glow_m),
                                      (r * 0.62, 0.035, glow_m), (r * 0.28, 0.025, gold_m or glow_m))):
        P.append(k.torus(f"{name}_ring{i}", rr, th, (0, 0, 0.02), m, seg=72, minor=6))
    for i in range(8):
        a = 2 * math.pi * i / 8
        pts = [(math.cos(a - 0.22) * r * 0.63, math.sin(a - 0.22) * r * 0.63, 0.02),
               (math.cos(a) * r * 0.85, math.sin(a) * r * 0.85, 0.025),
               (math.cos(a + 0.22) * r * 0.63, math.sin(a + 0.22) * r * 0.63, 0.02)]
        P.append(k.ribbon(f"{name}_pet{i}", pts, [0.035, 0.055, 0.035], glow_m, up=(0, 0, 1)))
    for t in range(4):
        rot_a = math.pi * (0.5 if t % 2 == 0 else -0.5)
        rr = r * (0.58 - t * 0.09)
        pts = [(math.cos(rot_a + 2 * math.pi * j / 3) * rr, math.sin(rot_a + 2 * math.pi * j / 3) * rr, 0.025) for j in range(4)]
        P.append(k.ribbon(f"{name}_tri{t}", pts, [0.03] * 4, gold_m or glow_m, up=(0, 0, 1)))
    y = k.join(P, name)
    y.location = center
    y.visible_shadow = False
    return y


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


def starburst(k, center, r_outer=4.5, r_inner=0.7, n_spikes=26, m=None, seed=0, face_to=(0, -8, 2), name="starburst"):
    """Jagged anime impact-frame radial shockwave mesh."""
    import bmesh
    rnd = random.Random(seed)
    bm = bmesh.new()
    c = bm.verts.new((0, 0, 0))
    ring = []
    for i in range(n_spikes * 2):
        a = 2 * math.pi * i / (n_spikes * 2)
        rr = (r_outer * rnd.uniform(0.65, 1.25)) if i % 2 == 0 else (r_inner * rnd.uniform(0.75, 1.25))
        ring.append(bm.verts.new((math.cos(a) * rr, rnd.uniform(-0.15, 0.15), math.sin(a) * rr)))
    for i in range(len(ring)):
        bm.faces.new((c, ring[i], ring[(i + 1) % len(ring)]))
    o = k.mesh_obj(name, bm, m)
    o.location = center
    o.rotation_euler = (Vector(face_to) - Vector(center)).to_track_quat("-Y", "Z").to_euler()
    o.visible_shadow = False
    return o


def crack_web(k, center, r=5.0, rays=10, segs=8, m=None, seed=0, name="cracks"):
    """Dark spiderwebbing shadow fissures radiating across stone."""
    rnd = random.Random(seed)
    c = Vector(center)
    P = []
    for i in range(rays):
        a = 2 * math.pi * i / rays + rnd.uniform(-0.18, 0.18)
        pts, ws = [c], [0.14]
        cur = c.copy()
        for s in range(1, segs + 1):
            a += rnd.uniform(-0.28, 0.28)
            step = (r / segs) * rnd.uniform(0.85, 1.2)
            cur = cur + Vector((math.cos(a) * step, math.sin(a) * step, 0))
            pts.append(cur.copy())
            ws.append(max(0.012, 0.13 * (1.0 - s / (segs + 0.5))))
            if s in (2, 4, 6) and rnd.random() < 0.75:
                ba = a + rnd.choice((-1, 1)) * rnd.uniform(0.45, 0.85)
                bpts = [cur.copy(), cur + Vector((math.cos(ba) * r * 0.18, math.sin(ba) * r * 0.18, 0)),
                        cur + Vector((math.cos(ba + 0.2) * r * 0.34, math.sin(ba + 0.2) * r * 0.34, 0))]
                P.append(k.ribbon(f"{name}_b{i}_{s}", bpts, [0.06, 0.035, 0.008], m, up=(0, 0, 1)))
        P.append(k.ribbon(f"{name}_r{i}", pts, ws, m, up=(0, 0, 1)))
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


def pleated_dhoti_skirt(k, loc, silk_m, trim_m, scale=1.0, name="dhoti"):
    """Classical fluted pleated silk dhoti folds and ornamental front sash."""
    s = scale
    P = []
    # fluted vertical pleats around legs/hips
    for i in range(18):
        a = 2 * math.pi * i / 18
        r_top = 0.20 * s + 0.015 * s * (1 if i % 2 == 0 else -1)
        r_bot = 0.26 * s + 0.022 * s * (1 if i % 2 == 0 else -1)
        p0 = (math.cos(a) * r_top, math.sin(a) * r_top * 0.72, 0.96 * s)
        p1 = (math.cos(a) * r_bot, math.sin(a) * r_bot * 0.78, 0.22 * s)
        P.append(k.ribbon(f"{name}_pl{i}", [p0, p1], [0.065 * s, 0.095 * s], silk_m, up=(math.cos(a), math.sin(a), 0)))
    # central pleated front cascade + gold border trim
    P.append(k.ribbon(name + "_front", [(0, -0.22 * s, 0.95 * s), (-0.02 * s, -0.28 * s, 0.55 * s), (0.01 * s, -0.31 * s, 0.16 * s)],
                      [0.14 * s, 0.18 * s, 0.22 * s], silk_m, up=(0, -1, 0)))
    P.append(k.ribbon(name + "_trim", [(-0.08 * s, -0.23 * s, 0.94 * s), (-0.11 * s, -0.32 * s, 0.16 * s)],
                      [0.025 * s, 0.03 * s], trim_m, up=(0, -1, 0)))
    d = k.join(P, name)
    d.location = loc
    return d


def kneeling_mortal(k, loc, robe_m, skin_m, hair_m, face=0.0, scale=1.0, name="kunti"):
    """Classical kneeling mortal figure with folded pranam hands looking upward."""
    s = scale
    P = [
        k.cyl(name + "_knees", 0.24 * s, 0.32 * s, (0, 0.1 * s, 0.0), robe_m, seg=14, r2=0.18 * s, rot=(15, 0, 0)),
        k.cyl(name + "_torso", 0.17 * s, 0.48 * s, (0, 0, 0.30 * s), robe_m, seg=14, r2=0.14 * s, rot=(10, 0, 0)),
        k.sphere(name + "_head", 0.105 * s, (0, -0.05 * s, 0.88 * s), skin_m, seg=14, scale=(0.92, 0.95, 1.08)),
        k.sphere(name + "_bun", 0.08 * s, (0, 0.06 * s, 0.94 * s), hair_m, seg=12),
        k.ribbon(name + "_pallu", [(0.14 * s, -0.05 * s, 0.72 * s), (0.04 * s, -0.14 * s, 0.50 * s), (-0.12 * s, 0.08 * s, 0.22 * s)],
                 [0.14 * s, 0.18 * s, 0.22 * s], robe_m, up=(0, -1, 0)),
    ]
    for sx in (-1, 1):
        P.append(k.cyl(name + f"_uarm{sx}", 0.042 * s, 0.24 * s, (sx * 0.15 * s, -0.04 * s, 0.56 * s), skin_m, seg=8, rot=(-55, -22 * sx, 0)))
        P.append(k.cyl(name + f"_farm{sx}", 0.036 * s, 0.22 * s, (sx * 0.08 * s, -0.22 * s, 0.58 * s), skin_m, seg=8, rot=(35, 28 * sx, 0)))
    P.append(k.sphere(name + "_pranam", 0.055 * s, (0, -0.26 * s, 0.72 * s), skin_m, seg=10, scale=(0.6, 0.9, 1.35)))
    o = k.join(P, name)
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(face))
    return o


def temple_bell(k, loc, bronze_m, scale=1.0, name="bell"):
    """Colossal carved bronze temple bell with ornamental rings, clapper, and chain."""
    s = scale
    P = [
        k.cyl(name + "_chain", 0.08 * s, 2.2 * s, (0, 0, 2.8 * s), bronze_m, seg=10),
        k.cyl(name + "_crown", 0.45 * s, 0.65 * s, (0, 0, 2.2 * s), bronze_m, seg=20, r2=0.22 * s),
        k.cyl(name + "_upper", 0.95 * s, 1.25 * s, (0, 0, 1.0 * s), bronze_m, seg=28, r2=0.48 * s),
        k.cyl(name + "_skirt", 1.45 * s, 1.15 * s, (0, 0, -0.1 * s), bronze_m, seg=28, r2=0.96 * s),
        k.torus(name + "_lip", 1.44 * s, 0.11 * s, (0, 0, -0.1 * s), bronze_m, seg=40, minor=10),
        k.torus(name + "_band1", 0.96 * s, 0.07 * s, (0, 0, 1.0 * s), bronze_m, seg=36, minor=8),
        k.torus(name + "_band2", 1.22 * s, 0.06 * s, (0, 0, 0.45 * s), bronze_m, seg=36, minor=8),
        k.cyl(name + "_clap_rod", 0.06 * s, 1.5 * s, (0, 0, -0.7 * s), bronze_m, seg=10),
        k.sphere(name + "_clapper", 0.24 * s, (0, 0, -0.65 * s), bronze_m, seg=14),
    ]
    b = k.join(P, name)
    b.location = loc
    return b


def bronze_verdigris_mat(k, name="aged_bronze"):
    """PBR hammered bronze with teal-green verdigris oxidation in crevices."""
    import bpy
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
    ramp.color_ramp.elements[0].color = (0.11, 0.38, 0.32, 1.0)  # verdigris teal
    ramp.color_ramp.elements[1].position = 0.60
    ramp.color_ramp.elements[1].color = (0.56, 0.38, 0.17, 1.0)  # hammered bronze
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
        # Cross-chest harness straps + central carved medallion
        k.ribbon(name + "_strap1", [(-0.22 * s, -0.14 * s, 1.48 * s), (0.0, -0.18 * s, 1.24 * s), (0.20 * s, -0.13 * s, 1.02 * s)],
                 [0.065 * s, 0.075 * s, 0.065 * s], bronze_m, up=(0, -1, 0)),
        k.ribbon(name + "_strap2", [(0.22 * s, -0.14 * s, 1.48 * s), (0.0, -0.18 * s, 1.24 * s), (-0.20 * s, -0.13 * s, 1.02 * s)],
                 [0.065 * s, 0.075 * s, 0.065 * s], bronze_m, up=(0, -1, 0)),
        k.disc(name + "_med_disc", 0.11 * s, (0.0, -0.19 * s, 1.24 * s), bronze_m, rot=(85, 0, 0), seg=24),
        k.torus(name + "_med_rim", 0.11 * s, 0.022 * s, (0.0, -0.19 * s, 1.24 * s), bronze_m, rot=(85, 0, 0), seg=28, minor=8),
        # Asymmetric sculpted left pauldron (overlapping bronze plates + spike)
        k.sphere(name + "_pauldron", 0.18 * s, (0.28 * s, 0.0, 1.48 * s), bronze_m, seg=18, scale=(1.15, 0.95, 0.72)),
        k.torus(name + "_pauldron_lip", 0.16 * s, 0.024 * s, (0.29 * s, 0.0, 1.44 * s), bronze_m, rot=(10, 28, 0), seg=24, minor=6),
        k.cyl(name + "_pauldron_spike", 0.03 * s, 0.16 * s, (0.36 * s, 0.0, 1.56 * s), bronze_m, seg=8, r2=0.004 * s, rot=(0, -35, 0)),
        # Horned boar/serpent Rakshasa helm
        k.sphere(name + "_helm", 0.145 * s, (0.0, 0.0, 1.71 * s), bronze_m, seg=20, scale=(0.95, 1.05, 1.05)),
        k.torus(name + "_brow", 0.135 * s, 0.02 * s, (0.0, -0.02 * s, 1.67 * s), bronze_m, rot=(12, 0, 0), seg=24, minor=6),
        # Crimson waist sash
        k.torus(name + "_sash_belt", 0.21 * s, 0.048 * s, (0.0, 0.0, 0.98 * s), sash_m, seg=28, minor=8),
        k.ribbon(name + "_sash_drop", [(-0.08 * s, -0.20 * s, 0.96 * s), (-0.11 * s, -0.23 * s, 0.56 * s), (-0.13 * s, -0.25 * s, 0.34 * s)],
                 [0.11 * s, 0.13 * s, 0.14 * s], sash_m, up=(0, -1, 0)),
    ]
    for sx in (-1, 1):
        # Curved boar/serpent horns
        h_pts = [(sx * 0.11 * s, -0.01 * s, 1.74 * s), (sx * 0.24 * s, 0.03 * s, 1.84 * s), (sx * 0.28 * s, -0.05 * s, 1.97 * s)]
        P.append(k.ribbon(f"{name}_horn{sx}", h_pts, [0.055 * s, 0.035 * s, 0.008 * s], horn_m, up=(0, 1, 0)))
    o = k.join(P, name)
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(face))
    return o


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
    # 4 curled fingers gripping forward & 1 opposing thumb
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
        # Torso & emerald blouse + crimson zari saree drape
        k.cyl(name + "_waist", 0.16, 0.28, (0, 0, 0.92), blouse_m, seg=18, r2=0.19),
        k.sphere(name + "_chest", 0.21, (0, -0.02, 1.20), blouse_m, seg=20, scale=(1.08, 0.78, 0.95)),
        k.ribbon(name + "_saree_drape", [(-0.22, 0.04, 1.36), (-0.06, -0.18, 1.18), (0.14, -0.19, 1.02), (0.24, 0.02, 0.88)],
                 [0.16, 0.20, 0.22, 0.24], silk_m, up=(0, -1, 0)),
        k.ribbon(name + "_zari_border", [(-0.18, 0.03, 1.37), (-0.02, -0.19, 1.20), (0.18, -0.20, 1.04)],
                 [0.035, 0.04, 0.04], gold_m, up=(0, -1, 0)),
        # Neck, head, flowing dark hair
        k.cyl(name + "_neck", 0.058, 0.14, (0, 0, 1.34), skin_m, seg=14, r2=0.052),
        k.sphere(name + "_head", 0.115, (0, -0.01, 1.54), skin_m, seg=24, scale=(0.88, 0.96, 1.10)),
        k.sphere(name + "_hair", 0.135, (0.01, 0.04, 1.55), hair_m, seg=18, scale=(1.05, 1.05, 1.18)),
        k.ribbon(name + "_hair_flow", [(0.08, 0.06, 1.52), (0.20, 0.08, 1.28), (0.28, 0.10, 0.98)], [0.16, 0.20, 0.22], hair_m, up=(0, -1, 0)),
        # Sculpted gold crown + necklaces + pearl nath nose ring + jhumkas
        kiritamukuta_crown(k, (0.0, -0.01, 1.63), gold_m, k.mat(name + "_ruby", (0.85, 0.10, 0.12), 0.2), scale=0.95, name=name + "_crown"),
        k.torus(name + "_choker", 0.072, 0.014, (0, -0.01, 1.38), gold_m, rot=(18, 0, 0), seg=24, minor=6),
        k.torus(name + "_haram", 0.115, 0.016, (0, -0.04, 1.28), gold_m, rot=(32, 0, 0), seg=28, minor=6),
        k.torus(name + "_nath", 0.024, 0.004, (-0.028, -0.108, 1.515), pearl_m, rot=(0, 82, 12), seg=20, minor=6),
        # Raised left forearm & glass green bangles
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
        # Ivory tusks + curved horns
        P.append(k.cyl(name + f"_tusk{sx}", 0.11 * s, 0.75 * s, (sx * 0.46 * s, -0.82 * s, 0.38 * s), tusk_m, seg=10, r2=0.01 * s, rot=(-38, 12 * sx, 0)))
        P.append(k.ribbon(name + f"_horn{sx}", [(sx * 0.55 * s, 0.0, 1.1 * s), (sx * 1.1 * s, 0.2 * s, 1.45 * s), (sx * 1.3 * s, -0.1 * s, 1.9 * s)],
                          [0.18 * s, 0.11 * s, 0.02 * s], horn_m, up=(0, 1, 0)))
        # Lunging giant clawed hand reaching forward/up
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
