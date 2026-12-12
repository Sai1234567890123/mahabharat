"""S5 helpers for concept rebuild specs (banners, spear rows, step towers, primitive figures, tag lists)."""
import math
import random

import bpy
from mathutils import Vector


def tag_all(k, objs, name):
    """k.tag on every element of a list (k.tag fails on lists)"""
    flat = []

    def walk(x):
        if isinstance(x, (list, tuple)):
            for y in x:
                walk(y)
        elif x is not None:
            flat.append(x)
    walk(objs)
    for o in flat:
        k.tag(o, name)
    return flat


def banner(k, loc, h=6.0, w=1.2, flag_h=1.8, pole_m=None, flag_m=None, wave=0.25, seed=0, name="banner"):
    """pole + waving cloth flag (ribbon) at the top"""
    rnd = random.Random(seed)
    x, y, z = loc
    pole = k.cyl(name + "_pole", 0.04, h, (x, y, z), pole_m, seg=8)
    pts, ws = [], []
    n = 8
    for i in range(n + 1):
        t = i / n
        pts.append((x + t * w, y + math.sin(t * 3.0 + rnd.uniform(0, 1)) * wave, z + h - flag_h * 0.5 - t * 0.25))
        ws.append(flag_h * (1 - 0.35 * t))
    flag = k.ribbon(name + "_flag", pts, ws, flag_m, up=(0, 1, 0))
    return k.join([pole, flag], name)


def spear_row(k, x0, x1, y, n, h=(3.0, 4.5), m=None, lean=8.0, seed=0, z=0.0, name="spears"):
    """a row of tall upright spears (thin cylinders + blade tips), joined"""
    rnd = random.Random(seed)
    P = []
    for i in range(n):
        x = x0 + (x1 - x0) * (i + rnd.uniform(-0.4, 0.4)) / max(1, n - 1)
        hh = rnd.uniform(*h)
        rx, ry = rnd.uniform(-lean, lean), rnd.uniform(-lean, lean)
        P.append(k.cyl(f"{name}{i}", 0.03, hh, (x, y + rnd.uniform(-0.5, 0.5), z), m, seg=6, rot=(rx, ry, 0), smooth=False))
        tip = k.cyl(f"{name}{i}_tip", 0.07, 0.4, (0, 0, 0), m, seg=4, r2=0.0, smooth=False)
        d = Vector((0, 0, hh))
        d.rotate(__import__("mathutils").Euler((math.radians(rx), math.radians(ry), 0)))
        tip.location = Vector((x, P[-1].location.y, z)) + d
        tip.rotation_euler = (math.radians(rx), math.radians(ry), 0)
        P.append(tip)
    return k.join(P, name)


def figure(k, loc, m, h=1.75, face=0.0, arms_up=0.0, seed=0, name="fig", cloak=False):
    """primitive human figure (legs, torso, head, arms) built at the origin then moved; arms_up 0..1 raises the arms"""
    rnd = random.Random(seed)
    s = h / 1.75
    P = [k.cyl(name + "_legL", 0.075 * s, 0.86 * s, (-0.1 * s, 0, 0), m, seg=8, rot=(0, -4, 0)),
         k.cyl(name + "_legR", 0.075 * s, 0.86 * s, (0.1 * s, 0, 0), m, seg=8, rot=(0, 4, 0)),
         k.cyl(name + "_torso", 0.17 * s, 0.62 * s, (0, 0, 0.82 * s), m, seg=10, r2=0.23 * s),
         k.sphere(name + "_head", 0.115 * s, (0, 0, 1.6 * s), m, seg=12)]
    if cloak:
        P.append(k.cyl(name + "_cloak", 0.32 * s, 1.1 * s, (0, 0.03, 0.3 * s), m, seg=10, r2=0.2 * s))
    for side in (-1, 1):
        if arms_up > 0.0:
            ang = side * (10 + 40 * (1 - arms_up) + rnd.uniform(-8, 8))
        else:
            ang = 180 - side * 10
        P.append(k.cyl(name + f"_arm{side}", 0.05 * s, 0.72 * s, (side * 0.25 * s, 0, 1.4 * s), m, seg=6, rot=(0, ang, 0)))
    o = k.join(P, name)
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(face))
    return o


def crowd(k, x0, x1, y0, y1, n, m, h=(1.6, 1.85), arms_up=0.0, seed=0, name="crowd"):
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        out.append(figure(k, (rnd.uniform(x0, x1), rnd.uniform(y0, y1), 0), m, h=rnd.uniform(*h),
                          arms_up=arms_up * rnd.uniform(0.5, 1.0), seed=seed * 100 + i, name=f"{name}{i}"))
    return k.join(out, name)


def step_tower(k, loc, base=10.0, h=18.0, tiers=7, m=None, name="tower", finial=True):
    """stepped pyramid / temple tower made of shrinking boxes"""
    x, y, z = loc
    P = []
    th = h / tiers
    for i in range(tiers):
        s = base * (1 - 0.8 * i / tiers)
        P.append(k.box(f"{name}{i}", (s, s, th * 0.92), (x, y, z + th * i + th * 0.46), m))
    if finial:
        P.append(k.cyl(name + "_fin", base * 0.12, h * 0.15, (x, y, z + h), m, seg=8, r2=0.0))
    return k.join(P, name)


def sun_disc(k, center, r, face_to, color=(1.0, 0.75, 0.35), strength=25.0, glow=3.0, name="sun"):
    """solid emissive sun disc + soft halo sphere glow behind it"""
    c = Vector(center)
    d = k.disc(name, r, (0, 0, 0), k.emission(name + "_m", color, strength), rot=(0, 0, 0))
    d.location = c
    d.rotation_euler = (Vector(face_to) - c).to_track_quat("Z", "Y").to_euler()
    g = k.sphere(name + "_glow", r * glow, c + (c - Vector(face_to)).normalized() * r * 0.5,
                 k.glow_falloff(name + "_glow_m", color, strength * 0.15, 2.0), seg=24)
    d.visible_shadow = g.visible_shadow = False
    return d, g


def billboard(name, obj, cam_loc):
    o = obj
    o.rotation_euler = (Vector(cam_loc) - o.location).to_track_quat("Z", "Y").to_euler()
    return o


def jagged_bolt(k, p0, p1, n=10, jag=0.6, m=None, seed=0, w=0.08, name="bolt"):
    rnd = random.Random(seed)
    p0, p1 = Vector(p0), Vector(p1)
    pts = []
    for i in range(n + 1):
        t = i / n
        p = p0.lerp(p1, t)
        if 0 < i < n:
            p += Vector((rnd.uniform(-jag, jag), rnd.uniform(-jag, jag) * 0.3, rnd.uniform(-jag, jag)))
        pts.append(p)
    return k.ribbon(name, pts, [w] * (n + 1), m, up=(0, 1, 0))


def rocks(k, center, spread, n, r=(0.5, 1.5), m=None, seed=0, flat=0.6, name="rock"):
    rnd = random.Random(seed)
    P = []
    for i in range(n):
        rr = rnd.uniform(*r)
        p = (center[0] + rnd.uniform(-spread[0], spread[0]), center[1] + rnd.uniform(-spread[1], spread[1]), center[2])
        P.append(k.sphere(f"{name}{i}", rr, p, m, seg=8, scale=(1, rnd.uniform(0.7, 1.2), flat), smooth=False))
    return k.join(P, name)
