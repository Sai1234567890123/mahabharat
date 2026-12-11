"""Concept rebuild kit: small, free building blocks for re-staging the 392 style-research concepts in cloud Blender.

Runs on `pip install bpy` (Blender 5.3 as a Python module), Cycles on CPU. No EEVEE (the cloud has no EGL).
Each concept lives in specs/CON-xxxx.py as `build(k)` that calls this kit, plus a CHECKLIST that check.py scores.

Axes: ground is the XY plane, +Z up. Heroes face -Y (anim_lib convention). Kit chariots/horse teams face -Y too.
Every visible piece gets a TAG (k.tag(obj, "wheel")); the checklist names tags and check.py measures how much of the
frame each tag covers, so "spoked wheel in the foreground" becomes a number, not a guess.
"""
from __future__ import annotations

import math
import pathlib
import random
import sys

import bpy  # noqa: I001  (bpy must load before addon_utils)
import addon_utils
import bmesh
from mathutils import Euler, Matrix, Vector

HERE = pathlib.Path(__file__).resolve().parent
BLENDER_TOOLS = HERE.parent
STUDIO = BLENDER_TOOLS.parent.parent
sys.path.insert(0, str(BLENDER_TOOLS))

import os  # noqa: E402
# Kit meshes (SM_krk_*.blend). A fresh container has none: rebuild them free with
#   python3 world/kurukshetra/hero/build_hero.py /home/user/krk_blend --no-render   (about 1 minute)
KIT_DIRS = [pathlib.Path(d) for d in (os.environ.get("KRK_KIT_DIR", ""), "/home/user/krk_blend") if d] + \
    [pathlib.Path("/mnt/project-files/kurukshetra/hero/blend"), STUDIO / "assets/kurukshetra_kit"]


def kit_dir():
    """first kit folder that holds the meshes (karna_chariot.py hard-codes one path: we point it here)"""
    for d in KIT_DIRS:
        if (d / "SM_krk_rank_chariot.blend").exists():
            return d
    return KIT_DIRS[-1]


try:  # make karna_chariot / horse_team load from the same folder
    import karna_chariot as _kc
    _kc.KIT = kit_dir()
except Exception:  # noqa: BLE001
    pass
HEROES = {
    "arjuna": (STUDIO / "cast/arjuna/model/rig/arjuna_hero_v4.blend", "ARJUNA"),
    "karna": (STUDIO / "cast/karna/model/rig/karna_hero_v4.blend", "KARNA"),
    "krishna": (STUDIO / "cast/krishna/model/rig/krishna_hero_v3.blend", "KRISHNA"),
}

TAGS: dict[str, int] = {}
DEFAULT_RES = (960, 540)      # build.py sets (540, 960) for vertical reel rebuilds


# ---------------------------------------------------------------------------------------------------------------- setup
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    addon_utils.enable("cycles", default_set=True)
    TAGS.clear()


def tag(obj, name):
    """mark an object (and its children) as part of a checklist tag; also takes a list of objects"""
    if isinstance(obj, (list, tuple)):
        for o in obj:
            tag(o, name)
        return obj
    if name not in TAGS:
        TAGS[name] = len(TAGS) + 1
    objs = [obj] + list(obj.children_recursive)
    rigs = [o for o in objs if o.type == "ARMATURE"]
    if rigs:                                   # skinned meshes that are not parented to their rig
        for o in bpy.data.objects:
            if any(m.type == "ARMATURE" and m.object in rigs for m in getattr(o, "modifiers", [])):
                objs += [o] + list(o.children_recursive)
    for o in objs:
        o["tag"] = name
        o.pass_index = TAGS[name]
    return obj


def link(obj, coll=None):
    (coll or bpy.context.scene.collection).objects.link(obj)
    return obj


def render_setup(width=None, height=None, samples=20, style="3d", exposure=0.0, look="AgX - Medium High Contrast"):
    """style: 3d | anime (freestyle ink lines; pair with post(posterize=...)) | painterly (pair with post(kuwahara=...))
    | photoreal. Width/height default to 960x540 for concepts, 540x960 for reels."""
    width, height = width or DEFAULT_RES[0], height or DEFAULT_RES[1]
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.render.compositor_device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.volume_bounces = 0
    sc.cycles.transparent_max_bounces = 8
    sc.cycles.use_adaptive_sampling = True
    sc.render.resolution_x, sc.render.resolution_y = width, height
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = look
    except TypeError:
        pass
    sc.view_settings.exposure = exposure
    sc.view_layers[0].use_pass_mist = True
    sc["style"] = style
    if style == "anime":             # Freestyle needs a GPU context (crashes headless): ink comes from post(ink=...)
        sc.view_layers[0].use_pass_normal = True
    return sc


# ------------------------------------------------------------------------------------------------------------ materials
def mat(name, color=(0.8, 0.8, 0.8), rough=0.6, metal=0.0, emit=None, emit_strength=0.0, alpha=1.0, spec=0.5):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color[:3], 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    if emit is not None:
        b.inputs["Emission Color"].default_value = (*emit[:3], 1)
        b.inputs["Emission Strength"].default_value = emit_strength
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    return m


