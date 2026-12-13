"""SAV: Savitri's forest and Yama's road (S4E14) -- procedural megaworld.

Usage: mw_bpy.sh build_savitri_forest.py -- <out_dir> [--no-render] [--samples N]

Layout (metres, Z up, Y north): Dyumatsena's hermitage at the origin (great Sala tree with a kusa seat, leaf huts,
stepped earthen fire altar); the woodcutting clearing 90 m south; Yama's road of soul light running straight south
from y=-118 to y=-2650 through kilometres of sal forest that opens out toward a violet-and-ember twilight; a Palasa
grove in red bloom at the fork where the way home diverges west; a withered tree burning far off on the night path.
"""
import json
import math
import os
import random
import sys
import time

import bpy  # noqa: I001 (bpy must load before bmesh)
import bmesh
from mathutils import Matrix, Vector

sys.path.insert(0, "/home/claude/mahabharat/world/cities")
import worldlib as wl  # noqa: E402

T0 = time.time()
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OUT = argv[0] if argv else os.path.dirname(os.path.abspath(__file__))
NO_RENDER = "--no-render" in argv
SAMPLES = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 16
SLUG = "savitri_forest"
BLEND = f"/mnt/project-files/megaworlds/{SLUG}/{SLUG}.blend"

# ---------------------------------------------------------------- extra material slots
EXTRA = ["MAT_Fire", "MAT_SoulLight", "MAT_Palasa", "MAT_Thatch", "MAT_Kusa", "MAT_Litter", "MAT_Autumn", "MAT_Clay"]
wl.SLOTS.extend(EXTRA)
(FIRE, SOUL, PALASA, THATCH, KUSA, LITTER, AUTUMN, CLAY) = range(15, 15 + len(EXTRA))
F, BARK, GROUND, GRASS, WOOD, BRONZE = wl.FOLIAGE, wl.BARK, wl.GROUND, wl.GRASS, wl.WOOD, wl.BRONZE
wl.LOOK.update({
    "MAT_Fire": ((1.0, 0.5, 0.1), 0.5, 0.0, 0.0, 0.0),
    "MAT_SoulLight": ((0.95, 0.92, 0.78), 0.5, 0.0, 0.0, 0.0),
    "MAT_Palasa": ((0.90, 0.20, 0.02), 0.6, 0.0, 0.25, 0.2),
    "MAT_Thatch": ((0.50, 0.38, 0.20), 0.95, 0.0, 0.25, 0.5),
    "MAT_Kusa": ((0.62, 0.55, 0.30), 0.9, 0.0, 0.2, 0.3),
    "MAT_Litter": ((0.36, 0.22, 0.10), 0.95, 0.0, 0.35, 0.4),
    "MAT_Autumn": ((0.54, 0.33, 0.12), 0.7, 0.0, 0.35, 0.4),
    "MAT_Clay": ((0.55, 0.25, 0.12), 0.8, 0.0, 0.15, 0.1),
})
wl.LOOK["MAT_Foliage"] = ((0.10, 0.20, 0.05), 0.65, 0.0, 0.35, 0.4)
wl.LOOK["MAT_Ground"] = ((0.45, 0.33, 0.20), 0.95, 0.0, 0.25, 0.3)

# ---------------------------------------------------------------- terrain
TER_SIZE, TER_RES, TER_OY = 4000.0, 320, -700.0
ROAD_Y0, ROAD_Y1 = -118.0, -2650.0
HERM = (0.0, 0.0)
CUT = (0.0, -90.0)
PALASA_C = (-70.0, -230.0)
BURN = (95.0, -470.0)


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def H(x, y):
    b = (3.0 * math.sin(x * 0.013 + 1) * math.cos(y * 0.011) + 1.5 * math.sin(x * 0.041 + y * 0.029)
         + 0.6 * math.sin(x * 0.13) * math.sin(y * 0.11))
    b *= smooth(math.hypot(x - HERM[0], y - HERM[1]) / 70) * smooth(math.hypot(x - CUT[0], y - CUT[1]) / 55)
    if y < -100:
        b *= 1 - 0.7 * math.exp(-(x / 18) ** 2)
    ex = max(0.0, abs(x) - 1050) / 900
    en = max(0.0, y - 650) / 600
    es = max(0.0, -y - 2050) / 600
    gap = 1 - 0.85 * math.exp(-(x / 260) ** 2)
    rid = 1 + 0.35 * math.sin(x * 0.006 + y * 0.004)
    return b + rid * (140 * ex ** 1.5 + 70 * en ** 1.5 + 110 * es ** 1.5 * gap)


