"""helpers for builder S3 specs (concept rebuild). Only S3 edits this file."""
import math
import random

import bpy
from mathutils import Vector


def hand_pos(h, side="R"):
    bpy.context.view_layer.update()
    pb = h.pb[f"hand_fk.{side}"]
    return (h.rig.matrix_world @ pb.matrix).translation.copy()


def bone_pos(h, name="head", tail=False):
    bpy.context.view_layer.update()
    pb = h.pb[name]
    return h.rig.matrix_world @ (pb.tail if tail else pb.head)


def tag_all(k, objs, name):
    for o in objs:
        k.tag(o, name)
    return objs


def embers(k, center, spread, n=120, color=(1.0, 0.5, 0.12), strength=20, seed=0, name="embers", streak=0.0,
           dirn=(0.2, 0, 1)):
    """ember specks (motes) or short streaks along dirn, joined in one object"""
    if not streak:
        return k.motes(center, spread, n=n, r=(0.01, 0.035), color=color, strength=strength, seed=seed, name=name)
    rnd = random.Random(seed)
    m = k.emission(name + "_m", color, strength)
    d = Vector(dirn).normalized()
    P = []
    for i in range(n):
        p = Vector(center) + Vector([rnd.uniform(-s, s) for s in spread])
        L = streak * rnd.uniform(0.4, 1.0)
        P.append(k.ribbon(f"{name}{i}", [p, p + d * L], [min(rnd.uniform(0.01, 0.03), L * 0.12), 0.0], m, up=(0, 1, 0)))
    o = k.join(P, name)
    o.visible_shadow = False
    return o


def figure(k, loc, m, face=0.0, h=1.75, robe=True, arms="down", name="figure", crown=False, hair=False):
    """cheap primitive human figure (for women, sages, Hanuman, crowds). arms: down | up | out | fold"""
    s = h / 1.75
    P = []
    if robe:
        P.append(k.cyl(name + "_robe", 0.36 * s, 1.0 * s, (0, 0, 0), m, seg=14, r2=0.17 * s))
    else:
        for sx in (-1, 1):
            P.append(k.cyl(name + f"_leg{sx}", 0.08 * s, 0.9 * s, (sx * 0.1 * s, 0, 0), m, seg=8, r2=0.1 * s))
    P.append(k.cyl(name + "_torso", 0.17 * s, 0.5 * s, (0, 0, 0.95 * s), m, seg=10, r2=0.22 * s))
    P.append(k.sphere(name + "_head", 0.11 * s, (0, 0, 1.6 * s), m, seg=12, scale=(1, 1, 1.15)))
    if crown:
        P.append(k.cyl(name + "_crown", 0.09 * s, 0.2 * s, (0, 0, 1.68 * s), m, seg=10, r2=0.03 * s))
    if hair:
        P.append(k.sphere(name + "_hair", 0.16 * s, (0, 0.06 * s, 1.45 * s), m, seg=10, scale=(1, 0.6, 1.8)))
    dirs = {"down": (0.25, 0, -1), "up": (0.35, -0.1, 1), "out": (1, -0.2, 0.15), "fold": (-0.4, -1, 0.3)}
    for sx in (-1, 1):
        d = Vector(dirs[arms]); d.x *= sx; d.normalize()
        sh = Vector((sx * 0.22 * s, 0, 1.4 * s))
        a = k.cyl(name + f"_arm{sx}", 0.05 * s, 0.66 * s, (0, 0, 0), m, seg=6, r2=0.04 * s)
        a.location = sh
        a.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        P.append(a)
    o = k.join(P, name)
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(face))
    return o


def bolt(k, p0, p1, n, jag, m, seed=0, name="bolt", w=0.12, up=(0, 1, 0)):
    """jagged lightning ribbon"""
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


def mace(k, p0, p1, m=None, head_m=None, r=0.22, name="mace"):
    """gada: shaft p0 -> p1, fluted ball head at p1"""
    p0, p1 = Vector(p0), Vector(p1)
    L = (p1 - p0).length
    sh = k.cyl(name + "_shaft", r * 0.16, L, (0, 0, 0), m, seg=10)
    hd = k.sphere(name + "_head", r, (0, 0, L), head_m or m, seg=20, scale=(1, 1, 1.25))
    ribs = [k.torus(name + f"_rib{i}", r * 0.92, r * 0.11, (0, 0, L + (i - 1) * r * 0.45), head_m or m, seg=32, minor=6)
            for i in range(3)]
    sp = k.cyl(name + "_spike", r * 0.22, r * 0.8, (0, 0, L + r * 1.1), head_m or m, seg=8, r2=0.0)
    o = k.join([sh, hd, sp] + ribs, name)
    o.location = p0
    o.rotation_euler = (p1 - p0).to_track_quat("Z", "Y").to_euler()
    return o


