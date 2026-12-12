"""S4 helpers for concept rebuild specs (builder agent S4 only)."""
import math
import random

import bpy
from mathutils import Vector


def tag_all(k, objs, name):
    for o in objs if isinstance(objs, (list, tuple)) else [objs]:
        if o is not None:
            k.tag(o, name)
    return objs


def bone(h, name="head", tail=False):
    bpy.context.view_layer.update()
    pb = h.rig.pose.bones[name]
    return h.rig.matrix_world @ (pb.tail if tail else pb.head)


def facing(o, cam_loc, axis="Z"):
    """turn o so its local +Z (planes/discs normal) points at cam_loc"""
    d = Vector(cam_loc) - o.location
    o.rotation_euler = d.to_track_quat(axis, "Y").to_euler()
    return o


def panel(k, name, w, h, center, cam_loc, m):
    """upright flat card facing the camera"""
    o = k.plane(name, w, h, (0, 0, 0), m)
    o.location = Vector(center)
    return facing(o, cam_loc)


def sun_disc(k, center, r, cam_loc, color=(1.0, 0.6, 0.2), strength=8.0, glow=True, name="sun_disc"):
    """solid emissive sun disc facing the camera, plus a soft see-through glow halo behind"""
    d = k.disc(name, r, (0, 0, 0), k.emission(name + "_m", color, strength), seg=64)
    d.location = Vector(center)
    facing(d, cam_loc)
    d.visible_shadow = False
    out = [d]
    if glow:
        g = k.sphere(name + "_glow", r * 2.6, center, k.glow_falloff(name + "_gm", color, strength * 0.25, 2.0), seg=32)
        g.visible_shadow = False
        out.append(g)
    return out


def embers(k, center, spread, n=120, color=(1.0, 0.45, 0.12), strength=14.0, seed=0, name="embers", length=(0.15, 0.5),
           width=(0.02, 0.05), dir=(0, 0, 1), up=(0, 1, 0)):
    """glowing streak sparks (one joined object)"""
    rnd = random.Random(seed)
    m = k.emission(name + "_m", color, strength)
    out = []
    for i in range(n):
        p0 = Vector(center) + Vector([rnd.uniform(-s, s) for s in spread])
        d = (Vector(dir).normalized() + Vector((rnd.uniform(-0.2, 0.2), rnd.uniform(-0.15, 0.15), rnd.uniform(-0.15, 0.15)))
             ).normalized() * rnd.uniform(*length)
        out.append(k.ribbon(f"{name}{i}", [p0, p0 + d], [rnd.uniform(*width), 0.0], m, up=up))
    o = k.join(out, name)
    o.visible_shadow = False
    return o


def blobs(k, name, center, spread, n, r, m, seed=0, squash=(1.3, 1.0, 0.8), seg=12):
    """cheap opaque cloud / bush / rubble: joined spheres"""
    rnd = random.Random(seed)
    P = []
    for i in range(n):
        p = tuple(center[j] + rnd.uniform(-spread[j], spread[j]) for j in range(3))
        P.append(k.sphere(f"{name}{i}", rnd.uniform(*r), p, m, seg=seg, scale=squash))
    return k.join(P, name)


def rocks(k, name, center, spread, n, r, m, seed=0, squash=(1.0, 1.0, 0.7), disp=0.3):
    o = blobs(k, name, center, spread, n, r, m, seed, squash, seg=10)
    k.displace(o, disp, 1.0, seed)
    return o


