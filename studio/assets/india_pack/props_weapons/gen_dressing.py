"""Armoury and set dressing built from this folder's own weapon generators: bow stand (loaded and
empty), spear rack, gada rack, sword-and-shield stand, arrow bundle, spent arrows stuck in the
ground (Kurukshetra), and two conch stands (brass kurma tortoise, cushion on a brass plate).

All pieces rest on Z=0, front toward -Y, pivot at the base centre.
Run: python3 gen_dressing.py [out_dir] [--only A,B] [--no-render]
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wlib as W  # noqa: E402
from wlib import ipk, Vector, X, Y, Z  # noqa: E402
import gen_bows  # noqa: E402
import gen_gadas  # noqa: E402
import gen_blades  # noqa: E402
import gen_arrows  # noqa: E402
import gen_discs  # noqa: E402
import gen_conches  # noqa: E402

bpy = ipk.bpy


def _scene_meshes():
    return [o for o in bpy.context.scene.objects if o.type == "MESH"]


def place(fn, v, M):
    """Build another generator's asset into the current scene as one joined mesh, then bake M."""
    # some generators transform every mesh in the scene (shields, conches): park the
    # objects already built outside the scene while the part is made
    sc = bpy.context.scene.collection
    parked = list(sc.objects)
    for o in parked:
        sc.objects.unlink(o)
    before = {o.name for o in bpy.context.scene.objects}
    orig = ipk.finish

    def part_finish(name, objects=None, keep_separate=False):
        new = [o for o in _scene_meshes() if o.name not in before]
        return orig(name + "_part", objects=new)

    ipk.finish = part_finish
    try:
        ob = fn(dict(v))
    finally:
        ipk.finish = orig
        W.VIEW.clear()
        for o in parked:
            sc.objects.link(o)
    W.xform(ob, M)
    return ob


def vbounds(objs):
    """Bounds from the mesh vertices (bound_box is stale right after mesh.transform)."""
    lo = Vector((1e9, 1e9, 1e9))
    hi = Vector((-1e9, -1e9, -1e9))
    for o in objs:
        for vt in o.data.vertices:
            w = o.matrix_world @ vt.co
            lo = Vector(map(min, lo, w))
            hi = Vector(map(max, hi, w))
    return lo, hi


def rest_on(ob, z, xy=None):
    """Translate ob so its lowest point sits at z (and optionally its bbox centre at xy)."""
    lo, hi = vbounds([ob])
    dx = dy = 0.0
    if xy is not None:
        dx, dy = xy[0] - (lo.x + hi.x) / 2, xy[1] - (lo.y + hi.y) / 2
    W.xform(ob, W.tr(dx, dy, z - lo.z))
    return ob


def post(name, x, y, h, w=0.07, mat="teak", finial=True):
    ipk.box(name, (w, w, h), (x, y, 0.0), mat, bevel=0.004)
    if finial:
        W.lathe(name + "_fin", [(0.0, h), (w * 0.55, h), (w * 0.62, h + 0.02), (w * 0.45, h + 0.05),
                                (w * 0.55, h + 0.08), (w * 0.25, h + 0.11), (0.0, h + 0.13)], "brass", 16,
                loc=(x, y, 0.0))


def peg(name, x, y0, z, length, r=0.014, mat="teak"):
    """Horizontal peg from (x, y0, z) toward -Y with an upturned knob at its end."""
    W.sweep(name, [(x, y0, z), (x, y0 - length * 0.9, z), (x, y0 - length, z + 0.025)],
            [r, r * 0.95, r * 0.85], None, mat, 10, Z)
    W.gem(name + "_k", (x, y0 - length, z + 0.03), r * 1.1, "brass", 10)


