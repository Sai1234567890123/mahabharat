"""Royal regalia: chhatra umbrellas, army standards (dhvaja) per hero, chamara fly-whisk.

    python3 gen_regalia.py [out_dir] [--only IPK_Reg_Dhvaja_Arjuna] [--no-render]
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vlib  # noqa: E402
from vlib import ipk, bpy, Vector, rod, turned_post, lotus_bud, rosette, band  # noqa


def canopy(prefix, R, z, rise, cloth, trim, ribs=16, fringe_drop=0.10, scallop=True):
    """Umbrella canopy centred on the Z axis at height z (rim level). Returns parts."""
    parts = []
    prof = [(0, rise), (R * 0.15, rise * 0.97), (R * 0.4, rise * 0.82), (R * 0.65, rise * 0.55), (R * 0.85, rise * 0.25),
            (R, 0.0)]
    bm_obj = ipk.lathe(prefix + "_cloth", [(r, z + h) for r, h in prof], cloth, segs=ribs * 4, cap=False)
    # scallop between ribs: rim dips between ribs
    if scallop:
        for vtx in bm_obj.data.vertices:
            rr = math.hypot(vtx.co.x, vtx.co.y)
            if rr > R * 0.6:
                a = math.atan2(vtx.co.y, vtx.co.x)
                k = abs(math.sin(a * ribs / 2))
                vtx.co.z -= 0.05 * k * (rr / R) ** 2
    md = bm_obj.modifiers.new("solid", "SOLIDIFY")
    md.thickness = 0.008
    parts.append(ipk.smooth(bm_obj))
    # ribs on top, gold
    for i in range(ribs):
        a = 2 * math.pi * i / ribs
        pts = [(r * math.cos(a) * 1.0, r * math.sin(a) * 1.0, z + h + 0.012) for r, h in prof[1:]]
        parts.append(ipk.smooth(ipk.tube(f"{prefix}_rib{i}", pts, 0.009, trim, segs=6)))
        parts.append(ipk.smooth(ipk.sphere(f"{prefix}_ribtip{i}", 0.02, loc=(R * math.cos(a), R * math.sin(a), z),
                                           material=trim, segs=8, rings=4)))
    # rim ring and hanging fringe (double tier)
    parts.append(ipk.smooth(ipk.torus(prefix + "_rim", R * 0.99, 0.012, loc=(0, 0, z - 0.01), material=trim, segs=64, rsegs=6)))
    pts = [(R * 0.99 * math.cos(2 * math.pi * i / 64), R * 0.99 * math.sin(2 * math.pi * i / 64), z - 0.015) for i in range(64)]
    parts.append(vlib.fringe(prefix + "_fr1", pts, fringe_drop, "fringe_gold", tooth=0.035))
    pts2 = [(x * 0.985, y * 0.985, z - 0.015) for x, y, _ in pts]
    parts.append(vlib.fringe(prefix + "_fr2", pts2, fringe_drop * 0.6, cloth, tooth=0.05))
    # underside stretchers from a runner on the staff
    for i in range(0, ribs, 2):
        a = 2 * math.pi * i / ribs
        parts.append(rod(f"{prefix}_str{i}", (0.03 * math.cos(a), 0.03 * math.sin(a), z - R * 0.35),
                         (R * 0.62 * math.cos(a), R * 0.62 * math.sin(a), z + rise * 0.5), 0.006, trim, segs=5))
    parts.append(ipk.smooth(ipk.lathe(prefix + "_runner", [(0, 0), (0.045, 0), (0.05, 0.05), (0.045, 0.10), (0, 0.10)],
                                      trim, segs=12, loc=(0, 0, z - R * 0.35 - 0.05))))
    return parts


def chhatra(v):
    p = []
    H = v["H"]
    # staff: ferrule, turned grip, banded shaft
    p.append(ipk.smooth(ipk.lathe("ferrule", [(0, 0), (0.02, 0.0), (0.03, 0.08), (0.03, 0.12), (0, 0.12)], v["trim"], segs=12)))
    p.append(rod("staff", (0, 0, 0.1), (0, 0, H), 0.026, v["staff"], segs=12, r2=0.022))
    for i in range(int(H / 0.4)):
        z = 0.3 + i * 0.4
        if z < H - 0.3:
            p.append(ipk.smooth(ipk.torus(f"sband{i}", 0.027, 0.006, loc=(0, 0, z), material=v["trim"], segs=12, rsegs=5)))
    p.append(turned_post("grip", 0.35, 0.03, v["trim"], segs=12, loc=(0, 0, 1.05)))
    tiers = v["tiers"] if "tiers" in v else [(v["R"], H, v["rise"])]
    for k, (R, z, rise) in enumerate(tiers):
        p += canopy(f"c{k}", R, z, rise, v["cloth"], v["trim"], ribs=v.get("ribs", 16), fringe_drop=v.get("fd", 0.12))
        if k < len(tiers) - 1:
            pass
    topz = tiers[-1][1] + tiers[-1][2]
    p.append(ipk.smooth(ipk.lathe("finial", [(0, 0), (0.09, 0), (0.06, 0.04), (0.08, 0.10), (0.05, 0.16), (0.025, 0.18),
                                             (0.035, 0.22), (0.01, 0.26), (0.006, 0.42), (0, 0.45)], v["trim"], segs=14,
                                  loc=(0, 0, topz - 0.01))))
    if len(tiers) > 1:
        p.append(rod("topstaff", (0, 0, H), (0, 0, topz), 0.02, v["staff"], segs=10))
    return vlib.join_static(v["name"], p)


def flat_poly(name, pts, centre, X_, Z_, n, thick, material):
    """Flat badge from a 2D outline (u along X_, w along Z_) centred on `centre`, thickness along n."""
    import bmesh
    bm = bmesh.new()
    c = Vector(centre)
    f = [bm.verts.new(c + X_ * u + Z_ * w - n * thick / 2) for u, w in pts]
    b = [bm.verts.new(c + X_ * u + Z_ * w + n * thick / 2) for u, w in pts]
    bm.faces.new(f)
    bm.faces.new(list(reversed(b)))
    k = len(pts)
    for i in range(k):
        j = (i + 1) % k
        bm.faces.new((f[i], f[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return ipk.obj_from_bm(name, bm, material)


def dhvaja(v):
    p = []
    H = v["H"]
    # plinth to plant the standard (stepped)
    p.append(ipk.box("base0", (0.70, 0.70, 0.12), (0, 0, 0), "sandstone", bevel=0.01))
    p.append(ipk.box("base1", (0.48, 0.48, 0.16), (0, 0, 0.12), "sandstone", bevel=0.01))
    p.append(ipk.smooth(ipk.lathe("sock", [(0, 0), (0.09, 0), (0.09, 0.05), (0.07, 0.08), (0.07, 0.40), (0.085, 0.43),
                                           (0.085, 0.47), (0, 0.47)], "bronze", segs=16, loc=(0, 0, 0.28))))
    p.append(rod("pole", (0, 0, 0.28), (0, 0, H), 0.05, v["pole"], segs=14, r2=0.036))
    for i in range(int((H - 1.2) / 0.5)):
        z = 0.95 + i * 0.5
        r = 0.05 - 0.014 * z / H
        p.append(ipk.smooth(ipk.torus(f"pband{i}", r + 0.003, 0.008, loc=(0, 0, z), material="gold", segs=14, rsegs=5)))
    # finial: lotus, kalash, spear point
    p.append(ipk.smooth(ipk.lathe("finial", [(0, 0), (0.06, 0), (0.09, 0.05), (0.10, 0.10), (0.07, 0.16), (0.035, 0.19),
                                             (0.05, 0.22), (0.02, 0.26), (0.05, 0.30), (0.035, 0.40), (0.012, 0.55),
                                             (0, 0.62)], "gold", segs=16, loc=(0, 0, H))))
    # crossbar the flag hangs from; flag streams toward +Y
    top = H - 0.10
    p.append(rod("bar", (-0.06, 0, top), (v["L"] * 0.55, 0, top), 0.014, "gold", segs=6))
    p.append(lotus_bud("barend", 0.022, (v["L"] * 0.55, 0, top - 0.02), "gold"))
    X = (1, 0, 0)   # the flag streams toward +X so its face shows from the front (-Y)
    f = vlib.banner_fn((0.05, 0, top - 0.02), v["L"], v["D"], wave=v.get("wave", 0.05), swallow=v.get("swallow", 0.18),
                       phase=0.6, direction=X)
    nflag = len(p)
    p.append(vlib.cloth_grid("flag", f, 20, 8, v["cloth"], thick=0.008))
    # gold border stripe along the staff edge
    fb = vlib.banner_fn((0.05, 0, top - 0.02), v["L"] * 0.06, v["D"], wave=0.0, swallow=0.0, direction=X)
    p.append(vlib.cloth_grid("flagborder", fb, 1, 6, "gold", thick=0.014))
    # emblem on both faces at ~45% of the length
    u, w = v.get("eu", 0.42), 0.5
    c = Vector(f(u, w))
    ea = Vector(f(u + 0.02, w)) - Vector(f(u - 0.02, w))
    side = Vector((0, 0, 1)).cross(ea).normalized()
    for s in (-1, 1):
        n = side * s
        loc = c + n * 0.03
        if v["emblem"] == "ape":
            p += vlib.emblem_ape(f"ape{s}", v["D"] * 0.28, tuple(loc), tuple(n), "gold", field=v["cloth"])
        elif v["emblem"] == "sun":
            p += vlib.emblem_sun(f"sun{s}", v["D"] * 0.33, tuple(loc), tuple(n), "gold")
        elif v["emblem"] == "serpent":
            # cobra: flat coil at the base, neck rising to a broad spread hood, in the plane of the cloth
            D = v["D"]
            X_ = Vector((1, 0, 0))
            Z_ = Vector((0, 0, 1))
            cc = loc + Z_ * (-0.25 * D) + n * 0.005
            pts = []
            for i in range(36):
                t = i / 35
                ang = math.pi * 3.2 * t + math.pi
                r = 0.03 * D + 0.15 * D * t
                pts.append(cc + X_ * (r * math.cos(ang)) + Z_ * (0.62 * r * math.sin(ang)))
            end = pts[-1]
            for i in range(1, 11):
                t = i / 10
                pts.append(end.lerp(loc + Z_ * (0.06 * D), t) + X_ * (0.07 * D * math.sin(math.pi * t)))
            p.append(ipk.smooth(ipk.tube(f"naga{s}", pts, 0.042 * D, "gold", segs=8)))
            hood = ipk.sphere(f"hood{s}", 1, loc=tuple(loc + Z_ * (0.20 * D) + n * 0.012), material="gold",
                              segs=20, rings=10, scale=(0.17 * D, 0.03, 0.18 * D))
            hood.rotation_euler = (0, 0, math.atan2(n.y, n.x) + math.pi / 2)
            p.append(ipk.smooth(hood))
            hd = ipk.sphere(f"nhead{s}", 1, loc=tuple(loc + Z_ * (0.36 * D) + n * 0.045), material="gold", segs=14,
                            rings=8, scale=(0.055 * D, 0.04, 0.07 * D))
            hd.rotation_euler = (0, 0, math.atan2(n.y, n.x) + math.pi / 2)
            p.append(ipk.smooth(hd))
            for e in (-1, 1):
                p.append(ipk.sphere(f"nagaeye{s}{e}", 0.012, loc=tuple(loc + X_ * (e * 0.025 * D) + Z_ * (0.38 * D) + n * 0.08),
                                    material="ruby", segs=8, rings=4))
            p.append(ipk.smooth(ipk.torus(f"nagaring{s}", 0.44 * D, 0.012, loc=tuple(loc), material="gold", segs=40,
                                          rsegs=5, rot=tuple(vlib.rot_to(n)))))
        elif v["emblem"] == "moon":
            # Yudhishthira: gold crescent moon ringed by the nine grahas (silver studs)
            D = v["D"]
            X_ = Vector((1, 0, 0))
            Z_ = Vector((0, 0, 1))
            Ro, Ri, off = 0.24 * D, 0.20 * D, 0.09 * D     # crescent with horns up: outer disc minus a raised disc
            yi = (Ro * Ro - Ri * Ri + off * off) / (2 * off)
            xi = math.sqrt(Ro * Ro - yi * yi)
            a0, a1 = math.atan2(yi, -xi), math.atan2(yi, xi) + 2 * math.pi       # outer: left horn -> bottom -> right
            b0, b1 = math.atan2(yi - off, xi), math.atan2(yi - off, -xi) - 2 * math.pi   # inner: right -> bottom -> left
            pts = [(Ro * math.cos(a0 + (a1 - a0) * i / 28), Ro * math.sin(a0 + (a1 - a0) * i / 28)) for i in range(29)]
            pts += [(Ri * math.cos(b0 + (b1 - b0) * i / 24), off + Ri * math.sin(b0 + (b1 - b0) * i / 24))
                    for i in range(1, 24)]
            p.append(flat_poly(f"moon{s}", pts, loc + n * 0.004, X_, Z_, n, 0.014, "gold"))
            for k in range(9):
                a = 2 * math.pi * k / 9 + math.pi / 2
                sp = loc + X_ * (0.40 * D * math.cos(a)) + Z_ * (0.36 * D * math.sin(a))
                p.append(vlib.disc(f"graha{s}{k}", 0.034 if k else 0.05, tuple(sp), tuple(n), "silver" if k else "gold",
                                   depth=0.012, segs=12))
        elif v["emblem"] == "kamandalu":
            # Drona: gold water-pot (kamandalu) on a stepped altar (vedi), in low relief
            D = v["D"]
            ang = math.atan2(n.y, n.x) - math.pi / 2
            base_z = loc.z - 0.30 * D
            for k, (w_, h_) in enumerate(((0.42, 0.05), (0.32, 0.05), (0.22, 0.04))):
                st = ipk.box(f"vedi{s}{k}", (w_ * D, 0.016 + 0.008 * k, h_ * D), material="gold_dark")
                st.location = loc + n * (0.006 + 0.004 * k) + Vector((0, 0, base_z - loc.z + sum(
                    hh for _, hh in ((0.42, 0.05), (0.32, 0.05), (0.22, 0.04))[:k]) * D))
                st.rotation_euler = (0, 0, ang)
                p.append(st)
            z0 = base_z + 0.14 * D
            pot = ipk.lathe(f"kam{s}", [(0, 0), (0.06 * D, 0), (0.12 * D, 0.05 * D), (0.15 * D, 0.13 * D),
                                        (0.13 * D, 0.22 * D), (0.07 * D, 0.28 * D), (0.05 * D, 0.32 * D),
                                        (0.07 * D, 0.36 * D), (0, 0.36 * D)], "gold", segs=20)
            pot.location = loc + n * 0.006 + Vector((0, 0, z0 - loc.z))
            pot.rotation_euler = (0, 0, ang)
            pot.scale = (1, 0.35, 1)
            p.append(ipk.smooth(pot))
            # spout and the arched handle over the mouth
            sp0 = Vector(pot.location) + Vector((0, 0, 0.16 * D))
            p.append(ipk.smooth(ipk.tube(f"spout{s}", [tuple(sp0 + Vector((0.12 * D, 0, 0))),
                                                       tuple(sp0 + Vector((0.20 * D, 0, 0.05 * D))),
                                                       tuple(sp0 + Vector((0.25 * D, 0, 0.12 * D)))], 0.018 * D, "gold",
                                         segs=8)))
            hp = []
            for i in range(11):
                a = math.pi * i / 10
                hp.append(tuple(Vector(pot.location) + Vector((-0.11 * D * math.cos(a), 0, 0.36 * D + 0.14 * D * math.sin(a)))))
            p.append(ipk.smooth(ipk.tube(f"handle{s}", hp, 0.014 * D, "gold", segs=6)))
            # flame rays above (the sacrificial fire behind the pot)
            p += vlib.emblem_sun(f"agni{s}", 0.11 * D, tuple(loc + n * 0.003 + Vector((0, 0, 0.40 * D))), tuple(n),
                                 "gold_dark", rays=10)
        elif v["emblem"] == "palm":
            pl = vlib.emblem_palm(f"palm{s}", v["D"] * 0.75, (0, 0, 0), "gold")
            for o in pl:
                # palm modelled flat in XZ facing -Y: turn it to face n and move it onto the cloth
                o.location = Vector(o.location)
            grp = pl
            ang = math.atan2(n.y, n.x) + math.pi / 2
            for o in grp:
                bpy.context.view_layer.update()
                mw = o.matrix_world.copy()
                from mathutils import Matrix
                M = Matrix.Translation(loc + Vector((0, 0, -v["D"] * 0.45))) @ Matrix.Rotation(ang, 4, "Z")
                o.matrix_world = M @ mw
            p += pl
            # five stars over the palm
            for k in range(5):
                a = math.radians(-50 + 25 * k)
                sp = loc + Vector((0, 0, v["D"] * 0.02)) + Vector((-n.y, n.x, 0)) * (0.40 * math.sin(a) * v["D"]) \
                    + Vector((0, 0, 0.40 * math.cos(a) * v["D"]))
                p.append(vlib.disc(f"star{s}{k}", 0.045, tuple(sp), tuple(n), "silver", depth=0.01, segs=5))
    # streamers (pennants) under the flag for the royal standards
    if v.get("streamers"):
        for k in range(2):
            fs = vlib.banner_fn((0.05, 0, top - v["D"] - 0.05 - 0.12 * k), v["L"] * (0.9 - 0.15 * k), 0.06, wave=0.08,
                                swallow=0.0, phase=1.5 + k, direction=X)
            p.append(vlib.cloth_grid(f"stream{k}", fs, 14, 1, v.get("stream", "gold"), thick=0.006))
    # ---- rig: pole static on root, cloth on a 3-bone chain along +X, short wave action
    L = v["L"]
    x0 = 0.05
    bones = [("root", (0, 0, 0), (0, 0, 0.6), None),
             ("flag", (x0, 0, top), (x0, 0, top + 0.3), "root")]
    for i in range(3):
        bones.append((f"flag_{i + 1}", (x0 + L / 3 * i, 0, top - 0.02), (x0 + L / 3 * (i + 1), 0, top - 0.02),
                      "flag" if i == 0 else f"flag_{i}"))
    arm = vlib.make_armature("ARM_" + v["name"], bones)

    def wf(co):
        t = max(0.0, min(1.0, (co.x - x0) / L))
        ws = [max(0.0, 1 - abs(t - (i + 0.5) / 3) * 3) for i in range(3)]
        if t < 1 / 6:
            ws[0] = 1.0
        if t > 5 / 6:
            ws[2] = 1.0
        out = [(f"flag_{i + 1}", w) for i, w in enumerate(ws)]
        if t < 0.06:
            out.append(("flag", 1.0 - t / 0.06))
        sm = sum(w for _, w in out)
        return [(b, w / sm) for b, w in out]

    sk = vlib.skin_join(v["name"], [(p[:nflag], "root"), (p[nflag:], wf)], arm)
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    sc = bpy.context.scene
    sc.render.fps = 24
    sc.frame_start, sc.frame_end = 1, 49
    pb = arm.pose.bones
    for fr in range(1, 50, 4):
        t = (fr - 1) / 48
        for i in range(3):
            a = (0.08 + 0.06 * i) * math.sin(2 * math.pi * 2 * t - 0.9 * i)
            pb[f"flag_{i + 1}"].rotation_euler = (0.03 * math.sin(2 * math.pi * 2 * t - 0.9 * i + 1.0), 0, a)
            pb[f"flag_{i + 1}"].keyframe_insert("rotation_euler", frame=fr)
        pb["flag"].rotation_euler = (0, 0, 0.06 * math.sin(2 * math.pi * t))
        pb["flag"].keyframe_insert("rotation_euler", index=2, frame=fr)
    arm.animation_data.action.name = v["name"] + "_Wave"
    sc.frame_set(1)
    return sk


def chamara(v):
    """Fly-whisk of white yak tail on a gold handle, standing upright (handle down)."""
    p = []
    p.append(ipk.smooth(ipk.lathe("handle", [(0, 0), (0.022, 0), (0.03, 0.03), (0.018, 0.06), (0.016, 0.30), (0.024, 0.33),
                                             (0.016, 0.36), (0.018, 0.42), (0.035, 0.46), (0.03, 0.50), (0.022, 0.52),
                                             (0, 0.53)], v["trim"], segs=14)))
    for z in (0.12, 0.2):
        p.append(ipk.smooth(ipk.torus(f"hb{z}", 0.018, 0.005, loc=(0, 0, z), material="ruby" if v.get("jewel") else v["trim"],
                                      segs=12, rsegs=5)))
    # plume core: tapered teardrop of hair
    prof = [(0.03, 0.50), (0.07, 0.56), (0.10, 0.66), (0.11, 0.80), (0.10, 0.94), (0.075, 1.06), (0.04, 1.14), (0, 1.18)]
    core = ipk.lathe("plume", prof, "yak_hair", segs=20)
    rnd = random.Random(3)
    for vt in core.data.vertices:
        a = math.atan2(vt.co.y, vt.co.x)
        k = 1 + 0.10 * math.sin(a * 7 + vt.co.z * 9) + 0.04 * rnd.random()
        vt.co.x *= k
        vt.co.y *= k
    p.append(ipk.smooth(core))
    # loose strands
    for i in range(140):
        a = rnd.uniform(0, 2 * math.pi)
        r0 = rnd.uniform(0.02, 0.07)
        z0 = rnd.uniform(0.52, 0.62)
        L = rnd.uniform(0.45, 0.66)
        bend = rnd.uniform(0.03, 0.07)
        pts = []
        for j in range(5):
            t = j / 4
            rr = r0 + bend * math.sin(t * math.pi * 0.8) + 0.02 * t
            pts.append((rr * math.cos(a + 0.2 * t), rr * math.sin(a + 0.2 * t), z0 + L * t))
        p.append(ipk.tube(f"str{i}", pts, 0.0055, "yak_hair", segs=4))
    return vlib.join_static(v["name"], p)


BUILDERS = {
    "IPK_Reg_Chhatra_Royal": (chhatra, dict(name="IPK_Reg_Chhatra_Royal", H=3.0, R=1.05, rise=0.42, cloth="silk_white",
                                            trim="gold", staff="ivory"),
                              "Royal chhatra: white silk umbrella 2.1 m across with 16 gold ribs, scalloped rim, double "
                              "gold and white fringe, kalash finial, ivory staff with gold bands, 3.5 m tall."),
    "IPK_Reg_Chhatra_Tiered": (chhatra, dict(name="IPK_Reg_Chhatra_Tiered", H=2.8, cloth="silk_white", trim="gold",
                                             staff="enamel_blk", ribs=12, fd=0.09,
                                             tiers=[(0.95, 2.8, 0.30), (0.62, 3.20, 0.22), (0.34, 3.50, 0.14)]),
                               "Three-tiered state umbrella (emperor's coronation / court): white silk tiers with gold "
                               "fringe on a black-enamel staff."),
    "IPK_Reg_Chhatra_Attendant": (chhatra, dict(name="IPK_Reg_Chhatra_Attendant", H=2.3, R=0.72, rise=0.30,
                                                cloth="silk_saffron_deep", trim="brass", staff="teak", ribs=12, fd=0.08),
                                  "Smaller saffron attendant's parasol on a teak staff with brass fittings, 2.7 m."),
    "IPK_Reg_Dhvaja_Arjuna": (dhvaja, dict(name="IPK_Reg_Dhvaja_Arjuna", H=5.6, L=1.7, D=1.0, cloth="silk_green_deep",
                                           pole="enamel_blk", emblem="ape", streamers=True, stream="gold"),
                              "Arjuna's standard: deep green silk (#1F5A3C) with a crowned geometric gold ape-head badge "
                              "(Kapidhvaja) on both faces, gold border and streamers, 5.6 m pole on a sandstone plinth. Rigged flag: root, flag + flag_1..3 cloth bones; action _Wave (48 f)."),
    "IPK_Reg_Dhvaja_Karna": (dhvaja, dict(name="IPK_Reg_Dhvaja_Karna", H=5.6, L=1.7, D=1.0, cloth="silk_saffron_deep",
                                          pole="enamel_blk", emblem="sun", streamers=True, stream="silk_red"),
                             "Karna's standard: saffron silk (#E9982A) with a gold sun disc and rays on both faces. Rigged flag: root, flag + flag_1..3 cloth bones; action _Wave (48 f)."),
    "IPK_Reg_Dhvaja_Bhishma": (dhvaja, dict(name="IPK_Reg_Dhvaja_Bhishma", H=6.0, L=1.8, D=1.1, cloth="silk_white",
                                            pole="silver", emblem="palm", swallow=0.0, streamers=False),
                               "Bhishma's standard: white silk with a gold palmyra palm and five silver stars, "
                               "silver pole, 6 m. Rigged flag: root, flag + flag_1..3 cloth bones; action _Wave (48 f)."),
    "IPK_Reg_Dhvaja_Duryodhana": (dhvaja, dict(name="IPK_Reg_Dhvaja_Duryodhana", H=5.6, L=1.7, D=1.0, cloth="silk_red",
                                               pole="bronze", emblem="serpent", streamers=True, stream="gold"),
                                  "Duryodhana's standard: crimson silk with a gold cobra (flat coil, rising neck, spread "
                                  "hood, ruby eyes) in a gold ring on both faces, bronze pole. Rigged flag: root, flag + flag_1..3 cloth bones; action _Wave (48 f)."),
    "IPK_Reg_Dhvaja_Yudhishthira": (dhvaja, dict(name="IPK_Reg_Dhvaja_Yudhishthira", H=5.8, L=1.7, D=1.0,
                                                 cloth="silk_white", pole="gold", emblem="moon", streamers=True,
                                                 stream="silk_blue"),
                                    "Yudhishthira's standard: white silk with a gold crescent moon ringed by nine "
                                    "graha studs (silver, gold centre), gold pole, blue streamers. Rigged flag: root, flag + flag_1..3 cloth bones; action _Wave (48 f)."),
    "IPK_Reg_Dhvaja_Drona": (dhvaja, dict(name="IPK_Reg_Dhvaja_Drona", H=5.6, L=1.6, D=1.0, cloth="silk_saffron_deep",
                                          pole="teak", emblem="kamandalu", swallow=0.0, streamers=False),
                             "Drona's standard: deep saffron silk with a gold kamandalu (water pot) on a stepped altar "
                             "before a flame disc, in low relief on both faces; teak pole. Rigged flag: root, flag + flag_1..3 cloth bones; action _Wave (48 f)."),
    "IPK_Reg_Chamara": (chamara, dict(name="IPK_Reg_Chamara", trim="gold", jewel=True),
                        "Chamara fly-whisk: white yak-tail plume on a turned gold handle with ruby bands, 1.2 m, "
                        "stands upright on the handle end."),
}

if __name__ == "__main__":
    ipk.run_cli(BUILDERS, HERE)
