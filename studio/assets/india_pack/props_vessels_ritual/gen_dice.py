"""Dice hall set (Sabha game of dice): pasa dice, chaupar cloth board and pieces, cushions, bolsters, low table.

python3 gen_dice.py [out_dir] [--only Name,..] [--no-render]
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vrlib as V  # noqa: E402
from vrlib import ipk  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ dice
PIPS = {1: [(0, 0)], 2: [(-0.012, 0), (0.012, 0)], 5: [(-0.016, -0.0035), (-0.016, 0.0035), (0, 0), (0.016, -0.0035),
                                                     (0.016, 0.0035)],
        6: [(-0.016, -0.0035), (-0.016, 0.0035), (0, -0.0035), (0, 0.0035), (0.016, -0.0035), (0.016, 0.0035)]}
FACE_VALUES = (1, 2, 5, 6)   # traditional pasa faces


def die(tag, loc=(0, 0, 0), rz=0.0, roll=0, L=0.072, a=0.0145, body="ivory", caps=None, pip="lacquer_blk"):
    """Elongated four-sided die: square bar with bevelled edges and domed ends, pips on the four long faces."""
    parts = []
    b = ipk.box(tag + "_bar", (L - 0.006, a, a), (0, 0, -a / 2), body, bevel=0.0022)
    b.modifiers["bev"].segments = 2
    parts.append(b)
    for k, sx in enumerate((-1, 1)):
        c = ipk.sphere(tag + f"_end{k}", a * 0.52, (sx * (L / 2 - 0.004), 0, 0), caps or body, segs=12, rings=8,
                       scale=(0.6, 1, 1))
        ipk.smooth(c, 80)
        parts.append(c)
        if caps:
            parts.append(ipk.torus(tag + f"_capring{k}", a * 0.5, 0.001, (sx * (L / 2 - 0.0075), 0, 0), caps, segs=16, rsegs=4,
                                   rot=(0, math.pi / 2, 0)))
    # pips: shallow discs on +Z, -Y, -Z, +Y faces (values 1, 2, 5, 6 going round the bar)
    faces = [((0, 0, 1), (0, 0, 0)), ((0, -1, 0), (math.pi / 2, 0, 0)), ((0, 0, -1), (math.pi, 0, 0)),
             ((0, 1, 0), (-math.pi / 2, 0, 0))]
    for fi, ((nx, ny, nz), rot) in enumerate(faces):
        val = FACE_VALUES[fi]
        for pi_, (px, py) in enumerate(PIPS[val]):
            # local disc on +Z face, rotated onto the face
            d = ipk.cyl(f"{tag}_p{fi}_{pi_}", 0.0019, 0.0006, (0, 0, 0), pip, segs=10)
            d.data.transform(__import__("mathutils").Matrix.Translation((px, py, a / 2 - 0.00035)))
            d.rotation_euler = rot
            parts.append(d)
    # gather into a pivot, then roll about the long axis and place
    from mathutils import Matrix, Euler
    ipk.bpy.context.view_layer.update()
    M = Matrix.Translation(Vector(loc) + Vector((0, 0, a / 2))) @ Euler((0, 0, rz)).to_matrix().to_4x4() @ \
        Matrix.Rotation(roll * math.pi / 2, 4, "X")
    for p in parts:
        p.matrix_world = M @ p.matrix_world
    return parts


def dice(v):
    rnd = random.Random(v.get("seed", 1))
    n = v.get("n", 1)
    spots = [(0, 0, 0.1, 0), (0.06, 0.05, 1.3, 2), (-0.05, 0.06, -0.5, 3)]
    for i in range(n):
        x, y, rz, roll = spots[i]
        die(f"d{i}", (x, y, 0), rz=rz, roll=roll, body=v.get("body", "ivory"), caps=v.get("caps"))
    for o in ipk.bpy.context.scene.objects:
        if o.type == "MESH" and "_bar" in o.name:
            ipk.smooth(o, 35)
    return ipk.finish(v["name"])


# ------------------------------------------------------------------ chaupar
SQ = 0.046


def chaupar_cloth(z0=0.0, prefix="", hem=True):
    """Cross-shaped cloth: four arms of 3 x 8 squares round a central home square (3 x 3)."""
    t = 0.0025
    span = (8 * 2 + 3) * SQ
    arm_w = 3 * SQ
    # backing cloth: two crossing strips
    ipk.box(prefix + "back_x", (span + 0.02, arm_w + 0.02, t), (0, 0, z0), "silk_red")
    ipk.box(prefix + "back_y", (arm_w + 0.02, span + 0.02, t * 0.98), (0, 0, z0 + 0.0001), "silk_red")
    # home square
    ipk.box(prefix + "home", (arm_w - 0.004, arm_w - 0.004, 0.0012), (0, 0, z0 + t), "lacquer_blk")
    for k in range(4):
        a = k * math.pi / 2
        ipk.box(prefix + f"homeX{k}", (arm_w * 1.3, 0.004, 0.0008), (0, 0, z0 + t + 0.0012), "gold",
                rot=(0, 0, math.pi / 4 + a))
    safe = {(1, 3), (0, 7), (2, 7)}       # (column, row) of marked castle squares on each arm
    cols = {0: "silk_saffron", 1: "silk_green", 2: "silk_saffron"}
    for arm in range(4):
        a = arm * math.pi / 2
        ca, sa = math.cos(a), math.sin(a)
        for row in range(8):
            for col in range(3):
                # local: along arm (u) from the home edge outward, across (w)
                u = 1.5 * SQ + (row + 0.5) * SQ
                w = (col - 1) * SQ
                x, y = u * ca - w * sa, u * sa + w * ca
                m = "silk_blue" if (col, row) in safe else ("cotton" if (row + col) % 2 else cols[col])
                ipk.box(prefix + f"sq{arm}_{row}_{col}", (SQ - 0.005, SQ - 0.005, 0.0012), (x, y, z0 + t), m)
                if (col, row) in safe:
                    for kk in (1, -1):
                        ipk.box(prefix + f"cr{arm}_{row}_{col}_{kk}", (SQ * 1.1, 0.003, 0.0006), (x, y, z0 + t + 0.0012),
                                "gold", rot=(0, 0, a + kk * math.pi / 4))
    if hem:
        # gold border hem around the cross outline
        h = span / 2 + 0.01
        q = arm_w / 2 + 0.01
        outline = [(h, -q), (h, q), (q, q), (q, h), (-q, h), (-q, q), (-h, q), (-h, -q), (-q, -q), (-q, -h), (q, -h),
                   (q, -q), (h, -q)]
        pts = [(x, y, z0 + t * 0.6) for x, y in outline]
        o = ipk.tube(prefix + "hem", pts, 0.003, "gold", segs=6)
        # tassels at the four arm ends
        for k in range(4):
            a = k * math.pi / 2
            for s in (-1, 1):
                px = (h + 0.012) * math.cos(a) - s * q * 0.8 * math.sin(a)
                py = (h + 0.012) * math.sin(a) + s * q * 0.8 * math.cos(a)
                V.solid(prefix + f"tas{k}{s}", [(0, 0), (0.007, 0.0), (0.004, 0.006), (0, 0.007)], "gold", segs=8,
                        loc=(px, py, z0))
    return span


def piece(tag, loc, mat_):
    prof = [(0, 0), (0.011, 0), (0.012, 0.004), (0.008, 0.012), (0.0055, 0.024), (0.0075, 0.03), (0.005, 0.036),
            (0, 0.038)]
    return V.solid(tag, V.spline(prof, 2), mat_, segs=12, loc=loc)


def pieces_on(z0, rnd, prefix=""):
    mats = ["lacquer_red", "malachite", "lapis", "silk_saffron"]
    for p in range(4):
        a = p * math.pi / 2
        for k in range(4):
            if k < 2:   # still at home
                u = 0.012 + 0.022 * k
                w = 0.022 * (1 if p % 2 else -1)
            else:       # out on the board
                u = 1.5 * SQ + (rnd.randint(0, 7) + 0.5) * SQ
                w = (rnd.randint(0, 2) - 1) * SQ
            x, y = u * math.cos(a) - w * math.sin(a), u * math.sin(a) + w * math.cos(a)
            piece(f"{prefix}pc{p}_{k}", (x, y, z0), mats[p])


def chaupar(v):
    chaupar_cloth()
    if v.get("pieces"):
        pieces_on(0.0037, random.Random(3))
    return ipk.finish(v["name"])


# ------------------------------------------------------------------ cushions
def puffy(name, sx, sy, sz, material, e=0.35, segs=32, rings=16, loc=(0, 0, 0)):
    """Superellipsoid cushion: boxy with soft bulging faces; base at z=0."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co
        f = lambda c: math.copysign(abs(c) ** e, c)
        v.co = Vector((f(x) * sx / 2, f(y) * sy / 2, f(z) * sz / 2 + sz / 2))
    ob = ipk.obj_from_bm(name, bm, V.mat(material))
    ob.location = loc
    ipk.smooth(ob, 80)
    return ob