# ------------------------------------------------------------------ bow stand
def bow_stand(v):
    w = "teak_dark"
    xs = (-0.50, 0.50)
    ipk.box("base", (1.30, 0.40, 0.06), (0, -0.12, 0.04), w, bevel=0.006)
    for x in xs:
        ipk.box(f"foot{x}", (0.10, 0.52, 0.05), (x, -0.12, 0.0), w, bevel=0.006)
        post(f"up{x}", x, 0.0, 1.20, 0.075, w)
        for k, z in enumerate((0.40, 0.72, 1.04)):
            peg(f"peg{x}_{k}", x, -0.035, z, 0.34, 0.016, "teak")
    ipk.box("rail", (1.10, 0.05, 0.08), (0, 0.0, 1.12), w, bevel=0.005)
    ipk.box("rail2", (1.10, 0.05, 0.06), (0, 0.0, 0.18), w, bevel=0.005)
    if v.get("loaded"):
        bows = [("IPK_Wpn_Bow_Bamboo", 0.40), ("IPK_Wpn_Bow_Vijaya", 0.72), ("IPK_Wpn_Bow_Gandiva", 1.04)]
        for name, z in bows:
            fn, bv, _ = gen_bows.BOWS[name]
            # lie flat on the pegs: length along X, back of the bow toward the viewer
            ob = place(fn, bv, W.rotm("Y", math.pi / 2))
            lo, hi = ipk.bounds([ob])
            rest_on(ob, z + 0.016, (0.0, -0.035 - 0.17))
    W.VIEW["views"] = [("front", 6, 0, None, None), ("3q", 22, 35, None, None), ("top", 89, 0, None, None)]
    return ipk.finish(v["name"])


# ------------------------------------------------------------------ spear rack
def spear_rack(v):
    w = "sal_wood"
    ipk.box("plinth", (1.50, 0.36, 0.10), (0, 0.0, 0.0), w, bevel=0.008)
    for x in (-0.72, 0.72):
        post(f"post{x}", x, 0.08, 1.36, 0.08, w)
    ipk.box("rail", (1.52, 0.07, 0.07), (0, 0.08, 1.22), w, bevel=0.006)
    slots = [("IPK_Wpn_Spear_Kunta", gen_blades.B), ("IPK_Wpn_Trishul_Battle", gen_blades.B),
             ("IPK_Wpn_Spear_Shakti", gen_blades.B), ("IPK_Wpn_Spear_Tomara", gen_blades.B),
             ("IPK_Wpn_Parashu_Soldier", gen_blades.B), ("IPK_Wpn_Spear_Kunta", gen_blades.B),
             ("IPK_Wpn_Trishul_Shiva", gen_blades.B)]
    n = len(slots)
    for k, (name, table) in enumerate(slots):
        x = -0.60 + 1.20 * k / (n - 1)
        # cup in the plinth and a notch peg pair on the rail
        W.lathe(f"cup{k}", [(0.0, 0.10), (0.030, 0.10), (0.032, 0.125), (0.024, 0.13), (0.0, 0.13)], "brass", 16,
                loc=(x, 0.0, 0.0))
        for dx in (-0.045, 0.045):
            ipk.cyl(f"np{k}{dx}", 0.009, 0.10, (x + dx, 0.06, 1.24), "teak", 10, rot=(math.pi / 2, 0, 0))
        fn, sv, _ = table[name]
        ob = place(fn, sv, W.rotm("X", math.radians(-2.5)) @ W.rotm("Z", math.radians(8 * (k % 3 - 1))))
        rest_on(ob, 0.105)
        lo, hi = ipk.bounds([ob])
        W.xform(ob, W.tr(x, 0.0, 0.0))
    W.VIEW["views"] = [("front", 6, 0, None, None), ("3q", 22, 35, None, None),
                       ("heads", 15, 20, (0, 0.04, 1.75), 1.5)]
    return ipk.finish(v["name"])


