"""Game-ready pass for the Mahabharata props (Blender 5.3, bpy).

Takes a model made of parts with MAT_* slot names (as in world/kurukshetra/hero), joins it into
one mesh, triangulates it, unwraps one UV atlas, bakes procedural PBR surfaces into one texture
set (BaseColor, Normal, ORM), adds UCX collision, and exports FBX + .blend + PNG textures + a
preview render. Units are metres, Z up, front toward -Y (+Y in Unreal after FBX export).
"""
import json
import math
import os

import bpy
import bmesh
import numpy as np
from mathutils import Vector

# ------------------------------------------------------------------ node helpers
class NB:
    """Tiny node-tree builder."""

    def __init__(self, mat):
        mat.use_nodes = True
        self.nt = mat.node_tree
        self.nt.nodes.clear()
        self.N, self.L = self.nt.nodes, self.nt.links
        self.out = self.N.new("ShaderNodeOutputMaterial")
        tc = self.N.new("ShaderNodeTexCoord")
        self.obj = tc.outputs["Object"]

    def node(self, kind, **props):
        n = self.N.new(kind)
        for k, v in props.items():
            setattr(n, k, v)
        return n

    def link(self, a, b):
        self.L.new(a, b)

    def val(self, x):
        n = self.node("ShaderNodeValue")
        n.outputs[0].default_value = x
        return n.outputs[0]

    def _in(self, sock, x):
        if isinstance(x, (int, float)):
            sock.default_value = x
        elif isinstance(x, tuple):
            sock.default_value = x if len(x) == len(sock.default_value) else (*x, 1.0)
        else:
            self.link(x, sock)

    def math(self, op, a, b=0.0, clamp=False):
        n = self.node("ShaderNodeMath", operation=op, use_clamp=clamp)
        self._in(n.inputs[0], a)
        self._in(n.inputs[1], b)
        return n.outputs[0]

    def vmath(self, op, a, b=(0, 0, 0)):
        n = self.node("ShaderNodeVectorMath", operation=op)
        self._in(n.inputs[0], a)
        self._in(n.inputs[1], b)
        return n.outputs["Vector"] if op not in ("DOT_PRODUCT", "LENGTH", "DISTANCE") else n.outputs["Value"]

    def scale_vec(self, v, s):
        n = self.node("ShaderNodeVectorMath", operation="MULTIPLY")
        self._in(n.inputs[0], v)
        n.inputs[1].default_value = s if isinstance(s, tuple) else (s, s, s)
        return n.outputs[0]

    def noise(self, vec, scale, detail=4.0, rough=0.5, distort=0.0, out="Fac"):
        n = self.node("ShaderNodeTexNoise")
        self._in(n.inputs["Vector"], vec)
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = rough
        n.inputs["Distortion"].default_value = distort
        return n.outputs[out]

    def voronoi_edge(self, vec, scale, rand=1.0):
        n = self.node("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE")
        self._in(n.inputs["Vector"], vec)
        n.inputs["Scale"].default_value = scale
        n.inputs["Randomness"].default_value = rand
        return n.outputs["Distance"]

    def wave(self, vec, scale, kind="BANDS", direction="Z", profile="SIN", distort=0.0, dscale=1.0):
        n = self.node("ShaderNodeTexWave", wave_type=kind, wave_profile=profile)
        if kind == "RINGS":
            n.rings_direction = direction
        else:
            n.bands_direction = direction
        self._in(n.inputs["Vector"], vec)
        n.inputs["Scale"].default_value = scale
        n.inputs["Distortion"].default_value = distort
        n.inputs["Detail Scale"].default_value = dscale
        return n.outputs["Fac"]

    def smooth(self, x, a, b, lo=0.0, hi=1.0):
        n = self.node("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        self._in(n.inputs["Value"], x)
        n.inputs["From Min"].default_value = a
        n.inputs["From Max"].default_value = b
        n.inputs["To Min"].default_value = lo
        n.inputs["To Max"].default_value = hi
        return n.outputs["Result"]

    def mixc(self, fac, a, b):
        n = self.node("ShaderNodeMix", data_type="RGBA", blend_type="MIX")
        self._in(n.inputs["Factor"], fac)
        self._in(n.inputs[6], a)
        self._in(n.inputs[7], b)
        return n.outputs[2]

    def mixf(self, fac, a, b):
        n = self.node("ShaderNodeMix", data_type="FLOAT")
        self._in(n.inputs["Factor"], fac)
        self._in(n.inputs[2], a)
        self._in(n.inputs[3], b)
        return n.outputs[0]

    def mulc(self, c, f):
        n = self.node("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
        n.inputs["Factor"].default_value = 1.0
        self._in(n.inputs[6], c)
        rgb = self.node("ShaderNodeCombineColor")
        for i in range(3):
            self._in(rgb.inputs[i], f)
        self.link(rgb.outputs[0], n.inputs[7])
        return n.outputs[2]

    def attr(self, name, out="Vector"):
        n = self.node("ShaderNodeAttribute", attribute_name=name)
        return n.outputs[out]

    def sep(self, v):
        n = self.node("ShaderNodeSeparateXYZ")
        self._in(n.inputs[0], v)
        return n.outputs


# ------------------------------------------------------------------ surfaces
GOLD = (0.80, 0.55, 0.16)
GOLD_DARK = (0.50, 0.32, 0.09)
SURF_SCALE = [1.0]          # pattern density multiplier (the chariot uses larger medallions)
ENAMEL = (0.008, 0.008, 0.010)


def surf_gold(b, carved=True, base=GOLD, scale=14.0):
    p = b.obj
    var = b.noise(p, 6.0, 6, 0.55)
    tone = b.mixc(var, tuple(c * 0.82 for c in base), base)
    rough = b.mixf(b.noise(p, 30.0, 3), 0.20, 0.38)
    if not carved:
        return tone, rough, 1.0, b.math("MULTIPLY", b.noise(p, 60.0, 2), 0.2)
    # carved medallions: near-regular cells, each a raised gold dome ringed with black enamel,
    # shallow grooves between cells and fine engraving everywhere
    warped = b.vmath("ADD", p, b.scale_vec(b.noise(p, scale * 0.25, 2, 0.5, out="Color"), 0.25 / scale))
    f1 = b.node("ShaderNodeTexVoronoi", feature="F1")
    b.link(warped, f1.inputs["Vector"])
    f1.inputs["Scale"].default_value = scale
    f1.inputs["Randomness"].default_value = 0.35
    d = f1.outputs["Distance"]
    ring_ = b.math("MULTIPLY", b.smooth(d, 0.26, 0.30), b.smooth(d, 0.38, 0.34))
    dome = b.smooth(d, 0.30, 0.0)
    petal = b.math("MULTIPLY", b.wave(b.vmath("SUBTRACT", warped, f1.outputs["Position"]), scale * 20.0, "RINGS",
                                       "SPHERICAL"), b.smooth(d, 0.26, 0.18))
    edge = b.smooth(b.voronoi_edge(warped, scale, 0.35), 0.0, 0.05, 1.0, 0.0)
    fine = b.smooth(b.voronoi_edge(p, scale * 5.0, 1.0), 0.0, 0.07, 1.0, 0.0)
    dot = b.smooth(d, 0.07, 0.045)
    enamel = b.math("MAXIMUM", ring_, dot)
    col = b.mixc(b.math("MULTIPLY", fine, 0.3), tone, tuple(c * 0.6 for c in base))
    col = b.mixc(enamel, col, ENAMEL)
    rough = b.mixf(enamel, b.mixf(dome, rough, 0.15), 0.22)
    metal = b.math("SUBTRACT", 1.0, enamel)
    h = b.math("SUBTRACT", b.math("MULTIPLY", dome, 0.8), b.math("MULTIPLY", enamel, 0.8))
    h = b.math("SUBTRACT", h, b.math("MULTIPLY", edge, 0.5))
    h = b.math("SUBTRACT", h, b.math("ADD", b.math("MULTIPLY", fine, 0.15), b.math("MULTIPLY", petal, 0.25)))
    return col, rough, metal, h


def surf_lacquer(b):
    """Black lacquer with inlaid gold rosettes: a ring and a centre dot in each near-regular cell."""
    p = b.obj
    base = b.mixc(b.noise(p, 8.0, 4), (0.006, 0.005, 0.005), (0.016, 0.012, 0.010))
    f1 = b.node("ShaderNodeTexVoronoi", feature="F1")
    b.link(p, f1.inputs["Vector"])
    f1.inputs["Scale"].default_value = 9.0
    f1.inputs["Randomness"].default_value = 0.25
    d = f1.outputs["Distance"]
    ring_ = b.math("MULTIPLY", b.smooth(d, 0.24, 0.27), b.smooth(d, 0.33, 0.30))
    petals = b.math("MULTIPLY", b.smooth(b.wave(b.vmath("SUBTRACT", p, f1.outputs["Position"]), 9.0 * 22.0, "RINGS",
                                                 "SPHERICAL"), 0.75, 0.9), b.smooth(d, 0.20, 0.14))
    dot = b.smooth(d, 0.06, 0.04)
    gold = b.math("MAXIMUM", b.math("MAXIMUM", ring_, dot), petals)
    col = b.mixc(gold, base, GOLD)
    rough = b.mixf(gold, b.mixf(b.noise(p, 20.0, 3), 0.18, 0.32), 0.26)
    return col, rough, gold, b.math("MULTIPLY", gold, 0.6)


def surf_iron(b):
    p = b.obj
    n = b.noise(p, 25.0, 6, 0.6)
    col = b.mixc(n, (0.035, 0.033, 0.032), (0.09, 0.08, 0.075))
    return col, b.mixf(n, 0.45, 0.75), 1.0, b.math("MULTIPLY", n, 0.3)


def surf_wood(b):
    p = b.obj
    ring = b.wave(p, 9.0, "BANDS", "Y", "SIN", 6.0, 1.5)
    n = b.noise(p, 40.0, 4)
    col = b.mixc(ring, (0.06, 0.030, 0.014), (0.16, 0.085, 0.040))
    col = b.mixc(b.math("MULTIPLY", n, 0.3), col, (0.03, 0.015, 0.008))
    return col, b.mixf(ring, 0.55, 0.75), 0.0, b.math("MULTIPLY", ring, 0.3)


def surf_cloth(b, c0, c1, rough=(0.55, 0.75), weave=260.0):
    p = b.obj
    fold = b.noise(p, 3.5, 3, 0.4)
    col = b.mixc(fold, c0, c1)
    w = b.math("MULTIPLY", b.wave(p, weave, "BANDS", "X"), b.wave(p, weave, "BANDS", "Z"))
    return col, b.mixf(fold, *rough), 0.0, b.math("ADD", b.math("MULTIPLY", w, 0.15), b.math("MULTIPLY", fold, 0.3))


FLAG = dict(y0=0.80, z0=5.44, w=2.2, h=1.15)   # where the standard's flag hangs (set by the builder)


def surf_flag(b):
    """Green silk with the gold ape emblem and border, read from the mask image in the flag's own (u, v)."""
    col, rough, metal, h = surf_cloth(b, (0.012, 0.10, 0.035), (0.025, 0.20, 0.07))
    s = b.sep(b.obj)
    u = b.math("DIVIDE", b.math("SUBTRACT", s[1], FLAG["y0"]), FLAG["w"])
    v = b.math("ADD", 1.0, b.math("DIVIDE", b.math("SUBTRACT", s[2], FLAG["z0"]), FLAG["h"]))
    vec = b.node("ShaderNodeCombineXYZ")
    b.link(u, vec.inputs[0])
    b.link(v, vec.inputs[1])
    img = b.node("ShaderNodeTexImage")
    img.image = bpy.data.images["EMB_ape"]
    img.extension = "EXTEND"
    img.interpolation = "Cubic"
    b.link(vec.outputs[0], img.inputs["Vector"])
    sepc = b.node("ShaderNodeSeparateColor")
    b.link(img.outputs["Color"], sepc.inputs[0])
    mask = b.smooth(sepc.outputs[0], 0.4, 0.6)
    gold = b.mixc(b.noise(b.obj, 50.0, 3), (0.62, 0.42, 0.10), GOLD)
    col = b.mixc(mask, col, gold)
    rough = b.mixf(mask, rough, 0.38)
    metal = b.mixf(mask, 0.0, 0.85)
    h = b.math("ADD", h, b.math("MULTIPLY", mask, 0.5))
    return col, rough, metal, h


def surf_horn(b):
    """Dark polished horn, streaked along the limb (Z)."""
    p = b.obj
    streak = b.noise(b.scale_vec(p, (14.0, 14.0, 0.8)), 6.0, 6, 0.6)
    col = b.mixc(b.smooth(streak, 0.45, 0.80), (0.005, 0.0035, 0.003), (0.032, 0.018, 0.010))
    return col, b.mixf(streak, 0.18, 0.32), 0.0, b.math("MULTIPLY", streak, 0.2)


def surf_leather_wrap(b, c0=(0.10, 0.012, 0.010), c1=(0.22, 0.03, 0.022), turns=55.0):
    """Leather strap wound around an axis along Z: diagonal bands from z and the angle around Z."""
    p = b.obj
    s = b.sep(p)
    ang = b.math("ARCTAN2", s[1], s[0])
    t = b.math("ADD", b.math("MULTIPLY", s[2], turns), b.math("MULTIPLY", ang, 1.0 / math.tau))
    band = b.math("PINGPONG", t, 0.5)
    ridge = b.smooth(band, 0.0, 0.18, 0.0, 1.0)
    n = b.noise(p, 90.0, 4)
    col = b.mixc(b.math("MULTIPLY", n, 0.6), c1, c0)
    col = b.mixc(b.math("SUBTRACT", 1.0, ridge), col, tuple(c * 0.35 for c in c0))
    return col, b.mixf(n, 0.55, 0.8), 0.0, b.math("ADD", ridge, b.math("MULTIPLY", n, 0.2))


def surf_string(b):
    p = b.obj
    tw = b.wave(b.obj, 600.0, "BANDS", "Z")
    return b.mixc(tw, (0.55, 0.50, 0.40), (0.75, 0.70, 0.58)), 0.7, 0.0, b.math("MULTIPLY", tw, 0.3)


def surf_velvet(b, c0, c1):
    p = b.obj
    n = b.noise(p, 12.0, 4)
    return b.mixc(n, c0, c1), b.mixf(n, 0.7, 0.9), 0.0, b.math("MULTIPLY", n, 0.2)


SURFACES = {
    "MAT_Gold": lambda b: surf_gold(b, True, GOLD, 24.0 * SURF_SCALE[0]),
    "MAT_GoldDark": lambda b: surf_gold(b, True, GOLD_DARK, 40.0 * SURF_SCALE[0]),
    "MAT_GoldPlain": lambda b: surf_gold(b, False),
    "MAT_Black": surf_lacquer,
    "MAT_Iron": surf_iron,
    "MAT_Wood": surf_wood,
    "MAT_White": lambda b: surf_cloth(b, (0.62, 0.58, 0.48), (0.80, 0.76, 0.66)),
    "MAT_Cream": lambda b: surf_cloth(b, (0.55, 0.45, 0.30), (0.72, 0.62, 0.45)),
    "MAT_Green": surf_flag,
    "MAT_Red": lambda b: surf_velvet(b, (0.12, 0.010, 0.010), (0.30, 0.025, 0.020)),
    "MAT_Crimson": lambda b: surf_velvet(b, (0.10, 0.008, 0.012), (0.22, 0.015, 0.02)),
    "MAT_Horn": surf_horn,
    "MAT_Leather": surf_leather_wrap,
    "MAT_String": surf_string,
}


def build_surface(mat, bump_strength=1.0, bump_dist=0.0015):
    """Rebuild a slot material as its procedural surface. Returns dict of output sockets + the BSDF."""
    key = mat.name.split(".")[0]
    b = NB(mat)
    col, rough, metal, h = SURFACES.get(key, SURFACES["MAT_Gold"])(b)
    bsdf = b.node("ShaderNodeBsdfPrincipled")
    b._in(bsdf.inputs["Base Color"], col)
    b._in(bsdf.inputs["Roughness"], rough)
    b._in(bsdf.inputs["Metallic"], metal)
    bump = b.node("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = bump_dist
    b._in(bump.inputs["Height"], h)
    b.link(bump.outputs["Normal"], bsdf.inputs["Normal"])
    b.link(bsdf.outputs[0], b.out.inputs["Surface"])
    emit = b.node("ShaderNodeEmission")
    return dict(b=b, col=col, rough=rough, metal=metal, bsdf=bsdf, emit=emit)


# ------------------------------------------------------------------ emblem image
def make_emblem_image(mask_fn, res=512, w_over_h=1.9):
    """Gold ape + border mask in the flag's (u, v) space; u along the fly, v down from the top."""
    img = bpy.data.images.new("EMB_ape", res * 2, res, alpha=False)
    img.colorspace_settings.name = "Non-Color"
    W, H = res * 2, res
    px = np.zeros((H, W, 4), np.float32)
    px[..., 3] = 1
    h, w = 1.0, w_over_h
    unit = 0.37 * h
    for j in range(H):
        v = 1.0 - (j + 0.5) / H          # image rows go bottom-up; v = 0 at the top edge
        for i in range(W):
            u = (i + 0.5) / W
            on = v < 0.06 or v > 0.94 or u * w < 0.06 * h
            if not on:
                on = mask_fn((u * w - 0.40 * w) / unit, (0.5 - v) * h / unit)
            if on:
                px[j, i, :3] = 1
    img.pixels.foreach_set(px.ravel())
    img.pack()
    return img


# ------------------------------------------------------------------ geometry
def finish_mesh(objs, name):
    """Join parts, weld, triangulate, smooth by angle."""
    import hero_lib as H
    o = H.join(objs, name)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0004)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_area() < 1e-9], context="FACES")
    bmesh.ops.triangulate(bm, faces=bm.faces, quad_method="BEAUTY", ngon_method="BEAUTY")
    bm.to_mesh(o.data)
    bm.free()
    o.name = o.data.name = name
    select_only(o)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
    return o


