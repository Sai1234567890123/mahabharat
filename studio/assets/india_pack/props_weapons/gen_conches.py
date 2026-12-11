"""Shankha conches: the six named conches of the Gita plus a temple conch and a dakshinavarti.

The shell is a true coiled surface (logarithmic-spiral whorls, Raup-style), not a lathe:
whorls grow by a constant ratio per turn, the cross-section stretches into a siphonal canal that
runs to the shell axis, the outer lip flares at the aperture, and shoulder knobs and spiral cords
are added as modulations. Metal fittings (mouthpiece at the apex, canal cap, bands that follow the
whorl, gems) are placed on the surface. The conch rests on its back on Z=0, aperture up, apex
(mouthpiece) toward +X. Run: python3 gen_conches.py [out_dir] [--only A,B] [--no-render]
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wlib as W  # noqa: E402
from wlib import ipk, bmesh, Vector  # noqa: E402


class Shell:
    def __init__(self, v):
        self.v = v
        self.q = v.get("q", 1.85)                  # growth per whorl
        self.b = math.log(self.q) / (2 * math.pi)
        self.whorls = v.get("whorls", 6.0)
        self.R0, self.H0 = v.get("R0", 0.30), v.get("H0", 0.80)
        self.a, self.c = v.get("a", 0.33), v.get("c", 0.42)
        self.canal = v.get("canal", 1.5)
        self.hand = 1  # sinistral shells are built dextral and mirrored at the end (see conch())

    def k(self, th):
        return math.exp(self.b * th)

    def centre(self, th):
        k = self.k(th)
        return Vector((self.R0 * k * math.cos(th), self.hand * self.R0 * k * math.sin(th), -self.H0 * k))

    def P(self, th, s, off=0.0):
        v = self.v
        k = self.k(th)
        cs, sn = math.cos(s), math.sin(s)
        # knobs on the shoulder, spiral cords, lip flare
        mod = 1.0
        ka = v.get("knob", 0.0)
        if ka:
            nk = v.get("knob_n", 9)
            mod += ka * max(0.0, math.cos(nk * th)) ** 4 * math.exp(-((s - v.get("knob_s", 0.75)) / 0.38) ** 2)
        ca = v.get("cord", 0.0)
        if ca and cs > -0.3:
            mod += ca * math.sin(v.get("cord_n", 14) * s)
        span = v.get("flare_span", 0.9)
        if th > -span and cs > -0.2:
            t = (th + span) / span
            mod += v.get("flare", 0.0) * t * t * max(0.0, cs + 0.2)
        down = max(0.0, -sn)
        pinch = 1.0 - v.get("pinch", 0.75) * down ** 2      # narrows the section into a slim canal
        dr = self.a * k * cs * mod * pinch - self.R0 * k * down ** 3 * v.get("canal_in", 1.0)
        # the siphonal canal grows slower than the whorl (k**p), so successive canals stack into one
        # tapering spout along the axis instead of leaving the last half-whorl as a thin fin
        kc = k ** self.v.get("canal_p", 0.0)
        dz = self.c * sn * (k + kc * self.canal * down ** 3) * (1 + 0.3 * (mod - 1))
        er = Vector((math.cos(th), self.hand * math.sin(th), 0.0))
        p = self.centre(th) + er * dr + Vector((0, 0, dz))
        if off:
            p = p + self.N(th, s) * off
        return p

    def N(self, th, s):
        e = 1e-3
        du = self.P(th + e, s) - self.P(th - e, s)
        dv = self.P(th, s + e) - self.P(th, s - e)
        n = du.cross(dv)
        if n.length < 1e-12:
            return Vector((0, 0, 1))
        n.normalize()
        c = self.centre(th)
        if n.dot(self.P(th, s) - c) < 0:
            n = -n
        return n

    def thetas(self):
        tmax = self.whorls * 2 * math.pi
        out, th = [], -tmax
        while th < 0:
            out.append(th)
            fine = th > -2 * math.pi * self.v.get("fine_whorls", 1.6)
            th += 2 * math.pi / (self.v.get("res_hi", 44) if fine else self.v.get("res_lo", 20))
        out.append(0.0)
        return out


def build_shell(sh, v):
    S = v.get("segs", 22)
    ths = sh.thetas()
    bm = bmesh.new()
    i0 = next(i for i, th in enumerate(ths) if th >= -2 * math.pi * v.get("wall_whorls", 1.15))

    def part(lo, hi, apex_cap):
        bm = bmesh.new()
        rings = [[bm.verts.new(sh.P(th, 2 * math.pi * i / S)) for i in range(S)] for th in ths[lo:hi]]
        for r0, r1 in zip(rings, rings[1:]):
            for i in range(S):
                j = (i + 1) % S
                bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
        if apex_cap:
            apex = bm.verts.new(sh.centre(ths[0]))
            for i in range(S):
                bm.faces.new((apex, rings[0][(i + 1) % S], rings[0][i]))
        return bm

    late = part(i0, len(ths), False)
    # self-intersecting whorls confuse recalc_face_normals: orient by the body whorl instead
    late.normal_update()
    score = 0.0
    for f in late.faces:
        c = f.calc_center_median()
        score += f.normal.dot(c - sh.centre(0.0)) if c.z < -sh.H0 * 0.3 else 0.0
    flip = score < 0
    early = part(0, i0 + 1, True)
    for bm in (late, early):
        if flip:
            for f in bm.faces:
                f.normal_flip()
    shell = ipk.obj_from_bm("shell", late, v["shell"])
    ipk.smooth(shell, 70)
    spire = ipk.obj_from_bm("spire", early, v["shell"])
    ipk.smooth(spire, 70)
    # wall thickness on the body whorl: the lip gets a real edge and the inside shows the inner colour
    shell.data.materials.append(ipk.mat(v.get("inner", "shell_inner")))
    so = shell.modifiers.new("wall", "SOLIDIFY")
    so.thickness = v.get("wall", 0.05) * sh.a
    so.offset = -1.0
    so.material_offset = 1
    so.material_offset_rim = 0
    so.use_even_offset = False
    # aperture: rolled lip + recessed glossy interior
    bm = bmesh.new()
    last = [sh.P(0.0, 2 * math.pi * i / S) for i in range(S)]
    c = sum(last, Vector()) / S
    t = Vector((0, sh.hand * 1.0, 0)).normalized()  # aperture faces the growth direction
    depth = sh.a * 0.55
    inner = [c + (p - c) * 0.80 - t * depth * 0.5 for p in last]
    deep = [c + (p - c) * 0.45 - t * depth for p in last]
    inner = [c + (p - c) * 0.70 - t * depth * 0.6 for p in last]
    R = [[bm.verts.new(p) for p in ring] for ring in (inner, deep)]
    for r0, r1 in zip(R, R[1:]):
        for i in range(S):
            j = (i + 1) % S
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    ctr = bm.verts.new(c - t * depth * 1.1)
    for i in range(S):
        bm.faces.new((R[-1][i], R[-1][(i + 1) % S], ctr))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # recalc may point the plug inward or outward; make normals face the opening (+t)
    me_ob = ipk.obj_from_bm("aperture", bm, v.get("inner", "shell_inner"))
    me = me_ob.data
    avg = sum((p.normal for p in me.polygons), Vector())
    if avg.dot(t) < 0:
        me.flip_normals()
    ipk.smooth(me_ob, 70)
    # rolled lip in shell on the outer half of the aperture rim; optional metal edging over it
    idx = [i for i in range(S) if math.cos(2 * math.pi * i / S) > -0.5]
    idx.sort(key=lambda i: math.sin(2 * math.pi * i / S))
    pts = [sh.P(0.0, 2 * math.pi * i / S) for i in idx]
    n = len(pts)
    rr = [0.045 * sh.a * (0.35 + 0.65 * math.sin(math.pi * (k + 0.5) / n)) for k in range(n)]
    W.sweep("liproll", pts, rr, rr, v["shell"], 8)
    if v.get("lip"):
        W.sweep("lip", pts, [r * 1.12 for r in rr], [r * 0.6 for r in rr], v["lip"], 8)
    # siphonal spout: a solid tapering cone along the axis under the open canal groove
    zb = min(vt.co.z for vt in shell.data.vertices)

    zj = -sh.H0 - sh.c * 0.6
    rj = v.get("spout_r", 0.34) * sh.a
    prof = []
    for i in range(9):
        t = i / 8
        z = zj + (zb - zj) * t
        r = rj * (1 - t) ** 0.8 + 0.07 * sh.a * t
        prof.append((r, z))
    prof = [(0.0, zj + 0.1 * sh.a)] + prof + [(0.0, zb - 0.01 * sh.a)]
    W.lathe("spout", prof, v["shell"], 18, loc=(0, 0, 0))
    return shell


def max_r(objs, z0, z1):
    m = 0.0
    for o in objs:
        for vt in o.data.vertices:
            if z0 <= vt.co.z <= z1:
                m = max(m, math.hypot(vt.co.x, vt.co.y))
    return m


def conch(v):
    sh = Shell(v)
    shell = build_shell(sh, v)
    zs = [vt.co.z for o in ("shell", "spire") for vt in ipk.bpy.data.objects[o].data.vertices]
    ztop, zbot = max(zs), min(zs)
    H = ztop - zbot
    fit = v.get("fit")
    if fit:
        # mouthpiece over the apex
        d = H * v.get("mouth_len", 0.06)
        r = max_r([ipk.bpy.data.objects["spire"]], ztop - d, ztop) + 0.012 * H
        W.lathe("mouth", [(0.0, ztop + 0.05 * H), (r * 0.42, ztop + 0.05 * H), (r * 0.40, ztop + 0.03 * H),
                          (r * 0.55, ztop + 0.015 * H), (r * 0.75, ztop), (r * 0.95, ztop - d * 0.6), (r * 1.04, ztop - d),
                          (r * 1.10, ztop - d * 1.05), (r * 0.95, ztop - d * 1.12)], fit, 24)
        ipk.smooth(ipk.torus("mouth_ring", r * 0.46, r * 0.08, (0, 0, ztop + 0.045 * H), fit, 20, 6))
        if v.get("canal_cap"):
            d2 = H * 0.055
            r2 = max_r([shell], zbot, zbot + d2) + 0.01 * H
            W.lathe("canal", [(0.0, zbot - 0.03 * H), (r2 * 0.4, zbot - 0.028 * H), (r2 * 0.8, zbot), (r2, zbot + d2 * 0.7),
                              (r2 * 1.06, zbot + d2), (r2 * 0.9, zbot + d2 * 1.1)], fit, 20)
    # bands that follow the whorl at a fixed section angle
    for k, (s_ang, th0, th1, rad, mat) in enumerate(v.get("bands", [])):
        n = max(8, int((th1 - th0) / (2 * math.pi) * 56))
        pts = [sh.P(th0 + (th1 - th0) * i / n, s_ang, off=rad * sh.a * 0.6) for i in range(n + 1)]
        W.sweep(f"band{k}", pts, rad * sh.a, rad * sh.a * 0.55, mat, 8, side=Vector((0, 0, 1)))
    # gems along a whorl line
    for k, (s_ang, th0, th1, cnt, size, mat) in enumerate(v.get("gems", [])):
        for i in range(cnt):
            th = th0 + (th1 - th0) * (i + 0.5) / cnt
            p = sh.P(th, s_ang, off=size * sh.a * 0.7)
            W.gem(f"gem{k}_{i}", p, size * sh.a, mat, 10)
            if v.get("gem_setting"):
                q = sh.P(th, s_ang, off=size * sh.a * 0.2)
                n = sh.N(th, s_ang)
                st = ipk.torus(f"set{k}_{i}", size * sh.a * 1.15, size * sh.a * 0.28, (0, 0, 0), v["gem_setting"], 16, 6)
                W.xform(st, W.tr(*q) @ Vector((0, 0, 1)).rotation_difference(n).to_matrix().to_4x4())
                ipk.smooth(st)
    # flowers (Manipushpaka): a gem with petal gems around it
    for k, (s_ang, th, size, cmat, pmat) in enumerate(v.get("flowers", [])):
        p = sh.P(th, s_ang, off=size * sh.a * 0.6)
        n = sh.N(th, s_ang)
        W.gem(f"fc{k}", p, size * sh.a, cmat, 10)
        u = n.cross(Vector((0, 0, 1)))
        if u.length < 1e-3:
            u = Vector((1, 0, 0))
        u.normalize()
        w = n.cross(u)
        for j in range(6):
            a = 2 * math.pi * j / 6
            pp = sh.P(th, s_ang, off=size * sh.a * 0.35) + (u * math.cos(a) + w * math.sin(a)) * size * sh.a * 1.9
            W.gem(f"fp{k}_{j}", pp, size * sh.a * 0.7, pmat, 8, (1, 1, 1))
    # scale to length, lay on its back with the aperture up and the apex toward +X
    L = v["L"]
    sc = L / H
    M = W.rotm("Y", math.pi / 2) @ W.rotm("Z", math.pi / 2)
    M = W.rotm("X", math.radians(v.get("roll", 0.0))) @ M
    M = W.Matrix.Diagonal((sc, sc, sc, 1.0)) @ M @ W.tr(0, 0, -(ztop + zbot) / 2)
    objs = [o for o in ipk.bpy.context.scene.objects if o.type == "MESH"]
    for o in objs:
        W.xform(o, M)
    if v.get("sinistral"):
        for o in objs:
            W.xform(o, W.Matrix.Diagonal((1.0, -1.0, 1.0, 1.0)))
            o.data.flip_normals()
    lo, hi = ipk.bounds(objs)
    for o in objs:
        W.xform(o, W.tr(-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z))
    W.VIEW["views"] = [("side", 8, 0, None, None), ("aperture", 55, 25, None, None),
                       ("mouth", 20, 60, None, None)]
    return ipk.finish(v["name"])


T = 2 * math.pi
CONCHES = {
    "IPK_Shankha_Panchajanya": (conch, dict(
        name="IPK_Shankha_Panchajanya", L=0.38, shell="shell_white", knob=0.15, knob_n=9, cord=0.012,
        fit="gold", canal_cap=True, lip="gold",
        bands=[(0.05, -T * 1.0, -0.25, 0.06, "gold"), (-0.9, -T * 0.95, -0.3, 0.045, "gold")],
        gems=[(0.05, -T * 0.92, -0.45, 9, 0.07, "ruby"), (-0.9, -T * 0.85, -0.5, 7, 0.05, "emerald")],
        gem_setting="gold"),
        "Krishna's Panchajanya, 0.38 m: large white coiled conch, gold mouthpiece and canal cap, gold lip, "
        "two gold bands following the body whorl set with rubies and emeralds."),
    "IPK_Shankha_Devadatta": (conch, dict(
        name="IPK_Shankha_Devadatta", L=0.33, shell="shell_pearl", knob=0.12, knob_n=10, cord=0.010,
        fit="silver", canal_cap=True, lip="silver",
        bands=[(0.25, -T * 1.0, -0.3, 0.05, "silver"), (-0.6, -T * 0.9, -0.35, 0.05, "silver")],
        gems=[(0.25, -T * 0.9, -0.5, 7, 0.065, "lapis")], gem_setting="silver"),
        "Arjuna's Devadatta, 0.33 m: pearl-white conch with silver mouthpiece, lip and bands set with blue "
        "lapis stones."),
    "IPK_Shankha_Paundra": (conch, dict(
        name="IPK_Shankha_Paundra", L=0.52, shell="shell_rough", knob=0.32, knob_n=8, knob_s=0.8, cord=0.03,
        cord_n=12, flare=0.03, res_hi=72, fit="iron", canal_cap=True, mouth_len=0.06,
        bands=[(-0.3, -T * 1.05, -0.2, 0.075, "iron"), (-1.1, -T * 0.9, -0.35, 0.07, "iron")]),
        "Bhima's Paundra, 0.52 m: huge, heavy, rough-ribbed conch with big shoulder knobs and plain iron "
        "mouthpiece, canal cap and bands."),
    "IPK_Shankha_Anantavijaya": (conch, dict(
        name="IPK_Shankha_Anantavijaya", L=0.35, shell="shell_white", q=1.75, H0=0.95, a=0.29, c=0.44,
        canal=1.9, knob=0.06, knob_n=11, cord=0.006, fit="gold", canal_cap=True, lip="gold",
        bands=[(0.15, -T * 1.05, -0.2, 0.04, "gold"), (-0.35, -T * 1.0, -0.25, 0.04, "gold"),
               (-0.85, -T * 0.9, -0.3, 0.04, "gold")]),
        "Yudhishthira's Anantavijaya, 0.35 m: slender, elegant, smooth white conch with three fine gold "
        "bands, gold mouthpiece and lip."),
    "IPK_Shankha_Sughosha": (conch, dict(
        name="IPK_Shankha_Sughosha", L=0.29, shell="shell_cream", knob=0.13, knob_n=9, cord=0.012,
        fit="silver", lip="silver",
        bands=[(0.1, -T * 1.0, -0.3, 0.05, "silver")],
        gems=[(0.1, -T * 0.9, -0.5, 6, 0.06, "pearl")], gem_setting="silver"),
        "Nakula's Sughosha, 0.29 m: cream conch with silver mouthpiece, lip and a pearl-set silver band "
        "(pairs with Manipushpaka)."),
    "IPK_Shankha_Manipushpaka": (conch, dict(
        name="IPK_Shankha_Manipushpaka", L=0.29, shell="shell_rose", inner="shell_white", knob=0.13, knob_n=9,
        cord=0.012, fit="gold", lip="gold",
        bands=[(0.1, -T * 1.0, -0.3, 0.045, "gold")],
        flowers=[(-0.35, -T * 0.75, 0.085, "ruby", "pearl"), (-0.35, -T * 0.45, 0.085, "ruby", "pearl"),
                 (-0.35, -T * 0.15, 0.085, "ruby", "pearl")]),
        "Sahadeva's Manipushpaka ('jewel-flower'), 0.29 m: rose conch with gold mouthpiece, lip and band and "
        "three jewel flowers of rubies and pearls (pairs with Sughosha)."),
    "IPK_Shankha_Temple": (conch, dict(
        name="IPK_Shankha_Temple", L=0.22, shell="shell_white", knob=0.14, knob_n=9, cord=0.01, fit="brass",
        mouth_len=0.08),
        "Plain temple / household conch, 0.22 m, with a brass mouthpiece. Puja and court dressing."),
    "IPK_Shankha_Dakshinavarti": (conch, dict(
        name="IPK_Shankha_Dakshinavarti", L=0.24, shell="shell_cream", sinistral=True, roll=35, knob=0.09, knob_n=10,
        cord=0.008, fit="gold", canal_cap=True, lip="gold",
        bands=[(0.1, -T * 1.0, -0.3, 0.05, "gold")], gems=[(0.1, -T * 0.9, -0.5, 5, 0.06, "ruby")],
        gem_setting="gold"),
        "Dakshinavarti (right-turning, mirror-coiled) sacred conch, 0.24 m, gold-mounted with rubies; for "
        "shrine and treasury scenes."),
}

if __name__ == "__main__":
    ipk.run_cli(CONCHES, HERE)
