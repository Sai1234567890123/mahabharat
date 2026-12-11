"""Tournament targets: Draupadi's swayamvara revolving fish target (rigged: wheel and fish spin) and the
Drona tournament wooden bird on a tree branch, plus a straw archery butt.

    python3 gen_targets.py [out_dir] [--only IPK_Tgt_Swayamvara_Fish] [--no-render]
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vlib  # noqa: E402
from vlib import ipk, bpy, Vector, rod, turned_post, lotus_bud, rosette, band  # noqa
ipk.PALETTE.setdefault("kite_chestnut", ((0.30, 0.09, 0.025), 0.55, 0.0))   # painted chestnut (Brahminy kite)
ipk.PALETTE.setdefault("horn_ochre", ((0.55, 0.36, 0.08), 0.45, 0.0))
ipk.PALETTE.setdefault("leaf_olive", ((0.10, 0.17, 0.035), 0.65, 0.0))

FRAMES = 48


def wooden_fish(prefix, L, loc, heading=0.0, mat="fish_paint"):
    """Carved wooden fish, body along X (head toward +X before heading), belly down."""
    parts = []
    prof = [(0, -L / 2), (L * 0.05, -L * 0.46), (L * 0.10, -L * 0.36), (L * 0.13, -L * 0.15), (L * 0.13, L * 0.05),
            (L * 0.11, L * 0.22), (L * 0.07, L * 0.36), (L * 0.03, L * 0.45), (0, L * 0.5)]
    body = ipk.lathe(prefix + "_body", prof, mat, segs=16)
    for v in body.data.vertices:          # flatten sideways
        v.co.y *= 0.55
    body.rotation_euler = (0, math.pi / 2, 0)   # lathe axis Z -> X (+90 deg about Y maps z onto +x)
    parts.append(ipk.smooth(body))
    # the rounder end of the profile (z < 0) is the head at -X; the tail fin goes at +X
    tl = ipk.extrude_profile(prefix + "_tail", [(L * 0.44, 0), (L * 0.72, L * 0.20), (L * 0.64, 0), (L * 0.72, -L * 0.20)],
                             0.012, "gold_dark" if mat == "gold" else mat)
    parts.append(tl)
    dor = ipk.extrude_profile(prefix + "_dorsal", [(-L * 0.12, L * 0.11), (L * 0.05, L * 0.24), (L * 0.18, L * 0.10)],
                              0.01, "gold_dark" if mat == "gold" else mat)
    parts.append(dor)
    gilded = mat == "gold"

    def rad_at(x):      # body half-height at X (rotating +90 deg about Y maps the profile's z onto +X)
        z = x
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            if z0 <= z <= z1:
                return r0 + (r1 - r0) * (z - z0) / max(z1 - z0, 1e-6)
        return 0.0
    for s in (-1, 1):
        ex, ez = -L * 0.36, L * 0.035
        ey = s * rad_at(ex) * 0.55 * math.sqrt(max(0.0, 1 - (ez / rad_at(ex)) ** 2))
        if gilded:
            parts.append(ipk.smooth(ipk.torus(prefix + f"_eyering{s}", L * 0.028, L * 0.006, loc=(ex, ey, ez),
                                              material="gold_dark", segs=14, rsegs=4, rot=(math.pi / 2, 0, 0))))
            parts.append(ipk.smooth(ipk.sphere(prefix + f"_eye{s}", L * 0.024, loc=(ex, ey, ez), material="enamel_blk",
                                               segs=10, rings=6, scale=(1, 0.6, 1))))
        else:
            eye = ipk.smooth(ipk.sphere(prefix + f"_eyew{s}", L * 0.035, loc=(-L * 0.36, s * L * 0.045, L * 0.03),
                                        material="shell", segs=10, rings=6))
            pup = ipk.smooth(ipk.sphere(prefix + f"_eye{s}", L * 0.02, loc=(-L * 0.37, s * L * 0.07, L * 0.03),
                                        material="lacquer_blk", segs=8, rings=5))
            parts += [eye, pup]
        # gill line: a crescent behind the eye lying on the body surface, bowing toward the tail
        gp = []
        for k in range(9):
            t = k / 8 * 2 - 1
            gx = -L * 0.25 + L * 0.035 * (1 - t * t)
            rr = rad_at(gx)
            gz = t * rr * 0.75
            gy = s * (rr * 0.55 * math.sqrt(max(0.0, 1 - (gz / rr) ** 2)) + L * 0.002)
            gp.append((gx, gy, gz))
        parts.append(ipk.smooth(ipk.tube(prefix + f"_gill{s}", gp, L * 0.006, "gold_dark" if gilded else "lacquer_red",
                                         segs=5)))
    # scale bands (enamel inlay on the gilded fish), sized to sit just proud of the body
    for k in range(4):
        x = -L * 0.12 + k * L * 0.1
        rr = rad_at(x)
        bd = ipk.torus(prefix + f"_band{k}", rr + L * 0.002, L * 0.005, loc=(x, 0, 0),
                       material="enamel_blk" if gilded else "gold", segs=20, rsegs=4, rot=(0, math.pi / 2, 0))
        bd.scale = (1, 0.56, 1)
        parts.append(bd)
    # mount everything
    import mathutils
    M = mathutils.Matrix.Translation(Vector(loc)) @ mathutils.Matrix.Rotation(heading, 4, "Z")
    bpy.context.view_layer.update()
    for o in parts:
        o.matrix_world = M @ o.matrix_world
    return parts


def fish_target(v):
    H = v["H"]
    base, wheel, fish = [], [], []
    # water basin: stone, with water surface
    Rb = 0.95
    base.append(ipk.smooth(ipk.lathe("basin", [(0, 0), (Rb * 0.80, 0), (Rb * 0.86, 0.06), (Rb, 0.40), (Rb * 1.05, 0.44),
                                               (Rb * 1.05, 0.50), (Rb * 0.93, 0.50), (Rb * 0.90, 0.12), (0, 0.12)],
                                     "sandstone", segs=48), 30))
    base.append(ipk.cyl("water", Rb * 0.915, 0.30, loc=(0, 0, 0.12), material="water", segs=48))
    for i in range(16):
        a = 2 * math.pi * i / 16
        base.append(rosette(f"bros{i}", 0.05, (Rb * 1.0 * math.cos(a), Rb * 1.0 * math.sin(a), 0.24),
                            normal=(math.cos(a), math.sin(a), 0.3), material="brass"))
    # pole rising from the basin centre on a stepped pedestal (standing in the water)
    base.append(ipk.smooth(ipk.lathe("ped", [(0, 0.12), (0.22, 0.12), (0.22, 0.30), (0.16, 0.34), (0.16, 0.48),
                                             (0.11, 0.52), (0, 0.52)], "sandstone", segs=24)))
    base.append(rod("pole", (0, 0, 0.5), (0, 0, H), 0.055, "teak", segs=14, r2=0.04))
    for i in range(int((H - 1) / 0.6)):
        z = 0.9 + i * 0.6
        base.append(ipk.smooth(ipk.torus(f"pb{i}", 0.052 - 0.012 * z / H, 0.008, loc=(0, 0, z), material="brass", segs=14, rsegs=5)))
    # collar the wheel turns on
    zw = H - 0.55
    base.append(ipk.smooth(ipk.lathe("collar", [(0, 0), (0.07, 0), (0.09, 0.03), (0.09, 0.07), (0, 0.07)], "bronze",
                                     segs=16, loc=(0, 0, zw - 0.12))))
    # the revolving wheel (chakra-yantra): horizontal, 12 spokes, narrow gap between spokes for the arrow
    Rw = v["Rw"]
    wheel.append(ipk.smooth(ipk.torus("wrim", Rw, 0.03, loc=(0, 0, zw), material="teak", segs=48, rsegs=8)))
    wheel.append(ipk.smooth(ipk.torus("wrimg", Rw, 0.012, loc=(0, 0, zw + 0.028), material="gold", segs=48, rsegs=5)))
    wheel.append(ipk.smooth(ipk.lathe("whub", [(0, -0.06), (0.06, -0.06), (0.08, 0), (0.06, 0.06), (0, 0.06)], "bronze",
                                      segs=16, loc=(0, 0, zw))))
    for i in range(12):
        a = 2 * math.pi * i / 12
        wheel.append(rod(f"wsp{i}", (0.06 * math.cos(a), 0.06 * math.sin(a), zw), (Rw * math.cos(a), Rw * math.sin(a), zw),
                         0.016, "teak", segs=6))
        wheel.append(ipk.smooth(ipk.sphere(f"wbell{i}", 0.03, loc=(Rw * math.cos(a), Rw * math.sin(a), zw - 0.06),
                                           material="brass", segs=8, rings=5)))
    # fish on a short spindle above the wheel, turning the other way
    zf = H - 0.10
    fish.append(rod("spindle", (0, 0, zw + 0.06), (0, 0, zf), 0.018, "bronze", segs=8))
    fish.append(ipk.smooth(ipk.lathe("fishseat", [(0, 0), (0.05, 0), (0.06, 0.02), (0.03, 0.04), (0, 0.04)], "gold",
                                     segs=12, loc=(0, 0, zf))))
    fish += wooden_fish("fish", v["fishL"], (0, 0, zf + 0.085), heading=0.0, mat=v.get("fish_mat", "gold"))
    # bones
    arm = vlib.make_armature("ARM_" + v["name"], [
        ("root", (0, 0, 0), (0, 0, 0.6), None),
        ("wheel", (0, 0, zw), (0, 0, zw + 0.3), "root"),
        ("fish", (0, 0, zf), (0, 0, zf + 0.3), "root"),
    ])
    sk = vlib.skin_join(v["name"], [(base, "root"), (wheel, "wheel"), (fish, "fish")], arm)
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    sc = bpy.context.scene
    sc.render.fps = 24
    sc.frame_start, sc.frame_end = 1, FRAMES + 1
    pb = arm.pose.bones
    for f in range(1, FRAMES + 2, 4):
        t = (f - 1) / FRAMES
        pb["wheel"].rotation_euler = (0, 2 * math.pi * t, 0)      # bone points +Z: its Y axis is world Z
        pb["wheel"].keyframe_insert("rotation_euler", index=1, frame=f)
        pb["fish"].rotation_euler = (0, -2 * math.pi * t, 0)
        pb["fish"].keyframe_insert("rotation_euler", index=1, frame=f)
    arm.animation_data.action.name = v["name"] + "_Spin"
    sc.frame_set(1)
    return sk


def bird_on_branch(v):
    rnd = random.Random(11)
    p = []
    # trunk with root flare
    trunk = [(0, 0, 0), (0.02, 0.0, 0.8), (-0.03, 0.02, 1.6), (0.0, 0.05, 2.4), (0.04, 0.03, 3.0)]
    radii = [0.22, 0.16, 0.13, 0.11, 0.08]
    for k in range(len(trunk) - 1):
        p.append(ipk.smooth(rod(f"trunk{k}", trunk[k], trunk[k + 1], radii[k], "bark", segs=12, r2=radii[k + 1])))
    for i in range(5):
        a = 2 * math.pi * i / 5 + 0.3
        p.append(rod(f"root{i}", (0.1 * math.cos(a), 0.1 * math.sin(a), 0.3), (0.45 * math.cos(a), 0.45 * math.sin(a), 0.0),
                     0.08, "bark", segs=8, r2=0.03))
    # the target branch reaching toward -X at a good height, plus side branches
    br = [(0.0, 0.04, 2.35), (-0.5, 0.02, 2.55), (-1.1, -0.02, 2.62), (-1.6, -0.03, 2.60)]
    p.append(ipk.smooth(ipk.tube("branch", br, 0.06, "bark", segs=10)))
    p.append(rod("twig", br[-1], (-1.85, -0.05, 2.66), 0.03, "bark", segs=6))
    for k, (a, b, r) in enumerate([((0.02, 0.04, 2.8), (0.7, 0.3, 3.5), 0.07), ((0.03, 0.04, 3.0), (-0.3, -0.5, 3.7), 0.06),
                                   ((0.0, 0.05, 1.9), (0.8, -0.3, 2.4), 0.07)]):
        p.append(ipk.smooth(rod(f"limb{k}", a, b, r, "bark", segs=8, r2=r * 0.5)))
    # foliage: clusters of small, lumpy leaf masses (kept away from the target branch so the bird reads)
    import bmesh
    for k, c in enumerate([(0.7, 0.3, 3.6), (-0.3, -0.5, 3.8), (0.1, 0.1, 3.3), (0.85, -0.3, 2.55), (0.4, 0.5, 3.1),
                           (-0.5, 0.3, 3.5)]):
        for j in range(7):
            off = Vector((rnd.uniform(-0.38, 0.38), rnd.uniform(-0.38, 0.38), rnd.uniform(-0.18, 0.25)))
            r = rnd.uniform(0.20, 0.34)
            bm = bmesh.new()
            bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r)
            ph = rnd.uniform(0, 6.28)
            for vt in bm.verts:
                q = vt.co
                n = (math.sin(q.x * 19 + ph) * math.sin(q.y * 23 - ph) + 0.6 * math.sin(q.z * 31 + 2 * ph))
                vt.co = q * (1 + 0.09 * n)
                vt.co.z *= 0.78
            o = ipk.obj_from_bm(f"leaf{k}{j}", bm, "foliage" if (j + k) % 3 else "leaf_olive")
            o.location = Vector(c) + off
            p.append(ipk.smooth(o, 80))
    # the target: a carved, painted wooden kite (Brahminy-kite colouring: cream head and breast, chestnut body and
    # wings with black tips) clamped to the branch with a brass band, facing -Y toward the archers
    bx, by, bz = -1.25, -0.02, 2.62 + 0.06
    from mathutils import Matrix
    bird = []
    tilt = math.radians(22)                      # body axis rises toward the head (-Y)
    ax = Vector((0, -math.cos(tilt), math.sin(tilt)))
    c0 = Vector((bx, by + 0.02, bz + 0.13))
    prof = [(0, -0.17), (0.035, -0.15), (0.065, -0.09), (0.085, 0.0), (0.082, 0.06), (0.065, 0.11), (0.04, 0.15), (0, 0.17)]
    body = ipk.lathe("birdbody", prof, "kite_chestnut", segs=18)
    body.scale = (0.82, 1.0, 1.0)
    body.rotation_euler = Vector((0, 0, 1)).rotation_difference(ax).to_euler()
    body.location = c0
    bird.append(ipk.smooth(body))
    breast = ipk.sphere("birdbreast", 1, loc=tuple(c0 + ax * 0.085 - Vector((0, 0.022, 0.028))), material="ivory", segs=16,
                        rings=8, scale=(0.055, 0.05, 0.07))
    bird.append(ipk.smooth(breast))
    hc = c0 + ax * 0.19 + Vector((0, -0.005, 0.015))
    bird.append(ipk.smooth(ipk.sphere("birdhead", 1, loc=tuple(hc), material="ivory", segs=16, rings=10,
                                      scale=(0.040, 0.050, 0.042))))
    bird.append(ipk.smooth(ipk.sphere("birdneck", 1, loc=tuple((hc + c0 + ax * 0.12) / 2), material="ivory", segs=12,
                                      rings=6, scale=(0.042, 0.045, 0.045))))
    # hooked beak: horn-coloured cone forward, tip curving down
    bk0 = hc + Vector((0, -0.040, -0.004))
    beak = ipk.cyl("beak", 0.016, 0.045, material="horn_ochre", segs=10, r2=0.006)
    beak.rotation_euler = vlib.rot_to((0, -1, -0.15))
    beak.location = bk0
    bird.append(ipk.smooth(beak))
    hook = ipk.cyl("beakhook", 0.007, 0.022, material="horn_ochre", segs=8, r2=0.001)
    hook.rotation_euler = vlib.rot_to((0, -0.5, -1))
    hook.location = bk0 + Vector((0, -0.043, -0.006))
    bird.append(ipk.smooth(hook))
    for sd in (-1, 1):
        ec = hc + Vector((sd * 0.031, -0.024, 0.010))
        bird.append(ipk.smooth(ipk.sphere(f"beye{sd}", 0.0095, loc=tuple(ec), material="enamel_blk", segs=10, rings=5)))
        bird.append(ipk.smooth(ipk.torus(f"bring{sd}", 0.011, 0.0025, loc=tuple(ec), material="gold", segs=12, rsegs=4,
                                         rot=(0, math.pi / 2 * sd, 0))))
        # folded wing: a long tapered plate along the flank, scalloped primaries at the rear, black tips
        wing_pts = [(0.10, 0.03), (0.04, 0.045), (-0.06, 0.035), (-0.16, 0.012), (-0.22, -0.005), (-0.205, -0.02),
                    (-0.17, -0.018), (-0.155, -0.032), (-0.12, -0.03), (-0.10, -0.045), (-0.04, -0.05), (0.06, -0.035)]
        wg = ipk.extrude_profile(f"wing{sd}", wing_pts, 0.014, "kite_chestnut")
        tip = ipk.extrude_profile(f"wtip{sd}", [(-0.15, 0.016), (-0.22, -0.004), (-0.205, -0.02), (-0.17, -0.018),
                                                (-0.155, -0.032), (-0.14, -0.02)], 0.016, "enamel_blk")
        band_ = ipk.extrude_profile(f"wband{sd}", [(0.07, 0.04), (0.055, 0.042), (0.045, -0.042), (0.06, -0.04)],
                                    0.017, "gold")
        wrot = (Matrix.Rotation(-tilt, 4, "X") @ Matrix.Rotation(-math.pi / 2, 4, "Z")).to_euler()
        for o in (wg, tip, band_):
            # profile x runs along the body axis (head +), z up; turn x onto the rising body axis, thickness sideways
            o.rotation_euler = wrot
            o.location = c0 + Vector((sd * 0.068, 0.0, 0.012))
            bird.append(o)
        # legs with talons gripping the branch
        lg0 = c0 + Vector((sd * 0.03, 0.01, -0.06))
        lg1 = Vector((bx + sd * 0.03, by, 2.62 + 0.055))
        bird.append(rod(f"leg{sd}", lg0, lg1, 0.008, "horn_ochre", segs=6))
        for t in range(3):
            a = math.radians(-35 + 35 * t)
            bird.append(ipk.smooth(ipk.tube(f"talon{sd}{t}", [tuple(lg1), tuple(lg1 + Vector((0.02 * math.sin(a), -0.035 * math.cos(a), -0.012))),
                                                             tuple(lg1 + Vector((0.025 * math.sin(a), -0.045 * math.cos(a), -0.04)))],
                                            0.0045, "horn_ochre", segs=5)))
    # fanned tail
    tl = ipk.extrude_profile("btail", [(-0.03, 0), (0.03, 0), (0.055, 0.15), (0.03, 0.16), (0.0, 0.15), (-0.03, 0.16),
                                       (-0.055, 0.15)], 0.012, "kite_chestnut")
    tl.rotation_euler = (math.radians(-90 - 25), 0, 0)
    tl.location = c0 - ax * 0.15 + Vector((0, 0, 0.0))
    bird.append(tl)
    # brass clamp band round the branch under the perch: the bird is a made target
    bird.append(ipk.smooth(ipk.torus("clamp", 0.066, 0.012, loc=(bx + 0.06, by, 2.62 - 0.005), material="brass",
                                     segs=18, rsegs=5, rot=(0, math.pi / 2, 0))))
    p += bird
    p = [o for o in p if o.name in bpy.context.scene.objects]
    return vlib.join_static(v["name"], p)


def archery_butt(v):
    p = []
    # straw bale disc on an A-frame stand, leaning back
    R = 0.6
    face = ipk.smooth(ipk.lathe("bale", [(0, -0.18), (R * 0.95, -0.18), (R, -0.12), (R, 0.12), (R * 0.95, 0.18), (0, 0.18)],
                                "thatch", segs=40))
    face.rotation_euler = (math.radians(80), 0, 0)
    face.location = (0, 0, 1.05)
    p.append(face)
    for k, (r, m) in enumerate([(0.36, "terracotta"), (0.27, "palm_leaf"), (0.11, "lacquer_blk")]):
        n = Vector((0, -math.cos(math.radians(10)), math.sin(math.radians(10))))
        c = Vector((0, 0, 1.05)) + n * (0.181 + 0.003 * k)
        p.append(vlib.disc(f"ring{k}", r, tuple(c), tuple(n), m, depth=0.004, segs=40))
    for s in (-1, 1):
        p.append(rod(f"legf{s}", (s * 0.55, -0.15, 0), (s * 0.2, 0.05, 1.75), 0.035, "bamboo", segs=8))
    p.append(rod("legb", (0, 0.8, 0), (0, 0.05, 1.70), 0.035, "bamboo", segs=8))
    p.append(rod("bar", (-0.45, -0.05, 0.5), (0.45, -0.05, 0.5), 0.03, "bamboo", segs=8))
    p.append(ipk.torus("lash", 0.06, 0.015, loc=(0, 0.05, 1.72), material="rope", segs=12, rsegs=5))
    return vlib.join_static(v["name"], p)


BUILDERS = {
    "IPK_Tgt_Swayamvara_Fish": (fish_target, dict(name="IPK_Tgt_Swayamvara_Fish", H=6.0, Rw=0.62, fishL=0.55),
                                "Draupadi's swayamvara target: carved gilded fish (black-enamel scale bands, enamel eyes) on a spindle above "
                                "a horizontal 12-spoke revolving wheel with brass bells, on a 6 m teak pole rising from a "
                                "sandstone water basin (archer aims by the reflection). Rigged: root, wheel, fish; "
                                "action _Spin 48 f (wheel one turn, fish one turn the other way)."),
    "IPK_Tgt_Bird_Branch": (bird_on_branch, dict(name="IPK_Tgt_Bird_Branch"),
                            "Drona's tournament test: carved wooden kite painted cream and chestnut with black wing tips, enamel eyes and a hooked beak, clamped with a brass band to a bare branch of a tree "
                            "(trunk with root flare and foliage clumps), bird about 3 m above ground, facing -Y."),
    "IPK_Tgt_ArcheryButt": (archery_butt, dict(name="IPK_Tgt_ArcheryButt"),
                            "Practice butt for the Kuru tournament grounds: straw bale target with an earth-red and black painted eye on a "
                            "bamboo tripod, 1.8 m."),
}

if __name__ == "__main__":
    ipk.run_cli(BUILDERS, HERE)
