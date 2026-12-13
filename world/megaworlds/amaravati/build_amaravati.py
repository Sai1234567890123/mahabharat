#!/usr/bin/env python3
"""L_Cosmic: Amaravati and the road of star-worlds (NB3 World 21 CSM, S4E11 sc15, Ganguli B03 4763-4856).

Usage: python3 build_amaravati.py <out_dir> [--no-render] [--samples N]
  (run through /home/claude/mwtools/mw_bpy.sh; bpy as a module)

A stylised celestial realm, kilometres across: the Suravithi "starry way" (a glowing road with floating
lamp-orbs) climbing from the south through hundreds of floating luminous island-worlds and thousands of
far star-worlds, past hovering celestial cars (empty), to Amaravati on a 2.6 km cloud platform: white and
gold palaces in rings, a crenellated white wall with four gateways, the Vaijayanta palace at the centre,
the Nandana gardens (wish-granting trees, parijata, lotus pools) in the south sector, and Indra's seat
under a white umbrella with a golden staff on the south avenue. No sun or moon (the regions shine by their
own light), no figures. Origin: road start (0,-5200); city centre (0,6000). Y north, Z up, metres.
"""
import json
import math
import os
import sys
import time

sys.path.insert(0, "/home/claude/mahabharat/world/cities")
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
import worldlib as W  # noqa: E402
from worldlib import (MARBLE, SAND, GOLD, MALA, SAFF, RED, WOOD, BRONZE, WATER,  # noqa: E402,F401
                      FOLIAGE, BARK, MOSS, GROUND, GRASS, BLUE, Kit, World, tree)

T0 = time.time()
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OUT = os.path.abspath(args[0]) if args and not args[0].startswith("--") else os.path.dirname(os.path.abspath(__file__))
NO_RENDER = "--no-render" in args
SAMPLES = int(args[args.index("--samples") + 1]) if "--samples" in args else 16
BLEND_DIR = "/mnt/project-files/megaworlds/amaravati"
SLUG = "amaravati"

EXTRA = ["MAT_Cloud", "MAT_CloudGlow", "MAT_Rock", "MAT_GlowGold", "MAT_GlowCyan", "MAT_GlowPink",
         "MAT_Path", "MAT_Kalpa", "MAT_Blossom", "MAT_Umbrella"]
(CLOUD, CLOUDG, ROCK, GGOLD, GCYAN, GPINK, PATH, KALPA, BLOSSOM, UMB) = range(15, 15 + len(EXTRA))

HAZE = (0.62, 0.50, 0.66)
HAZE_DIST = 9000.0
HAZE_MAX = 0.6
CITY = Vector((0.0, 6000.0, 0.0))
CITY_R = 1150.0

# palette tweaks for a heavenly white-and-gold look
W.LOOK["MAT_Marble"] = ((0.93, 0.90, 0.84), 0.3, 0.0, 0.05, 0.03)
W.LOOK["MAT_Gold"] = ((1.0, 0.66, 0.2), 0.3, 1.0, 0.08, 0.02)
W.LOOK["MAT_Grass"] = ((0.18, 0.36, 0.12), 0.85, 0.0, 0.3, 0.2)
W.LOOK["MAT_Foliage"] = ((0.10, 0.30, 0.10), 0.6, 0.0, 0.3, 0.3)
W.LOOK["MAT_Water"] = ((0.10, 0.35, 0.45), 0.05, 0.0, 0.0, 0.0)


# ------------------------------------------------------------------ materials
def _haze(N, L, shader_out):
    cam = N.new("ShaderNodeCameraData")
    m1 = N.new("ShaderNodeMath"); m1.operation = "DIVIDE"; m1.inputs[1].default_value = -HAZE_DIST
    L.new(cam.outputs["View Distance"], m1.inputs[0])
    m2 = N.new("ShaderNodeMath"); m2.operation = "EXPONENT"; L.new(m1.outputs[0], m2.inputs[0])
    m3 = N.new("ShaderNodeMath"); m3.operation = "SUBTRACT"; m3.inputs[0].default_value = 1.0
    L.new(m2.outputs[0], m3.inputs[1])
    m4 = N.new("ShaderNodeMath"); m4.operation = "MULTIPLY"; m4.inputs[1].default_value = HAZE_MAX
    L.new(m3.outputs[0], m4.inputs[0])
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*HAZE, 1)
    em.inputs["Strength"].default_value = 0.7
    mix = N.new("ShaderNodeMixShader")
    L.new(m4.outputs[0], mix.inputs["Fac"]); L.new(shader_out, mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2])
    return mix.outputs[0]


def _no_light_sampling(mat):
    for holder in (mat, getattr(mat, "cycles", None)):
        if holder is not None and hasattr(holder, "emission_sampling"):
            try:
                holder.emission_sampling = "NONE"
                return
            except Exception:
                pass


def mk_mat(name, rgb, rough=0.5, metal=0.0, emis=None, estr=0.0, glow_only=False, var=0.15, nscale=0.02, alpha=1.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    try:
        mat.use_nodes = True
    except Exception:
        pass
    mat.diffuse_color = (*rgb, 1)
    nt = mat.node_tree
    N, L = nt.nodes, nt.links
    N.clear()
    o = N.new("ShaderNodeOutputMaterial")
    if glow_only:
        em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*rgb, 1)
        em.inputs["Strength"].default_value = estr
        L.new(em.outputs[0], o.inputs["Surface"])
        _no_light_sampling(mat)
        return mat
    p = N.new("ShaderNodeBsdfPrincipled")
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    tc = N.new("ShaderNodeTexCoord")
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = nscale; nz.inputs["Detail"].default_value = 5
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*[c * (1 - var) for c in rgb], 1)
    ramp.color_ramp.elements[1].color = (*[min(1, c * (1 + var)) for c in rgb], 1)
    L.new(nz.outputs["Fac"], ramp.inputs["Fac"]); L.new(ramp.outputs["Color"], p.inputs["Base Color"])
    if emis:
        p.inputs["Emission Color"].default_value = (*emis, 1)
        p.inputs["Emission Strength"].default_value = estr
        _no_light_sampling(mat)
    L.new(_haze(N, L, p.outputs["BSDF"]), o.inputs["Surface"])
    return mat


