"""wave-19 reviewer C helpers: bat-winged dragon, cone peak range."""
import math

import bmesh
from mathutils import Euler, Vector


def dragon(k, loc, rot_deg, body_m, wing_m, s=1.0, name="dragon", horn_m=None, spar_m=None):
    """bat-winged dragon built in a local frame (head toward -Y, wings along +-X, up +Z), then placed.
    Returns one joined object. Span about 13*s m, length about 9*s m."""
    import _agent1 as A1
    P = []
    spine = [(0, 5.5, 0.5), (0, 3.6, 0.2), (0, 1.6, 0.0), (0, 0.0, 0.05), (0, -1.1, 0.55), (0, -2.0, 1.15), (0, -2.8, 1.35)]
    radii = [0.04, 0.2, 0.48, 0.58, 0.36, 0.26, 0.22]
    P.append(A1.serpent_neck(k, [Vector(p) for p in spine], radii, body_m, name=name + "_spine", seg=14))
    P.append(k.sphere(name + "_head", 1.0, (0, -3.2, 1.3), body_m, seg=16, scale=(0.3, 0.62, 0.26)))
    P.append(k.sphere(name + "_jaw", 1.0, (0, -3.35, 1.08), body_m, seg=12, scale=(0.2, 0.5, 0.12)))
    hm = horn_m or body_m
    for sx in (-1, 1):
        P.append(A1.serpent_neck(k, [Vector((sx * 0.14, -3.0, 1.5)), Vector((sx * 0.3, -2.6, 1.85)), Vector((sx * 0.38, -2.2, 2.0))],
                                 [0.08, 0.05, 0.01], hm, name=f"{name}_horn{sx}", seg=8))
        # legs tucked under the belly
        P.append(A1.serpent_neck(k, [Vector((sx * 0.4, 0.2, -0.2)), Vector((sx * 0.55, 0.0, -0.8)), Vector((sx * 0.5, -0.5, -1.1))],
                                 [0.16, 0.1, 0.05], body_m, name=f"{name}_leg{sx}", seg=8))
    sm = spar_m or body_m
    for sx in (-1, 1):
        sh = Vector((sx * 0.45, -0.25, 0.35))
        el = Vector((sx * 2.4, 0.4, 1.8))
        wr = Vector((sx * 3.9, -0.3, 2.6))
        tips = [Vector((sx * 6.8, 0.3, 2.1)), Vector((sx * 6.4, 1.8, 0.7)), Vector((sx * 5.1, 2.8, -0.2)), Vector((sx * 3.2, 3.0, -0.35))]
        back = Vector((sx * 0.4, 2.0, 0.1))
        bm = bmesh.new()
        vw = bm.verts.new(wr)
        ring = []
        for i, t in enumerate(tips):
            ring.append(bm.verts.new(t))
            nxt = tips[i + 1] if i + 1 < len(tips) else back
            mid = (t + nxt) / 2
            ring.append(bm.verts.new(mid.lerp(wr, 0.28)))
        vb = bm.verts.new(back)
        ring.append(vb)
        for a, b in zip(ring[:-1], ring[1:]):
            bm.faces.new((vw, a, b))
        vs = bm.verts.new(sh)
        ve = bm.verts.new(el)
        bm.faces.new((vs, ve, vb))
        bm.faces.new((ve, vw, vb))
        P.append(k.mesh_obj(f"{name}_wing{sx}", bm, wing_m))
        P.append(A1.serpent_neck(k, [sh, el, wr], [0.14, 0.11, 0.08], sm, name=f"{name}_arm{sx}", seg=8))
        for i, t in enumerate(tips):
            P.append(A1.serpent_neck(k, [wr, t], [0.07, 0.015], sm, name=f"{name}_f{sx}{i}", seg=6))
    o = k.join(P, name)
    for v in o.data.vertices:
        v.co = v.co * s
    o.location = loc
    o.rotation_euler = Euler([math.radians(a) for a in rot_deg], "XYZ")
    return o


def peaks(k, spots, m, snow=None, seed=0, name="peak", z0=-3.0, sharp=0.06, disp=0.05):
    """cone peaks (x, y, r, h) sunk to z0 and lightly displaced; optional snow caps. Returns list of objects."""
    out = []
    for i, (x, y, r, h) in enumerate(spots):
        pk = k.cyl(f"{name}{i}", r, h, (x, y, z0), m, seg=28, r2=r * sharp, smooth=True)
        k.displace(pk, h * disp, 5.0, seed + i)
        out.append(pk)
        if snow is not None:
            out.append(k.cyl(f"{name}_cap{i}", r * 0.36, h * 0.36, (x, y - r * 0.05, z0 + h * 0.64 - 0.2), snow, seg=28,
                             r2=r * sharp * 0.5))
    return out
