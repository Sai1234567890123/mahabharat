#!/usr/bin/env python3
"""Hill kingdoms: a Himalayan foothill realm (Trigarta and its neighbours) as a modular blockout.

A river valley with a gorge: terraced fields with dry-stone risers on the sunlit west slope, a village
of stacked stone-and-timber (kath-kuni style) houses with slate roofs along a contour lane, a wooden
temple with tiered pagoda-like slate roofs, a hill fort on a ridge spur, deodar forests on the upper
slopes, a rope bridge over the gorge, and a snow range as a hazy painted far layer.

Usage:
  python3 build_hill_kingdoms.py <out_dir> [--samples N] [--pct P] [--shots valley,lane,gorge] [--no-render]
  blender -b --factory-startup -P build_hill_kingdoms.py -- <out_dir> [--samples N] [--pct P]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import uwkit as U  # noqa: E402
from uwkit import S  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
import bmesh  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
LANE_X = -114.0
LANE_Y = (95.0, 335.0)
BRIDGE_Y = -34.0  # gorge rims are level here (both ends within 0.1 m)


def smooth01(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def river_x(y):
    return 25.0 * math.sin(y / 180.0)


def base_z(x, y):
    z = 150.0 * (1 - math.exp(-(x / 230.0) ** 2)) + 0.04 * max(y, -300)
    z += 48.0 * math.exp(-((x - 175) / 45.0) ** 2 - ((y - 190) / 70.0) ** 2)  # east ridge spur (fort)
    z += 5.0 * math.sin(x / 37.0 + y / 53.0) + 3.5 * math.cos(y / 41.0 - x / 29.0)
    return z


def lane_z(y):
    return 0.04 * y + 150.0 * (1 - math.exp(-(LANE_X / 230.0) ** 2)) + 0.5


def ground_z0(x, y):
    z = base_z(x, y)
    # terraces on the west slope (fields) and lower east slope
    if (x < -35 or (35 < x < 140 and y < 120)) and 5 < z < 95:
        step = 4.0
        f = (z % step) / step  # continuous profile: gentle field (75 % of the run) then a steep riser
        q = step * math.floor(z / step) + step * (f * 0.2 if f < 0.75 else 0.15 + 0.85 * (f - 0.75) / 0.25)
        w = smooth01((abs(x) - 35) / 15) * smooth01((95 - z) / 8)
        z = z * (1 - w) + q * w
    # village lane: a flat contour shelf
    if LANE_Y[0] - 20 < y < LANE_Y[1] + 25:
        d = abs(x - LANE_X)
        w = smooth01((13.0 - d) / 3.5) * smooth01((y - LANE_Y[0] + 20) / 15) * smooth01((LANE_Y[1] + 25 - y) / 10)
        z = z * (1 - w) + lane_z(y) * w
    # fort plateau
    d = math.hypot(x - 175, y - 190)
    if d < 50:
        w = smooth01((50 - d) / 14)
        z = z * (1 - w) + (base_z(175, 190) - 3.0) * w
    # gorge
    g = abs(x - river_x(y))
    gw = smooth01((19.0 - g) / 7.0)
    z -= 30.0 * gw
    return z


def valley_head(y):
    """Valley floor rises toward the head of the valley (meets the forested mid ridges)."""
    return 230.0 * smooth01((y - 600.0) / 900.0)


def terrain_z(x, y):
    return ground_z0(x, y) + valley_head(y) + 120.0 * smooth01((abs(x) - 650.0) / 250.0)


def ground_z(x, y):
    return terrain_z(x, y)


def _axis(spans):
    """Non-uniform grid axis: spans = [(a, b, step), ...] -> sorted coordinate list."""
    out = []
    for a, b, st in spans:
        n = max(1, int(round((b - a) / st)))
        out += [a + (b - a) * i / n for i in range(n)]
    out.append(spans[-1][1])
    return out


def kit_terrain(k):
    """Valley heightfield, Y runs up-valley. Fine grid (1.6 m) over the terraces, village, gorge and fort
    so the terrace steps and the lane shelf resolve; coarse grid on the outer slopes."""
    bm = k.bm
    xs = _axis([(-900, -300, 12.0), (-300, 220, 1.6), (220, 900, 10.0)])
    ys = _axis([(-650, -260, 12.0), (-260, 470, 1.8), (470, 1700, 10.0)])
    nx, ny = len(xs) - 1, len(ys) - 1
    grid = []
    for y in ys:
        grid.append([bm.verts.new((x, y, terrain_z(x, y))) for x in xs])
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i])).material_index = S["GRASS"]
    k.open_surface = True
    k.bm.normal_update()
    for f in k.bm.faces:
        n = f.normal
        c = f.calc_center_median()
        if n.z < 0.6:
            f.material_index = S["STONE"]
        elif c.z > 112 + 6.0 * math.sin(c.x / 23.0 + c.y / 31.0):
            f.material_index = S["MOSS"]
        elif c.z < -15:
            f.material_index = S["STONE"]
        elif abs(c.x - LANE_X) < 6 and LANE_Y[0] - 10 < c.y < LANE_Y[1] + 15:
            f.material_index = S["GROUND"]
        elif n.z > 0.97 and abs(c.x) > 40 and c.z < 95:
            # terrace fields: alternate barley-gold and green bands by height
            f.material_index = S["GRASS"] if int(c.z / 4.0) % 3 else S["LICHEN"]


def kit_river(k):
    """River ribbon at the bottom of the gorge."""
    bm = k.bm
    rows = []
    for i in range(161):
        y = -650 + i * 2350 / 160
        x = river_x(y)
        z = terrain_z(x, y) + 1.2
        rows.append((bm.verts.new((x - 9, y, z)), bm.verts.new((x + 9, y, z))))
    for a, b in zip(rows, rows[1:]):
        bm.faces.new((a[0], a[1], b[1], b[0])).material_index = S["WATER"]
    k.open_surface = True


def kit_far_range(k, seed=3):
    """Painted snow range (far layer): ridged massifs with jagged crests, snow above a wavering line and
    on gentle faces; far rock uses its own pre-hazed slot (MAT_Ash) so the layer reads like a painted backdrop."""
    from mathutils import noise
    rng = U.random.Random(seed)
    peaks = [(rng.uniform(-6000, 6000), rng.uniform(200, 1500), rng.uniform(1500, 2500), rng.uniform(700, 1300)) for _ in range(16)]
    peaks += [(-700, 700, 3100, 1100), (1500, 500, 2700, 900), (300, 1200, 2900, 1000)]
    nx, ny = 300, 70
    bm = k.bm
    grid = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            x = -7500 + 15000 * i / nx
            y = 1800 * j / ny
            z = 250 + 0.25 * y
            for px, py, ph, pr in peaks:
                d = math.hypot(x - px, (y - py) * 1.2)
                z = max(z, ph * math.exp(-(d / pr) ** 1.05) + 0.25 * y)
            p = Vector((x / 900.0, y / 900.0, 0.3))
            rid = 0.0
            amp = 1.0
            for o in range(4):
                rid += amp * (1.0 - abs(noise.noise(p * (2 ** o))))
                amp *= 0.5
            z += (z - 200) * 0.26 * (rid - 0.9)
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for j in range(ny):
        for i in range(nx):
            f = bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
            f.normal_update()
            c = f.calc_center_median()
            f.material_index = S["SNOW"]  # snow/rock split is done smoothly in the shader (snow_material)
    k.open_surface = True


def snow_material():
    """MAT_Snow (used only by the far range): smooth painted snow/rock split from local height, slope and
    noise, pre-tinted with aerial blue (no scene haze) so the range reads as a painted far layer."""
    bpy = U.bpy
    mat = bpy.data.materials["MAT_Snow"]
    nt = mat.node_tree
    nt.nodes.clear()
    N, L = nt.nodes, nt.links
    o = N.new("ShaderNodeOutputMaterial")
    tc = N.new("ShaderNodeTexCoord")
    geo = N.new("ShaderNodeNewGeometry")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.004; nz.inputs["Detail"].default_value = 8
    nz.inputs["Roughness"].default_value = 0.65
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    nm = N.new("ShaderNodeMath"); nm.operation = "MULTIPLY_ADD"; nm.inputs[1].default_value = 1000.0; nm.inputs[2].default_value = -500.0
    L.new(nz.outputs["Fac"], nm.inputs[0])
    hz = N.new("ShaderNodeMath"); hz.operation = "ADD"; L.new(sep.outputs["Z"], hz.inputs[0]); L.new(nm.outputs[0], hz.inputs[1])
    hmr = N.new("ShaderNodeMapRange"); hmr.inputs["From Min"].default_value = 1750; hmr.inputs["From Max"].default_value = 2000
    L.new(hz.outputs[0], hmr.inputs["Value"])
    nsep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Normal"], nsep.inputs[0])
    smr = N.new("ShaderNodeMapRange"); smr.inputs["From Min"].default_value = 0.5; smr.inputs["From Max"].default_value = 0.68
    L.new(nsep.outputs["Z"], smr.inputs["Value"])
    fac = N.new("ShaderNodeMath"); fac.operation = "MULTIPLY"
    L.new(hmr.outputs["Result"], fac.inputs[0]); L.new(smr.outputs["Result"], fac.inputs[1])
    col = N.new("ShaderNodeMix"); col.data_type = "RGBA"
    col.inputs[6].default_value = (0.10, 0.13, 0.19, 1); col.inputs[7].default_value = (0.70, 0.75, 0.84, 1)
    L.new(fac.outputs[0], col.inputs[0])
    em = N.new("ShaderNodeMix"); em.data_type = "RGBA"
    em.inputs[6].default_value = (0.14, 0.17, 0.23, 1); em.inputs[7].default_value = (0.12, 0.145, 0.185, 1)
    L.new(fac.outputs[0], em.inputs[0])
    p = N.new("ShaderNodeBsdfPrincipled")
    p.inputs["Roughness"].default_value = 0.6
    L.new(col.outputs[2], p.inputs["Base Color"])
    L.new(em.outputs[2], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = 1.0
    L.new(p.outputs[0], o.inputs["Surface"])


def kit_mid_ridges(k):
    """Forested mid-distance ridges between the valley and the snow range."""
    bm = k.bm
    nx, ny = 120, 24
    grid = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            x = -3500 + 7000 * i / nx
            y = 900 * j / ny
            z = 180 + 260 * math.exp(-((x - 300 * math.sin(y / 300)) / 900.0) ** 2) * 0.2 + 0.35 * y
            z += 120 * math.sin(x / 260.0 + 1.3) * math.cos(y / 210.0) + 60 * math.sin(x / 90.0 + y / 70.0)
            z += 260 * min(1, abs(x) / 1500.0)
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i])).material_index = S["DEODAR"]
    k.open_surface = True


# ------------------------------------------------------------------ architecture kit
def kathkuni_walls(k, w, d, z0, h, course=0.55):
    """Alternating dry-stone and timber courses (kath-kuni), timber slightly proud of the stone."""
    z = z0
    i = 0
    while z < z0 + h - 0.05:
        if i % 2 == 0:
            ch = min(course, z0 + h - z)
            k.box((0, 0, z + ch / 2), (w, d, ch), S["STONE"])
        else:
            ch = 0.16
            k.box((0, 0, z + ch / 2), (w + 0.12, d + 0.12, ch), S["WOOD"])
        z += ch
        i += 1


def window(k, x, y, z, face, w=0.7, h=0.9):
    """Small deep timber-framed window on a wall facing -Y (face=-1) or +Y (face=1)."""
    k.box((x, y, z), (w + 0.25, 0.14, h + 0.25), S["WOOD"])
    k.box((x, y + face * 0.04, z), (w, 0.12, h), S["ENAMEL"])


def kit_hill_house(k, w=7.0, d=6.0, storeys=2, balcony=True, roof="gable", seed=1):
    """Stacked stone-and-timber house: deep stone plinth, kath-kuni ground storey, timber upper storey
    with a cantilevered balcony, low-pitch slate roof with broad eaves."""
    rng = U.random.Random(seed)
    k.box((0, 0, -2.0), (w + 0.6, d + 0.6, 4.0), S["STONE"])  # plinth / foundation into the slope
    k.box((0, 0, 0.06), (w + 0.7, d + 0.7, 0.12), S["SLATE"])
    h1 = 2.6
    kathkuni_walls(k, w, d, 0.0, h1 * (storeys - 1) if storeys > 1 else h1)
    zt = h1 * (storeys - 1) if storeys > 1 else h1
    k.box((-w * 0.2, -d / 2 - 0.02, 0.95), (1.0, 0.1, 1.9), S["ENAMEL"])  # door
    k.box((-w * 0.2, -d / 2 - 0.05, 1.95), (1.4, 0.16, 0.16), S["WOOD"])
    window(k, w * 0.25, -d / 2 - 0.03, 1.5, -1)
    # timber upper storey, slightly larger
    uh = 2.4
    k.box((0, 0, zt + 0.12), (w + 0.5, d + 0.5, 0.24), S["WOOD"])  # floor beams
    for i in range(int(w / 0.8) + 1):  # joist ends
        k.box((-w / 2 + i * 0.8, -d / 2 - 0.35, zt + 0.12), (0.18, 0.3, 0.18), S["WOOD"])
    k.box((0, 0, zt + 0.24 + uh / 2), (w + 0.3, d + 0.3, uh), S["PLASTER"] if rng.random() < 0.4 else S["WOOD"])
    for x in (-(w + 0.3) / 2, (w + 0.3) / 2):  # corner posts
        for y in (-(d + 0.3) / 2, (d + 0.3) / 2):
            k.box((x, y, zt + 0.24 + uh / 2), (0.25, 0.25, uh), S["WOOD"])
    for x in (-w * 0.28, w * 0.05, w * 0.33):
        window(k, x, -(d + 0.3) / 2 - 0.02, zt + 1.4, -1, 0.8, 1.0)
    for x in (-w * 0.2, w * 0.2):
        window(k, x, (d + 0.3) / 2 + 0.02, zt + 1.4, 1, 0.7, 0.8)
    top = zt + 0.24 + uh
    if balcony:  # front verandah gallery on brackets
        bd = 1.2
        y0 = -(d + 0.3) / 2 - bd / 2
        k.box((0, y0, zt + 0.2), (w + 0.6, bd, 0.14), S["WOOD"])
        k.box((0, y0 - bd / 2 + 0.05, zt + 1.15), (w + 0.6, 0.08, 0.1), S["WOOD"])
        k.box((0, y0 - bd / 2 + 0.05, zt + 0.6), (w + 0.6, 0.06, 0.06), S["WOOD"])
        n = int(w / 0.35)
        for i in range(n + 1):
            k.box((-(w + 0.6) / 2 + i * (w + 0.6) / n, y0 - bd / 2 + 0.05, zt + 0.68), (0.05, 0.05, 0.9), S["WOOD"])
        for x in (-(w + 0.6) / 2, 0, (w + 0.6) / 2):
            k.box((x, y0 - bd / 2 + 0.05, zt + 0.24 + uh / 2), (0.16, 0.16, uh), S["WOOD"])
            k.limb((x, -(d + 0.3) / 2, zt - 0.8), (x, y0 - bd / 2 + 0.1, zt + 0.15), 0.07, 0.07, S["WOOD"], 6)
    # slate roof
    rh = (d + 2.6) / 2 * 0.45
    if roof == "gable":
        U.gable_roof(k, (0, 0, top), w + 0.3, d + 0.3 + (1.2 if balcony else 0), rh, over=0.8, thick=0.18, m=S["SLATE"])
        k.limb((-(w + 2) / 2, -0.6 if balcony else 0, top + rh + 0.06), ((w + 2) / 2, -0.6 if balcony else 0, top + rh + 0.06), 0.12, 0.12, S["SLATE"], 6)
        for x in (-(w + 0.3) / 2, (w + 0.3) / 2):  # gable infill (timber)
            dd = (d + 0.3) / 2
            a = Vector((x, -dd, top)); b = Vector((x, dd, top)); c = Vector((x, 0, top + rh * dd / (dd + 0.8) * 0.95))
            vs = [k.bm.verts.new(p) for p in (a, b, c)]
            vs2 = [k.bm.verts.new(p + Vector((-math.copysign(0.15, x), 0, 0))) for p in (a, b, c)]
            for f in ([vs[0], vs[1], vs[2]], [vs2[2], vs2[1], vs2[0]], [vs[0], vs2[0], vs2[1], vs[1]],
                      [vs[1], vs2[1], vs2[2], vs[2]], [vs[2], vs2[2], vs2[0], vs[0]]):
                k.bm.faces.new(f).material_index = S["WOOD"]
    else:
        hw = (w + 0.3) / 2 + 0.9
        hd = (d + 0.3 + (1.2 if balcony else 0)) / 2 + 0.9
        rect_hip(k, (0, -0.6 if balcony else 0, top), hw, hd, rh, S["SLATE"])
    # chimney smoke hole / ridge finial
    k.box((w * 0.25, 0, top + rh * 0.7), (0.5, 0.5, 1.0), S["STONE"])


def rect_hip(k, c, hw, hd, h, m, thick=0.2):
    """Hipped roof on a rectangle (half sizes hw, hd), ridge along the longer axis, with an eave slab."""
    x, y, z = c
    r = min(hw, hd)
    if hw >= hd:
        ridge = [Vector((x - (hw - r), y, z + h)), Vector((x + (hw - r), y, z + h))]
    else:
        ridge = [Vector((x, y - (hd - r), z + h)), Vector((x, y + (hd - r), z + h))]
    for dz, m_ in ((-thick, m), (0.0, m)):
        cs = [Vector((x - hw, y - hd, z + dz)), Vector((x + hw, y - hd, z + dz)), Vector((x + hw, y + hd, z + dz)), Vector((x - hw, y + hd, z + dz))]
        vs = [k.bm.verts.new(p) for p in cs]
        if dz < 0:
            k.bm.faces.new(list(reversed(vs))).material_index = m_
            base = vs
        else:
            top = vs
    for i in range(4):
        j = (i + 1) % 4
        k.bm.faces.new((base[i], base[j], top[j], top[i])).material_index = m
    r0 = k.bm.verts.new(ridge[0])
    r1 = k.bm.verts.new(ridge[1])
    if hw >= hd:
        faces = [(top[0], top[1], r1, r0), (top[1], top[2], r1), (top[2], top[3], r0, r1), (top[3], top[0], r0)]
    else:
        faces = [(top[0], top[1], r0), (top[1], top[2], r1, r0), (top[2], top[3], r1), (top[3], top[0], r0, r1)]
    for f in faces:
        k.bm.faces.new(f).material_index = m


def kit_temple(k):
    """Wooden hill temple: stepped stone plinth, kath-kuni cella with carved timber verandah, and three
    tiered square slate roofs with timber drums between them, crowned by a brass finial."""
    k.box((0, 0, -1.4), (14.0, 14.0, 2.8), S["STONE"])
    k.box((0, 0, 0.3), (12.4, 12.4, 0.6), S["STONE"])
    k.box((0, 0, 0.8), (11.0, 11.0, 0.4), S["SLATE"])
    k.stairs(0, -6.2, 0.0, 3.0, 4, 0.25, 0.4, S["STONE"])
    kathkuni_walls(k, 7.0, 7.0, 1.0, 5.0)
    k.box((0, -3.55, 2.4), (1.4, 0.2, 2.6), S["ENAMEL"])
    k.box((0, -3.65, 2.4), (2.2, 0.2, 3.2), S["WOOD"])
    k.box((0, -3.68, 2.4), (1.2, 0.2, 2.4), S["ENAMEL"])
    # verandah posts around the cella
    for i in range(6):
        t = -4.5 + i * 1.8
        for (x, y) in ((t, -4.6), (t, 4.6), (-4.6, t), (4.6, t)):
            k.box((x, y, 1.0 + 2.2), (0.3, 0.3, 4.4), S["WOOD"])
            k.box((x, y, 1.0 + 4.3), (0.55, 0.55, 0.25), S["WOOD"])
    k.box((0, 0, 5.6), (9.8, 9.8, 0.4), S["WOOD"])
    k.box((0, 0, 6.05), (7.4, 7.4, 0.5), S["WOOD"])
    # tiered roofs: (base z, half width at eave, half width at top, height, drum half width, drum h)
    tiers = [(6.0, 7.6, 3.4, 2.6, 3.0, 1.6), (10.2, 5.4, 2.3, 2.0, 2.0, 1.3), (13.5, 3.6, 0.35, 2.6, 0, 0)]
    for z, w0, w1, h, dw, dh in tiers:
        U.hip_tier(k, (0, 0, z), w0, w1, h, S["SLATE"])
        # timber valance (hanging carved fringe) under each eave
        for s in (-1, 1):
            k.box((0, s * w0 * 0.96, z - 0.35), (w0 * 2 * 0.98, 0.1, 0.5), S["WOOD"])
            k.box((s * w0 * 0.96, 0, z - 0.35), (0.1, w0 * 2 * 0.98, 0.5), S["WOOD"])
        if dw:
            k.box((0, 0, z + h + dh / 2 - 0.1), (dw * 2, dw * 2, dh), S["WOOD"])
            for s in (-1, 1):
                for t in (-0.5, 0.0, 0.5):
                    k.box((t * dw * 2, s * dw, z + h + dh / 2), (0.25, 0.12, dh * 0.8), S["ENAMEL"])
    k.lathe([(0.5, 0), (0.62, 0.3), (0.4, 0.7), (0.2, 1.1), (0.32, 1.3), (0.05, 2.4), (0.01, 2.6)], (0, 0, 16.0), S["GOLD"], 16)
    # temple flagpole (tall deodar mast) at the front corner
    k.limb((5.8, -5.8, 0.6), (5.8, -5.8, 14.0), 0.12, 0.08, S["WOOD"], 8)
    k.box((6.6, -5.8, 13.0), (1.4, 0.03, 0.9), S["CLOTHSAFFRON"])


def kit_fort(k):
    """Hill fort: dry-stone curtain wall with timber bands on a deep foundation, four corner towers with
    slate pyramid roofs, a gate tower, and a tall central keep."""
    W, D = 58.0, 44.0
    k.box((0, 0, -8.0), (W + 6, D + 6, 16.0), S["STONE"])  # platform / foundation into the spur
    hW, hD = W / 2, D / 2
    wall_h, t = 8.0, 2.2
    for (a, b) in (((-hW, -hD), (hW, -hD)), ((hW, -hD), (hW, hD)), ((hW, hD), (-hW, hD)), ((-hW, hD), (-hW, -hD))):
        k.wall((a[0], a[1], 0), (b[0], b[1], 0), wall_h, t, S["STONE"], 2.4)
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        rz = math.atan2(b[1] - a[1], b[0] - a[0])
        for zz in (2.2, 4.8):
            k.box((mx, my, zz), (L, t + 0.15, 0.2), S["WOOD"], rz)
    for x in (-hW, hW):
        for y in (-hD, hD):
            k.box((x, y, 6.5), (8, 8, 13), S["STONE"])
            for zz in (3, 6.2, 9.4):
                k.box((x, y, zz), (8.2, 8.2, 0.22), S["WOOD"])
            k.box((x, y, 13.4), (9.2, 9.2, 0.8), S["WOOD"])
            U.hip_tier(k, (x, y, 13.8), 5.4, 0.4, 4.2, S["SLATE"])
            window(k, x, y - 4.05, 10.5, -1, 0.6, 0.9)
    # gate tower on the south wall
    k.box((0, -hD, 6.0), (12, 9, 12), S["STONE"])
    k.box((0, -hD - 4.55, 2.6), (4.0, 0.3, 5.2), S["ENAMEL"])
    k.box((0, -hD - 4.65, 5.5), (5.4, 0.5, 0.5), S["WOOD"])
    k.box((0, -hD, 12.4), (13, 10, 0.8), S["WOOD"])
    rect_hip(k, (0, -hD, 12.8), 7.6, 6.2, 4.0, S["SLATE"])
    # central keep
    kathkuni_walls(k, 14, 12, 0, 18, 0.9)
    for z in (6, 11, 15.5):
        for x in (-3.5, 0, 3.5):
            window(k, x, -6.1, z, -1, 0.7, 1.1)
    k.box((0, 0, 18.3), (16, 14, 0.6), S["WOOD"])
    for i in range(9):
        k.box((-7.5 + i * 1.875, -7.0, 19.6), (0.2, 0.2, 2.2), S["WOOD"])
    k.box((0, 0, 19.6), (14.6, 12.6, 2.6), S["WOOD"])
    rect_hip(k, (0, 0, 20.9), 9.2, 8.2, 5.5, S["SLATE"])
    k.lathe([(0.35, 0), (0.25, 0.8), (0.05, 2.0), (0.01, 2.2)], (0, 0, 26.0), S["GOLD"], 12)
    # inner barracks along the north wall
    for x in (-16, 16):
        k.box((x, hD - 6, 2.5), (14, 7, 5), S["STONE"])
        U.gable_roof(k, (x, hD - 6, 5), 14, 7, 2.2, over=0.6, thick=0.2, m=S["SLATE"])


def kit_rope_bridge(k, span=40.0, sag=3.2, width=1.6):
    """Rope suspension footbridge: plank deck on a catenary, rope handrails, hangers, timber end frames on
    stone cairn anchors. Built along X, ends at z=0."""
    n = 40
    def deck_z(t):
        return -sag * 4 * t * (1 - t)
    for i in range(n):
        t = (i + 0.5) / n
        x = -span / 2 + span * t
        z = deck_z(t)
        k.box((x, 0, z), (span / n * 0.8, width, 0.07), S["WOOD"])
    rail_h = 1.15
    pts_l, pts_r, pts_dl, pts_dr = [], [], [], []
    for i in range(n + 1):
        t = i / n
        x = -span / 2 + span * t
        zr = deck_z(t) * 0.82 + rail_h
        pts_l.append(Vector((x, -width / 2 - 0.05, zr)))
        pts_r.append(Vector((x, width / 2 + 0.05, zr)))
        pts_dl.append(Vector((x, -width / 2, deck_z(t) - 0.06)))
        pts_dr.append(Vector((x, width / 2, deck_z(t) - 0.06)))
    for pts, r in ((pts_l, 0.035), (pts_r, 0.035), (pts_dl, 0.045), (pts_dr, 0.045)):
        for a, b in zip(pts, pts[1:]):
            k.limb(a, b, r, r, S["ROPE"], 5)
    for i in range(0, n + 1, 2):
        for pl, pd in ((pts_l, pts_dl), (pts_r, pts_dr)):
            k.limb(pd[i], pl[i], 0.015, 0.015, S["ROPE"], 4)
    for sx in (-1, 1):
        x = sx * (span / 2 + 0.4)
        for y in (-width / 2 - 0.2, width / 2 + 0.2):
            k.limb((x, y, -1.5), (x, y, 2.2), 0.14, 0.12, S["WOOD"], 8)
        k.box((x, 0, 2.15), (0.28, width + 0.9, 0.24), S["WOOD"])
        k.box((x + sx * 1.6, 0, -0.6), (2.6, width + 2.4, 2.0), S["STONE"])  # stone cairn anchor
        for y in (-width / 2 - 0.05, width / 2 + 0.05):  # back-stays into the cairn
            k.limb((x, y, rail_h + 0.3), (x + sx * 2.4, y * 1.4, 0.2), 0.04, 0.04, S["ROPE"], 5)


def kit_deodar(k, h=24.0, seed=1):
    """Deodar cedar: straight trunk, many overlapping drooping skirts (jittered, slightly tilted)
    tapering to a nodding leader; denser and softer than a stack of discs."""
    rng = U.random.Random(seed)
    k.limb((0, 0, -0.5), (0, 0, h), h * 0.022, h * 0.004, S["BARK"], 8)
    tiers = 15
    for i in range(tiers):
        t = i / (tiers - 1)
        z = h * (0.12 + 0.82 * t) + rng.uniform(-0.15, 0.15) * h / tiers
        r = h * (0.26 * (1 - t) ** 0.85 + 0.03) * rng.uniform(0.85, 1.12)
        th = h * 0.09
        ox, oy = rng.uniform(-0.25, 0.25) * r * 0.3, rng.uniform(-0.25, 0.25) * r * 0.3
        prof = [(r * 0.12, th * 0.6), (r * 0.55, th * 0.3), (r * 0.92, -th * 0.15), (r, -th * 0.45), (r * 0.8, -th * 0.5),
                (r * 0.35, -th * 0.15), (0.01, 0.0)]
        k.lathe(prof, (ox, oy, z), S["DEODAR"], 12, 0.22, 6)
    k.limb((0, 0, h * 0.94), (h * 0.03, 0, h * 1.05), h * 0.012, 0.01, S["DEODAR"], 5)


def kit_pine_far(k):
    """Cheap far-forest conifer for the dense slopes."""
    k.cyl((0, 0, 1.5), 0.25, 0.2, 3, S["BARK"], 5)
    k.cyl((0, 0, 9.0), 3.6, 0.2, 15, S["DEODAR"], 7)


def kit_lane_dressing(k):
    """Stepped stone paving slab set with a low dry-stone wall edge and a stone water spout trough."""
    rng = U.random.Random(4)
    for i in range(8):
        k.box((rng.uniform(-0.2, 0.2), -3.5 + i, 0.06), (4.6, 0.95, 0.12), S["STONE"])
    for i in range(5):  # loose edge stones on the downhill side
        k.box((2.55 + rng.uniform(-0.1, 0.1), -3.4 + i * 1.7, 0.18), (0.5, 1.2, 0.36), S["STONE"])


def kit_spout(k):
    k.box((0, 0, 1.0), (2.4, 0.8, 2.0), S["STONE"])
    k.box((0, -0.9, 0.3), (1.6, 1.0, 0.6), S["STONE"])
    k.box((0, -0.9, 0.58), (1.3, 0.75, 0.06), S["WATER"])
    k.limb((0, -0.4, 1.3), (0, -0.95, 1.2), 0.06, 0.05, S["BRONZE"], 8)


def kit_haystack(k):
    k.cyl((0, 0, 1.6), 0.06, 0.06, 3.6, S["WOOD"], 6)
    k.lathe([(1.0, 0), (1.15, 0.6), (0.95, 1.6), (0.4, 2.5), (0.05, 2.8)], (0, 0, 0), S["THATCH"], 14)


def kit_rock(k, seed=8, r=1.0):
    rng = U.random.Random(seed)
    k.blob((0, 0, r * 0.2), r, S["STONE"], 2, 0.3, 0.6, rng)


def kit_woodstack(k):
    for layer in range(4):
        for i in range(6 - layer):
            y = (i - (5 - layer) / 2) * 0.24
            k.limb((-0.9, y, 0.12 + layer * 0.21), (0.9, y, 0.12 + layer * 0.21), 0.11, 0.1, S["BARK"], 6)


def kit_bunting(k, span=9.0, sag=0.9, n=14):
    """Festival bunting strung across the lane: sagging rope with small cloth pennants in saffron,
    red, white and Krishna blue (plain colours, no marks)."""
    cols = [S["CLOTHSAFFRON"], S["CLOTHRED"], S["CLOTHWHITE"], S["BLUE"]]
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append(Vector((-span / 2 + span * t, 0, -sag * 4 * t * (1 - t))))
    for a, b in zip(pts, pts[1:]):
        k.limb(a, b, 0.012, 0.012, S["ROPE"], 4)
    for i in range(n):
        t = (i + 0.5) / n
        c = Vector((-span / 2 + span * t, 0, -sag * 4 * t * (1 - t)))
        hw = span / n * 0.38
        vs = [k.bm.verts.new(c + Vector((-hw, 0, 0.02))), k.bm.verts.new(c + Vector((0, 0, -0.42))),
              k.bm.verts.new(c + Vector((hw, 0, 0.02)))]
        k.bm.faces.new(vs).material_index = cols[i % 4]
    k.open_surface = True


# ------------------------------------------------------------------ layout
def footprint_min(x, y, w, d, yaw):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    zs = []
    for a in (-0.5, 0, 0.5):
        for b in (-0.5, 0, 0.5):
            px, py = a * w, b * d
            zs.append(ground_z(x + px * c - py * s, y + px * s + py * c))
    return min(zs), max(zs)


def build(W):
    W.piece("Hill_Terrain", kit_terrain)
    W.piece("Hill_River", kit_river)
    W.piece("Hill_FarRange", kit_far_range)
    W.piece("Hill_MidRidges", kit_mid_ridges)
    W.piece("Hill_House_A", kit_hill_house, 7.0, 6.0, 2, True, "gable", 1)
    W.piece("Hill_House_B", kit_hill_house, 9.0, 7.0, 3, True, "hip", 2)
    W.piece("Hill_House_C", kit_hill_house, 5.5, 5.0, 2, False, "gable", 3)
    W.piece("Hill_House_D", kit_hill_house, 8.0, 6.5, 3, False, "hip", 4)
    W.piece("Hill_Temple", kit_temple)
    W.piece("Hill_Fort", kit_fort)
    W.piece("Hill_RopeBridge", kit_rope_bridge)
    W.piece("Hill_Deodar_A", kit_deodar, 24.0, 1)
    W.piece("Hill_Deodar_B", kit_deodar, 32.0, 2)
    W.piece("Hill_Deodar_C", kit_deodar, 17.0, 3)
    W.piece("Hill_PineFar", kit_pine_far)
    W.piece("Hill_LanePaving", kit_lane_dressing)
    W.piece("Hill_Spout", kit_spout)
    W.piece("Hill_Haystack", kit_haystack)
    W.piece("Hill_Rock", kit_rock)
    W.piece("Hill_Woodstack", kit_woodstack)
    W.piece("Hill_Bunting", kit_bunting)
    rng = W.rng
    g = ground_z

    W.put("Hill_Terrain")
    W.put("Hill_River")
    W.put("Hill_FarRange", 0, 4600, -260, sz=0.68)
    W.put("Hill_MidRidges", 0, 1500, -10, sz=0.6)

    # village: two rows of houses along the contour lane (uphill row on the west, downhill row on the east)
    houses = ["Hill_House_A", "Hill_House_B", "Hill_House_C", "Hill_House_D"]
    dims = {"Hill_House_A": (7.0, 7.4), "Hill_House_B": (9.0, 8.4), "Hill_House_C": (5.5, 5.0), "Hill_House_D": (8.0, 6.5)}
    y = LANE_Y[0]
    bunting_y = []
    while y < LANE_Y[1] - 30:
        for side in (-1, 1):
            n = rng.choice(houses)
            w, d = dims[n]
            x = LANE_X + side * (3.4 + d / 2 + rng.uniform(0.0, 0.8))
            yaw = 90 if side < 0 else -90  # fronts (local -Y) face the lane
            z = lane_z(y) + (1.1 if side < 0 else -0.5)  # uphill row on a raised stone plinth
            W.put(n, x, y, z, yaw + rng.uniform(-3, 3))
        bunting_y.append(y + 5.5)
        y += max(w, 6.0) + rng.uniform(4.0, 6.5)
    for by_ in bunting_y[::2]:
        W.put("Hill_Bunting", LANE_X, by_, lane_z(by_) + 5.6, rng.uniform(-6, 6))
    # more houses stepping up and down the terraces around the lane
    for _ in range(130):
        x = rng.uniform(-220, -40)
        y2 = rng.uniform(40, 420)
        if abs(x - LANE_X) < 25 and LANE_Y[0] - 25 < y2 < LANE_Y[1] + 40:
            continue
        z0 = base_z(x, y2)
        if not (8 < z0 < 92):
            continue
        n = rng.choice(houses)
        w, d = dims[n]
        yaw = 90 + rng.uniform(-10, 10)
        zmin, zmax = footprint_min(x, y2, w, d, yaw)
        W.put(n, x, y2, zmin + 0.1, yaw)
    # temple at the head of the lane on its own terrace
    ty = LANE_Y[1] + 8
    W.put("Hill_Temple", LANE_X, ty, lane_z(ty) + 1.2, 180)
    # lane paving, spout, stacks
    for yy in range(int(LANE_Y[0]) + 4, int(LANE_Y[1]) - 4, 8):
        W.put("Hill_LanePaving", LANE_X, yy, lane_z(yy) - 0.05, rng.uniform(-1, 1))
    W.put("Hill_Spout", LANE_X - 6.0, 178, lane_z(178), 90)
    for yy in (130, 205, 262):
        W.put("Hill_Woodstack", LANE_X + 4.2, yy, lane_z(yy) + 0.05, 90)
    for _ in range(26):
        x = rng.uniform(-190, -45)
        y2 = rng.uniform(-150, 420)
        z0 = g(x, y2)
        if 6 < z0 < 90 and not (abs(x - LANE_X) < 18 and 80 < y2 < 350):
            W.put("Hill_Haystack", x, y2, z0 - 0.1, rng.uniform(0, 360), rng.uniform(0.8, 1.2))
    # fort on the east spur
    fz, _ = footprint_min(175, 190, 64, 50, 15)
    W.put("Hill_Fort", 175, 190, base_z(175, 190) - 3.0, 195)
    # rope bridge across the gorge
    by = BRIDGE_Y
    bx = river_x(by)
    W.put("Hill_RopeBridge", bx, by, ground_z(bx - 20.4, by) + 0.2, 0)
    # deodar forests on upper slopes; far conifer carpet higher still
    placed = 0
    tries = 0
    while placed < 2600 and tries < 30000:
        tries += 1
        x, y2 = rng.uniform(-760, 760), rng.uniform(-300, 1250)
        z0 = g(x, y2)
        if z0 < 70 and rng.random() < 0.85:
            continue
        if abs(x - river_x(y2)) < 26:
            continue
        if math.hypot(x - 175, y2 - 190) < 48 or (abs(x - LANE_X) < 30 and 70 < y2 < 360):
            continue
        if math.hypot(x - 20, y2 + 380) < 60 or math.hypot(x - river_x(BRIDGE_Y), y2 - BRIDGE_Y) < 34:
            continue
        name = rng.choice(["Hill_Deodar_A", "Hill_Deodar_B", "Hill_Deodar_C"]) if z0 < 125 else "Hill_PineFar"
        W.put(name, x, y2, z0 - 0.4, rng.uniform(0, 360), rng.uniform(0.8, 1.25))
        placed += 1
    # deodars along the gorge rims and around the temple
    for _ in range(90):
        y2 = rng.uniform(-400, 700)
        side = rng.choice((-1, 1))
        x = river_x(y2) + side * rng.uniform(22, 40)
        if abs(y2 - BRIDGE_Y) < 26:
            continue
        W.put(rng.choice(["Hill_Deodar_A", "Hill_Deodar_C"]), x, y2, g(x, y2) - 0.4, rng.uniform(0, 360), rng.uniform(0.8, 1.2))
    for dx, dy in ((-11, 6), (11, 10), (-14, 20), (12, 24), (0, 30)):
        x, y2 = LANE_X + dx, ty + dy
        W.put("Hill_Deodar_B", x, y2, g(x, y2) - 0.4, rng.uniform(0, 360), 1.1)
    for _ in range(60):
        x, y2 = rng.uniform(-300, 300), rng.uniform(-300, 500)
        if abs(x - LANE_X) < 14 and 80 < y2 < 360:
            continue
        W.put("Hill_Rock", x, y2, g(x, y2) - 0.3, rng.uniform(0, 360), rng.uniform(0.6, 2.5))
    for _ in range(150):  # crags on the gorge walls
        y2 = rng.uniform(-260, 420)
        x = river_x(y2) + rng.choice((-1, 1)) * rng.uniform(9.0, 19.0)
        W.put("Hill_Rock", x, y2, g(x, y2) - 0.8, rng.uniform(0, 360), rng.uniform(2.0, 5.0), rx=rng.uniform(-25, 25), ry=rng.uniform(-25, 25))



def clear_lights():
    for o in list(U.bpy.data.objects):
        if o.type == "LIGHT":
            U.bpy.data.objects.remove(o)


def light_morning(W, haze_dist=900.0, haze_max=0.8, sun_el=14.0, sun_az=70.0, sun_rgb=(1.0, 0.80, 0.58), sky_light=0.3):
    clear_lights()
    W.lights = []
    U.build_materials({
        "MAT_Grass": ("pbr", (0.08, 0.19, 0.03), 0.9, 0.0, 0.35, 0.3, {"var_scale": 0.08}),
        "MAT_Moss": ("pbr", (0.10, 0.15, 0.05), 0.9, 0.0, 0.3, 0.3, {"var_scale": 0.05}),
        "MAT_Wood": ("pbr", (0.15, 0.075, 0.032), 0.75, 0.0, 0.2, 0.2, None),
        "MAT_Lichen": ("pbr", (0.42, 0.33, 0.11), 0.9, 0.0, 0.25, 0.3, None),
        "MAT_Stone": ("pbr", (0.27, 0.27, 0.26), 0.9, 0.0, 0.35, 0.6, {"bump_scale": 6.0}),
        "MAT_Slate": ("pbr", (0.11, 0.115, 0.13), 0.55, 0.0, 0.25, 0.3, None),
        "MAT_Plaster": ("pbr", (0.62, 0.55, 0.43), 0.9, 0.0, 0.12, 0.15, None),
        "MAT_Ground": ("pbr", (0.30, 0.24, 0.16), 0.95, 0.0, 0.25, 0.3, None),
        "MAT_Snow": ("pbr", (0.70, 0.75, 0.84), 0.5, 0.0, 0.05, 0.2, {"no_haze": True, "emit": 0.22, "emit_rgb": (0.55, 0.66, 0.84)}),
        "MAT_Ash": ("pbr", (0.10, 0.13, 0.19), 0.8, 0.0, 0.1, 0.2, {"no_haze": True, "emit": 0.28, "emit_rgb": (0.50, 0.60, 0.78)}),
        "MAT_Water": ("pbr", (0.05, 0.20, 0.22), 0.05, 0.0, 0.0, 0.0, {"ripple": 0.3}),
    }, haze=((0.55, 0.66, 0.84), haze_dist, haze_max, 0.75))
    W.sky(sun_el, sun_az, zenith=(0.10, 0.24, 0.58), horizon=(0.70, 0.76, 0.84), glow=(1.0, 0.78, 0.50),
          glow_power=10.0, glow_strength=0.8, ground=(0.25, 0.27, 0.3), sun_strength=5.0, sun_rgb=sun_rgb, curve=0.5)
    snow_material()
    U.split_world_light(sky_light)
    W.light("AREA", (0, 0, 900), 0.9e6, U.hexrgb("#3E5A86"), 1500, name="L_SkyFill")
    W.look = "Medium High Contrast"


def shot_valley(W):
    light_morning(W, 2000.0, 0.75, 16.0, 100.0)
    W.exposure = 0.0
    W.clear_cameras()
    W.camera((50.0, -260.0, 150.0), (-50.0, 320.0, 118.0), lens=26)


def shot_lane(W):
    light_morning(W, 500.0, 0.85, 26.0, 125.0, sky_light=0.45)
    W.exposure = 0.0
    W.clear_cameras()
    y0 = 238.0
    W.camera((LANE_X + 0.8, y0, lane_z(y0) + 1.65), (LANE_X - 0.3, LANE_Y[1] + 10, lane_z(LANE_Y[1]) + 6.0), lens=26)


def shot_gorge(W):
    """Bonus: the rope bridge over the gorge with the fort on its spur behind."""
    light_morning(W, 900.0, 0.8, 22.0, 120.0, sky_light=0.4)
    W.exposure = 0.0
    W.clear_cameras()
    by = BRIDGE_Y
    bx = river_x(by)
    dz = ground_z(bx - 20.4, by) + 0.2
    W.camera((bx - 25.0, by - 2.2, dz + 1.9), (bx + 40.0, by + 30.0, dz + 12.0), lens=22)


SHOTS = {"valley": ("Hill_valley_wide.jpg", shot_valley), "lane": ("Hill_village_lane.jpg", shot_lane),
         "gorge": ("Hill_gorge_bridge.jpg", shot_gorge)}


def main():
    cli = U.parse_cli(HERE)
    out = cli["out"]
    W = U.UWorld("HillKingdoms", seed=21)
    U.build_materials()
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
    idx = W.write_index(out, renders, {"build_s": build_s, "notes": "Himalayan foothill realm (Trigarta) blockout"})
    print("pieces", idx["piece_count"], "placements", idx["placement_count"], "placed tris", idx["placed_tris"])


if __name__ == "__main__":
    main()