def make_materials():
    W.materials(haze_rgb=HAZE, haze_dist=HAZE_DIST, haze_max=HAZE_MAX, haze_strength=0.7)
    mk_mat("MAT_Cloud", (0.74, 0.70, 0.84), 0.9, emis=(1.0, 0.86, 0.9), estr=0.06, var=0.12, nscale=0.004)
    mk_mat("MAT_CloudGlow", (1.0, 0.93, 0.85), 0.9, emis=(1.0, 0.85, 0.65), estr=0.7, var=0.1, nscale=0.01)
    mk_mat("MAT_Rock", (0.42, 0.36, 0.52), 0.8, emis=(0.35, 0.55, 0.9), estr=0.15, var=0.3, nscale=0.03)
    mk_mat("MAT_GlowGold", (1.0, 0.80, 0.45), estr=9.0, glow_only=True)
    mk_mat("MAT_GlowCyan", (0.45, 0.78, 1.0), estr=8.0, glow_only=True)
    mk_mat("MAT_GlowPink", (1.0, 0.56, 0.70), estr=7.0, glow_only=True)
    mk_mat("MAT_Path", (1.0, 0.86, 0.6), 0.4, emis=(1.0, 0.84, 0.55), estr=1.6, var=0.05)
    mk_mat("MAT_Kalpa", (0.75, 0.62, 0.22), 0.5, metal=0.3, emis=(1.0, 0.78, 0.35), estr=0.45, var=0.3, nscale=0.6)
    mk_mat("MAT_Blossom", (0.95, 0.55, 0.68), 0.6, emis=(1.0, 0.6, 0.75), estr=0.35, var=0.2, nscale=0.8)
    mk_mat("MAT_Umbrella", (0.97, 0.96, 0.93), 0.45, emis=(1.0, 0.98, 0.92), estr=0.6, var=0.03)


def piece(w, name, k):
    me = w.piece(name, k)
    for e in EXTRA:
        me.materials.append(bpy.data.materials[e])
    return me


# ------------------------------------------------------------------ sky
def painted_sky():
    w = bpy.data.worlds.new("CosmicSky")
    bpy.context.scene.world = w
    try:
        w.use_nodes = True
    except Exception:
        pass
    N, L = w.node_tree.nodes, w.node_tree.links
    N.clear()
    o = N.new("ShaderNodeOutputWorld")
    bg = N.new("ShaderNodeBackground"); bg.inputs["Strength"].default_value = 1.0
    tc = N.new("ShaderNodeTexCoord")
    nrm = N.new("ShaderNodeVectorMath"); nrm.operation = "NORMALIZE"
    L.new(tc.outputs["Generated"], nrm.inputs[0])
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(nrm.outputs[0], sep.inputs[0])
    mr = N.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -1.0; mr.inputs["From Max"].default_value = 1.0
    L.new(sep.outputs["Z"], mr.inputs["Value"])
    ramp = N.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    stops = [(0.0, (0.03, 0.025, 0.07)), (0.47, (0.42, 0.33, 0.50)), (0.5, (1.0, 0.80, 0.62)),
             (0.53, (0.85, 0.48, 0.62)), (0.6, (0.28, 0.16, 0.42)), (0.75, (0.035, 0.045, 0.16)),
             (1.0, (0.005, 0.007, 0.035))]
    cr.elements[0].position, cr.elements[0].color = stops[0][0], (*stops[0][1], 1)
    cr.elements[1].position, cr.elements[1].color = stops[-1][0], (*stops[-1][1], 1)
    for pos, col in stops[1:-1]:
        e = cr.elements.new(pos); e.color = (*col, 1)
    L.new(mr.outputs["Result"], ramp.inputs["Fac"])
    # upper-sky mask
    up = N.new("ShaderNodeMapRange")
    up.inputs["From Min"].default_value = 0.02; up.inputs["From Max"].default_value = 0.25
    L.new(sep.outputs["Z"], up.inputs["Value"])

    def star_layer(scale, radius, strength):
        vor = N.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = scale
        L.new(nrm.outputs[0], vor.inputs["Vector"])
        m = N.new("ShaderNodeMapRange")
        m.inputs["From Min"].default_value = 0.0; m.inputs["From Max"].default_value = radius
        m.inputs["To Min"].default_value = 1.0; m.inputs["To Max"].default_value = 0.0
        L.new(vor.outputs["Distance"], m.inputs["Value"])
        pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 3.0
        L.new(m.outputs["Result"], pw.inputs[0])
        mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = strength
        L.new(pw.outputs[0], mu.inputs[0])
        mm = N.new("ShaderNodeMath"); mm.operation = "MULTIPLY"
        L.new(mu.outputs[0], mm.inputs[0]); L.new(up.outputs["Result"], mm.inputs[1])
        return mm

    s1 = star_layer(220.0, 0.08, 10.0)
    s2 = star_layer(55.0, 0.05, 18.0)
    sadd = N.new("ShaderNodeMath"); sadd.operation = "ADD"
    L.new(s1.outputs[0], sadd.inputs[0]); L.new(s2.outputs[0], sadd.inputs[1])
    starcol = N.new("ShaderNodeVectorMath"); starcol.operation = "SCALE"
    starcol.inputs[0].default_value = (1.0, 0.92, 0.8)
    L.new(sadd.outputs[0], starcol.inputs["Scale"])
    # nebula rivers (cyan / lotus pink)
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.2; nz.inputs["Detail"].default_value = 8
    L.new(nrm.outputs[0], nz.inputs["Vector"])
    nr = N.new("ShaderNodeValToRGB")
    nr.color_ramp.elements[0].position = 0.48; nr.color_ramp.elements[0].color = (0, 0, 0, 1)
    nr.color_ramp.elements[1].position = 0.78; nr.color_ramp.elements[1].color = (0.55, 0.16, 0.35, 1)
    e = nr.color_ramp.elements.new(0.62); e.color = (0.06, 0.28, 0.45, 1)
    L.new(nz.outputs["Fac"], nr.inputs["Fac"])
    neb = N.new("ShaderNodeVectorMath"); neb.operation = "SCALE"
    L.new(nr.outputs["Color"], neb.inputs[0]); L.new(up.outputs["Result"], neb.inputs["Scale"])
    # glow of Amaravati to the north (light of its own; no sun or moon)
    dot = N.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"
    L.new(nrm.outputs[0], dot.inputs[0]); dot.inputs[1].default_value = Vector((0.0, 0.98, 0.18)).normalized()
    dmax = N.new("ShaderNodeMath"); dmax.operation = "MAXIMUM"; dmax.inputs[1].default_value = 0.0
    L.new(dot.outputs["Value"], dmax.inputs[0])
    dp = N.new("ShaderNodeMath"); dp.operation = "POWER"; dp.inputs[1].default_value = 10.0
    L.new(dmax.outputs[0], dp.inputs[0])
    glow = N.new("ShaderNodeVectorMath"); glow.operation = "SCALE"
    glow.inputs[0].default_value = (1.0, 0.72, 0.42)
    L.new(dp.outputs[0], glow.inputs["Scale"])
    a1 = N.new("ShaderNodeVectorMath"); a1.operation = "ADD"
    L.new(ramp.outputs["Color"], a1.inputs[0]); L.new(starcol.outputs[0], a1.inputs[1])
    a2 = N.new("ShaderNodeVectorMath"); a2.operation = "ADD"
    L.new(a1.outputs[0], a2.inputs[0]); L.new(neb.outputs[0], a2.inputs[1])
    a3 = N.new("ShaderNodeVectorMath"); a3.operation = "ADD"
    L.new(a2.outputs[0], a3.inputs[0]); L.new(glow.outputs[0], a3.inputs[1])
    L.new(a3.outputs[0], bg.inputs["Color"])
    L.new(bg.outputs[0], o.inputs["Surface"])
    # soft key light standing in for the realm's own radiance (no visible sun)
    lt = bpy.data.lights.new("RealmLight", "SUN")
    lt.energy = 2.6; lt.color = (1.0, 0.92, 0.82); lt.angle = math.radians(8)
    lo = bpy.data.objects.new("RealmLight", lt)
    el, az = math.radians(48), math.radians(140)
    spos = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
    lo.rotation_euler = (-spos).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(lo)
    try:
        lo.visible_camera = False
    except Exception:
        pass


