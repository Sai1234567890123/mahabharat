"""Village and court extras: bullock cart (shakata, rigged wheels), elephant howdah, war drum (dundubhi) on
its stand, temple-cart (ratha yatra) wheel.

    python3 gen_extras.py [out_dir] [--only IPK_Veh_Shakata_Open] [--no-render]
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vlib  # noqa: E402
from vlib import ipk, bpy, Vector, rod, turned_post, lotus_bud, rosette, band, wheel  # noqa
ipk.PALETTE.setdefault("jute", ((0.40, 0.29, 0.15), 0.95, 0.0))

FRAMES = 48


def plank_wheel(prefix, R, width, wood="sal_wood", tyre="iron"):
    """Solid three-plank cart wheel with clamping battens and an iron tyre; axle along X."""
    parts = []
    disc = ipk.cyl(prefix + "_disc", R - 0.02, width, material=wood, segs=40)
    disc.location = (-width / 2, 0, 0)
    disc.rotation_euler = (0, math.pi / 2, 0)
    parts.append(disc)
    ty = ipk.lathe(prefix + "_tyre", [(R - 0.025, -width * 0.52), (R, -width * 0.48), (R + 0.004, 0), (R, width * 0.48),
                                     (R - 0.025, width * 0.52), (R - 0.025, -width * 0.52)], tyre, segs=40, cap=False,
                   rot=(0, math.pi / 2, 0))
    parts.append(ipk.smooth(ty, 60))
    # plank seams (thin dark grooves) and cross battens on both faces
    for s in (-1, 1):
        for zz in (-R * 0.33, R * 0.33):
            seam = ipk.box(f"{prefix}_seam{s}{zz:.2f}", (0.006, 2 * math.sqrt(max(R * R - zz * zz, 0)) - 0.06, 0.012),
                           (s * width / 2, 0, zz - 0.006), "teak_dark")
            parts.append(seam)
        for yy in (-R * 0.45, R * 0.45):
            bt = ipk.box(f"{prefix}_bat{s}{yy:.2f}", (0.03, 0.07, 2 * math.sqrt(R * R - yy * yy) - 0.1),
                         (s * (width / 2 + 0.012), yy, -(math.sqrt(R * R - yy * yy) - 0.05)), wood)
            parts.append(bt)
        for yy in (-R * 0.45, R * 0.45):
            for zz in (-R * 0.55, 0.0, R * 0.55):
                parts.append(ipk.sphere(f"{prefix}_nail{s}{yy:.2f}{zz:.2f}", 0.014, loc=(s * (width / 2 + 0.042), yy, zz),
                                        material="iron", segs=6, rings=4))
    hub = ipk.lathe(prefix + "_hub", [(0, -0.22), (0.09, -0.22), (0.12, -0.12), (0.13, 0), (0.12, 0.12), (0.09, 0.22), (0, 0.22)],
                    wood, segs=20, rot=(0, math.pi / 2, 0))
    parts.append(ipk.smooth(hub))
    for x in (-0.15, 0.15):
        parts.append(vlib.ring_x(prefix + f"_hubband{x}", 0.115, 0.01, x, 0, material="iron", segs=20, rsegs=5))
    return parts


def shakata(v):
    R = v["R"]
    track = 0.82
    body, wl, wr = [], [], []
    for side, lst in ((1, wl), (-1, wr)):
        if v["solid"]:
            parts = plank_wheel(f"w{side}", R, 0.10)
        else:
            parts = wheel(f"w{side}", R, 12, 0.10, felloe="sal_wood", tyre="iron", hub="sal_wood", spoke="sal_wood",
                          hub_len=0.40)
        for o in parts:
            o.location = Vector(o.location) + Vector((side * track, 0, R))
        lst += parts
        body.append(rod(f"pin{side}", (side * (track + 0.25), 0, R - 0.1), (side * (track + 0.25), 0, R + 0.1), 0.014, "iron", segs=6))
    body.append(rod("axle", (-(track + 0.28), 0, R), (track + 0.28, 0, R), 0.06, "sal_wood", segs=10))
    bw, bl = 0.62, 1.25
    zb = R + 0.07
    # chassis: two long side beams that run forward into a single drawbar (as in Indian carts)
    for s in (-1, 1):
        body.append(ipk.smooth(ipk.tube(f"beam{s}", [(s * bw, bl, zb), (s * bw, -bl, zb), (s * 0.25, -bl - 0.8, zb + 0.10),
                                                      (s * 0.05, -bl - 1.6, zb + 0.22)], 0.05, "sal_wood", segs=8)))
    body.append(ipk.smooth(ipk.tube("drawbar", [(0, -bl - 1.5, zb + 0.21), (0, -bl - 2.4, zb + 0.30)], 0.055, "sal_wood", segs=8)))
    body.append(ipk.torus("lashing", 0.10, 0.02, loc=(0, -bl - 1.55, zb + 0.21), material="rope", segs=14, rsegs=5,
                          rot=(math.pi / 2, 0, 0)))
    # yoke for two bullocks with pegs (resting on the prop stick)
    yy, yz = -bl - 2.25, zb + 0.32
    body.append(ipk.smooth(rod("yoke", (-1.0, yy, yz), (1.0, yy, yz), 0.055, "teak", segs=10)))
    for x in (-0.85, -0.35, 0.35, 0.85):
        body.append(rod(f"yokepeg{x}", (x, yy, yz - 0.35), (x, yy, yz + 0.12), 0.02, "teak", segs=6))
    body.append(rod("prop", (0, yy + 0.18, 0), (0, yy + 0.12, yz - 0.03), 0.035, "sal_wood", segs=8))
    # bed: cross slats and plank floor
    for k in range(9):
        y = -bl + 0.1 + k * (2 * bl - 0.2) / 8
        body.append(ipk.box(f"slat{k}", (2 * bw + 0.06, 0.08, 0.05), (0, y, zb + 0.04), "sal_wood"))
    body.append(ipk.box("floor", (2 * bw - 0.02, 2 * bl - 0.05, 0.03), (0, 0, zb + 0.09), "teak", bevel=0.005))
    # side stakes and rails
    for s in (-1, 1):
        for k in range(7):
            y = -bl + 0.12 + k * (2 * bl - 0.24) / 6
            body.append(rod(f"stake{s}{k}", (s * bw, y, zb), (s * bw * 1.08, y, zb + 0.55), 0.025, "bamboo", segs=6))
        body.append(ipk.smooth(ipk.tube(f"srail{s}", [(s * bw * 1.08, -bl + 0.12, zb + 0.52), (s * bw * 1.08, bl - 0.12, zb + 0.52)],
                                        0.03, "bamboo", segs=6)))
        body.append(ipk.smooth(ipk.tube(f"srail2{s}", [(s * bw * 1.04, -bl + 0.12, zb + 0.28), (s * bw * 1.04, bl - 0.12, zb + 0.28)],
                                        0.022, "bamboo", segs=6)))
    if v["hood"]:
        # arched woven hood over the rear two thirds
        def hood(u, w):
            a = math.pi * (1 - w)
            return (bw * 1.12 * math.cos(a), -0.4 + u * (bl + 0.35), zb + 0.55 + 0.62 * math.sin(a))
        body.append(vlib.cloth_grid("hood", hood, 6, 14, "wicker", thick=0.03))
        for k in range(5):
            u = k / 4
            y = -0.4 + u * (bl + 0.35)
            pts = [(bw * 1.14 * math.cos(math.pi * (1 - w / 12)), y, zb + 0.55 + 0.64 * math.sin(math.pi * (1 - w / 12)))
                   for w in range(13)]
            body.append(ipk.smooth(ipk.tube(f"hoop{k}", pts, 0.02, "bamboo", segs=6)))
    else:
        # a load: three tied jute sacks lying on the floor, a rope-bound bundle of fodder and two water pots
        zf = zb + 0.12                       # top of the plank floor
        sack = [(0, 0), (0.10, 0.008), (0.19, 0.05), (0.23, 0.16), (0.235, 0.36), (0.21, 0.50), (0.13, 0.58),
                (0.05, 0.62), (0.045, 0.65), (0.07, 0.69), (0.08, 0.73), (0.04, 0.76), (0, 0.765)]
        for k, (x, y, yaw) in enumerate([(-0.27, 0.10, 0.08), (0.24, 0.20, -0.12), (-0.02, 0.34, 0.5)]):
            sk_ = ipk.lathe(f"sack{k}", sack, "jute", segs=16)
            sk_.scale = (1.06, 0.66, 1.0)                     # flattened by its own weight (local Y -> world -Z)
            zc = zf + 0.235 * 0.66 + (0.24 if k == 2 else 0.0)
            d = Vector((-math.sin(yaw), math.cos(yaw), 0))     # the sack's length axis after the rotation
            c0 = Vector((x, y, zc)) - d * 0.38
            sk_.rotation_euler = (-math.pi / 2, 0, yaw)
            sk_.location = c0
            body.append(ipk.smooth(sk_))
            tie = ipk.torus(f"tie{k}", 0.05, 0.011, material="rope", segs=10, rsegs=4)
            tie.rotation_euler = (-math.pi / 2, 0, yaw)
            tie.location = c0 + d * 0.635
            body.append(ipk.smooth(tie))
        # fodder bundle across the front of the bed
        fb = ipk.cyl("fodder", 0.17, 1.0, material="thatch", segs=14)
        fb.rotation_euler = (0, math.pi / 2, 0)
        fb.location = (-0.50, -0.45, zf + 0.16)
        fb.scale = (1.0, 1.0, 1.0)
        body.append(ipk.smooth(fb))
        for xx in (-0.30, 0.0, 0.30):
            body.append(vlib.ring_x(f"fband{xx}", 0.172, 0.012, xx, zf + 0.16, y=-0.45, material="rope", segs=16, rsegs=4))
        for k in range(10):          # loose straws at the ends
            a = 2 * math.pi * k / 10
            for sx in (-1, 1):
                p0 = Vector((sx * 0.48, -0.45 + 0.12 * math.cos(a), zf + 0.16 + 0.12 * math.sin(a)))
                body.append(rod(f"straw{k}{sx}", p0, p0 + Vector((sx * 0.10, 0.03 * math.cos(a * 3), 0.04 * math.sin(a))),
                                0.006, "thatch", segs=4))
        for k, x in enumerate((-0.30, 0.30)):     # two clay water pots wedged at the rear
            pot = ipk.lathe(f"pot{k}", [(0, 0), (0.08, 0), (0.15, 0.06), (0.17, 0.16), (0.14, 0.26), (0.08, 0.31),
                                        (0.075, 0.34), (0.095, 0.36), (0.085, 0.37), (0.06, 0.35), (0, 0.35)],
                            "terracotta", segs=20, loc=(x, 0.78, zf))
            body.append(ipk.smooth(pot))
    arm = vlib.make_armature("ARM_" + v["name"], [
        ("root", (0, 0, 0), (0, 0, 0.6), None),
        ("wheel_L", (track, 0, R), (track + 0.4, 0, R), "root"),
        ("wheel_R", (-track, 0, R), (-track + 0.4, 0, R), "root"),
    ])
    sk = vlib.skin_join(v["name"], [(body, "root"), (wl, "wheel_L"), (wr, "wheel_R")], arm)
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    sc = bpy.context.scene
    sc.render.fps = 24
    sc.frame_start, sc.frame_end = 1, FRAMES + 1
    for f in range(1, FRAMES + 2, 4):
        t = (f - 1) / FRAMES
        for wb in ("wheel_L", "wheel_R"):
            arm.pose.bones[wb].rotation_euler = (0, 2 * math.pi * t, 0)
            arm.pose.bones[wb].keyframe_insert("rotation_euler", index=1, frame=f)
    arm.animation_data.action.name = v["name"] + "_Test"
    sc.frame_set(1)
    return sk


def howdah(v):
    p = []
    m = v["mat"]
    hx, hy = 0.62, 0.78
    # saddle base: curved underside that sits on the elephant's back (a shallow saddle shape)
    def base(u, w):
        x = -hx + 2 * hx * u
        y = -hy + 2 * hy * w
        return (x, y, 0.10 + 0.22 * (x / hx) ** 2 - 0.05 * (y / hy) ** 2 + 0.05)
    p.append(vlib.cloth_grid("saddle", base, 12, 12, m["wood"], thick=0.06))
    p.append(ipk.box("deck", (2 * hx, 2 * hy, 0.08), (0, 0, 0.36), m["wood"], bevel=0.01))
    p.append(ipk.box("deckmould", (2 * hx + 0.05, 2 * hy + 0.05, 0.04), (0, 0, 0.42), m["trim"], bevel=0.006))
    for s in (-1, 1):  # side skirts down over the saddle
        p.append(ipk.box(f"skirt{s}", (0.03, 2 * hy, 0.30), (s * (hx + 0.01), 0, 0.12), m["panel"]))
        for k in range(5):
            y = -hy + 0.2 + k * (2 * hy - 0.4) / 4
            p.append(rosette(f"skros{s}{k}", 0.06, (s * (hx + 0.03), y, 0.28), normal=(s, 0, 0), material=m["trim"]))
    zt = 0.44
    # low carved walls with a scalloped top rail, open at the back for climbing in
    wall_h = 0.42
    for s in (-1, 1):
        p.append(ipk.box(f"wall{s}", (0.04, 2 * hy, wall_h), (s * (hx - 0.02), 0, zt), m["panel"]))
        p.append(ipk.smooth(rod(f"wrail{s}", (s * (hx - 0.02), -hy, zt + wall_h), (s * (hx - 0.02), hy, zt + wall_h), 0.03, m["trim"], segs=10)))
        for k in range(4):
            y = -hy + 0.25 + k * (2 * hy - 0.5) / 3
            p.append(rosette(f"wros{s}{k}", 0.07, (s * hx + s * 0.005, y, zt + wall_h * 0.5), normal=(s, 0, 0), material=m["trim"]))
    p.append(ipk.box("front", (2 * hx, 0.04, wall_h + 0.12), (0, -(hy - 0.02), zt), m["panel"]))
    p.append(ipk.smooth(rod("frail", (-hx, -(hy - 0.02), zt + wall_h + 0.12), (hx, -(hy - 0.02), zt + wall_h + 0.12), 0.03, m["trim"], segs=10)))
    p += vlib.emblem_sun("fsun", 0.14, (0, -hy - 0.005, zt + 0.28), (0, -1, 0), m["trim"])
    if v.get("war"):
        p += war_fittings(v, hx, hy, zt, wall_h)
        return vlib.join_static(v["name"], p)
    # posts, canopy, fringe, finial
    H = 1.30
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.append(turned_post(f"post{sx}{sy}", H, 0.032, m["trim"], segs=10, loc=(sx * (hx - 0.05), sy * (hy - 0.05), zt)))
    p.append(ipk.box("ctop", (2 * hx + 0.04, 2 * hy + 0.04, 0.06), (0, 0, zt + H), m["wood"], bevel=0.008))
    dome = vlib.rect_dome("canopy", hx + 0.14, hy + 0.14, 0.55, zt + H + 0.05,
                          [(1.0, 0.0), (1.02, 0.08), (0.95, 0.30), (0.75, 0.58), (0.45, 0.82), (0.15, 0.97), (0.0, 1.0)],
                          m["roof"], segs=48, power=3.5)
    p.append(dome)
    p.append(vlib.fringe("cfringe", vlib.superellipse_pts(hx + 0.14, hy + 0.14, 64, 3.5, zt + H + 0.06), 0.10, "fringe_gold",
                         tooth=0.04))
    p.append(ipk.smooth(ipk.lathe("finial", [(0, 0), (0.09, 0), (0.06, 0.05), (0.08, 0.11), (0.04, 0.17), (0.015, 0.19),
                                             (0.008, 0.36), (0, 0.38)], m["trim"], segs=14, loc=(0, 0, zt + H + 0.58))))
    # cushions
    p.append(ipk.box("cushion", (2 * hx - 0.14, 2 * hy - 0.2, 0.10), (0, 0.02, zt), m["cushion"], bevel=0.035))
    b = ipk.smooth(ipk.cyl("bolster", 0.09, 2 * hx - 0.2, material=m["cushion"], segs=16))
    b.location = (-(hx - 0.1), hy - 0.18, zt + 0.19)
    b.rotation_euler = (0, math.pi / 2, 0)
    p.append(b)
    return vlib.join_static(v["name"], p)


def war_fittings(v, hx, hy, zt, wall_h):
    """Fighting howdah: raised bronze breastwork with merlons, hung shields, spear rack, quivers, goad, pennant."""
    m = v["mat"]
    p = []
    zb = zt + wall_h
    # bronze armour plates raising the walls, with merlons along the top
    for s in (-1, 1):
        p.append(ipk.box(f"aplate{s}", (0.03, 2 * hy, 0.22), (s * (hx + 0.005), 0, zb), m["armour"], bevel=0.004))
        n = 7
        for k in range(n):
            y = -hy + 0.08 + k * (2 * hy - 0.16) / (n - 1)
            p.append(ipk.box(f"mer{s}{k}", (0.04, 0.10, 0.10), (s * (hx + 0.005), y, zb + 0.22), m["armour"], bevel=0.006))
    p.append(ipk.box("aplatef", (2 * hx + 0.04, 0.03, 0.30), (0, -(hy - 0.005), zb + 0.12), m["armour"], bevel=0.004))
    for k in range(5):
        x = -hx + 0.10 + k * (2 * hx - 0.20) / 4
        p.append(ipk.box(f"merf{k}", (0.10, 0.04, 0.10), (x, -(hy - 0.005), zb + 0.42), m["armour"], bevel=0.006))
    # round shields hung on both side walls
    for s in (-1, 1):
        for y in (-0.38, 0.38):
            sh = ipk.lathe(f"shield{s}{y}", [(0, 0.07), (0.08, 0.065), (0.17, 0.04), (0.22, 0.0), (0.22, -0.01), (0, -0.01)],
                           m["shield"], segs=24)
            sh.rotation_euler = vlib.rot_to((s, 0, 0))
            sh.location = (s * (hx + 0.03), y, zt + 0.42)
            p.append(ipk.smooth(sh))
            p.append(ipk.smooth(ipk.sphere(f"boss{s}{y}", 0.05, loc=(s * (hx + 0.10), y, zt + 0.42), material=m["trim"],
                                           segs=12, rings=6)))
            p.append(ipk.smooth(ipk.torus(f"srim{s}{y}", 0.215, 0.012, loc=(s * (hx + 0.035), y, zt + 0.42),
                                          material=m["trim"], segs=28, rsegs=5, rot=tuple(vlib.rot_to((s, 0, 0))))))
    # spear rack at the two rear corners: three long spears each, tied to the posts
    for s in (-1, 1):
        bx, by = s * (hx - 0.08), hy - 0.10
        p.append(ipk.box(f"rackpost{s}", (0.05, 0.05, 0.75), (bx, by, zt), m["wood"], bevel=0.005))
        for k in range(3):
            x = bx + (k - 1) * 0.06
            top = zt + 2.25 + 0.06 * k
            p.append(rod(f"spear{s}{k}", (x, by + 0.03, zt + 0.06), (x, by - 0.02, top), 0.014, "bamboo", segs=6))
            p.append(ipk.smooth(ipk.lathe(f"blade{s}{k}", [(0, 0), (0.018, 0), (0.03, 0.08), (0.028, 0.16), (0.012, 0.26),
                                                          (0, 0.30)], "iron", segs=8, loc=(x, by - 0.02, top),
                                          rot=tuple(vlib.rot_to((0, -0.05 / 2.2, 1))))))
        p.append(ipk.smooth(ipk.torus(f"rackband{s}", 0.11, 0.012, loc=(bx, by, zt + 0.70), material="rope", segs=16,
                                      rsegs=5)))
    # two quivers bristling with arrows at the front corners
    for s in (-1, 1):
        q0 = Vector((s * (hx - 0.12), -(hy - 0.14), zt + 0.08))
        q1 = q0 + Vector((s * 0.06, -0.10, 0.62))
        p.append(rod(f"quiver{s}", q0, q1, 0.075, "leather", segs=14, r2=0.085))
        p.append(band(f"qband{s}", q1, q1 + (q1 - q0), 0.088, m["trim"]))
        d = (q1 - q0).normalized()
        for k in range(7):
            a = 2 * math.pi * k / 7
            off = Vector((0.04 * math.cos(a), 0.04 * math.sin(a), 0))
            t0 = q1 + off
            t1 = t0 + d * 0.22
            p.append(rod(f"arrow{s}{k}", t0, t1, 0.006, "bamboo", segs=5))
            p.append(ipk.cyl(f"fletch{s}{k}", 0.016, 0.09, loc=tuple(t1 - d * 0.09), material="silk_white", segs=4,
                             r2=0.004, rot=tuple(vlib.rot_to(d))))
    # mahout's goad (ankusha) hooked over the front rail
    gp = [(0.25, -hy - 0.06, zt + 0.10), (0.27, -hy - 0.06, zt + wall_h + 0.45), (0.27, -hy - 0.02, zt + wall_h + 0.55)]
    p.append(rod("goad", gp[0], gp[1], 0.016, m["wood"], segs=8))
    hook = [gp[1], (0.27, -hy - 0.08, zt + wall_h + 0.60), (0.27, -hy - 0.15, zt + wall_h + 0.55),
            (0.27, -hy - 0.14, zt + wall_h + 0.47)]
    p.append(ipk.smooth(ipk.tube("goadhook", hook, 0.012, "iron", segs=6)))
    p.append(ipk.smooth(ipk.lathe("goadtip", [(0, 0), (0.014, 0), (0, 0.10)], "iron", segs=8,
                                  loc=(0.27, -hy - 0.06, zt + wall_h + 0.55))))
    # pennant on a short staff at the back
    sx, sy = 0.0, hy - 0.06
    p.append(rod("pstaff", (sx, sy, zt), (sx, sy, zt + 2.0), 0.022, m["wood"], segs=8))
    p.append(lotus_bud("pfin", 0.03, (sx, sy, zt + 2.0), m["trim"]))
    pf = vlib.banner_fn((sx, sy + 0.02, zt + 1.95), 0.75, 0.32, wave=0.05, swallow=0.0, direction=(0, 1, 0))
    p.append(vlib.cloth_grid("pennant", lambda u, w: pf(u, w * (1 - 0.9 * u)), 10, 4, m["flag"], thick=0.006))
    return p


def dundubhi(v):
    p = []
    D = v["D"]
    R = D / 2
    zr = 0.95      # rim height
    # bowl (bronze kettle) — lathe, rim at zr
    bowl = [(0, zr - R * 0.95), (R * 0.35, zr - R * 0.92), (R * 0.70, zr - R * 0.75), (R * 0.92, zr - R * 0.45),
            (R * 1.0, zr - R * 0.12), (R * 1.0, zr)]
    p.append(ipk.smooth(ipk.lathe("bowl", bowl + [(R * 0.97, zr), (0, zr)], v["metal"], segs=40), 50))
    # hide head and its lacing hoop
    p.append(ipk.cyl("head", R * 1.02, 0.02, loc=(0, 0, zr - 0.005), material="hide", segs=40))
    p.append(ipk.smooth(ipk.torus("hoop", R * 1.03, 0.025, loc=(0, 0, zr + 0.01), material="leather", segs=40, rsegs=6)))
    p.append(ipk.smooth(ipk.torus("bottomring", R * 0.55, 0.02, loc=(0, 0, zr - R * 0.85), material="leather", segs=24, rsegs=6)))
    n = 24
    for k in range(n):      # V-lacing straps from the hoop to the bottom ring
        a = 2 * math.pi * k / n
        b = 2 * math.pi * (k + 0.5) / n
        top = (R * 1.03 * math.cos(a), R * 1.03 * math.sin(a), zr)
        mid = (R * 1.005 * math.cos(b), R * 1.005 * math.sin(b), zr - R * 0.18)
        bot = (R * 0.56 * math.cos(b), R * 0.56 * math.sin(b), zr - R * 0.85)
        pts = [top]
        for t in (0.25, 0.5, 0.75, 1.0):
            # follow the bowl curve outward from mid to bot
            q = Vector(mid) + (Vector(bot) - Vector(mid)) * t
            rr = (q.xy.length)
            zq = q.z
            # push onto the bowl surface
            f = 1.0 + 0.25 * math.sin(math.pi * t)
            pts.append((q.x * f, q.y * f, zq))
        pts.insert(1, mid)
        p.append(ipk.tube(f"lace{k}", pts, 0.008, "leather", segs=4))
    # stand: four splayed legs and a ring cradle
    p.append(ipk.smooth(ipk.torus("cradle", R * 0.78, 0.035, loc=(0, 0, zr - R * 0.55), material=v["wood"], segs=32, rsegs=6)))
    for k in range(4):
        a = 2 * math.pi * k / 4 + math.pi / 4
        top = (R * 0.78 * math.cos(a), R * 0.78 * math.sin(a), zr - R * 0.55)
        foot = (R * 1.0 * math.cos(a), R * 1.0 * math.sin(a), 0)
        p.append(ipk.smooth(rod(f"leg{k}", foot, top, 0.04, v["wood"], segs=8, r2=0.035)))
        p.append(ipk.smooth(ipk.sphere(f"foot{k}", 0.055, loc=foot, material=v["metal"], segs=10, rings=5, scale=(1, 1, 0.6))))
    p.append(ipk.smooth(ipk.torus("brace", R * 0.93, 0.025, loc=(0, 0, 0.22), material=v["wood"], segs=32, rsegs=6)))
    # bronze ornament band and two drumsticks resting across the hoop
    p.append(ipk.smooth(ipk.torus("band", R * 1.005, 0.015, loc=(0, 0, zr - R * 0.10), material="gold", segs=48, rsegs=5)))
    for s in (-1, 1):
        a = Vector((s * 0.12, -R * 1.05, zr + 0.03))
        b = Vector((s * 0.25, R * 0.2, zr + 0.06))
        p.append(ipk.smooth(rod(f"stick{s}", a, b, 0.018, "teak", segs=8)))
        p.append(ipk.smooth(ipk.sphere(f"knob{s}", 0.045, loc=tuple(b), material="leather", segs=10, rings=6)))
    return vlib.join_static(v["name"], p)


def temple_wheel(v):
    """Ratha-yatra temple-cart wheel: thick wooden wheel, 2.2 m, carved spokes, rosette hub. Stands upright,
    axle along Y so its face shows from the front (-Y)."""
    R = v["R"]
    hub_r = 0.24
    parts = wheel("tw", R, v["spokes"], 0.34, felloe="teak_dark", tyre="iron", hub="teak", spoke="teak", hub_len=0.62,
                  spoke_r=0.075, hub_r=hub_r, f_depth=0.20)
    # carved felloe rosettes and hub rosettes
    for s in (-1, 1):
        parts.append(rosette(f"hubros{s}", hub_r * 1.0, (s * 0.31, 0, 0), normal=(s, 0, 0), material="brass", petals=12))
        for i in range(v["spokes"]):
            a = 2 * math.pi * (i + 0.5) / v["spokes"]
            r = R - 0.022 - 0.10
            parts.append(rosette(f"fros{s}{i}", 0.07, (s * 0.175, r * math.cos(a), r * math.sin(a)), normal=(s, 0, 0),
                                 material="brass", petals=6))
    import mathutils
    bpy.context.view_layer.update()
    M = mathutils.Matrix.Translation((0, 0, R)) @ mathutils.Matrix.Rotation(math.pi / 2, 4, "Z")
    for o in parts:
        o.matrix_world = M @ o.matrix_world
    return vlib.join_static(v["name"], parts)


BUILDERS = {
    "IPK_Veh_Shakata_Open": (shakata, dict(name="IPK_Veh_Shakata_Open", R=0.66, solid=True, hood=False),
                             "Bullock cart (shakata), open bed: solid three-plank wheels with iron tyres (1.32 m), "
                             "bamboo side stakes, drawbar and two-bullock yoke on a prop stick, load of three tied jute sacks, a rope-bound fodder bundle and two clay pots. "
                             "Rigged wheels (root, wheel_L/R) with a one-revolution test action."),
    "IPK_Veh_Shakata_Hooded": (shakata, dict(name="IPK_Veh_Shakata_Hooded", R=0.72, solid=False, hood=True),
                               "Hooded bullock cart: 12-spoke wooden wheels (1.44 m), arched wicker hood on bamboo hoops. "
                               "Same wheel rig and action."),
    "IPK_Veh_Howdah_Royal": (howdah, dict(name="IPK_Veh_Howdah_Royal",
                                          mat=dict(wood="teak_dark", trim="gold", panel="enamel_blk", roof="silk_red",
                                                   cushion="silk_saffron")),
                             "Royal elephant howdah: saddle-curved base, black-enamel walls with gold rosettes and a sun "
                             "boss, four gold posts, red silk canopy with gold fringe and finial, cushion and bolster. "
                             "Base on Z=0 is the saddle underside (sit it on the elephant's back)."),
    "IPK_Veh_Howdah_Silver": (howdah, dict(name="IPK_Veh_Howdah_Silver",
                                           mat=dict(wood="teak", trim="silver", panel="lacquer_red", roof="silk_white",
                                                    cushion="silk_blue")),
                              "Silver and red-lacquer howdah with a white silk canopy (same generator)."),
    "IPK_Veh_Howdah_War": (howdah, dict(name="IPK_Veh_Howdah_War", war=True,
                                        mat=dict(wood="teak_dark", trim="gold", panel="enamel_blk", cushion="leather",
                                                 armour="bronze", shield="leather", flag="silk_red")),
                           "Fighting howdah for a war elephant: no canopy; black-enamel walls raised with bronze "
                           "armour plates and merlons, four round leather shields with gold bosses hung outside, spear "
                           "racks at the rear corners, two quivers of arrows at the front, the mahout's iron goad "
                           "(ankusha), red pennant. Base on Z=0 is the saddle underside."),
    "IPK_Prop_Dundubhi": (dundubhi, dict(name="IPK_Prop_Dundubhi", D=1.15, metal="bronze", wood="teak"),
                          "Dundubhi war drum: bronze kettle 1.15 m across with a hide head, leather V-lacing, on a "
                          "splayed four-leg teak stand, two drumsticks resting on the head; 1.0 m tall."),
    "IPK_Prop_TempleCartWheel": (temple_wheel, dict(name="IPK_Prop_TempleCartWheel", R=1.10, spokes=16),
                                 "Temple-cart (ratha yatra) wheel, 2.2 m, 0.34 m thick felloe, 16 turned spokes, brass "
                                 "rosettes, iron tyre; stands upright with its face toward -Y."),
}

if __name__ == "__main__":
    ipk.run_cli(BUILDERS, HERE)
