"""Weapons helpers on top of ipk: smooth sweeps with flat/lens sections, modulated lathes,
blades, fletching, gems, and a parametric seashell (shankha) surface.

Conventions for this folder (see README.md):
  * hand-held long weapons (bows, gadas, swords, spears, trishul, axes, arrows) stand upright
    along +Z with the PIVOT AT THE GRIP (arrows: at the nock); the striking end points to +Z;
    the face / edge plane is XZ and the front (-Y) is the side the viewer sees.
  * bows: limbs in the YZ plane, string on the archer side (+Y), back of the bow toward -Y.
  * quivers, conches and shields rest on Z=0 (shields: pivot at the hand-grip, face toward -Y).
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import ipk  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

# extra materials (plain values; survive GLB export)
ipk.PALETTE.update({
    "shell_white": ((0.93, 0.91, 0.86), 0.22, 0.0),
    "shell_cream": ((0.90, 0.80, 0.62), 0.25, 0.0),
    "shell_rose":  ((0.90, 0.66, 0.62), 0.25, 0.0),
    "shell_pearl": ((0.92, 0.91, 0.90), 0.15, 0.0),
    "shell_inner": ((0.93, 0.62, 0.45), 0.20, 0.0),
    "shell_rough": ((0.82, 0.78, 0.70), 0.55, 0.0),
    "feather_wht": ((0.88, 0.86, 0.80), 0.80, 0.0),
    "feather_gry": ((0.40, 0.38, 0.36), 0.80, 0.0),
    "feather_blk": ((0.06, 0.06, 0.07), 0.70, 0.0),
    "feather_red": ((0.50, 0.08, 0.05), 0.75, 0.0),
    "bowstring":   ((0.80, 0.74, 0.60), 0.70, 0.0),
    "sinew":       ((0.55, 0.40, 0.24), 0.70, 0.0),
    "hide":        ((0.30, 0.18, 0.09), 0.75, 0.0),
    "hide_dark":   ((0.20, 0.12, 0.07), 0.65, 0.0),
    "steel":       ((0.62, 0.63, 0.64), 0.28, 1.0),
    "steel_dark":  ((0.30, 0.31, 0.32), 0.40, 1.0),
    "bronze_dark": ((0.36, 0.24, 0.13), 0.45, 1.0),
    "gold_dark":   ((0.72, 0.42, 0.10), 0.38, 1.0),
    "reed":        ((0.70, 0.58, 0.36), 0.60, 0.0),
    "emerald":     ((0.02, 0.40, 0.15), 0.08, 0.0),
    "pearl":       ((0.95, 0.94, 0.90), 0.18, 0.0),
})

X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


# ------------------------------------------------------------------ curves
def catmull(ctrl, vals=None, n=6):
    """Catmull-Rom resample of control points (and per-point value tuples)."""
    P = [Vector(p) for p in ctrl]
    V = [tuple(v) if isinstance(v, (tuple, list)) else (v,) for v in vals] if vals else None
    out_p, out_v = [], []
    m = len(P)
    for i in range(m - 1):
        p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, m - 1)]
        steps = n if i < m - 2 else n + 1
        for s in range(steps):
            t = s / n
            t2, t3 = t * t, t * t * t
            q = 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 +
                       (-p0 + 3 * p1 - 3 * p2 + p3) * t3)
            out_p.append(q)
            if V:
                a, b = V[i], V[i + 1]
                out_v.append(tuple(x + (y - x) * t for x, y in zip(a, b)))
    return out_p, out_v


def section(segs, e=1.0):
    """Unit cross-section points (cx, cy); e=1 ellipse, e=2 diamond, 1.4-1.7 lens/blade."""
    out = []
    for i in range(segs):
        u = 2 * math.pi * i / segs
        c, s = math.cos(u), math.sin(u)
        out.append((math.copysign(abs(c) ** e, c) if e != 1 else c,
                    math.copysign(abs(s) ** e, s) if e != 1 else s))
    return out


def sweep(name, pts, rx, ry=None, material="teak", segs=10, side=X, e=1.0, cap=True, smooth=True,
          twist=None):
    """Sweep a cross-section along a polyline. rx/ry: scalar or per-point lists (half extents);
    rx is measured along `side` (projected), ry perpendicular. Radius ~0 at an end -> pointed."""
    pts = [Vector(p) for p in pts]
    n = len(pts)
    rx = rx if isinstance(rx, (list, tuple)) else [rx] * n
    ry = ry if ry is not None else rx
    ry = ry if isinstance(ry, (list, tuple)) else [ry] * n
    sec = section(segs, e)
    bm = bmesh.new()
    rings = []
    for k, p in enumerate(pts):
        a, b = pts[max(k - 1, 0)], pts[min(k + 1, n - 1)]
        t = (b - a).normalized()
        sd = Vector(side)
        u = sd - sd.dot(t) * t
        if u.length < 1e-6:
            u = Vector((0, 1, 0)) - Vector((0, 1, 0)).dot(t) * t
        u.normalize()
        v = t.cross(u).normalized()
        if twist:
            ang = twist[k]
            u, v = u * math.cos(ang) + v * math.sin(ang), v * math.cos(ang) - u * math.sin(ang)
        if rx[k] < 1e-6 and ry[k] < 1e-6:
            rings.append([bm.verts.new(p)])
        else:
            rings.append([bm.verts.new(p + rx[k] * cx * u + ry[k] * cy * v) for cx, cy in sec])
    for k in range(n - 1):
        A, B = rings[k], rings[k + 1]
        if len(A) == 1 and len(B) == 1:
            continue
        for i in range(segs):
            j = (i + 1) % segs
            if len(A) == 1:
                bm.faces.new((A[0], B[i], B[j]))
            elif len(B) == 1:
                bm.faces.new((A[i], A[j], B[0]))
            else:
                bm.faces.new((A[i], A[j], B[j], B[i]))
    if cap:
        if len(rings[0]) > 2:
            bm.faces.new(rings[0])
        if len(rings[-1]) > 2:
            bm.faces.new(list(reversed(rings[-1])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = ipk.obj_from_bm(name, bm, material)
    if smooth:
        ipk.smooth(ob, 50)
    return ob


def csweep(name, ctrl, vals, material, segs=10, n=6, side=X, e=1.0, cap=True, smooth=True):
    """Catmull-Rom smoothed sweep; vals = per-control (rx, ry)."""
    p, v = catmull(ctrl, vals, n)
    return sweep(name, p, [a[0] for a in v], [a[1] for a in v], material, segs, side, e, cap, smooth)


def rod(name, z0, z1, r, material, segs=12, r1=None, x=0.0, y=0.0):
    """Straight vertical rod (frustum) from z0 to z1."""
    return ipk.cyl(name, r, z1 - z0, (x, y, z0), material, segs, r2=r1)


def lathe(name, profile, material, segs=24, loc=(0, 0, 0), smooth=True, rot=(0, 0, 0)):
    ob = ipk.lathe(name, profile, material, segs, loc, True, rot)
    if smooth:
        ipk.smooth(ob, 50)
    return ob


def lathe_mod(name, profile, material, segs=32, mod=None, smooth=True):
    """Lathe with radial modulation r' = r * mod(theta, z) (ribs, flutes, petals)."""
    bm = bmesh.new()
    rings = []
    for (r, z) in profile:
        ring = []
        for i in range(segs):
            a = 2 * math.pi * i / segs
            rr = r * (mod(a, z) if mod else 1.0)
            ring.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), z)))
        rings.append(ring)
    for k in range(len(rings) - 1):
        for i in range(segs):
            j = (i + 1) % segs
            try:
                bm.faces.new((rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]))
            except ValueError:
                pass
    for ring in (rings[0], rings[-1]):
        try:
            bm.faces.new(ring)
        except ValueError:
            pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = ipk.obj_from_bm(name, bm, material)
    if smooth:
        ipk.smooth(ob, 50)
    return ob