def mat_noise(name, c1, c2, scale=4.0, rough=0.7, metal=0.0, bump=0.3, detail=6.0):
    """two-tone procedural surface (stone, sandstone, bronze, dirt) with bump"""
    m = mat(name, c1, rough, metal)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].color = (*c1[:3], 1)
    r.color_ramp.elements[1].color = (*c2[:3], 1)
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    nt.links.new(n.outputs["Fac"], r.inputs["Fac"])
    nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(n.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def emission(name, color, strength=5.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color[:3], 1)
    em.inputs["Strength"].default_value = strength
    if alpha < 1:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader")
        mx.inputs[0].default_value = alpha
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
    else:
        nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def glow_falloff(name, color, strength=6.0, power=2.0):
    """emission that fades toward silhouette edges (halo discs, light cones): bright core, soft edge, no hard rim"""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = power
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color[:3], 1)
    em.inputs["Strength"].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Facing"], inv.inputs[1])
    nt.links.new(inv.outputs[0], pw.inputs[0])
    nt.links.new(pw.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def silhouette_mat(name="silhouette", color=(0.015, 0.012, 0.012)):
    return mat(name, color, rough=1.0, spec=0.0)


def set_mat(obj, m):
    for o in [obj] + list(obj.children_recursive):
        if o.type == "MESH":
            o.data.materials.clear()
            o.data.materials.append(m)
    return obj


# -------------------------------------------------------------------------------------------------------------- primitives
def mesh_obj(name, bm, m=None, smooth=False):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        me.shade_smooth()
    o = bpy.data.objects.new(name, me)
    link(o)
    if m:
        o.data.materials.append(m)
    return o


def box(name, size, loc, m=None, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    o = mesh_obj(name, bm, m)
    o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    return o


def cyl(name, r, h, loc, m=None, seg=24, r2=None, rot=(0, 0, 0), smooth=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    bmesh.ops.translate(bm, vec=(0, 0, h / 2), verts=bm.verts)
    o = mesh_obj(name, bm, m, smooth)
    o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    return o


def sphere(name, r, loc, m=None, seg=24, scale=(1, 1, 1), smooth=True):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(8, seg // 2), radius=r)
    o = mesh_obj(name, bm, m, smooth)
    o.location = loc
    o.scale = scale
    return o


def torus(name, R, r, loc, m=None, rot=(0, 0, 0), seg=64, minor=12, scale=(1, 1, 1)):
    bm = bmesh.new()
    verts = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        ring = []
        for j in range(minor):
            b = 2 * math.pi * j / minor
            p = Vector(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
            ring.append(bm.verts.new(p))
        verts.append(ring)
    for i in range(seg):
        for j in range(minor):
            a, b = verts[i][j], verts[(i + 1) % seg][j]
            c, d = verts[(i + 1) % seg][(j + 1) % minor], verts[i][(j + 1) % minor]
            bm.faces.new((a, b, c, d))
    o = mesh_obj(name, bm, m, True)
    o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    o.scale = scale
    return o


def disc(name, r, loc, m=None, rot=(0, 0, 0), seg=48):
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, segments=seg, radius=r)
    o = mesh_obj(name, bm, m)
    o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    return o


def plane(name, sx, sy, loc, m=None, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    bmesh.ops.scale(bm, vec=(sx, sy, 1), verts=bm.verts)
    o = mesh_obj(name, bm, m)
    o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    return o


def ribbon(name, pts, widths, m=None, up=(0, 0, 1)):
    """flat strip through points (smears, light streaks, banners); widths per point"""
    bm = bmesh.new()
    up = Vector(up)
    left, right = [], []
    for i, p in enumerate(pts):
        p = Vector(p)
        t = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
        side = t.cross(up).normalized() * widths[i] * 0.5
        left.append(bm.verts.new(p - side)); right.append(bm.verts.new(p + side))
    for i in range(len(pts) - 1):
        bm.faces.new((left[i], right[i], right[i + 1], left[i + 1]))
    return mesh_obj(name, bm, m)


def join(objs, name):
    """join parts into one object with an identity transform (parts keep their world placement)"""
    objs = [o for o in objs if o is not None]
    for o in objs:
        o.data.transform(o.matrix_basis)
        o.matrix_basis.identity()
    with bpy.context.temp_override(active_object=objs[0], selected_editable_objects=objs, object=objs[0]):
        bpy.ops.object.join()
    objs[0].name = name
    return objs[0]


def scatter(fn, n, seed=0):
    rnd = random.Random(seed)
    return [fn(i, rnd) for i in range(n)]


# ---------------------------------------------------------------------------------------------------------------- world
def world_sky(zenith, horizon, ground=None, strength=1.0, sun_dir=None, sun_color=(1, 0.8, 0.5), sun_glow=0.0,
              glow_size=0.15, stars=0.0, star_color=(0.8, 0.85, 1.0)):
    """gradient sky (horizon -> zenith), optional soft sun glow and starfield; lights the scene a little"""
    w = bpy.data.worlds.new("Sky")
    bpy.context.scene.world = w
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    el = ramp.color_ramp.elements
    el[0].position, el[0].color = 0.0, (*(ground or horizon)[:3], 1)
    el[1].position, el[1].color = 1.0, (*zenith[:3], 1)
    mid = el.new(0.5); mid.color = (*horizon[:3], 1)
    if ground is not None:
        e = el.new(0.49); e.color = (*horizon[:3], 1)
    mp = nt.nodes.new("ShaderNodeMapRange")       # z in -0.5..0.5 -> 0..1 (zenith colour reached 30 deg up)
    mp.inputs["From Min"].default_value = -0.5
    mp.inputs["From Max"].default_value = 0.5
    nt.links.new(sep.outputs["Z"], mp.inputs["Value"])
    nt.links.new(mp.outputs["Result"], ramp.inputs["Fac"])
    col = ramp.outputs["Color"]
    if sun_dir is not None and sun_glow > 0:
        d = Vector(sun_dir).normalized()
        dot = nt.nodes.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"
        dot.inputs[1].default_value = d
        nt.links.new(tc.outputs["Generated"], dot.inputs[0])
        g = nt.nodes.new("ShaderNodeMapRange")
        g.inputs["From Min"].default_value = 1.0 - glow_size
        g.inputs["From Max"].default_value = 1.0
        g.interpolation_type = "SMOOTHSTEP"
        nt.links.new(dot.outputs["Value"], g.inputs["Value"])
        mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = sun_glow
        nt.links.new(g.outputs["Result"], mul.inputs[0])
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "ADD"
        mix.inputs["B"].default_value = (*sun_color[:3], 1)
        nt.links.new(mul.outputs[0], mix.inputs["Factor"])
        nt.links.new(col, mix.inputs["A"])
        col = mix.outputs["Result"]
    if stars > 0:
        vor = nt.nodes.new("ShaderNodeTexVoronoi")
        vor.inputs["Scale"].default_value = 420.0
        vor.feature = "F1"
        st = nt.nodes.new("ShaderNodeMapRange")
        st.inputs["From Min"].default_value = 0.06
        st.inputs["From Max"].default_value = 0.0
        nt.links.new(tc.outputs["Generated"], vor.inputs["Vector"])
        nt.links.new(vor.outputs["Distance"], st.inputs["Value"])
        pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 6.0
        nt.links.new(st.outputs["Result"], pw.inputs[0])
        mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = stars
        nt.links.new(pw.outputs[0], mul.inputs[0])
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "ADD"
        mix.inputs["B"].default_value = (*star_color[:3], 1)
        nt.links.new(mul.outputs[0], mix.inputs["Factor"])
        nt.links.new(col, mix.inputs["A"])
        col = mix.outputs["Result"]
    nt.links.new(col, bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    nt.links.new(bg.outputs[0], out.inputs["Surface"])
    return w


def sun(azimuth, elevation, color=(1, 0.9, 0.75), strength=4.0, angle=2.0):
    """azimuth: degrees, 0 = light comes FROM -Y (front, behind camera at -Y), 180 = from +Y (backlight)"""
    d = bpy.data.lights.new("Sun", "SUN")
    d.energy = strength
    d.color = color
    d.angle = math.radians(angle)
    o = link(bpy.data.objects.new("Sun", d))
    az, el = math.radians(azimuth), math.radians(elevation)
    src = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    o.rotation_euler = (-src).to_track_quat("-Z", "Y").to_euler()
    return o


def light(kind, loc, color=(1, 1, 1), energy=100.0, size=1.0, target=None, spot=45.0, blend=0.3):
    d = bpy.data.lights.new(kind, kind)
    d.energy = energy
    d.color = color
    if kind in ("POINT", "SPOT"):
        d.shadow_soft_size = size
    if kind == "AREA":
        d.size = size
    if kind == "SPOT":
        d.spot_size = math.radians(spot)
        d.spot_blend = blend
    o = link(bpy.data.objects.new(kind, d))
    o.location = loc
    if target is not None:
        o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def ground(size=400, c1=(0.35, 0.26, 0.17), c2=(0.5, 0.38, 0.25), scale=0.6, rough=0.95, loc=(0, 0, 0), bump=0.4):
    o = plane("Ground", size, size, loc, mat_noise("ground", c1, c2, scale=scale, rough=rough, bump=bump))
    return tag(o, "ground")


def volume_box(size, center, density=0.02, color=(1, 1, 1), anisotropy=0.6, name="fog", emit=None, emit_strength=0.0):
    """real volumetric scattering, for god rays and light shafts (slow: keep it small and samples low)"""
    o = box(name, size, center)
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    v = nt.nodes.new("ShaderNodeVolumePrincipled")
    v.inputs["Density"].default_value = density
    v.inputs["Color"].default_value = (*color[:3], 1)
    v.inputs["Anisotropy"].default_value = anisotropy
    if emit is not None:
        v.inputs["Emission Color"].default_value = (*emit[:3], 1)
        v.inputs["Emission Strength"].default_value = emit_strength
    nt.links.new(v.outputs[0], out.inputs["Volume"])
    o.data.materials.append(m)
    o.visible_shadow = False
    return o


def cloud_blobs(center, spread, n, r=(2, 5), color=(0.05, 0.05, 0.06), density=1.5, seed=0, name="cloud"):
    """dark billowing cloud masses: noise-driven volume spheres"""
    rnd = random.Random(seed)
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    v = nt.nodes.new("ShaderNodeVolumePrincipled")
    v.inputs["Color"].default_value = (*color[:3], 1)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.2; nz.inputs["Detail"].default_value = 8
    grad = nt.nodes.new("ShaderNodeTexGradient"); grad.gradient_type = "SPHERICAL"
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.12; mr.inputs["From Max"].default_value = 0.45
    mr.inputs["To Max"].default_value = density
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], grad.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], mul.inputs[0])
    nt.links.new(grad.outputs["Fac"], mul.inputs[1])
    nt.links.new(mul.outputs[0], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], v.inputs["Density"])
    nt.links.new(v.outputs[0], out.inputs["Volume"])
    objs = []
    for i in range(n):
        rr = rnd.uniform(*r)
        c = Vector(center) + Vector([rnd.uniform(-s, s) for s in spread])
        o = sphere(f"{name}{i}", 1.0, c, m, seg=16, scale=(rr * 1.3, rr, rr * 0.8))
        o.visible_shadow = True
        objs.append(o)
    return objs


# ------------------------------------------------------------------------------------------------------- architecture
def pillar(loc, h=8.0, r=0.45, m=None, bands=5, name="pillar"):
    """carved column: base plinth, shaft with ring bands, bracket capital"""
    x, y, z = loc
    parts = [box(name + "_base", (r * 3, r * 3, r * 1.2), (x, y, z + r * 0.6), m),
             cyl(name + "_shaft", r, h, (x, y, z + r * 1.2), m, seg=16, r2=r * 0.88)]
    for i in range(bands):
        zz = z + r * 1.2 + h * (0.12 + 0.76 * i / max(1, bands - 1))
        parts.append(torus(name + f"_band{i}", r * 1.02, r * 0.12, (x, y, zz), m, seg=24, minor=6))
    parts.append(cyl(name + "_cap", r * 1.25, r * 0.6, (x, y, z + r * 1.2 + h), m, seg=16, r2=r * 1.6))
    parts.append(box(name + "_abacus", (r * 3.4, r * 3.4, r * 0.5), (x, y, z + r * 2.05 + h), m))
    return join(parts, name)


def arch(p0, p1, rise, thick, m=None, name="arch", seg=16, pointed=0.0):
    """stone arch spanning p0 -> p1 (tops of two columns); pointed > 0 gives an ogee/Indo-Islamic point"""
    p0, p1 = Vector(p0), Vector(p1)
    mid = (p0 + p1) / 2
    half = (p1 - p0).length / 2
    axis = (p1 - p0).normalized()
    pts = []
    for i in range(seg + 1):
        a = math.pi * i / seg
        z = math.sin(a) * rise + pointed * (1 - abs(math.cos(a))) ** 3 * rise * 0.5 * (math.sin(a) ** 8)
        pts.append(mid + axis * (-math.cos(a) * half) + Vector((0, 0, z)))
    side = axis.cross(Vector((0, 0, 1))).normalized() * thick / 2
    bm = bmesh.new()
    rows = []
    for p in pts:
        rows.append([bm.verts.new(p - side), bm.verts.new(p + side), bm.verts.new(p + side + Vector((0, 0, thick))),
                     bm.verts.new(p - side + Vector((0, 0, thick)))])
    for i in range(len(rows) - 1):
        for j in range(4):
            bm.faces.new((rows[i][j], rows[i][(j + 1) % 4], rows[i + 1][(j + 1) % 4], rows[i + 1][j]))
    return mesh_obj(name, bm, m)


def hall(length=40, width=14, h=9, spacing=5, m=None, wall_m=None, arches=True, back_wall=True, roof=True, name="hall"):
    """symmetric pillared hall along +Y (camera at -Y looks down the nave)"""
    objs = []
    n = int(length // spacing)
    for side in (-1, 1):
        prev = None
        for i in range(n):
            y = i * spacing
            p = pillar((side * width / 2, y, 0), h, 0.5, m, name=f"{name}_p{side}_{i}")
            objs.append(p)
            top = (side * width / 2, y, h + 1.4)
            if arches and prev is not None:
                objs.append(arch(prev, top, spacing * 0.35, 0.6, m, name=f"{name}_a{side}_{i}", pointed=1.0))
            prev = top
        if back_wall:
            objs.append(box(f"{name}_wall{side}", (0.6, length + 4, h + 6), (side * (width / 2 + 3), length / 2 - 2, (h + 6) / 2),
                            wall_m or m))
    if arches:
        for i in range(n):
            y = i * spacing
            objs.append(arch((-width / 2, y, h + 1.4), (width / 2, y, h + 1.4), width * 0.33, 0.6, m, name=f"{name}_x{i}",
                             pointed=1.0))
    if back_wall:
        objs.append(box(f"{name}_end", (width + 8, 0.8, h + 8), (0, n * spacing + 1, (h + 8) / 2), wall_m or m))
    if roof:
        objs.append(box(f"{name}_roof", (width + 8, length + 6, 0.8), (0, length / 2 - 2, h + 1.4 + width * 0.33 + 1.2), wall_m or m))
    return objs


def guardian_statue(loc, h=30.0, m=None, face=0.0, weapon="gada", name="guardian"):
    """colossal standing dvarapala: stepped plinth, legs, torso, broad shoulders, tall crown, arm resting on a mace"""
    x, y, z = loc
    s = h / 30.0
    P = []
    P.append(box(name + "_plinth1", (9 * s, 9 * s, 2 * s), (0, 0, 1 * s), m))
    P.append(box(name + "_plinth2", (7 * s, 7 * s, 1.5 * s), (0, 0, 2.75 * s), m))
    for sx in (-1, 1):
        P.append(cyl(name + f"_leg{sx}", 1.0 * s, 9 * s, (sx * 1.4 * s, 0, 3.5 * s), m, seg=12, r2=1.25 * s))
        P.append(box(name + f"_foot{sx}", (1.6 * s, 2.6 * s, 0.9 * s), (sx * 1.4 * s, -0.6 * s, 3.9 * s), m))
    P.append(cyl(name + "_dhoti", 3.0 * s, 4.5 * s, (0, 0, 9.5 * s), m, seg=20, r2=2.4 * s))
    P.append(cyl(name + "_waist", 2.2 * s, 2.0 * s, (0, 0, 14 * s), m, seg=20, r2=2.6 * s))
    P.append(sphere(name + "_chest", 3.0 * s, (0, 0, 18.5 * s), m, seg=20, scale=(1.25, 0.8, 1.15)))
    P.append(torus(name + "_belt", 2.4 * s, 0.35 * s, (0, 0, 14.2 * s), m, seg=24, minor=6))
    for sx in (-1, 1):
        P.append(sphere(name + f"_shoulder{sx}", 1.5 * s, (sx * 3.6 * s, 0, 20.5 * s), m, seg=16))
        P.append(torus(name + f"_armlet{sx}", 1.0 * s, 0.25 * s, (sx * 4.0 * s, 0, 18.4 * s), m, rot=(0, 90 * sx - 70 * sx, 0), seg=16, minor=6))
        P.append(cyl(name + f"_uarm{sx}", 0.95 * s, 5.5 * s, (sx * 3.9 * s, 0, 15.2 * s), m, seg=12, rot=(0, -12 * sx, 0)))
        P.append(cyl(name + f"_farm{sx}", 0.85 * s, 5 * s, (sx * 4.6 * s, -1.2 * s, 11.0 * s), m, seg=12, rot=(30, -10 * sx, 0)))
    P.append(sphere(name + "_neck", 1.2 * s, (0, 0, 22 * s), m, seg=12))
    P.append(sphere(name + "_head", 1.9 * s, (0, -0.2 * s, 24.0 * s), m, seg=20, scale=(1, 1, 1.15)))
    P.append(cyl(name + "_crown", 1.9 * s, 4.2 * s, (0, 0, 25.4 * s), m, seg=16, r2=0.7 * s))
    P.append(disc(name + "_prabha", 4.8 * s, (0, 1.6 * s, 24.5 * s), m, rot=(90, 0, 0), seg=40))
    P.append(torus(name + "_prabha_rim", 4.8 * s, 0.35 * s, (0, 1.6 * s, 24.5 * s), m, rot=(90, 0, 0), seg=40, minor=6))
    if weapon == "gada":
        P.append(cyl(name + "_gada_shaft", 0.35 * s, 11 * s, (5.2 * s, -2.0 * s, 3.5 * s), m, seg=10))
        P.append(sphere(name + "_gada_head", 1.7 * s, (5.2 * s, -2.0 * s, 15.5 * s), m, seg=16, scale=(1, 1, 1.25)))
    g = join(P, name)
    g.location = (x, y, z)
    g.rotation_euler = (0, 0, math.radians(face))
    return g


def spire(loc, h=20.0, r=4.0, m=None, tiers=9, name="shikhara"):
    """nagara-style temple spire: stacked shrinking amalaka-banded tiers with a kalasha top"""
    x, y, z = loc
    P = [box(name + "_base", (r * 2.4, r * 2.4, h * 0.22), (0, 0, h * 0.11), m)]
    zz = h * 0.22
    for i in range(tiers):
        f = 1 - i / tiers
        th = h * 0.7 / tiers
        P.append(cyl(name + f"_t{i}", r * (0.35 + 0.75 * f), th, (0, 0, zz), m, seg=8, r2=r * (0.35 + 0.75 * (f - 1 / tiers))))
        zz += th
    P.append(sphere(name + "_amalaka", r * 0.45, (0, 0, zz + r * 0.2), m, seg=16, scale=(1, 1, 0.45)))
    P.append(cyl(name + "_kalasha", r * 0.12, h * 0.08, (0, 0, zz + r * 0.35), m, seg=8, r2=0.01))
    o = join(P, name)
    o.location = (x, y, z)
    return o


def stepwell(loc, size=24.0, depth=10.0, steps=10, m=None, name="stepwell"):
    """inverted stepped pyramid pit (chand baori style) seen from above"""
    x, y, z = loc
    P = []
    for i in range(steps):
        s = size * (1 - i / steps * 0.75)
        P.append(box(name + f"_s{i}", (s, s, depth / steps), (0, 0, -i * depth / steps), m))
    P.append(box(name + "_water", (size * 0.25, size * 0.25, 0.1), (0, 0, -depth + 0.2),
                 mat("well_water", (0.05, 0.12, 0.12), 0.05, spec=0.9)))
    # pit is drawn as rings of steps: subtract by building frame rings instead of solid boxes
    o = join(P, name)
    o.location = (x, y, z)
    return o


def city_blocks(center, extent, n=300, h=(3, 12), m=None, seed=0, avoid=(), name="city"):
    """low-rise sandstone city fabric: flat-roofed houses with parapets; avoid = [(x, y, radius)]"""
    rnd = random.Random(seed)
    P = []
    cx, cy = center
    for i in range(n):
        x, y = cx + rnd.uniform(-extent[0], extent[0]), cy + rnd.uniform(-extent[1], extent[1])
        if any((x - ax) ** 2 + (y - ay) ** 2 < ar * ar for ax, ay, ar in avoid):
            continue
        w, d, hh = rnd.uniform(4, 10), rnd.uniform(4, 10), rnd.uniform(*h)
        P.append(box(f"{name}{i}", (w, d, hh), (x, y, hh / 2), m, rot=(0, 0, rnd.choice((0, 90)) + rnd.uniform(-4, 4))))
    return join(P, name)


# ------------------------------------------------------------------------------------------------------------- nature
def tree(loc, h=14, trunk_r=1.0, canopy_r=8, bark=None, leaf=None, seed=0, roots=0, name="tree", canopy_blobs=14,
         flat=0.55):
    """broad old tree (banyan / shami): leaning trunk, a few limbs, clumped canopy, optional hanging aerial roots"""
    rnd = random.Random(seed)
    x, y, z = loc
    P = [cyl(name + "_trunk", trunk_r, h * 0.65, (0, 0, 0), bark, seg=14, r2=trunk_r * 0.65,
             rot=(rnd.uniform(-5, 5), rnd.uniform(-5, 5), 0))]
    for i in range(5):
        a = rnd.uniform(0, 2 * math.pi)
        P.append(cyl(name + f"_limb{i}", trunk_r * 0.4, h * 0.45, (0, 0, h * 0.5), bark, seg=8, r2=trunk_r * 0.15,
                     rot=(math.degrees(math.cos(a)) * 0.9, math.degrees(math.sin(a)) * 0.9, 0)))
    for i in range(roots):
        rx, ry = rnd.uniform(-canopy_r * 0.8, canopy_r * 0.8), rnd.uniform(-canopy_r * 0.8, canopy_r * 0.8)
        P.append(cyl(name + f"_root{i}", rnd.uniform(0.05, 0.22), h * rnd.uniform(0.55, 0.85), (rx, ry, 0), bark, seg=6,
                     r2=0.04))
    t = join(P, name + "_wood")
    t.location = loc
    C = []
    for i in range(canopy_blobs):
        a, rr = rnd.uniform(0, 2 * math.pi), rnd.uniform(0, canopy_r * 0.8)
        cr = rnd.uniform(canopy_r * 0.3, canopy_r * 0.55)
        C.append(sphere(name + f"_leaf{i}", cr, (x + math.cos(a) * rr, y + math.sin(a) * rr, z + h * rnd.uniform(0.8, 1.05)),
                        leaf, seg=12, scale=(1, 1, flat)))
    c = join(C, name + "_canopy")
    displace(c, 0.9, 1.4, seed)
    return t, c


def displace(o, strength=0.5, size=1.0, seed=0):
    tex = bpy.data.textures.new(o.name + "_disp", "CLOUDS")
    tex.noise_scale = size
    d = o.modifiers.new("disp", "DISPLACE")
    d.texture = tex
    d.strength = strength
    sub = o.modifiers.new("sub", "SUBSURF")
    sub.levels = sub.render_levels = 1
    o.modifiers.move(1, 0)
    return o


def fern_card(loc, size=3.0, m=None, rot=(90, 0, 0), seed=0, fronds=7, name="fern"):
    """dark foreground fern silhouette: fan of pinnate fronds as a flat mesh (for framing)"""
    rnd = random.Random(seed)
    bm = bmesh.new()
    for f in range(fronds):
        a = math.radians(-70 + 140 * f / max(1, fronds - 1) + rnd.uniform(-8, 8))
        L = size * rnd.uniform(0.7, 1.0)
        bend = rnd.uniform(0.15, 0.35)
        spine = [Vector((math.sin(a) * L * t + bend * L * t * t * math.sin(a), 0, math.cos(a) * L * t - bend * L * t * t))
                 for t in [i / 14 for i in range(15)]]
        for i in range(len(spine) - 1):
            p, q = spine[i], spine[i + 1]
            d = (q - p).normalized()
            nrm = Vector((d.z, 0, -d.x))
            w = size * 0.06 * (1 - i / 14) + 0.01
            leaf = size * 0.13 * math.sin(math.pi * (i + 1) / 15)
            vs = [bm.verts.new(p + nrm * w), bm.verts.new(p - nrm * w), bm.verts.new(q - nrm * w * 0.9), bm.verts.new(q + nrm * w * 0.9)]
            bm.faces.new(vs)
            for sgn in (1, -1):   # leaflets
                b = p + d * 0.02
                tip = b + nrm * sgn * leaf + d * leaf * 0.4
                vs = [bm.verts.new(b), bm.verts.new(b + d * leaf * 0.35), bm.verts.new(tip)]
                bm.faces.new(vs)
    o = mesh_obj(name, bm, m)
    o.location = loc
    o.rotation_euler = [math.radians(r) for r in rot]
    return o


def grass(center, extent, n=6000, h=(0.4, 1.1), m=None, seed=0, name="grass", lean=0.25):
    """tall grass blades as one mesh of thin bent triangles"""
    rnd = random.Random(seed)
    bm = bmesh.new()
    cx, cy = center
    for i in range(n):
        x, y = cx + rnd.uniform(-extent[0], extent[0]), cy + rnd.uniform(-extent[1], extent[1])
        hh = rnd.uniform(*h)
        a = rnd.uniform(0, math.pi)
        w = rnd.uniform(0.02, 0.05)
        lx, ly = rnd.uniform(-lean, lean) * hh, rnd.uniform(-lean, lean) * hh
        dx, dy = math.cos(a) * w, math.sin(a) * w
        v = [bm.verts.new((x - dx, y - dy, 0)), bm.verts.new((x + dx, y + dy, 0)),
             bm.verts.new((x + lx * 0.5 + dx * 0.5, y + ly * 0.5 + dy * 0.5, hh * 0.6)),
             bm.verts.new((x + lx, y + ly, hh)), bm.verts.new((x + lx * 0.5 - dx * 0.5, y + ly * 0.5 - dy * 0.5, hh * 0.6))]
        bm.faces.new((v[0], v[1], v[2], v[4]))
        bm.faces.new((v[4], v[2], v[3]))
    return mesh_obj(name, bm, m)


def mountains(center, width, height, depth=40, m=None, seed=0, name="mountains", peaks=7):
    rnd = random.Random(seed)
    P = []
    for i in range(peaks):
        x = center[0] + (i / max(1, peaks - 1) - 0.5) * width + rnd.uniform(-width * 0.05, width * 0.05)
        hh = height * rnd.uniform(0.55, 1.0)
        P.append(cyl(f"{name}{i}", width / peaks * rnd.uniform(0.9, 1.5), hh, (x, center[1] + rnd.uniform(-depth, depth), 0), m,
                     seg=7, r2=width / peaks * 0.05, smooth=False))
    o = join(P, name)
    displace(o, height * 0.06, 6.0, seed)
    return o


# -------------------------------------------------------------------------------------------------------------- props
def kit(name, loc=(0, 0, 0), face=0.0, scale=1.0, m=None):
    """append a Kurukshetra kit mesh (SM_krk_*), faced in degrees about Z (kit front is -Y)"""
    for d in KIT_DIRS:
        p = d / f"SM_{name}.blend"
        if p.exists():
            break
    else:
        raise FileNotFoundError(name)
    with bpy.data.libraries.load(str(p), link=False) as (src, dst):
        dst.objects = list(src.objects)
    root = bpy.data.objects.new(name, None)
    link(root)
    for o in dst.objects:
        link(o)
        if o.parent is None:
            o.parent = root
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(face))
    root.scale = (scale, scale, scale)
    if m is not None:
        set_mat(root, m)
    return root


def instance(src_root, loc, face=0.0, scale=1.0):
    """cheap copy of a kit asset (shares mesh data)"""
    root = bpy.data.objects.new(src_root.name + "_i", None)
    link(root)
    for o in src_root.children:
        c = o.copy()
        link(c)
        c.parent = root
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(face))
    root.scale = (scale, scale, scale)
    return root


def wheel(loc, r=1.4, spokes=12, m=None, rim_m=None, face=0.0, name="wheel"):
    """spoked chariot wheel (axis along X by default)"""
    P = [torus(name + "_rim", r, r * 0.07, (0, 0, 0), rim_m or m, rot=(0, 90, 0), seg=48, minor=8),
         torus(name + "_tyre", r * 1.02, r * 0.05, (0, 0, 0), rim_m or m, rot=(0, 90, 0), seg=48, minor=6),
         cyl(name + "_hub", r * 0.16, r * 0.5, (-r * 0.25, 0, 0), m, rot=(0, 90, 0), seg=16)]
    for i in range(spokes):
        a = 360 * i / spokes
        sp = cyl(name + f"_sp{i}", r * 0.035, r, (0, 0, 0), m, seg=6, r2=r * 0.025)
        sp.rotation_euler = (math.radians(a), 0, 0)
        P.append(sp)
    for i in range(spokes):   # lotus petals on the hub face
        a = 2 * math.pi * i / spokes
        P.append(sphere(name + f"_pet{i}", r * 0.06, (r * 0.08, math.cos(a) * r * 0.22, math.sin(a) * r * 0.22), rim_m or m, seg=8,
                        scale=(0.4, 1, 1.8)))
    w = join(P, name)
    w.location = loc
    w.rotation_euler = (0, 0, math.radians(face))
    return w


def sword(loc, length=1.0, m=None, rot=(0, 0, 0), name="sword"):
    P = [box(name + "_blade", (0.05, 0.012, length), (0, 0, length / 2 + 0.12), m),
         box(name + "_guard", (0.22, 0.04, 0.03), (0, 0, 0.11), m),
         cyl(name + "_grip", 0.018, 0.12, (0, 0, -0.01), m, seg=8)]
    s = join(P, name)
    s.location = loc
    s.rotation_euler = [math.radians(a) for a in rot]
    return s


def arrow(p0, p1, r=0.012, m=None, head_m=None, name="arrow"):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    L = d.length
    shaft = cyl(name + "_shaft", r, L * 0.9, (0, 0, 0), m, seg=8)
    head = cyl(name + "_head", r * 3.2, L * 0.1, (0, 0, L * 0.9), head_m or m, seg=8, r2=0.0)
    fl = box(name + "_fletch", (r * 8, r * 0.5, L * 0.08), (0, 0, L * 0.06), m)
    a = join([shaft, head, fl], name)
    a.location = p0
    a.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return a


def bow(loc, h=1.7, m=None, rot=(0, 0, 0), string_m=None, name="bow", draw=0.0):
    """recurved bow in the XZ plane; draw pulls the string back along +X"""
    pts = []
    for i in range(21):
        t = i / 20 * 2 - 1
        x = -0.18 * h * (1 - t * t) + 0.05 * h * (abs(t) ** 6)
        pts.append((x, 0, t * h / 2))
    limb = ribbon(name + "_limb", pts, [0.035 * (1.2 - abs(i / 10 - 1) * 0.7) for i in range(21)], m, up=(0, 1, 0))
    sol = limb.modifiers.new("sol", "SOLIDIFY"); sol.thickness = 0.03
    tips = (Vector(pts[0]), Vector(pts[-1]))
    nock = Vector((0.06 * h + draw, 0, 0))
    s1 = ribbon(name + "_str1", [tips[0], nock], [0.006, 0.006], string_m or m, up=(0, 1, 0))
    s2 = ribbon(name + "_str2", [nock, tips[1]], [0.006, 0.006], string_m or m, up=(0, 1, 0))
    b = join([limb, s1, s2], name)
    b.location = loc
    b.rotation_euler = [math.radians(a) for a in rot]
    return b


# ---------------------------------------------------------------------------------------------------------------- heroes
POSES = {}


def pose(fn):
    POSES[fn.__name__] = fn
    return fn


@pose
def stand(h):
    from moves import arm, DOWN
    arm(h, "L", *DOWN); arm(h, "R", *DOWN)


@pose
def bow_full_draw(h):
    import moves
    moves.bow_draw(h, 1.6)


@pose
def arms_raised(h):
    """reverent awe: both forearms lifted, palms up and out"""
    from moves import arm
    for s in "LR":
        arm(h, s, (0.45, -0.35, -0.3), (0.35, -0.6, 0.7), (0.3, -0.5, 0.8))
    h.turn("head", "X", -14)


@pose
def braced(h):
    """charioteer bracing: feet wide, leaning back, both fists forward at the reins"""
    from moves import arm
    h.move("foot_ik.L", (0.15, -0.15, 0)); h.move("foot_ik.R", (-0.15, 0.12, 0))
    h.move("torso", (0, 0.06, -0.08))
    h.turn("chest", "X", 10, keep=True)
    for s in "LR":
        arm(h, s, (0.15, -0.6, -0.6), (0.05, -1, 0.05), (0, -1, 0))
    h.fingers("L", 80); h.fingers("R", 80)


@pose
def kneel(h):
    """kneeling on the right knee, hands joined at the chest (pranam)"""
    from moves import arm
    h.move("torso", (0, 0.05, -0.55))
    h.move("foot_ik.R", (0, 0.45, 0)); h.move("foot_ik.L", (0, -0.25, 0))
    for s in "LR":
        arm(h, s, (0.25, -0.4, -0.85), (-0.55, -0.55, 0.55), (-0.3, -0.2, 0.9))
    h.turn("head", "X", 12)


@pose
def mudra(h):
    """hands circling before the chest, weaving an astra mudra"""
    from moves import arm
    arm(h, "L", (0.3, -0.6, -0.6), (-0.3, -0.9, 0.3), (-0.4, -0.6, 0.6))
    arm(h, "R", (0.35, -0.55, -0.5), (-0.4, -0.8, -0.1), (-0.6, -0.6, -0.2))
    h.fingers("L", 20, spread=10); h.fingers("R", 35, point=True)
    h.turn("head", "X", 8)


@pose
def sword_draw(h):
    """sentry drawing a sword: right hand high across the body, left arm back, low stance"""
    from moves import arm
    h.move("torso", (0, 0, -0.18)); h.move("foot_ik.L", (0.2, -0.2, 0)); h.move("foot_ik.R", (-0.2, 0.2, 0))
    arm(h, "R", (-0.4, -0.5, 0.5), (-0.6, -0.4, 0.7), (-0.4, -0.3, 0.85))
    arm(h, "L", (0.6, 0.3, -0.5), (0.5, 0.2, -0.8), (0.4, 0.2, -0.9))
    h.fingers("R", 80)


@pose
def levitate(h):
    """divine levitation: arms open low, palms forward, chin up"""
    from moves import arm
    for s in "LR":
        arm(h, s, (0.75, -0.2, -0.6), (0.7, -0.5, -0.5), (0.6, -0.7, -0.4))
    h.fingers("L", 10, spread=12); h.fingers("R", 10, spread=12)
    h.turn("head", "X", -6)


def hero(who, loc=(0, 0, 0), face=0.0, pose_name="stand", scale=1.0, tag_name=None, silhouette=None):
    """a rigged series hero (anim_lib.Hero) in a named pose; silhouette = material to replace all of his materials"""
    from anim_lib import Hero
    path, t = HEROES[who]
    h = Hero.load(path, t, loc=loc, face=face)
    h.reset()
    POSES[pose_name](h)
    h.key_all(bpy.context.scene.frame_current)     # rigs carry actions: unkeyed poses are lost at render time
    bpy.context.view_layer.update()
    h.rig.scale = (scale, scale, scale)
    if silhouette is not None:
        set_mat(h.rig, silhouette)
    tag(h.rig, tag_name or who)
    for o in h.rig.children_recursive:
        if o.type == "MESH" and o.name.startswith("WGT"):
            o.hide_render = True
    return h


def soldier_line(x0, x1, y, n, kind="krk_pandava_archer", m=None, seed=0, face=0.0, jitter=0.4, scale=1.0, tag_name="crowd"):
    rnd = random.Random(seed)
    src = kit(kind, (x0, y, 0), face, scale, m)
    roots = [src]
    for i in range(1, n):
        x = x0 + (x1 - x0) * i / max(1, n - 1) + rnd.uniform(-jitter, jitter)
        roots.append(instance(src, (x, y + rnd.uniform(-jitter, jitter), 0), face + rnd.uniform(-15, 15),
                              scale * rnd.uniform(0.93, 1.05)))
    for r in roots:
        tag(r, tag_name)
    return roots


# --------------------------------------------------------------------------------------------------------------- VFX
def halo(center, r, color=(1, 0.75, 0.3), strength=12.0, face_to=None, rings=2, name="halo", rays=0):
    """luminous solar halo: soft disc + bright rings (+ optional ray spikes) facing face_to (usually the camera)"""
    c = Vector(center)
    P = [disc(name + "_disc", r, (0, 0, 0), glow_falloff(name + "_disc_m", color, strength * 0.35, 1.2), rot=(90, 0, 0))]
    rm = emission(name + "_ring_m", color, strength)
    for i in range(rings):
        P.append(torus(name + f"_ring{i}", r * (0.62 + 0.35 * i), r * 0.018, (0, 0.01 * i, 0), rm, rot=(90, 0, 0), seg=96, minor=6))
    for i in range(rays):
        a = 2 * math.pi * i / rays
        L = r * (1.4 if i % 2 else 2.0)
        P.append(ribbon(name + f"_ray{i}", [(math.cos(a) * r * 0.5, 0, math.sin(a) * r * 0.5), (math.cos(a) * L, 0, math.sin(a) * L)],
                        [r * 0.06, 0.0], glow_falloff(name + "_ray_m", color, strength * 0.6, 1.0), up=(0, 1, 0)))
    h = join(P, name)
    h.location = c
    if face_to is not None:
        h.rotation_euler = (Vector(face_to) - c).to_track_quat("-Y", "Z").to_euler()
    h.visible_shadow = False
    return h


def shock_rings(center, radii, color=(1, 0.8, 0.4), strength=20.0, thick=0.06, squash=1.0, name="shock"):
    """horizontal expanding shockwave torus rings skimming the ground"""
    out = []
    em = emission(name + "_m", color, strength)
    soft = glow_falloff(name + "_soft", color, strength * 0.25, 1.5)
    for i, R in enumerate(radii):
        t = torus(f"{name}{i}", R, thick * (1 + i * 0.3), center, em, seg=128, minor=8, scale=(1, squash, 1))
        g = torus(f"{name}{i}_glow", R, thick * 6 * (1 + i * 0.3), center, soft, seg=128, minor=10, scale=(1, squash, 0.35))
        t.visible_shadow = g.visible_shadow = False
        out += [t, g]
    return out


def motes(center, spread, n=200, r=(0.01, 0.03), color=(1, 0.85, 0.5), strength=8.0, seed=0, name="motes"):
    rnd = random.Random(seed)
    em = emission(name + "_m", color, strength)
    bm = bmesh.new()
    for i in range(n):
        p = Vector(center) + Vector([rnd.uniform(-s, s) for s in spread])
        rr = rnd.uniform(*r)
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rr, matrix=Matrix.Translation(p))
    o = mesh_obj(name, bm, em)
    o.visible_shadow = False
    return o


