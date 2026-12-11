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

FRAMES = 48


def wooden_fish(prefix, L, loc, heading=0.0, mat="fish_paint"):
    """Carved wooden fish, body along X (head toward +X before heading), belly down."""
    parts = []
    prof = [(0, -L / 2), (L * 0.05, -L * 0.46), (L * 0.10, -L * 0.36), (L * 0.13, -L * 0.15), (L * 0.13, L * 0.05),
            (L * 0.11, L * 0.22), (L * 0.07, L * 0.36), (L * 0.03, L * 0.45), (0, L * 0.5)]
    body = ipk.lathe(prefix + "_body", prof, mat, segs=16)
    for v in body.data.vertices:          # flatten sideways
        v.co.y *= 0.55
    body.rotation_euler = (0, math.pi / 2, 0)   # lathe axis Z -> X; z = -L/2 is the tail end -> becomes -X? (rot +90 about Y maps z to -x)
    parts.append(ipk.smooth(body))
    # after the rotation, the profile's +z end (head, rounder) lies at -X; so the tail is at +X
    tl = ipk.extrude_profile(prefix + "_tail", [(L * 0.44, 0), (L * 0.72, L * 0.20), (L * 0.64, 0), (L * 0.72, -L * 0.20)],
                             0.012, mat)
    parts.append(tl)
    dor = ipk.extrude_profile(prefix + "_dorsal", [(-L * 0.12, L * 0.11), (L * 0.05, L * 0.24), (L * 0.18, L * 0.10)],
                              0.01, mat)
    parts.append(dor)
    for s in (-1, 1):
        eye = ipk.smooth(ipk.sphere(prefix + f"_eyew{s}", L * 0.035, loc=(-L * 0.36, s * L * 0.045, L * 0.03),
                                    material="shell", segs=10, rings=6))
        pup = ipk.smooth(ipk.sphere(prefix + f"_eye{s}", L * 0.02, loc=(-L * 0.37, s * L * 0.07, L * 0.03),
                                    material="lacquer_blk", segs=8, rings=5))
        parts += [eye, pup]
        gill = ipk.torus(prefix + f"_gill{s}", L * 0.09, L * 0.006, loc=(-L * 0.25, s * L * 0.05, 0), material="lacquer_red",
                         segs=16, rsegs=4, rot=(math.pi / 2, 0, 0))
        parts.append(gill)
    # scale rings painted as thin bands
    for k in range(4):
        x = -L * 0.1 + k * L * 0.1
        parts.append(ipk.torus(prefix + f"_band{k}", L * 0.118, L * 0.005, loc=(x, 0, 0), material="gold", segs=16, rsegs=4,
                               rot=(0, math.pi / 2, 0)))
        parts[-1].scale = (1, 0.58, 1)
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
    fish += wooden_fish("fish", v["fishL"], (0, 0, zf + 0.085), heading=0.0)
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
    # foliage clusters (kept away from the target branch so the bird reads)
    for k, c in enumerate([(0.7, 0.3, 3.6), (-0.3, -0.5, 3.8), (0.1, 0.1, 3.3), (0.85, -0.3, 2.55), (0.4, 0.5, 3.1),
                           (-0.5, 0.3, 3.5)]):
        for j in range(3):
            off = Vector((rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), rnd.uniform(-0.15, 0.2)))
            s = rnd.uniform(0.35, 0.55)
            o = ipk.sphere(f"leaf{k}{j}", s, loc=tuple(Vector(c) + off), material="foliage", segs=10, rings=6,
                           scale=(1, 1, 0.75))
            for vt in o.data.vertices:
                vt.co *= 1 + 0.15 * math.sin(vt.co.x * 23 + vt.co.y * 17 + vt.co.z * 11)
            p.append(ipk.smooth(o, 80))
    # the wooden bird (a carved, painted kite/vulture-like bird) perched on the branch, facing -Y (toward the archers)
    bx, by, bz = -1.25, -0.02, 2.62 + 0.06
    L = 0.42
    body = ipk.sphere("birdbody", 1, loc=(bx, by, bz + 0.13), material="teak", segs=16, rings=10, scale=(0.09, 0.17, 0.11))
    body.rotation_euler = (math.radians(-20), 0, 0)
    p.append(ipk.smooth(body))
    p.append(ipk.smooth(ipk.sphere("birdhead", 0.07, loc=(bx, by - 0.15, bz + 0.27), material="teak", segs=14, rings=8)))
    beak = ipk.cyl("beak", 0.025, 0.08, loc=(bx, by - 0.20, bz + 0.27), material="brass", segs=8, r2=0.002,
                   rot=(math.radians(100), 0, 0))
    p.append(beak)
    for s in (-1, 1):
        hc = Vector((bx, by - 0.15, bz + 0.27))
        dv = Vector((s * 0.75, -0.6, 0.25)).normalized()
        p.append(ipk.smooth(ipk.sphere(f"beye{s}", 0.016, loc=tuple(hc + dv * 0.062), material="shell", segs=8, rings=5)))
        p.append(ipk.smooth(ipk.sphere(f"bpup{s}", 0.008, loc=tuple(hc + dv * 0.075), material="lacquer_blk", segs=8,
                                       rings=4)))
        wing = ipk.extrude_profile(f"wing{s}", [(-0.10, 0.05), (0.20, 0.02), (0.32, -0.05), (-0.06, -0.06)], 0.018,
                                   "lacquer_red")
        wing.location = (bx + s * 0.085, by + 0.02, bz + 0.15)
        wing.rotation_euler = (0, math.radians(-8 * s), math.pi / 2)
        p.append(wing)
        p.append(rod(f"leg{s}", (bx + s * 0.04, by, bz + 0.06), (bx + s * 0.04, by, bz - 0.04), 0.012, "brass", segs=6))
    tail = ipk.extrude_profile("btail", [(-0.05, 0), (0.05, 0), (0.08, 0.16), (-0.08, 0.16)], 0.015, "teak")
    tail.location = (bx, by + 0.15, bz + 0.07)
    tail.rotation_euler = (math.radians(-80), 0, 0)
    p.append(tail)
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
                                "Draupadi's swayamvara target: wooden fish (painted, gold bands, eyes) on a spindle above "
                                "a horizontal 12-spoke revolving wheel with brass bells, on a 6 m teak pole rising from a "
                                "sandstone water basin (archer aims by the reflection). Rigged: root, wheel, fish; "
                                "action _Spin 48 f (wheel one turn, fish one turn the other way)."),
    "IPK_Tgt_Bird_Branch": (bird_on_branch, dict(name="IPK_Tgt_Bird_Branch"),
                            "Drona's tournament test: carved, painted wooden bird perched on a bare branch of a tree "
                            "(trunk with root flare and foliage clumps), bird about 3 m above ground, facing -Y."),
    "IPK_Tgt_ArcheryButt": (archery_butt, dict(name="IPK_Tgt_ArcheryButt"),
                            "Practice butt for the Kuru tournament grounds: straw bale target with an earth-red and black painted eye on a "
                            "bamboo tripod, 1.8 m."),
}

if __name__ == "__main__":
    ipk.run_cli(BUILDERS, HERE)