def floor_cushion(v, extra=None):
    m = v.get("silk", "silk_red")
    W, D, H = v.get("size", (0.72, 0.72, 0.11))
    puffy("cushion", W, D, H, m)
    # gold piping round the seam
    pts = []
    n = 64
    for i in range(n + 1):
        a = 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        e = 0.35
        pts.append((math.copysign(abs(c) ** e, c) * W / 2 * 1.0, math.copysign(abs(s) ** e, s) * D / 2 * 1.0, H / 2))
    o = ipk.tube("piping", pts, 0.006, v.get("trim", "gold"), segs=6)
    ipk.smooth(o, 70)
    # corner tassels
    for i, (sx, sy) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
        V.solid(f"tassel{i}", [(0, 0), (0.01, 0), (0.005, 0.022), (0.004, 0.03), (0, 0.032)], v.get("trim", "gold"),
                segs=8, loc=(sx * 0.9 * W / 2, sy * 0.9 * D / 2, H / 2 - 0.03)).rotation_euler = (0, 0, 0)
    return ipk.finish(v["name"]) if extra is None else None


def bolster(tag, L, r, material, trim="gold", loc=(0, 0, 0), rz=0.0):
    """Masnad bolster: long cylinder with gathered ends, gold bands and end tassels; lies along X."""
    prof = [(0, 0), (r * 0.15, 0.002), (r * 0.6, 0.012), (r * 0.9, 0.035), (r, 0.07), (r * 1.02, L / 2),
            (r, L - 0.07), (r * 0.9, L - 0.035), (r * 0.6, L - 0.012), (r * 0.15, L - 0.002), (0, L)]
    o = V.solid(tag, V.spline(prof, 3), material, segs=28, angle=70)
    o.rotation_euler = (0, math.pi / 2, 0)
    o.location = (-L / 2, 0, r)
    parts = [o]
    for k, x in enumerate((-L / 2 + 0.07, L / 2 - 0.07)):
        parts.append(ipk.torus(f"{tag}_band{k}", r * 1.005, 0.005, (x, 0, r), trim, segs=28, rsegs=5,
                               rot=(0, math.pi / 2, 0)))
    for k, sx in enumerate((-1, 1)):
        t = V.solid(f"{tag}_tas{k}", [(0, 0), (0.01, 0.0), (0.014, 0.03), (0.006, 0.05), (0, 0.052)], trim, segs=8)
        t.rotation_euler = (0, sx * math.pi / 2, 0)
        t.location = (sx * L / 2 - sx * 0.003, 0, r)
        parts.append(t)
    from mathutils import Matrix
    ipk.bpy.context.view_layer.update()
    M = Matrix.Translation(Vector(loc)) @ Matrix.Rotation(rz, 4, "Z")
    for p in parts:
        p.matrix_world = M @ p.matrix_world
    return parts