def road_half(y):
    return 2.2


def corridor(y):
    """Half-width kept free of trees along the road: the forest opens toward the south."""
    if y > ROAD_Y0 + 20:
        return 0.0
    return 9.0 + max(0.0, -y - 160) * 0.035


def blocked(x, y, pad=0.0):
    if math.hypot(x - HERM[0], y - HERM[1]) < 52 + pad:
        return True
    if math.hypot(x - CUT[0], y - CUT[1]) < 34 + pad:
        return True
    if -110 < y < 0 and abs(x) < 6 + pad:  # earth path between hermitage and clearing
        return True
    if y < ROAD_Y0 + 20 and abs(x) < corridor(y) + pad:
        return True
    # west fork path to the palasa grove
    if -250 < y < -190 and -80 < x < 0 and abs(y - (-205 - 0.35 * x)) < 5 + pad:
        return True
    return False


# ---------------------------------------------------------------- kit helpers
def rbox(k, c, s, rx=0.0, rz=0.0, m=0):
    mat = Matrix.Translation(c) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(rx, 4, "X") @ Matrix.Diagonal((*s, 1))
    res = bmesh.ops.create_cube(k.bm, size=1, matrix=mat)
    k._paint(res["verts"], m)


def flame(k, base, h, r, lean=(0.0, 0.0), seg=8, rings=7):
    bx, by, bz = base
    prev = None
    for j in range(rings + 1):
        t = j / rings
        rad = r * (math.sin(math.pi * (0.18 + 0.82 * t)) ** 0.8) * (1 - t) ** 0.35 + 0.004
        cx, cy = bx + lean[0] * t * t, by + lean[1] * t * t
        ring = [k.bm.verts.new((cx + rad * math.cos(2 * math.pi * i / seg), cy + rad * math.sin(2 * math.pi * i / seg), bz + h * t))
                for i in range(seg)]
        if prev:
            for i in range(seg):
                k.bm.faces.new((prev[i], prev[(i + 1) % seg], ring[(i + 1) % seg], ring[i])).material_index = FIRE
        else:
            k.bm.faces.new(list(reversed(ring))).material_index = FIRE
        prev = ring
    k.bm.faces.new(prev).material_index = FIRE


def ribbon(k, pts, half, m, lift=0.06, fn=H):
    """Terrain-hugging strip along a polyline (world XY)."""
    prev = None
    for i, (x, y) in enumerate(pts):
        a = pts[max(0, i - 1)]
        b = pts[min(len(pts) - 1, i + 1)]
        d = Vector((b[0] - a[0], b[1] - a[1], 0)).normalized()
        n = Vector((-d.y, d.x, 0))
        row = []
        for s in (-1.0, -0.5, 0.0, 0.5, 1.0):
            px, py = x + n.x * half * s, y + n.y * half * s
            row.append(k.bm.verts.new((px, py, fn(px, py) + lift)))
        if prev:
            for j in range(4):
                k.bm.faces.new((prev[j], prev[j + 1], row[j + 1], row[j])).material_index = m
        prev = row
    k.open_surface = True


# ---------------------------------------------------------------- kit pieces
def kit_sal(k, h, rng, autumn=0.2, nblob=12, sub=1, great=False):
    """Sal (Shorea robusta): tall straight bole, short upswept limbs, rounded high crown."""
    tr = h * (0.03 if great else 0.019)
    lean = Vector((rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6), 0))
    top = Vector((0, 0, h * 0.62)) + lean
    k.limb((0, 0, -0.6), top, tr, tr * 0.62, BARK, 10 if great else 7)
    if great:  # buttress flare
        for i in range(6):
            a = 2 * math.pi * i / 6
            k.limb((math.cos(a) * tr * 2.2, math.sin(a) * tr * 2.2, -0.2), (0, 0, h * 0.08), tr * 0.35, tr * 0.2, BARK, 6)
    tips = []
    for i in range(5 if great else 4):
        a = 2 * math.pi * i / (5 if great else 4) + rng.uniform(-0.4, 0.4)
        base = Vector((0, 0, h * rng.uniform(0.5, 0.62))) + lean * 0.8
        L = h * rng.uniform(0.17, 0.24)
        tip = base + Vector((math.cos(a) * L, math.sin(a) * L, h * rng.uniform(0.14, 0.24)))
        k.limb(base, tip, tr * 0.45, tr * 0.18, BARK, 6)
        tips.append(tip)
    tips.append(top + Vector((0, 0, h * 0.25)))
    for i in range(nblob):
        t = tips[i % len(tips)]
        c = t + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.4, 0.5))) * h * 0.09
        k.blob(c, h * rng.uniform(0.08, 0.12), AUTUMN if rng.random() < autumn else F, sub, 0.3, 0.75, rng)


