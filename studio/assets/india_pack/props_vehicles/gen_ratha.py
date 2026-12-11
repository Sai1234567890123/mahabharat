"""Mahabharata war ratha (two-wheeled period chariot), rigged.

Our own period design (not the four-wheeled hero chariot in world/kurukshetra/hero): two big spoked wheels
with iron tyres and bronze naves, a carved car box with railings and a high curved breastwork, single pole
(isha) rising to a yoke (yuga) for four horses abreast, a flagstaff (dhvaja) with a banner and an umbrella
socket. One skinned mesh SM_<name> on armature ARM_<name>:

    root -> wheel_L, wheel_R (spin about their own Y axis = world X), yoke,
            banner (yaw at the staff top) -> banner_1 -> banner_2 -> banner_3 (cloth segments)

Test action <name>_Test, frames 1-49 at 24 fps: each wheel turns one revolution forward (-Y travel),
the banner sways in two cycles (loops cleanly). Front is -Y; the chariot's own left wheel is +X.

    python3 gen_ratha.py [out_dir] [--only IPK_Veh_Ratha_Royal] [--no-render]
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vlib  # noqa: E402
from vlib import ipk, bpy, Vector, rod, slab, panel_between, turned_post, lotus_bud, rosette, wheel, band  # noqa

FPS = 24
FRAMES = 48


def ratha(v):
    R = v["R"]
    track = v["track"]
    bw = v["bw"]
    axle_y = 0.12
    yr, ys, yf = 0.62, -0.28, -0.86
    z0 = R + 0.08                      # underside of the floor
    fz = z0 + 0.08                     # top of the floor (standing level)
    m = v["mat"]
    body, wl, wr, yoke, banner_parts = [], [], [], [], []
    P = "R_"

    # ---------------- wheels
    for side, lst in ((1, wl), (-1, wr)):
        parts = wheel(P + f"w{side}", R, v["spokes"], v["wwidth"], felloe=m["felloe"], tyre="iron", hub=m["hub"],
                      spoke=m["spoke"], clad=m.get("clad"), hub_len=0.40)
        for o in parts:
            o.location = Vector(o.location) + Vector((side * track, axle_y, R))
        lst += parts
        # linch pin through the axle end, outboard of the nave (static, on the body)
        xo = side * (track + 0.25)
        body.append(rod(P + f"linch{side}", (xo, axle_y, R - 0.12), (xo, axle_y, R + 0.12), 0.014, "iron", segs=6))
        body.append(ipk.smooth(ipk.sphere(P + f"linchk{side}", 0.026, loc=(xo, axle_y, R + 0.12),
                                          material=m["hub"], segs=10, rings=5)))

    # ---------------- axle and axle bed
    body.append(rod(P + "axle", (-(track + 0.30), axle_y, R), (track + 0.30, axle_y, R), 0.05, "iron", segs=12))
    body.append(ipk.box(P + "bed", (bw * 1.8, 0.24, z0 - (R - 0.07)), (0, axle_y, R - 0.07), m["floor"], bevel=0.01))
    for sx in (-1, 1):  # axle clamps
        body.append(ipk.box(P + f"clamp{sx}", (0.07, 0.28, 0.16), (sx * bw * 0.75, axle_y, R - 0.09), m["trim"]))

    # ---------------- floor
    nside = 4
    narc = 8
    path = []          # railing path: left rear -> left side -> front arc -> right side -> right rear
    for i in range(nside):
        y = yr - (yr - ys) * i / nside
        path.append((-bw, y))
    for k in range(narc + 1):
        th = math.pi + math.pi * k / narc
        path.append((bw * math.cos(th), ys + (ys - yf) * math.sin(th)))
    for i in range(1, nside + 1):
        y = ys + (yr - ys) * i / nside
        path.append((bw, y))
    outline = path[:]  # closed by the rear edge
    body.append(slab(P + "floor", outline, z0, fz - z0, m["floor"]))
    # floor edge moulding
    body.append(ipk.tube(P + "floormould", [(x * 1.01, y if abs(y - yr) > 1e-6 else y + 0.005, fz - 0.035) for x, y in path]
                         + [(-bw * 1.01, yr + 0.005, fz - 0.035)], 0.03, m["trim"], segs=8))

    def H(x, y):
        """Rail height above the floor."""
        if y >= ys:
            return v["h_rear"] + (v["h_side"] - v["h_rear"]) * (yr - y) / (yr - ys)
        f = (ys - y) / (ys - yf)
        return v["h_side"] + (v["h_front"] - v["h_side"]) * math.sqrt(max(f, 0))

    cen = Vector((0, (yr + yf) / 2, 0))
    top_pts = []
    for k, (x, y) in enumerate(path):
        h = H(x, y)
        top_pts.append((x, y, fz + h))
        body.append(turned_post(P + f"post{k}", h + 0.02, v["post_r"], m["post"], segs=10, loc=(x, y, fz),
                                style=v["post_style"]))
    # rails
    body.append(ipk.smooth(ipk.tube(P + "toprail", top_pts, v["rail_r"], m["rail"], segs=10)))
    body.append(ipk.smooth(ipk.tube(P + "botrail", [(x, y, fz + 0.07) for x, y in path], v["rail_r"] * 0.7, m["rail"], segs=8)))
    if v["panels"]:
        body.append(ipk.smooth(ipk.tube(P + "midrail", [(x, y, fz + min(H(x, y), v["h_side"]) * 0.78) for x, y in path],
                                        v["rail_r"] * 0.6, m["rail"], segs=8)))
    # panels / lattice between posts
    for k in range(len(path) - 1):
        a, b = path[k], path[k + 1]
        hz = min(H(*a), H(*b))
        mid = Vector(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0))
        seg = Vector((b[0] - a[0], b[1] - a[1], 0))
        nrm = Vector((seg.y, -seg.x, 0)).normalized()
        if nrm.dot(mid - cen) < 0:
            nrm = -nrm
        if v["panels"]:
            ptop = fz + hz * 0.78 - 0.03
            body.append(panel_between(P + f"panel{k}", a, b, fz + 0.09, ptop, 0.022, m["panel"]))
            if v["rosettes"]:
                c = mid + nrm * 0.014
                c.z = fz + 0.09 + (ptop - fz - 0.09) * 0.5
                rr = min(0.085, (ptop - fz - 0.09) * 0.32)
                body.append(rosette(P + f"ros{k}", rr, tuple(c), normal=tuple(nrm), material=m["trim"]))
                # thin gold frame lines on the enamel
                for zz in (fz + 0.105, ptop - 0.015):
                    fr = panel_between(P + f"fr{k}_{zz:.2f}", a, b, zz, zz + 0.012, 0.03, m["trim"])
                    body.append(fr)
        else:
            # light open lattice: two crossed braces
            z1, z2 = fz + 0.10, fz + hz - 0.04
            body.append(rod(P + f"brA{k}", (a[0], a[1], z1), (b[0], b[1], z2), 0.012, m["rail"], segs=6))
            body.append(rod(P + f"brB{k}", (a[0], a[1], z2), (b[0], b[1], z1), 0.012, m["rail"], segs=6))
    # finials on the breastwork and the rear posts
    fr_idx = nside + narc // 2
    for k in (0, len(path) - 1, nside, nside + narc):
        x, y, z = top_pts[k]
        body.append(lotus_bud(P + f"bud{k}", v["post_r"] * 1.5, (x, y, z - 0.005), m["trim"]))
    x, y, z = top_pts[fr_idx]
    body.append(lotus_bud(P + "budfront", v["post_r"] * 2.2, (x, y, z - 0.005), m["trim"]))
    if v.get("sun_boss"):
        body += vlib.emblem_sun(P + "sun", 0.17, (0, yf - 0.035, fz + v["h_side"] * 0.45), (0, -1, 0), m["trim"])
    # charioteer's low seat-board at the front, warrior stands behind
    body.append(ipk.box(P + "seatboard", (bw * 0.9, 0.30, 0.06), (0, ys + 0.05, fz + 0.30), m["floor"], bevel=0.01))
    for sx in (-1, 1):
        body.append(rod(P + f"seatleg{sx}", (sx * bw * 0.35, ys + 0.05, fz), (sx * bw * 0.35, ys + 0.05, fz + 0.30),
                        0.025, m["post"], segs=8))
    if v.get("rug"):
        # silk rug with a gold border on the standing floor, and a cushion on the charioteer's seat-board
        cx_, cy_ = 0.0, (yr + yf) / 2
        for nm, k, zz, mt in (("rugedge", 0.90, 0.006, "fringe_gold"), ("rug", 0.84, 0.010, v["rug"])):
            pts = [(cx_ + (x - cx_) * k, cy_ + (y - cy_) * k) for x, y in outline]
            pts = list(reversed(pts)) if sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] *
                                             pts[i][1] for i in range(len(pts))) < 0 else pts
            body.append(slab(P + nm, pts, fz, zz, mt))
        body.append(ipk.box(P + "seatcushion", (bw * 0.84, 0.26, 0.07), (0, ys + 0.05, fz + 0.36), v["rug"], bevel=0.025))
        for sx in (-1, 1):
            body.append(ipk.smooth(ipk.lathe(P + f"tassel{sx}", [(0, 0), (0.018, 0.012), (0.02, 0.06), (0.008, 0.075),
                                                                (0, 0.08)], "fringe_gold", segs=8,
                                             loc=(sx * bw * 0.42, ys + 0.05 - 0.13, fz + 0.31))))
    # rear step
    body.append(ipk.box(P + "step", (0.46, 0.20, 0.04), (0, yr + 0.08, fz - 0.42), m["floor"], bevel=0.006))
    for sx in (-1, 1):
        body.append(rod(P + f"stephang{sx}", (sx * 0.2, yr + 0.08, fz - 0.42), (sx * 0.2, yr - 0.02, z0),
                        0.016, m["trim"], segs=6))
    # quiver brackets on the outer sides (royal)
    if v.get("quivers"):
        for sx in (-1, 1):
            q0 = Vector((sx * (bw + 0.08), 0.15, fz + 0.05))
            q1 = Vector((sx * (bw + 0.13), -0.05, fz + 0.85))
            body.append(rod(P + f"quiv{sx}", q0, q1, 0.075, m["panel"], segs=12))
            body.append(band(P + f"quivb{sx}a", q0 + (q1 - q0) * 0.15, q1, 0.08, m["trim"]))
            body.append(band(P + f"quivb{sx}b", q0 + (q1 - q0) * 0.92, q1, 0.08, m["trim"]))
            body.append(rod(P + f"quivarm{sx}", (sx * bw, 0.10, fz + 0.45), q0 + (q1 - q0) * 0.5, 0.012, m["trim"], segs=6))

    # ---------------- pole (isha)
    yoke_y = v["yoke_y"]
    yz = v["yoke_z"]
    pole = [(0, yr - 0.05, z0 - 0.05), (0, 0.0, z0 - 0.06), (0, yf, z0 - 0.04), (0, yf - 0.6, z0 + 0.0),
            (0, yf - 1.3, z0 + 0.10), (0, (yf + yoke_y) / 2 - 0.4, (z0 + yz) / 2 + 0.12), (0, yoke_y + 0.35, yz - 0.02),
            (0, yoke_y, yz), (0, yoke_y - 0.30, yz + 0.06)]
    body.append(ipk.smooth(ipk.tube(P + "pole", pole, v["pole_r"], m["pole"], segs=12)))
    for k in (2, 3, 4, 5, 6):
        body.append(band(P + f"poleband{k}", pole[k], pole[k + 1], v["pole_r"] * 1.12, m["trim"]))
    tip = Vector(pole[-1])
    body.append(ipk.smooth(ipk.lathe(P + "poletip", [(0, 0), (v["pole_r"] * 1.2, 0), (v["pole_r"] * 1.5, 0.05),
                                                     (v["pole_r"] * 0.9, 0.12), (v["pole_r"] * 1.1, 0.16), (0, 0.30)],
                                     m["trim"], segs=12, loc=tuple(tip), rot=tuple(vlib.rot_to((0, -1, 0.35))))))

    # ---------------- yoke (yuga) for four horses abreast
    yw = v["yoke_w"]
    ypts = [(x, yoke_y, yz + 0.07 + 0.07 * (x / yw) ** 2) for x in [yw * (i / 10 - 1) * 1.0 for i in range(21)]]
    yoke.append(ipk.smooth(ipk.tube(P + "yokebar", ypts, 0.05, m["pole"], segs=10)))
    for s in (-1, 1):
        yoke.append(lotus_bud(P + f"yokeend{s}", 0.045, (s * yw, yoke_y, yz + 0.14), m["trim"]))
    for i, xc in enumerate([-0.75 * yw, -0.25 * yw, 0.25 * yw, 0.75 * yw]):
        zc = yz + 0.07 + 0.07 * (xc / yw) ** 2
        sad = [(xc - 0.17, yoke_y, zc - 0.30), (xc - 0.15, yoke_y, zc - 0.10), (xc - 0.08, yoke_y, zc + 0.02),
               (xc, yoke_y, zc + 0.05), (xc + 0.08, yoke_y, zc + 0.02), (xc + 0.15, yoke_y, zc - 0.10),
               (xc + 0.17, yoke_y, zc - 0.30)]
        yoke.append(ipk.smooth(ipk.tube(P + f"saddle{i}", sad, 0.028, m["hub"], segs=8)))
        for s in (-1, 1):
            yoke.append(ipk.smooth(ipk.sphere(P + f"sadk{i}{s}", 0.035, loc=(xc + s * 0.17, yoke_y, zc - 0.31),
                                              material=m["hub"], segs=10, rings=5)))
        # terret (rein ring) on top
        tr = ipk.torus(P + f"terret{i}", 0.05, 0.01, loc=(xc, yoke_y, zc + 0.11), material=m["trim"], segs=16,
                       rsegs=5, rot=(math.pi / 2, 0, 0))
        yoke.append(ipk.smooth(tr))
    yoke.append(ipk.torus(P + "yokelash", 0.07, 0.022, loc=(0, yoke_y, yz + 0.03), material="rope", segs=16, rsegs=6,
                          rot=(math.pi / 2, 0, 0)))

    # ---------------- flagstaff (dhvaja) at the rear-left, umbrella socket at the rear-right
    sx_, sy_ = bw - 0.05, yr - 0.07          # +X is the chariot's own left
    SH = v["staff_h"]
    body.append(ipk.smooth(ipk.lathe(P + "staffsock", [(0, 0), (0.07, 0), (0.07, 0.04), (0.06, 0.06), (0.06, 0.50),
                                                         (0.075, 0.53), (0.075, 0.57), (0, 0.57)], m["hub"], segs=14,
                                     loc=(sx_, sy_, fz))))
    body.append(rod(P + "staff", (sx_, sy_, fz), (sx_, sy_, SH), 0.045, m["staff"], segs=12, r2=0.032))
    nb = int((SH - fz - 0.6) / 0.55)
    for i in range(nb):
        z = fz + 0.75 + i * 0.55
        r = 0.045 - (0.013) * (z - fz) / (SH - fz)
        body.append(ipk.smooth(ipk.torus(P + f"staffband{i}", r + 0.004, 0.008, loc=(sx_, sy_, z), material=m["trim"],
                                         segs=14, rsegs=5)))
    body.append(ipk.smooth(ipk.lathe(P + "stafffin", [(0, 0), (0.05, 0), (0.07, 0.05), (0.075, 0.10), (0.05, 0.15),
                                                        (0.03, 0.17), (0.04, 0.20), (0.012, 0.24), (0.010, 0.48),
                                                        (0, 0.52)], m["trim"], segs=14, loc=(sx_, sy_, SH))))
    # banner hangs from a short crossbar just under the finial and streams back (+Y)
    btop = SH - 0.08
    bL, bD = v["banner_L"], v["banner_D"]
    bf = vlib.banner_fn((sx_ + 0.0, sy_ + 0.04, btop), bL, bD, wave=v.get("wave", 0.10), swallow=0.22)
    cloth = vlib.cloth_grid(P + "banner", bf, 18, 6, v["banner_mat"], thick=0.008)
    banner_parts.append(cloth)
    if v.get("banner_emblem") in ("sun", "ape"):
        u0, w0 = 0.42, 0.5
        c = Vector(bf(u0, w0))
        tang = Vector(bf(u0 + 0.02, w0)) - Vector(bf(u0 - 0.02, w0))
        side = Vector((0, 0, 1)).cross(tang).normalized()
        for sgn in (-1, 1):
            if v["banner_emblem"] == "sun":
                banner_parts += vlib.emblem_sun(P + f"bsun{sgn}", bD * 0.30, tuple(c + side * sgn * 0.022),
                                                tuple(side * sgn), "gold")
            else:
                banner_parts += vlib.emblem_ape(P + f"bape{sgn}", bD * 0.27, tuple(c + side * sgn * 0.022),
                                                tuple(side * sgn), "gold", field=v["banner_mat"])
    if v.get("banner_emblem") == "palm":
        from mathutils import Matrix
        c = Vector(bf(0.40, 0.5))
        tang = Vector(bf(0.42, 0.5)) - Vector(bf(0.38, 0.5))
        side = Vector((0, 0, 1)).cross(tang).normalized()
        h = bD * 0.66
        for sgn in (-1, 1):
            pp = vlib.emblem_palm(P + f"bpalm{sgn}", h, tuple(c - Vector((0, 0, h * 0.52))), "gold")
            M = (Matrix.Translation(c + side * sgn * 0.012) @ Matrix.Rotation(math.atan2(tang.y, tang.x), 4, "Z") @
                 Matrix.Translation(-c))
            bpy.context.view_layer.update()     # make matrix_world reflect the new objects' loc/rot first
            for o in pp:
                o.matrix_world = M @ o.matrix_world
            banner_parts += pp
    body.append(rod(P + "bannerbar", (sx_, sy_ - 0.04, btop + 0.02), (sx_, sy_ + 0.10, btop + 0.02), 0.012, m["trim"], segs=6))
    # umbrella socket
    ux, uy = -(bw - 0.05), yr - 0.07
    body.append(ipk.smooth(ipk.lathe(P + "umbsock", [(0, 0), (0.065, 0), (0.065, 0.04), (0.05, 0.06), (0.05, 0.95),
                                                       (0.07, 0.98), (0.07, 1.04), (0.035, 1.04), (0.035, 0.99),
                                                       (0, 0.99)], m["hub"], segs=14, loc=(ux, uy, fz))))
    if v.get("umbrella"):
        from gen_regalia import canopy
        uz = fz + v["umbrella"]
        body.append(rod(P + "umbstaff", (ux, uy, fz + 0.2), (ux, uy, uz + 0.30), 0.024, "ivory", segs=10))
        cp = canopy(P + "umb", 0.85, uz, 0.32, "silk_white", "gold", ribs=16, fringe_drop=0.10)
        for o in cp:
            o.location = Vector(o.location) + Vector((ux, uy, 0))
        body += cp
        body.append(lotus_bud(P + "umbfin", 0.05, (ux, uy, uz + 0.30), "gold"))
    body.append(rod(P + "umbbrace", (ux, uy, fz + 0.75), (ux + 0.02, uy - 0.12, fz + H(ux, uy - 0.12) - 0.01), 0.012,
                    m["trim"], segs=6))

    if v.get("canopy"):
        # processional canopy: four slender posts from the car to a silk dome with gold fringe and marigold swags
        CH = v["canopy"]
        zc = fz + CH
        cps = [path[1], path[nside + 2], path[nside + narc - 2], path[-2]]
        for k, (x, y) in enumerate(cps):
            body.append(turned_post(P + f"cpost{k}", CH, 0.026, m["trim"], segs=10, loc=(x, y, fz), style="vase"))
        cy = (yr + yf) / 2 + 0.05
        chx, chy = bw + 0.14, (yr - yf) / 2 + 0.10
        ring = [(x, y + cy, zc) for x, y, _ in vlib.superellipse_pts(chx, chy, 48, 3.2)]
        body.append(ipk.smooth(ipk.tube(P + "cring", ring + [ring[0]], 0.035, m["trim"], segs=8)))
        dome = vlib.rect_dome(P + "cdome", chx + 0.04, chy + 0.04, 0.62, zc + 0.02,
                              [(1.0, 0.0), (1.03, 0.07), (0.96, 0.28), (0.78, 0.55), (0.48, 0.80), (0.16, 0.96),
                               (0.0, 1.0)], v.get("canopy_mat", "silk_red"), segs=48, power=3.2)
        dome.location = (0, cy, 0)
        body.append(dome)
        fr = vlib.fringe(P + "cfringe", [(x, y + cy, zc + 0.03) for x, y, _ in
                                         vlib.superellipse_pts(chx + 0.045, chy + 0.045, 64, 3.2)], 0.12, "fringe_gold",
                         tooth=0.045)
        body.append(fr)
        body.append(ipk.smooth(ipk.lathe(P + "cfin", [(0, 0), (0.10, 0), (0.07, 0.06), (0.10, 0.13), (0.05, 0.20),
                                                      (0.02, 0.23), (0.01, 0.42), (0, 0.45)], m["trim"], segs=14,
                                         loc=(0, cy, zc + 0.62))))
        sw = [(x, y + cy, zc - 0.02) for x, y, _ in vlib.superellipse_pts(chx, chy, 12, 3.2)]
        body += vlib.garland(P + "swag", sw + [sw[0]], r=0.03, sag=0.16, n=9)
    # ---------------- armature + skin
    bones = [
        ("root", (0, 0, 0), (0, 0, 0.6), None),
        ("wheel_L", (track, axle_y, R), (track + 0.4, axle_y, R), "root"),
        ("wheel_R", (-track, axle_y, R), (-track + 0.4, axle_y, R), "root"),
        ("yoke", (0, yoke_y, yz + 0.07), (0, yoke_y - 0.4, yz + 0.07), "root"),
        ("banner", (sx_, sy_ + 0.04, btop), (sx_, sy_ + 0.04, btop + 0.3), "root"),
    ]
    seg = bL / 3
    for i in range(3):
        bones.append((f"banner_{i + 1}", (sx_, sy_ + 0.04 + seg * i, btop), (sx_, sy_ + 0.04 + seg * (i + 1), btop),
                      "banner" if i == 0 else f"banner_{i}"))
    name = v["name"]
    arm = vlib.make_armature("ARM_" + name, bones)
    y0 = sy_ + 0.04

    def wban(co):
        t = max(0.0, min(1.0, (co.y - y0) / bL))
        ws = [max(0.0, 1 - abs(t - (i + 0.5) / 3) * 3) for i in range(3)]
        if t < 1 / 6:
            ws[0] = 1.0
        if t > 5 / 6:
            ws[2] = 1.0
        out = [(f"banner_{i + 1}", w) for i, w in enumerate(ws)]
        if t < 0.06:
            out.append(("banner", 1.0 - t / 0.06))
        s = sum(w for _, w in out)
        return [(b, w / s) for b, w in out]

    sk = vlib.skin_join(name, [(body, "root"), (wl, "wheel_L"), (wr, "wheel_R"), (yoke, "yoke"),
                               (banner_parts, wban)], arm)
    # ---------------- test action
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 1, FRAMES + 1
    pb = arm.pose.bones
    for f in range(1, FRAMES + 2, 4):
        t = (f - 1) / FRAMES
        for wb in ("wheel_L", "wheel_R"):
            pb[wb].rotation_euler = (0, 2 * math.pi * t, 0)
            pb[wb].keyframe_insert("rotation_euler", index=1, frame=f)
        for i in range(3):
            a = (0.10 + 0.07 * i) * math.sin(2 * math.pi * 2 * t - 0.9 * i)
            pb[f"banner_{i + 1}"].rotation_euler = (0.04 * math.sin(2 * math.pi * 2 * t - 0.9 * i + 1.0), 0, a)
            pb[f"banner_{i + 1}"].keyframe_insert("rotation_euler", frame=f)
        pb["banner"].rotation_euler = (0, 0, 0.08 * math.sin(2 * math.pi * t))
        pb["banner"].keyframe_insert("rotation_euler", index=2, frame=f)
        pb["yoke"].rotation_euler = (0.025 * math.sin(2 * math.pi * 2 * t), 0, 0)
        pb["yoke"].keyframe_insert("rotation_euler", index=0, frame=f)
    arm.animation_data.action.name = name + "_Test"
    if v.get("sink"):
        wheel_sink_action(arm, name, track, axle_y)
    sc.frame_set(1)
    return sk


def wheel_sink_action(arm, name, track, axle_y, frames=72):
    """Second action <name>_WheelSink (frames 1-73, 3 s): the chariot's left wheel sinks into the earth (the car rolls
    about the right wheel's ground contact by 7 degrees and settles 5 cm), then the wheels rock as if being heaved
    free; the banner keeps a slow sway. Stored on an NLA track so the glTF exporter writes both actions."""
    from mathutils import Matrix
    test = arm.animation_data.action
    sink = bpy.data.actions.new(name + "_WheelSink")
    arm.animation_data.action = sink
    pb = arm.pose.bones
    rest = {b.name: b.matrix_local.copy() for b in arm.data.bones}
    pivot = Vector((-track, axle_y, 0.0))

    def basis(bone, D):
        R = rest[bone]
        return R.inverted() @ D @ R

    for f in range(1, frames + 2, 3):
        t = (f - 1) / frames
        s = min(1.0, t / 0.55)
        s = s * s * (3 - 2 * s)                       # smoothstep into the sunk pose
        th = math.radians(7.0) * s
        D = Matrix.Translation(Vector((0, 0, -0.05 * s))) @ Matrix.Translation(pivot) @ \
            Matrix.Rotation(th, 4, "Y") @ Matrix.Translation(-pivot)
        pb["root"].matrix_basis = basis("root", D)
        pb["root"].keyframe_insert("location", frame=f)
        pb["root"].keyframe_insert("rotation_euler", frame=f)
        rock = 0.0 if t < 0.55 else math.radians(12) * math.sin(2 * math.pi * 2 * (t - 0.55) / 0.45) * \
            min(1.0, (t - 0.55) / 0.1)
        for wb, k in (("wheel_L", 1.0), ("wheel_R", 0.6)):
            pb[wb].rotation_euler = (0, rock * k + 0.15 * s, 0)
            pb[wb].keyframe_insert("rotation_euler", index=1, frame=f)
        for i in range(3):
            a = (0.05 + 0.04 * i) * math.sin(2 * math.pi * t - 0.9 * i)
            pb[f"banner_{i + 1}"].rotation_euler = (0, 0, a)
            pb[f"banner_{i + 1}"].keyframe_insert("rotation_euler", index=2, frame=f)
    tr = arm.animation_data.nla_tracks.new()
    tr.name = "WheelSink"
    tr.strips.new(sink.name, 1, sink)
    arm.animation_data.action = test
    for b in pb:
        b.matrix_basis = Matrix.Identity(4)


def loose_wheel(v):
    """Spare or broken royal ratha wheel as a standalone prop (for the Abhimanyu and Karna wheel beats)."""
    import mathutils
    import bmesh
    R = v["R"]
    m = MAT_ROYAL
    parts = wheel("lw", R, v["spokes"], 0.12, felloe=m["felloe"], tyre="iron", hub=m["hub"], spoke=m["spoke"],
                  clad=m["clad"], hub_len=0.40)
    if v.get("broken"):
        a0, a1 = math.radians(20), math.radians(75)      # shattered arc of the felloe
        keep = []
        for o in parts:
            nm = o.name
            if any(k in nm for k in ("_felloe", "_tyre", "_clad")):
                bm = bmesh.new()
                bm.from_mesh(o.data)
                # lathe/torus rotated (0, 90deg, 0): local (x, y) -> world (z = -x, y = y)
                kill = [vt for vt in bm.verts if a0 < math.atan2(-vt.co.x, vt.co.y) < a1]
                bmesh.ops.delete(bm, geom=kill, context="VERTS")
                bm.to_mesh(o.data)
                bm.free()
                keep.append(o)
            elif "_spoke" in nm:
                a = o.rotation_euler.x + math.pi / 2
                a = math.atan2(math.sin(a), math.cos(a))
                # wheel-plane angle of this spoke measured like the felloe cut (local frame of the lathe)
                if a0 - 0.2 < a < a1 + 0.2:
                    k = int(nm.split("spoke")[-1])
                    if k % 2 == 0:
                        o.scale = (1, 1, 0.35 + 0.1 * (k % 3))    # snapped stub
                        keep.append(o)
                    else:
                        bpy.data.objects.remove(o)
                else:
                    keep.append(o)
            elif "_clamp" in nm:
                a = math.atan2(o.location.z, o.location.y)
                if a0 < a < a1:
                    bpy.data.objects.remove(o)
                else:
                    keep.append(o)
            else:
                keep.append(o)
        parts = keep
        bpy.context.view_layer.update()
        M = mathutils.Matrix.Rotation(math.radians(8), 4, "X") @ mathutils.Matrix.Rotation(math.pi / 2, 4, "Y")
    else:
        bpy.context.view_layer.update()
        M = mathutils.Matrix.Rotation(math.pi / 2, 4, "Z")
    for o in parts:
        o.matrix_world = M @ o.matrix_world
    bpy.context.view_layer.update()
    lo, hi = ipk.bounds(parts)
    for o in parts:
        o.location = Vector(o.location) - Vector((0, 0, lo.z))
    if v.get("broken"):
        # splinters of the shattered felloe lying on the ground beside the gap
        for i in range(5):
            a = a0 + (a1 - a0) * (i + 0.5) / 5
            q = M @ Vector((0, (R + 0.12 + 0.06 * (i % 2)) * math.cos(a), (R + 0.12) * math.sin(a)))
            sp = ipk.box(f"splinter{i}", (0.05, 0.035, 0.20 + 0.05 * i), material=m["felloe"] if i % 2 else "teak")
            sp.location = (q.x, q.y, 0.018)
            sp.rotation_euler = (math.pi / 2, 0, a + 0.7 * i)
            parts.append(sp)
    return vlib.join_static(v["name"], parts)


MAT_ROYAL = dict(felloe="enamel_blk", spoke="enamel_blk", hub="bronze", clad="gold", floor="teak_dark", post="gold",
                 rail="gold", panel="enamel_blk", trim="gold", pole="enamel_blk", staff="enamel_blk")
MAT_PLAIN = dict(felloe="sal_wood", spoke="sal_wood", hub="bronze", floor="sal_wood", post="sal_wood", rail="sal_wood",
                 panel="wicker", trim="iron", pole="sal_wood", staff="teak")
MAT_UTTARA = dict(felloe="lacquer_red", spoke="lacquer_red", hub="brass", clad="brass", floor="teak", post="brass",
                  rail="brass", panel="lacquer_red", trim="brass", pole="lacquer_red", staff="lacquer_red")

BASE = dict(R=0.86, spokes=16, wwidth=0.12, track=1.08, bw=0.74, h_rear=0.55, h_side=0.85, h_front=1.10,
            post_r=0.032, rail_r=0.034, post_style="vase", panels=True, rosettes=True, pole_r=0.068,
            yoke_y=-3.55, yoke_z=1.32, yoke_w=1.45, staff_h=6.2, banner_L=1.6, banner_D=0.80, quivers=True,
            sun_boss=True)

VARIANTS = {
    "IPK_Veh_Ratha_Royal": (dict(BASE, name="IPK_Veh_Ratha_Royal", mat=MAT_ROYAL, banner_mat="silk_red", rug="silk_red"),
                            "Royal war ratha: carved gold with black enamel, 16-spoke wheels (1.72 m) with iron tyres "
                            "and bronze naves, sun boss on the breastwork, quivers, dhvaja with red banner, umbrella "
                            "socket, red silk rug with gold border and seat cushion (every variant but Plain has a rug in its "
                            "colours). Rigged: root, wheel_L/R, yoke, banner + 3 cloth bones; action _Test (48 f)."),
    "IPK_Veh_Ratha_Plain": (dict(BASE, name="IPK_Veh_Ratha_Plain", mat=MAT_PLAIN, banner_mat="cotton", R=0.80,
                                 spokes=12, track=1.0, bw=0.68, post_style="plain", rosettes=False, quivers=False,
                                 sun_boss=False, staff_h=4.3, banner_L=1.0, banner_D=0.5, h_front=0.95),
                            "Plain wooden ratha for rank-and-file warriors: sal wood, wicker side panels, 12-spoke "
                            "wheels, iron fittings, short staff with a cotton pennant. Same rig and test action."),
    "IPK_Veh_Ratha_Uttara": (dict(BASE, name="IPK_Veh_Ratha_Uttara", mat=MAT_UTTARA, banner_mat="silk_blue", rug="silk_blue", R=0.72,
                                  spokes=12, wwidth=0.10, track=0.95, bw=0.60, panels=False, rosettes=False,
                                  quivers=False, sun_boss=False, post_r=0.026, rail_r=0.026, pole_r=0.058,
                                  h_front=0.95, h_side=0.75, staff_h=5.0, banner_L=1.3, banner_D=0.62, yoke_y=-3.35),
                             "Uttara's lighter chariot (Virata): open brass lattice car, red lacquer wheels (1.44 m), "
                             "slimmer pole, blue banner (swap for the ape standard in the Gograhana scenes). Same rig."),
    "IPK_Veh_Ratha_Karna": (dict(BASE, name="IPK_Veh_Ratha_Karna", mat=dict(MAT_ROYAL, panel="lacquer_red",
                                                                         spoke="gold_dark", felloe="teak_dark"),
                                 banner_mat="silk_saffron_deep", banner_emblem="sun", wave=0.03, umbrella=2.45,
                                 sink=True, rug="silk_saffron_deep"),
                            "Karna's ratha (Jaitra-style): gold with red-lacquer panels, gold-dark spokes, saffron banner "
                            "with a gold sun on both faces, white royal chhatra in the umbrella socket. Same rig: the "
                            "wheels are separate bones. Second action _WheelSink (72 f): the left wheel sinks as the car rolls 7 "
                            "degrees about the right wheel, then the wheels rock (the curse beat)."),
    "IPK_Veh_Ratha_Arjuna": (dict(BASE, name="IPK_Veh_Ratha_Arjuna",
                                  mat=dict(MAT_ROYAL, felloe="silver_steel", spoke="silver_steel", clad="gold",
                                           post="silver_steel", panel="lacquer_green", pole="silver_steel",
                                           staff="silver_steel", hub="gold"),
                                  banner_mat="silk_green_deep", banner_emblem="ape", wave=0.03, banner_L=1.8, rug="silk_green_deep",
                                  banner_D=0.92, staff_h=6.6),
                             "Arjuna's ratha (Kapidhvaja, Nandighosha): silver-steel wheels, posts and pole with gold "
                             "rails, cladding and naves, deep green lacquer panels with gold rosettes, tall silver staff "
                             "with the green ape-badge banner on both faces (no umbrella: Krishna drives). Same rig and "
                             "test action; matches the series armour colours (silver-steel with gold, green sash)."),
    "IPK_Veh_Ratha_Bhishma": (dict(BASE, name="IPK_Veh_Ratha_Bhishma",
                                   mat=dict(MAT_ROYAL, felloe="silver", spoke="ivory", clad="silver", hub="silver",
                                            post="silver", rail="gold", panel="ivory", trim="gold", pole="ivory",
                                            staff="silver", floor="teak"),
                                   banner_mat="silk_white", banner_emblem="palm", wave=0.03, umbrella=2.45, rug="silk_blue",
                                   staff_h=6.8, banner_L=1.8, banner_D=0.92),
                              "Bhishma's ratha: silver and ivory with gold rails and rosettes, ivory pole and spokes, "
                              "white silk banner with a gold palmyra palm on both faces (Taladhvaja), white royal "
                              "chhatra. Same rig and test action."),
    "IPK_Veh_Ratha_Processional": (dict(BASE, name="IPK_Veh_Ratha_Processional", mat=dict(MAT_ROYAL, panel="lacquer_red"),
                                        banner_mat="silk_white", quivers=False, canopy=2.05, canopy_mat="silk_red", rug="silk_red",
                                        staff_h=6.4),
                                   "Processional / coronation ratha (Yudhishthira's abhisheka, Krishna's peace mission): "
                                   "the royal gold-and-enamel car with red-lacquer panels, no quivers, four gold posts "
                                   "carrying a red silk dome with gold fringe, kalash finial and marigold swags; white "
                                   "banner. Same rig and test action (the canopy is on the root bone)."),
}

WHEELS = {
    "IPK_Prop_RathaWheel_Spare": (loose_wheel, dict(name="IPK_Prop_RathaWheel_Spare", R=0.86, spokes=16),
                                  "Spare royal ratha wheel (same as the rigged chariot's): 1.72 m, 16 black-enamel spokes, "
                                  "gold-clad felloe, iron tyre, bronze nave; stands upright, face toward -Y."),
    "IPK_Prop_RathaWheel_Broken": (loose_wheel, dict(name="IPK_Prop_RathaWheel_Broken", R=0.86, spokes=16, broken=True),
                                   "Shattered ratha wheel lying almost flat: a 55-degree arc of felloe and tyre gone, "
                                   "snapped spoke stubs, splinters (Abhimanyu's last stand)."),
}

if __name__ == "__main__":
    B = {k: (ratha, v, n) for k, (v, n) in VARIANTS.items()}
    B.update(WHEELS)
    ipk.run_cli(B, HERE)