def card(k, name, w, h, center, cam, m):
    """flat card facing the camera (backdrops, haze, flags)"""
    o = k.plane(name, w, h, (0, 0, 0), m)
    c = Vector(center)
    o.location = c
    o.rotation_euler = (Vector(cam) - c).to_track_quat("Z", "Y").to_euler()
    return o


def haze(k, name, center, w, h, cam, color=(1, 1, 1), strength=1.0, power=1.5):
    """soft see-through glow card (cheap fog / light bloom) facing the camera"""
    m = k.glow_falloff(name + "_m", color, strength, power)
    o = k.sphere(name, 1.0, (0, 0, 0), m, seg=24)
    c = Vector(center)
    o.location = c
    o.scale = (w / 2, h / 2, min(w, h) / 4)
    o.rotation_euler = (Vector(cam) - c).to_track_quat("Z", "Y").to_euler()
    o.visible_shadow = False
    return o


def flag(k, pole_base, h=4.0, w=1.6, fh=1.0, m_pole=None, m_cloth=None, wave=0.25, face=0.0, name="flag", seed=0):
    """pole + waving pennant (ribbon)"""
    x, y, z = pole_base
    pole = k.cyl(name + "_pole", 0.04, h, (x, y, z), m_pole, seg=6)
    a = math.radians(face)
    pts = []
    for i in range(9):
        t = i / 8
        pts.append((x + math.cos(a) * w * t, y + math.sin(a) * w * t + math.sin(t * 6 + seed) * wave * t,
                    z + h - fh / 2 - 0.15 * t))
    cl = k.ribbon(name + "_cloth", pts, [fh / 2 * (1 - 0.4 * t / 8) for t in range(9)], m_cloth, up=(0, 0, 1))
    return [pole, cl]


def crowd(k, x0, x1, y0, y1, n, m, seed=0, arms="down", h=(1.6, 1.85), name="crowd", face=0.0):
    rnd = random.Random(seed)
    P = []
    for i in range(n):
        P.append(figure(k, (rnd.uniform(x0, x1), rnd.uniform(y0, y1), 0), m, face + rnd.uniform(-20, 20),
                        rnd.uniform(*h), robe=rnd.random() < 0.3, arms=arms, name=f"{name}{i}"))
    return k.join(P, name)


def ornate_halo(k, center, r, face_to, m, teeth=24, name="prabha", inner=None):
    """carved prabhamandala: two brass rings, beaded band, flame-petal teeth around the rim; inner = optional disc mat"""
    c = Vector(center)
    P = [k.torus(name + "_r0", r, r * 0.05, (0, 0, 0), m, rot=(90, 0, 0), seg=96, minor=8),
         k.torus(name + "_r1", r * 0.8, r * 0.035, (0, 0, 0), m, rot=(90, 0, 0), seg=96, minor=8),
         k.torus(name + "_r2", r * 1.12, r * 0.025, (0, 0, 0), m, rot=(90, 0, 0), seg=96, minor=6)]
    for i in range(teeth * 2):
        a = 2 * math.pi * i / (teeth * 2)
        P.append(k.sphere(name + f"_b{i}", r * 0.03, (math.cos(a) * r * 0.9, 0, math.sin(a) * r * 0.9), m, seg=8))
    for i in range(teeth):
        a = 2 * math.pi * i / teeth
        t = k.cyl(name + f"_t{i}", r * 0.075, r * (0.32 if i % 2 else 0.22), (0, 0, 0), m, seg=6, r2=0.0)
        d = Vector((math.cos(a), 0, math.sin(a)))
        t.location = d * r * 1.02
        t.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        P.append(t)
    if inner is not None:
        P.append(k.cyl(name + "_inner", r * 0.78, 0.01, (0, 0.03, 0), inner, seg=64, rot=(90, 0, 0)))
    g = k.join(P, name)
    g.location = c
    g.rotation_euler = (Vector(face_to) - c).to_track_quat("-Y", "Z").to_euler()
    return g


def ribbon_crack(k, p0, p1, m, n=10, w=0.06, seed=3, name="crack"):
    """black ink tear: jagged tapered ribbon in the XZ plane"""
    rnd = random.Random(seed)
    pts, ws = [], []
    for i in range(n + 1):
        t = i / n
        p = [p0[j] + (p1[j] - p0[j]) * t for j in range(3)]
        if 0 < i < n:
            p[0] += rnd.uniform(-0.05, 0.05); p[2] += rnd.uniform(-0.03, 0.03)
        pts.append(tuple(p)); ws.append(w * math.sin(math.pi * t) + 0.004)
    return k.ribbon(name, pts, ws, m, up=(0, 1, 0))


