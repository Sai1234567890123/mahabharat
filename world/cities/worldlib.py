"""Procedural world-building helpers for the Mahabharat cities (headless Blender 5.x).

Extends the Hastinapur kit idea: every piece is a bmesh built from simple
primitives, stored as one shared mesh, and placed as linked duplicates so a
whole city stays light on memory. The same meshes are exported as FBX kit
pieces and a layout.json is written for the Unreal assembly script.
"""
import json
import math
import os
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

SLOTS = [
    "MAT_Marble", "MAT_Sandstone", "MAT_Gold", "MAT_Malachite", "MAT_Saffron", "MAT_Red",
    "MAT_Wood", "MAT_Bronze", "MAT_Water", "MAT_Foliage", "MAT_Bark", "MAT_Moss", "MAT_Ground",
    "MAT_Grass", "MAT_Blue",
]
(MARBLE, SAND, GOLD, MALA, SAFF, RED, WOOD, BRONZE, WATER,
 FOLIAGE, BARK, MOSS, GROUND, GRASS, BLUE) = range(len(SLOTS))

# base colour, roughness, metallic, variation strength, bump strength
LOOK = {
    "MAT_Marble": ((0.88, 0.83, 0.74), 0.32, 0.0, 0.06, 0.05),
    "MAT_Sandstone": ((0.62, 0.45, 0.30), 0.85, 0.0, 0.18, 0.25),
    "MAT_Gold": ((1.0, 0.55, 0.12), 0.38, 1.0, 0.08, 0.02),
    "MAT_Malachite": ((0.03, 0.26, 0.13), 0.15, 0.0, 0.25, 0.02),
    "MAT_Saffron": ((0.92, 0.40, 0.05), 0.7, 0.0, 0.1, 0.05),
    "MAT_Red": ((0.50, 0.06, 0.04), 0.7, 0.0, 0.1, 0.05),
    "MAT_Wood": ((0.24, 0.13, 0.06), 0.7, 0.0, 0.2, 0.2),
    "MAT_Bronze": ((0.45, 0.30, 0.15), 0.35, 1.0, 0.1, 0.05),
    "MAT_Water": ((0.0, 0.34, 0.36), 0.06, 0.0, 0.0, 0.0),
    "MAT_Foliage": ((0.07, 0.20, 0.04), 0.6, 0.0, 0.35, 0.4),
    "MAT_Bark": ((0.16, 0.10, 0.06), 0.9, 0.0, 0.25, 0.5),
    "MAT_Moss": ((0.30, 0.33, 0.20), 0.9, 0.0, 0.3, 0.4),
    "MAT_Ground": ((0.42, 0.33, 0.22), 0.95, 0.0, 0.25, 0.3),
    "MAT_Grass": ((0.13, 0.25, 0.06), 0.9, 0.0, 0.3, 0.3),
    "MAT_Blue": ((0.05, 0.16, 0.45), 0.5, 0.0, 0.1, 0.05),
}