def kit_palasa(k, h, rng):
    """Palasa / flame-of-the-forest (Butea monosperma), leafless and in full orange-red bloom."""
    p = Vector((0, 0, -0.4))
    r = h * 0.035
    for i in range(3):  # crooked trunk
        q = p + Vector((rng.uniform(-0.9, 0.9), rng.uniform(-0.9, 0.9), h * 0.17))
        k.limb(p, q, r, r * 0.85, BARK, 7)
        p, r = q, r * 0.85
    for i in range(7):
        a = 2 * math.pi * i / 7 + rng.uniform(-0.3, 0.3)
        b0 = p
        for seg in range(3):
            L = h * rng.uniform(0.11, 0.16)
            b1 = b0 + Vector((math.cos(a) * L, math.sin(a) * L, L * rng.uniform(0.35, 0.9)))
            a += rng.uniform(-0.6, 0.6)
            k.limb(b0, b1, r * (0.55 - seg * 0.15), r * (0.4 - seg * 0.1), BARK, 5)
            for _ in range(3 if seg else 1):
                c = b1 + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.3, 0.8))) * 0.8
                k.blob(c, rng.uniform(0.35, 0.6), PALASA, 1, 0.35, 0.8, rng)
            b0 = b1


def kit_dead_burning(k, rng):
    """The withered tree standing aflame (night path)."""
    k.limb((0, 0, -0.5), (0.6, 0.2, 13), 0.55, 0.3, BARK, 8)
    tips = []
    for i in range(6):
        a = 2 * math.pi * i / 6 + rng.uniform(-0.3, 0.3)
        b0 = Vector((0.4, 0.1, rng.uniform(6, 12)))
        b1 = b0 + Vector((math.cos(a) * 4, math.sin(a) * 4, rng.uniform(2, 5)))
        k.limb(b0, b1, 0.22, 0.06, BARK, 6)
        tips.append(b1)
    for i, t in enumerate(tips + [Vector((0.6, 0.2, 13))]):
        for j in range(3):
            base = t + Vector((rng.uniform(-0.8, 0.8), rng.uniform(-0.8, 0.8), -rng.uniform(0, 1.5)))
            flame(k, tuple(base), rng.uniform(1.4, 3.0), rng.uniform(0.35, 0.6), (rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5)))
    for j in range(8):
        a = rng.uniform(0, 6.28)
        flame(k, (0.5 * math.cos(a), 0.5 * math.sin(a), rng.uniform(1, 8)), rng.uniform(1.5, 3.2), 0.5, (0.3, 0.1))
    k.cyl((0, 0, 0.05), 3.0, 2.8, 0.1, LITTER, 16)


def kit_shrub(k, rng, autumn=0.4):
    for i in range(5):
        c = (rng.uniform(-1.2, 1.2), rng.uniform(-1.2, 1.2), rng.uniform(0.4, 1.1))
        k.blob(c, rng.uniform(0.6, 1.1), AUTUMN if rng.random() < autumn else GRASS, 1, 0.35, 0.7, rng)


def kit_tuft(k, rng, m=KUSA):
    for i in range(9):
        a = rng.uniform(0, 6.28)
        r = rng.uniform(0, 0.25)
        x, y = r * math.cos(a), r * math.sin(a)
        k.limb((x, y, -0.05), (x + rng.uniform(-0.25, 0.25), y + rng.uniform(-0.25, 0.25), rng.uniform(0.5, 1.0)), 0.035, 0.004, m, 4)


def kit_leaf(k):
    vs = [k.bm.verts.new(p) for p in ((0, -0.06, 0), (0.035, 0, 0.01), (0, 0.07, 0), (-0.035, 0, 0.01))]
    k.bm.faces.new(vs).material_index = AUTUMN
    k.open_surface = True


def kit_mote(k):
    k.blob((0, 0, 0), 0.14, SOUL, 1, 0.1, 1.0, random.Random(1))


