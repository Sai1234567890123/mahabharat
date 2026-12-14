"""Agent 2 helpers: extra poses, greyblock city, shatter spikes, fire ribbons, fractured ring, cliff wall."""
import math
import random

import bpy
from mathutils import Vector, Matrix

import kit as k


# ------------------------------------------------------------------------------------------------------------ poses
def _p_mace_slam(h):
    """heavy follow-through of a two-handed overhead mace slam: low wide stance, both fists driven down in front"""
    from moves import arm
    h.move("torso", (0, -0.12, -0.38))
    h.move("foot_ik.L", (0.28, -0.25, 0)); h.move("foot_ik.R", (-0.28, 0.25, 0))
    h.turn("chest", "X", 22, keep=True)
    arm(h, "L", (0.25, -0.6, -0.75), (-0.25, -0.75, -0.6), (-0.3, -0.6, -0.7))
    arm(h, "R", (0.25, -0.6, -0.75), (-0.25, -0.75, -0.6), (-0.3, -0.6, -0.7))
    h.fingers("L", 85); h.fingers("R", 85)
    h.turn("head", "X", -10)


def _p_mace_lift(h):
    """held peak anticipation at the apex of a heavy lift: both fists high over the head"""
    from moves import arm
    h.move("torso", (0, 0.05, -0.2))
    h.move("foot_ik.L", (0.25, -0.2, 0)); h.move("foot_ik.R", (-0.25, 0.2, 0))
    h.turn("chest", "X", -12, keep=True)
    arm(h, "L", (0.3, 0.1, 0.95), (-0.3, 0.3, 0.9), (-0.3, 0.4, 0.85))
    arm(h, "R", (0.3, 0.1, 0.95), (-0.3, 0.3, 0.9), (-0.3, 0.4, 0.85))
    h.fingers("L", 85); h.fingers("R", 85)
    h.turn("head", "X", -12)


def _p_crouch_roar(h):
    """predatory deep crouch over a fallen foe: knees wide, chest forward, arms flared low and out, chin up roaring"""
    from moves import arm
    h.move("torso", (0, -0.15, -0.55))
    h.move("foot_ik.L", (0.3, -0.1, 0)); h.move("foot_ik.R", (-0.3, 0.15, 0))
    h.turn("chest", "X", 30, keep=True)
    arm(h, "L", (0.8, -0.4, -0.45), (0.6, -0.6, -0.5), (0.5, -0.6, -0.6))
    arm(h, "R", (0.8, -0.3, -0.5), (0.5, -0.7, -0.5), (0.4, -0.7, -0.6))
    h.fingers("L", 40, spread=15); h.fingers("R", 40, spread=15)
    h.turn("head", "X", -28)
    try:
        h.keys({"jaw_open": 1.0, "mouth_wide": 0.6})
    except Exception:
        pass


def _p_slash_up(h):
    """diagonal ascending slash follow-through: blade hand flung high to his left, body twisted"""
    from moves import arm
    h.move("torso", (0, 0, -0.15))
    h.move("foot_ik.L", (0.3, -0.3, 0)); h.move("foot_ik.R", (-0.25, 0.3, 0))
    h.turn("chest", "Z", 25, keep=True)
    arm(h, "R", (-0.2, -0.6, 0.75), (-0.5, -0.4, 0.75), (-0.5, -0.3, 0.8))
    arm(h, "L", (0.7, 0.3, -0.5), (0.6, 0.2, -0.7), (0.5, 0.2, -0.8))
    h.fingers("R", 85); h.fingers("L", 10, spread=10)
    h.turn("head", "X", -8)


def _p_slide_drag(h):
    """sliding down a cliff face: one arm high dragging a blade into the rock, legs braced against the wall"""
    from moves import arm
    h.move("torso", (0, 0.1, -0.35))
    h.move("foot_ik.L", (0.3, -0.35, 0.25)); h.move("foot_ik.R", (-0.2, -0.2, 0.0))
    h.turn("chest", "X", -10, keep=True)
    arm(h, "R", (-0.3, 0.5, 0.8), (-0.3, 0.6, 0.75), (-0.2, 0.7, 0.7))
    arm(h, "L", (0.8, -0.3, -0.3), (0.8, -0.4, -0.2), (0.8, -0.4, -0.1))
    h.fingers("R", 85); h.fingers("L", 30, spread=15)


def _p_calm_stance(h):
    """rock-steady earth stance: feet wide, fists low at the hips, chin level"""
    from moves import arm
    h.move("torso", (0, 0, -0.12))
    h.move("foot_ik.L", (0.25, 0, 0)); h.move("foot_ik.R", (-0.25, 0, 0))
    arm(h, "L", (0.35, 0.0, -0.95), (0.1, -0.5, -0.8), (0.0, -0.6, -0.7))
    arm(h, "R", (0.35, 0.0, -0.95), (0.1, -0.5, -0.8), (0.0, -0.6, -0.7))
    h.fingers("L", 85); h.fingers("R", 85)


for _f in (_p_mace_slam, _p_mace_lift, _p_crouch_roar, _p_slash_up, _p_slide_drag, _p_calm_stance):
    k.POSES[_f.__name__[3:]] = _f


def hand_pos(h, side="R"):
    bpy.context.view_layer.update()
    pb = h.pb[f"hand_fk.{side}"]
    M = h.rig.matrix_world @ pb.matrix
    return M.translation.copy(), (M.to_3x3().col[1]).normalized()


def place_along(obj, p0, p1):
    """orient an object whose length runs along local +Y so it spans p0 -> p1 (origin at p0)"""
    p0, p1 = Vector(p0), Vector(p1)
    obj.location = p0
    obj.rotation_euler = (p1 - p0).to_track_quat("Y", "Z").to_euler()
    return obj


def mace(p0, p1, m=None, head_m=None, name="mace"):
    """a simple gada: shaft from p0 (grip) to p1 with a fluted ball head at p1"""
    p0, p1 = Vector(p0), Vector(p1)
    L = (p1 - p0).length
    sh = k.cyl(name + "_shaft", 0.035, L, (0, 0, 0), m, seg=10)
    hd = k.sphere(name + "_head", 0.22, (0, 0, L), head_m or m, seg=16, scale=(1, 1, 1.25))
    ribs = [k.torus(name + f"_rib{i}", 0.2, 0.025, (0, 0, L + (i - 1) * 0.1), head_m or m, seg=24, minor=6) for i in range(3)]
    sp = k.cyl(name + "_spike", 0.05, 0.18, (0, 0, L + 0.25), head_m or m, seg=8, r2=0.0)
    o = k.join([sh, hd, sp] + ribs, name)
    o.location = p0
    o.rotation_euler = (p1 - p0).to_track_quat("Z", "Y").to_euler()
    return o


