"""Helpers for the props_vehicles generators (chariots, palanquins, regalia, targets).

Builds on studio/assets/india_pack/lib/ipk.py (read-only import). Everything here is our own
procedural design. Metres, Z up, base on Z=0, front toward -Y.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import ipk  # noqa: E402
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

# extra palette entries used by this folder
ipk.PALETTE.setdefault("enamel_blk", ((0.020, 0.017, 0.014), 0.22, 0.0))   # glossy black enamel #14110E
ipk.PALETTE.setdefault("gold_dark", ((0.62, 0.38, 0.09), 0.40, 1.0))      # recessed / aged gold
ipk.PALETTE.setdefault("fringe_gold", ((0.95, 0.66, 0.22), 0.45, 1.0))
ipk.PALETTE.setdefault("silk_green_deep", ((0.035, 0.16, 0.085), 0.50, 0.0))   # Arjuna green #1F5A3C as rendered
ipk.PALETTE.setdefault("silk_saffron_deep", ((0.80, 0.29, 0.030), 0.50, 0.0))  # Karna saffron #E9982A as rendered
ipk.PALETTE.setdefault("lacquer_green", ((0.020, 0.085, 0.045), 0.30, 0.0))    # deep green lacquer panels
ipk.PALETTE.setdefault("silver_steel", ((0.72, 0.74, 0.76), 0.28, 1.0))      # Arjuna's silver-steel
ipk.PALETTE.setdefault("silk_cream", ((0.90, 0.82, 0.64), 0.60, 0.0))
ipk.PALETTE.setdefault("silk_pink", ((0.75, 0.22, 0.30), 0.55, 0.0))
ipk.PALETTE.setdefault("yak_hair", ((0.93, 0.92, 0.88), 0.85, 0.0))
ipk.PALETTE.setdefault("hide", ((0.72, 0.60, 0.44), 0.75, 0.0))           # stretched drum skin
ipk.PALETTE.setdefault("wicker", ((0.40, 0.28, 0.13), 0.90, 0.0))
ipk.PALETTE.setdefault("bark", ((0.24, 0.17, 0.11), 0.95, 0.0))
ipk.PALETTE.setdefault("fish_paint", ((0.62, 0.30, 0.07), 0.45, 0.0))   # painted wooden fish

ROUND = ("gold", "gold_dark", "brass", "bronze", "copper", "silver", "iron", "fringe_gold")


def rot_to(direction):
    """Euler that turns +Z onto direction."""
    d = Vector(direction).normalized()
    return Vector((0, 0, 1)).rotation_difference(d).to_euler()


def rod(name, a, b, r, material="teak", segs=10, r2=None):
    """Cylinder between two points."""
    a, b = Vector(a), Vector(b)
    ob = ipk.cyl(name, r, (b - a).length, material=material, segs=segs, r2=r2)
    ob.location = a
    ob.rotation_euler = rot_to(b - a)
    return ob


def slab(name, pts, z0, thick, material="teak"):
    """Extrude a closed XY outline (counter-clockwise) upward from z0 by thick."""
    bm = bmesh.new()
    lo = [bm.verts.new((x, y, z0)) for x, y in pts]
    hi = [bm.verts.new((x, y, z0 + thick)) for x, y in pts]
    bm.faces.new(list(reversed(lo)))
    bm.faces.new(hi)
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return ipk.obj_from_bm(name, bm, material)


def panel_between(name, a, b, z0, z1, t, material):
    """Thin vertical panel from XY point a to b, between heights z0 and z1."""
    a, b = Vector((a[0], a[1], 0)), Vector((b[0], b[1], 0))
    L = (b - a).length
    ob = ipk.box(name, (L, t, z1 - z0), material=material)
    m = (a + b) / 2
    ob.location = (m.x, m.y, z0)
    ob.rotation_euler = (0, 0, math.atan2(b.y - a.y, b.x - a.x))
    return ob


def turned_post(name, h, r, material="gold", segs=12, loc=(0, 0, 0), style="vase"):
    """Lathe-turned post: base ring, vase swell, neck rings, capital."""
    if style == "vase":
        prof = [(0, 0), (r * 1.35, 0), (r * 1.35, h * 0.05), (r * 1.0, h * 0.07), (r * 1.0, h * 0.30),
                (r * 1.45, h * 0.40), (r * 1.0, h * 0.50), (r * 0.85, h * 0.52), (r * 0.85, h * 0.80),
                (r * 1.25, h * 0.84), (r * 0.85, h * 0.88), (r * 0.9, h * 0.94), (r * 1.35, h * 0.96),
                (r * 1.35, h), (0, h)]
    else:  # plain turned
        prof = [(0, 0), (r * 1.25, 0), (r * 1.25, h * 0.04), (r, h * 0.06), (r, h * 0.94),
                (r * 1.25, h * 0.96), (r * 1.25, h), (0, h)]
    ob = ipk.lathe(name, prof, material, segs=segs, loc=loc)
    if material in ROUND:
        ipk.smooth(ob)
    return ob


def lotus_bud(name, r, loc, material="gold", segs=12):
    prof = [(0, 0), (r * 0.5, 0), (r * 0.9, r * 0.5), (r, r * 1.0), (r * 0.75, r * 1.6), (r * 0.3, r * 2.1),
            (0, r * 2.4)]
    return ipk.smooth(ipk.lathe(name, prof, material, segs=segs, loc=loc))


def rosette(name, r, loc, normal=(0, -1, 0), material="gold", petals=8):
    """Small lotus rosette boss facing `normal`."""
    prof = [(0, r * 0.35), (r * 0.35, r * 0.3), (r * 0.45, r * 0.15), (r, r * 0.08), (r, 0), (0, 0)]
    ob = ipk.lathe(name, prof, material, segs=petals * 2, rot=rot_to(normal))
    # scallop the rim: push alternate rim verts in
    for v in ob.data.vertices:
        rr = math.hypot(v.co.x, v.co.y)
        if rr > r * 0.95:
            a = math.atan2(v.co.y, v.co.x)
            k = 0.82 + 0.18 * abs(math.cos(a * petals / 2))
            v.co.x *= k
            v.co.y *= k
    ob.location = loc
    return ipk.smooth(ob)


def ring_x(name, R, r, x, z, y=0.0, material="gold", segs=32, rsegs=8):
    """Torus whose axis is the X axis, centred at (x, y, z)."""
    return ipk.smooth(ipk.torus(name, R, r, loc=(x, y, z), material=material, segs=segs, rsegs=rsegs,
                                rot=(0, math.pi / 2, 0)))


def band(name, a, b, r, material="gold", segs=16):
    """Thin decorative collar around a rod at point a, oriented along a->b."""
    a, b = Vector(a), Vector(b)
    ob = ipk.torus(name, r, r * 0.22, loc=a, material=material, segs=segs, rsegs=6)
    ob.rotation_euler = rot_to(b - a)
    return ipk.smooth(ob)


# ------------------------------------------------------------------ wheel
def wheel(prefix, R, spokes, width, felloe="teak_dark", tyre="iron", hub="bronze", spoke="teak",
          clad=None, segs=56, hub_len=0.42, spoke_r=0.030, hub_r=None, f_depth=None):
    """Spoked chariot wheel centred at origin, axle along X. Returns list of objects.
    R = outer radius of the iron tyre. clad: material for a thin gold cladding ring on the felloe faces."""
    parts = []
    t_tyre = 0.022
    f_depth = f_depth or max(0.075, R * 0.10)          # radial depth of the wooden felloe
    r_out = R - t_tyre
    r_in = r_out - f_depth
    hw = width / 2
    # felloe: rectangular-ish section ring revolved around X
    prof = [(r_in, -hw * 0.92), (r_out, -hw), (r_out, hw), (r_in, hw * 0.92)]
    fel = ipk.lathe(prefix + "_felloe", [(r, z) for r, z in prof] + [prof[0]], felloe, segs=segs, cap=False,
                    rot=(0, math.pi / 2, 0))
    parts.append(fel)
    # iron tyre with slightly crowned tread
    tprof = [(r_out - 0.002, -hw * 1.04), (R, -hw * 0.95), (R + 0.004, 0), (R, hw * 0.95), (r_out - 0.002, hw * 1.04)]
    ty = ipk.lathe(prefix + "_tyre", tprof + [tprof[0]], tyre, segs=segs, cap=False, rot=(0, math.pi / 2, 0))
    ipk.smooth(ty, 60)
    parts.append(ty)
    # tyre nails / clamps
    for i in range(spokes):
        a = 2 * math.pi * (i + 0.5) / spokes
        n = ipk.box(prefix + f"_clamp{i}", (width * 1.12, 0.05, 0.012), material=tyre)
        n.location = (0, (R - 0.004) * math.cos(a), (R - 0.004) * math.sin(a))
        n.rotation_euler = (a - math.pi / 2, 0, 0)
        parts.append(n)
    if clad:
        for s in (-1, 1):
            parts.append(ring_x(prefix + f"_clad{s}", (r_in + r_out) / 2, 0.012, s * hw * 0.98, 0, material=clad,
                                segs=segs, rsegs=6))
    # nave (hub): long turned bronze barrel along X
    hr = hub_r or max(0.075, R * 0.10)
    hl = hub_len
    hp = [(0.0, -hl / 2), (hr * 0.55, -hl / 2), (hr * 0.70, -hl * 0.44), (hr * 0.75, -hl * 0.30),
          (hr * 1.0, -hl * 0.18), (hr * 1.18, -hl * 0.08), (hr * 1.22, 0), (hr * 1.18, hl * 0.08),
          (hr * 1.0, hl * 0.18), (hr * 0.75, hl * 0.30), (hr * 0.70, hl * 0.44), (hr * 0.55, hl / 2), (0.0, hl / 2)]
    nave = ipk.lathe(prefix + "_nave", hp, hub, segs=24, rot=(0, math.pi / 2, 0))
    ipk.smooth(nave)
    parts.append(nave)
    for x in (-hl * 0.30, hl * 0.30):
        parts.append(ring_x(prefix + f"_naveband{x:.2f}", hr * 0.80, 0.012, x, 0, material="gold" if clad else hub,
                            segs=24, rsegs=6))
    # linch-pin cap on the outer end
    # spokes: turned, thicker at the nave, socketed into the felloe
    sl = r_in - hr * 0.95
    for i in range(spokes):
        a = 2 * math.pi * i / spokes
        sp = ipk.lathe(prefix + f"_spoke{i}",
                       [(0, 0), (spoke_r, 0), (spoke_r, sl * 0.08), (spoke_r * 0.8, sl * 0.14), (spoke_r * 0.63, sl * 0.55),
                        (spoke_r * 0.53, sl * 0.92), (spoke_r * 0.67, sl * 0.97), (spoke_r * 0.67, sl + 0.02),
                        (0, sl + 0.02)],
                       spoke, segs=8)
        ipk.smooth(sp)
        d = Vector((0, math.cos(a), math.sin(a)))
        sp.location = d * hr * 0.95
        sp.rotation_euler = (a - math.pi / 2, 0, 0)
        parts.append(sp)
    return parts


# ------------------------------------------------------------------ cloth
def cloth_grid(name, pts_fn, nu, nv, material, thick=0.006):
    """Grid surface from a parametric function (u, v) in [0,1]^2 -> xyz, thickened with solidify."""
    bm = bmesh.new()
    vs = [[bm.verts.new(pts_fn(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    ob = ipk.obj_from_bm(name, bm, material)
    for p in ob.data.polygons:
        p.use_smooth = True
    if thick:
        md = ob.modifiers.new("solid", "SOLIDIFY")
        md.thickness = thick
        md.offset = 0
    return ob


def banner_fn(origin, length, drop, wave=0.10, swallow=0.25, direction=(0, 1, 0), phase=0.0):
    """Banner hanging from a staff at origin (top edge), extending along direction, waving sideways.
    u: 0 at staff -> 1 at tip, v: 0 top -> 1 bottom. Swallow-tail notch cut into the free end."""
    o = Vector(origin)
    d = Vector(direction).normalized()
    side = d.cross(Vector((0, 0, 1))).normalized()

    def f(u, v):
        notch = swallow * (1 - abs(2 * v - 1)) if swallow else 0.0
        uu = u * (1 - notch)
        p = o + d * (uu * length) + Vector((0, 0, -v * drop * (1 - 0.15 * uu)))
        p += side * (wave * math.sin(uu * math.pi * 2.2 + phase) * uu)
        p.z -= 0.08 * uu * uu   # slight sag at the free end
        return tuple(p)
    return f


# ------------------------------------------------------------------ emblems (simple geometric badges)
def disc(name, r, loc, normal, material, depth=0.02, segs=32):
    prof = [(0, 0), (r, 0), (r, depth), (0, depth)]
    ob = ipk.lathe(name, prof, material, segs=segs)
    ob.rotation_euler = rot_to(normal)
    ob.location = loc
    return ob


def emblem_sun(prefix, r, loc, normal, material="gold", rays=16):
    parts = [disc(prefix + "_disc", r * 0.55, loc, normal, material, depth=r * 0.12)]
    n = Vector(normal).normalized()
    # rays as thin triangles in the plane of the disc
    u = n.cross(Vector((0, 0, 1)))
    if u.length < 1e-3:
        u = n.cross(Vector((1, 0, 0)))
    u.normalize()
    v = n.cross(u).normalized()
    bm = bmesh.new()
    for k in range(rays):
        a = 2 * math.pi * k / rays
        L = r if k % 2 == 0 else r * 0.8
        dirv = u * math.cos(a) + v * math.sin(a)
        perp = u * math.cos(a + math.pi / 2) + v * math.sin(a + math.pi / 2)
        base = Vector(loc) + dirv * r * 0.58
        tip = Vector(loc) + dirv * L
        w = r * 0.09
        pts = [base + perp * w, tip, base - perp * w]
        f = [bm.verts.new(p) for p in pts]
        b = [bm.verts.new(p + n * r * 0.06) for p in pts]
        bm.faces.new(f)
        bm.faces.new(list(reversed(b)))
        for i in range(3):
            j = (i + 1) % 3
            bm.faces.new((f[i], f[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    parts.append(ipk.obj_from_bm(prefix + "_rays", bm, material))
    parts.append(ipk.smooth(ipk.sphere(prefix + "_boss", r * 0.22, loc=tuple(Vector(loc) + n * r * 0.1),
                                       material=material, segs=16, rings=8, scale=(1, 1, 1))))
    return parts


def emblem_ape(prefix, r, loc, normal, material="gold", field="silk_green"):
    """Simple geometric ape-head badge: ring, round face, two ears, muzzle, brow ridge."""
    n = Vector(normal).normalized()
    L = Vector(loc)
    parts = [disc(prefix + "_field", r, L, n, field, depth=r * 0.06),
             ipk.smooth(ipk.torus(prefix + "_ring", r * 0.95, r * 0.06, loc=L + n * r * 0.06, material=material,
                                  segs=32, rsegs=6, rot=tuple(rot_to(n))))]
    u = n.cross(Vector((0, 0, 1)))
    if u.length < 1e-3:
        u = Vector((1, 0, 0))
    u.normalize()
    up = u.cross(n).normalized()
    if up.z < 0:
        up = -up
    face = ipk.sphere(prefix + "_face", r * 0.5, loc=tuple(L + n * r * 0.1), material=material, segs=20, rings=10)
    face.scale = (1, 1, 1)
    parts.append(ipk.smooth(face))
    for s in (-1, 1):
        parts.append(ipk.smooth(ipk.sphere(prefix + f"_ear{s}", r * 0.18, loc=tuple(L + u * s * r * 0.55 + up * r * 0.12 + n * r * 0.08),
                                           material=material, segs=12, rings=6)))
        parts.append(ipk.smooth(ipk.sphere(prefix + f"_eye{s}", r * 0.07, loc=tuple(L + u * s * r * 0.17 + up * r * 0.1 + n * r * 0.55),
                                           material="lacquer_blk", segs=10, rings=5)))
    parts.append(ipk.smooth(ipk.sphere(prefix + "_muzzle", r * 0.27, loc=tuple(L - up * r * 0.18 + n * r * 0.42),
                                       material=material, segs=14, rings=7)))
    # small crown (mukuta) on the head: a band and a tapering spire, so the badge reads as the regal Kapi
    cb = L + up * r * 0.47 + n * r * 0.14
    q = (up).to_track_quat("Z", "Y").to_euler()
    parts.append(ipk.smooth(ipk.lathe(prefix + "_crown", [(0, 0), (r * 0.30, 0), (r * 0.30, r * 0.10), (r * 0.22, r * 0.14),
                                                          (r * 0.17, r * 0.26), (r * 0.10, r * 0.36), (r * 0.04, r * 0.48),
                                                          (0, r * 0.56)], material, segs=16, loc=tuple(cb), rot=tuple(q))))
    brow = ipk.box(prefix + "_brow", (r * 0.7, r * 0.12, r * 0.08), material=material)
    brow.location = L + up * r * 0.22 + n * r * 0.5
    brow.rotation_euler = n.to_track_quat("-Y", "Z").to_euler()
    parts.append(brow)
    return parts


def emblem_palm(prefix, h, loc, material="silver"):
    """Palmyra palm emblem standing on loc, fan facing -Y and +Y (flat in the XZ plane)."""
    L = Vector(loc)
    parts = [rod(prefix + "_trunk", L, L + Vector((0, 0, h * 0.62)), h * 0.035, material, segs=8, r2=h * 0.025)]
    for i in range(5):
        z = h * 0.1 + i * h * 0.11
        parts.append(ipk.smooth(ipk.torus(prefix + f"_ring{i}", h * 0.034, h * 0.008, loc=L + Vector((0, 0, z)),
                                          material=material, segs=12, rsegs=5)))
    top = L + Vector((0, 0, h * 0.62))
    for k in range(9):
        a = math.radians(-80 + 160 * k / 8)
        d = Vector((math.sin(a), 0, math.cos(a)))
        tip = top + d * h * 0.38
        bm = bmesh.new()
        w = h * 0.06
        side = Vector((math.cos(a), 0, -math.sin(a)))
        pts = [top + side * w * 0.3, top + d * h * 0.2 + side * w, tip, top + d * h * 0.2 - side * w,
               top - side * w * 0.3]
        f = [bm.verts.new(p + Vector((0, -0.01, 0))) for p in pts]
        b = [bm.verts.new(p + Vector((0, 0.01, 0))) for p in pts]
        bm.faces.new(f)
        bm.faces.new(list(reversed(b)))
        for i in range(5):
            j = (i + 1) % 5
            bm.faces.new((f[i], f[j], b[j], b[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        parts.append(ipk.obj_from_bm(prefix + f"_frond{k}", bm, material))
    return parts


# ------------------------------------------------------------------ skinning
def bake(ob):
    """Return a new object with modifiers and transforms applied (data unshared)."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    me.transform(ob.matrix_world)
    nob = bpy.data.objects.new(ob.name + "_b", me)
    bpy.context.scene.collection.objects.link(nob)
    return nob