def figure(k, loc, m, h=1.8, face=0.0, arms="down", skin=None, name="fig", head_m=None, cloth=None):
    """primitive humanoid stand-in (no rig): legs, dhoti, torso, head, arms; arms = down | up | out | fwd | bow"""
    s = h / 1.8
    x, y, z = loc
    P = []
    cm = cloth or m
    for sx in (-1, 1):
        P.append(k.cyl(f"{name}_leg{sx}", 0.075 * s, 0.85 * s, (sx * 0.1 * s, 0, 0), m, seg=10, r2=0.06 * s))
    P.append(k.cyl(f"{name}_dhoti", 0.2 * s, 0.45 * s, (0, 0, 0.55 * s), cm, seg=14, r2=0.17 * s))
    P.append(k.cyl(f"{name}_torso", 0.16 * s, 0.55 * s, (0, 0, 0.92 * s), m, seg=14, r2=0.2 * s))
    P.append(k.sphere(f"{name}_sh", 0.21 * s, (0, 0, 1.43 * s), m, seg=14, scale=(1.15, 0.6, 0.45)))
    P.append(k.cyl(f"{name}_neck", 0.05 * s, 0.12 * s, (0, 0, 1.47 * s), skin or m, seg=8))
    P.append(k.sphere(f"{name}_head", 0.11 * s, (0, 0, 1.66 * s), head_m or skin or m, seg=14, scale=(0.9, 1.0, 1.15)))
    dirs = dict(down=((-0.15, 0, -1), (0.15, 0, -1)), up=((-0.35, 0, 1), (0.35, 0, 1)), out=((-1, 0, 0.1), (1, 0, 0.1)),
                fwd=((-0.05, -1, 0), (0.05, -1, 0)), bow=((-0.1, -1, 0.05), (1, -0.1, 0.1)),
                vee=((-0.7, -0.2, 0.7), (0.7, -0.2, 0.7)))[arms] if isinstance(arms, str) else arms
    for sx, d in zip((-1, 1), dirs):
        p0 = Vector((sx * 0.25 * s, 0, 1.42 * s))
        P.append(beam(k, f"{name}_arm{sx}", p0, p0 + Vector(d).normalized() * 0.68 * s, 0.05 * s, 0.04 * s, skin or m, seg=8))
    o = k.join(P, name)
    o.location = (x, y, z)
    o.rotation_euler = (0, 0, math.radians(face))
    return o


def hair_cards(k, origin, n, length, m, direction=(1, 0, 0.3), seed=0, name="hair", width=0.05):
    """flying hair strands: tapered ribbons streaming from origin"""
    rnd = random.Random(seed)
    o0 = Vector(origin)
    dv = Vector(direction).normalized()
    P = []
    for i in range(n):
        start = o0 + Vector((rnd.uniform(-0.08, 0.08), rnd.uniform(-0.08, 0.08), rnd.uniform(-0.05, 0.08)))
        pts, ws = [], []
        L = length * rnd.uniform(0.6, 1.0)
        wob = rnd.uniform(-0.2, 0.2)
        for j in range(8):
            t = j / 7
            pts.append(start + dv * L * t + Vector((0, math.sin(t * 6 + i) * 0.05, wob * t * t * L)))
            ws.append(width * (1 - t) + 0.004)
        P.append(k.ribbon(f"{name}{i}", pts, ws, m, up=(0, 1, 0)))
    return k.join(P, name)


def water(k, loc, size, color=(0.05, 0.12, 0.1), rough=0.05, name="water"):
    m = k.mat(name + "_m", color, rough=rough, spec=0.8)
    o = k.plane(name, size[0], size[1], loc, m)
    return o


def mossy_stone(k, name="moss_stone", stone=(0.32, 0.31, 0.28), moss=(0.12, 0.22, 0.06), scale=3.0):
    return k.mat_noise(name, moss, stone, scale=scale, rough=0.9, bump=0.5)


def spikes(k, name, center, spread, n, h, r, m, seed=0, lean=6):
    """eroded rock spires / pine silhouettes: tapered cones"""
    rnd = random.Random(seed)
    P = []
    for i in range(n):
        p = (center[0] + rnd.uniform(-spread[0], spread[0]), center[1] + rnd.uniform(-spread[1], spread[1]), center[2])
        hh = rnd.uniform(*h)
        P.append(k.cyl(f"{name}{i}", rnd.uniform(*r), hh, p, m, seg=7, r2=0.05, smooth=False,
                       rot=(rnd.uniform(-lean, lean), rnd.uniform(-lean, lean), 0)))
    return k.join(P, name)


def bolt(k, p0, p1, n, jag, m, seed, name, w=0.12, up=(0, 1, 0)):
    rnd = random.Random(seed)
    pts, ws = [], []
    for i in range(n + 1):
        t = i / n
        p = [p0[j] + (p1[j] - p0[j]) * t for j in range(3)]
        if 0 < i < n:
            p = [p[0] + rnd.uniform(-jag, jag), p[1] + rnd.uniform(-jag, jag) * 0.3, p[2] + rnd.uniform(-jag, jag)]
        pts.append(tuple(p)); ws.append(w * (1 - 0.5 * t) + 0.02)
    o = k.ribbon(name, pts, ws, m, up=up)
    o.visible_shadow = False
    return o


