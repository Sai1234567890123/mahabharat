"""Game-ready Mahabharata props: Arjuna's chariot, Gandiva and Bhima's gada.

python build_game_props.py <hero_dir> <out_dir> [ratha|gandiva|gada ...] [--fast]

<hero_dir> is world/kurukshetra/hero of the mahabharat repo: the chariot keeps the layout of
chariot.py (sai's concept paintings 6, 42, 46) but with low-poly wheels, decimated lions and ape,
and a textured flag. Bow and mace are new game models after preproduction/04-locations-props.md.
"""
import math
import os
import sys

import bpy
import bmesh
from mathutils import Vector

_argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
args = [a for a in _argv if not a.startswith("--")]
HERO, OUT = args[0], args[1]
WANT = args[2:] or ["gada", "gandiva", "ratha"]
FAST = "--fast" in _argv
sys.path.insert(0, HERO)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import hero_lib as H  # noqa: E402
import parts as P  # noqa: E402
import gamelib as G  # noqa: E402
from hero_lib import R, S, T, lathe, sphere, xform  # noqa: E402


def reset():
    H.reset()
    for name, srgb in (("MAT_GoldPlain", (0.83, 0.61, 0.16)), ("MAT_Horn", (0.1, 0.07, 0.05)),
                       ("MAT_Leather", (0.4, 0.08, 0.06)), ("MAT_String", (0.8, 0.75, 0.6))):
        m = bpy.data.materials.new(name)
        m.diffuse_color = (*srgb, 1)


def ring(z, r, w=0.012, h=0.006, mat="MAT_Gold", segs=16):
    return lathe([(r, z - w), (r + h, z - w * 0.5), (r + h * 1.2, z), (r + h, z + w * 0.5), (r, z + w)], mat, segs)


def flute_lathe(profile, segs, flutes, depth, mat):
    """Lathe whose radius is pinched into `flutes` ribs; profile items (r, z, weight)."""
    bm = bmesh.new()
    rings = []
    for r, z, wgt in profile:
        if r < 1e-6:
            rings.append([bm.verts.new((0, 0, z))])
            continue
        rw = []
        for i in range(segs):
            a = i / segs * math.tau
            k = 1 - depth * wgt * (0.5 - 0.5 * math.cos(flutes * a)) ** 1.5
            rw.append(bm.verts.new((r * k * math.cos(a), r * k * math.sin(a), z)))
        rings.append(rw)
    for a, b in zip(rings, rings[1:]):
        for i in range(segs):
            j = (i + 1) % segs
            if len(a) == 1:
                bm.faces.new((a[0], b[j], b[i]))
            elif len(b) == 1:
                bm.faces.new((a[i], a[j], b[0]))
            else:
                bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return H.obj_from_bm(bm, mat)


def sweep(path, aw, bt, mat, segs=12, caps=True):
    """Elliptical section along a path in the YZ plane: aw = half width along X, bt = half thickness in-plane."""
    bm = bmesh.new()
    X = Vector((1, 0, 0))
    rings = []
    n = len(path)
    for i, p in enumerate(path):
        t = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
        nn = t.cross(X).normalized()
        rings.append([bm.verts.new(p + aw[i] * math.cos(a) * X + bt[i] * math.sin(a) * nn)
                      for a in (k / segs * math.tau for k in range(segs))])
    for a, b in zip(rings, rings[1:]):
        for k in range(segs):
            j = (k + 1) % segs
            bm.faces.new((a[k], a[j], b[j], b[k]))
    if caps:
        for rr, p in ((rings[0], path[0]), (rings[-1], path[-1])):
            c = bm.verts.new(p)
            for k in range(segs):
                bm.faces.new((rr[k], rr[(k + 1) % segs], c))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return H.obj_from_bm(bm, mat)