def band(name, z, r, h=0.012, material="gold", segs=24, bead=0.0):
    """Collar band around a vertical rod at height z (centre), outer radius r."""
    d = h / 2
    prof = [(r * 0.86, z - d), (r, z - d * 0.6), (r + bead, z), (r, z + d * 0.6), (r * 0.86, z + d)]
    return lathe(name, prof, material, segs)


def gem(name, loc, r, material="ruby", segs=8, scale=(1, 1, 1)):
    ob = ipk.sphere(name, r, loc, material, segs, max(4, segs // 2), scale)
    ipk.smooth(ob, 80)
    return ob


def xform(ob, M):
    """Bake a matrix into the object's mesh (so later joins stay clean)."""
    ob.data.transform(M @ ob.matrix_basis)
    ob.matrix_basis = Matrix.Identity(4)
    return ob


def rotm(axis, ang):
    return Matrix.Rotation(ang, 4, axis)


def tr(x, y, z):
    return Matrix.Translation((x, y, z))


def flat_shape(name, pts2d, depth, material, plane="XZ", bevel=0.0, smooth=False):
    """Extrude a closed 2D outline in the XZ plane (default) by depth along Y (centred)."""
    ob = ipk.extrude_profile(name, pts2d, depth, material)
    if bevel:
        md = ob.modifiers.new("bev", "BEVEL")
        md.width = bevel
        md.segments = 1
        md.limit_method = "ANGLE"
    if smooth:
        ipk.smooth(ob, 35)
    return ob


def lens_plate(name, outline, thick_fn, material, side_axis="Y"):
    """A plate with a lens (sharpened) cross-section: outline in XZ (closed CCW), each vertex
    gets +/- thickness thick_fn(x, z) in Y; edges stay sharp (thickness 0 at the rim),
    built as a fan from the centroid ridge. Good for axe blades and broad leaf heads."""
    bm = bmesh.new()
    cx = sum(p[0] for p in outline) / len(outline)
    cz = sum(p[1] for p in outline) / len(outline)
    rim = [bm.verts.new((x, 0, z)) for x, z in outline]
    rings = 3
    front, back = [], []
    for k in range(1, rings + 1):
        f = 1 - k / (rings + 1)
        fr, bk = [], []
        for x, z in outline:
            px, pz = cx + (x - cx) * f, cz + (z - cz) * f
            th = thick_fn(px, pz) * (1 - f ** 2)
            fr.append(bm.verts.new((px, -th, pz)))
            bk.append(bm.verts.new((px, th, pz)))
        front.append(fr)
        back.append(bk)
    m = len(outline)
    for layers in (front, back):
        prev = rim
        for L in layers:
            for i in range(m):
                j = (i + 1) % m
                bm.faces.new((prev[i], prev[j], L[j], L[i]))
            prev = L
        bm.faces.new(prev)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = ipk.obj_from_bm(name, bm, material)
    ipk.smooth(ob, 30)
    return ob


# ------------------------------------------------------------------ arrow parts
def fletching(name, z0, length, height, material, r_shaft, count=3, start_ang=math.pi / 2, thick=0.0015,
              shape="parabolic"):
    """Feather vanes along +Z from z0 (rear end) to z0+length, radial around the shaft."""
    out = []
    for k in range(count):
        a = start_ang + 2 * math.pi * k / count
        pts = []
        N = 8
        for i in range(1, N):
            t = i / N
            if shape == "parabolic":
                h = height * math.sin(math.pi * min(1, t * 1.15)) ** 0.7 if t < 0.87 else height * (1 - t) / 0.13 * 0.6
            else:   # shield cut
                h = height * (0.55 + 0.45 * math.sin(math.pi * t)) if t < 0.95 else height * 0.3
            pts.append((r_shaft * 0.8 + h, z0 + t * length))
        pts += [(r_shaft * 0.8, z0 + length), (r_shaft * 0.8, z0)]
        outline = [(p[0], p[1]) for p in pts[:-2]] + [pts[-2], pts[-1]]
        ob = ipk.extrude_profile(name + str(k), outline, thick, material)
        xform(ob, rotm("Z", a))
        out.append(ob)
    return out


# ------------------------------------------------------------------ check renders
# Builders may set VIEW["views"] = [(label, elev, azim, centre_or_None, ortho_scale_or_None), ...]
# (centre None = bounding-box centre, scale None = fit the whole asset). Reset after every render.
VIEW = {}


def render_views(path, res=360, samples=12, views=None):
    from PIL import Image
    import bpy
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    lo, hi = ipk.bounds(meshes)
    size = hi - lo
    centre = (lo + hi) / 2
    span = max(size.x, size.y, size.z, 0.05)
    spec = VIEW.get("views") or [("front", 6, 0, None, None), ("3q", 25, 35, None, None),
                                 ("top", 89.9, 0, None, None)]
    VIEW.clear()
    ipk._setup_render(res, samples)
    gp = ipk.box("IPK_Ground", (span * 40, span * 40, 0.001), (centre.x, centre.y, lo.z - 0.0015), "ground")
    tiles, tmp = [], path + ".tmp"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for label, elev, azim, c, sc in spec:
        tgt = Vector(c) if c is not None else centre
        if sc is None:
            e, a = math.radians(elev), math.radians(azim)
            d = Vector((math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e)))
            # screen axes of the camera: fit the projected bounding box
            right = d.cross(Z).normalized() if abs(d.z) < 0.99 else X
            up = right.cross(d).normalized()
            cs = [Vector((x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
            w = max(abs((p - tgt).dot(right)) for p in cs) * 2
            h = max(abs((p - tgt).dot(up)) for p in cs) * 2
            sc = max(w, h, 0.03) * 1.12
        co = ipk._camera(tgt, span * 3 + 1, elev, azim, ortho=sc)
        bpy.context.scene.render.filepath = tmp + label + ".png"
        bpy.ops.render.render(write_still=True)
        tiles.append(Image.open(tmp + label + ".png").convert("RGB"))
        bpy.data.objects.remove(co)
        try:
            os.remove(tmp + label + ".png")
        except OSError:
            pass
    sheet = Image.new("RGB", (res * len(tiles), res))
    for i, t in enumerate(tiles):
        sheet.paste(t, (i * res, 0))
    sheet.save(path, quality=85)
    bpy.data.objects.remove(gp)
    return path


ipk.render_views = render_views