# ------------------------------------------------------------------ fields
def lumps(x, y):
    return (5.0 * math.sin(x * 0.0041 + 0.7) * math.cos(y * 0.0053) + 2.5 * math.sin(x * 0.013 + y * 0.011)
            + 1.2 * math.cos(x * 0.031 - y * 0.027))


def cloudz(lx, ly):
    """Cloud platform height in city-local coordinates."""
    r = math.hypot(lx, ly)
    z = lumps(lx, ly) * (0.25 if r < 1150 else 1.0)
    if r > 1250:
        d = r - 1250
        z -= d * 0.9 + 0.0012 * d * d
        z += 25 * math.sin(lx * 0.006) * math.cos(ly * 0.007)
    return max(z, -700.0)


def ground(x, y):
    return cloudz(x - CITY.x, y - CITY.y)


def road(t):
    x = 1100.0 * math.sin(t * math.pi * 1.25) * (1 - t) ** 1.2
    y = -5200.0 + t * (CITY.y - CITY_R - 30 + 5200.0)
    z = 900.0 * (1 - t) ** 1.5 + 14.0
    return Vector((x, y, z))


# ------------------------------------------------------------------ kit
def k_platform():
    k = Kit()
    k.terrain(3400.0, 150, cloudz, CLOUD)
    return k


def k_cloud_sea():
    k = Kit()
    k.terrain(60000.0, 90, lambda x, y: 120 * math.sin(x * 0.0007) * math.cos(y * 0.0009) + 60 * math.sin(x * 0.0023 + y * 0.0019), CLOUD)
    return k


def k_puff(rng, n=6):
    k = Kit()
    for i in range(n):
        a = rng.uniform(0, 6.283)
        d = rng.uniform(0, 0.8)
        k.blob((math.cos(a) * d, math.sin(a) * d, rng.uniform(-0.1, 0.25)), rng.uniform(0.45, 0.8), CLOUD, 2, 0.18, 0.6, rng)
    return k


def k_lawn():
    k = Kit()
    rows, cols = 30, 40
    vs = []
    for j in range(rows + 1):
        r = 270 + (1080 - 270) * j / rows
        row = []
        for i in range(cols + 1):
            a = math.radians(-132 + 84 * i / cols)
            x, y = r * math.cos(a), r * math.sin(a)
            row.append(k.bm.verts.new((x, y, cloudz(x, y) + 0.5)))
        vs.append(row)
    for j in range(rows):
        for i in range(cols):
            k.bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i])).material_index = GRASS
    k.open_surface = True
    return k


def k_avenue():
    """Gold-edged marble avenue, 1100 m long along +Y from the origin, 60 m wide."""
    k = Kit()
    k.box((0, 550, 0.4), (56, 1100, 1.6), MARBLE)
    for sx in (-1, 1):
        k.box((sx * 29, 550, 0.7), (2.0, 1100, 2.0), GOLD)
    return k


def k_wall():
    k = Kit()
    k.box((0, 0, 11), (62, 9, 22), MARBLE)
    k.box((0, 0, 16), (62.5, 9.6, 1.2), GOLD)
    for i in range(15):
        x = -28 + i * 4
        k.box((x, -3.6, 23.4), (2.2, 1.6, 2.8), MARBLE)
        k.lathe([(0.7, 0), (0.6, 0.7), (0.05, 1.8)], (x, -3.6, 24.8), GOLD, 8)
    k.box((0, 0, 22.3), (62, 9, 0.6), GOLD)
    return k


def k_tower():
    k = Kit()
    k.lathe([(11, 0), (10, 30), (11.5, 31), (11.5, 34)], (0, 0, 0), MARBLE, 24)
    k.box((0, 0, 20), (22.5, 1.0, 1.4), GOLD)
    for i in range(8):
        a = i * math.pi / 4
        k.column(math.cos(a) * 8, math.sin(a) * 8, 34, 7, 0.55)
    k.cyl((0, 0, 44.3), 10.5, 10.5, 0.8, MARBLE, 24)
    k.dome(0, 0, 44.7, 8.5, GOLD, 10)
    return k