class Kit:
    """One kit piece under construction."""

    def __init__(self):
        self.bm = bmesh.new()
        self.open_surface = False

    def _paint(self, verts, m):
        faces = set()
        for v in verts:
            faces.update(v.link_faces)
        for f in faces:
            f.material_index = m

    def box(self, c, s, m=MARBLE, rz=0.0):
        mat = Matrix.Translation(c) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Diagonal((s[0], s[1], s[2], 1))
        self._paint(bmesh.ops.create_cube(self.bm, size=1, matrix=mat)["verts"], m)

    def cyl(self, c, r1, r2, length, m=MARBLE, seg=16, rot=None):
        mat = Matrix.Translation(c) @ (rot or Matrix.Identity(4))
        res = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=length, matrix=mat)
        self._paint(res["verts"], m)

    def lathe(self, prof, c, m=MARBLE, seg=24, flute=0.0, nflute=0):
        rings = []
        for r, z in prof:
            ring = []
            for i in range(seg):
                a = 2 * math.pi * i / seg
                k = 1 + flute * math.cos(a * nflute) if nflute else 1
                ring.append(self.bm.verts.new((c[0] + r * k * math.cos(a), c[1] + r * k * math.sin(a), c[2] + z)))
            rings.append(ring)
        for a, b in zip(rings, rings[1:]):
            for i in range(seg):
                j = (i + 1) % seg
                self.bm.faces.new((a[i], a[j], b[j], b[i])).material_index = m
        self.bm.faces.new(rings[-1]).material_index = m
        self.bm.faces.new(list(reversed(rings[0]))).material_index = m

    def blob(self, c, r, m=FOLIAGE, sub=2, jitter=0.25, squash=1.0, rng=None):
        rng = rng or random
        mat = Matrix.Translation(c) @ Matrix.Diagonal((r, r, r * squash, 1))
        res = bmesh.ops.create_icosphere(self.bm, subdivisions=sub, radius=1.0, matrix=mat)
        for v in res["verts"]:
            d = v.co - Vector(c)
            v.co = Vector(c) + d * (1 + rng.uniform(-jitter, jitter))
        self._paint(res["verts"], m)

    def limb(self, a, b, r1, r2, m=BARK, seg=8):
        a, b = Vector(a), Vector(b)
        d = b - a
        rot = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        self.cyl((a + b) / 2, r1, r2, d.length, m, seg, rot)

    # ---------- architecture ----------
    def kalash(self, x, y, z, s=1.0, m=GOLD):
        p = [(0.35, 0), (0.15, 0.2), (0.45, 0.55), (0.5, 0.8), (0.25, 1.15), (0.12, 1.3), (0.28, 1.5), (0.06, 2.4), (0.01, 2.6)]
        self.lathe([(r * s, h * s) for r, h in p], (x, y, z), m, 16)

    def amalaka(self, x, y, z, r, m):
        p = [(0.3, 0), (0.9, 0.08), (1.0, 0.2), (0.9, 0.32), (0.3, 0.4)]
        self.lathe([(a * r, b * r) for a, b in p], (x, y, z), m, 32, 0.06, 16)

    def shikhara(self, x, y, z, w, h, m=SAND, tiers=10, cap=GOLD, ratha=True, minis=True):
        """Nagara-style curvilinear tower on a square plan, with ratha projections."""
        th = h / tiers
        for i in range(tiers):
            t = i / tiers
            s = w * (1 - 0.74 * t ** 1.45)
            zz = z + i * th
            self.box((x, y, zz + th * 0.42), (s, s, th * 0.84), m)
            self.box((x, y, zz + th * 0.9), (s * 1.07, s * 1.07, th * 0.2), m)
            if ratha:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    p = (x + dx * s * 0.5, y + dy * s * 0.5, zz + th * 0.45)
                    sz = (s * 0.14, s * 0.38, th * 0.78) if dx else (s * 0.38, s * 0.14, th * 0.78)
                    self.box(p, sz, m)
            if minis and i % 3 == 1 and i < tiers - 2:
                for dx in (-1, 1):
                    for dy in (-1, 1):
                        self.lathe([(s * 0.12, 0), (s * 0.1, th * 0.6), (s * 0.02, th * 1.3)], (x + dx * s * 0.42, y + dy * s * 0.42, zz + th), m, 8)
        top = z + h
        s = w * 0.26
        self.box((x, y, top + 0.1 * s), (s, s, 0.2 * s), m)
        self.amalaka(x, y, top + 0.2 * s, s * 0.75, m)
        self.kalash(x, y, top + 0.5 * s, max(0.4, s * 0.45), cap)

    def gopuram(self, x, y, z, w, d, h, m=MARBLE, tiers=8, trim=GOLD):
        """Tall stepped rectangular gateway tower with niches and a barrel-vault crown."""
        base_h = h * 0.22
        self.box((x, y, z + base_h / 2), (w, d, base_h), m)
        self.box((x, y - d / 2, z + base_h * 0.32), (w * 0.22, 0.6, base_h * 0.64), WOOD)
        for k in range(2):
            self.box((x, y, z + base_h * (0.5 + 0.5 * k)), (w * 1.04, d * 1.04, base_h * 0.06), trim)
        th = (h - base_h) / tiers
        for i in range(tiers):
            t = i / tiers
            sw = w * (1 - 0.58 * t)
            sd = d * (1 - 0.45 * t)
            zz = z + base_h + i * th
            self.box((x, y, zz + th * 0.4), (sw, sd, th * 0.8), m)
            self.box((x, y, zz + th * 0.88), (sw * 1.05, sd * 1.06, th * 0.18), m)
            n = max(2, int(sw / (th * 1.4)))
            for j in range(n):
                px = x - sw / 2 + (j + 0.5) * sw / n
                for sy in (-1, 1):
                    self.box((px, y + sy * sd / 2, zz + th * 0.4), (sw / n * 0.55, 0.5, th * 0.6), m)
                    if j % 2 == 0:
                        self.box((px, y + sy * (sd / 2 + 0.2), zz + th * 0.4), (sw / n * 0.3, 0.3, th * 0.4), SAND if m == MARBLE else MARBLE)
        top = z + h
        sw, sd = w * 0.42, d * 0.55
        self.cyl((x, y, top + sd * 0.05), sd * 0.42, sd * 0.42, sw, m, 20, Matrix.Rotation(math.pi / 2, 4, "Y"))
        for j in range(5):
            self.kalash(x - sw * 0.4 + j * sw * 0.2, y, top + sd * 0.42, max(0.4, sd * 0.09), trim)

    def wall(self, a, b, h, t, m=SAND, merlon=2.2):
        a, b = Vector(a), Vector(b)
        d = b - a
        L = d.length
        rz = math.atan2(d.y, d.x)
        c = (a + b) / 2
        self.box((c.x, c.y, h / 2), (L, t, h), m, rz)
        self.box((c.x, c.y, h * 0.62), (L, t * 1.08, 0.5), m, rz)
        n = int(L / merlon)
        u = d.normalized()
        for i in range(n):
            if i % 2:
                continue
            p = a + u * (i + 0.5) * merlon
            self.box((p.x, p.y, h + 0.8), (merlon * 0.9, t, 1.6), m, rz)

    def bastion(self, x, y, r, h, m=SAND):
        self.lathe([(r * 1.12, 0), (r, h * 0.9), (r * 1.06, h * 0.93), (r * 1.06, h)], (x, y, 0), m, 32)
        n = max(8, int(2 * math.pi * r / 2.4))
        for i in range(0, n, 2):
            a = 2 * math.pi * i / n
            self.box((x + r * math.cos(a), y + r * math.sin(a), h + 0.8), (1.6, 1.0, 1.6), m, a + math.pi / 2)

    def torana(self, x, y, z, span, h, m=SAND, beams=3, depth=1.6):
        pw = span * 0.09
        for sx in (-1, 1):
            px = x + sx * span / 2
            self.box((px, y, z + 0.6), (pw * 1.6, depth * 1.4, 1.2), m)
            self.box((px, y, z + h * 0.5), (pw, depth, h), m)
            for k in range(3):
                self.box((px, y, z + h * (0.3 + 0.25 * k)), (pw * 1.2, depth * 1.12, h * 0.025), m)
            self.box((px, y, z + h * 0.97), (pw * 1.5, depth * 1.3, h * 0.05), m)
        for k in range(beams):
            bz = z + h * (0.82 + 0.12 * k)
            L = span * (1.32 - 0.06 * k)
            self.box((x, y, bz), (L, depth * 0.8, h * 0.06), m)
            for sx in (-1, 1):
                self.box((x + sx * L / 2, y, bz), (h * 0.08, depth * 0.95, h * 0.09), m)
            if k < beams - 1:
                for j in range(1, 5):
                    self.box((x - span / 2 + j * span / 5, y, bz + h * 0.06), (pw * 0.35, depth * 0.5, h * 0.06), m)

    def column(self, x, y, z, h, r=0.6, shaft=MARBLE, trim=GOLD):
        self.box((x, y, z + 0.4), (r * 3, r * 3, 0.8), shaft)
        self.lathe([(r * 1.3, 0), (r * 1.1, 0.4), (r, 0.6)], (x, y, z + 0.8), trim, 16)
        self.lathe([(r, 0), (r * 0.86, h)], (x, y, z + 1.4), shaft, 24, 0.04, 12)
        t = z + 1.4 + h
        self.lathe([(r * 0.86, 0), (r * 1.0, 0.2), (r * 1.4, 0.7), (r * 1.6, 1.0)], (x, y, t), trim, 20)
        self.box((x, y, t + 1.2), (r * 3.4, r * 3.4, 0.4), shaft)

    def dome(self, x, y, z, r, m=GOLD, ribs=12):
        p = [(1.0, 0), (1.12, 0.18), (1.16, 0.34), (1.1, 0.52), (0.9, 0.75), (0.62, 0.98), (0.34, 1.2), (0.14, 1.36), (0.05, 1.46)]
        self.lathe([(a * r, b * r) for a, b in p], (x, y, z), m, ribs * 4, 0.022, ribs)
        self.kalash(x, y, z + 1.42 * r, max(0.4, r * 0.14))

    def balustrade(self, a, b, z, h=1.1, m=MARBLE, step=0.45):
        a, b = Vector(a), Vector(b)
        d = b - a
        rz = math.atan2(d.y, d.x)
        c = (a + b) / 2
        self.box((c.x, c.y, z + 0.1), (d.length, 0.5, 0.2), m, rz)
        self.box((c.x, c.y, z + h), (d.length, 0.55, 0.18), m, rz)
        n = int(d.length / step)
        u = d.normalized()
        for i in range(n):
            p = a + u * (i + 0.5) * step
            self.lathe([(0.1, 0), (0.15, h * 0.3), (0.08, h * 0.55), (0.12, h * 0.8), (0.09, h - 0.2)], (p.x, p.y, z + 0.2), m, 8)

    def stairs(self, x, y, z, w, n, rise=0.3, run=0.45, m=MARBLE, sy=-1):
        for i in range(n):
            self.box((x, y + sy * (n - i - 0.5) * run, z + (i + 0.5) * rise), (w, run, rise), m)

    def house(self, x, y, w, d, h, m=MARBLE, rng=None, roof_m=None, trim=GOLD):
        rng = rng or random
        self.box((x, y, h / 2), (w, d, h), m)
        self.box((x, y, h + 0.25), (w * 1.04, d * 1.04, 0.5), m)
        floors = max(1, int(h / 3.6))
        for f in range(floors):
            fz = (f + 0.55) * h / floors
            nwin = max(1, int(w / 3))
            for j in range(nwin):
                px = x - w / 2 + (j + 0.5) * w / nwin
                self.box((px, y - d / 2 - 0.05, fz), (min(1.2, w / nwin * 0.5), 0.2, h / floors * 0.45), WOOD)
        r = rng.random()
        if r < 0.25:
            self.dome(x, y, h + 0.5, min(w, d) * 0.3, roof_m if roof_m is not None else trim, 8)
        elif r < 0.45:
            for sx in (-1, 1):
                self.lathe([(0.9, 0), (0.9, 2.2), (1.2, 2.4), (0.05, 3.6)], (x + sx * w * 0.35, y - d * 0.35, h + 0.5), roof_m if roof_m is not None else trim, 8)
        elif r < 0.6:
            self.box((x, y, h + 1.5), (w * 0.5, d * 0.5, 2.5), m)

    def terrain(self, size, res, fn, m=GROUND):
        n = res
        verts = []
        for j in range(n + 1):
            row = []
            for i in range(n + 1):
                x = -size / 2 + size * i / n
                y = -size / 2 + size * j / n
                row.append(self.bm.verts.new((x, y, fn(x, y))))
            verts.append(row)
        for j in range(n):
            for i in range(n):
                self.bm.faces.new((verts[j][i], verts[j][i + 1], verts[j + 1][i + 1], verts[j + 1][i])).material_index = m
        self.open_surface = True  # keep upward winding; recalc can flip open sheets

    def plane(self, c, sx, sy, m=WATER):
        vs = [self.bm.verts.new((c[0] + a * sx / 2, c[1] + b * sy / 2, c[2])) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        self.bm.faces.new(vs).material_index = m


def tree(k, x, y, z, h, rng, spread=1.0, m=FOLIAGE, banyan=False):
    """Broadleaf tree: tapered trunk, a few limbs, clumped foliage blobs."""
    tr = h * 0.045 * (1.6 if banyan else 1.0)
    top = Vector((x, y, z + h * 0.5))
    k.limb((x, y, z - 0.5), top, tr, tr * 0.7)
    tips = []
    nl = 6 if banyan else 4
    for i in range(nl):
        a = 2 * math.pi * i / nl + rng.uniform(-0.4, 0.4)
        L = h * rng.uniform(0.3, 0.45) * spread
        tip = top + Vector((math.cos(a) * L, math.sin(a) * L, h * rng.uniform(0.15, 0.35)))
        k.limb(top, tip, tr * 0.6, tr * 0.25)
        tips.append(tip)
        if banyan:
            for _ in range(3):
                hx = top + (tip - top) * rng.uniform(0.3, 0.9)
                k.limb(hx, (hx.x, hx.y, z - 0.3), 0.05, 0.08, BARK, 5)
    for t in tips:
        for _ in range(4):
            c = t + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.3, 0.6))) * h * 0.13
            k.blob(c, h * rng.uniform(0.13, 0.2) * spread, m, 2, 0.28, 0.7, rng)
    k.blob(top + Vector((0, 0, h * 0.42)), h * 0.24 * spread, m, 2, 0.25, 0.65, rng)