# ------------------------------------------------------------------ gada rack
def gada_rack(v):
    w = "sal_wood"
    for x in (-0.40, 0.40):
        ipk.box(f"sole{x}", (0.12, 0.70, 0.07), (x, 0.0, 0.0), w, bevel=0.008)
        for y in (-0.22, 0.22):
            post(f"p{x}{y}", x, y, 1.12, 0.07, w, finial=(y > 0))
        # cradle bars (front-back) with U notches made of two short uprights
        for z, ys in ((0.48, (0.0,)), (0.92, (-0.12, 0.12))):
            ipk.box(f"bar{x}{z}", (0.08, 0.52, 0.06), (x, 0.0, z - 0.06), w, bevel=0.006)
            for yc in ys:
                for dy in (-0.05, 0.05):
                    ipk.cyl(f"fork{x}{z}{yc}{dy}", 0.011, 0.07, (x, yc + dy, z - 0.005), "teak", 10)
    ipk.box("stretcher", (0.88, 0.06, 0.06), (0, 0.22, 0.20), w, bevel=0.006)
    ipk.box("stretcher2", (0.88, 0.06, 0.06), (0, -0.22, 0.20), w, bevel=0.006)
    loads = [("IPK_Wpn_Gada_Bhima", 0.48, 0.0), ("IPK_Wpn_Gada_Duryodhana", 0.92, -0.12),
             ("IPK_Wpn_Gada_Bronze", 0.92, 0.12)]
    for name, z, y in loads:
        fn, gv, _ = gen_gadas.G[name]
        ob = place(fn, gv, W.rotm("Y", math.pi / 2))   # head toward -X? (+Z -> -X) then shift
        # the shaft axis is now along X at y=0,z=0; put it in the cradles
        r_sh = gv.get("r_shaft", 0.03) * 1.12
        mid = (gv["shaft_top"] - 0.20) / 2          # centre of the pommel-to-head span
        W.xform(ob, W.tr(-mid, y, z + 0.03 + r_sh))
    W.VIEW["views"] = [("front", 6, 0, None, None), ("3q", 22, 35, None, None), ("top", 89, 0, None, None)]
    return ipk.finish(v["name"])


# ------------------------------------------------------------------ swords and shields stand
def sword_stand(v):
    w = "teak_dark"
    ipk.box("base", (1.10, 0.36, 0.06), (0, 0.0, 0.0), w, bevel=0.008)
    for x in (-0.42, 0.42):
        post(f"up{x}", x, 0.06, 1.18, 0.07, w)
        for k, z in enumerate((0.64, 0.82, 1.00)):
            peg(f"peg{x}{k}", x, 0.02, z, 0.13, 0.011, "teak")
    ipk.box("back", (0.84, 0.03, 0.80), (0, 0.075, 0.30), w, bevel=0.004)
    swords = [("IPK_Wpn_Khadga_Straight", 0.64), ("IPK_Wpn_Khadga_Royal", 0.82), ("IPK_Wpn_Khadga_Curved", 1.00)]
    for name, z in swords:
        fn, sv, _ = gen_blades.B[name]
        ob = place(fn, sv, W.rotm("Y", math.pi / 2))     # blade along +X, face to the viewer, edge down
        rest_on(ob, z + 0.011, (0.0, -0.045))
    # two dhal shields leaning against the base, faces to the viewer
    for k, (name, x) in enumerate((("IPK_Wpn_Dhal_Bronze", -0.30), ("IPK_Wpn_Dhal_Hide", 0.30))):
        fn, dv, _ = gen_discs.D[name]
        ob = place(fn, dv, W.rotm("X", math.radians(-14)))
        rest_on(ob, 0.0, (x, -0.30))
    W.VIEW["views"] = [("front", 6, 0, None, None), ("3q", 22, 35, None, None), ("top", 89, 0, None, None)]
    return ipk.finish(v["name"])


# ------------------------------------------------------------------ arrows
def arrow_bundle(v):
    rng = random.Random(v.get("seed", 5))
    av = dict(shaft="reed", feather="feather_gry", metal="iron", head="barbed", L=0.86)
    pos = [(0.0, 0.0)]
    for ring, cnt in ((1, 6), (2, 12), (3, 18)):
        for i in range(cnt):
            a = 2 * math.pi * i / cnt
            pos.append((ring * 0.0098 * math.cos(a), ring * 0.0098 * math.sin(a)))
    pos = pos[:v.get("n", 30)]
    kinds = ["barbed", "needle", "barbed", "crescent", "leaf"]
    for k, (py, pz) in enumerate(pos):
        before = {o.name for o in bpy.context.scene.objects}
        gen_arrows.arrow_parts(dict(av, head=kinds[k % len(kinds)]), tag=f"_{k}_")
        new = [o for o in _scene_meshes() if o.name not in before]
        M = W.tr(rng.uniform(-0.015, 0.015), py, pz) @ W.rotm("Y", math.pi / 2) @ W.rotm("Z", rng.uniform(0, 6.3))
        for o in new:
            W.xform(o, M)
    for x in (0.25, 0.48, 0.70):
        t = ipk.torus(f"cord{x}", 0.040, 0.0045, (0, 0, 0), "rope", 28, 6)
        W.xform(t, W.tr(x, 0, 0) @ W.rotm("Y", math.pi / 2))
    objs = _scene_meshes()
    lo, hi = vbounds(objs)
    for o in objs:
        W.xform(o, W.tr(-(lo.x + hi.x) / 2, 0, -lo.z))
    W.VIEW["views"] = [("front", 6, 0, None, None), ("3q", 25, 35, None, None),
                       ("heads", 20, 60, (0.40, 0, 0.04), 0.25)]
    return ipk.finish(v["name"])