def k_gateway():
    k = Kit()
    for sx in (-1, 1):
        x = sx * 30
        k.box((x, 0, 24), (22, 22, 48), MARBLE)
        k.box((x, 0, 33), (23, 23, 1.6), GOLD)
        k.box((x, 0, 51), (17, 17, 6), MARBLE)
        k.box((x, 0, 54.4), (18, 18, 0.8), GOLD)
        k.dome(x, 0, 54.8, 7.5, GOLD, 10)
        for sy in (-1, 1):
            k.box((x, sy * 11.2, 20), (10, 0.6, 18), GOLD)
    k.torana(0, -4, 0, 38, 44, MARBLE, 3, 12)
    k.box((0, 0, 47), (60, 18, 6), MARBLE)
    k.box((0, 0, 50.4), (62, 19, 0.8), GOLD)
    for i in range(5):
        k.dome(-20 + i * 10, 0, 50.8, 3.2, GOLD, 8)
    k.box((0, 0, 1.0), (38, 24, 2), GOLD)
    k.blob((0, -6, 38), 2.2, GGOLD, 2, 0.0, 1.0)
    return k


def k_palace_a(rng):
    k = Kit()
    k.box((0, 0, 2), (46, 46, 4), MARBLE)
    k.stairs(0, -23, 0, 12, 8, 0.5, 0.8, MARBLE)
    k.box((0, 0, 10), (34, 34, 12), MARBLE)
    for i in range(6):
        x = -15 + i * 6
        k.column(x, -19.5, 4, 8.5, 0.6)
        k.column(x, 19.5, 4, 8.5, 0.6)
    k.box((0, 0, 16.4), (42, 42, 0.9), GOLD)
    k.box((0, 0, 21.5), (26, 26, 10), MARBLE)
    k.box((0, 0, 26.8), (28, 28, 0.7), GOLD)
    k.box((0, 0, 30.5), (16, 16, 7), MARBLE)
    k.dome(0, 0, 34, 7.0, GOLD, 12)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.dome(sx * 17, sy * 17, 16.8, 3.2, GOLD, 8)
            k.dome(sx * 11, sy * 11, 27.1, 2.2, GOLD, 6)
    for f, z in ((0, 10), (1, 21.5)):
        w = 34 if f == 0 else 26
        for j in range(5):
            x = -w / 2 + (j + 0.5) * w / 5
            k.box((x, -w / 2 - 0.1, z), (2.0, 0.4, 4.5), GOLD)
    return k


def k_palace_b(rng):
    k = Kit()
    k.box((0, 0, 1.5), (66, 30, 3), MARBLE)
    for i in range(9):
        x = -28 + i * 7
        k.column(x, -11, 3, 9, 0.6)
        k.column(x, 11, 3, 9, 0.6)
    k.box((0, 0, 8), (54, 14, 10), MARBLE)
    k.box((0, 0, 15.2), (64, 28, 1.4), MARBLE)
    k.box((0, 0, 16.1), (65, 29, 0.5), GOLD)
    k.cyl((0, 0, 17), 10, 10, 58, GOLD, 24, Matrix.Rotation(math.pi / 2, 4, "Y"))
    k.box((0, 0, 16.5), (58, 20, 1.2), GOLD)
    for sx in (-1, 1):
        k.dome(sx * 31, 0, 16.4, 4.5, GOLD, 8)
    return k


def k_palace_c(rng):
    k = Kit()
    k.box((0, 0, 1.5), (30, 30, 3), MARBLE)
    tiers = [(13, 12, 3), (11, 11, 15), (9, 10, 26), (7, 9, 36)]
    for r1, h, z in tiers:
        k.cyl((0, 0, z + h / 2), r1, r1 * 0.94, h, MARBLE, 8)
        k.cyl((0, 0, z + h), r1 * 1.12, r1 * 1.12, 0.8, GOLD, 8)
        for i in range(8):
            a = i * math.pi / 4 + math.pi / 8
            k.box((math.cos(a) * r1 * 0.98, math.sin(a) * r1 * 0.98, z + h * 0.55), (1.6, 1.6, h * 0.45), GOLD, a)
    k.dome(0, 0, 45.8, 6.0, GOLD, 10)
    return k


def k_pavilion(rng):
    k = Kit()
    k.box((0, 0, 1), (18, 18, 2), MARBLE)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.column(sx * 6, sy * 6, 2, 6, 0.5)
    k.box((0, 0, 11.2), (16, 16, 1.0), MARBLE)
    k.box((0, 0, 11.9), (16.5, 16.5, 0.4), GOLD)
    k.dome(0, 0, 12.1, 5.5, GOLD, 10)
    return k


def k_vaijayanta():
    k = Kit()
    k.box((0, 0, 6), (300, 300, 12), MARBLE)
    k.box((0, 0, 12.4), (304, 304, 1.0), GOLD)
    for a in range(4):
        rot = a * math.pi / 2
        c, s = math.cos(rot), math.sin(rot)
        for i in range(30):
            x = -145 + i * 10
            k.box((x * c - (-150) * s, x * s + (-150) * c, 3), (5, 3, 6), MARBLE, rot)
    k.stairs(0, -150, 0, 60, 24, 0.5, 1.2, MARBLE)
    k.box((0, 0, 32), (220, 220, 40), MARBLE)
    for i in range(12):
        x = -99 + i * 18
        for sy in (-1, 1):
            k.box((x, sy * 110.3, 32), (7, 0.6, 26), GOLD)
            k.box((sy * 110.3, x, 32), (0.6, 7, 26), GOLD)
    k.box((0, 0, 52.6), (230, 230, 1.6), GOLD)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 104, sy * 104
            k.lathe([(19, 0), (17, 70), (20, 72), (20, 76)], (x, y, 12), MARBLE, 24)
            k.cyl((x, y, 50), 19.5, 19.5, 2, GOLD, 24)
            k.dome(x, y, 88, 15, GOLD, 12)
    k.box((0, 0, 70), (150, 150, 35), MARBLE)
    k.box((0, 0, 88), (158, 158, 1.4), GOLD)
    for i in range(8):
        a = i * math.pi / 4
        k.dome(math.cos(a) * 62, math.sin(a) * 62, 88.7, 9, GOLD, 10)
    for i in range(16):
        a = i * math.pi / 8
        k.column(math.cos(a) * 38, math.sin(a) * 38, 88.7, 14, 1.2)
    k.box((0, 0, 104.5), (92, 92, 2), MARBLE)
    k.box((0, 0, 118), (70, 70, 25), MARBLE)
    k.box((0, 0, 130.8), (76, 76, 1.2), GOLD)
    k.dome(0, 0, 131.4, 33, GOLD, 16)
    k.blob((0, 0, 186), 4.5, GGOLD, 2, 0.0, 1.0)
    return k


