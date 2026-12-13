"""Wave 19 reviewer B helpers: radial height-field surfaces (whirlpools, craters) and solid rods between points."""
import math

import bmesh
import bpy
from mathutils import Vector


def radial_surface(k, name, center, r0, r1, zfun, m, rings=48, seg=96, smooth=True):
    """open annulus mesh from radius r0 to r1 around center; z = center.z + zfun(r, angle)"""
    bm = bmesh.new()
    cx, cy, cz = center
    V = []
    for i in range(rings + 1):
        t = i / rings
        r = r0 + (r1 - r0) * (t ** 1.6)
        row = []
        for j in range(seg):
            a = 2 * math.pi * j / seg
            row.append(bm.verts.new((cx + math.cos(a) * r, cy + math.sin(a) * r, cz + zfun(r, a))))
        V.append(row)
    for i in range(rings):
        for j in range(seg):
            bm.faces.new((V[i][j], V[i][(j + 1) % seg], V[i + 1][(j + 1) % seg], V[i + 1][j]))
    bm.normal_update()
    o = k.mesh_obj(name, bm, m, smooth=smooth)
    # make normals point up
    me = o.data
    if sum(p.normal.z for p in me.polygons) < 0:
        me.flip_normals()
    return o


def rod(k, name, p0, p1, r0, r1, m, seg=16, shadow=True):
    """tapered cylinder from p0 to p1 that still casts shadows"""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    o = k.cyl(name, r0, d.length, tuple(p0), m, seg=seg, r2=r1)
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    o.visible_shadow = shadow
    return o


def spiral_pts(center, r0, r1, turns, phase, zfun, n=40, lift=0.06):
    """points of an inward log-ish spiral over a radial surface"""
    cx, cy, cz = center
    P = []
    for i in range(n):
        t = i / (n - 1)
        r = r1 + (r0 - r1) * t
        a = phase + turns * 2 * math.pi * t
        P.append((cx + math.cos(a) * r, cy + math.sin(a) * r, cz + zfun(r, a) + lift))
    return P
