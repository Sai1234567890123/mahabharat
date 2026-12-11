"""Shared helpers for the unbuilt-world blockouts (Mathura, Panchala).

Builds on world/cities/worldlib.py (imported read-only): the Kit bmesh builder,
tree() and the painted-sky node set-up are reused; this module adds extra
material slots (silks, plaster, earth, marigold, enamel, mirror pool), open
revolve/arc helpers, ellipsoids, canopies, garlands, flags, a re-callable
sky + sun, CPU render with fixed threads, a numpy "painted" post pass, and
world_index.json / layout.json writers.

Import order matters with the PyPI bpy module: bpy before bmesh/worldlib.
"""
import json
import math
import os
import random
import sys
import time

import bpy  # noqa: F401  (registers bmesh/mathutils for the PyPI module)
import bmesh
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
CITIES = os.path.normpath(os.path.join(HERE, "..", "..", "cities"))
sys.path.insert(0, CITIES)
import worldlib as wl  # noqa: E402  (read-only reuse)
from worldlib import Kit, tree  # noqa: E402,F401

# ---------------------------------------------------------------- material slots
SLOTS = list(wl.SLOTS) + [
    "MAT_Plaster", "MAT_Terracotta", "MAT_SilkRed", "MAT_SilkSaffron", "MAT_SilkGreen",
    "MAT_SilkBlue", "MAT_SilkWhite", "MAT_Marigold", "MAT_Enamel", "MAT_Earth", "MAT_Pool",
    "MAT_Thatch", "MAT_Shadow", "MAT_Kadamba", "MAT_Reed", "MAT_SilkPink",
]
(MARBLE, SAND, GOLD, MALA, SAFF, RED, WOOD, BRONZE, WATER, FOLIAGE, BARK, MOSS, GROUND, GRASS, BLUE,
 PLASTER, TERRA, SRED, SSAFF, SGREEN, SBLUE, SWHITE, MARI, ENAMEL, EARTH, POOL, THATCH, SHADOW,
 KADAMBA, REED, SPINK) = range(len(SLOTS))

LOOK = dict(wl.LOOK)
LOOK.update({
    "MAT_Sandstone": ((0.60, 0.38, 0.24), 0.85, 0.0, 0.16, 0.25),   # Kuru red-buff
    "MAT_Plaster": ((0.86, 0.82, 0.72), 0.9, 0.0, 0.05, 0.08),      # white lime plaster
    "MAT_Terracotta": ((0.58, 0.25, 0.12), 0.85, 0.0, 0.15, 0.2),
    "MAT_SilkRed": ((0.60, 0.05, 0.05), 0.6, 0.0, 0.08, 0.02),
    "MAT_SilkSaffron": ((0.95, 0.50, 0.10), 0.6, 0.0, 0.08, 0.02),
    "MAT_SilkGreen": ((0.08, 0.32, 0.18), 0.6, 0.0, 0.08, 0.02),
    "MAT_SilkBlue": ((0.07, 0.14, 0.45), 0.6, 0.0, 0.08, 0.02),
    "MAT_SilkWhite": ((0.92, 0.88, 0.80), 0.7, 0.0, 0.05, 0.02),
    "MAT_Marigold": ((1.0, 0.42, 0.02), 0.7, 0.0, 0.2, 0.3),
    "MAT_Enamel": ((0.03, 0.025, 0.02), 0.3, 0.0, 0.05, 0.02),       # black enamel #14110E
    "MAT_Earth": ((0.52, 0.36, 0.22), 0.97, 0.0, 0.2, 0.35),        # wrestling-pit earth
    "MAT_Pool": ((0.01, 0.05, 0.06), 0.0, 0.0, 0.0, 0.0),           # mirror pool
    "MAT_Thatch": ((0.55, 0.42, 0.22), 0.95, 0.0, 0.2, 0.4),
    "MAT_Shadow": ((0.02, 0.015, 0.012), 0.95, 0.0, 0.0, 0.0),      # door/arch voids
    "MAT_Kadamba": ((0.10, 0.24, 0.05), 0.65, 0.0, 0.3, 0.4),
    "MAT_Reed": ((0.45, 0.42, 0.20), 0.9, 0.0, 0.3, 0.3),
    "MAT_SilkPink": ((0.85, 0.25, 0.35), 0.6, 0.0, 0.08, 0.02),
})