def brute(k, loc, h=4.0, m=None, dark=None, face=0.0, name="brute", horns=True, weapon="cleaver", raise_arm=True, wm=None):
    """towering armoured rakshasa / boss from primitives (faces -Y). weapon: cleaver | mace | axe | none"""
    s = h / 4.0
    P = []
    for sx in (-1, 1):
        P.append(k.cyl(name + f"_leg{sx}", 0.28 * s, 1.5 * s, (sx * 0.42 * s, 0, 0), dark or m, seg=10, r2=0.36 * s))
        P.append(k.sphere(name + f"_knee{sx}", 0.3 * s, (sx * 0.42 * s, -0.08 * s, 0.75 * s), m, seg=12))
    P.append(k.cyl(name + "_skirt", 0.75 * s, 0.8 * s, (0, 0, 1.1 * s), m, seg=12, r2=0.55 * s))
    P.append(k.cyl(name + "_torso", 0.62 * s, 1.25 * s, (0, 0, 1.85 * s), m, seg=14, r2=0.82 * s))
    P.append(k.cyl(name + "_gorget", 0.45 * s, 0.25 * s, (0, 0, 3.05 * s), dark or m, seg=12, r2=0.3 * s))
    for i in range(3):
        P.append(k.torus(name + f"_band{i}", 0.68 * s + i * 0.05 * s, 0.05 * s, (0, 0, (2.15 + i * 0.3) * s), dark or m, seg=24, minor=6))
    P.append(k.sphere(name + "_belly", 0.6 * s, (0, -0.05 * s, 2.0 * s), m, seg=14, scale=(1.1, 0.8, 0.9)))
    for sx in (-1, 1):
        P.append(k.sphere(name + f"_paul{sx}", 0.42 * s, (sx * 0.85 * s, 0, 3.0 * s), m, seg=14, scale=(1.2, 1, 0.8)))
    P.append(k.sphere(name + "_head", 0.3 * s, (0, -0.1 * s, 3.4 * s), dark or m, seg=14))
    P.append(k.box(name + "_mask", (0.45 * s, 0.1 * s, 0.35 * s), (0, -0.38 * s, 3.4 * s), m))
    if horns:
        for sx in (-1, 1):
            hn = k.cyl(name + f"_horn{sx}", 0.09 * s, 0.75 * s, (0, 0, 0), m, seg=8, r2=0.0)
            hn.location = (sx * 0.22 * s, -0.05 * s, 3.6 * s)
            hn.rotation_euler = (0, math.radians(sx * 35), 0)
            P.append(hn)
    # arms: left hangs, right raised (or both down)
    for sx in (-1, 1):
        up = raise_arm and sx == 1
        d = Vector((sx * 0.55, -0.5, 0.65)) if up else Vector((sx * 0.35, -0.25, -1))
        d.normalize()
        a = k.cyl(name + f"_arm{sx}", 0.2 * s, 1.5 * s, (0, 0, 0), dark or m, seg=10, r2=0.16 * s)
        a.location = (sx * 0.9 * s, 0, 2.95 * s)
        a.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        P.append(a)
        P.append(k.sphere(name + f"_fist{sx}", 0.2 * s, tuple(Vector(a.location) + d * 1.55 * s), dark or m, seg=10))
    o = k.join(P, name)
    w = None
    if weapon != "none":
        d = Vector((0.55, -0.5, 0.65)).normalized()
        hand = Vector((0.9 * s, 0, 2.95 * s)) + d * 1.55 * s
        wm = wm or k.mat(name + "_steel", (0.5, 0.52, 0.55), rough=0.3, metal=0.9)
        if weapon == "cleaver":
            b = k.box(name + "_blade", (0.12 * s, 0.5 * s, 3.2 * s), (0, 0, 0), wm)
            b.location = hand + Vector((0.1, -0.1, 1.6)) * s
            b.rotation_euler = (math.radians(-20), math.radians(25), 0)
            w = b
        elif weapon == "mace":
            w = mace(k, hand - Vector((0, 0, 0.4 * s)), hand + Vector((0.6, 0, 2.2)) * s, wm, wm, r=0.4 * s, name=name + "_mace")
        else:
            sh = k.cyl(name + "_haft", 0.06 * s, 3.0 * s, (0, 0, 0), wm, seg=8)
            sh.location = hand - Vector((0, 0, 1.0 * s))
            bl = k.box(name + "_axe", (0.08 * s, 0.9 * s, 0.7 * s), tuple(hand + Vector((0, -0.4, 1.7)) * s), wm)
            w = k.join([sh, bl], name + "_axe")
        # weapon follows the root transform below
        w.parent = o
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(face))
    return o, w