def k_lamp():
    k = Kit()
    k.cyl((0, 0, 4), 0.25, 0.18, 8, GOLD, 8)
    k.cyl((0, 0, 0.3), 0.8, 0.6, 0.6, GOLD, 8)
    k.blob((0, 0, 8.8), 0.8, GGOLD, 1, 0.0, 1.0)
    return k


def k_road_orb():
    k = Kit()
    k.blob((0, 0, 0), 2.6, GGOLD, 1, 0.0, 1.0)
    return k


def k_star(m):
    k = Kit()
    k.blob((0, 0, 0), 1.0, m, 2, 0.0, 1.0)
    return k


def k_vimana():
    """Empty celestial car: a gold hull, rails, a pavilion canopy and a glow beneath (no figures)."""
    k = Kit()
    k.box((0, 0, 1.0), (4.4, 10, 1.4), GOLD)
    k.box((0, -6.0, 1.3), (2.6, 2.4, 1.0), GOLD)
    k.lathe([(1.2, 0), (0.6, 1.2), (0.05, 2.4)], (0, -7.0, 1.0), GOLD, 8)
    k.box((0, 0, 1.8), (4.8, 10.4, 0.3), MARBLE)
    for sx in (-1, 1):
        k.box((sx * 2.3, 0, 2.4), (0.2, 9.5, 0.9), GOLD)
        k.box((sx * 3.4, 1, 1.2), (2.4, 6, 0.25), GOLD)
        for sy in (-1, 1):
            k.cyl((sx * 1.7, sy * 2.8, 3.8), 0.16, 0.16, 3.8, MARBLE, 8)
    k.box((0, 0, 5.8), (4.2, 7.0, 0.3), MARBLE)
    k.dome(0, 0, 5.9, 1.7, GOLD, 8)
    k.blob((0, 0, 0.1), 1.6, GCYAN, 1, 0.0, 0.3)
    return k


def k_island(variant, rng):
    """Floating luminous star-world, radius 60 m (instances scale 0.4-4)."""
    R = 60.0
    k = Kit()
    prof = [(0.02 * R, -1.7 * R), (0.25 * R, -1.25 * R), (0.55 * R, -0.75 * R), (0.85 * R, -0.3 * R), (R, -0.05 * R), (0.97 * R, 0.02 * R)]
    k.lathe(prof, (0, 0, 0), ROCK, 28, 0.09, 7)
    for i in range(5):
        a = rng.uniform(0, 6.28)
        d = rng.uniform(0.2, 0.6) * R
        k.lathe([(0.08 * R, 0), (0.01 * R, -0.5 * R)], (math.cos(a) * d, math.sin(a) * d, -0.6 * R), GCYAN if variant % 2 else GGOLD, 6)
    k.cyl((0, 0, 0.03 * R), 0.94 * R, 0.94 * R, 0.04 * R, GRASS, 28)
    for i in range(9):
        a = i * 6.283 / 9 + rng.uniform(-0.2, 0.2)
        k.blob((math.cos(a) * 0.86 * R, math.sin(a) * 0.86 * R, 0.06 * R), rng.uniform(0.16, 0.26) * R, CLOUDG, 2, 0.2, 0.5, rng)
    if variant == 0:
        for sx in (-1, 1):
            for sy in (-1, 1):
                k.cyl((sx * 0.18 * R, sy * 0.18 * R, 0.2 * R), 0.02 * R, 0.02 * R, 0.34 * R, MARBLE, 8)
        k.box((0, 0, 0.38 * R), (0.46 * R, 0.46 * R, 0.03 * R), GOLD)
        k.dome(0, 0, 0.39 * R, 0.17 * R, GOLD, 10)
        k.blob((0, 0, 0.15 * R), 0.07 * R, GGOLD, 2, 0.0, 1.0)
    elif variant == 1:
        k.blob((0, 0, 0.55 * R), 0.32 * R, GGOLD, 3, 0.0, 1.0)
        k.lathe([(0.48 * R, 0), (0.5 * R, 0.01 * R), (0.46 * R, 0.02 * R)], (0, 0, 0.55 * R), GOLD, 32)
    elif variant == 2:
        for i in range(5):
            a = i * 1.256 + 0.3
            tree(k, math.cos(a) * 0.4 * R, math.sin(a) * 0.4 * R, 0.05 * R, 0.35 * R, rng, 1.0, KALPA)
        k.blob((0, 0, 0.12 * R), 0.1 * R, GPINK, 2, 0.0, 1.0)
    else:
        for i in range(7):
            a = rng.uniform(0, 6.28)
            d = rng.uniform(0, 0.4) * R
            h = rng.uniform(0.3, 0.8) * R
            k.lathe([(0.06 * R, 0), (0.05 * R, h * 0.7), (0.005 * R, h)], (math.cos(a) * d, math.sin(a) * d, 0.04 * R), GCYAN, 6)
    return k