def light_rays(apex, target, n=12, length=60, spread=8.0, width=(0.5, 4.0), color=(1, 0.8, 0.4), strength=3.0, seed=0,
               name="rays"):
    """fake god-ray shafts: soft glowing cones from an apex toward a target (cheap, no volume)"""
    rnd = random.Random(seed)
    apex, target = Vector(apex), Vector(target)
    axis = (target - apex).normalized()
    m = glow_falloff(name + "_m", color, strength, 2.5)
    out = []
    for i in range(n):
        d = (axis + Vector([rnd.uniform(-1, 1) for _ in range(3)]) * math.tan(math.radians(spread))).normalized()
        L = length * rnd.uniform(0.6, 1.0)
        c = cyl(f"{name}{i}", rnd.uniform(*width), L, (0, 0, 0), m, seg=16, r2=0.02)
        c.location = apex + d * L
        c.rotation_euler = (-d).to_track_quat("Z", "Y").to_euler()
        c.visible_shadow = False
        out.append(c)
    return out


def smear(center, radius, a0, a1, width=0.25, color=(0.9, 0.95, 1.0), strength=6.0, plane_rot=(90, 0, 0), name="smear"):
    """2D-style blade smear arc (anime sakuga): tapered emissive crescent"""
    pts, ws = [], []
    n = 24
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        pts.append((math.cos(a) * radius, math.sin(a) * radius, 0))
        ws.append(width * math.sin(math.pi * i / n) ** 0.7 + 0.002)
    r = ribbon(name, pts, ws, glow_falloff(name + "_m", color, strength, 0.6), up=(0, 0, 1))
    r.location = center
    r.rotation_euler = [math.radians(v) for v in plane_rot]
    r.visible_shadow = False
    return r


