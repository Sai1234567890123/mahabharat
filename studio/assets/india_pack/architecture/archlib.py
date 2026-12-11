"""Architecture helpers on top of ipk (India pack kit library).

Everything here builds plain bpy mesh objects through ipk so ipk.finish() can join them.
Carving is made to read through geometry: stacked mouldings (plathe), fluting, petal rings,
bead and dentil courses, stepped/rolled bracket profiles.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import ipk  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402

# extra palette entries for architecture
ipk.PALETTE.setdefault("marble_vein", ((0.80, 0.77, 0.70), 0.35, 0.0))
ipk.PALETTE.setdefault("sandstone_dk", ((0.50, 0.32, 0.20), 0.88, 0.0))
ipk.PALETTE.setdefault("cushion_red", ((0.50, 0.06, 0.05), 0.75, 0.0))
ipk.PALETTE.setdefault("timber_old", ((0.36, 0.24, 0.13), 0.80, 0.0))

# stone/trim pairs per material scheme
SCHEMES = {
    "sandstone": {"stone": "sandstone", "trim": "sandstone_lt", "accent": "sandstone_dk"},
    "marble": {"stone": "marble", "trim": "gold", "accent": "marble_vein"},
}


def plathe(name, prof, sides=4, material="sandstone", loc=(0, 0, 0), rot=0.0):
    """Polygonal lathe: revolve (apothem, z) profile with `sides` flat faces.
    Faces point along +-X/+-Y (for sides divisible by 4). rot adds extra rotation (rad)."""
    bm = bmesh.new()
    k = 1.0 / math.cos(math.pi / sides)
    rings = []
    for (a, z) in prof:
        ring = []
        for i in range(sides):
            ang = math.pi / sides + 2 * math.pi * i / sides + rot
            ring.append(bm.verts.new((a * k * math.cos(ang), a * k * math.sin(ang), z)))
        rings.append(ring)
    for q in range(len(rings) - 1):
        for i in range(sides):
            j = (i + 1) % sides
            try:
                bm.faces.new((rings[q][i], rings[q][j], rings[q + 1][j], rings[q + 1][i]))
            except ValueError:
                pass
    for ring in (rings[0], rings[-1]):
        try:
            bm.faces.new(ring)
        except ValueError:
            pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = ipk.obj_from_bm(name, bm, material)
    ob.location = loc
    return ob


def rlathe(name, prof, material="sandstone", loc=(0, 0, 0), segs=24, angle=35):
    """Round lathe with smooth shading and sharp edges kept."""
    ob = ipk.lathe(name, prof, material, segs=segs, loc=loc)
    ipk.smooth(ob, angle)
    return ob


def fluted(name, r0, r1, h, nfl=16, depth=0.025, material="sandstone", loc=(0, 0, 0), per=4, rings=3):
    """Fluted (scalloped) round shaft, radius r0 at bottom to r1 at top."""
    bm = bmesh.new()
    n = nfl * per
    vr = []
    for q in range(rings):
        t = q / (rings - 1)
        r = r0 + (r1 - r0) * t
        ring = []
        for i in range(n):
            th = 2 * math.pi * i / n
            rr = r - depth * (0.5 - 0.5 * math.cos(nfl * th)) ** 0.7
            ring.append(bm.verts.new((rr * math.cos(th), rr * math.sin(th), h * t)))
        vr.append(ring)
    for q in range(rings - 1):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((vr[q][i], vr[q][j], vr[q + 1][j], vr[q + 1][i]))
    bm.faces.new(vr[0])
    bm.faces.new(vr[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = ipk.obj_from_bm(name, bm, material)
    ob.location = loc
    ipk.smooth(ob, 60)
    return ob


def petal_ring(name, n, R, z, length, width, tilt_deg, material="sandstone", thick=0.25, segs=6, phase=0.0):
    """Ring of lotus petals (flattened spheres) around Z, tilted outward by tilt_deg from vertical
    (0 = upright, 90 = flat, >90 drooping)."""
    out = []
    t = math.radians(tilt_deg)
    for i in range(n):
        a = 2 * math.pi * (i + phase) / n
        # petal centre sits half a length out along its tilted axis
        cx = (R + math.sin(t) * length * 0.5) * math.cos(a)
        cy = (R + math.sin(t) * length * 0.5) * math.sin(a)
        cz = z + math.cos(t) * length * 0.5
        s = ipk.sphere(f"{name}{i}", 1.0, (cx, cy, cz), material, segs=segs, rings=4,
                       scale=(width * 0.5, width * thick * 0.5, length * 0.5))
        # local Z along petal, local X tangent, local Y radial (thin)
        s.rotation_euler = (-t, 0, a - math.pi / 2)
        ipk.smooth(s, 80)
        out.append(s)
    return out


def bead_ring(name, n, R, z, r, material="sandstone", square=False):
    """Course of beads around a circle (or square perimeter of half-width R if square)."""
    out = []
    for i in range(n):
        if square:
            # distribute along the square perimeter
            p = 8 * R * i / n
            side, d = int(p // (2 * R)), p % (2 * R) - R
            x, y = [(d, -R), (R, d), (-d, R), (-R, -d)][side]
        else:
            a = 2 * math.pi * i / n
            x, y = R * math.cos(a), R * math.sin(a)
        s = ipk.sphere(f"{name}{i}", r, (x, y, z), material, segs=6, rings=4)
        ipk.smooth(s, 80)
        out.append(s)
    return out


def dentils(name, half, z, h, n_side, depth=0.06, material="sandstone", w_frac=0.55):
    """Dentil course of small blocks around a square of half-width `half` (outer face)."""
    out = []
    step = 2 * half / n_side
    w = step * w_frac
    for side in range(4):
        for i in range(n_side):
            u = -half + (i + 0.5) * step
            if side == 0:
                loc, sz = (u, -half + depth / 2, z), (w, depth, h)
            elif side == 1:
                loc, sz = (half - depth / 2, u, z), (depth, w, h)
            elif side == 2:
                loc, sz = (u, half - depth / 2, z), (w, depth, h)
            else:
                loc, sz = (-half + depth / 2, u, z), (depth, w, h)
            out.append(ipk.box(f"{name}{side}_{i}", sz, loc, material))
    return out


def bracket_profile(L, h, rolls=3, base_w=0.0):
    """Outline (x,z) of a wave-roll (taranga) bracket arm pair spanning -L..L, top at z=h, bottom
    z=0 at the centre block of half-width base_w. The underside steps up in rounded rolls."""
    pts = []
    # top edge left->right
    pts.append((-L, h))
    pts.append((L, h))
    # right underside: from the tip back to the centre, stepping down in rounded rolls
    tip_h = h * 0.38
    step_w = (L - base_w) / rolls
    levels = [h - tip_h - (h - tip_h) * (k / rolls) for k in range(rolls + 1)]
    right = []
    for k in range(rolls):
        x0 = L - k * step_w
        x1 = x0 - step_w
        z0 = levels[k]
        z1 = levels[k + 1]
        # convex roll: drops down then curls inward
        for s in range(7):
            ang = math.pi / 2 * s / 6
            right.append((x0 - step_w * 0.8 * (1 - math.cos(ang)), z0 - (z0 - z1) * math.sin(ang)))
        right.append((x1, z1))
    right.append((base_w, 0.0))
    pts += right
    left = [(-x, z) for (x, z) in reversed(right)]
    pts += left
    # dedupe consecutive
    clean = []
    for p in pts:
        if not clean or (abs(clean[-1][0] - p[0]) > 1e-5 or abs(clean[-1][1] - p[1]) > 1e-5):
            clean.append(p)
    if abs(clean[0][0] - clean[-1][0]) < 1e-5 and abs(clean[0][1] - clean[-1][1]) < 1e-5:
        clean.pop()
    return clean


def clip_poly(pts, xmin):
    """Clip a closed 2D polygon (x, z) to the half-plane x >= xmin (Sutherland-Hodgman)."""
    out = []
    n = len(pts)
    for i in range(n):
        p, q = pts[i], pts[(i + 1) % n]
        pin, qin = p[0] >= xmin, q[0] >= xmin
        if pin:
            out.append(p)
        if pin != qin:
            t = (xmin - p[0]) / (q[0] - p[0])
            out.append((xmin, p[1] + t * (q[1] - p[1])))
    return out


def cross_bracket(name, L, h, width, z, material="sandstone", rolls=3, base_w=0.2, both=True, width_y=None):
    """Pair of crossing wave-roll brackets (full arm along X, two half arms along Y butting
    against it so no faces overlap), top at z+h."""
    pts = bracket_profile(L, h, rolls, base_w)
    out = [ipk.extrude_profile(name + "X", pts, width, material, loc=(0, 0, z))]
    if both:
        half = clip_poly(pts, width / 2)
        wy = width_y or width
        for k, rz in enumerate((math.pi / 2, -math.pi / 2)):
            out.append(ipk.extrude_profile(f"{name}Y{k}", half, wy, material, loc=(0, 0, z), rot=(0, 0, rz)))
    return out


def arc_band(name, L, z0, rise, thick, depth, material, n=24, droop=0.0):
    """Curved architrave: a beam of length L whose centreline rises by `rise` at the centre
    (parabola); ends droop by `droop`. thick = vertical thickness, depth = Y depth."""
    top, bot = [], []
    for i in range(n + 1):
        x = -L / 2 + L * i / n
        u = 2 * x / L
        zc = z0 + rise * (1 - u * u) - droop * u ** 4
        top.append((x, zc + thick / 2))
        bot.append((x, zc - thick / 2))
    pts = top + list(reversed(bot))
    return ipk.extrude_profile(name, pts, depth, material)


def spiral_tube(name, cx, cz, y, r_out, turns=2.2, r_tube=0.03, material="sandstone", n=40, flip=1):
    """Flat spiral volute (in the XZ plane at depth y) made of a tube."""
    pts = []
    for i in range(n + 1):
        t = i / n
        a = flip * 2 * math.pi * turns * t
        r = r_out * (1 - 0.85 * t)
        pts.append((cx + r * math.cos(a), y, cz + r * math.sin(a)))
    ob = ipk.tube(name, pts, r_tube, material, segs=6)
    ipk.smooth(ob, 80)
    return ob


def garland(name, x0, x1, z, sag, y, r, material, n=10, axis="X"):
    """Hanging chain/garland loop between two points on a face."""
    pts = []
    for i in range(n + 1):
        t = i / n
        u = x0 + (x1 - x0) * t
        zz = z - sag * math.sin(math.pi * t)
        pts.append((u, y, zz) if axis == "X" else (y, u, zz))
    ob = ipk.tube(name, pts, r, material, segs=6)
    ipk.smooth(ob, 80)
    return ob


def kalash(name, x, y, z, s=1.0, material="gold"):
    """Finial pot-and-spike (kalasha) of height ~0.9*s."""
    p = [(0.0, 0.0), (0.14, 0.0), (0.06, 0.06), (0.17, 0.18), (0.2, 0.3), (0.12, 0.44), (0.06, 0.48),
         (0.11, 0.53), (0.05, 0.58), (0.035, 0.8), (0.0, 0.9)]
    return rlathe(name, [(a * s, b * s) for a, b in p], material, loc=(x, y, z), segs=16)


def amalaka(name, x, y, z, r, material, ribs=16):
    """Ribbed cushion-stone (amalaka): fluted squashed disc of radius r, height 0.4 r."""
    bm = bmesh.new()
    n = ribs * 3
    prof = [(0.35, 0.0), (0.85, 0.06), (1.0, 0.2), (0.85, 0.34), (0.35, 0.4)]
    rings = []
    for (pr, pz) in prof:
        ring = []
        for i in range(n):
            th = 2 * math.pi * i / n
            rr = pr * r * (1 - 0.07 * (0.5 - 0.5 * math.cos(ribs * th)))
            ring.append(bm.verts.new((x + rr * math.cos(th), y + rr * math.sin(th), z + pz * r)))
        rings.append(ring)
    for q in range(len(rings) - 1):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((rings[q][i], rings[q][j], rings[q + 1][j], rings[q + 1][i]))
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = ipk.obj_from_bm(name, bm, material)
    ipk.smooth(ob, 50)
    return ob


def moulded_plinth(name, w, h, material, sides=4, d=None, loc=(0, 0, 0)):
    """Adhishthana-style moulded base: upana slab, jagati, kumuda (rounded), kantha recess,
    pattika band. Square in plan (half-width w/2). Height h."""
    a = w / 2
    f = [  # (apothem fraction, z fraction)
        (1.00, 0.00), (1.00, 0.12), (0.95, 0.14), (0.95, 0.28), (0.98, 0.30),
        (0.98, 0.36), (1.00, 0.42), (1.00, 0.50), (0.97, 0.56), (0.90, 0.60),
        (0.88, 0.62), (0.88, 0.74), (0.93, 0.76), (0.96, 0.78), (0.96, 0.92), (0.92, 0.94), (0.92, 1.00)]
    return plathe(name, [(a * u, h * v) for u, v in f], sides, material, loc=loc)


def moulding_run(name, L, prof, material, loc=(0, 0, 0), rot_z=0.0, front_only=False):
    """Straight moulding: extrude a side profile (y_out, z) along X for length L.
    prof is a list of (projection, z) from back (y=0) to the front face; returns object
    whose back face is at y=0 and front projects toward -Y."""
    pts = [(0.0, prof[0][1])] + [(-p, z) for p, z in prof] + [(0.0, prof[-1][1])]
    # build in (x=y_out, z) plane then extrude along "Y" and rotate so extrusion runs along X
    pts2 = []
    for x, z in pts:
        if not pts2 or abs(pts2[-1][0] - x) > 1e-6 or abs(pts2[-1][1] - z) > 1e-6:
            pts2.append((x, z))
    if abs(pts2[0][0] - pts2[-1][0]) < 1e-6 and abs(pts2[0][1] - pts2[-1][1]) < 1e-6:
        pts2.pop()
    ob = ipk.extrude_profile(name, pts2, L, material, loc=loc, rot=(0, 0, math.pi / 2 + rot_z))
    return ob


def stairs(name, w, n, rise, run, material, loc=(0, 0, 0), bevel=0.0):
    """Solid stair flight climbing toward +Y, first riser at y=0. Each tread is a block down to z=0."""
    x0, y0, z0 = loc
    out = []
    for i in range(n):
        h = rise * (i + 1)
        out.append(ipk.box(f"{name}{i}", (w, run, h), (x0, y0 + run * (i + 0.5), z0), material, bevel=bevel))
    return out


def ring_wall(name, r_in, r_out, z0, z1, a0, a1, material, segs=48):
    """Partial cylindrical wall between angles a0..a1 (radians, counter-clockwise), closed solid."""
    import bmesh as _bm
    bm = _bm.new()
    n = max(2, int(segs * (a1 - a0) / (2 * math.pi)) + 1)
    cols = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        c, s = math.cos(a), math.sin(a)
        cols.append([bm.verts.new((r_in * c, r_in * s, z0)), bm.verts.new((r_out * c, r_out * s, z0)),
                     bm.verts.new((r_out * c, r_out * s, z1)), bm.verts.new((r_in * c, r_in * s, z1))])
    for i in range(n):
        p, q = cols[i], cols[i + 1]
        for k in range(4):
            k2 = (k + 1) % 4
            bm.faces.new((p[k], p[k2], q[k2], q[k]))
    bm.faces.new(cols[0])
    bm.faces.new(list(reversed(cols[-1])))
    _bm.ops.recalc_face_normals(bm, faces=bm.faces)
    return ipk.obj_from_bm(name, bm, material)


def pattern_panel(name, w, h, cell, hole_fn, thick, material, n=16, loc=(0, 0, 0)):
    """Pierced lattice (jali) sheet w x h in the XZ plane (bottom centre at loc), cells of size
    `cell`, each pierced by a hole whose radius at angle t is hole_fn(t) * cell/2. Solidified to
    `thick` along Y (centred)."""
    import bmesh as _bm
    bm = _bm.new()
    nx, nz = int(round(w / cell)), int(round(h / cell))
    cw, ch = w / nx, h / nz
    for i in range(nx):
        for j in range(nz):
            cx = -w / 2 + (i + 0.5) * cw
            cz = (j + 0.5) * ch
            outer, inner = [], []
            for k in range(n):
                t = 2 * math.pi * k / n
                c, s = math.cos(t), math.sin(t)
                m = max(abs(c), abs(s))
                outer.append(bm.verts.new((cx + c / m * cw / 2, 0, cz + s / m * ch / 2)))
                r = hole_fn(t)
                inner.append(bm.verts.new((cx + c * r * cw / 2, 0, cz + s * r * ch / 2)))
            for k in range(n):
                k2 = (k + 1) % n
                bm.faces.new((outer[k], outer[k2], inner[k2], inner[k]))
    _bm.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    # solidify by extruding the sheet
    geom = _bm.ops.extrude_face_region(bm, geom=list(bm.faces))
    verts = [e for e in geom["geom"] if isinstance(e, _bm.types.BMVert)]
    _bm.ops.translate(bm, vec=(0, thick, 0), verts=verts)
    _bm.ops.translate(bm, vec=(0, -thick / 2, 0), verts=list(bm.verts))
    _bm.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = ipk.obj_from_bm(name, bm, material)
    ob.location = loc
    return ob