def kit_leaf_hut(k, w=4.6, d=3.6, wall=1.8, roof=2.0):
    """Parnashala: earth plinth, leaf-and-thatch walls on poles, steep thatched gable, dark doorway (front -Y)."""
    k.box((0, 0, 0.15), (w + 0.6, d + 0.6, 0.3), GROUND)
    k.box((0, 0, 0.3 + wall / 2), (w, d, wall), THATCH)
    k.box((0, -d / 2 - 0.01, 0.3 + 0.75), (0.9, 0.06, 1.5), wl.BLUE)
    for x in (-w / 2, 0, w / 2):
        for y in (-d / 2, d / 2):
            k.cyl((x, y, 0.3 + wall / 2), 0.08, 0.07, wall + 0.1, WOOD, 6)
    half = d / 2 + 0.5
    ang = math.atan2(roof, half)
    L = math.hypot(half, roof)
    for s in (-1, 1):
        rbox(k, (0, s * half / 2, 0.3 + wall + roof / 2), (w + 1.0, L, 0.25), rx=s * ang, m=THATCH)
    k.limb((-w / 2 - 0.6, 0, 0.3 + wall + roof), (w / 2 + 0.6, 0, 0.3 + wall + roof), 0.16, 0.16, KUSA, 6)
    for x in (-w / 2, w / 2):  # gable ends
        vs = [k.bm.verts.new(p) for p in ((x, -d / 2, 0.3 + wall), (x, d / 2, 0.3 + wall), (x, 0, 0.3 + wall + roof))]
        k.bm.faces.new(vs if x > 0 else list(reversed(vs))).material_index = THATCH


