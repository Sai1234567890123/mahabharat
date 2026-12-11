#!/usr/bin/env python3
"""Vishvarupa cosmic chamber: an abstract space for Krishna's universal form (no figure).

A black-violet cosmos (procedural star field and nebula in the world shader) holding a vast vertical
mandala: concentric carved-gold rings with black-enamel bands, rings of light, interlocking yantra
triangles, three rings of lotus petals of light, radial god-ray beams, a stack of horizontal halo
rings on the vertical axis, a colonnade of light pillars, orbiting planets and small suns, and a
blazing white-gold core (#FFE9A8) with Krishna-blue (#8C96C8) accents. Glow only on energy and light.

Usage:
  python3 build_vishvarupa.py <out_dir> [--samples N] [--pct P] [--shots wide,up,oblique] [--no-render]
  blender -b --factory-startup -P build_vishvarupa.py -- <out_dir> [--samples N] [--pct P]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import uwkit as U  # noqa: E402
from uwkit import S  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CORE_Z = 60.0
CORE = Vector((0.0, 0.0, CORE_Z))
VERT = Matrix.Rotation(math.pi / 2, 4, "X")  # local XY plane -> world XZ plane (faces -Y)


# ------------------------------------------------------------------ geometry helpers
def revolve(k, profile, seg, mat, m):
    """Revolve a closed 2D loop [(r, h), ...] around local Z (no caps), then transform by mat."""
    rings = []
    for r, h in profile:
        ring = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            ring.append(k.bm.verts.new(mat @ Vector((r * math.cos(a), r * math.sin(a), h))))
        rings.append(ring)
    n = len(rings)
    for p in range(n):
        A, B = rings[p], rings[(p + 1) % n]
        for i in range(seg):
            j = (i + 1) % seg
            k.bm.faces.new((A[i], A[j], B[j], B[i])).material_index = m


def torus(k, R, r, mat, m, seg=96, rseg=8):
    prof = [(R + r * math.cos(2 * math.pi * t / rseg), r * math.sin(2 * math.pi * t / rseg)) for t in range(rseg)]
    revolve(k, prof, seg, mat, m)


def band(k, R0, R1, h, mat, m, seg=128):
    """Flat ring with rectangular section (inner radius R0, outer R1, thickness h)."""
    revolve(k, [(R0, -h / 2), (R1, -h / 2), (R1, h / 2), (R0, h / 2)], seg, mat, m)


def petal(k, base, d, nrm, L, W, T, m, nu=10, nv=8):
    """Pointed lotus petal from base along unit d, flat face normal nrm; closed parametric surface."""
    d = Vector(d).normalized()
    nrm = Vector(nrm).normalized()
    side = d.cross(nrm).normalized()
    base = Vector(base)
    grid = []
    for i in range(nu + 1):
        u = i / nu
        w = W * math.sin(math.pi * min(1.0, u * 1.05)) ** 0.7 * (1 - 0.35 * u)
        t = T * math.sin(math.pi * u) ** 0.8 + 0.01
        cup = 0.15 * W * math.sin(math.pi * u)
        row = []
        for j in range(nv):
            a = 2 * math.pi * j / nv
            p = base + d * (u * L) + side * (w * math.cos(a)) + nrm * (t * math.sin(a) + cup * abs(math.cos(a)))
            row.append(k.bm.verts.new(p))
        grid.append(row)
    for i in range(nu):
        for j in range(nv):
            jj = (j + 1) % nv
            k.bm.faces.new((grid[i][j], grid[i][jj], grid[i + 1][jj], grid[i + 1][j])).material_index = m
    k.bm.faces.new(list(reversed(grid[0]))).material_index = m
    k.bm.faces.new(grid[-1]).material_index = m


def sphere(k, c, r, m, sub=3):
    k.blob(c, r, m, sub, 0.0, 1.0)


# ------------------------------------------------------------------ kit pieces
def kit_core(k):
    """The blazing core: white-gold sphere inside nested halo shells."""
    sphere(k, (0, 0, 0), 5.5, S["GLOWCORE"], 4)
    sphere(k, (0, 0, 0), 9.0, S["HALO"], 3)
    sphere(k, (0, 0, 0), 16.0, S["HALO"], 3)


def kit_mandala(k):
    """Vertical mandala (in world XZ plane, facing -Y): gold/enamel rings, light rings, yantra, lotus."""
    M = VERT
    # carved gold rings with black enamel inner bands
    for R, w in ((20.0, 1.2), (38.0, 1.6), (62.0, 2.0), (96.0, 2.6)):
        band(k, R - w, R, 0.8, M, S["GOLD"])
        band(k, R - w * 0.62, R - w * 0.38, 0.95, M, S["ENAMEL"])
        torus(k, R + 0.2, 0.25, M, S["GOLD"], 160, 6)
        # beads / bosses on the ring
        n = int(R * 0.6)
        for i in range(n):
            a = 2 * math.pi * i / n
            p = M @ Vector((math.cos(a) * (R - w / 2), math.sin(a) * (R - w / 2), 0.55))
            k.blob(p, w * 0.22, S["GOLD"], 1, 0.0, 1.0)
    # rings of light: white-gold and Krishna blue
    for R, r, m in ((12.5, 0.18, "GLOWCORE"), (27.0, 0.22, "GLOWBLUE"), (31.0, 0.12, "GLOWGOLD"), (48.0, 0.3, "GLOWGOLD"),
                    (54.0, 0.16, "GLOWBLUE"), (76.0, 0.35, "GLOWBLUE"), (84.0, 0.2, "GLOWGOLD"), (112.0, 0.45, "GLOWGOLD"),
                    (124.0, 0.25, "GLOWBLUE")):
        torus(k, R, r, M, S[m], 192, 6)
    # interlocking yantra triangles (light bars) between the 20 m and 38 m rings
    for rot, R in ((0, 33.0), (math.pi, 33.0), (math.pi / 2, 24.0), (-math.pi / 2, 24.0)):
        pts = [M @ Vector((R * math.cos(rot + 2 * math.pi * i / 3 + math.pi / 2), R * math.sin(rot + 2 * math.pi * i / 3 + math.pi / 2), 0.3)) for i in range(3)]
        for i in range(3):
            k.limb(pts[i], pts[(i + 1) % 3], 0.22, 0.22, S["GLOWGOLD"], 6)
    # square bhupura gate frame (gold) around the 62 m ring with T gates
    hs = 70.0
    sq = [(-hs, -hs), (hs, -hs), (hs, hs), (-hs, hs)]
    for i in range(4):
        a, b = sq[i], sq[(i + 1) % 4]
        k.limb(M @ Vector((a[0], a[1], 0)), M @ Vector((b[0], b[1], 0)), 0.5, 0.5, S["GOLD"], 6)
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        nx, ny = (mx / hs, my / hs)
        tx, ty = -ny, nx
        g1 = Vector((mx + nx * 8 + tx * 7, my + ny * 8 + ty * 7, 0))
        g2 = Vector((mx + nx * 8 - tx * 7, my + ny * 8 - ty * 7, 0))
        for gp, off in ((g1, 7), (g2, -7)):
            k.limb(M @ Vector((mx + tx * off, my + ty * off, 0)), M @ gp, 0.45, 0.45, S["GOLD"], 6)
        k.limb(M @ g1, M @ g2, 0.45, 0.45, S["GOLD"], 6)
    # lotus petals of light: three rings
    for R0, n, L, Wd, m, off in ((5.5, 8, 7.0, 2.6, "LOTUS", 0.0), (39.0, 16, 9.0, 3.0, "GLOWGOLD", 0.5),
                                  (63.0, 32, 12.0, 3.0, "LOTUS", 0.0)):
        for i in range(n):
            a = 2 * math.pi * (i + off) / n
            dvec = Vector((math.cos(a), math.sin(a), 0))
            base = M @ (dvec * R0)
            petal(k, base, M.to_3x3() @ dvec, M.to_3x3() @ Vector((0, 0, 1)), L, Wd, 0.35, S[m])
    # Krishna-blue inner petals behind the first lotus
    for i in range(8):
        a = 2 * math.pi * (i + 0.5) / 8
        dvec = Vector((math.cos(a), math.sin(a), 0))
        petal(k, M @ (dvec * 5.0 + Vector((0, 0, -0.6))), M.to_3x3() @ dvec, M.to_3x3() @ Vector((0, 0, 1)), 9.0, 3.2, 0.3, S["GLOWBLUE"])


def kit_rays(k, n=24, L=230.0):
    """Radial god-ray beams in the mandala plane: long soft cones from the core outward."""
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        d = VERT.to_3x3() @ Vector((math.cos(a), math.sin(a), 0))
        long = i % 2 == 0
        LL = L if long else L * 0.65
        rot = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        c = d * (14 + LL / 2) + Vector((0, 3.0, 0))
        k.cyl(c, 1.0, 6.5 if long else 4.0, LL, S["RAYBEAM"], 12, rot)


def kit_halo_stack(k):
    """Horizontal rings of light stacked on the vertical axis above and below the core."""
    for z, R, m in ((-34, 30.0, "GLOWBLUE"), (-18, 22.0, "GLOWGOLD"), (18, 22.0, "GLOWGOLD"), (34, 30.0, "GLOWBLUE"),
                    (52, 40.0, "GLOWGOLD"), (74, 52.0, "GLOWBLUE"), (100, 66.0, "GLOWGOLD"), (132, 82.0, "GLOWBLUE")):
        torus(k, R, 0.3, Matrix.Translation((0, 0, z)), S[m], 160, 6)
        band(k, R - 1.0, R - 0.5, 0.2, Matrix.Translation((0, 0, z)), S["GOLD"], 160)
    # central axis beam
    k.cyl((0, 0, 0), 2.0, 2.0, 420.0, S["BEAM"], 16)


def kit_pillar(k, h=360.0):
    """One pillar of light: a soft beam column with gold rings at its foot and capital."""
    k.cyl((0, 0, h / 2), 3.0, 3.0, h, S["BEAM"], 16)
    for z in (h * 0.38, h * 0.62):
        torus(k, 4.2, 0.3, Matrix.Translation((0, 0, z)), S["GLOWGOLD"], 32, 6)


def kit_planet(k, r=6.0, m="PLANETA", ring=False):
    sphere(k, (0, 0, 0), r, S[m], 3)
    if ring:
        band(k, r * 1.5, r * 2.3, 0.08, Matrix.Rotation(0.35, 4, "X"), S["PLANETC"], 64)
        torus(k, r * 2.4, 0.08, Matrix.Rotation(0.35, 4, "X"), S["GLOWBLUE"], 64, 4)


def kit_sun(k, r=3.0):
    sphere(k, (0, 0, 0), r, S["GLOWGOLD"], 3)
    sphere(k, (0, 0, 0), r * 2.6, S["HALO"], 2)


def kit_orbit(k, R=150.0, tilt=0.0, m="GLOWBLUE"):
    torus(k, R, 0.12, Matrix.Rotation(tilt, 4, "X"), S[m], 256, 4)


def kit_star_dust(k, n=700, seed=5):
    """Small floating motes of light scattered in a thick shell around the mandala."""
    rng = U.random.Random(seed)
    for _ in range(n):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(20, 180)
        y = rng.uniform(-90, 120)
        p = Vector((r * math.cos(a), y, r * math.sin(a)))
        k.blob(p, rng.uniform(0.12, 0.4), S["GLOWGOLD"] if rng.random() < 0.7 else S["GLOWBLUE"], 1, 0.0, 1.0)


# ------------------------------------------------------------------ world shader (stars + nebula)
def cosmos_world(strength=1.0):
    bpy = U.bpy
    w = bpy.data.worlds.new("Cosmos")
    bpy.context.scene.world = w
    w.use_nodes = True
    N, L = w.node_tree.nodes, w.node_tree.links
    N.clear()
    o = N.new("ShaderNodeOutputWorld")
    tc = N.new("ShaderNodeTexCoord")
    base = U.hexrgb("#120B2E")
    # nebula: two noise fields through colour ramps (indigo -> teal -> magenta -> gold), low intensity
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.6; nz.inputs["Detail"].default_value = 10
    nz.inputs["Roughness"].default_value = 0.62
    L.new(tc.outputs["Generated"], nz.inputs["Vector"])
    ramp = N.new("ShaderNodeValToRGB")
    els = ramp.color_ramp.elements
    els[0].position = 0.36; els[0].color = (*[c * 0.5 for c in base], 1)
    els[1].position = 0.80; els[1].color = (0.50, 0.16, 0.36, 1)
    e = els.new(0.52); e.color = (0.04, 0.06, 0.26, 1)
    e = els.new(0.64); e.color = (0.16, 0.06, 0.34, 1)
    e = els.new(0.72); e.color = (0.26, 0.10, 0.40, 1)
    L.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nz2 = N.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 4.0; nz2.inputs["Detail"].default_value = 6
    L.new(tc.outputs["Generated"], nz2.inputs["Vector"])
    mask = N.new("ShaderNodeValToRGB")
    mask.color_ramp.elements[0].position = 0.45; mask.color_ramp.elements[0].color = (0.25, 0.25, 0.25, 1)
    mask.color_ramp.elements[1].position = 0.75; mask.color_ramp.elements[1].color = (1, 1, 1, 1)
    L.new(nz2.outputs["Fac"], mask.inputs["Fac"])
    neb = N.new("ShaderNodeMix"); neb.data_type = "RGBA"; neb.blend_type = "MULTIPLY"; neb.inputs[0].default_value = 1.0
    L.new(ramp.outputs["Color"], neb.inputs[6]); L.new(mask.outputs["Color"], neb.inputs[7])
    # stars: voronoi points, two layers
    star_total = None
    for scale, size, gain in ((260.0, 0.06, 6.0), (90.0, 0.04, 14.0)):
        vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = scale
        vo.feature = "F1"
        L.new(tc.outputs["Generated"], vo.inputs["Vector"])
        mr = N.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = size
        mr.inputs["To Min"].default_value = 1.0; mr.inputs["To Max"].default_value = 0.0
        L.new(vo.outputs["Distance"], mr.inputs["Value"])
        pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 3.0
        L.new(mr.outputs["Result"], pw.inputs[0])
        # random brightness per cell (from the cell colour), keep ~35 % of stars
        sepc = N.new("ShaderNodeSeparateColor")
        L.new(vo.outputs["Color"], sepc.inputs[0])
        thr = N.new("ShaderNodeMath"); thr.operation = "GREATER_THAN"; thr.inputs[1].default_value = 0.65
        L.new(sepc.outputs[0], thr.inputs[0])
        m1 = N.new("ShaderNodeMath"); m1.operation = "MULTIPLY"
        L.new(pw.outputs[0], m1.inputs[0]); L.new(thr.outputs[0], m1.inputs[1])
        m2 = N.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; m2.inputs[1].default_value = gain
        L.new(m1.outputs[0], m2.inputs[0])
        if star_total is None:
            star_total = m2
        else:
            ad = N.new("ShaderNodeMath"); ad.operation = "ADD"
            L.new(star_total.outputs[0], ad.inputs[0]); L.new(m2.outputs[0], ad.inputs[1])
            star_total = ad
    starcol = N.new("ShaderNodeMix"); starcol.data_type = "RGBA"; starcol.blend_type = "MULTIPLY"; starcol.inputs[0].default_value = 1.0
    starcol.inputs[7].default_value = (1.0, 0.95, 0.85, 1)
    L.new(star_total.outputs[0], starcol.inputs[6])
    add1 = N.new("ShaderNodeMix"); add1.data_type = "RGBA"; add1.blend_type = "ADD"; add1.inputs[0].default_value = 1.0
    add1.inputs[6].default_value = (*base, 1)
    L.new(neb.outputs[2], add1.inputs[7])
    add2 = N.new("ShaderNodeMix"); add2.data_type = "RGBA"; add2.blend_type = "ADD"; add2.inputs[0].default_value = 1.0
    L.new(add1.outputs[2], add2.inputs[6]); L.new(starcol.outputs[2], add2.inputs[7])
    bg = N.new("ShaderNodeBackground"); bg.inputs["Strength"].default_value = strength
    L.new(add2.outputs[2], bg.inputs["Color"])
    # the background only shows to the camera; it lights the scene very weakly
    lp = N.new("ShaderNodeLightPath")
    dim = N.new("ShaderNodeBackground"); dim.inputs["Color"].default_value = (*base, 1); dim.inputs["Strength"].default_value = 0.3
    mx = N.new("ShaderNodeMixShader")
    L.new(lp.outputs["Is Camera Ray"], mx.inputs["Fac"])
    L.new(dim.outputs[0], mx.inputs[1]); L.new(bg.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], o.inputs["Surface"])


# ------------------------------------------------------------------ layout
def build(W):
    W.piece("Vish_Core", kit_core)
    W.piece("Vish_Mandala", kit_mandala)
    W.piece("Vish_Rays", kit_rays)
    W.piece("Vish_HaloStack", kit_halo_stack)
    W.piece("Vish_Pillar", kit_pillar)
    W.piece("Vish_Planet_A", kit_planet, 7.0, "PLANETA", False)
    W.piece("Vish_Planet_B", kit_planet, 5.0, "PLANETB", True)
    W.piece("Vish_Planet_C", kit_planet, 10.0, "PLANETC", False)
    W.piece("Vish_Sun", kit_sun)
    W.piece("Vish_Orbit", kit_orbit)
    W.piece("Vish_StarDust", kit_star_dust)
    rng = W.rng
    cz = CORE_Z
    W.put("Vish_Core", 0, 0, cz)
    W.put("Vish_Mandala", 0, 0, cz)
    W.put("Vish_Mandala", 0, 90, cz, 0, 1.9)          # a larger echo far behind
    W.put("Vish_Rays", 0, 0, cz)
    W.put("Vish_HaloStack", 0, 0, cz)
    W.put("Vish_StarDust", 0, 0, cz)
    # colonnade of light pillars on a circle around the axis (symmetric about the camera axis)
    n = 16
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        if math.sin(a) < -0.3:  # keep the front arc open so the mandala reads unobstructed
            continue
        W.put("Vish_Pillar", 175 * math.cos(a), 175 * math.sin(a) + 40, cz - 180)
    # orbits (tilted rings around the core) and bodies riding them
    # orbits (tilted rings around the core) and bodies riding them -- mirror-symmetric about the
    # vertical axis plane x = 0 so the locked wide shot stays symmetrical
    orbits = [(150.0, 18.0, 0.0), (205.0, -14.0, 32.0), (205.0, -14.0, -32.0), (250.0, 8.0, 0.0)]
    for R, tilt, yaw in orbits:
        W.put("Vish_Orbit", 0, 0, cz, yaw, R / 150.0, rx=tilt)
    bodies = [("Vish_Planet_A", 118, -40, 32, 1.0), ("Vish_Planet_B", 104, -60, 96, 1.1), ("Vish_Planet_C", 160, 60, 10, 0.9),
              ("Vish_Sun", 70, -90, 140, 1.0), ("Vish_Sun", 96, -70, -18, 1.2), ("Vish_Sun", 200, 30, 70, 1.3),
              ("Vish_Planet_B", 40, 160, -40, 1.2), ("Vish_Planet_A", 190, 80, 130, 1.25)]
    for name, x, y, z, sc in bodies:
        yaw = rng.uniform(0, 60)
        W.put(name, x, y, z, yaw, sc)
        W.put(name, -x, y, z, -yaw, sc)
    W.put("Vish_Planet_C", 0, 150, 175, 0, 1.3)
    W.put("Vish_Sun", 0, 120, -70, 0, 1.4)


def shot_common(W):
    for o in list(U.bpy.data.objects):
        if o.type == "LIGHT":
            U.bpy.data.objects.remove(o)
    W.lights = []
    U.build_materials({
        "MAT_Gold": ("pbr", U.hexrgb("#D9A21B"), 0.3, 1.0, 0.08, 0.05, {"no_haze": True}),
        "MAT_Enamel": ("pbr", U.hexrgb("#14110E"), 0.25, 0.0, 0.0, 0.0, {"no_haze": True}),
        "MAT_GlowCore": ("emit", U.hexrgb("#FFE9A8"), 0, 0, 0, 0, {"strength": 80.0}),
        "MAT_GlowBlue": ("emit", U.hexrgb("#8C96C8"), 0, 0, 0, 0, {"strength": 9.0}),
        "MAT_GlowGold": ("emit", U.hexrgb("#FFC96B"), 0, 0, 0, 0, {"strength": 10.0}),
        "MAT_Lotus": ("emit", U.hexrgb("#FFD49A"), 0, 0, 0, 0, {"strength": 3.2}),
        "MAT_Halo": ("beam", U.hexrgb("#FFE9A8"), 0, 0, 0, 0, {"strength": 5.0, "power": 2.0, "end_fade": False}),
        "MAT_Beam": ("beam", U.hexrgb("#FFE9A8"), 0, 0, 0, 0, {"strength": 0.22, "power": 3.0, "end_fade": True}),
        "MAT_RayBeam": ("beam", U.hexrgb("#FFE9A8"), 0, 0, 0, 0, {"strength": 0.7, "power": 2.5, "radial_fade": 250.0}),
        "MAT_PlanetA": ("pbr", (0.45, 0.20, 0.10), 0.8, 0.0, 0.5, 0.4, {"no_haze": True, "var_scale": 0.3}),
        "MAT_PlanetB": ("pbr", (0.10, 0.18, 0.42), 0.6, 0.0, 0.5, 0.3, {"no_haze": True, "var_scale": 0.3}),
        "MAT_PlanetC": ("pbr", (0.55, 0.47, 0.36), 0.8, 0.0, 0.5, 0.3, {"no_haze": True, "var_scale": 0.3}),
    }, haze=None)
    cosmos_world(1.0)
    W.light("POINT", (0, -2, CORE_Z), 4.0e6, U.hexrgb("#FFE9A8"), 6.0, name="L_Core")
    W.light("POINT", (0, -160, CORE_Z + 40), 3.0e5, U.hexrgb("#8C96C8"), 20.0, name="L_BlueRim")
    U.add_bloom(threshold=1.2, strength=0.55, size=0.6)


def shot_wide(W):
    shot_common(W)
    W.exposure = -0.6
    W.clear_cameras()
    W.camera((0.0, -300.0, CORE_Z), (0.0, 0.0, CORE_Z), lens=26)


def shot_up(W):
    shot_common(W)
    W.exposure = -0.6
    W.clear_cameras()
    W.camera((0.0, -70.0, -40.0), (0.0, 10.0, CORE_Z + 40), lens=20)


def shot_oblique(W):
    """Bonus: three-quarter view that shows the depth of the space (mandala, echo, halo stack, colonnade)."""
    shot_common(W)
    W.exposure = -0.6
    W.clear_cameras()
    W.camera((-230.0, -250.0, CORE_Z + 70.0), (0.0, 20.0, CORE_Z - 5.0), lens=24)


SHOTS = {"wide": ("Vishvarupa_wide_symmetric.jpg", shot_wide), "up": ("Vishvarupa_upward.jpg", shot_up),
         "oblique": ("Vishvarupa_oblique.jpg", shot_oblique)}


def main():
    cli = U.parse_cli(HERE)
    out = cli["out"]
    W = U.UWorld("Vishvarupa", seed=33)
    U.build_materials(haze=None)
    t0 = U.time.time()
    build(W)
    build_s = round(U.time.time() - t0, 1)
    renders = []
    if not cli["no_render"]:
        os.makedirs(os.path.join(out, "renders"), exist_ok=True)
        for key, (fn, setup) in SHOTS.items():
            if cli["shots"] and key not in cli["shots"]:
                continue
            setup(W)
            path = os.path.join(out, "renders", fn)
            sec = W.render(path, 1280, 720, cli["samples"], cli["pct"])
            renders.append({"shot": key, "file": "renders/" + fn, "seconds": sec, "samples": cli["samples"],
                            "res": [1280 * cli["pct"] // 100, 720 * cli["pct"] // 100]})
            print("rendered", key, sec, "s")
    prev = os.path.join(out, "world_index.json")
    if (cli["shots"] or cli["no_render"]) and os.path.exists(prev):  # partial re-render: keep the other shots' records
        import json
        done = {r["shot"] for r in renders}
        renders = [r for r in json.load(open(prev)).get("renders", []) if r["shot"] not in done] + renders
    idx = W.write_index(out, renders, {"build_s": build_s, "notes": "Vishvarupa cosmic chamber (abstract, no figure)"})
    print("pieces", idx["piece_count"], "placements", idx["placement_count"], "placed tris", idx["placed_tris"])


if __name__ == "__main__":
    main()