def k_tree(kind, rng):
    k = Kit()
    if kind == "kalpa":
        tree(k, 0, 0, 0, 17, rng, 1.1, KALPA)
        for _ in range(10):
            k.blob((rng.uniform(-6, 6), rng.uniform(-6, 6), rng.uniform(9, 17)), rng.uniform(0.6, 1.1), GGOLD, 1, 0.1, 1.0, rng)
    elif kind == "parijata":
        tree(k, 0, 0, 0, 12, rng, 1.0, BLOSSOM)
    else:
        tree(k, 0, 0, 0, 22, rng, 1.2, FOLIAGE, banyan=True)
        for _ in range(8):
            k.blob((rng.uniform(-8, 8), rng.uniform(-8, 8), rng.uniform(12, 22)), rng.uniform(1.0, 1.6), BLOSSOM, 1, 0.1, 0.8, rng)
    return k


def k_pool(rng):
    k = Kit()
    k.box((0, 0, 0.3), (64, 40, 0.6), MARBLE)
    k.plane((0, 0, 0.75), 58, 34, WATER)
    for sx in (-1, 1):
        k.box((sx * 31, 0, 1.0), (2, 40, 1.4), MARBLE)
        k.box((0, sx * 19, 1.0), (64, 2, 1.4), MARBLE)
    k.stairs(0, -20, 0, 10, 4, 0.3, 0.6, MARBLE)
    for _ in range(26):
        x, y = rng.uniform(-26, 26), rng.uniform(-14, 14)
        k.cyl((x, y, 0.8), 1.3, 1.3, 0.05, GRASS, 10)
        if rng.random() < 0.5:
            k.lathe([(0.1, 0), (0.6, 0.3), (0.4, 0.8), (0.05, 1.0)], (x + 0.4, y, 0.8), BLOSSOM, 8)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl((sx * 31, sy * 19, 3.5), 0.5, 0.5, 5, GOLD, 8)
            k.blob((sx * 31, sy * 19, 6.4), 0.9, GGOLD, 1, 0.0, 1.0)
    return k


def k_indra_seat():
    """Raised terrace, gold seat and a white umbrella with a golden staff (Ganguli B03 4836-4840)."""
    k = Kit()
    for i, (w, h) in enumerate(((44, 1.5), (36, 1.5), (28, 1.5))):
        k.box((0, 0, i * 1.5 + h / 2), (w, w, h), MARBLE)
        k.box((0, 0, i * 1.5 + h), (w + 0.4, w + 0.4, 0.15), GOLD)
    k.stairs(0, -22, 0, 10, 15, 0.3, 0.55, MARBLE)
    z = 4.5
    k.box((0, 1.5, z + 0.6), (7, 4.5, 1.2), GOLD)
    k.box((0, 1.5, z + 1.5), (5.6, 3.6, 0.6), RED)
    k.box((0, 3.6, z + 3.6), (5.6, 0.6, 4.8), GOLD)
    k.lathe([(1.6, 0), (1.0, 1.2), (0.2, 2.0)], (0, 3.6, z + 6.0), GOLD, 12)
    for sx in (-1, 1):
        k.box((sx * 3.1, 1.5, z + 2.0), (0.8, 4.0, 1.6), GOLD)
        k.blob((sx * 3.1, -0.6, z + 3.1), 0.55, GOLD, 1, 0.0, 1.0)
    k.box((0, -1.6, z + 0.2), (3.2, 1.6, 0.4), GOLD)
    # umbrella: golden staff, white canopy, gold rim, fringe and finial
    k.cyl((0, 1.5, z + 7.5), 0.22, 0.22, 15.0, GOLD, 12)
    cz = z + 13.5
    k.lathe([(7.5, 0), (6.6, 0.9), (4.8, 1.9), (2.6, 2.6), (0.4, 3.0)], (0, 1.5, cz), UMB, 48)
    k.lathe([(7.6, -0.05), (7.6, 0.35), (7.45, 0.35)], (0, 1.5, cz - 0.2), GOLD, 48)
    for i in range(36):
        a = i * math.pi / 18
        k.lathe([(0.12, 0), (0.18, -0.6), (0.02, -1.1)], (math.cos(a) * 7.5, 1.5 + math.sin(a) * 7.5, cz - 0.1), GOLD, 6)
    k.kalash(0, 1.5, cz + 2.9, 0.8, GOLD)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl((sx * 12, sy * 12, z + 3), 0.35, 0.3, 6, GOLD, 8)
            k.blob((sx * 12, sy * 12, z + 6.6), 0.8, GGOLD, 1, 0.0, 1.0)
    return k