def kit_vedi(k):
    """Stepped earthen fire altar with a burning kunda and clay pots."""
    z = 0
    for w in (2.6, 2.1, 1.6):
        k.box((0, 0, z + 0.125), (w, w, 0.25), GROUND)
        k.box((0, 0, z + 0.24), (w + 0.04, w + 0.04, 0.03), CLAY)
        z += 0.25
    k.box((0, 0, z - 0.05), (0.8, 0.8, 0.1), wl.BLUE)
    for i in range(5):
        a = 2 * math.pi * i / 5
        flame(k, (0.15 * math.cos(a), 0.15 * math.sin(a), z), 0.5 + 0.15 * (i % 2), 0.14, (0.05 * math.cos(a), 0.05 * math.sin(a)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.lathe([(0.14, 0), (0.2, 0.1), (0.21, 0.2), (0.12, 0.32), (0.13, 0.36), (0.01, 0.36)], (sx * 1.15, sy * 1.15, 0.25), CLAY, 12)


def kit_kusa_seat(k, rng):
    k.cyl((0, 0, 0.06), 0.9, 0.85, 0.12, KUSA, 16)
    for i in range(40):
        a = 2 * math.pi * i / 40
        k.limb((0.85 * math.cos(a), 0.85 * math.sin(a), 0.05), (1.1 * math.cos(a), 1.1 * math.sin(a), rng.uniform(0.15, 0.3)), 0.03, 0.005, KUSA, 4)


def kit_felled(k, rng):
    """Felled branches: a main bough with forks and wilting leaf clumps, lying on the ground."""
    a = Vector((-4, 0, 0.35))
    b = Vector((4, 0.5, 0.25))
    k.limb(a, b, 0.32, 0.18, BARK, 8)
    k.cyl(tuple(a), 0.33, 0.33, 0.04, AUTUMN, 10, rot=Matrix.Rotation(math.pi / 2, 4, "Y"))  # pale cut face
    for i in range(5):
        p = a + (b - a) * rng.uniform(0.3, 0.95)
        q = p + Vector((rng.uniform(0.5, 2.5), rng.choice((-1, 1)) * rng.uniform(1, 2.5), rng.uniform(0.1, 0.9)))
        k.limb(p, q, 0.12, 0.04, BARK, 5)
        for _ in range(2):
            k.blob(q + Vector((rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), 0.1)), rng.uniform(0.45, 0.75), AUTUMN, 1, 0.35, 0.6, rng)


def kit_log_axe(k, rng):
    """Cut log with the axe bitten into it, a firewood bundle and a dropped water pot."""
    k.limb((-2.2, 0, 0.4), (2.2, 0, 0.4), 0.42, 0.38, BARK, 12)
    for x in (-2.2, 2.2):
        k.cyl((x, 0, 0.4), 0.41, 0.41, 0.03, AUTUMN, 12, rot=Matrix.Rotation(math.pi / 2, 4, "Y"))
    k.box((0.4, 0.0, 0.82), (0.05, 0.28, 0.22), BRONZE)  # axe head in the log
    k.limb((0.4, 0.0, 0.85), (0.55, -0.15, 1.6), 0.035, 0.03, WOOD, 6)
    for i in range(9):  # firewood bundle
        yy, zz = 1.2 + (i % 3) * 0.14, 0.1 + (i // 3) * 0.13
        k.limb((-1.0, yy, zz), (0.8, yy + rng.uniform(-0.05, 0.05), zz), 0.06, 0.05, BARK, 5)
    for x in (-0.5, 0.4):
        k.cyl((x, 1.34, 0.23), 0.27, 0.27, 0.06, KUSA, 10, rot=Matrix.Rotation(math.pi / 2, 4, "Y"))
    m = Matrix.Translation((-1.6, -1.1, 0.25)) @ Matrix.Rotation(1.3, 4, "X")
    k2 = wl.Kit()
    k2.lathe([(0.12, 0), (0.24, 0.12), (0.26, 0.25), (0.14, 0.4), (0.16, 0.46), (0.01, 0.46)], (0, 0, 0), CLAY, 12)
    bmesh.ops.transform(k2.bm, matrix=m, verts=k2.bm.verts)
    me = bpy.data.meshes.new("_tmp")
    k2.bm.to_mesh(me)
    k2.bm.free()
    k.bm.from_mesh(me)
    bpy.data.meshes.remove(me)


def kit_terrain(k):
    k.terrain(TER_SIZE, TER_RES, lambda x, y: H(x, y + TER_OY), LITTER)
    for f in k.bm.faces:
        c = f.calc_center_median()
        x, y = c.x, c.y + TER_OY
        if math.hypot(x, y) < 60 or math.hypot(x - CUT[0], y - CUT[1]) < 40:
            f.material_index = GROUND
        elif math.sin(x * 0.021 + 0.7) * math.cos(y * 0.017) + 0.5 * math.sin(x * 0.07 - y * 0.05) > 0.95:
            f.material_index = GRASS
        elif H(x, y) > 40:
            f.material_index = wl.MOSS


def kit_far_ridges(k, rng):
    """Painted ridge silhouettes far beyond the terrain (south, east, west); haze turns them violet."""
    for (cx, cy, L, ang, hgt) in ((0, -3700, 9000, 0, 260), (-2900, -1200, 7000, 1.4, 320), (2900, -1200, 7000, -1.4, 300),
                                  (-1500, -4800, 6000, 0.2, 420), (1700, -4900, 6000, -0.2, 380)):
        n = 60
        prev = None
        d = Vector((math.cos(ang), math.sin(ang), 0))
        nrm = Vector((-d.y, d.x, 0))
        for i in range(n + 1):
            t = i / n - 0.5
            p = Vector((cx, cy, 0)) + d * (t * L)
            # saddle where Yama's road meets the southern sky
            gap = 1 - 0.8 * math.exp(-(p.x / 700) ** 2) if cy < -3000 and abs(ang) < 0.3 else 1.0
            hh = hgt * gap * (0.6 + 0.4 * math.sin(t * 9 + cx) + 0.15 * math.sin(t * 37)) * (1 - (2 * t) ** 4)
            row = [k.bm.verts.new(tuple(p + nrm * 500 + Vector((0, 0, -30)))), k.bm.verts.new(tuple(p + Vector((0, 0, max(0, hh))))),
                   k.bm.verts.new(tuple(p - nrm * 500 + Vector((0, 0, -30))))]
            if prev:
                for j in range(2):
                    k.bm.faces.new((prev[j], row[j], row[j + 1], prev[j + 1])).material_index = wl.MOSS
            prev = row
    k.open_surface = False


# ---------------------------------------------------------------- materials
def emissive(name, rgb, strength, fade_tip=False):
    mat = bpy.data.materials[name]
    nt = mat.node_tree
    nt.nodes.clear()
    N, L = nt.nodes, nt.links
    o = N.new("ShaderNodeOutputMaterial")
    em = N.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1)
    em.inputs["Strength"].default_value = strength
    if fade_tip:
        tc = N.new("ShaderNodeTexCoord")
        lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.45
        tr = N.new("ShaderNodeBsdfTransparent")
        mix = N.new("ShaderNodeMixShader")
        L.new(lw.outputs["Facing"], mix.inputs["Fac"])
        L.new(em.outputs[0], mix.inputs[1]); L.new(tr.outputs[0], mix.inputs[2])
        L.new(mix.outputs[0], o.inputs["Surface"])
    else:
        L.new(em.outputs[0], o.inputs["Surface"])


def road_material():
    """Soul-light road: bright pale core fading to its edges (object X) and glowing softly."""
    mat = bpy.data.materials["MAT_SoulLight"]
    nt = mat.node_tree
    nt.nodes.clear()
    N, L = nt.nodes, nt.links
    o = N.new("ShaderNodeOutputMaterial")
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    ab = N.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; L.new(sep.outputs["X"], ab.inputs[0])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.4; mr.inputs["From Max"].default_value = 2.3
    mr.inputs["To Min"].default_value = 1.0; mr.inputs["To Max"].default_value = 0.0
    L.new(ab.outputs[0], mr.inputs["Value"])
    st = N.new("ShaderNodeMath"); st.operation = "MULTIPLY"; st.inputs[1].default_value = 3.0
    L.new(mr.outputs["Result"], st.inputs[0])
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.96, 0.90, 0.72, 1)
    L.new(st.outputs[0], em.inputs["Strength"])
    tr = N.new("ShaderNodeBsdfTransparent")
    mix = N.new("ShaderNodeMixShader")
    L.new(mr.outputs["Result"], mix.inputs["Fac"])
    L.new(tr.outputs[0], mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], o.inputs["Surface"])