def beam(k, name, p0, p1, r0, r1, m, seg=16):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    o = k.cyl(name, r0, d.length, tuple(p0), m, seg=seg, r2=r1)
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return o


def gradient_emit(name, bottom, top, strength=1.0, axis="Z", lo=-1.0, hi=1.0):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = strength
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = lo; mr.inputs["From Max"].default_value = hi
    nt.links.new(sep.outputs[axis], mr.inputs["Value"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*bottom, 1)
    ramp.color_ramp.elements[1].color = (*top, 1)
    nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


# ------------------------------------------------------------------------------------------------------------ poses
def register_poses(k):
    from moves import arm

    def s4_hoist(h):
        """heavy lift apex: wide low stance, both fists high over the head (holding a body up)"""
        h.move("torso", (0, 0.03, -0.22))
        h.move("foot_ik.L", (0.28, -0.18, 0)); h.move("foot_ik.R", (-0.28, 0.18, 0))
        h.turn("chest", "X", -10, keep=True)
        arm(h, "L", (0.4, 0.0, 0.9), (-0.2, 0.1, 0.95), (-0.3, 0.2, 0.9))
        arm(h, "R", (0.4, 0.0, 0.9), (-0.2, 0.1, 0.95), (-0.3, 0.2, 0.9))
        h.fingers("L", 70); h.fingers("R", 70)
        h.turn("head", "X", -8)

    def s4_strike(h):
        """overhead two-handed strike follow-through: lunging, fists driven down-forward"""
        h.move("torso", (0, -0.12, -0.3))
        h.move("foot_ik.L", (0.25, -0.35, 0)); h.move("foot_ik.R", (-0.25, 0.3, 0))
        h.turn("chest", "X", 20, keep=True)
        arm(h, "L", (0.25, -0.6, -0.6), (-0.2, -0.8, -0.4), (-0.3, -0.7, -0.5))
        arm(h, "R", (0.25, -0.6, -0.6), (-0.2, -0.8, -0.4), (-0.3, -0.7, -0.5))
        h.fingers("L", 85); h.fingers("R", 85)

    def s4_point(h):
        """one arm stretched forward pointing, other relaxed"""
        arm(h, "R", (-0.1, -0.95, 0.15), (0, -1, 0.1), (0, -1, 0.1))
        arm(h, "L", (0.15, 0, -1), (0.1, -0.3, -0.9), (0.1, -0.3, -0.9))
        h.fingers("R", 30, point=True)

    def s4_guard(h):
        """fighting guard: fists up before the face, knees bent"""
        h.move("torso", (0, 0, -0.15))
        h.move("foot_ik.L", (0.2, -0.25, 0)); h.move("foot_ik.R", (-0.2, 0.2, 0))
        arm(h, "L", (0.35, -0.3, -0.5), (-0.2, -0.8, 0.5), (-0.2, -0.6, 0.7))
        arm(h, "R", (0.35, -0.3, -0.6), (-0.3, -0.7, 0.4), (-0.2, -0.6, 0.7))
        h.fingers("L", 85); h.fingers("R", 85)

    for fn in (s4_hoist, s4_strike, s4_point, s4_guard):
        k.POSES[fn.__name__] = fn


def letterbox(k, cam, ratio=2.39, d=0.5, name="letterbox"):
    """black bars parented to the camera so a 9:16 reel frame shows a centred widescreen strip (reels that were cut
    from horizontal footage). ratio = strip width / height. Camera-ray only: no shadows, no light blocking."""
    sc = bpy.context.scene
    rx, ry = sc.render.resolution_x, sc.render.resolution_y
    half_big = d * (cam.data.sensor_width / 2) / cam.data.lens
    hw, hh = (half_big, half_big * ry / rx) if rx >= ry else (half_big * rx / ry, half_big)
    sh = min(hh, hw / ratio)
    m = k.emission(name + "_m", (0, 0, 0), 0.0)
    out = []
    for sgn in (1, -1):
        size = hh - sh + 0.02 * d
        o = k.plane(f"{name}{sgn}", hw * 2.4, size * 2, (0, 0, 0), m)
        o.parent = cam
        o.location = (0, sgn * (sh + size), -d)
        o.rotation_euler = (0, 0, 0)
        o.visible_shadow = False
        for a in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter"):
            setattr(o, a, False)
        out.append(o)
    return out
