"""uwkit: small shared helper for the unbuilt-world blockouts (exile camps, hill kingdoms, Vishvarupa).

Identical copies live in each world folder so each folder stays self-contained.
Reuses (read only) the bmesh Kit builder and broadleaf tree from world/cities/worldlib.py,
and adds: an extended material slot table (thatch, cloth, slate, fire, glow ...), distance haze,
mist cards, glow cards, linked-duplicate placement, Cycles CPU render to JPG (threads 2, OIDN),
and the layout.json / world_index.json writers.

Kit pieces are bmesh meshes; every placement is a linked duplicate (same mesh datablock).
"""
import json
import math
import os
import random
import sys
import time

import bpy  # noqa: F401  (first: registers bmesh/mathutils for the PyPI module)
import bmesh
from mathutils import Matrix, Vector

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.abspath(os.path.join(_HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(_REPO, "world", "cities"))
import worldlib  # noqa: E402  (read-only reuse: Kit, tree)

Kit = worldlib.Kit
broadleaf_tree = worldlib.tree

# Slot table: the first 15 match worldlib so worldlib.Kit helpers and tree() paint correctly.
SLOTS = list(worldlib.SLOTS) + [
    "MAT_Thatch", "MAT_Bamboo", "MAT_ClothSaffron", "MAT_ClothWhite", "MAT_ClothRed",
    "MAT_Fire", "MAT_Ember", "MAT_Slate", "MAT_Stone", "MAT_Snow", "MAT_Deodar", "MAT_Rope",
    "MAT_Ash", "MAT_Plaster", "MAT_GlowCore", "MAT_GlowBlue", "MAT_GlowGold", "MAT_Rays",
    "MAT_PlanetA", "MAT_PlanetB", "MAT_PlanetC", "MAT_Lotus", "MAT_Mist", "MAT_Reed", "MAT_Lichen",
    "MAT_Enamel", "MAT_Terracotta", "MAT_Pink", "MAT_Leaf", "MAT_Halo", "MAT_HaloBlue", "MAT_Beam", "MAT_RayBeam",
]
S = {n[4:].upper(): i for i, n in enumerate(SLOTS)}  # e.g. S["THATCH"], S["MARBLE"]
for _k, _v in S.items():
    globals()[_k] = _v

# defaults: kind, rgb, rough, metal, var, bump, extra
BASE_LOOK = {n: ("pbr", rgb, r, m, v, b, None) for n, (rgb, r, m, v, b) in worldlib.LOOK.items()}
BASE_LOOK.update({
    "MAT_Thatch": ("pbr", (0.36, 0.27, 0.12), 0.95, 0.0, 0.3, 0.6, None),
    "MAT_Bamboo": ("pbr", (0.50, 0.42, 0.22), 0.55, 0.0, 0.2, 0.1, None),
    "MAT_ClothSaffron": ("pbr", (0.85, 0.42, 0.08), 0.8, 0.0, 0.12, 0.05, {"sss": 0.2}),
    "MAT_ClothWhite": ("pbr", (0.80, 0.76, 0.66), 0.85, 0.0, 0.08, 0.05, {"sss": 0.2}),
    "MAT_ClothRed": ("pbr", (0.50, 0.05, 0.04), 0.8, 0.0, 0.1, 0.05, {"sss": 0.2}),
    "MAT_Fire": ("emit", (1.0, 0.55, 0.15), 0, 0, 0, 0, {"strength": 18.0}),
    "MAT_Ember": ("emit", (1.0, 0.25, 0.03), 0, 0, 0, 0, {"strength": 6.0}),
    "MAT_Slate": ("pbr", (0.17, 0.18, 0.20), 0.6, 0.0, 0.25, 0.3, None),
    "MAT_Stone": ("pbr", (0.40, 0.37, 0.33), 0.9, 0.0, 0.3, 0.5, None),
    "MAT_Snow": ("pbr", (0.92, 0.93, 0.97), 0.5, 0.0, 0.05, 0.2, None),
    "MAT_Deodar": ("pbr", (0.035, 0.085, 0.055), 0.75, 0.0, 0.35, 0.5, None),
    "MAT_Rope": ("pbr", (0.45, 0.33, 0.18), 0.95, 0.0, 0.2, 0.2, None),
    "MAT_Ash": ("pbr", (0.22, 0.21, 0.20), 0.95, 0.0, 0.3, 0.3, None),
    "MAT_Plaster": ("pbr", (0.78, 0.70, 0.56), 0.9, 0.0, 0.12, 0.15, None),
    "MAT_GlowCore": ("emit", (1.0, 0.913, 0.659), 0, 0, 0, 0, {"strength": 30.0}),
    "MAT_GlowBlue": ("emit", (0.55, 0.59, 0.78), 0, 0, 0, 0, {"strength": 6.0}),
    "MAT_GlowGold": ("emit", (1.0, 0.75, 0.30), 0, 0, 0, 0, {"strength": 8.0}),
    "MAT_Rays": ("glowcard", (1.0, 0.88, 0.6), 0, 0, 0, 0, {"strength": 3.0}),
    "MAT_PlanetA": ("pbr", (0.55, 0.32, 0.18), 0.8, 0.0, 0.5, 0.4, None),
    "MAT_PlanetB": ("pbr", (0.20, 0.30, 0.55), 0.6, 0.0, 0.5, 0.3, None),
    "MAT_PlanetC": ("pbr", (0.70, 0.62, 0.48), 0.8, 0.0, 0.4, 0.3, None),
    "MAT_Lotus": ("emit", (1.0, 0.80, 0.70), 0, 0, 0, 0, {"strength": 4.0}),
    "MAT_Mist": ("mist", (0.8, 0.82, 0.86), 0, 0, 0, 0, {"density": 0.5}),
    "MAT_Reed": ("pbr", (0.30, 0.32, 0.12), 0.9, 0.0, 0.3, 0.3, None),
    "MAT_Lichen": ("pbr", (0.28, 0.30, 0.20), 0.9, 0.0, 0.3, 0.4, None),
    "MAT_Enamel": ("pbr", (0.03, 0.025, 0.02), 0.3, 0.0, 0.0, 0.0, None),
    "MAT_Terracotta": ("pbr", (0.55, 0.24, 0.12), 0.85, 0.0, 0.15, 0.2, None),
    "MAT_Pink": ("pbr", (0.90, 0.50, 0.58), 0.6, 0.0, 0.1, 0.0, {"sss": 0.3}),
    "MAT_Leaf": ("pbr", (0.22, 0.24, 0.08), 0.85, 0.0, 0.35, 0.5, None),
    "MAT_Halo": ("beam", (1.0, 0.913, 0.659), 0, 0, 0, 0, {"strength": 4.0, "power": 3.0, "end_fade": False}),
    "MAT_HaloBlue": ("beam", (0.55, 0.59, 0.78), 0, 0, 0, 0, {"strength": 3.0, "power": 3.0, "end_fade": False}),
    "MAT_Beam": ("beam", (1.0, 0.88, 0.6), 0, 0, 0, 0, {"strength": 3.0, "power": 2.0, "end_fade": True}),
    "MAT_RayBeam": ("beam", (1.0, 0.88, 0.6), 0, 0, 0, 0, {"strength": 2.0, "power": 2.0, "radial_fade": 250.0}),
})


def hexrgb(h):
    """'#FFE9A8' -> linear rgb tuple."""
    h = h.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


def argv():
    a = sys.argv
    return a[a.index("--") + 1:] if "--" in a else a[1:]


def parse_cli(default_out):
    a = argv()
    out = default_out
    samples, pct, shots = 32, 100, None
    no_render = False
    i = 0
    rest = []
    while i < len(a):
        if a[i] == "--samples":
            samples = int(a[i + 1]); i += 2
        elif a[i] == "--pct":
            pct = int(a[i + 1]); i += 2
        elif a[i] == "--shots":
            shots = a[i + 1].split(","); i += 2
        elif a[i] == "--no-render":
            no_render = True; i += 1
        else:
            rest.append(a[i]); i += 1
    if rest:
        out = rest[0]
    return {"out": os.path.abspath(out), "samples": min(48, samples), "pct": pct, "shots": shots, "no_render": no_render}


# ---------------------------------------------------------------- materials
def _haze_mix(N, L, shader_out, out_node, haze):
    if not haze:
        L.new(shader_out, out_node.inputs["Surface"])
        return
    rgb, dist, mx, strength = haze
    cam = N.new("ShaderNodeCameraData")
    m1 = N.new("ShaderNodeMath"); m1.operation = "DIVIDE"; m1.inputs[1].default_value = -dist
    L.new(cam.outputs["View Distance"], m1.inputs[0])
    m2 = N.new("ShaderNodeMath"); m2.operation = "EXPONENT"
    L.new(m1.outputs[0], m2.inputs[0])
    m3 = N.new("ShaderNodeMath"); m3.operation = "SUBTRACT"; m3.inputs[0].default_value = 1.0
    L.new(m2.outputs[0], m3.inputs[1])
    m4 = N.new("ShaderNodeMath"); m4.operation = "MULTIPLY"; m4.inputs[1].default_value = mx
    L.new(m3.outputs[0], m4.inputs[0])
    em = N.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1)
    em.inputs["Strength"].default_value = strength
    mix = N.new("ShaderNodeMixShader")
    L.new(m4.outputs[0], mix.inputs["Fac"])
    L.new(shader_out, mix.inputs[1])
    L.new(em.outputs["Emission"], mix.inputs[2])
    L.new(mix.outputs["Shader"], out_node.inputs["Surface"])


