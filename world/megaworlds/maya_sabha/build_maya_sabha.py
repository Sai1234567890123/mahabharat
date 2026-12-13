#!/usr/bin/env python3
"""L_MayaSabha (MYS): Maya's hall of illusions at Indraprastha, interior and grounds.

Usage: python build_maya_sabha.py -- <out_dir> [--no-render] [--samples N] [--blend PATH]
  (run through /home/claude/mwtools/mw_bpy.sh; bpy 5.3 as a module)

Scale: Ganguli's Sabha Parva gives the hall as ten thousand cubits around. 10,000 / 4 sides x 0.4572 m
= a 1,143 m square hall, roofed on a 55 x 55 grid of malachite pillars (21.2 m bays) with open courts.
Writes <out_dir>/world_index.json and <out_dir>/renders/MayaSabha_{interior,exterior}.jpg, and the .blend
to /mnt/project-files/megaworlds/maya_sabha/maya_sabha.blend. Fixed seed. Metres, Z up, Y north, fronts -Y.
"""
import json
import math
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "world", "cities"))
import bpy  # noqa: E402
import worldlib as W  # noqa: E402
from worldlib import (BARK, BLUE, FOLIAGE, GOLD, GRASS, GROUND, MALA, MARBLE, MOSS, RED, SAFF, SAND,  # noqa: E402
                      WATER, WOOD, Kit, World)
from mathutils import Matrix  # noqa: E402

T0 = time.time()
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OUT = argv[0] if argv and not argv[0].startswith("--") else HERE
NO_RENDER = "--no-render" in argv
SAMPLES = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 16
BLEND = argv[argv.index("--blend") + 1] if "--blend" in argv else "/mnt/project-files/megaworlds/maya_sabha/maya_sabha.blend"

EXTRA = ["MAT_Crystal", "MAT_Gem", "MAT_CrystalWater", "MAT_ClearWater", "MAT_Floor", "MAT_Plaster", "MAT_Brick", "MAT_Tile"]
W.SLOTS.extend(e for e in EXTRA if e not in W.SLOTS)
CRYSTAL, GEM, CWATER, CLEAR, FLOOR, PLASTER, BRICK, TILE = [W.SLOTS.index(e) for e in EXTRA]

CUBIT = 0.4572
SIDE = 10000 / 4 * CUBIT          # 1143 m
H = SIDE / 2
NB = 54                           # bays per side
P = SIDE / NB                     # 21.17 m
FZ = 3.0                          # hall floor height
PH = 21.0                         # pillar height to beam
ROOF = FZ + 23.4                  # roof top
HAZE = (0.86, 0.82, 0.84)


def bx(i):
    return -H + (i + 0.5) * P


def px(k):
    return -H + k * P


SET_Y = bx(3)                     # the locked crystal set sits in bay row 3, bays 26 and 27
POOL = (1.8, 19.4, -8.6, 8.6)     # local x0, x1, y0, y1 of the real pool (hole in the floor)


def smooth(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def ground(x, y):
    r = max(abs(x), abs(y))
    n = 1.4 * math.sin(x * 0.004 + 1) * math.cos(y * 0.0035) + 0.7 * math.sin(x * 0.011 + y * 0.009)
    z = n * smooth(1050, 1500, r)
    z -= 6.0 * smooth(1820, 1980, x) * (1 - smooth(2420, 2600, x))           # Yamuna channel to the east
    z += max(0.0, -x - 2200) * 0.11 * (1 + 0.35 * math.sin(y * 0.003 + 0.7))  # Aravalli (Delhi) ridge, west
    z += max(0.0, y - 2700) * 0.05 * (1 + 0.5 * math.sin(x * 0.004))
    return z


# ------------------------------------------------------------------ materials
def haze_mix(nt, shader_socket, dist=2800.0, hmax=0.8, strength=0.3):
    N, L = nt.nodes, nt.links
    o = N.new("ShaderNodeOutputMaterial")
    cam = N.new("ShaderNodeCameraData")
    m1 = N.new("ShaderNodeMath"); m1.operation = "DIVIDE"; m1.inputs[1].default_value = -dist
    L.new(cam.outputs["View Distance"], m1.inputs[0])
    m2 = N.new("ShaderNodeMath"); m2.operation = "EXPONENT"; L.new(m1.outputs[0], m2.inputs[0])
    m3 = N.new("ShaderNodeMath"); m3.operation = "SUBTRACT"; m3.inputs[0].default_value = 1.0
    L.new(m2.outputs[0], m3.inputs[1])
    m4 = N.new("ShaderNodeMath"); m4.operation = "MULTIPLY"; m4.inputs[1].default_value = hmax
    L.new(m3.outputs[0], m4.inputs[0])
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*HAZE, 1); em.inputs["Strength"].default_value = strength
    mix = N.new("ShaderNodeMixShader")
    L.new(m4.outputs[0], mix.inputs["Fac"]); L.new(shader_socket, mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], o.inputs["Surface"])


