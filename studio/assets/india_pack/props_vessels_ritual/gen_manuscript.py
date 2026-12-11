"""Palm-leaf manuscripts (pothi), loose leaf, iron stylus, low writing desks (Ganesha / Vyasa scenes).

python3 gen_manuscript.py [out_dir] [--only Name,..] [--no-render]
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vrlib as V  # noqa: E402
from vrlib import ipk  # noqa: E402
from mathutils import Vector  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ipk.PALETTE["palm_leaf_ms"] = ((0.50, 0.37, 0.17), 0.70, 0.0)    # cured talipot / palmyra leaf
ipk.PALETTE["palm_leaf_old"] = ((0.36, 0.24, 0.10), 0.75, 0.0)
ipk.PALETTE["soot_ink"] = ((0.02, 0.02, 0.02), 0.6, 0.0)

LEAF_L, LEAF_W = 0.46, 0.045
HOLES = (-0.12, 0.12)


def stadium(L, W, n=6):
    """Flat rounded-end outline in (x, z) for extrude_profile."""
    r = W / 2
    pts = []
    for i in range(n + 1):
        a = -math.pi / 2 + math.pi * i / n
        pts.append((L / 2 - r + r * math.cos(a), r * math.sin(a)))
    for i in range(n + 1):
        a = math.pi / 2 + math.pi * i / n
        pts.append((-L / 2 + r + r * math.cos(a), r * math.sin(a)))
    return pts


def flat_piece(name, L, W, t, z, material, x=0.0, y=0.0, rz=0.0, n=6):
    """Rounded-end slab lying flat: thickness t, bottom at z."""
    o = ipk.extrude_profile(name, stadium(L, W, n), t, material, rot=(math.pi / 2, 0, 0))
    o.location = (x, y, z + t / 2)
    if rz:
        o.rotation_euler = (math.pi / 2, 0, rz)
    return o


def bent_leaf(name, L, W, t, z, curl=0.01, material="palm_leaf_ms", x=0.0, y=0.0, rz=0.0, n=40):
    """Single leaf with a gentle lengthwise curl (ends lift): closed thin slab on a grid."""
    import bmesh
    bm = bmesh.new()
    r = W / 2
    tops, bots = [], []
    for i in range(n + 1):
        xx = -L / 2 * math.cos(math.pi * i / n)
        e = abs(xx) - (L / 2 - r)
        w = r if e <= 0 else math.sqrt(max(r * r - e * e, 0.0)) + 1e-4
        zz = curl * (2 * xx / L) ** 2
        tops.append((bm.verts.new((xx, -w, zz + t)), bm.verts.new((xx, w, zz + t))))
        bots.append((bm.verts.new((xx, -w, zz)), bm.verts.new((xx, w, zz))))
    for i in range(n):
        a0, a1 = tops[i], tops[i + 1]
        b0, b1 = bots[i], bots[i + 1]
        bm.faces.new((a0[0], a1[0], a1[1], a0[1]))
        bm.faces.new((b0[1], b1[1], b1[0], b0[0]))
        bm.faces.new((b0[0], b1[0], a1[0], a0[0]))
        bm.faces.new((a0[1], a1[1], b1[1], b0[1]))
    bm.faces.new((tops[0][0], tops[0][1], bots[0][1], bots[0][0]))
    bm.faces.new((bots[-1][0], bots[-1][1], tops[-1][1], tops[-1][0]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = ipk.obj_from_bm(name, bm, material)
    o.location = (x, y, z)
    o.rotation_euler = (0, 0, rz)
    return o


def boards(z0, height, mat="teak", t=0.011):
    flat_piece("board_bot", LEAF_L + 0.012, LEAF_W + 0.006, t, z0, mat)
    flat_piece("board_top", LEAF_L + 0.012, LEAF_W + 0.006, t, z0 + t + height, mat)
    # carved edge bead on the top board
    for k, y in enumerate((-1, 1)):
        ipk.box(f"bead{k}", (LEAF_L - 0.04, 0.003, 0.003), (0, y * (LEAF_W / 2 + 0.001), z0 + 2 * t + height - 0.004),
                "lacquer_red")
    return z0 + 2 * t + height


def leaf_stack(z0, n, rnd, jitter=0.002):
    t = 0.0009
    for i in range(n):
        m = "palm_leaf_ms" if rnd.random() < 0.7 else "palm_leaf_old"
        flat_piece(f"leaf{i}", LEAF_L - rnd.uniform(0, 0.006), LEAF_W - rnd.uniform(0, 0.002), t * 0.92,
                   z0 + i * t, m, x=rnd.uniform(-jitter, jitter), y=rnd.uniform(-jitter * 0.5, jitter * 0.5), n=4)
    return n * t


def bundle(v):
    """Pothi: stacked leaves between two boards, cord through the holes wrapped round, peg on the tail."""
    rnd = random.Random(1)
    n = v.get("n", 60)
    tb = 0.011
    h = leaf_stack(tb, n, rnd)
    top = boards(0, h)
    # cord: through the two holes (vertical), then wound around the bundle 3 times near the left hole
    for k, x in enumerate(HOLES):
        o = ipk.cyl(f"cord_v{k}", 0.0022, top + 0.004, (x, 0, -0.001), "string_red", segs=8)
    pts = []
    turns = 3
    N = 36 * turns
    xc = HOLES[0] - 0.035
    hw, hh = LEAF_W / 2 + 0.006, top / 2 + 0.004
    for i in range(N + 1):
        a = 2 * math.pi * i / 36
        pts.append((xc + 0.006 * i / 36, hw * math.cos(a), hh + hh * math.sin(a)))
    w = ipk.tube("wrap", pts, 0.0018, "string_red", segs=6)
    ipk.smooth(w, 70)
    # tail lying on the ground toward the front-left, ending in a flat bone peg (kili)
    tail = [(xc + 0.02, -hw, 0.004), (xc - 0.02, -0.06, 0.003), (xc - 0.08, -0.09, 0.003), (xc - 0.13, -0.085, 0.003)]
    t = ipk.tube("tail", tail, 0.0018, "string_red", segs=6)
    ipk.smooth(t, 70)
    flat_piece("peg", 0.045, 0.012, 0.004, 0.0, "bone", x=xc - 0.155, y=-0.085)
    return ipk.finish(v["name"])


def open_bundle(v):
    """Untied pothi: bottom board with a stack, top board set aside, a few leaves fanned out."""
    rnd = random.Random(2)
    tb = 0.011
    flat_piece("board_bot", LEAF_L + 0.012, LEAF_W + 0.006, tb, 0, "teak")
    h = leaf_stack(tb, 40, rnd)
    flat_piece("board_top", LEAF_L + 0.012, LEAF_W + 0.006, tb, 0, "teak", y=0.13, rz=0.06)
    for i in range(5):
        bent_leaf(f"fan{i}", LEAF_L - 0.004, LEAF_W - 0.001, 0.0009, tb + h + i * 0.0012 + 0.001,
                  curl=0.004, x=0.02 * i, y=-0.05 - 0.012 * i, rz=-0.12 - 0.09 * i,
                  material="palm_leaf_ms" if i % 2 else "palm_leaf_old")
    # loose cord coiled beside
    pts = [(0.27 + 0.025 * math.cos(a / 6), 0.06 + 0.025 * math.sin(a / 6), 0.003) for a in range(0, 60)]
    c = ipk.tube("cord", pts, 0.0018, "string_red", segs=6)
    ipk.smooth(c, 70)
    return ipk.finish(v["name"])


def loose_leaf(v):
    bent_leaf("leaf", LEAF_L, LEAF_W, 0.001, 0.0, curl=0.012, material=v.get("mat", "palm_leaf_ms"))
    # incised ruling lines (no letters): three fine soot lines along the leaf
    for k, y in enumerate((-0.012, 0.0, 0.012)):
        ipk.box(f"line{k}", (LEAF_L - 0.1, 0.0008, 0.0002), (0, y, 0.001), "soot_ink")
    for vv in ipk.bpy.context.scene.objects:
        if vv.name.startswith("line"):
            # follow the curl
            vv.data.transform(vv.matrix_basis)
            vv.matrix_basis.identity()
            for p in vv.data.vertices:
                p.co.z += 0.012 * (2 * p.co.x / LEAF_L) ** 2
    return ipk.finish(v["name"])


def stylus(v):
    """Iron stylus (lekhani / ezhuthani): pointed nib, octagonal shaft, knob end with a small blade."""
    prof = [(0, 0), (0.0008, 0.004), (0.002, 0.02), (0.0032, 0.05), (0.0034, 0.17), (0.0045, 0.175),
            (0.0035, 0.18), (0.0055, 0.19), (0.0058, 0.2), (0.004, 0.206), (0, 0.208)]
    o = ipk.lathe("shaft", prof, "iron", segs=8)
    ipk.smooth(o, 30)
    o.rotation_euler = (0, math.pi / 2, 0)
    o.location = (-0.104, 0, 0.0058)
    # brass ferrule ring
    ipk.torus("ferrule", 0.0042, 0.0012, (0.07, 0, 0.0058), "brass", segs=12, rsegs=5, rot=(0, math.pi / 2, 0))
    return ipk.finish(v["name"])


def turned_leg(name, h, r, loc, m):
    prof = [(0, 0), (r * 0.7, 0), (r * 0.9, h * 0.08), (r * 0.6, h * 0.2), (r, h * 0.45), (r * 0.6, h * 0.7),
            (r * 0.75, h * 0.85), (r * 0.8, h), (0, h)]
    return V.solid(name, V.spline(prof, 3), m, segs=12, loc=loc)


def desk_low(v, dress=False):
    """Low chowki writing desk: thick top with a raised lip, carved apron, four turned legs."""
    m = v.get("mat", "teak")
    W, D, H = 0.62, 0.38, 0.22
    lh = H - 0.045
    for i, (sx, sy) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
        turned_leg(f"leg{i}", lh, 0.024, (sx * (W / 2 - 0.04), sy * (D / 2 - 0.04), 0), m)
    ipk.box("apron", (W - 0.05, D - 0.05, 0.035), (0, 0, lh - 0.03), m, bevel=0.004)
    ipk.box("top", (W, D, 0.03), (0, 0, lh), m, bevel=0.006)
    # raised lip on three sides (back and ends) to stop leaves sliding
    ipk.box("lip_b", (W - 0.036, 0.018, 0.016), (0, D / 2 - 0.009, lh + 0.03), m, bevel=0.003)
    ipk.box("lip_l", (0.018, D, 0.016), (-W / 2 + 0.009, 0, lh + 0.03), m, bevel=0.003)
    ipk.box("lip_r", (0.018, D, 0.016), (W / 2 - 0.009, 0, lh + 0.03), m, bevel=0.003)
    # apron front: lacquer-red inset band with gold studs
    ipk.box("inset", (W - 0.12, 0.004, 0.018), (0, -(D - 0.05) / 2 - 0.001, lh - 0.022), "lacquer_red")
    for k in range(9):
        x = (k - 4) * 0.055
        ipk.sphere(f"stud{k}", 0.004, (x, -(D - 0.05) / 2 - 0.004, lh - 0.013), "gold", segs=8, rings=5)
    top_z = lh + 0.03
    if dress:
        rnd = random.Random(3)
        # a tied pothi at the back, open leaves in front, stylus and an ink pot
        tb = 0.011
        z = top_z
        for i in range(30):
            flat_piece(f"pl{i}", LEAF_L - rnd.uniform(0, 0.005), LEAF_W, 0.0009, z + tb + i * 0.0009,
                       "palm_leaf_ms", y=0.1, x=rnd.uniform(-0.002, 0.002), n=4)
        flat_piece("pb0", LEAF_L + 0.012, LEAF_W + 0.006, tb, z, "teak_dark", y=0.1)
        flat_piece("pb1", LEAF_L + 0.012, LEAF_W + 0.006, tb, z + tb + 0.028, "teak_dark", y=0.1)
        for i in range(3):
            bent_leaf(f"ol{i}", LEAF_L, LEAF_W, 0.001, z + 0.001 + i * 0.0011, curl=0.003,
                      x=0.0, y=-0.03 - 0.05 * i, rz=0.02 * (i - 1))
        s = stylus_parts(z)
        V.vessel("ink", [(0, 0), (0.018, 0), (0.022, 0.012), (0.014, 0.022), (0.012, 0.026)], wall=0.003,
                 material="clay_black", segs=20).location = (0.25, -0.12, z)
        del s
    return ipk.finish(v["name"])


def stylus_parts(z):
    prof = [(0, 0), (0.0008, 0.004), (0.002, 0.02), (0.0032, 0.05), (0.0034, 0.17), (0.0055, 0.19),
            (0.0058, 0.2), (0, 0.208)]
    o = ipk.lathe("sty", prof, "iron", segs=8)
    o.rotation_euler = (0, math.pi / 2, 0.35)
    o.location = (0.12, -0.14, z + 0.006)
    return o


def desk_slant(v):
    """Slanted writing board (lectern) on a low base: ledge holds the leaves."""
    m = v.get("mat", "teak")
    W, D = 0.56, 0.36
    ipk.box("base", (W, D, 0.06), (0, 0, 0), m, bevel=0.005)
    for i, x in enumerate((-W / 2 + 0.06, W / 2 - 0.06)):
        pts = [(-D / 2 + 0.02, 0.06), (D / 2 - 0.02, 0.06), (D / 2 - 0.02, 0.2), (-D / 2 + 0.02, 0.1)]
        o = ipk.extrude_profile(f"cheek{i}", pts, 0.03, m, rot=(0, 0, math.pi / 2))
        o.location = (x, 0, 0)
    ang = math.atan2(0.1, D - 0.04)
    b = ipk.box("board", (W, D + 0.02, 0.016), (0, 0, 0), m, bevel=0.003)
    b.rotation_euler = (ang, 0, 0)
    b.location = (0, 0.0, 0.15 - 0.012)
    ipk.box("ledge", (W - 0.04, 0.02, 0.03), (0, -D / 2 - 0.005, 0.098), m, bevel=0.003)
    ipk.box("front", (W - 0.14, 0.02, 0.04), (0, -D / 2 + 0.02, 0.058), m, bevel=0.003)
    ipk.box("trim", (W - 0.1, 0.004, 0.022), (0, -D / 2 - 0.001, 0.016), "lacquer_red")
    return ipk.finish(v["name"])


B = {}


def add(name, fn, var, notes):
    B[name] = (fn, dict(var, name=name), notes)


add("IPK_Rit_PalmLeaf_Bundle", bundle, {},
    "Pothi: 60 palm leaves (0.46 x 0.045 m) between two teak boards, red cord through two holes, wound round, "
    "tail with a bone peg.")
add("IPK_Rit_PalmLeaf_Bundle_Thin", bundle, {"n": 22},
    "Thin pothi, 22 leaves, same boards and cord.")
add("IPK_Rit_PalmLeaf_Open", open_bundle, {},
    "Untied manuscript: leaves on the bottom board, top board set aside, five leaves fanned out, cord coiled.")
add("IPK_Rit_PalmLeaf_Loose", loose_leaf, {},
    "Single loose palm leaf with a gentle curl and three faint ruling lines (no letters).")
add("IPK_Rit_IronStylus", stylus, {},
    "Iron writing stylus (lekhani), 0.21 m, needle nib, brass ferrule, knob end.")
add("IPK_Rit_WritingDesk_Low", lambda v: desk_low(v, False), {},
    "Low chowki writing desk (0.62 x 0.38 x 0.22 m), turned legs, raised lip, lacquer-red apron with gold studs.")
add("IPK_Rit_WritingDesk_Dressed", lambda v: desk_low(v, True), {},
    "Writing desk dressed for Vyasa / Ganesha: tied pothi, three open leaves, iron stylus, black clay ink pot.")
add("IPK_Rit_WritingDesk_Slant", desk_slant, {},
    "Slanted writing board on a low base with a front ledge (0.56 x 0.38 x 0.2 m).")

if __name__ == "__main__":
    ipk.run_cli(B, HERE)