def _edge_fade(N, L, tc, power=1.0):
    """Generated coords -> 0 at card edges, 1 in the middle (both axes x and y)."""
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Generated"], sep.inputs[0])
    vals = []
    for ax in ("X", "Y"):
        a = N.new("ShaderNodeMath"); a.operation = "MULTIPLY"; a.inputs[1].default_value = 2.0
        L.new(sep.outputs[ax], a.inputs[0])
        b = N.new("ShaderNodeMath"); b.operation = "SUBTRACT"; b.inputs[1].default_value = 1.0
        L.new(a.outputs[0], b.inputs[0])
        c = N.new("ShaderNodeMath"); c.operation = "ABSOLUTE"
        L.new(b.outputs[0], c.inputs[0])
        d = N.new("ShaderNodeMath"); d.operation = "SUBTRACT"; d.inputs[0].default_value = 1.0
        L.new(c.outputs[0], d.inputs[1])
        e = N.new("ShaderNodeMath"); e.operation = "POWER"; e.inputs[1].default_value = power
        L.new(d.outputs[0], e.inputs[0])
        vals.append(e)
    m = N.new("ShaderNodeMath"); m.operation = "MULTIPLY"
    L.new(vals[0].outputs[0], m.inputs[0]); L.new(vals[1].outputs[0], m.inputs[1])
    return m