def select_only(o):
    bpy.ops.object.mode_set(mode="OBJECT") if bpy.context.object and bpy.context.object.mode != "OBJECT" else None
    for x in bpy.context.view_layer.objects:
        x.select_set(False)
    o.select_set(True)
    bpy.context.view_layer.objects.active = o


def unwrap(o, margin=0.004):
    select_only(o)
    me = o.data
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    me.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=margin, area_weight=0.0,
                             correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.pack_islands(rotate=True, margin=margin)
    bpy.ops.object.mode_set(mode="OBJECT")


def tri_count(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def convex(points, name):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in points]
    bmesh.ops.convex_hull(bm, input=vs)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.display_type = "WIRE"
    return ob


def box_pts(c, size):
    cx, cy, cz = c
    sx, sy, sz = (s / 2 for s in size)
    return [(cx + a * sx, cy + b * sy, cz + d * sz) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]


def cyl_pts(c, r, half_w, axis="X", n=12):
    pts = []
    for k in range(n):
        a = k / n * math.tau
        u, v = r * math.cos(a), r * math.sin(a)
        for s in (-half_w, half_w):
            if axis == "X":
                pts.append((c[0] + s, c[1] + u, c[2] + v))
            elif axis == "Z":
                pts.append((c[0] + u, c[1] + v, c[2] + s))
    return pts