# ------------------------------------------------------------------------------------------------------------ sets
def greyblock_city(center=(0, 40), extent=(60, 25), n=120, h=(8, 40), seed=1, grey=(0.42, 0.42, 0.43), name="city",
                   avoid=(), windows=True):
    """matte grey pre-vis city blocks (viewport playblast look) with faint window-band stripes"""
    m = k.mat_noise(name + "_m", grey, tuple(c * 0.8 for c in grey), scale=0.25, rough=0.9, bump=0.05)
    if windows:
        nt = m.node_tree
        b = nt.nodes["Principled BSDF"]
        tc = nt.nodes.new("ShaderNodeTexCoord")
        wave = nt.nodes.new("ShaderNodeTexWave"); wave.wave_type = "BANDS"; wave.bands_direction = "Z"
        wave.inputs["Scale"].default_value = 0.6; wave.wave_profile = "SAW"
        nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.55; mr.inputs["From Max"].default_value = 0.6
        nt.links.new(wave.outputs["Fac"], mr.inputs["Value"])
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
        mix.inputs["A"].default_value = (*grey, 1); mix.inputs["B"].default_value = (*[c * 0.55 for c in grey], 1)
        nt.links.new(mr.outputs["Result"], mix.inputs["Factor"])
        nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    return k.city_blocks(center, extent, n=n, h=h, m=m, seed=seed, avoid=avoid, name=name)


def spikes(center, n=24, r=(1.0, 6.0), length=(1.5, 4.5), thick=(0.15, 0.5), m=None, seed=0, name="spikes",
           tilt=(25, 60), skip=None):
    """jagged low-poly earth-shatter spikes bursting radially out of the ground around center"""
    rnd = random.Random(seed)
    c = Vector(center)
    P = []
    for i in range(n):
        a = 2 * math.pi * i / n + rnd.uniform(-0.2, 0.2)
        rr = rnd.uniform(*r)
        L = rnd.uniform(*length)
        if skip and skip[0] <= math.degrees(a) % 360 <= skip[1]:
            continue
        th = rnd.uniform(*thick)
        o = k.cyl(f"{name}{i}", th, L, (0, 0, 0), m, seg=rnd.choice((3, 4, 5)), r2=0.0, smooth=False)
        out = Vector((math.cos(a), math.sin(a), 0))
        tl = math.radians(rnd.uniform(*tilt))
        d = (out * math.sin(tl) + Vector((0, 0, math.cos(tl)))).normalized()
        o.location = c + out * rr + Vector((0, 0, -0.3))
        o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        o.rotation_euler.rotate_axis("Z", rnd.uniform(0, 6))
        P.append(o)
    return k.join(P, name)


def slabs(center, n=14, r=(0.5, 5.0), size=(0.6, 2.2), m=None, seed=0, name="slabs"):
    """broken ground plates tipped up around an impact point"""
    rnd = random.Random(seed)
    c = Vector(center)
    P = []
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi); rr = rnd.uniform(*r)
        s = rnd.uniform(*size)
        o = k.box(f"{name}{i}", (s, s * rnd.uniform(0.5, 1.0), 0.18), (0, 0, 0), m)
        o.location = c + Vector((math.cos(a) * rr, math.sin(a) * rr, 0.1))
        o.rotation_euler = (math.radians(rnd.uniform(-35, 35)), math.radians(rnd.uniform(-35, 35)), a)
        P.append(o)
    return k.join(P, name)


def radial_lines(center, n=16, r0=0.5, r1=8.0, width=0.08, m=None, z=0.02, seed=0, name="cracks"):
    """flat 2D-style shatter lines radiating on the ground"""
    rnd = random.Random(seed)
    c = Vector(center)
    P = []
    for i in range(n):
        a = 2 * math.pi * i / n + rnd.uniform(-0.15, 0.15)
        pts = []
        for j in range(5):
            t = j / 4
            rr = r0 + (r1 * rnd.uniform(0.6, 1.0) - r0) * t
            aa = a + rnd.uniform(-0.08, 0.08)
            pts.append(c + Vector((math.cos(aa) * rr, math.sin(aa) * rr, z)))
        P.append(k.ribbon(f"{name}{i}", pts, [width * 1.5, width, width * 0.7, width * 0.4, 0.0], m))
    o = k.join(P, name)
    o.visible_shadow = False
    return o


def airborne(kind, loc, rot_deg, scale=1.0, m=None):
    """a kit soldier flung into the air (tumbling)"""
    r = k.kit(kind, loc, 0, scale, m)
    r.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    return r


def flame_ribbon(points, width, layers=((1.0, 0.98, 0.85, 40, 0.35), (1.0, 0.75, 0.15, 18, 0.7), (1.0, 0.35, 0.05, 8, 1.0)),
                 name="flame", up=(0, 1, 0)):
    """3-tier fire arc: white core, yellow, orange outer (each layer: r,g,b, strength, width scale)"""
    out = []
    n = len(points)
    for i, (r, g, b, s, ws) in enumerate(layers):
        ws_ = [width * ws * math.sin(math.pi * (j + 0.5) / n) ** 0.6 + 0.002 for j in range(n)]
        pts = [Vector(p) + Vector(up) * (0.003 * i) for p in points]
        m = k.glow_falloff(f"{name}_m{i}", (r, g, b), s, 0.8 if i == 0 else 1.4)
        o = k.ribbon(f"{name}{i}", pts, ws_, m, up=up)
        o.visible_shadow = False
        out.append(o)
    return out


def arc_points(center, radius, a0, a1, n=28, plane="XZ", wobble=0.0, seed=0, spiral=0.0):
    rnd = random.Random(seed)
    c = Vector(center)
    P = []
    for i in range(n + 1):
        t = i / n
        a = math.radians(a0 + (a1 - a0) * t)
        rr = radius * (1 + spiral * t) + rnd.uniform(-wobble, wobble)
        if plane == "XZ":
            P.append(c + Vector((math.cos(a) * rr, 0, math.sin(a) * rr)))
        else:
            P.append(c + Vector((math.cos(a) * rr, math.sin(a) * rr, 0)))
    return P


def embers(center, spread, n=300, color=(1.0, 0.55, 0.12), strength=25, seed=0, name="embers", streak=0.0, dirn=(0.3, 0, 1)):
    """glowing ember specks, optionally stretched into streaks along dirn"""
    if not streak:
        return k.motes(center, spread, n=n, r=(0.01, 0.035), color=color, strength=strength, seed=seed, name=name)
    rnd = random.Random(seed)
    m = k.emission(name + "_m", color, strength)
    P = []
    d = Vector(dirn).normalized()
    for i in range(n):
        p = Vector(center) + Vector([rnd.uniform(-s, s) for s in spread])
        L = streak * rnd.uniform(0.4, 1.0)
        P.append(k.ribbon(f"{name}{i}", [p, p + d * L], [min(rnd.uniform(0.01, 0.03), L * 0.12), 0.0], m, up=(0, 1, 0)))
    o = k.join(P, name)
    o.visible_shadow = False
    return o