def mk(name, rgb, rough=0.5, metal=0.0, trans=0.0, ior=1.45, emit=0.0, bump=0.0, bump_scale=3.0, wave=False,
       checker=None):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb, 1)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    N, L = nt.nodes, nt.links
    p = N.new("ShaderNodeBsdfPrincipled")
    p.inputs["Base Color"].default_value = (*rgb, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    p.inputs["IOR"].default_value = ior
    for key in ("Transmission Weight", "Transmission"):
        if key in p.inputs:
            p.inputs[key].default_value = trans
            break
    if emit:
        p.inputs["Emission Color"].default_value = (*rgb, 1)
        p.inputs["Emission Strength"].default_value = emit
    geo = N.new("ShaderNodeNewGeometry")
    if checker:
        ck = N.new("ShaderNodeTexChecker")
        ck.inputs["Scale"].default_value = checker[0]
        ck.inputs["Color1"].default_value = (*checker[1], 1)
        ck.inputs["Color2"].default_value = (*checker[2], 1)
        L.new(geo.outputs["Position"], ck.inputs["Vector"])
        L.new(ck.outputs["Color"], p.inputs["Base Color"])
    if bump:
        tex = N.new("ShaderNodeTexWave" if wave else "ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = bump_scale
        if wave:
            tex.inputs["Distortion"].default_value = 6.0
        L.new(geo.outputs["Position"], tex.inputs["Vector"])
        b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = bump
        L.new(tex.outputs["Fac"], b.inputs["Height"]); L.new(b.outputs["Normal"], p.inputs["Normal"])
    haze_mix(nt, p.outputs["BSDF"])
    return mat


def clear_water():
    """Still water as transparent + fresnel mirror, so light and shadow reach the floor-patterned bed."""
    mat = bpy.data.materials.get("MAT_ClearWater") or bpy.data.materials.new("MAT_ClearWater")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    N, L = nt.nodes, nt.links
    tr = N.new("ShaderNodeBsdfTransparent")
    gl = N.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.0
    fr = N.new("ShaderNodeFresnel"); fr.inputs["IOR"].default_value = 1.333
    mx = N.new("ShaderNodeMixShader")
    L.new(fr.outputs[0], mx.inputs["Fac"]); L.new(tr.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2])
    haze_mix(nt, mx.outputs[0])


def build_materials():
    W.LOOK["MAT_Malachite"] = ((0.035, 0.30, 0.12), 0.12, 0.0, 0.35, 0.02)
    W.LOOK["MAT_Grass"] = ((0.20, 0.33, 0.09), 0.9, 0.0, 0.3, 0.3)
    W.LOOK["MAT_Foliage"] = ((0.10, 0.24, 0.06), 0.6, 0.0, 0.35, 0.4)
    W.materials(haze_rgb=HAZE, haze_dist=2800.0, haze_max=0.8, haze_strength=0.3, water_rgb=(0.10, 0.36, 0.38))
    mk("MAT_Crystal", (0.88, 0.97, 1.0), rough=0.02, trans=1.0, ior=1.45)
    mk("MAT_Gem", (0.75, 0.04, 0.10), rough=0.08, emit=0.6)
    # the crystal floor that LOOKS like water: deep teal, mirror-glossy, wave-rippled normals, solid
    mk("MAT_CrystalWater", (0.03, 0.20, 0.22), rough=0.01, bump=0.08, bump_scale=0.35, wave=True)
    # the real pool that LOOKS like floor: perfectly clear still water over a floor-patterned bed
    clear_water()
    mk("MAT_Floor", (0.9, 0.86, 0.78), rough=0.07, checker=(0.33, (0.92, 0.88, 0.80), (0.74, 0.66, 0.50)))
    mk("MAT_Plaster", (0.86, 0.80, 0.70), rough=0.9, bump=0.1)
    mk("MAT_Brick", (0.55, 0.28, 0.17), rough=0.9, bump=0.2)
    mk("MAT_Tile", (0.60, 0.24, 0.12), rough=0.75, bump=0.1, bump_scale=6)


# ------------------------------------------------------------------ helpers
def barrel(k, c, r, L, m, seg=16, axis="X"):
    """Closed half-cylinder (Early Historic wagon / chaitya roof), flat side down."""
    bm = k.bm
    a0, a1 = [], []
    for i in range(seg + 1):
        a = math.pi * i / seg
        u, z = r * math.cos(a), r * math.sin(a)
        if axis == "X":
            a0.append(bm.verts.new((c[0] - L / 2, c[1] + u, c[2] + z)))
            a1.append(bm.verts.new((c[0] + L / 2, c[1] + u, c[2] + z)))
        else:
            a0.append(bm.verts.new((c[0] + u, c[1] - L / 2, c[2] + z)))
            a1.append(bm.verts.new((c[0] + u, c[1] + L / 2, c[2] + z)))
    for i in range(seg):
        bm.faces.new((a0[i], a0[i + 1], a1[i + 1], a1[i])).material_index = m
    bm.faces.new(a0).material_index = m
    bm.faces.new(list(reversed(a1))).material_index = m
    bm.faces.new((a0[0], a1[0], a1[-1], a0[-1])).material_index = m


def studs(k, x0, x1, z0, z1, y, nx, nz, size=0.22, axis="X"):
    for i in range(nx):
        for j in range(nz):
            u = x0 + (x1 - x0) * (i + 0.5) / nx
            z = z0 + (z1 - z0) * (j + 0.5) / nz
            m = GEM if (i + j) % 2 == 0 else BLUE
            c = (u, y, z) if axis == "X" else (y, u, z)
            k.box(c, (size, size, size), m, math.pi / 4)


# ------------------------------------------------------------------ kit: hall
def kit_pillar(k):
    """Malachite pillar: marble and gold base, fluted green shaft with jewelled gold bands, gold lotus bell capital."""
    k.box((0, 0, 0.35), (3.4, 3.4, 0.7), MARBLE)
    k.box((0, 0, 0.85), (3.0, 3.0, 0.3), GOLD)
    k.lathe([(1.35, 0), (1.15, 0.35), (1.05, 0.6)], (0, 0, 1.0), GOLD, 24)
    k.lathe([(1.05, 0), (0.9, 16.5)], (0, 0, 1.6), MALA, 32, 0.035, 16)
    for z in (5.0, 11.0, 16.4):
        k.lathe([(1.08, 0), (1.12, 0.25), (1.06, 0.5)], (0, 0, z), GOLD, 24)
        for i in range(8):
            a = 2 * math.pi * i / 8
            k.box((1.12 * math.cos(a), 1.12 * math.sin(a), z + 0.25), (0.22, 0.22, 0.22), GEM if i % 2 else BLUE, a)
    k.lathe([(0.9, 0), (0.95, 0.3), (1.3, 0.9), (1.65, 1.6), (1.75, 1.9), (1.2, 2.0)], (0, 0, 18.1), GOLD, 32, 0.05, 16)
    k.box((0, 0, 20.35), (3.0, 3.0, 0.5), GOLD)
    k.box((0, 0, 20.8), (2.6, 2.6, 0.4), MALA)
    studs(k, -1.2, 1.2, 20.1, 20.6, -1.52, 4, 1, 0.2)


def kit_roof_bay(k, court=False):
    """One roof bay: beams on its -X and -Y edges; a lapis coffered slab with gold ribs unless it is an open court."""
    k.box((0, -P / 2, PH + 0.8), (P, 1.6, 1.6), GOLD)
    k.box((-P / 2, 0, PH + 0.8), (1.6, P, 1.6), GOLD)
    if court:
        k.box((0, -P / 2, ROOF - FZ - 0.4), (P, 1.0, 0.8), MARBLE)
        k.box((-P / 2, 0, ROOF - FZ - 0.4), (1.0, P, 0.8), MARBLE)
        return
    k.box((0, 0, PH + 2.0), (P, P, 0.8), MARBLE)
    k.box((0, 0, PH + 2.45), (P - 2.2, P - 2.2, 0.1), MALA)
    k.box((0, 0, PH + 1.55), (P - 1.8, P - 1.8, 0.1), BLUE)
    for t in (-P / 6, P / 6):
        k.box((t, 0, PH + 1.3), (0.4, P - 1.6, 0.5), GOLD)
        k.box((0, t, PH + 1.3), (P - 1.6, 0.4, 0.5), GOLD)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.lathe([(0.6, 0), (0.35, -0.35), (0.05, -0.5)], (sx * P / 6, sy * P / 6, PH + 1.05), GEM, 12)


def kit_beam(k):
    k.box((0, 0, PH + 0.8), (P + 1.6, 1.6, 1.6), GOLD)


def kit_court_tile(k):
    """Water-floor tile under each open court: crystal that reads as a still pool, in a gold line."""
    k.box((0, 0, 0.0), (13.0, 13.0, 0.04), CWATER)
    for s in (-1, 1):
        k.box((0, s * 6.6, 0.0), (13.4, 0.2, 0.05), GOLD)
        k.box((s * 6.6, 0, 0.0), (0.2, 13.4, 0.05), GOLD)


def kit_parapet(k):
    k.box((0, 0, 0.9), (P, 1.0, 1.8), MARBLE)
    k.box((0, 0, 1.9), (P, 1.2, 0.25), GOLD)
    for i in range(3):
        k.kalash(-P / 3 + i * P / 3, 0, 2.0, 0.55)


def kit_jewel_screen(k):
    """Low jewel-inlaid screen between perimeter pillars (the walls 'set with gems that look like gardens')."""
    L = P - 3.4
    k.box((0, 0, 0.3), (L, 0.9, 0.6), MARBLE)
    k.box((0, 0, 2.6), (L - 0.4, 0.5, 4.0), MALA)
    k.box((0, 0, 4.75), (L, 0.8, 0.35), GOLD)
    for y in (-0.27, 0.27):
        studs(k, -L / 2 + 0.6, L / 2 - 0.6, 1.0, 4.2, y, 9, 3, 0.3)


def kit_stairs(k):
    k.stairs(0, 0, 0, 40, 10, 0.3, 0.5, MARBLE, -1)
    for s in (-1, 1):
        k.box((s * 20.8, -2.5, 1.6), (1.6, 5.2, 3.2), MALA)
        k.kalash(s * 20.8, -5.0, 0.0, 1.2)


def kit_plinth(k):
    k.box((0, 0, (FZ - 1.6 - 0.5) / 2), (SIDE + 10, SIDE + 10, FZ - 1.6 + 0.5), MARBLE)
    k.box((0, 0, 0.3), (SIDE + 11, SIDE + 11, 0.6), SAND)


def kit_floor(k):
    """Polished floor slab, 1.6 m deep, with the real pool cut out of it."""
    E = H + 5
    x0, x1, y0, y1 = POOL[0], POOL[1], SET_Y + POOL[2], SET_Y + POOL[3]
    z, t = FZ - 0.8, 1.6
    k.box((0, (-E + y0) / 2, z), (2 * E, y0 + E, t), FLOOR)
    k.box((0, (y1 + E) / 2, z), (2 * E, E - y1, t), FLOOR)
    k.box(((-E + x0) / 2, (y0 + y1) / 2, z), (x0 + E, y1 - y0, t), FLOOR)
    k.box(((x1 + E) / 2, (y0 + y1) / 2, z), (E - x1, y1 - y0, t), FLOOR)


def kit_crystal_tank_locked(k):
    """LOCKED ASSET MYS3D_CrystalTank (S3E09 sc02 and sc14): left, a crystal floor that looks like water;
    right, a real tank of clear water that looks like floor, with crystal lotuses on emerald leaves and a
    flight of crystal stairs. Origin = floor level at the set centre."""
    x0, x1, y0, y1 = POOL
    # crystal floor (dry): mirror-teal crystal with ripple, same gold line as the pool so neither gives itself away
    k.box((-(x0 + x1) / 2, 0, 0.0), (x1 - x0, y1 - y0, 0.05), CWATER)
    for cx in (-(x0 + x1) / 2, (x0 + x1) / 2):
        for s in (-1, 1):
            k.box((cx, s * (y1 - y0 + 0.3) / 2, 0.0), (x1 - x0 + 0.6, 0.3, 0.06), GOLD)
            k.box((cx + s * (x1 - x0 + 0.3) / 2, 0, 0.0), (0.3, y1 - y0 + 0.6, 0.06), GOLD)
    # real pool: floor-patterned bed 1.4 m down, clear water skin 8 cm below the floor line
    k.box(((x0 + x1) / 2, 0, -1.5), (x1 - x0, y1 - y0, 0.2), FLOOR)
    k.box(((x0 + x1) / 2, 0, -0.1), (x1 - x0 - 0.02, y1 - y0 - 0.02, 0.04), CLEAR)
    k.stairs((x0 + x1) / 2, y1, -1.4, 5.0, 5, 0.27, 0.5, CRYSTAL, -1)
    rng = random.Random(11)
    for i in range(9):
        lx = rng.uniform(x0 + 1.5, x1 - 1.5)
        ly = rng.uniform(y0 + 1.5, y1 - 4.0)
        k.cyl((lx, ly, -0.12), 0.75, 0.75, 0.03, MALA, 16)
        if i % 2 == 0:
            k.lathe([(0.08, 0), (0.45, 0.15), (0.55, 0.42), (0.3, 0.5)], (lx + 0.3, ly, -0.12), CRYSTAL, 10, 0.25, 5)
            k.box((lx + 0.3, ly, -0.05), (0.08, 0.08, 0.15), GOLD)


def kit_crystal_door(k, open_=False):
    """Gold doorframe facing -Y with a crystal leaf: closed panes look open, open leaves look closed."""
    for s in (-1, 1):
        k.box((s * 4.3, 0, 3.75), (0.6, 0.9, 7.5), GOLD)
    k.box((0, 0, 7.9), (9.4, 1.0, 0.8), GOLD)
    studs(k, -4.0, 4.0, 7.6, 8.2, -0.52, 8, 1, 0.25)
    k.box((0, 0, 0.05), (8.0, 1.0, 0.1), MALA)
    if not open_:
        k.box((0, 0, 3.75), (8.0, 0.12, 7.5), CRYSTAL)
    else:
        a = math.radians(80)
        k.box((-4 + 2 * math.cos(a), 2 * math.sin(a), 3.75), (4.0, 0.12, 7.5), CRYSTAL, a)
        k.box((4 - 2 * math.cos(a), 2 * math.sin(a), 3.75), (4.0, 0.12, 7.5), CRYSTAL, math.pi - a)


def kit_jewel_wall_y(k):
    """Corridor wall segment along Y: malachite panels inlaid with gem 'gardens', gold rail."""
    k.box((0, 0, 0.3), (1.0, P, 0.6), MARBLE)
    k.box((0, 0, 4.6), (0.6, P, 8.0), MALA)
    k.box((0, 0, 8.8), (0.9, P, 0.4), GOLD)
    for x in (-0.32, 0.32):
        studs(k, -P / 2 + 1, P / 2 - 1, 1.2, 8.0, x, 10, 5, 0.3, axis="Y")


def kit_roof_pavilion(k):
    k.box((0, 0, 0.5), (18, 12, 1.0), MARBLE)
    for x in (-7.5, -2.5, 2.5, 7.5):
        for y in (-4.6, 4.6):
            k.cyl((x, y, 4.0), 0.5, 0.42, 6.0, MALA, 12)
    k.box((0, 0, 7.3), (18.4, 12.4, 0.6), GOLD)
    barrel(k, (0, 0, 7.6), 5.9, 19.0, GOLD, 16)
    for x in (-6, 0, 6):
        k.kalash(x, 0, 13.3, 0.9)


def kit_crown_pavilion(k):
    """Central rooftop crown: stacked crossing wagon-vaults in gold over malachite, the hall 'shining as if on fire'."""
    k.box((0, 0, 1.0), (72, 72, 2.0), MARBLE)
    for i in range(8):
        for j in range(8):
            if i in (0, 7) or j in (0, 7):
                k.cyl((-31.5 + i * 9, -31.5 + j * 9, 7.0), 0.9, 0.8, 10.0, MALA, 12)
    k.box((0, 0, 12.6), (70, 70, 1.2), GOLD)
    barrel(k, (0, 0, 13.2), 16, 66, GOLD, 24, "X")
    barrel(k, (0, 0, 13.2), 16, 66, GOLD, 24, "Y")
    k.box((0, 0, 32.0), (30, 30, 8), MALA)
    barrel(k, (0, 0, 36.0), 9, 32, GOLD, 20, "X")
    barrel(k, (0, 0, 36.0), 9, 32, GOLD, 20, "Y")
    k.kalash(0, 0, 44.5, 3.2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.kalash(sx * 33, sy * 33, 13.2, 1.6)


# ------------------------------------------------------------------ kit: grounds and city
def kit_lotus_tank(k):
    """Raised garden tank, 50 x 30 m: marble coping and steps, water, emerald leaves and gold lotuses."""
    L, D = 50.0, 30.0
    for s in (-1, 1):
        k.box((0, s * (D / 2 + 1), 0.4), (L + 4, 2, 0.8), MARBLE)
        k.box((s * (L / 2 + 1), 0, 0.4), (2, D, 0.8), MARBLE)
        k.stairs(s * (L / 2 + 2), 0, 0, 8, 3, 0.27, 0.5, MARBLE, -1) if s < 0 else None
    k.box((0, 0, 0.2), (L, D, 0.4), MOSS)
    k.box((0, 0, 0.55), (L, D, 0.02), WATER)
    rng = random.Random(5)
    for i in range(40):
        x, y = rng.uniform(-L / 2 + 2, L / 2 - 2), rng.uniform(-D / 2 + 2, D / 2 - 2)
        k.cyl((x, y, 0.58), rng.uniform(0.6, 1.2), 0.8, 0.03, MALA if i % 3 else GRASS, 10)
        if i % 4 == 0:
            k.lathe([(0.05, 0), (0.3, 0.1), (0.36, 0.3), (0.2, 0.36)], (x, y, 0.6), GOLD, 8, 0.25, 4)


def kit_garden_pavilion(k):
    k.box((0, 0, 0.4), (12, 9, 0.8), MARBLE)
    for x in (-5, 0, 5):
        for y in (-3.6, 3.6):
            k.cyl((x, y, 3.2), 0.28, 0.24, 4.8, WOOD, 10)
    k.box((0, 0, 5.8), (12.6, 9.6, 0.5), WOOD)
    barrel(k, (0, 0, 6.0), 4.9, 13.0, TILE, 14)
    k.kalash(0, 0, 10.8, 0.6)


def kit_lamp_pillar(k):
    k.box((0, 0, 0.4), (1.6, 1.6, 0.8), MARBLE)
    k.lathe([(0.32, 0), (0.25, 7.5)], (0, 0, 0.8), MALA, 12)
    k.lathe([(0.25, 0), (0.6, 0.6), (0.7, 0.9), (0.2, 1.1)], (0, 0, 8.3), GOLD, 12)
    k.kalash(0, 0, 9.4, 0.4)


def kit_garden_wall(k):
    k.box((0, 0, 2.5), (50, 1.4, 5.0), PLASTER)
    k.box((0, 0, 5.2), (50.4, 1.8, 0.4), TILE)


def kit_torana_gate(k):
    k.torana(0, 0, 0, 22, 16, BRICK, 3, 2.2)
    for s in (-1, 1):
        k.kalash(s * 11, 0, 17.0, 1.0)


def kit_tree_ashoka(k, rng):
    k.limb((0, 0, -0.3), (0, 0, 9), 0.35, 0.2, BARK)
    for i in range(6):
        z = 3.5 + i * 1.7
        r = 2.4 - i * 0.33
        k.blob((rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), z), r, FOLIAGE, 2, 0.25, 0.9, rng)


def kit_shrub(k, rng):
    for i in range(5):
        k.blob((rng.uniform(-1.5, 1.5), rng.uniform(-1.5, 1.5), 0.8), rng.uniform(0.8, 1.3), FOLIAGE, 1, 0.3, 0.8, rng)
    for i in range(4):
        k.blob((rng.uniform(-1.4, 1.4), rng.uniform(-1.4, 1.4), 1.6), 0.35, SAFF, 1, 0.2, 1.0, rng)


def kit_house(k, w, d, h, roof, m=PLASTER):
    k.box((0, 0, 0.3), (w + 0.8, d + 0.8, 0.6), BRICK)
    k.box((0, 0, h / 2 + 0.6), (w, d, h), m)
    floors = max(1, int(h / 3.4))
    for f in range(floors):
        for j in range(max(1, int(w / 3))):
            k.box((-w / 2 + (j + 0.5) * w / max(1, int(w / 3)), -d / 2 - 0.05, 0.6 + (f + 0.55) * h / floors),
                  (0.9, 0.2, 1.3), WOOD)
    top = h + 0.6
    if roof == "flat":
        k.box((0, 0, top + 0.5), (w, d, 1.0), m)
        k.box((0, 0, top + 0.05), (w - 1.0, d - 1.0, 0.1), WOOD)
    elif roof == "barrel":
        barrel(k, (0, 0, top), d / 2 + 0.3, w + 0.6, TILE, 12)
    else:
        k.box((0, 0, top + 0.2), (w + 0.4, d + 0.4, 0.4), WOOD)
        k.box((w * 0.15, d * 0.1, top + 1.9), (w * 0.5, d * 0.55, 3.0), m)
        barrel(k, (w * 0.15, d * 0.1, top + 3.4), d * 0.3, w * 0.55, TILE, 10)


def kit_prasada(k):
    """Multi-storey palace mansion (brick, lime plaster, timber balconies, wagon-vault crown)."""
    z = 0.0
    for s in range(4):
        w = 26 - 5 * s
        k.box((0, 0, z + 2.6), (w, w * 0.8, 5.2), PLASTER if s % 2 == 0 else BRICK)
        k.box((0, 0, z + 5.4), (w + 1.6, w * 0.8 + 1.6, 0.4), WOOD)
        z += 5.6
    barrel(k, (0, 0, z), 4.2, 11, GOLD, 12)
    for x in (-4, 0, 4):
        k.kalash(x, 0, z + 4.0, 0.6)


def kit_city_wall(k):
    k.wall((-40, 0), (40, 0), 12, 6, BRICK, 3.0)


def kit_wall_tower(k):
    k.box((0, 0, 9), (12, 12, 18), BRICK)
    k.box((0, 0, 18.4), (13, 13, 0.8), WOOD)
    barrel(k, (0, 0, 18.8), 5.6, 13, TILE, 12)


def kit_terrain(k):
    k.terrain(7000, 240, ground, GROUND)
    for f in k.bm.faces:
        c = f.calc_center_median()
        r = max(abs(c.x), abs(c.y))
        if r < 985 and not (abs(c.x) < 28 or abs(c.y) < 28):
            f.material_index = GRASS
        elif c.z > 25:
            f.material_index = MOSS
        elif r > 1800 and (math.sin(c.x * 0.006) * math.cos(c.y * 0.005)) > 0.1:
            f.material_index = GRASS


def kit_yamuna(k):
    k.box((2200, 0, -3.0), (520, 7000, 0.05), WATER)


# ------------------------------------------------------------------ build
def build():
    w = World("maya_sabha", seed=1408)
    build_materials()
    rng = random.Random(1408)

    def piece(name, fn, *a):
        k = Kit()
        fn(k, *a)
        w.piece(name, k)

    piece("terrain", kit_terrain)
    piece("yamuna", kit_yamuna)
    piece("hall_plinth", kit_plinth)
    piece("hall_floor", kit_floor)
    piece("pillar", kit_pillar)
    piece("roof_bay", kit_roof_bay, False)
    piece("roof_court", kit_roof_bay, True)
    piece("beam", kit_beam)
    piece("court_tile", kit_court_tile)
    piece("parapet", kit_parapet)
    piece("jewel_screen", kit_jewel_screen)
    piece("hall_stairs", kit_stairs)
    piece("MYS3D_CrystalTank_LOCKED", kit_crystal_tank_locked)
    piece("crystal_door_closed", kit_crystal_door, False)
    piece("crystal_door_open", kit_crystal_door, True)
    piece("jewel_wall_y", kit_jewel_wall_y)
    piece("roof_pavilion", kit_roof_pavilion)
    piece("crown_pavilion", kit_crown_pavilion)
    piece("lotus_tank", kit_lotus_tank)
    piece("garden_pavilion", kit_garden_pavilion)
    piece("lamp_pillar", kit_lamp_pillar)
    piece("garden_wall", kit_garden_wall)
    piece("torana_gate", kit_torana_gate)
    trng = random.Random(77)
    piece("tree_kadamba", lambda k: W.tree(k, 0, 0, 0, 14, trng, 1.05))
    piece("tree_banyan", lambda k: W.tree(k, 0, 0, 0, 17, trng, 1.45, banyan=True))
    piece("tree_mango", lambda k: W.tree(k, 0, 0, 0, 11, trng, 1.2))
    piece("tree_ashoka", kit_tree_ashoka, trng)
    piece("shrub", kit_shrub, trng)
    piece("house_flat", kit_house, 12, 10, 6.5, "flat")
    piece("house_barrel", kit_house, 10, 8, 5.0, "barrel", BRICK)
    piece("house_upper", kit_house, 14, 11, 7.0, "upper")
    piece("house_long", kit_house, 20, 9, 4.5, "barrel")
    piece("prasada", kit_prasada)
    piece("city_wall", kit_city_wall)
    piece("wall_tower", kit_wall_tower)

    put = w.put
    put("terrain"); put("yamuna"); put("hall_plinth"); put("hall_floor")

    # ---- the hall: pillar forest, roof bays and courts
    skip = {(27, 3), (27, 4)} | {(27, m) for m in range(5, 13)}
    for i in range(NB + 1):
        for j in range(NB + 1):
            if (i, j) not in skip:
                put("pillar", px(i), px(j), FZ)
    hero_courts = {(26, 2), (27, 2), (26, 3), (27, 3)}
    for i in range(NB):
        for j in range(NB):
            court = (i % 3 == 1 and j % 3 == 1) or (i, j) in hero_courts
            put("roof_court" if court else "roof_bay", bx(i), bx(j), FZ)
            if court and (i, j) not in hero_courts:
                put("court_tile", bx(i), bx(j), FZ)
    for t in range(NB):
        put("beam", H, bx(t), FZ, 90)
        put("beam", bx(t), H, FZ)
    for t in range(NB):
        put("parapet", bx(t), -H, ROOF, 0); put("parapet", bx(t), H, ROOF, 180)
        put("parapet", -H, bx(t), ROOF, 270); put("parapet", H, bx(t), ROOF, 90)
        if t % 9 != 4 and t not in (26, 27):
            put("jewel_screen", bx(t), -H, FZ, 0); put("jewel_screen", bx(t), H, FZ, 180)
            put("jewel_screen", -H, bx(t), FZ, 270); put("jewel_screen", H, bx(t), FZ, 90)
    for yaw, (x, y) in ((0, (0, -H - 5)), (90, (H + 5, 0)), (180, (0, H + 5)), (270, (-H - 5, 0))):
        put("hall_stairs", x, y, 0.0, yaw)
    # ---- the illusion set (locked), the crystal-door corridor
    put("MYS3D_CrystalTank_LOCKED", 0.0, SET_Y, FZ)
    for m in range(5, 12):
        for s in (-1, 1):
            put("jewel_wall_y", s * 5.0, bx(m), FZ)
    for m in range(5, 13):
        put("crystal_door_open" if m % 3 == 1 else "crystal_door_closed", 0.0, px(m), FZ)
    # ---- roof
    put("crown_pavilion", 0, 0, ROOF)
    for i in (3, 12, 21, 33, 42, 51):
        for j in (3, 12, 21, 33, 42, 51):
            put("roof_pavilion", bx(i), bx(j), ROOF, 90 if (i + j) % 2 else 0)

    # ---- gardens: tanks, pavilions, lamp avenues, enclosure, trees
    tanks = []
    for side in range(4):
        for t in (-650, -400, -170, 170, 400, 650):
            d = 790
            x, y, yaw = [(t, -d, 0), (d, t, 90), (t, d, 0), (-d, t, 90)][side]
            put("lotus_tank", x, y, 0.0, yaw)
            tanks.append((x, y, 31 if yaw == 0 else 21, 21 if yaw == 0 else 31))
    for cx in (-1, 1):
        for cy in (-1, 1):
            put("lotus_tank", cx * 880, cy * 880, 0.0, 0, 1.4)
            tanks.append((cx * 880, cy * 880, 40, 28))
    pav = []
    for n in range(28):
        while True:
            x, y = rng.uniform(-950, 950), rng.uniform(-950, 950)
            if max(abs(x), abs(y)) > 640 and min(abs(x), abs(y)) > 40 and all(abs(x - a) > b + 10 or abs(y - c) > e + 10 for a, c, b, e in tanks):
                break
        put("garden_pavilion", x, y, 0.0, rng.choice((0, 90)))
        pav.append((x, y))
    for s in (-1, 1):
        for d in range(600, 975, 25):
            for yaw, (x, y) in ((0, (s * 20, -d)), (0, (s * 20, d)), (90, (d, s * 20)), (90, (-d, s * 20))):
                put("lamp_pillar", x, y, 0.0, yaw)
    G = 985
    for t in range(-G + 25, G, 50):
        if abs(t) < 30:
            continue
        put("garden_wall", t, -G, 0.0, 0); put("garden_wall", t, G, 0.0, 0)
        put("garden_wall", -G, t, 0.0, 90); put("garden_wall", G, t, 0.0, 90)
    for yaw, (x, y) in ((0, (0, -G)), (0, (0, G)), (90, (G, 0)), (90, (-G, 0))):
        put("torana_gate", x, y, 0.0, yaw)

    def clear(x, y, pad=6):
        if any(abs(x - a) < b + pad and abs(y - c) < e + pad for a, c, b, e in tanks):
            return False
        return all(abs(x - a) > 12 or abs(y - b) > 12 for a, b in pav)

    trees = ["tree_kadamba", "tree_banyan", "tree_mango", "tree_ashoka"]
    n = 0
    while n < 1700:
        x, y = rng.uniform(-975, 975), rng.uniform(-975, 975)
        r = max(abs(x), abs(y))
        if r < 612 or min(abs(x), abs(y)) < 30 or not clear(x, y):
            continue
        put(rng.choices(trees, (4, 1, 3, 3))[0], x, y, 0.0, rng.uniform(0, 360), rng.uniform(0.8, 1.25))
        n += 1
    n = 0
    while n < 700:
        x, y = rng.uniform(-975, 975), rng.uniform(-975, 975)
        if max(abs(x), abs(y)) < 590 or min(abs(x), abs(y)) < 26 or not clear(x, y, 3):
            continue
        put("shrub", x, y, 0.0, rng.uniform(0, 360), rng.uniform(0.7, 1.3))
        n += 1

    # ---- Indraprastha beyond: blocks of houses, mansions on the avenues, brick ramparts, the Yamuna
    CW = 1760
    houses = ["house_flat", "house_barrel", "house_upper", "house_long"]
    step = 52
    for gx in range(-CW + 40, CW - 30, step):
        for gy in range(-CW + 40, CW - 30, step):
            if max(abs(gx), abs(gy)) < 1060 or min(abs(gx), abs(gy)) < 40 or gx > 1720:
                continue
            for q in range(2):
                x = gx + rng.uniform(-14, 14)
                y = gy + rng.uniform(-14, 14)
                put(rng.choices(houses, (4, 3, 3, 2))[0], x, y, ground(x, y) - 0.3,
                    rng.choice((0, 90, 180, 270)) + rng.uniform(-4, 4), rng.uniform(0.85, 1.3))
            if rng.random() < 0.35:
                x, y = gx + rng.uniform(-24, 24), gy + rng.uniform(-24, 24)
                put(rng.choice(trees), x, y, ground(x, y), rng.uniform(0, 360), rng.uniform(0.7, 1.1))
    for d in range(1100, CW - 40, 130):
        for s in (-1, 1):
            for x, y in ((s * 70, -d), (s * 70, d), (d, s * 70), (-d, s * 70)):
                put("prasada", x, y, ground(x, y) - 0.5, rng.choice((0, 90)), rng.uniform(0.9, 1.25))
    for t in range(-CW + 40, CW, 80):
        if abs(t) < 50:
            continue
        for x, y, yaw in ((t, -CW, 0), (t, CW, 0), (-CW, t, 90), (CW, t, 90)):
            put("city_wall", x, y, ground(x, y) - 0.5, yaw)
            if (t // 80) % 2 == 0:
                tx, ty = (x + 40, y) if yaw == 0 else (x, y + 40)
                put("wall_tower", tx, ty, ground(tx, ty) - 0.5)
    for yaw, (x, y) in ((0, (0, -CW)), (0, (0, CW)), (90, (CW, 0)), (90, (-CW, 0))):
        put("torana_gate", x, y, ground(x, y), yaw, 1.4)
    n = 0
    while n < 1100:  # sal and mango groves outside the walls, toward the ridge and the river
        x, y = rng.uniform(-3400, 3400), rng.uniform(-3400, 3400)
        if max(abs(x), abs(y)) < CW + 60 or 1850 < x < 2560:
            continue
        if math.sin(x * 0.004) * math.cos(y * 0.0045) < -0.15:
            continue
        put(rng.choice(trees), x, y, ground(x, y), rng.uniform(0, 360), rng.uniform(0.9, 1.5))
        n += 1
    return w


def setup_cameras(w):
    sky = w.sky(44, 155, zenith=(0.30, 0.47, 0.80), horizon=(0.95, 0.86, 0.80), glow=(1.0, 0.82, 0.58),
                glow_power=18, glow_strength=0.8, ground=(0.78, 0.76, 0.76), sun_strength=4.2, sun_rgb=(1.0, 0.92, 0.80))
    cams = {}
    c = w.camera((7.0, -541.0, FZ + 2.4), (-5.0, -470.0, FZ + 0.4), lens=20)
    c.name = "CAM_interior_wide"; cams["interior"] = (c, 0.9)
    c = w.camera((-1350.0, -1700.0, 330.0), (-40.0, -120.0, 0.0), lens=28)
    c.name = "CAM_exterior_wide"; cams["exterior"] = (c, 0.0)
    return cams, sky


def render(cam, path, exposure):
    sc = bpy.context.scene
    sc.camera = cam
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 1
    sc.cycles.samples = SAMPLES
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except TypeError:
        pass
    sc.cycles.max_bounces = 4
    sc.cycles.transmission_bounces = 4
    sc.cycles.glossy_bounces = 3
    sc.cycles.diffuse_bounces = 2
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 960, 540, 100
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    sc.view_settings.exposure = exposure
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 85
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def main():
    w = build()
    cams, sky = setup_cameras(w)
    t_build = time.time() - T0
    os.makedirs(os.path.dirname(BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=True)
    counts = {}
    for row in w.layout:
        counts[row["piece"]] = counts.get(row["piece"], 0) + 1
    tris = {n: sum(len(p.vertices) - 2 for p in me.polygons) for n, me in w.meshes.items()}
    idx = {
        "world": "L_MayaSabha", "slug": "maya_sabha", "name": "L_MayaSabha: the hall of illusions",
        "episodes": ["s3e09_the_hall_of_illusions", "s3e10_the_dice"],
        "scale": {"hall_side_m": round(SIDE, 1), "hall_perimeter_cubits": 10000, "cubit_m": CUBIT, "bay_m": round(P, 2),
                  "pillars": counts.get("pillar", 0), "floor_z": FZ, "roof_top_z": ROOF},
        "terrain_size_m": [7000, 7000],
        "locked_asset": "MYS3D_CrystalTank_LOCKED",
        "pieces": {n: {"instances": counts.get(n, 0), "tris": tris[n]} for n in w.meshes},
        "instance_count": len(w.layout),
        "unique_tris": sum(tris.values()),
        "instanced_tris": sum(tris[n] * counts.get(n, 0) for n in w.meshes),
        "cameras": {k: {"loc": [round(v, 1) for v in c.location], "lens": c.data.lens, "exposure": e} for k, (c, e) in cams.items()},
        "sky": sky, "seed": 1408, "build_seconds": round(t_build, 1), "render_seconds": {}, "blend": BLEND,
    }
    os.makedirs(os.path.join(OUT, "renders"), exist_ok=True)
    print(f"built {len(w.layout)} instances, {idx['instanced_tris']:,} instanced tris in {t_build:.1f}s", flush=True)
    if not NO_RENDER:
        for name, (c, e) in cams.items():
            t = time.time()
            render(c, os.path.join(OUT, "renders", f"MayaSabha_{name}.jpg"), e)
            idx["render_seconds"][name] = round(time.time() - t, 1)
            print(f"rendered {name} in {idx['render_seconds'][name]}s", flush=True)
    json.dump(idx, open(os.path.join(OUT, "world_index.json"), "w"), indent=1)


main()