SMOOTH_SLOTS = ("MAT_Foliage", "MAT_Kadamba", "MAT_Marigold", "MAT_Gold", "MAT_Bark")
SUN_GOLD = (1.0, 0.62, 0.30)      # ~#FFC27A warm gold key (linear, slightly lifted)
SHADOW_BLUE = (0.05, 0.10, 0.24)  # ~#3E5A86 cool blue shadow (linear)


def materials(haze_rgb=(0.80, 0.78, 0.80), haze_dist=900.0, haze_max=0.7, haze_strength=1.0, pool_rough=0.02):
    """Principled materials with noise variation, bump and camera-distance haze (painted aerial perspective)."""
    out = {}
    for name in SLOTS:
        rgb, rough, metal, var, bump = LOOK[name]
        mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
        mat.diffuse_color = (*rgb, 1)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        N, L = nt.nodes, nt.links
        o = N.new("ShaderNodeOutputMaterial")
        p = N.new("ShaderNodeBsdfPrincipled")
        p.inputs["Roughness"].default_value = pool_rough if name == "MAT_Pool" else rough
        p.inputs["Metallic"].default_value = metal
        tc = N.new("ShaderNodeTexCoord")
        if var > 0:
            noise = N.new("ShaderNodeTexNoise")
            noise.inputs["Scale"].default_value = 1.2 if name in ("MAT_Foliage", "MAT_Grass", "MAT_Kadamba", "MAT_Reed") else 0.35
            noise.inputs["Detail"].default_value = 6
            L.new(tc.outputs["Object"], noise.inputs["Vector"])
            ramp = N.new("ShaderNodeValToRGB")
            ramp.color_ramp.elements[0].color = (*[c * (1 - var) for c in rgb], 1)
            ramp.color_ramp.elements[1].color = (*[min(1, c * (1 + var)) for c in rgb], 1)
            L.new(noise.outputs["Fac"], ramp.inputs["Fac"])
            L.new(ramp.outputs["Color"], p.inputs["Base Color"])
        else:
            p.inputs["Base Color"].default_value = (*rgb, 1)
        if name in ("MAT_Water", "MAT_Pool"):
            p.inputs["IOR"].default_value = 1.33
            wn = N.new("ShaderNodeTexNoise")
            wn.inputs["Scale"].default_value = 0.08 if name == "MAT_Water" else 2.0
            wn.inputs["Detail"].default_value = 6
            L.new(tc.outputs["Object"], wn.inputs["Vector"])
            bmp = N.new("ShaderNodeBump")
            bmp.inputs["Strength"].default_value = 0.08 if name == "MAT_Water" else 0.01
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
        if name in ("MAT_Foliage", "MAT_Grass", "MAT_Kadamba", "MAT_Reed") or name.startswith("MAT_Silk"):
            try:
                p.inputs["Subsurface Weight"].default_value = 0.12
            except KeyError:
                pass
        shader = p.outputs["BSDF"]
        if haze_max > 0:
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
            L.new(shader, mix.inputs[1])
            L.new(em.outputs["Emission"], mix.inputs[2])
            shader = mix.outputs["Shader"]
            mat["_haze_nodes"] = "|".join((m1.name, m4.name, em.name))
        L.new(shader, o.inputs["Surface"])
        out[name] = mat
    return out


def set_haze(haze_rgb, haze_dist, haze_max, haze_strength=1.0):
    """Retune the camera-distance haze on every material (per shot)."""
    for name in SLOTS:
        mat = bpy.data.materials.get(name)
        if not mat or "_haze_nodes" not in mat:
            continue
        n1, n4, ne = str(mat["_haze_nodes"]).split("|")
        nodes = mat.node_tree.nodes
        nodes[n1].inputs[1].default_value = -haze_dist
        nodes[n4].inputs[1].default_value = haze_max
        nodes[ne].inputs["Color"].default_value = (*haze_rgb, 1)
        nodes[ne].inputs["Strength"].default_value = haze_strength