# ---------- scene plumbing ----------

def materials(haze_rgb=(0.75, 0.82, 0.9), haze_dist=2500.0, haze_max=0.85, haze_strength=0.25, water_rgb=None):
    """Render materials with procedural variation and distance haze (aerial perspective)."""
    out = {}
    for name, (rgb, rough, metal, var, bump) in LOOK.items():
        mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
        mat.diffuse_color = (*rgb, 1)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        N, L = nt.nodes, nt.links
        o = N.new("ShaderNodeOutputMaterial")
        p = N.new("ShaderNodeBsdfPrincipled")
        p.inputs["Roughness"].default_value = rough
        p.inputs["Metallic"].default_value = metal
        tc = N.new("ShaderNodeTexCoord")
        noise = N.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 0.35 if name not in ("MAT_Foliage", "MAT_Grass") else 1.2
        noise.inputs["Detail"].default_value = 6
        L.new(tc.outputs["Object"], noise.inputs["Vector"])
        ramp = N.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = (*[c * (1 - var) for c in rgb], 1)
        ramp.color_ramp.elements[1].color = (*[min(1, c * (1 + var)) for c in rgb], 1)
        L.new(noise.outputs["Fac"], ramp.inputs["Fac"])
        L.new(ramp.outputs["Color"], p.inputs["Base Color"])
        if name == "MAT_Water":
            p.inputs["IOR"].default_value = 1.12
            p.inputs["Base Color"].default_value = (*(water_rgb or rgb), 1)
            for l in list(L):
                if l.to_socket == p.inputs["Base Color"]:
                    L.remove(l)
            wn = N.new("ShaderNodeTexNoise")
            wn.inputs["Scale"].default_value = 0.6
            wn.inputs["Detail"].default_value = 8
            L.new(tc.outputs["Object"], wn.inputs["Vector"])
            bmp = N.new("ShaderNodeBump")
            bmp.inputs["Strength"].default_value = 0.12
            L.new(wn.outputs["Fac"], bmp.inputs["Height"])
            L.new(bmp.outputs["Normal"], p.inputs["Normal"])
        elif bump > 0:
            bn = N.new("ShaderNodeTexNoise")
            bn.inputs["Scale"].default_value = 3.0
            bn.inputs["Detail"].default_value = 8
            L.new(tc.outputs["Object"], bn.inputs["Vector"])
            bmp = N.new("ShaderNodeBump")
            bmp.inputs["Strength"].default_value = bump
            L.new(bn.outputs["Fac"], bmp.inputs["Height"])
            L.new(bmp.outputs["Normal"], p.inputs["Normal"])
        if name in ("MAT_Foliage", "MAT_Grass"):
            try:
                p.inputs["Subsurface Weight"].default_value = 0.15
            except KeyError:
                pass
        # aerial perspective: mix toward haze colour with camera distance
        cam = N.new("ShaderNodeCameraData")
        m1 = N.new("ShaderNodeMath"); m1.operation = "DIVIDE"; m1.inputs[1].default_value = -haze_dist
        L.new(cam.outputs["View Distance"], m1.inputs[0])
        m2 = N.new("ShaderNodeMath"); m2.operation = "EXPONENT"
        L.new(m1.outputs[0], m2.inputs[0])
        m3 = N.new("ShaderNodeMath"); m3.operation = "SUBTRACT"; m3.inputs[0].default_value = 1.0
        L.new(m2.outputs[0], m3.inputs[1])
        m4 = N.new("ShaderNodeMath"); m4.operation = "MULTIPLY"; m4.inputs[1].default_value = haze_max
        L.new(m3.outputs[0], m4.inputs[0])
        em = N.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (*haze_rgb, 1)
        em.inputs["Strength"].default_value = haze_strength
        mix = N.new("ShaderNodeMixShader")
        L.new(m4.outputs[0], mix.inputs["Fac"])
        L.new(p.outputs["BSDF"], mix.inputs[1])
        L.new(em.outputs["Emission"], mix.inputs[2])
        L.new(mix.outputs["Shader"], o.inputs["Surface"])
        out[name] = mat
    return out