def spent_arrows(v):
    """Arrows stuck in the ground at battle angles, some snapped (no fletching, splintered top)."""
    rng = random.Random(v.get("seed", 11))
    n = v.get("n", 14)
    feathers = ["feather_gry", "feather_wht", "feather_blk", "feather_red"]
    for k in range(n):
        before = {o.name for o in bpy.context.scene.objects}
        broken = rng.random() < 0.35
        av = dict(shaft="reed", feather=rng.choice(feathers), metal="iron",
                  head=rng.choice(["barbed", "needle", "crescent", "leaf"]), L=0.86)
        gen_arrows.arrow_parts(av, tag=f"_{k}_")
        new = [o for o in _scene_meshes() if o.name not in before]
        if broken:
            keep = []
            for o in new:
                if o.name.startswith(("fl", "nock", "nh", "w_")) or o.name.startswith("w" + f"_{k}_"):
                    bpy.data.objects.remove(o)
                else:
                    keep.append(o)
            new = keep
            cut = rng.uniform(0.25, 0.5)      # snapped point along the shaft (from the nock end)
            for o in list(new):
                if o.name.startswith("shaft"):
                    bpy.data.objects.remove(o)
                    new.remove(o)
            new.append(W.rod(f"bshaft{k}", cut, 0.84, gen_arrows.SHAFT_R, "reed", 8))
            sp = W.lathe(f"splinter{k}", [(0.0, cut + 0.02), (0.0045, cut + 0.01), (0.0040, cut),
                                          (0.0015, cut - 0.012), (0.0, cut - 0.020)], "reed", 6)
            new.append(sp)
            # hide the shaft below the snap inside the ground by sinking more
            depth = 0.86 - cut
        else:
            depth = 0.86
        # flip so the head points down, tilt, sink the head into the ground
        tilt = math.radians(rng.uniform(12, 42))
        az = rng.uniform(0, 2 * math.pi)
        sink = rng.uniform(0.15, 0.30)
        x, y = rng.uniform(-0.7, 0.7), rng.uniform(-0.7, 0.7)
        M = (W.tr(x, y, 0.0) @ W.rotm("Z", az) @ W.rotm("X", tilt) @ W.rotm("X", math.pi) @
             W.tr(0, 0, -(0.86 + 0.03) + sink + (0.86 - depth) * 0.0))
        for o in new:
            W.xform(o, M)
        if broken:
            # snapped arrows: drop the remaining stub so it is mostly a short shaft above the ground
            lo, hi = vbounds(new)
            drop = (hi.z - lo.z) * 0.0
            for o in new:
                W.xform(o, W.tr(0, 0, -drop))
    # trim: anything below the ground is hidden; add small earth mounds at the entry points
    W.VIEW["views"] = [("front", 12, 0, None, None), ("3q", 30, 35, None, None), ("top", 89, 0, None, None)]
    ob = ipk.finish(v["name"])
    _clip_below_ground(ob)
    return ob


def _clip_below_ground(ob, z=0.0):
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=(0, 0, z), plane_no=(0, 0, 1), clear_inner=True)
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    bpy.context.view_layer.update()