# ---------------------------------------------------------------- extra kit shapes
def revolve(k, prof, c, m, seg=32, a0=0.0, a1=2 * math.pi, close_ends=True):
    """Revolve an (r, z) profile with NO top/bottom caps (stands, rings, basins).
    Partial arcs (a1-a0 < 2pi) get their end faces filled when close_ends."""
    full = abs(a1 - a0 - 2 * math.pi) < 1e-6
    n = seg if full else seg + 1
    rings = []
    for r, z in prof:
        ring = []
        for i in range(n):
            a = a0 + (a1 - a0) * i / seg
            ring.append(k.bm.verts.new((c[0] + r * math.cos(a), c[1] + r * math.sin(a), c[2] + z)))
        rings.append(ring)
    for ra, rb in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % n if full else i + 1
            k.bm.faces.new((ra[i], ra[j], rb[j], rb[i])).material_index = m
    if not full and close_ends and len(prof) > 2:
        f = k.bm.faces.new([r[0] for r in rings])
        f.material_index = m
        f = k.bm.faces.new([r[-1] for r in reversed(rings)])
        f.material_index = m


def ellip(k, c, rad, m, sub=2, rz=0.0, jitter=0.0, rng=None):
    rng = rng or random
    mat = Matrix.Translation(c) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Diagonal((rad[0], rad[1], rad[2], 1))
    res = bmesh.ops.create_icosphere(k.bm, subdivisions=sub, radius=1.0, matrix=mat)
    if jitter:
        for v in res["verts"]:
            d = v.co - Vector(c)
            v.co = Vector(c) + d * (1 + rng.uniform(-jitter, jitter))
    k._paint(res["verts"], m)


def pyramid(k, c, w, d, h, m, seg=4, rz=0.0):
    """Pyramidal (seg=4, w x d base) or conical canopy roof standing on c (base centre)."""
    if seg == 4:
        mat = (Matrix.Translation((c[0], c[1], c[2] + h / 2)) @ Matrix.Rotation(rz, 4, "Z")
               @ Matrix.Diagonal((w / math.sqrt(2), d / math.sqrt(2), 1, 1)) @ Matrix.Rotation(math.pi / 4, 4, "Z"))
        r = 1.0
    else:
        mat = Matrix.Translation((c[0], c[1], c[2] + h / 2)) @ Matrix.Rotation(rz, 4, "Z")
        r = w / 2
    res = bmesh.ops.create_cone(k.bm, cap_ends=True, segments=seg, radius1=r, radius2=0.0, depth=h, matrix=mat)
    k._paint(res["verts"], m)


def barrel(k, c, length, r, m, axis="X", seg=16):
    """Barrel-vault (chaitya) roof: a horizontal cylinder whose lower half sinks into the walls."""
    rot = Matrix.Rotation(math.pi / 2, 4, "Y") if axis == "X" else Matrix.Rotation(math.pi / 2, 4, "X")
    k.cyl(c, r, r, length, m, seg, rot)


def arch_void(k, c, w, h, depth, face_axis="Y", m=SHADOW):
    """Dark arched opening: rectangle plus a half-disc head (reads as an arch on a facade)."""
    if face_axis == "Y":
        k.box((c[0], c[1], c[2] + (h - w / 2) / 2), (w, depth, h - w / 2), m)
        k.cyl((c[0], c[1], c[2] + h - w / 2), w / 2, w / 2, depth, m, 12, Matrix.Rotation(math.pi / 2, 4, "X"))
    else:
        k.box((c[0], c[1], c[2] + (h - w / 2) / 2), (depth, w, h - w / 2), m)
        k.cyl((c[0], c[1], c[2] + h - w / 2), w / 2, w / 2, depth, m, 12, Matrix.Rotation(math.pi / 2, 4, "Y"))


def flag(k, x, y, z, h, m=SSAFF, pole=WOOD, size=1.0, yaw=0.0):
    k.cyl((x, y, z + h / 2), 0.06 * size, 0.05 * size, h, pole, 6)
    # swallow-tail pennant as two thin slanted boxes
    ca, sa = math.cos(yaw), math.sin(yaw)
    L = 1.8 * size
    k.box((x + ca * L / 2, y + sa * L / 2, z + h - 0.45 * size), (L, 0.03, 0.8 * size), m, yaw)
    k.box((x + ca * L * 0.95, y + sa * L * 0.95, z + h - 0.3 * size), (0.5 * size, 0.031, 0.4 * size), m, yaw)
    k.cyl((x, y, z + h + 0.12 * size), 0.12 * size, 0.0, 0.3 * size, GOLD, 6)