def build_materials(look=None, haze=((0.75, 0.82, 0.9), 2500.0, 0.85, 0.25)):
    """look: overrides {slot: (kind, rgb, rough, metal, var, bump, extra)}; haze=(rgb, dist, max, strength) or None."""
    spec = dict(BASE_LOOK)
    spec.update(look or {})
    for name in SLOTS:
        kind, rgb, rough, metal, var, bump, extra = spec[name]
        extra = extra or {}
        mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
        mat.diffuse_color = (*rgb, 1)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        N, L = nt.nodes, nt.links
        o = N.new("ShaderNodeOutputMaterial")
        tc = N.new("ShaderNodeTexCoord")
        if kind == "emit":
            em = N.new("ShaderNodeEmission")
            em.inputs["Color"].default_value = (*rgb, 1)
            em.inputs["Strength"].default_value = extra.get("strength", 5.0)
            L.new(em.outputs[0], o.inputs["Surface"])
            continue
        if kind == "beam":
            # view-independent soft light volume: alpha = (1 - facing)^power (* end fade on Generated Z)
            lw = N.new("ShaderNodeLayerWeight")
            lw.inputs["Blend"].default_value = 0.5
            inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
            L.new(lw.outputs["Facing"], inv.inputs[1])
            pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = extra.get("power", 2.0)
            L.new(inv.outputs[0], pw.inputs[0])
            a = pw
            if extra.get("end_fade"):
                sep = N.new("ShaderNodeSeparateXYZ")
                L.new(tc.outputs["Generated"], sep.inputs[0])
                one = N.new("ShaderNodeMath"); one.operation = "SUBTRACT"; one.inputs[0].default_value = 1.0
                L.new(sep.outputs["Z"], one.inputs[1])
                prod = N.new("ShaderNodeMath"); prod.operation = "MULTIPLY"
                L.new(sep.outputs["Z"], prod.inputs[0]); L.new(one.outputs[0], prod.inputs[1])
                sc4 = N.new("ShaderNodeMath"); sc4.operation = "MULTIPLY"; sc4.inputs[1].default_value = 4.0
                L.new(prod.outputs[0], sc4.inputs[0])
                ef = N.new("ShaderNodeMath"); ef.operation = "POWER"; ef.inputs[1].default_value = extra.get("end_power", 1.5)
                L.new(sc4.outputs[0], ef.inputs[0])
                a2 = N.new("ShaderNodeMath"); a2.operation = "MULTIPLY"
                L.new(pw.outputs[0], a2.inputs[0]); L.new(ef.outputs[0], a2.inputs[1])
                a = a2
            if extra.get("radial_fade"):
                ln = N.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"
                L.new(tc.outputs["Object"], ln.inputs[0])
                dv = N.new("ShaderNodeMath"); dv.operation = "DIVIDE"; dv.inputs[1].default_value = extra["radial_fade"]
                L.new(ln.outputs["Value"], dv.inputs[0])
                inv2 = N.new("ShaderNodeMath"); inv2.operation = "SUBTRACT"; inv2.inputs[0].default_value = 1.0
                inv2.use_clamp = True
                L.new(dv.outputs[0], inv2.inputs[1])
                p2 = N.new("ShaderNodeMath"); p2.operation = "POWER"; p2.inputs[1].default_value = 1.6
                L.new(inv2.outputs[0], p2.inputs[0])
                a3 = N.new("ShaderNodeMath"); a3.operation = "MULTIPLY"
                L.new(a.outputs[0], a3.inputs[0]); L.new(p2.outputs[0], a3.inputs[1])
                a = a3
            em = N.new("ShaderNodeEmission")
            em.inputs["Color"].default_value = (*rgb, 1)
            # additive: transparent + emission*alpha (never darkens what is behind)
            ma = N.new("ShaderNodeMath"); ma.operation = "MULTIPLY"; ma.inputs[1].default_value = extra.get("strength", 3.0)
            L.new(a.outputs[0], ma.inputs[0])
            L.new(ma.outputs[0], em.inputs["Strength"])
            tr = N.new("ShaderNodeBsdfTransparent")
            ad = N.new("ShaderNodeAddShader")
            L.new(tr.outputs[0], ad.inputs[0]); L.new(em.outputs[0], ad.inputs[1])
            L.new(ad.outputs[0], o.inputs["Surface"])
            continue
        if kind in ("glowcard", "mist"):
            # transparent card: emission (glow) or lit translucent (mist), alpha = noise * edge fade
            fade = _edge_fade(N, L, tc, extra.get("edge_power", 1.2))
            nz = N.new("ShaderNodeTexNoise")
            nz.inputs["Scale"].default_value = extra.get("noise_scale", 3.0)
            nz.inputs["Detail"].default_value = 4
            L.new(tc.outputs["Generated"], nz.inputs["Vector"])
            ramp = N.new("ShaderNodeValToRGB")
            ramp.color_ramp.elements[0].position = extra.get("lo", 0.35)
            ramp.color_ramp.elements[1].position = extra.get("hi", 0.75)
            L.new(nz.outputs["Fac"], ramp.inputs["Fac"])
            a = N.new("ShaderNodeMath"); a.operation = "MULTIPLY"
            L.new(ramp.outputs["Color"], a.inputs[0]); L.new(fade.outputs[0], a.inputs[1])
            b = N.new("ShaderNodeMath"); b.operation = "MULTIPLY"
            b.inputs[1].default_value = extra.get("density", 1.0)
            L.new(a.outputs[0], b.inputs[0])
            tr = N.new("ShaderNodeBsdfTransparent")
            if kind == "glowcard":
                sh = N.new("ShaderNodeEmission")
                sh.inputs["Color"].default_value = (*rgb, 1)
                sh.inputs["Strength"].default_value = extra.get("strength", 3.0)
                add = N.new("ShaderNodeAddShader")
                # additive glow: transparent + emission*alpha
                mixw = N.new("ShaderNodeMixShader")
                L.new(b.outputs[0], mixw.inputs["Fac"])
                L.new(tr.outputs[0], mixw.inputs[1])
                L.new(sh.outputs[0], mixw.inputs[2])
                L.new(tr.outputs[0], add.inputs[0])
                L.new(mixw.outputs[0], add.inputs[1])
                # use the mix only (add would double transparency); keep add node unused-safe
                L.new(mixw.outputs[0], o.inputs["Surface"])
            else:
                df = N.new("ShaderNodeBsdfTranslucent")
                df.inputs["Color"].default_value = (*rgb, 1)
                em = N.new("ShaderNodeEmission")
                em.inputs["Color"].default_value = (*rgb, 1)
                em.inputs["Strength"].default_value = extra.get("self_lit", 0.15)
                ad = N.new("ShaderNodeAddShader")
                L.new(df.outputs[0], ad.inputs[0]); L.new(em.outputs[0], ad.inputs[1])
                mixw = N.new("ShaderNodeMixShader")
                L.new(b.outputs[0], mixw.inputs["Fac"])
                L.new(tr.outputs[0], mixw.inputs[1])
                L.new(ad.outputs[0], mixw.inputs[2])
                L.new(mixw.outputs[0], o.inputs["Surface"])
            continue
        p = N.new("ShaderNodeBsdfPrincipled")
        p.inputs["Roughness"].default_value = rough
        p.inputs["Metallic"].default_value = metal
        noise = N.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = extra.get("var_scale", 0.35 if name not in ("MAT_Foliage", "MAT_Grass", "MAT_Deodar") else 1.2)
        noise.inputs["Detail"].default_value = 6
        L.new(tc.outputs["Object"], noise.inputs["Vector"])
        ramp = N.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = (*[c * (1 - var) for c in rgb], 1)
        ramp.color_ramp.elements[1].color = (*[min(1, c * (1 + var)) for c in rgb], 1)
        L.new(noise.outputs["Fac"], ramp.inputs["Fac"])
        L.new(ramp.outputs["Color"], p.inputs["Base Color"])
        if extra.get("sss"):
            p.inputs["Subsurface Weight"].default_value = extra["sss"]
        if name in ("MAT_Foliage", "MAT_Grass", "MAT_Deodar", "MAT_Reed"):
            p.inputs["Subsurface Weight"].default_value = 0.15
        if extra.get("emit"):
            p.inputs["Emission Color"].default_value = (*extra.get("emit_rgb", rgb), 1)
            p.inputs["Emission Strength"].default_value = extra["emit"]
        if name == "MAT_Water":
            for l in list(L):
                if l.to_socket == p.inputs["Base Color"]:
                    L.remove(l)
            p.inputs["Base Color"].default_value = (*rgb, 1)
            p.inputs["IOR"].default_value = 1.33
            wn = N.new("ShaderNodeTexNoise")
            wn.inputs["Scale"].default_value = extra.get("ripple", 0.8)
            wn.inputs["Detail"].default_value = 8
            L.new(tc.outputs["Object"], wn.inputs["Vector"])
            bmp = N.new("ShaderNodeBump")
            bmp.inputs["Strength"].default_value = 0.08
            L.new(wn.outputs["Fac"], bmp.inputs["Height"])
            L.new(bmp.outputs["Normal"], p.inputs["Normal"])
        elif bump > 0:
            bn = N.new("ShaderNodeTexNoise")
            bn.inputs["Scale"].default_value = extra.get("bump_scale", 3.0)
            bn.inputs["Detail"].default_value = 8
            L.new(tc.outputs["Object"], bn.inputs["Vector"])
            bmp = N.new("ShaderNodeBump")
            bmp.inputs["Strength"].default_value = bump
            L.new(bn.outputs["Fac"], bmp.inputs["Height"])
            L.new(bmp.outputs["Normal"], p.inputs["Normal"])
        _haze_mix(N, L, p.outputs["BSDF"], o, None if extra.get("no_haze") else haze)