def palasa_glow():
    mat = bpy.data.materials["MAT_Palasa"]
    for n in mat.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            try:
                n.inputs["Emission Color"].default_value = (1.0, 0.25, 0.03, 1)
                n.inputs["Emission Strength"].default_value = 0.6
            except KeyError:
                pass


# ---------------------------------------------------------------- build
def build():
    W = wl.World(SLUG, seed=14)
    wl.materials(haze_rgb=(0.46, 0.32, 0.52), haze_dist=1300.0, haze_max=0.88, haze_strength=0.85)
    emissive("MAT_Fire", (1.0, 0.45, 0.08), 9.0, fade_tip=True)
    road_material()
    palasa_glow()
    rng = random.Random(14)
    pieces = {}

    def mk(name, fn, *a):
        k = wl.Kit()
        fn(k, *a)
        W.piece(name, k)

    mk("terrain", kit_terrain)
    mk("far_ridges", kit_far_ridges, rng)
    sal_specs = [("sal_a", 28, 0.1, 13), ("sal_b", 24, 0.45, 12), ("sal_c", 32, 0.3, 14), ("sal_d", 20, 0.85, 8)]
    for n, h, au, nb in sal_specs:
        mk(n, kit_sal, h, random.Random(h), au, nb)
    mk("great_sala", kit_sal, 38, random.Random(3), 0.15, 26, 2, True)
    mk("palasa_a", kit_palasa, 10, random.Random(5))
    mk("palasa_b", kit_palasa, 8, random.Random(6))
    mk("burning_tree", kit_dead_burning, random.Random(7))
    mk("shrub_a", kit_shrub, random.Random(8), 0.3)
    mk("shrub_b", kit_shrub, random.Random(9), 0.7)
    mk("tuft_kusa", kit_tuft, random.Random(10), KUSA)
    mk("tuft_grass", kit_tuft, random.Random(11), GRASS)
    mk("leaf", kit_leaf)
    mk("mote", kit_mote)
    mk("leaf_hut", kit_leaf_hut)
    mk("leaf_hut_small", kit_leaf_hut, 3.4, 2.8, 1.6, 1.7)
    mk("vedi", kit_vedi)
    mk("kusa_seat", kit_kusa_seat, random.Random(12))
    mk("felled_branches", kit_felled, random.Random(13))
    mk("log_axe", kit_log_axe, random.Random(15))
    road_pts = [(0.0, ROAD_Y0 - i * 10.0) for i in range(int((ROAD_Y0 - ROAD_Y1) / 10) + 1)]
    mk("yama_road", ribbon, road_pts, 2.4, SOUL, 0.08)
    mk("earth_path", ribbon, [(0.0, -40.0 - i * 5.0) for i in range(17)], 1.6, GROUND, 0.05)
    mk("fork_path", ribbon, [(x, -205 - 0.35 * x) for x in [-i * 5.0 for i in range(17)]], 1.3, GROUND, 0.05)

    W.put("terrain", 0, TER_OY, 0)
    W.put("far_ridges")
    W.put("yama_road")
    W.put("earth_path")
    W.put("fork_path")

    # hermitage
    W.put("great_sala", -14, 8, H(-14, 8))
    W.put("kusa_seat", -10.5, 4.5, H(-10.5, 4.5) + 0.02)
    for (x, y, yaw, n) in ((14, 18, 200, "leaf_hut"), (24, 2, 250, "leaf_hut"), (-2, 30, 180, "leaf_hut_small"),
                           (-28, 24, 150, "leaf_hut_small")):
        W.put(n, x, y, H(x, y), yaw)
    W.put("vedi", 6, 4, H(6, 4))
    # woodcutting clearing
    W.put("felled_branches", -9, -84, H(-9, -84), 20)
    W.put("felled_branches", 10, -97, H(10, -97), 160, 0.8)
    W.put("log_axe", 3, -82, H(3, -82), -15)
    # palasa grove where the way diverges
    for i in range(160):
        x = PALASA_C[0] + rng.gauss(0, 34)
        y = PALASA_C[1] + rng.gauss(0, 30)
        if blocked(x, y, 1.0):
            continue
        W.put(rng.choice(("palasa_a", "palasa_b")), x, y, H(x, y), rng.uniform(0, 360), rng.uniform(0.8, 1.25))
    W.put("burning_tree", BURN[0], BURN[1], H(*BURN))

    # forest: dense jittered grid near the road, sparser beyond, kilometres in every direction
    n_trees = 0
    for (x0, x1, y0, y1, step, keep) in ((-700, 700, -2450, 650, 15.0, 1.0), (-1900, 1900, -2650, 1250, 30.0, 1.0)):
        y = y0
        while y < y1:
            x = x0
            while x < x1:
                px, py = x + rng.uniform(-0.45, 0.45) * step, y + rng.uniform(-0.45, 0.45) * step
                x += step
                inner = -700 < px < 700 and -2450 < py < 650
                if step > 20 and inner:
                    continue
                if blocked(px, py) or math.hypot(px - PALASA_C[0], py - PALASA_C[1]) < 45 or math.hypot(px - BURN[0], py - BURN[1]) < 14:
                    continue
                if H(px, py) > 150:
                    continue
                # thin the forest near the road's far end so the trees open onto the sky
                if py < -300 and abs(px) < corridor(py) * 2.2 and rng.random() < 0.6:
                    continue
                r = rng.random()
                name = "sal_a" if r < 0.35 else "sal_b" if r < 0.65 else "sal_c" if r < 0.85 else "sal_d"
                W.put(name, px, py, H(px, py), rng.uniform(0, 360), rng.uniform(0.75, 1.2))
                n_trees += 1
            y += step
    # undergrowth, grass and kusa near the action
    for i in range(2600):
        x, y = rng.uniform(-160, 160), rng.uniform(-700, 90)
        if blocked(x, y, -3):
            continue
        W.put(rng.choice(("shrub_a", "shrub_b")), x, y, H(x, y), rng.uniform(0, 360), rng.uniform(0.6, 1.4))
    for i in range(2400):
        x, y = rng.uniform(-70, 70), rng.uniform(-400, 70)
        if (y < ROAD_Y0 and abs(x) < 2.6) or math.hypot(x, y) < 12:
            continue
        W.put(rng.choice(("tuft_kusa", "tuft_grass")), x, y, H(x, y), rng.uniform(0, 360), rng.uniform(0.6, 1.3))
    # falling leaves over the clearing and the first stretch of the road
    for i in range(600):
        x, y = rng.uniform(-25, 25), rng.uniform(-260, -60)
        ob = W.put("leaf", x, y, H(x, y) + rng.uniform(0.3, 9), 0, rng.uniform(1.0, 1.6))
        ob.rotation_euler = (rng.uniform(0, 6.28), rng.uniform(0, 6.28), rng.uniform(0, 6.28))
    # soul-light motes drifting over Yama's road
    for i in range(500):
        y = rng.uniform(ROAD_Y1 + 200, ROAD_Y0)
        x = rng.gauss(0, 2.0 + (-y) * 0.004)
        W.put("mote", x, y, H(x, y) + rng.uniform(0.6, 6), 0, rng.uniform(0.5, 1.6))

    # lights: fire altar, burning tree, a cool moon fill
    for (name, loc, energy, col, rad) in (("AltarFire", (6, 4, H(6, 4) + 1.6), 900, (1.0, 0.5, 0.15), 0.5),
                                          ("BurningTree", (BURN[0], BURN[1], H(*BURN) + 9), 60000, (1.0, 0.42, 0.1), 3.0)):
        ld = bpy.data.lights.new(name, "POINT"); ld.energy = energy; ld.color = col; ld.shadow_soft_size = rad
        lo = bpy.data.objects.new(name, ld); lo.location = loc
        bpy.context.scene.collection.objects.link(lo)
    W.sky(sun_elev=4.0, sun_azim=200.0, zenith=(0.05, 0.03, 0.15), horizon=(0.74, 0.40, 0.42), glow=(1.0, 0.42, 0.12),
          glow_power=6.0, glow_strength=1.2, disc=False, ground=(0.10, 0.07, 0.12), sun_strength=2.2,
          sun_rgb=(1.0, 0.55, 0.30), curve=0.32)
    md = bpy.data.lights.new("Moon", "SUN"); md.energy = 0.35; md.color = (0.65, 0.72, 1.0); md.angle = math.radians(1)
    mo = bpy.data.objects.new("Moon", md); mo.rotation_euler = (math.radians(50), 0, math.radians(140))
    bpy.context.scene.collection.objects.link(mo)
    return W, n_trees