# ================================================================== Bhima's gada
def build_gada():
    parts = []
    parts.append(lathe([(0.0, 0.0), (0.030, 0.002), (0.048, 0.018), (0.052, 0.035), (0.044, 0.055), (0.034, 0.070),
                        (0.040, 0.080), (0.031, 0.092), (0.0, 0.092)], "MAT_Gold", 16))                 # pommel
    grip = [(0.031, 0.09)] + [(0.0315, 0.09 + 0.31 * k / 8) for k in range(1, 8)] + [(0.031, 0.40)]
    parts.append(lathe(grip, "MAT_Leather", 16))
    parts += [ring(0.095, 0.031, 0.014, 0.009), ring(0.398, 0.031, 0.014, 0.009)]
    parts.append(lathe([(0.030, 0.40), (0.032, 0.55), (0.034, 0.70), (0.036, 0.85), (0.037, 0.93)], "MAT_GoldDark", 16))
    for z in (0.55, 0.70, 0.85):
        parts.append(ring(z, 0.032 + (z - 0.4) * 0.008, 0.016, 0.008, "MAT_Gold"))
    parts.append(lathe([(0.036, 0.90), (0.050, 0.925), (0.075, 0.955), (0.090, 0.975), (0.088, 0.990), (0.070, 1.000)],
                       "MAT_Gold", 24))                                                                 # lotus collar
    for k in range(10):                                                                                 # collar petals
        a = k / 10 * math.tau
        pt = sphere(1.0, (0, 0, 0), "MAT_Gold", scale=(0.022, 0.012, 0.045), seg=8)
        xform(pt, T(0, 0, 0.955) @ R(a, "Z") @ T(0.072, 0, 0) @ R(-0.55, "Y"))
        parts.append(pt)
    head = [(0.060, 0.990, 0.0), (0.105, 1.005, 0.3), (0.142, 1.040, 0.8), (0.163, 1.085, 1.0), (0.170, 1.130, 1.0),
            (0.166, 1.175, 1.0), (0.150, 1.215, 0.9), (0.118, 1.250, 0.7), (0.080, 1.278, 0.4), (0.048, 1.295, 0.1),
            (0.035, 1.300, 0.0)]
    parts.append(flute_lathe(head, 60, 12, 0.11, "MAT_Gold"))
    parts.append(lathe([(0.166, 1.118), (0.176, 1.122), (0.180, 1.130), (0.176, 1.138), (0.166, 1.142)],
                       "MAT_GoldDark", 60))                                                            # equator band
    for k in range(12):                                                                                 # studs on the band
        a = (k + 0.5) / 12 * math.tau
        parts.append(sphere(0.011, (0.178 * math.cos(a), 0.178 * math.sin(a), 1.130), "MAT_Gold", seg=8))
    parts.append(lathe([(0.035, 1.296), (0.052, 1.302), (0.058, 1.318), (0.040, 1.335), (0.030, 1.350), (0.044, 1.366),
                        (0.040, 1.380), (0.018, 1.405), (0.006, 1.435), (0.0, 1.45)], "MAT_Gold", 16))   # finial
    o = G.finish_mesh(parts, "SM_KRK_BhimaGada")
    grip_z = 0.245
    xform(o, T(0, 0, -grip_z))                                                     # pivot at the grip centre
    cols = [G.convex(G.cyl_pts((0, 0, 0.66 - grip_z), 0.05, 0.66, "Z", 10), "UCX_SM_KRK_BhimaGada_00"),
            G.convex(G.cyl_pts((0, 0, 1.17 - grip_z), 0.18, 0.18, "Z", 12), "UCX_SM_KRK_BhimaGada_01")]
    meta = dict(title="Bhima's gada (mace)", pivot="grip centre; head along +Z", length_m=1.45,
                use="hand prop: attach to a hand socket; Z is the shaft axis")
    return o, cols, meta, 2048, dict(obj_rot=(90, 0, 28), view_rot=(58, 0, -32), fill=0.78)