def band(k, cam_obj, f0, f1, m, d=0.6, name="band", aspect=9 / 16, x0=0.0, x1=1.0):
    """flat card glued to the camera covering the frame rows f0..f1 (fractions from the top) and columns x0..x1:
    used for the 'reel in a reel' frames (monitor bezels, phone UI bands, letterbox). Assumes sensor fit on height
    for vertical frames (Blender AUTO = larger side)."""
    lens = cam_obj.data.lens
    sens = cam_obj.data.sensor_width
    if aspect < 1:
        H = d * sens / lens
        W = H * aspect
    else:
        W = d * sens / lens
        H = W / aspect
    sx, sy = cam_obj.data.shift_x, cam_obj.data.shift_y
    big = max(W, H)
    cxw = -W / 2 + (x0 + x1) / 2 * W + sx * big
    cyw = H / 2 - (f0 + f1) / 2 * H + sy * big
    o = k.plane(name, (x1 - x0) * W * 1.002, (f1 - f0) * H * 1.002, (0, 0, 0), m)
    o.parent = cam_obj
    o.location = (cxw, cyw, -d)
    o.rotation_euler = (0, 0, 0)
    o.visible_shadow = False
    return o


def tendril(k, p0, p1, m, n=20, amp=1.0, w=0.25, waves=2.0, seed=0, name="tendril", up=(0, 1, 0), lift=0.0):
    """curling tapered ribbon from p0 to p1 (energy tendril, smoke tongue, cloth streamer); lift arches it up"""
    rnd = random.Random(seed)
    p0, p1 = Vector(p0), Vector(p1)
    ax = (p1 - p0)
    side = ax.cross(Vector((0, 0, 1)))
    if side.length < 1e-4:
        side = Vector((1, 0, 0))
    side.normalize()
    ph = rnd.uniform(0, 6.28)
    pts, ws = [], []
    for i in range(n + 1):
        t = i / n
        p = p0 + ax * t + side * math.sin(t * waves * 6.283 + ph) * amp * math.sin(math.pi * t) \
            + Vector((0, 0, lift * math.sin(math.pi * t)))
        pts.append(tuple(p)); ws.append(w * (1 - t) ** 0.8 + 0.005)
    o = k.ribbon(name, pts, ws, m, up=up)
    o.visible_shadow = False
    return o


def cow(k, loc, m, face=0.0, s=1.0, name="cow", horn_m=None, head_down=False):
    """primitive cow / calf (body along local X, head at +X)"""
    P = [k.sphere(name + "_body", 0.55 * s, (0, 0, 0.95 * s), m, seg=16, scale=(1.7, 0.85, 0.85)),
         k.sphere(name + "_hump", 0.25 * s, (0.6 * s, 0, 1.38 * s), m, seg=10, scale=(1, 0.8, 0.7))]
    for i, (lx, ly) in enumerate(((0.65, 0.25), (0.65, -0.25), (-0.65, 0.25), (-0.65, -0.25))):
        P.append(k.cyl(name + f"_leg{i}", 0.08 * s, 0.75 * s, (lx * s, ly * s, 0), m, seg=8, r2=0.06 * s))
    hz = 0.85 if head_down else 1.35
    P.append(k.cyl(name + "_neck", 0.2 * s, 0.6 * s, (0, 0, 0), m, seg=10, r2=0.15 * s, rot=(0, 55 if not head_down else 110, 0)))
    P[-1].location = (0.75 * s, 0, 1.05 * s)
    P.append(k.sphere(name + "_head", 0.2 * s, (1.22 * s, 0, hz * s), m, seg=12, scale=(1.5, 0.8, 0.9)))
    for sy in (-1, 1):
        P.append(k.sphere(name + f"_ear{sy}", 0.08 * s, (1.1 * s, sy * 0.2 * s, (hz + 0.08) * s), m, seg=8, scale=(0.6, 1.6, 0.4)))
        hn = k.cyl(name + f"_horn{sy}", 0.03 * s, 0.22 * s, (1.1 * s, sy * 0.1 * s, (hz + 0.15) * s), horn_m or m, seg=6, r2=0.005)
        hn.rotation_euler = (math.radians(-sy * 30), 0, 0)
        P.append(hn)
    P.append(k.cyl(name + "_tail", 0.025 * s, 0.7 * s, (-0.92 * s, 0, 0.5 * s), m, seg=6))
    o = k.join(P, name)
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(face))
    return o