def bolster_asset(v):
    bolster("bolster", v.get("L", 0.62), v.get("r", 0.1), v.get("silk", "silk_red"), v.get("trim", "gold"))
    return ipk.finish(v["name"])


def gaddi_seat(v):
    """Floor seat: large gaddi cushion with a back bolster and two side bolsters."""
    m = v.get("silk", "silk_red")
    puffy("gaddi", 1.1, 0.8, 0.12, m)
    puffy("sheet", 1.16, 0.86, 0.015, "silk_white", e=0.2)
    bolster("back", 1.0, 0.11, v.get("bolster", "silk_saffron"), loc=(0, 0.3, 0.12))
    bolster("sideL", 0.55, 0.085, v.get("bolster", "silk_saffron"), loc=(-0.47, 0.0, 0.12), rz=math.pi / 2)
    bolster("sideR", 0.55, 0.085, v.get("bolster", "silk_saffron"), loc=(0.47, 0.0, 0.12), rz=math.pi / 2)
    return ipk.finish(v["name"])


# ------------------------------------------------------------------ table
def game_table(v, dressed=False):
    """Low gaming table: black-enamel top with a carved gold border, four lion-paw-ish turned legs."""
    W = v.get("W", 1.0)
    H = 0.26
    lh = H - 0.05
    for i, (sx, sy) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
        prof = [(0, 0), (0.04, 0), (0.045, 0.012), (0.03, 0.03), (0.024, 0.06), (0.034, 0.1), (0.022, 0.15),
                (0.03, lh - 0.02), (0.034, lh), (0, lh)]
        V.solid(f"leg{i}", V.spline(prof, 3), "gold", segs=16, loc=(sx * (W / 2 - 0.07), sy * (W / 2 - 0.07), 0))
    ipk.box("apron", (W - 0.08, W - 0.08, 0.05), (0, 0, lh - 0.045), "teak_dark", bevel=0.004)
    ipk.box("top", (W, W, 0.035), (0, 0, lh), "lacquer_blk", bevel=0.006)
    # gold moulding round the top edge and an inlaid inner border
    e = W / 2 + 0.002
    pts = [(e, e, lh + 0.017), (-e, e, lh + 0.017), (-e, -e, lh + 0.017), (e, -e, lh + 0.017), (e, e, lh + 0.017)]
    ipk.tube("rim", pts, 0.007, "gold", segs=6)
    for k in range(4):
        a = k * math.pi / 2
        o = ipk.box(f"inlay{k}", (W - 0.12, 0.012, 0.0015), (0, 0, lh + 0.035), "gold")
        o.location = (math.cos(a) * (W / 2 - 0.06), math.sin(a) * (W / 2 - 0.06), lh + 0.035)
        o.rotation_euler = (0, 0, a + math.pi / 2)
    # apron studs
    for k in range(4):
        a = k * math.pi / 2
        for j in range(7):
            u = (j - 3) * 0.11
            x = math.cos(a) * (W / 2 - 0.038) - math.sin(a) * u
            y = math.sin(a) * (W / 2 - 0.038) + math.cos(a) * u
            ipk.sphere(f"stud{k}_{j}", 0.007, (x, y, lh - 0.02), "gold", segs=8, rings=5)
    if dressed:
        rnd = random.Random(5)
        z0 = lh + 0.0365
        # the cloth needs a bigger table: scale it to fit the top
        span = (8 * 2 + 3) * SQ
        chaupar_cloth(z0, prefix="c_", hem=False)
        pieces_on(z0 + 0.0037, rnd, prefix="c_")
        for i, (x, y, rz, roll) in enumerate(((0.12, -0.33, 0.3, 0), (0.2, -0.3, 1.2, 2), (0.05, -0.36, -0.4, 1))):
            die(f"die{i}", (x, y, z0), rz=rz, roll=roll)
        del span
    for o in ipk.bpy.context.scene.objects:
        if o.type == "MESH" and "_bar" in o.name:
            ipk.smooth(o, 35)
    return ipk.finish(v["name"])