def tris(me):
    return sum(len(p.vertices) - 2 for p in me.polygons)


def setup_render(samples):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 1
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except TypeError:
        pass
    sc.cycles.max_bounces = 4
    sc.cycles.transparent_max_bounces = 8
    sc.cycles.seed = 14
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    sc.render.resolution_percentage = 100
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    sc.view_settings.exposure = 0.1
    try:
        sc.render.image_settings.media_type = "IMAGE"
    except (AttributeError, TypeError):
        pass
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 85


CAMS = {
    "Wide": dict(loc=(70.0, 330.0, 150.0), target=(0.0, -1300.0, 0.0), lens=24),
    "Hero": dict(loc=(-3.5, -70.0, 1.7), target=(1.0, -700.0, 6.0), lens=28),
}


def main():
    W, n_trees = build()
    sc = bpy.context.scene
    cams = {}
    for name, c in CAMS.items():
        loc = list(c["loc"])
        loc[2] += H(loc[0], loc[1]) if name == "Hero" else 0
        co = W.camera(tuple(loc), c["target"], c["lens"])
        co.name = f"CAM_{name}"
        cams[name] = co
    counts = {}
    inst_tris = 0
    for row in W.layout:
        counts[row["piece"]] = counts.get(row["piece"], 0) + 1
        inst_tris += tris(W.meshes[row["piece"]])
    os.makedirs(os.path.dirname(BLEND), exist_ok=True)
    sc.camera = cams["Wide"]
    bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=True)
    t_build = time.time() - T0
    rsec = {}
    if not NO_RENDER:
        setup_render(SAMPLES)
        os.makedirs(os.path.join(OUT, "renders"), exist_ok=True)
        for name, co in cams.items():
            t = time.time()
            sc.camera = co
            sc.render.filepath = os.path.join(OUT, "renders", f"SAV_{name}.jpg")
            bpy.ops.render.render(write_still=True)
            rsec[name] = round(time.time() - t, 1)
            print("rendered", name, rsec[name], flush=True)
    idx = {
        "world": SLUG, "name": "SAV: Savitri's forest and Yama's road", "episode": "s4e14_savitri",
        "pieces": {n: {"tris": tris(me), "instances": counts.get(n, 0)} for n, me in W.meshes.items()},
        "instance_count": len(W.layout), "tree_count": n_trees,
        "unique_tris": sum(tris(me) for me in W.meshes.values()), "instanced_tris": inst_tris,
        "terrain_size_m": [TER_SIZE, TER_SIZE], "terrain_centre": [0, TER_OY], "far_ridges_to_m": 5000,
        "yama_road_m": ROAD_Y0 - ROAD_Y1,
        "cameras": {n: {"loc": [round(v, 1) for v in co.location], "lens": co.data.lens} for n, co in cams.items()},
        "build_seconds": round(t_build, 1), "render_seconds": rsec, "samples": SAMPLES,
        "blend": BLEND,
    }
    if NO_RENDER and os.path.exists(os.path.join(OUT, "world_index.json")):
        old = json.load(open(os.path.join(OUT, "world_index.json")))
        idx["render_seconds"] = old.get("render_seconds", {})
    json.dump(idx, open(os.path.join(OUT, "world_index.json"), "w"), indent=1)
    print("instances", len(W.layout), "trees", n_trees, "unique tris", idx["unique_tris"], "instanced tris", inst_tris,
          "build s", round(t_build, 1), flush=True)


main()