# ================================================================== Gandiva
def build_gandiva():
    half = [(0.0, 0.0), (0.006, 0.14), (0.030, 0.32), (0.080, 0.55), (0.150, 0.77), (0.200, 0.905),
            (0.205, 0.960), (0.170, 1.005), (0.115, 1.030), (0.075, 1.040)]
    ctrl = [Vector((0, y, -z)) for y, z in reversed(half[1:])] + [Vector((0, y, z)) for y, z in half]
    path = H.catmull(ctrl, 7)
    n = len(path)

    def prof(p):
        z = abs(p.z)
        a = 0.028 - 0.014 * min(1, max(0, (z - 0.15) / 0.85)) ** 1.2
        b = 0.026 - 0.012 * min(1, max(0, (z - 0.10) / 0.50)) - 0.003 * max(0, (z - 0.85) / 0.2)
        return a, b

    aw = [prof(p)[0] for p in path]
    bt = [prof(p)[1] for p in path]
    parts = [sweep(path, aw, bt, "MAT_Horn", 12)]

    def section(z0, z1, mat, grow_a, grow_b, segs=12):
        idx = [i for i, p in enumerate(path) if z0 <= p.z <= z1]
        if len(idx) < 2:
            return None
        sub = [path[i] for i in idx]
        return sweep(sub, [aw[i] + grow_a for i in idx], [bt[i] + grow_b for i in idx], mat, segs)

    parts.append(section(-0.115, 0.115, "MAT_Leather", 0.006, 0.008, 16))                    # wrapped grip
    for zc in (0.13, 0.30, 0.50, 0.70, 0.84):                                                            # gold bindings
        for s in (1, -1):
            lo, hi = sorted((s * (zc - 0.03), s * (zc + 0.03)))
            parts.append(section(lo, hi, "MAT_Gold", 0.0045, 0.0045, 12))
    for s in (1, -1):                                                                        # gilded recurves
        idx = [i for i, p in enumerate(path) if s * p.z > 0.90]
        sub = [path[i] for i in idx]
        parts.append(sweep(sub, [aw[i] + 0.003 for i in idx], [bt[i] + 0.003 for i in idx], "MAT_Gold", 12))
        tip = path[-1] if s > 0 else path[0]
        parts.append(sphere(0.024, tuple(tip), "MAT_Gold", seg=12))                         # tip knob
    # string: from each tip around the recurve to the brace line
    ymax_i = max(range(n // 2, n), key=lambda i: path[i].y + bt[i])
    ys = path[ymax_i].y + bt[ymax_i] + 0.003
    zs = path[ymax_i].z
    top, bot = path[-1], path[0]
    strpts = [Vector((0, top.y + 0.01, top.z - 0.008)), Vector((0, ys, zs)), Vector((0, ys, -zs)),
              Vector((0, bot.y + 0.01, bot.z + 0.008))]
    parts.append(H.tube(strpts, 0.0028, "MAT_String", segs=6, smooth=False))
    parts.append(H.tube([(0, ys, 0.07), (0, ys, -0.07)], 0.0042, "MAT_GoldDark", segs=6, smooth=False))  # serving
    o = G.finish_mesh([p for p in parts if p], "SM_KRK_Gandiva")
    cols = [G.convex(G.box_pts((0, 0.10, 0), (0.08, 0.30, 2.12)), "UCX_SM_KRK_Gandiva_00")]
    meta = dict(title="Gandiva, Arjuna's bow", pivot="grip centre; limbs along Z, string on +Y (archer side)",
                height_m=round(path[-1].z - path[0].z, 3), use="hand prop: attach to the left-hand socket")
    return o, cols, meta, 2048, dict(obj_rot=(0, 90, 24), view_rot=(50, 0, -20), fill=0.70)


# ================================================================== Arjuna's chariot
def low_wheel(radius=0.95, spokes=16, mat="MAT_Gold", inlay="MAT_Black", width=0.11, rim_inlays=20):
    R0, w2 = radius, width / 2
    rw = 0.17 * R0
    seg = 40 if R0 > 0.8 else 32
    parts = [lathe([(R0 - rw, -w2 * 0.8), (R0 - rw, w2 * 0.8), (R0 - rw * 0.75, w2), (R0 - 0.02, w2),
                    (R0 - 0.02, -w2), (R0 - rw * 0.75, -w2), (R0 - rw, -w2 * 0.8)], mat, seg),
             lathe([(R0 - 0.02, -w2 * 0.7), (R0 - 0.02, w2 * 0.7), (R0 + 0.010, w2 * 0.55), (R0 + 0.010, -w2 * 0.55),
                    (R0 - 0.02, -w2 * 0.7)], "MAT_Iron", seg)]
    for s in (-1, 1):                                     # black lacquer band on both faces of the felloe
        parts.append(lathe([(R0 - rw * 0.70, 0), (R0 - rw * 0.22, 0)], inlay, seg, T(0, 0, s * (w2 + 0.003))))
    hub_r = 0.17 * R0
    L = R0 - rw - hub_r
    sp = [(0.020, 0), (0.028, 0.08 * L), (0.021, 0.2 * L), (0.024, 0.45 * L), (0.040, 0.52 * L), (0.024, 0.60 * L),
          (0.019, 0.85 * L), (0.030, L + 0.01)]
    for i in range(spokes):
        s_ = lathe(sp, mat, 6)
        xform(s_, R(i / spokes * math.tau, "Z") @ T(0, hub_r, 0) @ R(-math.pi / 2, "X"))
        parts.append(s_)
    hub = [(0.0, -w2 * 1.4), (hub_r * 0.75, -w2 * 1.4), (hub_r, -w2 * 0.9), (hub_r, w2 * 0.9), (hub_r * 0.92, w2 * 1.5),
           (hub_r * 0.62, w2 * 1.9), (hub_r * 0.62, w2 * 2.5), (hub_r * 0.36, w2 * 3.0), (hub_r * 0.18, w2 * 4.0),
           (0.0, w2 * 4.1)]
    parts.append(lathe(hub, mat, 20))
    w = H.join(parts, "wheel")
    xform(w, R(math.pi / 2, "Y"))
    return w


def flat_flag(w=1.5, h=0.9, cloth="MAT_Green", **_):
    nx, nz = 26, 12
    bm = bmesh.new()
    grid = [[bm.verts.new((0.10 * math.sin(i / nx * 7.5 + j / nz * 1.3) * i / nx,
                           w * (i / nx) * (1 - 0.25 * (1 - abs(2 * j / nz - 1)) * (i / nx) ** 3),  # swallow-tail
                           -h * j / nz))
             for i in range(nx + 1)] for j in range(nz + 1)]
    for j in range(nz):
        for i in range(nx):
            bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
    o = H.obj_from_bm(bm, cloth)
    sol = o.modifiers.new("t", "SOLIDIFY")
    sol.thickness = 0.014
    sol.offset = 0
    H.apply_modifiers(o)
    return o


def build_ratha():
    import chariot as C
    lion0, ape0, par0 = P.lion, P.ape, P.parasol

    def lion(pose="striding", mat="MAT_Gold", voxel=0.03, roar=True):
        o = lion0(pose, mat, voxel=0.028, roar=roar)
        return H.decimated(o, min(1.0, 3200 / max(1, H.tri_count(o))))

    def ape(mat="MAT_Gold", voxel=0.02):
        o = ape0(mat, voxel=0.02)
        return H.decimated(o, min(1.0, 1800 / max(1, H.tri_count(o))))

    def parasol(radius=1.15, ribs=16, cloth="MAT_White", mat="MAT_Gold", rise=0.42):
        o = par0(radius, 12, cloth, mat, rise)
        return H.decimated(o, 0.55)

    P.lion, P.ape, P.parasol, P.wheel, P.flag = lion, ape, parasol, low_wheel, flat_flag
    G.SURF_SCALE[0] = 0.5
    wheels, parts = C.build("arjuna", light=True, as_parts=True)
    G.FLAG.update(y0=0.80, z0=3.02 + 0.42 + 0.50 + 1.50, w=2.2, h=1.15)
    o = G.finish_mesh(wheels + parts, "SM_KRK_ArjunaRatha")
    cols = [G.convex(G.box_pts((0, -0.95, 1.10), (1.60, 2.00, 0.70)), "UCX_SM_KRK_ArjunaRatha_00"),     # driver box
            G.convex(G.box_pts((0, 0.85, 1.55), (1.90, 2.50, 1.10)), "UCX_SM_KRK_ArjunaRatha_01"),      # archer box
            G.convex(G.box_pts((0, 2.02, 1.80), (1.90, 0.20, 1.60)), "UCX_SM_KRK_ArjunaRatha_02"),      # seat back
            G.convex(G.box_pts((0, -3.0, 1.10), (0.16, 3.6, 0.70)), "UCX_SM_KRK_ArjunaRatha_03"),       # pole
            G.convex(G.box_pts((0, -4.75, 1.62), (3.2, 0.25, 0.40)), "UCX_SM_KRK_ArjunaRatha_04"),      # yoke
            G.convex(G.cyl_pts((0, 0.80, 3.25), 1.22, 0.25, "Z", 12), "UCX_SM_KRK_ArjunaRatha_05")]     # parasol
    k = 6
    for sx in (-1, 1):
        for (x, y, r) in ((1.14, 1.15, 0.95), (1.02, -1.15, 0.58)):
            cols.append(G.convex(G.cyl_pts((sx * x, y, r), r + 0.01, 0.07, "X", 12), f"UCX_SM_KRK_ArjunaRatha_{k:02d}"))
            k += 1
    meta = dict(title="Arjuna's war chariot (ratha)",
                pivot="midway between the axles, on the ground; front toward -Y (Blender)",
                note="horse team from the repo (krk_horse_team) fits this origin: yoke 4.75 m ahead",
                use="static prop or vehicle body; wheels are part of the mesh")
    return o, cols, meta, 4096, dict(view_rot=(70, 0, -40), fill=0.68)


def build_karna_ratha():
    import chariot as C
    lion0, ape0, par0 = P.lion, P.ape, P.parasol

    def lion(pose="striding", mat="MAT_Gold", voxel=0.03, roar=True):
        o = lion0(pose, mat, voxel=0.028, roar=roar)
        return H.decimated(o, min(1.0, 3200 / max(1, H.tri_count(o))))

    def ape(mat="MAT_Gold", voxel=0.02):
        o = ape0(mat, voxel=0.02)
        return H.decimated(o, min(1.0, 1800 / max(1, H.tri_count(o))))

    def parasol(radius=1.15, ribs=16, cloth="MAT_Saffron", mat="MAT_Gold", rise=0.42):
        o = par0(radius, 12, cloth, mat, rise)
        return H.decimated(o, 0.55)

    P.lion, P.ape, P.parasol, P.wheel, P.flag = lion, ape, parasol, low_wheel, flat_flag
    G.SURF_SCALE[0] = 0.5
    wheels, parts = C.build("karna", light=True, as_parts=True)
    G.FLAG.update(y0=0.80, z0=3.02 + 0.42 + 0.50 + 1.50, w=2.2, h=1.15)
    o = G.finish_mesh(wheels + parts, "SM_KRK_KarnaRatha")
    cols = [G.convex(G.box_pts((0, -0.95, 1.10), (1.60, 2.00, 0.70)), "UCX_SM_KRK_KarnaRatha_00"),
            G.convex(G.box_pts((0, 0.85, 1.55), (1.90, 2.50, 1.10)), "UCX_SM_KRK_KarnaRatha_01"),
            G.convex(G.box_pts((0, 2.02, 1.80), (1.90, 0.20, 1.60)), "UCX_SM_KRK_KarnaRatha_02"),
            G.convex(G.box_pts((0, -3.0, 1.10), (0.16, 3.6, 0.70)), "UCX_SM_KRK_KarnaRatha_03"),
            G.convex(G.box_pts((0, -4.75, 1.62), (3.2, 0.25, 0.40)), "UCX_SM_KRK_KarnaRatha_04"),
            G.convex(G.cyl_pts((0, 0.80, 3.25), 1.22, 0.25, "Z", 12), "UCX_SM_KRK_KarnaRatha_05")]
    k = 6
    for sx in (-1, 1):
        for (x, y, r) in ((1.14, 1.15, 0.95), (1.02, -1.15, 0.58)):
            cols.append(G.convex(G.cyl_pts((sx * x, y, r), r + 0.01, 0.07, "X", 12), f"UCX_SM_KRK_KarnaRatha_{k:02d}"))
            k += 1
    meta = dict(title="Karna's war chariot (sun-gold and crimson ratha)",
                pivot="midway between the axles, on the ground; front toward -Y (Blender)",
                note="horse team from the repo (krk_horse_team) fits this origin: yoke 4.75 m ahead",
                use="static prop or vehicle body; wheels are part of the mesh")
    return o, cols, meta, 4096, dict(view_rot=(70, 0, -40), fill=0.68)


BUILDERS = {"gada": build_gada, "gandiva": build_gandiva, "ratha": build_ratha, "karna_ratha": build_karna_ratha}

if __name__ == "__main__":
    for key in WANT:
        reset()
        G.SURF_SCALE[0] = 1.0
        if key == "ratha":
            G.make_emblem_image(lambda x, y: P._emblem_mask("ape", x, y), 256 if FAST else 768, 2.2 / 1.15)
        elif key == "karna_ratha":
            G.make_emblem_image(lambda x, y: P._emblem_mask("sun", x, y), 256 if FAST else 768, 2.2 / 1.15)
        o, cols, meta, res, view = BUILDERS[key]()
        name = o.name[3:]
        out = os.path.join(OUT, name)
        os.makedirs(out, exist_ok=True)
        print(f"== {name}: {G.tri_count(o)} tris, dims {[round(d, 2) for d in o.dimensions]}")
        G.unwrap(o, 0.003 if res >= 4096 else 0.005)
        res = 512 if FAST else res
        paths = G.bake(o, res, out, name, ao_res=min(res, 1024))
        G.final_material(o, name, paths)
        meta["textures"] = {k: os.path.basename(v) for k, v in paths.items()}
        meta["texture_size"] = res
        G.export(o, cols, name, out, meta)
        G.render_preview(o, os.path.join(out, f"{name}_preview.png"), samples=16 if FAST else 96,
                         res=(700, 500) if FAST else (1600, 1100), **view)