# ------------------------------------------------------------------ build
def build():
    w = World(SLUG, seed=21)
    rng = w.rng
    make_materials()
    painted_sky()

    piece(w, "platform", k_platform())
    piece(w, "cloud_sea", k_cloud_sea())
    for i in range(3):
        piece(w, f"puff_{i}", k_puff(rng))
    piece(w, "lawn", k_lawn())
    piece(w, "avenue", k_avenue())
    piece(w, "wall", k_wall())
    piece(w, "tower", k_tower())
    piece(w, "gateway", k_gateway())
    piece(w, "palace_a", k_palace_a(rng))
    piece(w, "palace_b", k_palace_b(rng))
    piece(w, "palace_c", k_palace_c(rng))
    piece(w, "pavilion", k_pavilion(rng))
    piece(w, "vaijayanta", k_vaijayanta())
    piece(w, "lamp", k_lamp())
    piece(w, "road_orb", k_road_orb())
    for m, nm in ((GGOLD, "star_gold"), (GCYAN, "star_cyan"), (GPINK, "star_pink")):
        piece(w, nm, k_star(m))
    piece(w, "vimana", k_vimana())
    for v in range(4):
        piece(w, f"island_{v}", k_island(v, rng))
    for kind in ("kalpa", "parijata", "celestial"):
        piece(w, f"tree_{kind}", k_tree(kind, rng))
    piece(w, "pool", k_pool(rng))
    piece(w, "indra_seat", k_indra_seat())

    # Suravithi ribbon (one unique mesh)
    k = Kit()
    prev = None
    n = 500
    for i in range(n + 1):
        t = i / n
        p = road(t)
        d = (road(min(1, t + 0.001)) - road(max(0, t - 0.001))).normalized()
        side = Vector((d.y, -d.x, 0)).normalized() * 16.0
        a, b = k.bm.verts.new(p - side), k.bm.verts.new(p + side)
        if prev:
            k.bm.faces.new((prev[0], a, b, prev[1])).material_index = PATH
        prev = (a, b)
    k.open_surface = True
    piece(w, "suravithi", k)

    cx, cy = CITY.x, CITY.y
    w.put("platform", cx, cy, 0)
    w.put("cloud_sea", 0, 8000, -950)
    w.put("lawn", cx, cy, 0)
    w.put("suravithi", 0, 0, 0)

    # road lamp-orbs
    m = 900
    for i in range(m):
        t = (i + 0.5) / m
        p = road(t)
        d = (road(min(1, t + 0.001)) - road(max(0, t - 0.001))).normalized()
        side = Vector((d.y, -d.x, 0)).normalized()
        for sgn in (-1, 1):
            q = p + side * sgn * 22.0
            w.put("road_orb", q.x, q.y, q.z + 3.0 + 1.5 * math.sin(i * 0.7))

    cams = {"Establishing_wide": (Vector((-1100.0, 900.0, 950.0)), Vector((0.0, 5500.0, 120.0)), 26),
            "Indra_seat_hero": None}

    # island-worlds along the road
    placed = 0
    tries = 0
    while placed < 240 and tries < 8000:
        tries += 1
        t = rng.uniform(0.0, 0.97)
        p = road(t)
        s = rng.uniform(0.4, 4.0) if rng.random() < 0.8 else rng.uniform(4.0, 7.0)
        R = 60 * s
        lat = rng.choice((-1, 1)) * rng.uniform(450 + R, 4200)
        q = Vector((p.x + lat, p.y + rng.uniform(-300, 300), p.z + rng.uniform(-650, 550)))
        if (q - cams["Establishing_wide"][0]).length < 1400 + R:
            continue
        if q.y > 0 and abs(q.x - road(t).x) < 900 + R and q.z > -250:
            continue
        if q.y > CITY.y - CITY_R - 300 and abs(q.x) < CITY_R + 500 + R:
            continue
        w.put(f"island_{rng.randrange(4)}", q.x, q.y, q.z, rng.uniform(0, 360), s)
        placed += 1

    # far star-worlds (the stars seen from earth: "so small in consequence of their distance, though very large")
    names = ["star_gold", "star_gold", "star_cyan", "star_pink"]
    cnt = 0
    while cnt < 2600:
        q = Vector((rng.uniform(-22000, 22000), rng.uniform(-6000, 32000), rng.uniform(-1500, 9000)))
        if abs(q.x - road(min(1, max(0, (q.y + 5200) / 10400))).x) < 2500 and q.z < 2500:
            continue
        if (q - cams["Establishing_wide"][0]).length < 2500:
            continue
        w.put(rng.choice(names), q.x, q.y, q.z, 0, rng.uniform(5, 32))
        cnt += 1

    # cloud puffs: rim of the city platform and under the road
    for i in range(420):
        a = rng.uniform(0, 6.283)
        r = rng.uniform(1180, 1650)
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        z = ground(x, y) + rng.uniform(-40, 10)
        w.put(f"puff_{rng.randrange(3)}", x, y, z, rng.uniform(0, 360), rng.uniform(40, 150))
    for i in range(160):
        t = rng.uniform(0, 1)
        p = road(t)
        w.put(f"puff_{rng.randrange(3)}", p.x + rng.uniform(-400, 400), p.y + rng.uniform(-200, 200),
              p.z - rng.uniform(120, 500), rng.uniform(0, 360), rng.uniform(40, 160))

    # city: avenues, wall, gateways, towers
    for g in range(4):
        th = g * 90.0
        w.put("avenue", cx, cy, ground(cx, cy) - 0.3, th - 90, 1.0)
    nseg = int(2 * math.pi * CITY_R / 58)
    for i in range(nseg):
        th = 360.0 * i / nseg
        near_gate = any(min((th - g) % 360, (g - th) % 360) < 3.2 for g in (0, 90, 180, 270))
        x, y = cx + CITY_R * math.cos(math.radians(th)), cy + CITY_R * math.sin(math.radians(th))
        if near_gate:
            continue
        if i % 4 == 0:
            w.put("tower", x, y, ground(x, y) - 1, 0)
        else:
            w.put("wall", x, y, ground(x, y) - 1, th + 90)
    for g in (0, 90, 180, 270):
        x, y = cx + CITY_R * math.cos(math.radians(g)), cy + CITY_R * math.sin(math.radians(g))
        w.put("gateway", x, y, ground(x, y) - 1, g + 90)

    w.put("vaijayanta", cx, cy, ground(cx, cy) - 1, 0)
    seat = Vector((cx, cy - 480, 0))
    seat.z = ground(seat.x, seat.y)
    w.put("indra_seat", seat.x, seat.y, seat.z - 0.3, 0)

    # palaces in rings (Nandana sector in the south left as garden)
    kinds = ["palace_a", "palace_a", "palace_b", "palace_c", "pavilion", "pavilion"]
    r = 240.0
    while r < 1080:
        n = int(2 * math.pi * r / 58)
        off = rng.uniform(0, 360)
        for i in range(n):
            th = off + 360.0 * i / n
            thn = ((th + 180) % 360) - 180
            lx, ly = r * math.cos(math.radians(th)), r * math.sin(math.radians(th))
            if abs(lx) < 48 or abs(ly) < 48:
                continue
            if -134 < thn < -46:
                continue
            if r < 230:
                continue
            x, y = cx + lx, cy + ly
            kind = rng.choice(kinds)
            w.put(kind, x, y, ground(x, y) - 0.8, th - 90 + rng.choice((0, 0, 180)), rng.uniform(0.85, 1.15))
        r += rng.uniform(62, 78)

    # avenue lamps
    for g in range(4):
        th = math.radians(g * 90)
        u = Vector((math.cos(th), math.sin(th), 0))
        v = Vector((-u.y, u.x, 0))
        d = 175.0
        while d < CITY_R - 40:
            for sgn in (-1, 1):
                q = CITY + u * d + v * sgn * 34
                w.put("lamp", q.x, q.y, ground(q.x, q.y) - 0.2, 0)
            d += 26.0

    # Nandana gardens: pools and wish-granting trees
    pools = []
    for i in range(9):
        for _ in range(50):
            a = math.radians(rng.uniform(-128, -52))
            rr = rng.uniform(320, 1020)
            lx, ly = rr * math.cos(a), rr * math.sin(a)
            if abs(lx) < 90:
                continue
            if all((Vector((lx, ly)) - p).length > 140 for p in pools):
                pools.append(Vector((lx, ly)))
                break
    for p in pools:
        x, y = cx + p.x, cy + p.y
        w.put("pool", x, y, ground(x, y) + 0.3, rng.uniform(-20, 20))
    trees = 0
    tk = ["tree_kalpa", "tree_kalpa", "tree_parijata", "tree_parijata", "tree_celestial"]
    tries = 0
    while trees < 1500 and tries < 20000:
        tries += 1
        a = math.radians(rng.uniform(-131, -49))
        rr = rng.uniform(285, 1075)
        lx, ly = rr * math.cos(a), rr * math.sin(a)
        if abs(lx) < 40:
            continue
        if any((Vector((lx, ly)) - p).length < 45 for p in pools):
            continue
        x, y = cx + lx, cy + ly
        w.put(rng.choice(tk), x, y, ground(x, y) + 0.2, rng.uniform(0, 360), rng.uniform(0.8, 1.3))
        trees += 1
    # a pair of kalpa trees flanking Indra's seat
    for sx in (-1, 1):
        for dy in (-10, 14):
            w.put("tree_kalpa", seat.x + sx * 40, seat.y + dy, seat.z, rng.uniform(0, 360), 1.25)

    # celestial cars: "tens of thousands ... moving in every direction" (empty, no figures)
    for i in range(520):
        if i < 220:
            t = rng.uniform(0, 1)
            p = road(t)
            q = p + Vector((rng.uniform(-500, 500), rng.uniform(-200, 200), rng.uniform(20, 380)))
        else:
            a = rng.uniform(0, 6.283)
            rr = rng.uniform(150, 1800)
            q = CITY + Vector((rr * math.cos(a), rr * math.sin(a), rng.uniform(40, 520)))
        w.put("vimana", q.x, q.y, q.z, rng.uniform(0, 360), rng.uniform(1.0, 2.2))
    for (dx, dy, dz, yaw) in ((-26, 40, 26, 20), (30, 70, 40, -30), (-60, 110, 55, 60), (55, 150, 34, 160), (8, 210, 70, 95)):
        w.put("vimana", seat.x + dx, seat.y + dy, seat.z + dz, yaw, 1.3)

    cams["Indra_seat_hero"] = (Vector((seat.x + 13.0, seat.y - 52.0, seat.z + 7.5)), Vector((seat.x - 1.0, seat.y + 6.0, seat.z + 13.0)), 30)
    return w, cams, seat