def garland(k, a, b, sag, m=MARI, beads=18, r=0.16, rng=None, alt=None, sub=1, alt_every=4):
    """Marigold garland swag between two points (catenary-ish)."""
    a, b = Vector(a), Vector(b)
    for i in range(beads + 1):
        t = i / beads
        p = a.lerp(b, t)
        p.z -= sag * 4 * t * (1 - t)
        mm = alt if (alt is not None and i % alt_every == alt_every // 2) else m
        mat = Matrix.Translation(p) @ Matrix.Diagonal((r, r, r * 1.2, 1))
        res = bmesh.ops.create_icosphere(k.bm, subdivisions=sub, radius=1.0, matrix=mat)
        k._paint(res["verts"], mm)


def chhatri(k, x, y, z, s=1.0, shaft=SAND, roof=SAND, trim=GOLD, base=True):
    """Open pavilion: plinth, four pillars, eave slab, ribbed dome and kalash."""
    if base:
        k.box((x, y, z + 0.3 * s), (3.6 * s, 3.6 * s, 0.6 * s), shaft)
    for dx in (-1, 1):
        for dy in (-1, 1):
            k.box((x + dx * 1.3 * s, y + dy * 1.3 * s, z + 0.6 * s + 1.3 * s), (0.32 * s, 0.32 * s, 2.6 * s), shaft)
    k.box((x, y, z + 3.35 * s), (3.9 * s, 3.9 * s, 0.3 * s), shaft)
    k.box((x, y, z + 3.6 * s), (3.3 * s, 3.3 * s, 0.25 * s), roof)
    prof = [(1.5, 0), (1.62, 0.25), (1.55, 0.7), (1.25, 1.15), (0.75, 1.5), (0.25, 1.72), (0.05, 1.78)]
    k.lathe([(a * s, b * s) for a, b in prof], (x, y, z + 3.72 * s), roof, 24, 0.03, 8)
    k.kalash(x, y, z + 3.72 * s + 1.72 * s, 0.25 * s, trim)


def kadamba(k, x, y, z, h, rng, m=KADAMBA, flowers=MARI):
    """Kadamba: straight trunk, tiered near-spherical crown dotted with orange ball flowers."""
    tr = h * 0.04
    k.limb((x, y, z - 0.4), (x, y, z + h * 0.62), tr, tr * 0.6)
    for i in range(4):
        a = 2 * math.pi * i / 4 + rng.uniform(-0.3, 0.3)
        p0 = Vector((x, y, z + h * (0.35 + 0.08 * i)))
        p1 = p0 + Vector((math.cos(a) * h * 0.22, math.sin(a) * h * 0.22, h * 0.12))
        k.limb(p0, p1, tr * 0.45, tr * 0.2)
    cz = z + h * 0.66
    R = h * 0.34
    ellip(k, (x, y, cz), (R, R, R * 0.82), m, 2, 0.0, 0.12, rng)
    for _ in range(7):
        a = rng.uniform(0, 2 * math.pi)
        e = rng.uniform(-0.4, 0.7)
        c = (x + math.cos(a) * R * 0.75, y + math.sin(a) * R * 0.75, cz + e * R * 0.7)
        ellip(k, c, (R * 0.42, R * 0.42, R * 0.36), m, 2, 0.0, 0.15, rng)
    for _ in range(26):
        a = rng.uniform(0, 2 * math.pi)
        e = rng.uniform(-0.3, 0.9)
        d = R * 1.02
        c = (x + math.cos(a) * d * math.cos(e * 0.8), y + math.sin(a) * d * math.cos(e * 0.8), cz + d * 0.82 * math.sin(e * 0.9))
        ellip(k, c, (0.22 * h / 12, 0.22 * h / 12, 0.22 * h / 12), flowers, 1)


def reeds(k, x, y, z, rng, n=14, h=1.6, m=REED):
    for _ in range(n):
        dx, dy = rng.uniform(-1.2, 1.2), rng.uniform(-1.2, 1.2)
        hh = h * rng.uniform(0.6, 1.2)
        tip = (x + dx + rng.uniform(-0.3, 0.3), y + dy + rng.uniform(-0.3, 0.3), z + hh)
        k.limb((x + dx, y + dy, z - 0.1), tip, 0.03, 0.005, m, 4)


def boat(k, x=0.0, y=0.0, z=0.0, L=9.0, canopy=True, rng=None, cm=SRED):
    """Narrow river boat: a lofted plank hull (U sections, both ends sweeping up into tall stems), thwarts,
    a gold-tipped prow, and an optional cloth canopy on four posts."""
    w = L * 0.17
    n = 16
    sec = [(-1.0, 1.0), (-0.92, 0.35), (-0.6, 0.0), (0.0, -0.08), (0.6, 0.0), (0.92, 0.35), (1.0, 1.0)]
    rings = []
    for i in range(n + 1):
        u = i / n * 2 - 1
        half = w / 2 * max(0.04, (1 - abs(u) ** 2.4)) ** 0.8
        rise = 0.9 * abs(u) ** 3.2
        depth = 0.75 * (1 - 0.6 * abs(u) ** 2)
        ring = []
        for sy, sz in sec:
            zz = z + 0.15 + rise + (sz * 0.5 + 0.5) * depth - 0.04
            ring.append(k.bm.verts.new((x + u * L / 2, y + sy * half, zz)))
        rings.append(ring)
    for ra, rb in zip(rings, rings[1:]):
        for j in range(len(sec) - 1):
            k.bm.faces.new((ra[j], ra[j + 1], rb[j + 1], rb[j])).material_index = WOOD
    for ring in (rings[0], rings[-1]):
        f = k.bm.faces.new(ring)
        f.material_index = WOOD
    k.box((x, y, z + 0.62), (L * 0.7, w * 0.08, 0.04), WOOD)
    for t in (-0.3, 0.0, 0.3):                                   # thwarts
        k.box((x + t * L / 2, y, z + 0.78), (0.18, w * 0.9, 0.06), WOOD)
    for sx in (-1, 1):                                           # gunwale trim and gold stem tips
        k.box((x, y + sx * w * 0.46, z + 0.9), (L * 0.6, 0.05, 0.06), GOLD)
        k.cyl((x + sx * L / 2, y, z + 1.55), 0.07, 0.0, 0.35, GOLD, 6)
    if canopy:
        for dx in (-1, 1):
            for dy in (-1, 1):
                k.box((x + dx * L * 0.12, y + dy * w * 0.38, z + 1.35), (0.07, 0.07, 1.3), WOOD)
        barrel(k, (x, y, z + 2.0), L * 0.3, w * 0.45, cm, "X", 14)


# ---------------------------------------------------------------- world builder
class WB:
    """Kit pieces stored as shared meshes, placed as linked duplicates; records layout and stats."""

    def __init__(self, name, seed=7):
        self.name = name
        self.rng = random.Random(seed)
        self.meshes = {}
        self.meta = {}
        self.layout = []
        self.t0 = time.time()
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(self.col)
        self.sun = None
        self.exposure = 0.0

    def piece(self, name, kit, notes=""):
        me = bpy.data.meshes.new("SM_" + name)
        if not kit.open_surface:
            bmesh.ops.recalc_face_normals(kit.bm, faces=kit.bm.faces)
        kit.bm.to_mesh(me)
        kit.bm.free()
        for s in SLOTS:
            me.materials.append(bpy.data.materials.get(s) or bpy.data.materials.new(s))
        smooth = {SLOTS.index(n) for n in SMOOTH_SLOTS}
        for poly in me.polygons:
            poly.use_smooth = poly.material_index in smooth
        self.meshes[name] = me
        xs = [v.co.x for v in me.vertices] or [0]
        ys = [v.co.y for v in me.vertices] or [0]
        zs = [v.co.z for v in me.vertices] or [0]
        used = sorted({SLOTS[p.material_index] for p in me.polygons})
        self.meta[name] = {"tris": sum(len(p.vertices) - 2 for p in me.polygons),
                           "size_m": [round(max(xs) - min(xs), 2), round(max(ys) - min(ys), 2), round(max(zs) - min(zs), 2)],
                           "materials": used, "notes": notes}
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

    # ----- light
    def sky(self, sun_elev, sun_azim, zenith=(0.10, 0.22, 0.55), horizon=(0.85, 0.75, 0.62), glow=(1.0, 0.75, 0.45),
            glow_power=10.0, glow_strength=1.0, disc=False, disc_strength=30.0, ground=(0.30, 0.25, 0.20),
            sun_strength=4.0, sun_rgb=SUN_GOLD, curve=0.45, sky_strength=1.0):
        """(Re)build the painted sky and the sun lamp. Azimuth 0 = +Y (north), 90 = +X (east)."""
        old = bpy.data.objects.get("Sun")
        if old:
            bpy.data.objects.remove(old)
        for lt in list(bpy.data.lights):
            bpy.data.lights.remove(lt)
        for wo in list(bpy.data.worlds):
            bpy.data.worlds.remove(wo)
        wl.World.sky(self, sun_elev, sun_azim, zenith=zenith, horizon=horizon, glow=glow, glow_power=glow_power,
                     glow_strength=glow_strength, disc=disc, disc_strength=disc_strength, ground=ground,
                     sun_strength=sun_strength, sun_rgb=sun_rgb, curve=curve)
        w = bpy.context.scene.world
        for n in w.node_tree.nodes:
            if n.type == "BACKGROUND":
                n.inputs["Strength"].default_value = sky_strength
        self.sun = bpy.data.objects.get("Sun")
        self.sun.data.angle = math.radians(2.5)

    def camera(self, loc, target, lens=28, shift_y=0.0, shift_x=0.0, name="Cam"):
        cd = bpy.data.cameras.new(name)
        cd.lens = lens
        cd.clip_start = 0.1
        cd.clip_end = 20000
        cd.shift_y = shift_y
        cd.shift_x = shift_x
        co = bpy.data.objects.new(name, cd)
        co.location = loc
        d = Vector(target) - Vector(loc)
        co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        bpy.context.scene.collection.objects.link(co)
        bpy.context.scene.camera = co
        return co

    def render(self, out_jpg, w=1280, h=720, samples=48, pct=100, exposure=0.0, post=None, look="Medium High Contrast"):
        """Cycles CPU, 2 threads, OIDN denoise -> PNG in scratch -> painted post pass -> JPG."""
        sc = bpy.context.scene
        sc.render.engine = "CYCLES"
        sc.cycles.device = "CPU"
        sc.render.threads_mode = "FIXED"
        sc.render.threads = 2
        sc.cycles.samples = samples
        sc.cycles.use_adaptive_sampling = True
        sc.cycles.adaptive_threshold = 0.03
        sc.cycles.use_denoising = True
        try:
            sc.cycles.denoiser = "OPENIMAGEDENOISE"
        except TypeError:
            pass
        sc.cycles.max_bounces = 4
        sc.cycles.diffuse_bounces = 2
        sc.cycles.glossy_bounces = 2
        sc.cycles.transparent_max_bounces = 4
        sc.cycles.transmission_bounces = 2
        sc.cycles.volume_bounces = 0
        sc.cycles.caustics_reflective = False
        sc.cycles.caustics_refractive = False
        sc.render.resolution_x, sc.render.resolution_y = w, h
        sc.render.resolution_percentage = pct
        try:
            sc.view_settings.view_transform = "Standard"
            sc.view_settings.look = look
        except TypeError:
            pass
        sc.view_settings.exposure = exposure
        scratch = os.path.join("/home/user/work/mathura_panchala", "raw")
        os.makedirs(scratch, exist_ok=True)
        raw = os.path.join(scratch, os.path.splitext(os.path.basename(out_jpg))[0] + ".png")
        sc.render.filepath = raw
        sc.render.image_settings.file_format = "PNG"
        sc.render.film_transparent = bool(post and post.get("sky"))
        sc.render.image_settings.color_mode = "RGBA" if sc.render.film_transparent else "RGB"
        t = time.time()
        bpy.ops.render.render(write_still=True)
        dt = time.time() - t
        painted_post(raw, out_jpg, **(post or {}))
        return round(dt, 1)

    # ----- outputs
    def write_outputs(self, out_dir, renders, extra=None):
        os.makedirs(out_dir, exist_ok=True)
        counts = {}
        for row in self.layout:
            counts[row["piece"]] = counts.get(row["piece"], 0) + 1
        pieces = []
        scene_tris = 0
        for name, me in self.meshes.items():
            m = dict(self.meta[name])
            m["name"] = name
            m["mesh"] = "SM_" + name
            m["instances"] = counts.get(name, 0)
            scene_tris += m["tris"] * m["instances"]
            pieces.append(m)
        layout = {"world": self.name, "units": "metres, Z up, yaw in degrees about Z",
                  "placements": self.layout}
        tmp = os.path.join(out_dir, "layout.json.tmp")
        json.dump(layout, open(tmp, "w"))
        os.replace(tmp, os.path.join(out_dir, "layout.json"))
        idx = {"world": self.name, "built_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "build_s": round(time.time() - self.t0, 1),
               "kit_pieces": len(pieces), "instances": len(self.layout),
               "unique_tris": sum(p["tris"] for p in pieces), "scene_tris": scene_tris,
               "pieces": pieces, "renders": _merge_renders(out_dir, renders)}
        if extra:
            idx.update(extra)
        tmp = os.path.join(out_dir, "world_index.json.tmp")
        json.dump(idx, open(tmp, "w"), indent=1)
        os.replace(tmp, os.path.join(out_dir, "world_index.json"))
        return idx

    def save_blend(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)


def _merge_renders(out_dir, renders):
    """Keep render rows of shots not re-rendered in this run (so `--only` runs do not drop earlier renders)."""
    old = []
    try:
        old = json.load(open(os.path.join(out_dir, "world_index.json"))).get("renders", [])
    except Exception:
        pass
    new = {r["name"] for r in renders}
    keep = [r for r in old if r.get("name") not in new and os.path.exists(os.path.join(out_dir, r.get("file", "")))]
    return keep + list(renders)


def paint_sky(H, W, top, bottom, clouds=0.3, cloud_col=(1.0, 0.95, 0.85), cloud_shade=(0.75, 0.70, 0.78),
              horizon=0.62, seed=3, gamma=1.0, band=(0.15, 0.6)):
    """Painted sky plate: vertical gradient plus soft, horizontally stretched cloud banks (numpy + PIL)."""
    import numpy as np
    from PIL import Image
    ys = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
    t = np.clip(ys / max(horizon, 1e-3), 0, 1) ** gamma          # 0 at top, 1 at horizon row
    sky = np.array(top, np.float32) * (1 - t[..., None]) + np.array(bottom, np.float32) * t[..., None]
    sky = np.broadcast_to(sky, (H, W, 3)).copy()
    if clouds > 0:
        rng = np.random.default_rng(seed)
        acc = np.zeros((H, W), np.float32)
        for octave, (gw, gh, amp) in enumerate(((7, 5, 1.0), (16, 9, 0.5), (36, 18, 0.25))):
            g = rng.random((gh, gw)).astype(np.float32)
            im = Image.fromarray((g * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
            acc += amp * np.asarray(im).astype(np.float32) / 255.0
        acc /= 1.75
        lo, hi = band
        vmask = np.clip(1 - np.abs(ys[:, 0] - (lo + hi) / 2) / ((hi - lo) / 2 + 1e-3), 0, 1) ** 0.7
        c = np.clip((acc - 0.52) / 0.2, 0, 1) * vmask[:, None] * clouds
        shade = np.clip((acc - 0.6) / 0.25, 0, 1)
        col = np.array(cloud_col, np.float32) * (1 - shade[..., None] * 0.5) + np.array(cloud_shade, np.float32) * shade[..., None] * 0.5
        sky = sky * (1 - c[..., None]) + col * c[..., None]
    return np.clip(sky, 0, 1)


def painted_post(src_png, dst_jpg, bloom=0.18, haze=(0.0, (0.95, 0.85, 0.75)), warm=0.04, vignette=0.22, quality=85, sky=None,
                 mist=None):
    """Painterly finish in numpy: optional painted sky plate behind the render's alpha, soft bloom on highlights,
    a lifted haze veil toward the top of frame, split-tone (warm highlights / cool shadows) and a gentle vignette."""
    import numpy as np
    from PIL import Image, ImageFilter
    src = Image.open(src_png)
    if sky and src.mode == "RGBA":
        rgba = np.asarray(src).astype(np.float32) / 255.0
        H, W, _ = rgba.shape
        plate = paint_sky(H, W, **sky)
        al = rgba[..., 3:4]
        a = rgba[..., :3] * al + plate * (1 - al)
    else:
        a = np.asarray(src.convert("RGB")).astype(np.float32) / 255.0
    H, W, _ = a.shape
    lum = a @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    if bloom > 0:
        hi = np.clip((a - 0.62) / 0.38, 0, 1)
        hi_im = Image.fromarray((hi * 255).astype(np.uint8))
        bl = np.asarray(hi_im.filter(ImageFilter.GaussianBlur(radius=max(4, W // 60)))).astype(np.float32) / 255.0
        bl2 = np.asarray(hi_im.filter(ImageFilter.GaussianBlur(radius=max(8, W // 18)))).astype(np.float32) / 255.0
        a = 1 - (1 - a) * (1 - bloom * (0.6 * bl + 0.6 * bl2))
    if mist:      # soft horizontal mist band (e.g. river mist at dawn): (strength, centre_row, half_height, rgb)
        ms, mc, mh, mcol = mist
        ys = np.linspace(0.0, 1.0, H, dtype=np.float32)
        band = ms * np.exp(-((ys - mc) / mh) ** 2)
        xs = np.linspace(0.0, 1.0, W, dtype=np.float32)
        streak = 0.75 + 0.25 * np.sin(xs * 9.0 + 1.3) * np.sin(xs * 23.0)
        m = (band[:, None] * streak[None, :])[..., None]
        a = a * (1 - m) + np.array(mcol, np.float32) * m
    hz, hc = haze
    if hz > 0:
        ys = np.linspace(1.0, 0.0, H, dtype=np.float32)[:, None, None]
        veil = hz * np.clip(ys * 1.4 - 0.2, 0, 1) ** 1.5
        a = a * (1 - veil) + np.array(hc, np.float32) * veil
    if warm:
        sh = np.array(SHADOW_BLUE, np.float32) / max(SHADOW_BLUE)
        wt = np.array((1.0, 0.82, 0.55), np.float32)
        l3 = lum[:, :, None]
        a = a + warm * (l3 * (wt - 0.8) + (1 - l3) * (sh - 0.8) * 0.6)
    if vignette:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        a = a * (1 - vignette * np.clip(r - 0.55, 0, 1) ** 1.6)[:, :, None]
    a = np.clip(a, 0, 1)
    os.makedirs(os.path.dirname(os.path.abspath(dst_jpg)), exist_ok=True)
    Image.fromarray((a * 255 + 0.5).astype(np.uint8)).save(dst_jpg, quality=quality, optimize=True)


def cli_args(default_out):
    """Accepts `python3 build_x.py <out> [--samples N] [--pct P] [--only a,b] [--no-render] [--blend]`
    and the same after `--` when run as `blender -b --factory-startup -P build_x.py -- ...`."""
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    opts = {"out": default_out, "samples": 48, "pct": 100, "only": None, "render": True, "blend": False}
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--samples":
            opts["samples"] = min(48, int(argv[i + 1])); i += 2
        elif a == "--pct":
            opts["pct"] = min(100, int(argv[i + 1])); i += 2
        elif a == "--only":
            opts["only"] = argv[i + 1].split(","); i += 2
        elif a == "--no-render":
            opts["render"] = False; i += 1
        elif a == "--blend":
            opts["blend"] = True; i += 1
        elif not a.startswith("--"):
            opts["out"] = os.path.abspath(a); i += 1
        else:
            i += 1
    return opts


def noise2(x, y, seed=0):
    return (math.sin(x * 0.013 + seed) * math.cos(y * 0.011 - seed * 0.7) + 0.5 * math.sin(x * 0.031 + y * 0.027 + seed * 1.3)
            + 0.25 * math.sin(x * 0.07 - y * 0.06 + seed * 2.1))