def skin_join(name, groups, arm):
    """groups: list of (objects, weight) where weight is a bone name or fn(co)->[(bone, w), ...].
    Bakes, weights, joins into one mesh SM_<name> skinned to armature `arm`."""
    baked = []
    olds = []
    for objs, wt in groups:
        for ob in objs:
            nb = bake(ob)
            olds.append(ob)
            if isinstance(wt, str):
                vg = nb.vertex_groups.new(name=wt)
                vg.add(list(range(len(nb.data.vertices))), 1.0, "REPLACE")
            else:
                vgs = {}
                for v in nb.data.vertices:
                    for bn, w in wt(v.co):
                        if w <= 0:
                            continue
                        if bn not in vgs:
                            vgs[bn] = nb.vertex_groups.get(bn) or nb.vertex_groups.new(name=bn)
                        vgs[bn].add([v.index], w, "REPLACE")
            baked.append(nb)
    for o in olds:
        bpy.data.objects.remove(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in baked:
        o.select_set(True)
    bpy.context.view_layer.objects.active = baked[0]
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = "SM_" + name
    ob.data.name = "SM_" + name
    md = ob.modifiers.new("Armature", "ARMATURE")
    md.object = arm
    ob.parent = arm
    return ob


def make_armature(name, bones):
    """bones: list of (bone_name, head, tail, parent_name_or_None). Returns armature object (in OBJECT mode)."""
    ad = bpy.data.armatures.new(name)
    arm = bpy.data.objects.new(name, ad)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    for bn, h, t, par in bones:
        eb = ad.edit_bones.new(bn)
        eb.head = h
        eb.tail = t
        eb.roll = 0.0
        if par:
            eb.parent = ad.edit_bones[par]
            eb.use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in arm.pose.bones:
        pb.rotation_mode = "XYZ"
    return arm


def join_static(name, objs=None):
    """Bake and join into one static SM_<name> mesh (like ipk.finish but tolerant of shared data)."""
    objs = objs or [o for o in bpy.context.scene.objects if o.type == "MESH"]
    baked = [bake(o) for o in objs]
    for o in objs:
        bpy.data.objects.remove(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in baked:
        o.select_set(True)
    bpy.context.view_layer.objects.active = baked[0]
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = "SM_" + name
    ob.data.name = "SM_" + name
    return ob


# ------------------------------------------------------------------ canopies, domes, fringes
def rect_dome(name, hx, hy, h, z0, prof, material, segs=48, power=3.0, cap=True):
    """Dome over a rounded rectangle. prof: list of (scale, t) with t in 0..1 of the height.
    Each ring is a superellipse |x/hx|^p + |y/hy|^p = 1 scaled by `scale`."""
    bm = bmesh.new()
    rings = []
    for s, t in prof:
        ring = []
        for i in range(segs):
            a = 2 * math.pi * i / segs
            c, sn = math.cos(a), math.sin(a)
            x = hx * s * math.copysign(abs(c) ** (2 / power), c)
            y = hy * s * math.copysign(abs(sn) ** (2 / power), sn)
            ring.append(bm.verts.new((x, y, z0 + h * t)))
        rings.append(ring)
    for k in range(len(rings) - 1):
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]))
    if cap:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = ipk.obj_from_bm(name, bm, material)
    return ipk.smooth(ob, 50)