def tri_count(me):
    return sum(len(p.vertices) - 2 for p in me.polygons)


def setup_render(samples):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.max_bounces = 4
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 1
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    sc.render.resolution_percentage = 100
    try:
        sc.view_settings.view_transform = "AgX"
        try:
            sc.view_settings.look = "AgX - Medium High Contrast"
        except Exception:
            pass
    except Exception:
        sc.view_settings.view_transform = "Standard"
    sc.view_settings.exposure = -0.35
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 85


def main():
    w, cams, seat = build()
    cam_objs = {}
    for name, (loc, tgt, lens) in cams.items():
        co = w.camera(tuple(loc), tuple(tgt), lens)
        co.name = f"CAM_{name}"
        co.data.clip_end = 60000
        cam_objs[name] = co
    t_build = time.time() - T0
    os.makedirs(BLEND_DIR, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BLEND_DIR, f"{SLUG}.blend"), compress=True)
    renders = {}
    if not NO_RENDER:
        setup_render(SAMPLES)
        os.makedirs(os.path.join(OUT, "renders"), exist_ok=True)
        for name, co in cam_objs.items():
            bpy.context.scene.camera = co
            path = os.path.join(OUT, "renders", f"Amaravati_{name}.jpg")
            bpy.context.scene.render.filepath = path
            t = time.time()
            bpy.ops.render.render(write_still=True)
            renders[name] = round(time.time() - t, 1)
            print("rendered", path, renders[name], flush=True)
    counts = {}
    for row in w.layout:
        counts[row["piece"]] = counts.get(row["piece"], 0) + 1
    uniq = {n: tri_count(me) for n, me in w.meshes.items()}
    inst_tris = sum(uniq[p] * c for p, c in counts.items())
    idx = {
        "world": "L_Cosmic: Amaravati and the road of star-worlds", "slug": SLUG, "nb3": "World 21 (CSM)",
        "episode": "s4e11_the_hunter (Ganguli B03 4763-4856)",
        "pieces": {n: {"tris": uniq[n], "instances": counts.get(n, 0)} for n in uniq},
        "instance_count": len(w.layout), "unique_tris": sum(uniq.values()), "instanced_tris": inst_tris,
        "terrain_size_m": {"cloud_platform": 3400, "cloud_sea": 60000, "road_length_m": round(sum(
            (road((i + 1) / 400) - road(i / 400)).length for i in range(400)))},
        "layout": {"road_start": [0, -5200, 914], "city_centre": [0, 6000, 0], "city_radius_m": CITY_R,
                   "indra_seat": [round(seat.x, 1), round(seat.y, 1), round(seat.z, 1)]},
        "cameras": {n: {"loc": [round(v, 1) for v in c[0]], "target": [round(v, 1) for v in c[1]], "lens": c[2]} for n, c in cams.items()},
        "render_seconds": renders, "build_seconds": round(t_build, 1), "samples": SAMPLES,
        "blend": os.path.join(BLEND_DIR, f"{SLUG}.blend"),
    }
    json.dump(idx, open(os.path.join(OUT, "world_index.json"), "w"), indent=1)
    print("instances", len(w.layout), "unique tris", sum(uniq.values()), "instanced tris", inst_tris, "build s", round(t_build, 1))


main()