def bpy_last():
    objs = [o for o in ipk.bpy.context.scene.objects if o.type == "MESH"]
    return objs[-1]


B = {}


def add(name, fn, var, notes):
    B[name] = (fn, dict(var, name=name), notes)


add("IPK_Dice_Pasa_Single", dice, {"n": 1},
    "One pasa die: elongated four-sided ivory/bone bar (72 x 14.5 mm), domed ends, black pips 1-2-5-6.")
add("IPK_Dice_Pasa_Set3", dice, {"n": 3},
    "Three ivory pasa dice as thrown (different faces up).")
add("IPK_Dice_Pasa_Shakuni", dice, {"n": 3, "caps": "gold", "body": "bone", "seed": 2},
    "Shakuni's dice: three bone pasa with gold end caps and rings.")
add("IPK_Dice_Chaupar_Cloth", chaupar, {},
    "Chaupar cloth board (0.89 m cross): red silk, 3 x 8 squares per arm in saffron/green/cotton, blue castle squares "
    "with gold crosses, black-and-gold home, gold hem and tassels. Thin geometry, lies flat.")
add("IPK_Dice_Chaupar_WithPieces", chaupar, {"pieces": True},
    "Chaupar cloth with sixteen turned gotis (red, green, blue, saffron) mid-game.")
add("IPK_Dice_GameTable_Low", lambda v: game_table(v, False), {},
    "Low gaming table (1.0 x 1.0 x 0.26 m): black enamel top, gold rim, gold inlay and studs, gold turned legs.")
add("IPK_Dice_GameTable_Dressed", lambda v: game_table(v, True), {},
    "Gaming table set for the dice game: chaupar cloth, sixteen pieces and three pasa dice.")
add("IPK_Dice_Cushion_Red", floor_cushion, {"silk": "silk_red"},
    "Square floor cushion (0.72 m), red silk with gold piping and corner tassels.")
add("IPK_Dice_Cushion_Green", floor_cushion, {"silk": "silk_green"},
    "Square floor cushion, deep green silk (Pandava side), gold piping.")
add("IPK_Dice_Cushion_Saffron", floor_cushion, {"silk": "silk_saffron", "trim": "silk_red"},
    "Square floor cushion, saffron silk with red piping.")
add("IPK_Dice_Bolster_Red", bolster_asset, {"silk": "silk_red"},
    "Masnad bolster (0.62 m), red silk, gathered ends, gold bands and tassels.")
add("IPK_Dice_Bolster_Blue", bolster_asset, {"silk": "silk_blue", "L": 0.8, "r": 0.11},
    "Long blue silk bolster (0.8 m) with gold bands.")
add("IPK_Dice_Seat_Gaddi", gaddi_seat, {},
    "Royal floor seat: 1.1 x 0.8 m red gaddi on a white sheet, saffron back bolster and two side bolsters.")
add("IPK_Dice_Seat_Gaddi_Green", gaddi_seat, {"silk": "silk_green", "bolster": "silk_white"},
    "Floor seat in green with white bolsters (Pandava side of the dice hall).")

if __name__ == "__main__":
    ipk.run_cli(B, HERE)