def dust_kick(center, spread, n=30, color=(0.7, 0.55, 0.38), seed=0, density=0.6, name="dust"):
    return cloud_blobs(center, spread, n, r=(0.4, 1.2), color=color, density=density, seed=seed, name=name)


# -------------------------------------------------------------------------------------------------------------- camera
def camera(loc, look_at, lens=35.0, roll=0.0, dof_target=None, fstop=2.8, shift=(0, 0), sensor=36.0, clip_end=3000):
    d = bpy.data.cameras.new("Cam")
    d.lens = lens
    d.sensor_width = sensor
    d.clip_end = clip_end
    d.shift_x, d.shift_y = shift
    o = link(bpy.data.objects.new("Cam", d))
    o.location = loc
    q = (Vector(look_at) - Vector(loc)).to_track_quat("-Z", "Y")
    o.rotation_euler = q.to_euler()
    if roll:
        o.rotation_euler.rotate_axis("Z", math.radians(roll))
    if dof_target is not None:
        d.dof.use_dof = True
        d.dof.focus_distance = (Vector(dof_target) - Vector(loc)).length
        d.dof.aperture_fstop = fstop
    bpy.context.scene.camera = o
    return o


# ---------------------------------------------------------------------------------------------------------------- post
def post(mist=None, bloom=0.0, bloom_threshold=1.0, posterize=0, kuwahara=0, grain=0.0, vignette=0.0, tint=None,
         saturation=1.0, contrast=0.0, ink=0.0, ink_color=(0.04, 0.02, 0.03)):
    """compositor: mist pass fog (mist=(start, depth, color, amount)), bloom, anime posterize, painterly kuwahara,
    vignette, colour tint"""
    sc = bpy.context.scene
    nt = bpy.data.node_groups.new("Comp", "CompositorNodeTree")
    sc.compositing_node_group = nt
    rl = nt.nodes.new("CompositorNodeRLayers")
    out = nt.nodes.new("NodeGroupOutput")
    nt.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    img = rl.outputs["Image"]

    def mixrgb(a, b, fac, mode="MIX"):
        m = nt.nodes.new("ShaderNodeMix")
        m.data_type = "RGBA"
        m.blend_type = mode
        if isinstance(fac, float):
            m.inputs["Factor"].default_value = fac
        else:
            nt.links.new(fac, m.inputs["Factor"])
        if isinstance(a, tuple):
            m.inputs["A"].default_value = (*a[:3], 1)
        else:
            nt.links.new(a, m.inputs["A"])
        if isinstance(b, tuple):
            m.inputs["B"].default_value = (*b[:3], 1)
        else:
            nt.links.new(b, m.inputs["B"])
        return m.outputs["Result"]

    if mist is not None:
        start, depth, color, amount = mist
        ms = sc.world.mist_settings
        ms.start, ms.depth, ms.falloff = start, depth, "QUADRATIC"
        f = nt.nodes.new("ShaderNodeMath"); f.operation = "MULTIPLY"; f.inputs[1].default_value = amount
        nt.links.new(rl.outputs["Mist"], f.inputs[0])
        img = mixrgb(img, tuple(color), f.outputs[0])
    if bloom > 0:
        g = nt.nodes.new("CompositorNodeGlare")
        try:
            g.inputs["Type"].default_value = "Bloom"
            g.inputs["Threshold"].default_value = bloom_threshold
            g.inputs["Strength"].default_value = bloom
            g.inputs["Size"].default_value = 0.8
        except (KeyError, TypeError):
            g.glare_type = "BLOOM"
        nt.links.new(img, g.inputs["Image"])
        img = g.outputs["Image"]
    if kuwahara:
        k = nt.nodes.new("CompositorNodeKuwahara")
        try:
            k.inputs["Size"].default_value = kuwahara
        except KeyError:
            k.size = kuwahara
        nt.links.new(img, k.inputs["Image"])
        img = k.outputs["Image"]
    if tint is not None:
        img = mixrgb(img, tuple(tint[:3]), float(tint[3]), "MULTIPLY" if len(tint) < 5 else tint[4])
    if saturation != 1.0 or contrast:
        hs = nt.nodes.new("CompositorNodeHueSat")
        nt.links.new(img, hs.inputs["Image"])
        hs.inputs["Saturation"].default_value = saturation
        img = hs.outputs["Image"]
        if contrast:
            bc = nt.nodes.new("CompositorNodeBrightContrast")
            nt.links.new(img, bc.inputs["Image"])
            bc.inputs["Contrast"].default_value = contrast
            img = bc.outputs["Image"]
    if posterize:
        p = nt.nodes.new("CompositorNodePosterize")
        p.inputs["Steps"].default_value = posterize
        nt.links.new(img, p.inputs["Image"])
        img = p.outputs["Image"]
    if ink > 0:                      # anime ink outlines: Sobel edges of the normal + mist passes
        sc.view_layers[0].use_pass_normal = True
        edges = []
        for pas, gain in (("Normal", 0.6), ("Mist", 8.0)):
            f = nt.nodes.new("CompositorNodeFilter")
            try:
                f.inputs["Type"].default_value = "Sobel"
            except (KeyError, TypeError):
                f.filter_type = "SOBEL"
            nt.links.new(rl.outputs[pas], f.inputs["Image"])
            bw = nt.nodes.new("CompositorNodeRGBToBW")
            nt.links.new(f.outputs["Image"], bw.inputs["Image"])
            g = nt.nodes.new("ShaderNodeMath"); g.operation = "MULTIPLY"; g.inputs[1].default_value = gain
            nt.links.new(bw.outputs[0], g.inputs[0])
            edges.append(g.outputs[0])
        add = nt.nodes.new("ShaderNodeMath"); add.operation = "ADD"; add.use_clamp = True
        nt.links.new(edges[0], add.inputs[0]); nt.links.new(edges[1], add.inputs[1])
        th = nt.nodes.new("ShaderNodeMapRange"); th.inputs["From Min"].default_value = 0.25; th.inputs["From Max"].default_value = 0.6
        th.inputs["To Max"].default_value = ink
        nt.links.new(add.outputs[0], th.inputs["Value"])
        img = mixrgb(img, tuple(ink_color), th.outputs["Result"])
    if vignette > 0:
        e = nt.nodes.new("CompositorNodeEllipseMask")
        try:
            e.inputs["Size"].default_value = (0.95, 0.9)
        except (KeyError, TypeError):
            e.width, e.height = 0.95, 0.9
        bl = nt.nodes.new("CompositorNodeBlur")
        try:
            bl.inputs["Size"].default_value = (300, 300)
        except (KeyError, TypeError):
            bl.size_x = bl.size_y = 300
        nt.links.new(e.outputs["Mask"], bl.inputs["Image"])
        inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
        nt.links.new(bl.outputs["Image"], inv.inputs[1])
        mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = vignette
        nt.links.new(inv.outputs[0], mul.inputs[0])
        img = mixrgb(img, (0, 0, 0), mul.outputs[0])
    nt.links.new(img, out.inputs[0])
    return nt