# ------------------------------------------------------------------ conch stands
def conch_kurma(v):
    fn, cv, _ = gen_conches.CONCHES[v["conch"]]
    conch = place(fn, cv, W.Matrix.Identity(4))
    m = v.get("metal", "brass")
    # tortoise: domed shell with a scalloped rim, four feet, head toward -Y
    W.lathe_mod("k_shell", [(0.0, 0.034), (0.085, 0.034), (0.092, 0.042), (0.086, 0.056), (0.070, 0.072),
                            (0.045, 0.084), (0.0, 0.089)], m, 40,
                mod=lambda a, z: 1 + 0.04 * math.cos(10 * a) * (z < 0.05))
    kshell = bpy.data.objects["k_shell"]
    W.xform(kshell, W.Matrix.Diagonal((1.15, 0.92, 1.0, 1.0)))
    for k, (x, y) in enumerate(((0.07, -0.05), (-0.07, -0.05), (0.07, 0.05), (-0.07, 0.05))):
        W.lathe(f"foot{k}", [(0.0, 0.0), (0.016, 0.0), (0.018, 0.012), (0.014, 0.036), (0.0, 0.04)], m, 12,
                loc=(x, y, 0.0))
    W.csweep("neck", [(0, -0.07, 0.045), (0, -0.10, 0.05), (0, -0.12, 0.058)], [(0.016, 0.014), (0.014, 0.013),
                                                                               (0.013, 0.012)], m, 10, 4, X)
    W.gem("head", (0, -0.128, 0.060), 0.020, m, 14, (0.85, 1.2, 0.8))
    for sx in (-0.008, 0.008):
        W.gem(f"eye{sx}", (sx, -0.142, 0.068), 0.0035, "lacquer_blk", 8)
    W.lathe("tail", [(0.0, 0.0), (0.006, 0.0), (0.0, 0.025)], m, 8, loc=(0, 0.080, 0.042),
            rot=(-math.radians(80), 0, 0))
    # cradle pads on the shell for the conch
    W.band("cradle", 0.092, 0.035, 0.012, m, 24, bead=0.002)
    rest_on(conch, 0.088, (0.0, 0.0))
    W.VIEW["views"] = [("front", 8, 0, None, None), ("3q", 28, 35, None, None), ("side", 8, 90, None, None)]
    return ipk.finish(v["name"])


def conch_cushion(v):
    fn, cv, _ = gen_conches.CONCHES[v["conch"]]
    conch = place(fn, cv, W.Matrix.Identity(4))
    # brass plate (thali) on a short foot, red silk cushion with gold piping and corner tassels
    W.lathe("plate", [(0.0, 0.0), (0.06, 0.0), (0.065, 0.012), (0.05, 0.02), (0.15, 0.026), (0.165, 0.036),
                      (0.168, 0.042), (0.155, 0.040), (0.0, 0.030)], "brass", 48)
    cw, cd, ch = 0.20, 0.13, 0.045
    cush = ipk.box("cushion", (cw, cd, ch), (0, 0, 0.030), v.get("silk", "silk_red"), bevel=0.016)
    ipk.smooth(cush, 60)
    hx, hy = cw / 2, cd / 2
    pip = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy), (-hx, -hy)]
    zc = 0.030 + ch * 0.5
    W.sweep("piping", [(x, y, zc) for x, y in pip], 0.0035, None, "gold", 6, Z, cap=False)
    for k, (x, y) in enumerate(pip[:4]):
        W.lathe(f"tas{k}", [(0.0, -0.025), (0.006, -0.024), (0.004, -0.004), (0.006, 0.0), (0.0, 0.004)], "gold",
                10, loc=(x, y, zc))
    rest_on(conch, 0.030 + ch * 0.80, (0.0, 0.0))
    W.VIEW["views"] = [("front", 8, 0, None, None), ("3q", 28, 35, None, None), ("side", 8, 90, None, None)]
    return ipk.finish(v["name"])