def superellipse_pts(hx, hy, n=48, power=3.0, z=0.0):
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        c, sn = math.cos(a), math.sin(a)
        out.append((hx * math.copysign(abs(c) ** (2 / power), c), hy * math.copysign(abs(sn) ** (2 / power), sn), z))
    return out


def fringe(name, pts, drop, material="fringe_gold", closed=True, tooth=0.05):
    """Hanging fringe strip along a polyline: a band with a zigzag (tasselled) lower edge."""
    P = [Vector(p) for p in pts]
    if closed:
        P = P + [P[0]]
    bm = bmesh.new()
    # resample so teeth are ~tooth apart
    samp = []
    for k in range(len(P) - 1):
        a, b = P[k], P[k + 1]
        n = max(1, int((b - a).length / tooth))
        for i in range(n):
            samp.append(a + (b - a) * (i / n))
    samp.append(P[-1])
    top = [bm.verts.new(p) for p in samp]
    bot = [bm.verts.new(p + Vector((0, 0, -drop * (1.0 if i % 2 == 0 else 0.55)))) for i, p in enumerate(samp)]
    for i in range(len(samp) - 1):
        bm.faces.new((top[i], top[i + 1], bot[i + 1], bot[i]))
    ob = ipk.obj_from_bm(name, bm, material)
    md = ob.modifiers.new("solid", "SOLIDIFY")
    md.thickness = 0.006
    md.offset = 0
    return ob


def garland(name, pts, r=0.035, material="flower_mari", sag=0.12, n=14):
    """Marigold garland swag between consecutive points (string of small spheres)."""
    parts = []
    for k in range(len(pts) - 1):
        a, b = Vector(pts[k]), Vector(pts[k + 1])
        for i in range(n + 1):
            t = i / n
            p = a + (b - a) * t
            p.z -= sag * 4 * t * (1 - t)
            parts.append(ipk.sphere(f"{name}_{k}_{i}", r, loc=tuple(p), material=material, segs=8, rings=5))
    return parts