# ------------------------------------------------------------------ bake
def setup_cycles(samples=1):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = False
    if sc.world is None:
        sc.world = bpy.data.worlds.new("World")
    return sc


def new_image(name, res, color=True):
    img = bpy.data.images.new(name, res, res, alpha=False, float_buffer=not color)
    img.colorspace_settings.name = "sRGB" if color else "Non-Color"
    return img


def bake(o, res, out_dir, name, ao_res=None, normal_strength=1.0):
    """Bake every slot's procedural surface into one texture set. Writes PNGs; returns image paths."""
    sc = setup_cycles(1)
    sc.render.bake.margin = max(4, res // 256)
    sc.render.bake.margin_type = "EXTEND"
    sc.render.bake.use_clear = True
    select_only(o)
    built = [build_surface(m, normal_strength) for m in o.data.materials]

    def target(img):
        for s in built:
            n = s["b"].node("ShaderNodeTexImage")
            n.image = img
            s["b"].nt.nodes.active = n

    def emit_mode(key):
        for s in built:
            b, v = s["b"], s[key]
            if isinstance(v, (int, float)):
                s["emit"].inputs["Color"].default_value = (v, v, v, 1)
                for l in list(s["emit"].inputs["Color"].links):
                    b.L.remove(l)
            else:
                b.link(v, s["emit"].inputs["Color"])
            b.link(s["emit"].outputs[0], b.out.inputs["Surface"])

    def bsdf_mode():
        for s in built:
            s["b"].link(s["bsdf"].outputs[0], s["b"].out.inputs["Surface"])

    imgs = {}
    for key, cname, colr in (("col", "BaseColor", True), ("rough", "Rough", False), ("metal", "Metal", False)):
        img = new_image(f"{name}_{cname}", res, colr)
        target(img)
        emit_mode(key)
        bpy.ops.object.bake(type="EMIT")
        imgs[key] = img
        print(f"  baked {cname}")
    bsdf_mode()
    img = new_image(f"{name}_NormalGL", res, False)
    target(img)
    sc.cycles.samples = 4
    bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT")
    imgs["normal"] = img
    print("  baked Normal")
    ar = ao_res or res
    img = new_image(f"{name}_AO", ar, False)
    target(img)
    sc.cycles.samples = 48
    sc.world.light_settings.distance = 0.35
    sc.render.bake.margin = max(4, ar // 256)
    bpy.ops.object.bake(type="AO")
    imgs["ao"] = img
    print("  baked AO")

    def arr(img):
        a = np.empty(img.size[0] * img.size[1] * 4, np.float32)
        img.pixels.foreach_get(a)
        return a.reshape(img.size[1], img.size[0], 4)

    def save(a, path, color=False):
        h, w = a.shape[:2]
        im = bpy.data.images.new(os.path.basename(path), w, h, alpha=False)
        im.colorspace_settings.name = "sRGB" if color else "Non-Color"
        im.pixels.foreach_set(np.clip(a, 0, 1).astype(np.float32).ravel())
        im.filepath_raw = path
        im.file_format = "PNG"
        im.save()
        return im

    os.makedirs(out_dir, exist_ok=True)
    paths = {}
    # base colour (already sRGB-encoded in the byte image)
    bc = arr(imgs["col"])
    paths["BC"] = os.path.join(out_dir, f"T_{name}_BC.png")
    save(bc, paths["BC"], True)
    # ORM = AO, roughness, metallic
    ao = arr(imgs["ao"])
    if ao.shape[0] != res:
        ao_img = imgs["ao"]
        ao_img.scale(res, res)
        ao = arr(ao_img)
    ao_c = 0.35 + 0.65 * ao[..., 0]          # keep AO soft, Lumen adds its own
    orm = np.stack([ao_c, arr(imgs["rough"])[..., 0], arr(imgs["metal"])[..., 0], np.ones_like(ao_c)], -1)
    paths["ORM"] = os.path.join(out_dir, f"T_{name}_ORM.png")
    save(orm, paths["ORM"])
    # normal: DirectX (green flipped) for Unreal
    nm = arr(imgs["normal"])
    nm[..., 1] = 1.0 - nm[..., 1]
    paths["N"] = os.path.join(out_dir, f"T_{name}_N.png")
    save(nm, paths["N"])
    return paths


def final_material(o, name, paths):
    """One material on the whole mesh, reading the baked PNGs (DirectX normal flipped back for Blender)."""
    mat = bpy.data.materials.new(f"M_{name}")
    b = NB(mat)
    uv = b.node("ShaderNodeUVMap", uv_map="UVMap").outputs[0]

    def tex(path, colr):
        im = bpy.data.images.load(path, check_existing=True)
        im.colorspace_settings.name = "sRGB" if colr else "Non-Color"
        n = b.node("ShaderNodeTexImage")
        n.image = im
        b.link(uv, n.inputs["Vector"])
        return n.outputs["Color"]

    bsdf = b.node("ShaderNodeBsdfPrincipled")
    b.link(tex(paths["BC"], True), bsdf.inputs["Base Color"])
    orm = b.node("ShaderNodeSeparateColor")
    b.link(tex(paths["ORM"], False), orm.inputs[0])
    b.link(orm.outputs[1], bsdf.inputs["Roughness"])
    b.link(orm.outputs[2], bsdf.inputs["Metallic"])
    nsep = b.node("ShaderNodeSeparateColor")
    b.link(tex(paths["N"], False), nsep.inputs[0])
    comb = b.node("ShaderNodeCombineColor")
    b.link(nsep.outputs[0], comb.inputs[0])
    b.link(b.math("SUBTRACT", 1.0, nsep.outputs[1]), comb.inputs[1])
    b.link(nsep.outputs[2], comb.inputs[2])
    nmap = b.node("ShaderNodeNormalMap", uv_map="UVMap")
    b.link(comb.outputs[0], nmap.inputs["Color"])
    b.link(nmap.outputs[0], bsdf.inputs["Normal"])
    b.link(bsdf.outputs[0], b.out.inputs["Surface"])
    o.data.materials.clear()
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.material_index = 0
    return mat


# ------------------------------------------------------------------ export
def export(o, collisions, name, out_dir, meta):
    for x in bpy.context.view_layer.objects:
        x.select_set(False)
    o.select_set(True)
    for c in collisions:
        c.select_set(True)
    bpy.context.view_layer.objects.active = o
    fbx = os.path.join(out_dir, f"SM_{name}.fbx")
    bpy.ops.export_scene.fbx(filepath=fbx, use_selection=True, object_types={"MESH"},
                             apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS",
                             axis_forward="-Y", axis_up="Z", mesh_smooth_type="FACE",
                             use_tspace=True, path_mode="STRIP", embed_textures=False,
                             use_triangles=True)
    for img in bpy.data.images:
        if img.source == "FILE" and not img.packed_file:
            img.pack()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out_dir, f"SM_{name}.blend"), compress=True)
    dims = [round(d, 3) for d in o.dimensions]
    meta.update(name=name, fbx=f"SM_{name}.fbx", size_m=dims, tris=tri_count(o),
                collision=[c.name for c in collisions], material=f"M_{name}")
    with open(os.path.join(out_dir, "manifest.json"), "w") as f:
        json.dump(meta, f, indent=2)
    print(f"EXPORTED {name} size={dims} tris={tri_count(o)}")


