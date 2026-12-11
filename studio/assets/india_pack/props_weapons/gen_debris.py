"""Battle aftermath pieces made from this folder's weapons: a snapped bow lying on the ground with
its string cut, a snapped kunta lance, and a Kurukshetra debris patch (dropped shields, sword,
gada, snapped spear and bow, scattered arrows).

All pieces lie on Z=0. Run: python3 gen_debris.py [out_dir] [--only A,B] [--no-render]
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wlib as W  # noqa: E402
from wlib import ipk, Vector, Z  # noqa: E402
import bmesh  # noqa: E402
import gen_bows  # noqa: E402
import gen_gadas  # noqa: E402
import gen_blades  # noqa: E402
import gen_arrows  # noqa: E402
import gen_discs  # noqa: E402
from gen_dressing import place, rest_on, vbounds, _scene_meshes  # noqa: E402

bpy = ipk.bpy


def strip_material(ob, names):
    """Delete the faces that use any material whose name is in names (e.g. the bowstring)."""
    idx = {i for i, s in enumerate(ob.material_slots) if s.material and s.material.name in names}
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in idx], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()


def snap(ob, co, no, gap=0.0):
    """Split ob at the plane (co, no) into two objects (the + side and the - side), with a jagged
    splintered rim left open. Returns (plus, minus)."""
    other = ob.copy()
    other.data = ob.data.copy()
    bpy.context.scene.collection.objects.link(other)
    for o, keep_plus in ((ob, True), (other, False)):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        res = bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-6, plane_co=co, plane_no=no,
                                     clear_inner=keep_plus, clear_outer=not keep_plus)
        # splinter the cut: push the new rim vertices along the normal by a random amount
        rng = random.Random(len(bm.verts))
        n = Vector(no).normalized() * (1 if keep_plus else -1)
        for v in [g for g in res["geom_cut"] if isinstance(g, bmesh.types.BMVert)]:
            v.co += n * rng.uniform(0.0, 0.025)
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()
    return ob, other


def lie(ob, M, xy, z=0.0):
    W.xform(ob, M)
    rest_on(ob, z, xy)
    return ob


# ------------------------------------------------------------------ broken bow
def broken_bow(v):
    fn, bv, _ = gen_bows.BOWS[v["bow"]]
    bow = place(fn, bv, W.Matrix.Identity(4))
    strip_material(bow, {"M_bowstring", "M_rope"})
    a, b = snap(bow, (0, 0, v.get("cut", 0.28)), (0.15, 0.0, 1.0))
    # both pieces lie flat (bow plane horizontal), apart, at different angles
    lie(a, W.rotm("Z", math.radians(v.get("rot_a", -12))) @ W.rotm("Y", math.pi / 2), (0.35, -0.18))
    lie(b, W.rotm("Z", math.radians(v.get("rot_b", 150))) @ W.rotm("Y", -math.pi / 2), (-0.50, 0.30))
    objs = _scene_meshes()
    lo, hi = vbounds(objs)
    for o in objs:
        W.xform(o, W.tr(-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z))
    W.VIEW["views"] = [("top", 89, 0, None, None), ("3q", 30, 35, None, None), ("front", 10, 0, None, None)]
    return ipk.finish(v["name"])


# ------------------------------------------------------------------ snapped lance
def broken_spear(v):
    fn, sv, _ = gen_blades.B[v["spear"]]
    sp = place(fn, sv, W.Matrix.Identity(4))
    a, b = snap(sp, (0, 0, v.get("cut", 0.55)), (0.25, 0.1, 1.0))
    lie(a, W.rotm("Y", math.pi / 2) @ W.rotm("Z", 0.4), (0.45, 0.05))     # head piece
    lie(b, W.rotm("Y", math.pi / 2) @ W.rotm("Z", -0.3), (-0.55, -0.05))  # butt piece
    W.xform(a, W.rotm("Z", math.radians(18)))
    W.xform(b, W.rotm("Z", math.radians(-9)))
    objs = _scene_meshes()
    lo, hi = vbounds(objs)
    for o in objs:
        W.xform(o, W.tr(-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z))
    W.VIEW["views"] = [("top", 89, 0, None, None), ("3q", 30, 35, None, None), ("break", 35, 30, None, None)]
    return ipk.finish(v["name"])


# ------------------------------------------------------------------ debris patch
def debris(v):
    rng = random.Random(v.get("seed", 7))
    parts = []
    # shields: one face-up, one face-down, one tilted against the gada
    fn, dv, _ = gen_discs.D["IPK_Wpn_Dhal_Hide"]
    parts.append(lie(place(fn, dv, W.Matrix.Identity(4)), W.rotm("X", -math.pi / 2 + 0.05), (-0.75, 0.35)))
    fn, dv, _ = gen_discs.D["IPK_Wpn_Dhal_Bronze"]
    parts.append(lie(place(fn, dv, W.Matrix.Identity(4)), W.rotm("X", math.pi / 2 + 0.08), (0.55, 0.62)))
    # gada lying across
    fn, gv, _ = gen_gadas.G["IPK_Wpn_Gada_Bronze"]
    parts.append(lie(place(fn, gv, W.Matrix.Identity(4)),
                     W.rotm("Z", math.radians(-25)) @ W.rotm("Y", math.pi / 2), (0.25, -0.35)))
    # sword lying flat
    fn, sv, _ = gen_blades.B["IPK_Wpn_Khadga_Straight"]
    parts.append(lie(place(fn, sv, W.Matrix.Identity(4)),
                     W.rotm("Z", math.radians(35)) @ W.rotm("X", math.pi / 2), (-0.55, -0.45)))
    # snapped spear
    fn, sv, _ = gen_blades.B["IPK_Wpn_Spear_Tomara"]
    sp = place(fn, sv, W.Matrix.Identity(4))
    a, b = snap(sp, (0, 0, 0.35), (0.2, 0.0, 1.0))
    parts.append(lie(a, W.rotm("Z", math.radians(80)) @ W.rotm("Y", math.pi / 2), (1.05, -0.15)))
    parts.append(lie(b, W.rotm("Z", math.radians(110)) @ W.rotm("Y", math.pi / 2), (1.15, 0.25)))
    # snapped bamboo bow, string cut
    fn, bv, _ = gen_bows.BOWS["IPK_Wpn_Bow_Bamboo"]
    bow = place(fn, bv, W.Matrix.Identity(4))
    strip_material(bow, {"M_bowstring", "M_rope"})
    a, b = snap(bow, (0, 0, -0.15), (0.1, 0.0, 1.0))
    parts.append(lie(a, W.rotm("Z", math.radians(-60)) @ W.rotm("Y", math.pi / 2), (-0.15, 0.55)))
    parts.append(lie(b, W.rotm("Z", math.radians(-20)) @ W.rotm("Y", -math.pi / 2), (-1.05, -0.05)))
    # scattered arrows lying on the ground (some snapped)
    for k in range(v.get("arrows", 9)):
        before = {o.name for o in bpy.context.scene.objects}
        av = dict(shaft="reed", feather=rng.choice(["feather_gry", "feather_wht", "feather_red"]), metal="iron",
                  head=rng.choice(["barbed", "needle", "crescent"]), L=0.86)
        gen_arrows.arrow_parts(av, tag=f"_{k}_")
        new = [o for o in _scene_meshes() if o.name not in before]
        bpy.ops.object.select_all(action="DESELECT")
        for o in new:
            o.select_set(True)
        bpy.context.view_layer.objects.active = new[0]
        bpy.ops.object.join()
        ar = bpy.context.view_layer.objects.active
        M = W.rotm("Z", rng.uniform(0, 2 * math.pi)) @ W.rotm("Y", math.pi / 2 + rng.uniform(-0.03, 0.03))
        if rng.random() < 0.4:
            h, t = snap(ar, (0, 0, rng.uniform(0.3, 0.6)), (0.1, 0.0, 1.0))
            lie(h, M, (rng.uniform(-1.2, 1.2), rng.uniform(-0.8, 0.8)))
            lie(t, W.rotm("Z", rng.uniform(-1, 1)) @ M, (rng.uniform(-1.2, 1.2), rng.uniform(-0.8, 0.8)))
        else:
            lie(ar, M, (rng.uniform(-1.2, 1.2), rng.uniform(-0.8, 0.8)))
    W.VIEW["views"] = [("top", 89, 0, None, None), ("3q", 30, 35, None, None), ("low", 12, 20, None, None)]
    return ipk.finish(v["name"])


# ------------------------------------------------------------------ sharashayya (Bhishma's bed of arrows)
def _lowpoly_arrow(bm, M, L, mats, rng):
    """A cheap arrow into an existing bmesh: hexagonal shaft, 4-sided head, three flat vanes.
    Local frame: nock at z=0, head at z=L. mats = (shaft, head, feather) material indices."""
    r = 0.0045
    ring = lambda z, rr, n=6: [M @ Vector((rr * math.cos(2 * math.pi * i / n), rr * math.sin(2 * math.pi * i / n), z))
                               for i in range(n)]
    a = [bm.verts.new(p) for p in ring(0.0, r)]
    b = [bm.verts.new(p) for p in ring(L - 0.03, r)]
    for i in range(6):
        j = (i + 1) % 6
        f = bm.faces.new((a[i], a[j], b[j], b[i]))
        f.material_index = mats[0]
    f = bm.faces.new(list(reversed(a)))
    f.material_index = mats[0]
    # head: square pyramid from the shaft end
    base = [bm.verts.new(p) for p in ring(L - 0.035, 0.010, 4)]
    tip = bm.verts.new(M @ Vector((0, 0, L + 0.05)))
    for i in range(4):
        f = bm.faces.new((base[i], base[(i + 1) % 4], tip))
        f.material_index = mats[1]
    f = bm.faces.new(list(reversed(base)))
    f.material_index = mats[1]
    # three vanes (double-sided quads)
    for k in range(3):
        ang = 2 * math.pi * k / 3 + rng.uniform(-0.1, 0.1)
        d = Vector((math.cos(ang), math.sin(ang), 0))
        h = 0.014
        q = [M @ (d * r + Vector((0, 0, 0.04))), M @ (d * (r + h) + Vector((0, 0, 0.07))),
             M @ (d * (r + h) + Vector((0, 0, 0.17))), M @ (d * r + Vector((0, 0, 0.20)))]
        vv = [bm.verts.new(p) for p in q]
        f = bm.faces.new(vv)
        f.material_index = mats[2]


def sharashayya(v):
    rng = random.Random(v.get("seed", 21))
    bm = bmesh.new()
    mats = ["reed", "iron", "feather_wht", "feather_gry", "gold", "lacquer_blk"]
    Lb, Wb, Hb = v.get("length", 1.9), v.get("width", 0.62), v.get("height", 0.62)
    n = v.get("n", 120)
    for k in range(n):
        x = rng.uniform(-Lb / 2, Lb / 2)
        y = rng.uniform(-Wb / 2, Wb / 2)
        # the top of the bed sags a little toward the middle and rises at the head end (+X)
        top = Hb - 0.05 * math.cos(math.pi * x / Lb) + 0.04 * max(0.0, x / (Lb / 2)) + rng.uniform(-0.03, 0.03)
        tilt = math.radians(rng.uniform(4, 22))
        az = rng.uniform(0, 2 * math.pi)
        L = 0.86
        sink = L - top / math.cos(tilt)       # how much of the arrow is in the ground
        golden = rng.random() < 0.18          # Arjuna's gold-banded arrows among the plain ones
        M = (W.tr(x, y, 0.0) @ W.rotm("Z", az) @ W.rotm("X", tilt) @ W.rotm("X", math.pi) @
             W.tr(0, 0, -L + sink))
        # flip: the head goes into the earth, the fletched end is up
        _lowpoly_arrow(bm, M, L, (5 if golden else 0, 1, 2 if rng.random() < 0.6 else 3), rng)
    # Arjuna's pillow: three arrows shot into the ground under the head end, steeper and higher
    for k, (dy, az) in enumerate(((-0.10, 0.4), (0.0, 0.0), (0.10, -0.4))):
        M = (W.tr(Lb / 2 + 0.10, dy, 0.0) @ W.rotm("Z", az) @ W.rotm("Y", math.radians(-14)) @
             W.rotm("X", math.pi) @ W.tr(0, 0, -0.86 + 0.08))
        _lowpoly_arrow(bm, M, 0.86, (4, 1, 2), rng)
    me_ob = ipk.obj_from_bm("bed", bm, mats[0])
    for m in mats[1:]:
        me_ob.data.materials.append(ipk.mat(m))
    W.VIEW["views"] = [("front", 8, 0, None, None), ("3q", 30, 35, None, None), ("top", 89, 0, None, None)]
    ob = ipk.finish(v["name"])
    from gen_dressing import _clip_below_ground
    _clip_below_ground(ob)
    return ob


B = {
    "IPK_Wpn_Bow_Composite_Broken": (broken_bow, dict(name="IPK_Wpn_Bow_Composite_Broken",
                                                      bow="IPK_Wpn_Bow_Composite", cut=0.28),
        "Red-lacquer composite bow snapped in two, string cut and curled, lying on the ground. For the "
        "bow-cutting beats of the duel and for aftermath shots."),
    "IPK_Wpn_Bow_Vijaya_Broken": (broken_bow, dict(name="IPK_Wpn_Bow_Vijaya_Broken", bow="IPK_Wpn_Bow_Vijaya",
                                                   cut=-0.35),
        "Black-and-gold bow (Vijaya build) snapped below the grip, string cut, lying on the ground. "
        "Use only where the story calls for a royal bow broken."),
    "IPK_Wpn_Spear_Kunta_Broken": (broken_spear, dict(name="IPK_Wpn_Spear_Kunta_Broken",
                                                      spear="IPK_Wpn_Spear_Kunta", cut=0.55),
        "Kunta lance snapped in two with a splintered break, both pieces lying on the ground."),
    "IPK_Wpn_Debris_Kurukshetra": (debris, dict(name="IPK_Wpn_Debris_Kurukshetra", arrows=6),
        "Kurukshetra aftermath patch, about 2.6 x 1.8 m: a hide dhal face-up and a bronze dhal face-down, a "
        "dropped bronze gada and khadga, a snapped tomara and bamboo bow, six arrows (some snapped)."),
    "IPK_Wpn_Sharashayya": (sharashayya, dict(name="IPK_Wpn_Sharashayya", n=170),
        "Bhishma's sharashayya (bed of arrows), 1.9 x 0.6 m: 170 low-poly arrows driven into the ground, "
        "fletched ends up forming a bed about 0.6 m high, with Arjuna's pillow of three gold-banded arrows "
        "at the head end (+X). No figure; clipped at Z=0."),
}

if __name__ == "__main__":
    ipk.run_cli(B, HERE)