def fractured_ring(center, R=4.0, r=0.45, gaps=((70, 85), (200, 212), (300, 307)), m=None, face_to=None, seg=96,
                   carve_m=None, name="torana"):
    """monumental carved ring (circular torana) with broken gaps and a few displaced chunks"""
    c = Vector(center)
    P = []
    spans = []
    edges = sorted(gaps)
    start = edges[-1][1] - 360
    for g0, g1 in edges:
        spans.append((start, g0)); start = g1
    for si, (a0, a1) in enumerate(spans):
        steps = max(3, int((a1 - a0) / 360 * seg))
        bm_pts = []
        for i in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * i / steps)
            bm_pts.append(Vector((math.cos(a) * R, 0, math.sin(a) * R)))
        for i in range(steps):
            p, q = bm_pts[i], bm_pts[i + 1]
            mid = (p + q) / 2
            seglen = (q - p).length
            b = k.box(f"{name}_s{si}_{i}", (r * 1.4, r * 1.1, seglen * 1.04), (0, 0, 0), m)
            b.location = mid
            b.rotation_euler = (q - p).to_track_quat("Z", "Y").to_euler()
            P.append(b)
            if i % 3 == 0:   # carved boss on the outer rim
                bo = k.sphere(f"{name}_b{si}_{i}", r * 0.35, mid * (1 + r * 0.9 / R), carve_m or m, seg=8)
                P.append(bo)
    rnd = random.Random(3)
    for g0, g1 in gaps:   # fallen chunks near each gap
        a = math.radians((g0 + g1) / 2)
        ch = k.box(name + f"_chunk{g0}", (r * 1.2, r, r * 1.6), (math.cos(a) * R * 1.12, rnd.uniform(-0.6, 0.6), math.sin(a) * R * 1.12 - 0.6), m,
                   rot=(rnd.uniform(-40, 40), rnd.uniform(-40, 40), rnd.uniform(0, 90)))
        P.append(ch)
    o = k.join(P, name)
    o.location = c
    if face_to is not None:
        d = Vector(face_to) - c
        d.z = 0
        o.rotation_euler = (0, 0, math.atan2(d.x, -d.y) if d.length > 0 else 0)
    return o


def cliff_wall(loc, size=(30, 6, 60), m=None, seed=0, name="cliff", strength=2.5, noise=3.0):
    """sheer craggy rock face: subdivided box with cloud displacement"""
    o = k.box(name, size, loc, m)
    sub = o.modifiers.new("sub0", "SUBSURF"); sub.subdivision_type = "SIMPLE"; sub.levels = sub.render_levels = 5
    tex = bpy.data.textures.new(name + "_disp", "CLOUDS"); tex.noise_scale = noise; tex.noise_depth = 4
    d = o.modifiers.new("disp", "DISPLACE"); d.texture = tex; d.strength = strength
    return o


def speed_lines(center, n=40, spread=(6, 6), length=(3, 8), dirn=(0, 0, 1), color=(1, 1, 1), strength=4, seed=0, name="speed"):
    rnd = random.Random(seed)
    m = k.glow_falloff(name + "_m", color, strength, 1.5)
    d = Vector(dirn).normalized()
    P = []
    for i in range(n):
        p = Vector(center) + Vector((rnd.uniform(-spread[0], spread[0]), rnd.uniform(-spread[1], spread[1]), rnd.uniform(-spread[0], spread[0])))
        L = rnd.uniform(*length)
        P.append(k.ribbon(f"{name}{i}", [p, p + d * L], [rnd.uniform(0.01, 0.04), 0.0], m, up=(0, 1, 0)))
    o = k.join(P, name)
    o.visible_shadow = False
    return o


def bezier(p0, p1, p2, n=28, through=True):
    """quadratic curve p0 -> p2; through=True makes it pass through p1 at t=0.5"""
    p0, p1, p2 = Vector(p0), Vector(p1), Vector(p2)
    c = 2 * p1 - (p0 + p2) / 2 if through else p1
    return [(1 - t) ** 2 * p0 + 2 * (1 - t) * t * c + t * t * p2 for t in [i / n for i in range(n + 1)]]


def jitter(pts, amp, seed=0, axis=(0, 0, 1), offset=0.0):
    rnd = random.Random(seed)
    ax = Vector(axis)
    return [Vector(p) + ax * (offset + rnd.uniform(-amp, amp)) for p in pts]


def hold_sword(h, side="R", length=1.1, m=None, dirn=None, name="sword"):
    """a sword in the hero's hand, blade continuing the forearm line (or along dirn)"""
    bpy.context.view_layer.update()
    pf = h.rig.matrix_world @ h.pb[f"forearm_fk.{side}"].matrix
    ph = h.rig.matrix_world @ h.pb[f"hand_fk.{side}"].matrix
    d = Vector(dirn).normalized() if dirn else (ph.translation - pf.translation).normalized()
    grip = ph.translation + d * 0.08
    s = k.sword((0, 0, 0), length, m, name=name)
    s.location = grip
    s.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return s, grip, grip + d * (length + 0.12)


def solid_clouds(center, spread, n=14, r=(4, 9), c1=(0.25, 0.27, 0.32), c2=(0.4, 0.42, 0.47), seed=0, name="clouds",
                 emit=0.6):
    """cheap opaque storm-cloud masses (displaced flattened spheres, self-lit a little so they never go black)"""
    rnd = random.Random(seed)
    m = k.mat_noise(name + "_m", c1, c2, scale=0.08, rough=1.0, bump=0.2)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (*c1, 1)
    b.inputs["Emission Strength"].default_value = emit
    P = []
    for i in range(n):
        rr = rnd.uniform(*r)
        c = Vector(center) + Vector([rnd.uniform(-s, s) for s in spread])
        P.append(k.sphere(f"{name}{i}", 1.0, c, m, seg=16, scale=(rr * 1.6, rr * 0.6, rr * 0.55)))
    o = k.join(P, name)
    tex = bpy.data.textures.new(name + "_disp", "CLOUDS"); tex.noise_scale = r[1] * 0.35
    d = o.modifiers.new("disp", "DISPLACE"); d.texture = tex; d.strength = r[1] * 0.3
    sub = o.modifiers.new("sub", "SUBSURF"); sub.levels = sub.render_levels = 1
    o.modifiers.move(1, 0)
    o.visible_shadow = False
    return o