# ---------------------------------------------------------------- extra kit helpers
def card(k, c, w, h, m, rz=0.0, rx=90.0):
    """Upright (rx=90) or flat (rx=0) quad centred at c, width w, height h; Generated coords span the card."""
    mat = Matrix.Translation(c) @ Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Rotation(math.radians(rx), 4, "X")
    vs = []
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        vs.append(k.bm.verts.new(mat @ Vector((a * w / 2, b * h / 2, 0))))
    k.bm.faces.new(vs).material_index = m
    k.open_surface = True


def gable_roof(k, c, w, d, h, over=0.3, thick=0.15, m=None, rz=0.0):
    """Two-slope roof over a w x d footprint (ridge along X), eave at c.z, ridge at c.z+h."""
    m = THATCH if m is None else m  # noqa: F821
    x, y, z = c
    W = w + 2 * over
    half = d / 2 + over
    ang = math.atan2(h, half)
    L = math.hypot(half, h)
    R = Matrix.Rotation(rz, 4, "Z")
    for s in (-1, 1):
        cc = Vector((0, s * half / 2, h / 2))
        mat = Matrix.Translation(Vector((x, y, z))) @ R @ Matrix.Translation(cc) @ Matrix.Rotation(s * ang, 4, "X") @ Matrix.Diagonal((W, L, thick, 1))
        res = bmesh.ops.create_cube(k.bm, size=1, matrix=mat)
        k._paint(res["verts"], m)