# ------------------------------------------------------------------ chariot quivers
def _frustum(name, z0, z1, w0, d0, w1, d1, mat, open_top=None):
    """Tapered box from (w0 x d0) at z0 to (w1 x d1) at z1. open_top=(inset, depth) makes a
    recessed well in the top."""
    import bmesh
    bm = bmesh.new()

    def ring(z, w, d):
        return [bm.verts.new((sx * w / 2, sy * d / 2, z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    A = ring(z0, w0, d0)
    B = ring(z1, w1, d1)
    bm.faces.new(list(reversed(A)))
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((A[i], A[j], B[j], B[i]))
    if open_top:
        ins, dep = open_top
        C = ring(z1, w1 - 2 * ins, d1 - 2 * ins)
        D = ring(z1 - dep, w1 - 2 * ins - 0.004, d1 - 2 * ins - 0.004)
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((B[i], B[j], C[j], C[i]))
            bm.faces.new((C[i], C[j], D[j], D[i]))
        bm.faces.new(D)
    else:
        bm.faces.new(B)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return ipk.obj_from_bm(name, bm, mat)


def chariot_quiver(v):
    rng = random.Random(v.get("seed", 3))
    H, w0, d0, w1, d1 = 0.82, 0.20, 0.12, 0.27, 0.16
    body, trim = v["body"], v["trim"]

    def wd(z):
        t = z / H
        return w0 + (w1 - w0) * t, d0 + (d1 - d0) * t
    b = _frustum("body", 0.0, H, w0, d0, w1, d1, body, open_top=(0.012, 0.07))
    md = b.modifiers.new("bev", "BEVEL")
    md.width = 0.004
    md.segments = 2
    md.limit_method = "ANGLE"
    # foot and rim mouldings, bands
    _frustum("foot", -0.0, 0.035, w0 + 0.016, d0 + 0.016, w0 + 0.012, d0 + 0.012, trim)
    for z in v.get("bands", (0.20, 0.50)):
        w, d = wd(z)
        _frustum(f"band{z}", z - 0.014, z + 0.014, w + 0.008, d + 0.008, w + 0.009, d + 0.009, trim)
    w, d = wd(H)
    _frustum("rim", H - 0.03, H + 0.004, w + 0.010, d + 0.010, w + 0.014, d + 0.014, trim, open_top=(0.017, 0.03))
    # corner straps
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        pts = [(sx * (w0 / 2 + 0.002), sy * (d0 / 2 + 0.002), 0.03), (sx * (w1 / 2 + 0.002), sy * (d1 / 2 + 0.002), H - 0.03)]
        W.sweep(f"strap{sx}{sy}", pts, 0.006, 0.006, trim, 4, Z, smooth=False)
    # front ornament
    zf = 0.36
    w, d = wd(zf)
    if v.get("sun"):
        import gen_bows
        gen_bows._sun_disc("sun", 0.045, 0.006, "gold", 16, 0.45, (0, -d / 2 - 0.004, zf))
    else:
        W.lathe_mod("lotus", [(0.0, 0.0), (0.045, 0.0), (0.05, 0.004), (0.03, 0.009), (0.0, 0.011)], trim, 32,
                    mod=lambda a, z: 1 + 0.18 * max(0.0, math.cos(8 * a)) ** 2)
        lot = bpy.data.objects["lotus"]
        W.xform(lot, W.tr(0, -d / 2 - 0.002, zf) @ W.rotm("X", math.pi / 2))
    if v.get("gems"):
        for k, x in enumerate((-0.07, 0.07)):
            W.gem(f"g{k}", (x, -wd(0.62)[1] / 2 - 0.004, 0.62), 0.008, v["gems"], 10, (1, 0.6, 1))
    # mounting lugs on the back (+Y) for the chariot side rail
    for z in (0.18, 0.62):
        w, d = wd(z)
        ipk.box(f"lug{z}", (0.10, 0.03, 0.05), (0, d / 2 + 0.012, z - 0.025), "iron", bevel=0.004)
        t = ipk.torus(f"ring{z}", 0.022, 0.005, (0, 0, 0), "iron", 16, 6)
        W.xform(t, W.tr(0, d / 2 + 0.035, z) @ W.rotm("Y", math.pi / 2))
    # arrows: nock end up, standing in the well
    av = v["arrow"]
    n = v.get("n", 24)
    cols, rows_ = 6, 4
    k = 0
    for i in range(cols):
        for j in range(rows_):
            if k >= n:
                break
            x = (-0.5 + (i + 0.5) / cols) * (w1 - 0.05) + rng.uniform(-0.006, 0.006)
            y = (-0.5 + (j + 0.5) / rows_) * (d1 - 0.05) + rng.uniform(-0.006, 0.006)
            before = {o.name for o in bpy.context.scene.objects}
            gen_arrows.arrow_parts(av, tag=f"_{k}_", L=av.get("L", 0.86), show_from=0.30)
            new = [o for o in _scene_meshes() if o.name not in before]
            top = H + rng.uniform(0.14, 0.24)
            M = W.tr(x, y, top) @ W.rotm("Z", rng.uniform(0, 6.28)) @ W.rotm("X", math.pi) @ \
                W.rotm("Y", (x / w1) * 0.10) @ W.rotm("X", (y / d1) * 0.10)
            for o in new:
                W.xform(o, M)
            k += 1
    W.VIEW["views"] = [("front", 6, 0, None, None), ("3q", 25, 35, None, None),
                       ("top", 45, 20, (0, 0, H + 0.1), 0.45)]
    return ipk.finish(v["name"])


B = {
    "IPK_Wpn_Stand_Bow": (bow_stand, dict(name="IPK_Wpn_Stand_Bow", loaded=True),
        "Teak bow stand, 1.3 m wide x 1.33 m, three peg pairs holding the bamboo bow, Vijaya and Gandiva "
        "lying flat. Armoury / camp-tent dressing."),
    "IPK_Wpn_Stand_Bow_Empty": (bow_stand, dict(name="IPK_Wpn_Stand_Bow_Empty"),
        "The same teak bow stand without bows (pegs at 0.40, 0.72 and 1.04 m) for loading bows in the scene."),
    "IPK_Wpn_Rack_Spears": (spear_rack, dict(name="IPK_Wpn_Rack_Spears"),
        "Sal-wood spear rack, 1.5 m wide: brass cups in the plinth and a notched top rail holding two "
        "kuntas, shakti, tomara, a battle trishul, Shiva's trishul and a parashu upright."),
    "IPK_Wpn_Rack_Gada": (gada_rack, dict(name="IPK_Wpn_Rack_Gada"),
        "Heavy sal-wood gada rack: Bhima's gada on the low cradles, Duryodhana's and a bronze gada on "
        "the upper ones. Akhara / armoury dressing."),
    "IPK_Wpn_Stand_Swords": (sword_stand, dict(name="IPK_Wpn_Stand_Swords"),
        "Teak sword stand with backboard: straight, royal and curved khadgas on pegs, a bronze and a hide "
        "dhal leaning against the base."),
    "IPK_Wpn_Arrow_Bundle": (arrow_bundle, dict(name="IPK_Wpn_Arrow_Bundle", n=30),
        "Supply bundle of 30 arrows (mixed heads) lying on the ground, tied with three rope bands. "
        "Chariot / supply-cart dressing."),
    "IPK_Wpn_Arrows_Spent": (spent_arrows, dict(name="IPK_Wpn_Arrows_Spent", n=14),
        "Kurukshetra ground dressing: 14 spent arrows stuck in the earth at battle angles over 1.5 m, a "
        "third of them snapped. Geometry is clipped at Z=0 (place on terrain)."),
    "IPK_Shankha_Stand_Kurma": (conch_kurma, dict(name="IPK_Shankha_Stand_Kurma", conch="IPK_Shankha_Temple"),
        "Temple conch resting on a brass kurma (tortoise) stand. Shrine / puja dressing."),
    "IPK_Shankha_Stand_Cushion": (conch_cushion, dict(name="IPK_Shankha_Stand_Cushion",
                                                      conch="IPK_Shankha_Dakshinavarti"),
        "Gold-mounted dakshinavarti conch on a red silk cushion on a brass plate. Treasury / coronation "
        "and court dressing."),
    "IPK_Wpn_Quiver_Chariot_Teak": (chariot_quiver, dict(
        name="IPK_Wpn_Quiver_Chariot_Teak", body="teak", trim="brass", gems=None, n=24,
        arrow=dict(feather="feather_gry", shaft="reed")),
        "Chariot quiver (ratha tuna), 1.0 m with arrows: tapered teak box with brass straps, bands and lotus "
        "boss, iron mounting lugs and rings on the back (+Y), 24 arrows. Upright, base on Z=0; tilt and "
        "bolt it to the chariot side in the ratha set."),
    "IPK_Wpn_Quiver_Chariot_Sun": (chariot_quiver, dict(
        name="IPK_Wpn_Quiver_Chariot_Sun", body="lacquer_blk", trim="gold", sun=True, gems="ruby", n=24,
        bands=(0.14, 0.50, 0.68), arrow=dict(feather="feather_red", shaft="reed", wrap="gold", nock="gold")),
        "Karna's chariot quiver: black-enamel box with gold straps and bands, rayed gold sun on the front, "
        "rubies, 24 red-fletched arrows."),
}

if __name__ == "__main__":
    ipk.run_cli(B, HERE)