class World:
    """Holds kit meshes and their placements for one city."""

    exposure = 0.0

    def __init__(self, name, seed=7):
        self.name = name
        self.rng = random.Random(seed)
        self.meshes = {}
        self.layout = []
        self.mats = None
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(self.col)

    def piece(self, name, kit):
        me = bpy.data.meshes.new(name)
        if not kit.open_surface:
            bmesh.ops.recalc_face_normals(kit.bm, faces=kit.bm.faces)
        kit.bm.to_mesh(me)
        kit.bm.free()
        for s in SLOTS:
            me.materials.append(bpy.data.materials.get(s) or bpy.data.materials.new(s))
        for poly in me.polygons:
            poly.use_smooth = False
        self.meshes[name] = me
        return me

    def put(self, name, x=0.0, y=0.0, z=0.0, yaw=0.0, s=1.0):
        me = self.meshes[name]
        ob = bpy.data.objects.new(f"{name}.{len(self.layout):04d}", me)
        ob.location = (x, y, z)
        ob.rotation_euler = (0, 0, math.radians(yaw))
        ob.scale = (s, s, s)
        self.col.objects.link(ob)
        self.layout.append({"piece": name, "x": round(x, 2), "y": round(y, 2), "z": round(z, 2), "yaw": round(yaw, 2), "s": round(s, 3)})
        return ob

    def sky(self, sun_elev, sun_azim, zenith=(0.12, 0.30, 0.75), horizon=(0.62, 0.75, 0.9), glow=(1.0, 0.8, 0.5),
            glow_power=24.0, glow_strength=1.0, disc=False, disc_strength=40.0, ground=(0.25, 0.22, 0.18),
            sun_strength=3.0, sun_rgb=(1.0, 0.93, 0.82), curve=0.45):
        """Art-directed painted sky: zenith/horizon gradient, sun glow and optional sun disc, plus a matching sun lamp."""
        el, az = math.radians(sun_elev), math.radians(sun_azim)
        spos = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
        self.sun_vec = spos
        w = bpy.data.worlds.new("Sky")
        bpy.context.scene.world = w
        w.use_nodes = True
        N, L = w.node_tree.nodes, w.node_tree.links
        N.clear()
        o = N.new("ShaderNodeOutputWorld")
        bg = N.new("ShaderNodeBackground")
        tc = N.new("ShaderNodeTexCoord")
        nrm = N.new("ShaderNodeVectorMath"); nrm.operation = "NORMALIZE"
        L.new(tc.outputs["Generated"], nrm.inputs[0])
        sep = N.new("ShaderNodeSeparateXYZ")
        L.new(nrm.outputs["Vector"], sep.inputs[0])
        up = N.new("ShaderNodeMath"); up.operation = "MAXIMUM"; up.inputs[1].default_value = 0.0
        L.new(sep.outputs["Z"], up.inputs[0])
        pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = curve
        L.new(up.outputs[0], pw.inputs[0])
        grad = N.new("ShaderNodeMix"); grad.data_type = "RGBA"
        grad.inputs[6].default_value = (*horizon, 1)
        grad.inputs[7].default_value = (*zenith, 1)
        L.new(pw.outputs[0], grad.inputs[0])
        # below horizon: blend to ground colour
        below = N.new("ShaderNodeMath"); below.operation = "LESS_THAN"; below.inputs[1].default_value = -0.02
        L.new(sep.outputs["Z"], below.inputs[0])
        gmix = N.new("ShaderNodeMix"); gmix.data_type = "RGBA"
        L.new(below.outputs[0], gmix.inputs[0])
        L.new(grad.outputs[2], gmix.inputs[6])
        gmix.inputs[7].default_value = (*ground, 1)
        # sun glow and disc
        dot = N.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"
        L.new(nrm.outputs["Vector"], dot.inputs[0])
        dot.inputs[1].default_value = spos
        dpos = N.new("ShaderNodeMath"); dpos.operation = "MAXIMUM"; dpos.inputs[1].default_value = 0.0
        L.new(dot.outputs["Value"], dpos.inputs[0])
        gp = N.new("ShaderNodeMath"); gp.operation = "POWER"; gp.inputs[1].default_value = glow_power
        L.new(dpos.outputs[0], gp.inputs[0])
        gs = N.new("ShaderNodeMath"); gs.operation = "MULTIPLY"; gs.inputs[1].default_value = glow_strength
        L.new(gp.outputs[0], gs.inputs[0])
        total = gs
        if disc:
            dp = N.new("ShaderNodeMath"); dp.operation = "POWER"; dp.inputs[1].default_value = 6000.0
            L.new(dpos.outputs[0], dp.inputs[0])
            ds = N.new("ShaderNodeMath"); ds.operation = "MULTIPLY"; ds.inputs[1].default_value = disc_strength
            L.new(dp.outputs[0], ds.inputs[0])
            add = N.new("ShaderNodeMath"); add.operation = "ADD"
            L.new(gs.outputs[0], add.inputs[0]); L.new(ds.outputs[0], add.inputs[1])
            total = add
        gcol = N.new("ShaderNodeMix"); gcol.data_type = "RGBA"; gcol.blend_type = "ADD"
        gcol.inputs[0].default_value = 1.0
        L.new(gmix.outputs[2], gcol.inputs[6])
        sc = N.new("ShaderNodeMix"); sc.data_type = "RGBA"; sc.blend_type = "MULTIPLY"
        sc.inputs[0].default_value = 1.0
        sc.inputs[7].default_value = (*glow, 1)
        L.new(total.outputs[0], sc.inputs[6])
        L.new(sc.outputs[2], gcol.inputs[7])
        L.new(gcol.outputs[2], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = 1.0
        L.new(bg.outputs["Background"], o.inputs["Surface"])
        sun = bpy.data.lights.new("Sun", "SUN")
        sun.energy = sun_strength
        sun.color = sun_rgb
        sun.angle = math.radians(1.5)
        so = bpy.data.objects.new("Sun", sun)
        so.rotation_euler = (-spos).to_track_quat("-Z", "Y").to_euler()
        bpy.context.scene.collection.objects.link(so)
        return "painted"

    def camera(self, loc, target, lens=28, shift_y=0.0):
        cd = bpy.data.cameras.new("Cam")
        cd.lens = lens
        cd.clip_end = 20000
        cd.shift_y = shift_y
        co = bpy.data.objects.new("Cam", cd)
        co.location = loc
        d = Vector(target) - Vector(loc)
        co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        bpy.context.scene.collection.objects.link(co)
        bpy.context.scene.camera = co
        return co

    def render(self, path, w=1920, h=1080, samples=96, pct=100):
        sc = bpy.context.scene
        sc.render.engine = "CYCLES"
        prefs = bpy.context.preferences.addons["cycles"].preferences
        dev = "CPU"
        for t in ("OPTIX", "CUDA"):
            try:
                prefs.compute_device_type = t
                prefs.get_devices()
                if any(d.type == t for d in prefs.devices):
                    for d in prefs.devices:
                        d.use = d.type == t
                    dev = t
                    break
            except TypeError:
                continue
        sc.cycles.device = "GPU" if dev != "CPU" else "CPU"
        sc.cycles.samples = samples
        sc.cycles.use_adaptive_sampling = True
        sc.cycles.use_denoising = True
        sc.cycles.max_bounces = 6
        sc.render.resolution_x, sc.render.resolution_y = w, h
        sc.render.resolution_percentage = pct
        try:
            sc.view_settings.view_transform = "Standard"
            sc.view_settings.look = "Medium High Contrast"
        except TypeError:
            pass
        sc.view_settings.exposure = self.exposure
        sc.render.filepath = path
        sc.render.image_settings.file_format = "PNG"
        bpy.ops.render.render(write_still=True)
        return dev

    def save(self, outdir):
        os.makedirs(outdir, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(outdir, f"{self.name}.blend"), compress=True)

    def export_kit(self, outdir):
        """One FBX per kit piece plus manifest.json and layout.json for Unreal."""
        kd = os.path.join(outdir, "kit")
        os.makedirs(kd, exist_ok=True)
        rows = []
        for name, me in self.meshes.items():
            ob = bpy.data.objects.new(f"SM_{name}", me)
            bpy.context.scene.collection.objects.link(ob)
            for o in bpy.context.view_layer.objects:
                o.select_set(False)
            ob.select_set(True)
            bpy.context.view_layer.objects.active = ob
            path = os.path.join(kd, f"SM_{self.name}_{name}.fbx")
            with bpy.context.temp_override(selected_objects=[ob], active_object=ob, object=ob):
                bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                                         apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Y", axis_up="Z", mesh_smooth_type="FACE")
            dims = ob.dimensions
            rows.append({"name": name, "fbx": os.path.basename(path), "w": round(dims.x, 1), "d": round(dims.y, 1), "h": round(dims.z, 1),
                         "tris": sum(len(p.vertices) - 2 for p in me.polygons)})
            bpy.data.objects.remove(ob)
        json.dump(rows, open(os.path.join(kd, "manifest.json"), "w"), indent=1)
        json.dump(self.layout, open(os.path.join(outdir, "layout.json"), "w"))
        cam = bpy.context.scene.camera
        scene = {"world": self.name, "exposure": self.exposure}
        if cam:
            fwd = cam.matrix_world.to_3x3() @ Vector((0, 0, -1))
            scene["camera"] = {"loc": list(cam.location), "fwd": list(fwd), "lens": cam.data.lens}
        if getattr(self, "sun_vec", None) is not None:
            sun = bpy.data.lights.get("Sun")
            scene["sun"] = {"dir_to_sun": list(self.sun_vec), "rgb": list(sun.color) if sun else [1, 1, 1],
                            "energy": sun.energy if sun else 3.0}
        json.dump(scene, open(os.path.join(outdir, "scene.json"), "w"), indent=1)
        return rows