# ------------------------------------------------------------------ preview
def render_preview(o, path, view_rot=(62, 0, 38), samples=64, res=(1400, 1000), obj_rot=None, fill=0.86):
    """Cycles preview on a warm dusty ground with a low gold sun."""
    sc = bpy.context.scene
    old = o.matrix_world.copy()
    if obj_rot:
        o.rotation_euler = tuple(math.radians(a) for a in obj_rot)
        bpy.context.view_layer.update()
        zmin = min((o.matrix_world @ v.co).z for v in o.data.vertices)
        o.location.z -= zmin
        bpy.context.view_layer.update()
    for c in list(sc.objects):
        if c.name.startswith("UCX_"):
            c.hide_render = True
    sc.render.engine = "CYCLES"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    w = sc.world
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background") or w.node_tree.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.75, 0.62, 0.48, 1)
    bg.inputs["Strength"].default_value = 0.55
    # ground
    bb = [o.matrix_world @ v.co for v in o.data.vertices]
    lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
    hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
    ctr = (lo + hi) / 2
    size = (hi - lo).length
    bpy.ops.mesh.primitive_plane_add(size=size * 8, location=(ctr.x, ctr.y, lo.z))
    g = bpy.context.object
    gm = bpy.data.materials.new("ground")
    gb = NB(gm)
    pb = gb.node("ShaderNodeBsdfPrincipled")
    gb._in(pb.inputs["Base Color"], gb.mixc(gb.noise(gb.obj, 4.0, 6), (0.33, 0.22, 0.12), (0.45, 0.32, 0.18)))
    pb.inputs["Roughness"].default_value = 0.95
    gb.link(pb.outputs[0], gb.out.inputs["Surface"])
    g.data.materials.append(gm)
    # sun + fill
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 4.0
    sun.data.color = (1.0, 0.86, 0.66)
    sun.data.angle = math.radians(3)
    sun.rotation_euler = (math.radians(55), 0, math.radians(-35))
    sc.collection.objects.link(sun)
    # camera framed on the bounding sphere
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 60
    sc.collection.objects.link(cam)
    sc.camera = cam
    rx, ry, rz = (math.radians(a) for a in view_rot)
    cam.rotation_euler = (rx, ry, rz)
    fwd = cam.rotation_euler.to_matrix() @ Vector((0, 0, -1))
    rad = size / 2
    fov = 2 * math.atan(36 / 2 / cam.data.lens) * min(res) / max(res)
    dist = rad / math.sin(fov / 2) * fill
    cam.location = ctr - fwd * dist
    cam.data.clip_end = dist * 10
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    for x in (g, sun, cam):
        bpy.data.objects.remove(x)
    o.matrix_world = old
    print("RENDERED", path)
