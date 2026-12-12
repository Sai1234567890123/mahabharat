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