def ash_grade(nt, sat=0.15, lo=0.45, hi=0.75, cool=(0.82, 0.88, 1.0)):
    """AST-0024-style selective grade appended to k.post()'s tree: drain everything that is not bright fire to cool
    slate grey, keep the molten highlights at full colour (mask = warmth R-B ramped lo..hi)"""
    out = next(n for n in nt.nodes if n.bl_idname == "NodeGroupOutput")
    src = out.inputs[0].links[0].from_socket
    hs = nt.nodes.new("CompositorNodeHueSat")
    nt.links.new(src, hs.inputs["Image"])
    hs.inputs["Saturation"].default_value = sat
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = "RGBA"; tint.blend_type = "MULTIPLY"
    tint.inputs["Factor"].default_value = 1.0
    nt.links.new(hs.outputs["Image"], tint.inputs["A"])
    tint.inputs["B"].default_value = (*cool, 1)
    try:                                     # mask = warmth (R - B): fire keeps colour, grey/blue sky drains
        sep = nt.nodes.new("CompositorNodeSeparateColor")
    except RuntimeError:
        sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(src, sep.inputs[0])
    sub = nt.nodes.new("ShaderNodeMath"); sub.operation = "SUBTRACT"
    nt.links.new(sep.outputs[0], sub.inputs[0]); nt.links.new(sep.outputs[2], sub.inputs[1])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = lo; mr.inputs["From Max"].default_value = hi
    nt.links.new(sub.outputs[0], mr.inputs["Value"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    nt.links.new(mr.outputs["Result"], mix.inputs["Factor"])
    nt.links.new(tint.outputs["Result"], mix.inputs["A"])
    nt.links.new(src, mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], out.inputs[0])
    return nt


# ------------------------------------------------------------------------------------------------------- wave 2 sets
def patch_fields(center=(0, 0), extent=(600, 600), cell=(28, 60), colors=None, seed=0, avoid_r=0.0, name="fields", z=0.05):
    """patchwork farmland: jittered rectangular paddies in several greens/ochres, with thin dark hedge strips"""
    rnd = random.Random(seed)
    colors = colors or [(0.18, 0.42, 0.12), (0.3, 0.55, 0.16), (0.42, 0.6, 0.2), (0.55, 0.58, 0.25), (0.14, 0.33, 0.1),
                        (0.62, 0.55, 0.3)]
    mats = [k.mat_noise(f"{name}_m{i}", c, tuple(min(1, x * 1.18) for x in c), scale=0.08, rough=0.95, bump=0.05)
            for i, c in enumerate(colors)]
    groups = {i: [] for i in range(len(mats))}
    cx, cy = center
    x = cx - extent[0]
    while x < cx + extent[0]:
        w = rnd.uniform(*cell)
        y = cy - extent[1]
        while y < cy + extent[1]:
            d = rnd.uniform(*cell)
            mx, my = x + w / 2, y + d / 2
            if (mx - cx) ** 2 + (my - cy) ** 2 > avoid_r ** 2:
                gi = rnd.randrange(len(mats))
                groups[gi].append(k.box(f"{name}{len(groups[gi])}_{gi}", (w * 0.94, d * 0.94, 0.1), (mx, my, z),
                                        rot=(0, 0, rnd.uniform(-3, 3))))
            y += d
        x += w
    out = []
    for gi, objs in groups.items():
        if objs:
            o = k.join(objs, f"{name}_g{gi}")
            k.set_mat(o, mats[gi])
            out.append(o)
    return out


def ring_wall(center, R=70.0, h=9.0, thick=3.0, m=None, seg=64, towers=16, name="walls"):
    """circular fortified city wall with round bastions"""
    c = Vector((center[0], center[1], 0))
    P = []
    for i in range(seg):
        a0, a1 = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg
        p = c + Vector((math.cos(a0) * R, math.sin(a0) * R, 0)); q = c + Vector((math.cos(a1) * R, math.sin(a1) * R, 0))
        b = k.box(f"{name}{i}", (thick, (q - p).length * 1.03, h), ((p + q) / 2).to_tuple(), m)
        b.location.z = h / 2
        b.rotation_euler.z = math.atan2(q.y - p.y, q.x - p.x) - math.pi / 2
        P.append(b)
    for i in range(towers):
        a = 2 * math.pi * i / towers
        P.append(k.cyl(f"{name}_t{i}", thick * 1.2, h * 1.35, (c.x + math.cos(a) * R, c.y + math.sin(a) * R, h * 0.675), m, seg=12))
    return k.join(P, name)


def haze_card(name, loc, size, color=(0.92, 0.95, 1.0), alpha=0.25, rot=(0, 0, 0), strength=1.0):
    m = k.emission(name + "_m", color, strength, alpha=alpha)
    o = k.plane(name, size[0], size[1], loc, m, rot=rot)
    o.visible_shadow = False
    return o


# ------------------------------------------------------------------------------------------------- wave 4 helpers
def cloud_bank(center, spread, n=14, r=(3, 8), m=None, seed=0, name="clouds", squash=0.6, disp=1.2):
    """solid painted cloud masses: displaced lumpy spheres (cheap stand-in for volume clouds)"""
    rnd = random.Random(seed)
    P = []
    for i in range(n):
        p = Vector(center) + Vector([rnd.uniform(-s, s) for s in spread])
        rr = rnd.uniform(*r)
        s = k.sphere(f"{name}{i}", rr, p, m, seg=20, scale=(1.0, 0.8, squash))
        P.append(s)
    o = k.join(P, name)
    k.displace(o, strength=disp, size=max(0.5, r[0] * 0.4), seed=seed)
    return o


def bolt(p0, p1, n=14, amp=0.6, width=0.12, color=(0.7, 0.9, 1.0), strength=30, seed=0, name="bolt", branches=3, up=(0, 1, 0)):
    """jagged lightning bolt (emissive ribbon) with a few forks"""
    rnd = random.Random(seed)
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    side = d.cross(Vector(up)).normalized() if d.cross(Vector(up)).length > 1e-6 else Vector((1, 0, 0))
    pts = [p0 + d * (i / n) + side * (rnd.uniform(-amp, amp) if 0 < i < n else 0) for i in range(n + 1)]
    m = k.emission(name + "_m", color, strength)
    P = [k.ribbon(name, pts, [width * (1 - 0.7 * i / n) + 0.005 for i in range(n + 1)], m, up=up)]
    for b in range(branches):
        j = rnd.randint(2, n - 3)
        q0 = pts[j]
        L = d.length * rnd.uniform(0.15, 0.35)
        dd = (d.normalized() + side * rnd.uniform(-1.2, 1.2)).normalized()
        q = [q0 + dd * (L * t / 5) + side * (rnd.uniform(-amp, amp) * 0.5 if t else 0) for t in range(6)]
        P.append(k.ribbon(f"{name}_f{b}", q, [width * 0.5 * (1 - t / 6) + 0.003 for t in range(6)], m, up=up))
    o = k.join(P, name)
    o.visible_shadow = False
    return o


# ------------------------------------------------------------------------------------------------- wave 7 poses
def _p_palm_thrust(h):
    """astra release: right arm driven straight out to his side-front, palm open, left fist drawn back at the hip"""
    from moves import arm
    h.move("torso", (0, 0, -0.18))
    h.move("foot_ik.L", (0.3, 0.25, 0)); h.move("foot_ik.R", (-0.3, -0.25, 0))
    h.turn("chest", "Z", -20, keep=True)
    arm(h, "R", (0.75, -0.6, 0.15), (0.75, -0.6, 0.15), (0.8, -0.5, 0.35))
    arm(h, "L", (0.4, 0.4, -0.75), (0.1, -0.7, -0.3), (0.0, -0.8, -0.2))
    h.fingers("R", 5, spread=25); h.fingers("L", 85)
    h.turn("head", "Z", -25)


def _p_kneel_bow_aloft(h):
    """one knee down, torso upright, left arm raising a tall bow high, right hand low at the thigh"""
    from moves import arm
    k.POSES["kneel"](h)
    arm(h, "L", (0.35, -0.55, 0.75), (0.15, -0.75, 0.65), (0.05, -1.0, 0.1))
    arm(h, "R", (0.3, -0.1, -0.95), (0.2, -0.6, -0.75), (0.1, -0.7, -0.6))
    h.fingers("L", 85); h.fingers("R", 30)
    h.turn("head", "X", -15)


def _p_uppercut(h):
    """launch of a rising uppercut: right fist driven straight up overhead, left fist pulled to the ribs, knees bent"""
    from moves import arm
    h.move("torso", (0, -0.1, -0.3))
    h.move("foot_ik.L", (0.3, -0.3, 0)); h.move("foot_ik.R", (-0.3, 0.3, 0))
    h.turn("chest", "X", -15, keep=True)
    arm(h, "R", (0.2, -0.3, 0.95), (0.05, -0.2, 1.0), (0.0, -0.2, 1.0))
    arm(h, "L", (0.4, 0.3, -0.8), (0.2, -0.9, 0.3), (0.1, -0.9, 0.3))
    h.fingers("R", 90); h.fingers("L", 90)
    h.turn("head", "X", -25)


for _f in (_p_palm_thrust, _p_kneel_bow_aloft, _p_uppercut):
    k.POSES[_f.__name__[3:]] = _f


def ink_splats(center, spread, n=30, r=(0.05, 0.6), m=None, seed=0, name="ink", face_to=(0, -1, 0)):
    """flat 2D ink-blot splatter: clusters of thin discs facing face_to (from center)"""
    rnd = random.Random(seed)
    c = Vector(center)
    P = []
    for i in range(n):
        p = c + Vector([rnd.uniform(-s, s) for s in spread])
        rr = rnd.uniform(*r)
        for j in range(rnd.randint(1, 5)):
            q = p + Vector((rnd.uniform(-1.6, 1.6) * rr, 0, rnd.uniform(-1.6, 1.6) * rr))
            d = k.disc(f"{name}{i}_{j}", rr * (1.0 if j == 0 else rnd.uniform(0.12, 0.4)), (0, 0, 0), m, seg=20)
            d.location = q
            d.rotation_euler = (Vector(face_to) - c).to_track_quat("Z", "Y").to_euler()
            P.append(d)
    o = k.join(P, name)
    o.visible_shadow = False
    return o


def reskin_hero(h, m):
    """put one material on every mesh the hero rig deforms (skinned meshes are not always its children)"""
    objs = [o for o in h.rig.children_recursive if o.type == "MESH"]
    objs += [o for o in bpy.data.objects if o.type == "MESH" and any(md.type == "ARMATURE" and md.object == h.rig for md in o.modifiers)]
    for o in set(objs):
        if o.name.startswith("WGT"):
            continue
        o.data.materials.clear(); o.data.materials.append(m)
        for p in o.data.polygons:
            p.material_index = 0


# ------------------------------------------------------------------------------------------------- wave 8 poses
def _p_arms_wide(h):
    """defiant open stance: both arms flung wide and a little raised, palms open to the front, chin up"""
    from moves import arm
    h.move("foot_ik.L", (0.12, 0, 0)); h.move("foot_ik.R", (-0.12, 0, 0))
    arm(h, "L", (1.0, -0.15, 0.2), (1.0, -0.25, 0.3), (1.0, -0.3, 0.35))
    arm(h, "R", (1.0, -0.15, 0.2), (1.0, -0.25, 0.3), (1.0, -0.3, 0.35))
    h.fingers("L", 5, spread=25); h.fingers("R", 5, spread=25)
    h.turn("head", "X", 8)


k.POSES["arms_wide"] = _p_arms_wide


# ------------------------------------------------------------------------------------------------- wave 9 poses
def _p_dash(h):
    """full sprint mid-stride: torso pitched forward, front knee high, arms pumping"""
    from moves import arm
    h.move("torso", (0, -0.12, -0.1))
    h.move("foot_ik.L", (0.05, -0.45, 0.35)); h.move("foot_ik.R", (-0.05, 0.55, 0.2))
    h.turn("chest", "X", 18, keep=True)
    arm(h, "L", (0.2, 0.5, -0.8), (0.1, -0.6, 0.2), (0.0, -0.7, 0.3))
    arm(h, "R", (0.2, -0.7, -0.5), (0.1, -0.4, 0.8), (0.0, -0.3, 0.9))
    h.fingers("L", 70); h.fingers("R", 70)
    h.turn("head", "X", -12)


def _p_seated(h):
    """enthroned: hips dropped to seat height, knees forward, forearms on the armrests, chin level"""
    from moves import arm
    h.move("torso", (0, 0.25, -0.48))
    h.move("foot_ik.L", (0.12, -0.25, 0)); h.move("foot_ik.R", (-0.12, -0.25, 0))
    arm(h, "L", (0.35, -0.1, -0.9), (0.2, -0.95, 0.0), (0.1, -1.0, 0.0))
    arm(h, "R", (0.35, -0.1, -0.9), (0.2, -0.95, 0.0), (0.1, -1.0, 0.0))
    h.fingers("L", 60); h.fingers("R", 60)


def _p_lunge_strike(h):
    """lunging two-handed overhead strike, sword brought down across the body"""
    from moves import arm
    h.move("torso", (0, -0.2, -0.3))
    h.move("foot_ik.L", (0.25, -0.55, 0)); h.move("foot_ik.R", (-0.25, 0.5, 0))
    h.turn("chest", "X", 15, keep=True)
    arm(h, "R", (-0.1, -0.7, 0.7), (-0.3, -0.8, 0.5), (-0.3, -0.85, 0.4))
    arm(h, "L", (-0.1, -0.7, 0.6), (-0.4, -0.8, 0.45), (-0.4, -0.8, 0.4))
    h.fingers("R", 85); h.fingers("L", 85)
    h.turn("head", "X", 5)


for _f in (_p_dash, _p_seated, _p_lunge_strike):
    k.POSES[_f.__name__[3:]] = _f


# ------------------------------------------------------------------------------------------------- wave 10 helpers
def fluted_pillar(loc, h=6.0, r=0.42, m=None, name="fpillar", sections=((0.0, 1.5, 8), (0.18, 1.0, 16), (0.45, 0.9, 32),
                  (0.7, 1.15, 64), (0.86, 1.35, 16)), amp=0.12, ring=192, steps=60):
    """lathe-turned star/gear-fluted column (Hoysala style): profile radius x flute count change up the shaft.
    sections = (z fraction, radius factor, flutes); the profile is interpolated and bulged into turned rings."""
    import bmesh
    bm = bmesh.new()
    rows = []
    for s in range(steps + 1):
        f = s / steps
        i = max(j for j, sec in enumerate(sections) if sec[0] <= f)
        z0, k0, n0 = sections[i]
        z1, k1 = (sections[i + 1][0], sections[i + 1][1]) if i + 1 < len(sections) else (1.0, k0)
        u = (f - z0) / max(1e-6, z1 - z0)
        rad = r * (k0 + (k1 - k0) * u) * (1 + 0.08 * math.sin(u * math.pi * 3) ** 2)   # turned bulges
        row = []
        for t in range(ring):
            a = 2 * math.pi * t / ring
            tri = abs(((a * n0 / (2 * math.pi)) % 1.0) - 0.5) * 2      # 0..1 triangle wave: sharp star points
            rr = rad * (1 - amp + amp * tri)
            row.append(bm.verts.new((math.cos(a) * rr, math.sin(a) * rr, f * h)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for t in range(ring):
            bm.faces.new((a[t], a[(t + 1) % ring], b[(t + 1) % ring], b[t]))
    bm.faces.new(rows[-1]); bm.faces.new(list(reversed(rows[0])))
    o = k.mesh_obj(name, bm, m)
    base = k.box(name + "_base", (r * 3.2, r * 3.2, 0.5), (0, 0, -0.25), m)
    cap = k.box(name + "_cap", (r * 3.6, r * 3.6, 0.35), (0, 0, h + 0.17), m)
    o = k.join([o, base, cap], name)
    o.location = loc
    return o


def wing_swarm(center, spread, n=40, span=(1.0, 3.0), m=None, seed=0, name="swarm", face_to=(0, -1, 0)):
    """flat bat/wyvern silhouettes (body + two jagged wings) scattered in a volume, roughly facing the camera"""
    import bmesh
    rnd = random.Random(seed)
    P = []
    for i in range(n):
        s = rnd.uniform(*span)
        up = rnd.uniform(0.1, 0.6)
        bm = bmesh.new()
        pts = [(0, 0, 0.12), (0.35, 0, 0.2 + up * 0.3), (0.7, 0, 0.35 + up), (1.0, 0, 0.15 + up * 0.6), (0.78, 0, 0.02),
               (0.6, 0, 0.12), (0.42, 0, -0.04), (0.2, 0, 0.0), (0, 0, -0.15)]
        V = [bm.verts.new((x * s, 0, z * s)) for x, _, z in pts] + [bm.verts.new((-x * s, 0, z * s)) for x, _, z in pts[1:-1]]
        bm.faces.new(V[:9]); bm.faces.new([V[0]] + V[9:] + [V[8]])
        o = k.mesh_obj(f"{name}{i}", bm, m)
        o.location = Vector(center) + Vector([rnd.uniform(-q, q) for q in spread])
        d = (Vector(face_to) - o.location).normalized()
        o.rotation_euler = (-d).to_track_quat("Y", "Z").to_euler()
        o.rotation_euler.rotate_axis("Y", math.radians(rnd.uniform(-35, 35)))
        P.append(o)
    o = k.join(P, name)
    o.visible_shadow = False
    return o


# ------------------------------------------------------------------------------------------------- wave 11 helpers
def split_mat(name, clay=(0.78, 0.78, 0.8), lit=(0.03, 0.025, 0.025), rim=(1.0, 0.42, 0.08), rim_strength=6.0,
              slope=1.0, offset=0.0, rim_power=1.0):
    """before/after diagonal wipe in one material: screen-space (window) split between a matte clay pass
    (bottom-right) and a dark sooty final look with a fiery fresnel rim (top-left). lit side where y > slope*x + offset."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Window"], sep.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY_ADD"
    mul.inputs[1].default_value = slope; mul.inputs[2].default_value = offset
    nt.links.new(sep.outputs["X"], mul.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"
    nt.links.new(sep.outputs["Y"], gt.inputs[0]); nt.links.new(mul.outputs[0], gt.inputs[1])
    c = nt.nodes.new("ShaderNodeBsdfPrincipled")
    c.inputs["Base Color"].default_value = (*clay, 1); c.inputs["Roughness"].default_value = 0.85
    l = nt.nodes.new("ShaderNodeBsdfPrincipled")
    l.inputs["Base Color"].default_value = (*lit, 1); l.inputs["Roughness"].default_value = 0.6
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    l.inputs["Emission Color"].default_value = (*rim, 1)
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = rim_power
    sm = nt.nodes.new("ShaderNodeMath"); sm.operation = "MULTIPLY"; sm.inputs[1].default_value = rim_strength
    nt.links.new(lw.outputs["Facing"], pw.inputs[0]); nt.links.new(pw.outputs[0], sm.inputs[0])
    nt.links.new(sm.outputs[0], l.inputs["Emission Strength"])
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(gt.outputs[0], mix.inputs["Fac"])
    nt.links.new(c.outputs[0], mix.inputs[1]); nt.links.new(l.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m


def split_emission(name, a=(0.55, 0.62, 0.72), b=(0.06, 0.02, 0.015), sa=1.0, sb=1.0, slope=1.0, offset=0.0):
    """emission-only backdrop with the same window-space diagonal split (a = clay side, b = lit side)"""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Window"], sep.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY_ADD"
    mul.inputs[1].default_value = slope; mul.inputs[2].default_value = offset
    nt.links.new(sep.outputs["X"], mul.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"
    nt.links.new(sep.outputs["Y"], gt.inputs[0]); nt.links.new(mul.outputs[0], gt.inputs[1])
    ea = nt.nodes.new("ShaderNodeEmission"); ea.inputs[0].default_value = (*a, 1); ea.inputs[1].default_value = sa
    eb = nt.nodes.new("ShaderNodeEmission"); eb.inputs[0].default_value = (*b, 1); eb.inputs[1].default_value = sb
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(gt.outputs[0], mix.inputs["Fac"])
    nt.links.new(ea.outputs[0], mix.inputs[1]); nt.links.new(eb.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m


# ------------------------------------------------------------------------------------------------- wave 12 helpers
def bake_hero(h):
    """freeze a posed hero into static meshes (world space, origin at the rig's feet) so it can be shown several times
    without loading more rigs (turnarounds, crowds of the same hero). Returns a list of mesh datablocks."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    objs = [o for o in h.rig.children_recursive if o.type == "MESH"]
    objs += [o for o in bpy.data.objects if o.type == "MESH" and any(md.type == "ARMATURE" and md.object == h.rig for md in o.modifiers)]
    base = h.rig.matrix_world.translation.copy()
    out = []
    for o in set(objs):
        if o.name.startswith("WGT") or o.hide_render:
            continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        me.transform(Matrix.Translation(-base) @ o.matrix_world)
        out.append(me)
    return out


def place_baked(meshes, loc, face=0.0, name="baked", scale=1.0):
    """an empty at loc/face holding one linked object per baked mesh (shares the mesh data)"""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    for i, me in enumerate(meshes):
        o = bpy.data.objects.new(f"{name}_{i}", me)
        bpy.context.scene.collection.objects.link(o)
        o.parent = root
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(face))
    root.scale = (scale, scale, scale)
    return root


# ------------------------------------------------------------------------------------------------- wave 15 poses/helpers
def _p_walk(h):
    """calm mid-stride walk: left foot forward, right back, arms swinging loosely opposite"""
    from moves import arm
    h.move("torso", (0, -0.05, -0.04))
    h.move("foot_ik.L", (0.06, -0.32, 0.04)); h.move("foot_ik.R", (-0.06, 0.3, 0.0))
    arm(h, "L", (0.12, 0.25, -0.95), (0.1, 0.1, -0.95), (0.05, 0.0, -1.0))
    arm(h, "R", (0.12, -0.25, -0.95), (0.1, -0.45, -0.85), (0.05, -0.5, -0.8))
    h.fingers("L", 30); h.fingers("R", 30)
    h.turn("head", "X", -4)


def _p_jab(h):
    """boxing stance mid-jab: feet staggered, lead fist straight out at shoulder height, rear fist guarding the chin"""
    from moves import arm
    h.move("torso", (0, -0.05, -0.12))
    h.move("foot_ik.L", (0.18, -0.35, 0)); h.move("foot_ik.R", (-0.18, 0.3, 0))
    h.turn("chest", "Z", 18, keep=True)
    arm(h, "L", (0.15, -0.98, 0.1), (0.05, -1.0, 0.05), (0.0, -1.0, 0.0))
    arm(h, "R", (0.3, -0.3, -0.9), (-0.3, -0.5, 0.8), (-0.3, -0.6, 0.7))
    h.fingers("L", 90); h.fingers("R", 90)
    h.turn("head", "X", -5)


def _p_offering(h):
    """kneeling at a fire altar, both hands held forward and low, palms up, pouring an offering"""
    from moves import arm
    k.POSES["kneel"](h)
    arm(h, "L", (0.2, -0.45, -0.85), (0.1, -0.95, 0.1), (0.0, -1.0, 0.0), palm=(0, 0, 1))
    arm(h, "R", (0.2, -0.45, -0.85), (0.1, -0.95, 0.1), (0.0, -1.0, 0.0), palm=(0, 0, 1))
    h.fingers("L", 25); h.fingers("R", 25)
    h.turn("head", "X", 12)


def _p_crown_lift(h):
    """both hands lifted high together over the head, holding something up to the sky"""
    from moves import arm
    for s in "LR":
        arm(h, s, (0.3, -0.05, 0.95), (-0.2, 0.0, 0.98), (-0.3, 0.0, 0.95))
    h.fingers("L", 45); h.fingers("R", 45)
    h.turn("head", "X", -18)


for _f in (_p_walk, _p_jab, _p_offering, _p_crown_lift):
    k.POSES[_f.__name__[3:]] = _f


def head_pos(h):
    bpy.context.view_layer.update()
    return (h.rig.matrix_world @ h.pb["head"].matrix).translation.copy()


def tint_hero(h, color, fac=0.6, blend="COLOR", skip=("FACE_",)):
    """copy of _agent1.tint_hero: Mix node (blend) before every Principled Base Color on the rig's materials"""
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


def rain(center, spread, n=400, length=(0.4, 1.2), slant=(0.08, 0, -1), color=(0.85, 0.95, 0.95), strength=2.0,
         width=0.012, seed=0, name="rain"):
    """thin emissive rain streaks in a box (center +- spread)"""
    rnd = random.Random(seed)
    m = k.emission(name + "_m", color, strength)
    d = Vector(slant).normalized()
    P = []
    for i in range(n):
        p = Vector(center) + Vector([rnd.uniform(-s, s) for s in spread])
        L = rnd.uniform(*length)
        P.append(k.ribbon(f"{name}{i}", [p, p + d * L], [width, width * 0.5], m, up=(0, 1, 0)))
    o = k.join(P, name)
    o.visible_shadow = False
    return o


# ------------------------------------------------------------------------------------------------ wave 16 helpers
def bw_wipe(nt, split=0.5, tilt=0.0, edge=0.004, edge_color=(1.0, 0.97, 0.9), contrast=1.15):
    """colour-script wipe appended to k.post()'s tree: frame left of x = split + tilt*(y-0.5) (normalized image
    coords) becomes a grayscale value study, right side keeps full colour, with a thin bright wipe edge"""
    out = next(n for n in nt.nodes if n.bl_idname == "NodeGroupOutput")
    src = out.inputs[0].links[0].from_socket
    bw = nt.nodes.new("CompositorNodeRGBToBW")
    nt.links.new(src, bw.inputs[0])
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = contrast
    nt.links.new(bw.outputs[0], pw.inputs[0])
    co = nt.nodes.new("CompositorNodeImageCoordinates")
    nt.links.new(src, co.inputs[0])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(co.outputs["Normalized"], sep.inputs[0])
    ty = nt.nodes.new("ShaderNodeMath"); ty.operation = "MULTIPLY_ADD"
    ty.inputs[1].default_value = tilt; ty.inputs[2].default_value = split - 0.5 * tilt
    nt.links.new(sep.outputs["Y"], ty.inputs[0])
    d = nt.nodes.new("ShaderNodeMath"); d.operation = "SUBTRACT"
    nt.links.new(sep.outputs["X"], d.inputs[0]); nt.links.new(ty.outputs[0], d.inputs[1])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.0
    nt.links.new(d.outputs[0], gt.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    nt.links.new(gt.outputs[0], mix.inputs["Factor"])
    nt.links.new(pw.outputs[0], mix.inputs["A"]); nt.links.new(src, mix.inputs["B"])
    ab = nt.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"
    nt.links.new(d.outputs[0], ab.inputs[0])
    lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = edge
    nt.links.new(ab.outputs[0], lt.inputs[0])
    ed = nt.nodes.new("ShaderNodeMix"); ed.data_type = "RGBA"
    nt.links.new(lt.outputs[0], ed.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], ed.inputs["A"]); ed.inputs["B"].default_value = (*edge_color, 1)
    nt.links.new(ed.outputs["Result"], out.inputs[0])
    return nt


def gear(loc, R=1.0, teeth=24, depth=0.12, thick=0.15, m=None, face_to=None, name="gear", spokes=6, hub=0.18):
    """brass clockwork gear: rim torus-ish ring of box teeth, spokes and hub, in the plane facing face_to"""
    P = [k.torus(name + "_rim", R, thick * 0.6, (0, 0, 0), m, rot=(90, 0, 0), seg=64, minor=8)]
    for i in range(teeth):
        a = 2 * math.pi * i / teeth
        P.append(k.box(f"{name}_t{i}", (depth * 1.2, thick, depth * 1.6),
                       (math.cos(a) * (R + depth), 0, math.sin(a) * (R + depth)), m, rot=(0, -math.degrees(a) + 90, 0)))
    for i in range(spokes):
        a = 2 * math.pi * i / spokes
        P.append(k.box(f"{name}_s{i}", (R * 2 * 0.98, thick * 0.6, thick * 0.6), (0, 0, 0), m,
                       rot=(0, -math.degrees(a), 0)))
    P.append(k.cyl(name + "_hub", hub * R, thick * 1.6, (0, thick * 0.8, 0), m, rot=(90, 0, 0)))
    o = k.join(P, name)
    o.location = loc
    if face_to is not None:
        d = Vector(face_to) - Vector(loc)
        o.rotation_euler = (0, 0, math.atan2(d.x, -d.y))
    return o


# ------------------------------------------------------------------------------------------------- fix pass (13 Dec)
def _p_seated_gesture(h):
    """seated (as _p_seated) with the right hand raised in an open explaining gesture, left forearm resting"""
    from moves import arm
    _p_seated(h)
    arm(h, "R", (0.35, -0.3, -0.8), (0.3, -0.7, 0.55), (0.2, -0.5, 0.8))
    h.fingers("R", 12, spread=10)
    h.turn("head", "Z", -15)


k.POSES["seated_gesture"] = _p_seated_gesture


# ------------------------------------------------------------------------------------------------- redo pass (14 Dec)
def slope_mat(name, top=(0.05, 0.14, 0.04), top2=(0.11, 0.22, 0.07), side=(0.22, 0.21, 0.18), side2=(0.36, 0.33, 0.27),
              cut=0.55, soft=0.12, scale=0.3, rough=0.85, bump=0.5, wet=0.0):
    """moss/grass on up-facing faces, weathered stone on steep faces (geometry normal Z drives the mix).
    Each side gets its own noise colour pair; wet > 0 lowers stone roughness (rain-dark sheen)."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bs.outputs[0], out.inputs[0])
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], sep.inputs[0])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 8
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    # break the slope edge up with the noise so moss creeps down in patches
    add = nt.nodes.new("ShaderNodeMath"); add.operation = "ADD"
    nt.links.new(sep.outputs["Z"], add.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY_ADD"
    nt.links.new(nz.outputs["Fac"], mul.inputs[0]); mul.inputs[1].default_value = 0.5; mul.inputs[2].default_value = -0.25
    nt.links.new(mul.outputs[0], add.inputs[1])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = cut - soft
    ramp.color_ramp.elements[1].position = cut + soft
    nt.links.new(add.outputs[0], ramp.inputs["Fac"])

    def pair(c1, c2):
        r = nt.nodes.new("ShaderNodeValToRGB")
        r.color_ramp.elements[0].color = (*c1, 1)
        r.color_ramp.elements[1].color = (*c2, 1)
        r.color_ramp.elements[0].position = 0.3
        r.color_ramp.elements[1].position = 0.7
        nt.links.new(nz.outputs["Fac"], r.inputs["Fac"])
        return r.outputs["Color"]
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    nt.links.new(ramp.outputs["Color"], mix.inputs["Factor"])
    nt.links.new(pair(side, side2), mix.inputs[6])
    nt.links.new(pair(top, top2), mix.inputs[7])
    nt.links.new(mix.outputs[2], bs.inputs["Base Color"])
    rmix = nt.nodes.new("ShaderNodeMapRange")
    nt.links.new(ramp.outputs["Color"], rmix.inputs["Value"])
    rmix.inputs["To Min"].default_value = max(0.05, rough - wet)
    rmix.inputs["To Max"].default_value = rough
    nt.links.new(rmix.outputs["Result"], bs.inputs["Roughness"])
    if bump:
        b = nt.nodes.new("ShaderNodeBump")
        b.inputs["Strength"].default_value = bump
        nz2 = nt.nodes.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = scale * 12; nz2.inputs["Detail"].default_value = 6
        nt.links.new(tc.outputs["Object"], nz2.inputs["Vector"])
        nt.links.new(nz2.outputs["Fac"], b.inputs["Height"])
        nt.links.new(b.outputs["Normal"], bs.inputs["Normal"])
    return m


def scatter_on(k, height_fn, center, extent, n, r=(2, 4), m=None, seed=0, avoid=(), name="canopy", min_z=None, max_slope=None, subdiv=1):
    """canopy_blobs that follow a height function: icosphere tree crowns at height_fn(x, y)"""
    import bmesh
    rnd = random.Random(seed)
    bm = bmesh.new()
    placed = tries = 0
    while placed < n and tries < n * 8:
        tries += 1
        x = center[0] + rnd.uniform(-extent[0], extent[0])
        y = center[1] + rnd.uniform(-extent[1], extent[1])
        if any((x - ax) ** 2 + (y - ay) ** 2 < ar ** 2 for ax, ay, ar in avoid):
            continue
        z = height_fn(x, y)
        if min_z is not None and z < min_z:
            continue
        if max_slope is not None:
            g = max(abs(height_fn(x + 1, y) - z), abs(height_fn(x, y + 1) - z))
            if g > max_slope:
                continue
        rr = rnd.uniform(*r)
        bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=rr,
                                   matrix=Matrix.Translation((x, y, z + rr * 0.35)) @ Matrix.Diagonal((1, 1, 0.75, 1)))
        placed += 1
    return k.mesh_obj(name, bm, m)


def _p_crouch_cast(h):
    """low hero crouch rising: knees deep and wide, torso tipped forward, right arm thrust up casting, left palm near the ground"""
    from moves import arm
    h.move("torso", (0, -0.12, -0.42))
    h.move("foot_ik.L", (0.32, -0.25, 0)); h.move("foot_ik.R", (-0.3, 0.3, 0))
    h.turn("chest", "X", 18, keep=True)
    arm(h, "R", (0.35, -0.45, 0.8), (0.25, -0.35, 0.9), (0.15, -0.3, 0.95))
    arm(h, "L", (0.55, -0.45, -0.7), (0.45, -0.6, -0.6), (0.35, -0.6, -0.65))
    h.fingers("R", 10, spread=12); h.fingers("L", 5, spread=25)
    h.turn("head", "X", -18)


k.POSES["crouch_cast"] = _p_crouch_cast


# ------------------------------------------------------------------------------------------------- look-redo helpers
def lathe_profile(center, profile, m=None, seg=96, name="lathe"):
    """revolve an (r, z) polyline around a vertical axis at center (x, y): stepped stadium bowls, ring walls, plinths.
    The profile is open; give it a closed outline (start and end at z=0) for a solid ring."""
    import bmesh
    bm = bmesh.new()
    vs = [bm.verts.new((r, 0.0, z)) for r, z in profile]
    es = [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
    bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=seg, use_duplicate=False)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    o = k.mesh_obj(name, bm, m)
    o.location = (center[0], center[1], 0)
    return o


def stair_profile(r_in, r_out, z_in, z_out, steps):
    """(r, z) outline of a seating bowl rising outward in equal steps, closed down to z=0 on both sides"""
    pts = [(r_in, 0.0)]
    for i in range(steps):
        r0 = r_in + (r_out - r_in) * i / steps
        r1 = r_in + (r_out - r_in) * (i + 1) / steps
        z = z_in + (z_out - z_in) * i / max(1, steps - 1)
        pts += [(r0, z), (r1, z)]
    pts.append((r_out, 0.0))
    return pts