def hip_tier(k, c, w0, w1, h, m, seg=4, rot=math.pi / 4):
    """Pyramidal/hipped roof tier from footprint half-width w0 (at c.z) to w1 (at c.z+h); seg=4 square."""
    rings = []
    for r, z in ((w0 * 1.0, -0.18), (w0, 0.0), (w1, h)):
        ring = []
        for i in range(seg):
            a = rot + 2 * math.pi * i / seg
            ring.append(k.bm.verts.new((c[0] + r * math.cos(a) * math.sqrt(2) if seg == 4 else c[0] + r * math.cos(a),
                                        c[1] + r * math.sin(a) * math.sqrt(2) if seg == 4 else c[1] + r * math.sin(a), c[2] + z)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            k.bm.faces.new((a[i], a[j], b[j], b[i])).material_index = m
    k.bm.faces.new(rings[-1]).material_index = m
    k.bm.faces.new(list(reversed(rings[0]))).material_index = m


def tri_count(me):
    return sum(len(p.vertices) - 2 for p in me.polygons)


# ---------------------------------------------------------------- scene
class UWorld:
    def __init__(self, name, seed=7):
        self.name = name
        self.rng = random.Random(seed)
        self.meshes = {}
        self.layout = []
        self.lights = []
        self.build_s = {}
        self.exposure = 0.0
        self.look = "Punchy"
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(self.col)
        for s in SLOTS:
            bpy.data.materials.new(s)

    def piece(self, name, fn, *args, **kw):
        """Run kit function fn(k, *args) -> builds one shared mesh SM_<name>."""
        t0 = time.time()
        k = Kit()
        fn(k, *args, **kw)
        me = bpy.data.meshes.new("SM_" + name)
        if not k.open_surface:
            bmesh.ops.recalc_face_normals(k.bm, faces=k.bm.faces)
        # auto-smooth: smooth faces, sharp edges above ~48 degrees
        lim = math.radians(48)
        for f in k.bm.faces:
            f.smooth = True
        for e in k.bm.edges:
            if not e.is_manifold or e.calc_face_angle(0) > lim:
                e.smooth = False
        k.bm.to_mesh(me)
        k.bm.free()
        for s in SLOTS:
            me.materials.append(bpy.data.materials[s])
        self.meshes[name] = me
        self.build_s[name] = round(time.time() - t0, 2)
        return me

    def put(self, name, x=0.0, y=0.0, z=0.0, yaw=0.0, s=1.0, rx=0.0, ry=0.0, sz=None):
        me = self.meshes[name]
        ob = bpy.data.objects.new(f"{name}.{len(self.layout):04d}", me)
        ob.location = (x, y, z)
        ob.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(yaw))
        ob.scale = (s, s, s if sz is None else sz)
        self.col.objects.link(ob)
        self.layout.append({"piece": "SM_" + name, "x": round(x, 2), "y": round(y, 2), "z": round(z, 2),
                            "yaw": round(yaw, 2), "rx": round(rx, 2), "ry": round(ry, 2), "s": round(s, 3),
                            "sz": round(s if sz is None else sz, 3)})
        return ob

    def light(self, kind, loc, energy, rgb, radius=0.5, rot=None, spot=None, name=None):
        ld = bpy.data.lights.new(name or f"L_{kind}_{len(self.lights)}", kind)
        ld.energy = energy
        ld.color = rgb
        if kind in ("POINT", "SPOT"):
            ld.shadow_soft_size = radius
        if kind == "AREA":
            ld.size = radius
        if kind == "SPOT" and spot:
            ld.spot_size = math.radians(spot)
        ob = bpy.data.objects.new(ld.name, ld)
        ob.location = loc
        if rot:
            ob.rotation_euler = [math.radians(a) for a in rot]
        bpy.context.scene.collection.objects.link(ob)
        self.lights.append({"name": ld.name, "type": kind, "loc": [round(v, 2) for v in loc], "energy": energy,
                            "rgb": [round(v, 3) for v in rgb]})
        return ob

    def sky(self, *a, **kw):
        return worldlib.World.sky(self, *a, **kw)

    def camera(self, loc, target, lens=28, shift_y=0.0, shift_x=0.0, roll=0.0):
        cd = bpy.data.cameras.new("Cam")
        cd.lens = lens
        cd.clip_start = 0.1
        cd.clip_end = 30000
        cd.shift_y = shift_y
        cd.shift_x = shift_x
        co = bpy.data.objects.new("Cam", cd)
        co.location = loc
        d = Vector(target) - Vector(loc)
        q = d.to_track_quat("-Z", "Y")
        if roll:
            q = q @ Matrix.Rotation(math.radians(roll), 4, "Z").to_quaternion()
        co.rotation_euler = q.to_euler()
        bpy.context.scene.collection.objects.link(co)
        bpy.context.scene.camera = co
        return co

    def render(self, path, w=1280, h=720, samples=32, pct=100, threads=2):
        sc = bpy.context.scene
        sc.render.engine = "CYCLES"
        sc.cycles.device = "CPU"
        sc.render.threads_mode = "FIXED"
        sc.render.threads = threads
        sc.cycles.samples = min(48, samples)
        sc.cycles.use_adaptive_sampling = True
        sc.cycles.use_denoising = True
        try:
            sc.cycles.denoiser = "OPENIMAGEDENOISE"
        except TypeError:
            pass
        sc.cycles.max_bounces = 6
        sc.cycles.transparent_max_bounces = 24
        sc.cycles.use_light_tree = True
        sc.render.resolution_x, sc.render.resolution_y = w, h
        sc.render.resolution_percentage = pct
        try:
            sc.view_settings.view_transform = "AgX"
            sc.view_settings.look = "AgX - " + self.look
        except TypeError:
            sc.view_settings.view_transform = "Standard"
        sc.view_settings.exposure = self.exposure
        sc.render.image_settings.file_format = "JPEG"
        sc.render.image_settings.quality = 85
        sc.render.filepath = path
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        return round(time.time() - t0, 1)

    def write_index(self, out, renders, extra=None):
        os.makedirs(out, exist_ok=True)
        counts = {}
        for r in self.layout:
            counts[r["piece"]] = counts.get(r["piece"], 0) + 1
        pieces = []
        total = 0
        for name, me in self.meshes.items():
            t = tri_count(me)
            xs = [v.co.x for v in me.vertices] or [0]
            ys = [v.co.y for v in me.vertices] or [0]
            zs = [v.co.z for v in me.vertices] or [0]
            used = sorted({SLOTS[p.material_index] for p in me.polygons})
            n = counts.get("SM_" + name, 0)
            total += t * n
            pieces.append({"name": "SM_" + name, "tris": t, "placed": n,
                           "size_m": [round(max(xs) - min(xs), 2), round(max(ys) - min(ys), 2), round(max(zs) - min(zs), 2)],
                           "materials": used, "build_s": self.build_s.get(name)})
        cam = None
        lay = {"world": self.name, "units": "metres, Z up", "placements": self.layout, "lights": self.lights}
        tmp = os.path.join(out, "layout.json.tmp")
        json.dump(lay, open(tmp, "w"), indent=0)
        os.replace(tmp, os.path.join(out, "layout.json"))
        idx = {"world": self.name, "piece_count": len(pieces), "placement_count": len(self.layout),
               "unique_tris": sum(p["tris"] for p in pieces), "placed_tris": total,
               "pieces": pieces, "counts": counts, "renders": renders}
        if extra:
            idx.update(extra)
        tmp = os.path.join(out, "world_index.json.tmp")
        json.dump(idx, open(tmp, "w"), indent=1)
        os.replace(tmp, os.path.join(out, "world_index.json"))
        return idx

    def clear_cameras(self):
        for o in list(bpy.data.objects):
            if o.type == "CAMERA":
                bpy.data.objects.remove(o)


def split_world_light(factor=0.35):
    """Keep the painted sky as seen by the camera, but scale how much it lights the scene
    (Light Path 'Is Camera Ray' mix); gives the sun key and cool fill more modelling."""
    w = bpy.context.scene.world
    nt = w.node_tree
    out = [n for n in nt.nodes if n.type == "OUTPUT_WORLD"][0]
    src = out.inputs["Surface"].links[0].from_socket
    lp = nt.nodes.new("ShaderNodeLightPath")
    dim = nt.nodes.new("ShaderNodeAddShader")  # bg * factor via mix with black
    blk = nt.nodes.new("ShaderNodeBackground")
    blk.inputs["Color"].default_value = (0, 0, 0, 1)
    mixd = nt.nodes.new("ShaderNodeMixShader")
    mixd.inputs["Fac"].default_value = 1.0 - factor
    nt.links.new(src, mixd.inputs[1])
    nt.links.new(blk.outputs[0], mixd.inputs[2])
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs["Fac"])
    nt.links.new(mixd.outputs[0], mx.inputs[1])
    nt.links.new(src, mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    nt.nodes.remove(dim)


def add_bloom(threshold=1.0, strength=0.6, size=0.5, kind="Bloom"):
    """Compositor bloom (Glare node) on the render, for emissive cores/fires (Blender 5.x node-group compositor)."""
    sc = bpy.context.scene
    ng = bpy.data.node_groups.new("UW_Comp", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl = ng.nodes.new("CompositorNodeRLayers")
    g = ng.nodes.new("CompositorNodeGlare")
    for key, val in (("Type", kind), ("Threshold", threshold), ("Strength", strength), ("Size", size), ("Quality", "High")):
        try:
            g.inputs[key].default_value = val
        except (KeyError, TypeError, ValueError) as e:
            print("bloom: could not set", key, e)
    out = ng.nodes.new("NodeGroupOutput")
    ng.links.new(rl.outputs["Image"], g.inputs["Image"])
    ng.links.new(g.outputs["Image"], out.inputs[0])
    sc.compositing_node_group = ng
    sc.render.use_compositing = True
    try:
        sc.render.compositor_device = "CPU"
    except (AttributeError, TypeError):
        pass
    return ng
