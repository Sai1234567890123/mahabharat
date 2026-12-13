"""A09 studio-process demo: one signature shot on the Karna hero rig, a heavy bow draw and release (73 f, about 3 s at
24 fps), authored in the four passes a feature animator hands through dailies. Free, cloud Blender 5.3 (bpy module).

  python3 -I passes.py [--rig PATH] [--out DIR] [--no-render] [--test]

  --rig        hero rig .blend (default: the highest studio/cast/karna/model/rig/karna_hero_v*.blend)
  --out        output folder (default /mnt/project-files/body-anim/process/KARNA_passes/)
  --no-render  build the actions, bake and measure, save the .blend; skip the renders
  --test       render one still per key pose of the polish pass only (pose check)

The four passes, each saved as its own Action (fake user) with two slots: KARNA_rig (the body) and KARNA_bow_rig
(the bow, string, arrow, quiver and tassel mechanical rig built here):
  pass_blocking   7 key poses only (stand, anticipation, nock, full draw, hold, release, follow-through), every
                  control keyed on every key, CONSTANT interpolation (stepped, as shown in blocking dailies)
  pass_spline     the same 7 keys plus 5 breakdowns that shape the arcs (hand lift to the quiver, arrow carried
                  around outside the shoulder, the set/raise, the release arc, a final settle), Bezier with
                  auto-clamped handles (no overshoot between keys)
  pass_polish     the spline keys reworked: overlapping action (chest +1 f, neck +2 f, head +3 f, right shoulder +1 f,
                  bow forearm +1 f, bow hand and fingers +2 f behind the hips), a moving hold at full draw (expansion
                  through the clicker, breath, a sub-centimetre bow-arm drift), weight back onto the rear foot in the
                  anticipation and onto the front (left) foot through release, an overshoot-and-settle after the
                  release, release fingers that flick open past straight, then relax
  pass_secondary  the polish body plus baked secondary motion on the bow rig: string vibration after the loose,
                  bow-limb recoil, the bow rolling forward in the open hand, a damped spring on the back quiver and a
                  verlet-simulated 3-bone tassel chain tied under the bow grip (baked to a key on every frame)
The bow limbs bend with the measured draw length and the string follows the drawing fingers in every pass (that is the
mechanism, not secondary); only pass_secondary adds the oscillations.

Outputs (never into the repo):
  KARNA_passes_grid.mp4        2x2 grid, one cell per pass (labelled), 320x426 per cell, rendered on twos, 12 fps
  KARNA_passes_arcs.png        motion trails of the drawing hand (and the bow hand), spline vs polish, frame dots
  KARNA_passes_key.png         a mid-action still (full draw, secondary pass)
  KARNA_passes.blend           rig + bow rig + the four actions
  KARNA_passes.json            key frames, per-pass checks (foot slide, hand arc smoothness, anchor drift, keys)
"""
import json, math, pathlib, subprocess, sys, time

sys.path.insert(0, "/home/claude/mahabharat/studio/tools/blender/production")
sys.path.insert(0, "/home/claude/mahabharat/studio/tools/blender")

import bpy
from mathutils import Vector, Matrix, Quaternion

import common
import anim_library as AL
from anim_library import Poser, stance_feet, lerp
import moves

FPS = 24
N = 73                                                   # frames 1..73 = 3.0 s
ASSET = "KARNA_passes"
RIG_DIR = pathlib.Path("/home/claude/mahabharat/studio/cast/karna/model/rig")
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

DOWN, NOCK, SET, ANCHOR, LOOSE = moves.DOWN, moves.NOCK, moves.SET, moves.ANCHOR, moves.LOOSE
BOW_LOW, BOW_UP, BOW_FOLLOW = moves.BOW_LOW, moves.BOW_UP, moves.BOW_FOLLOW
QUIVER = AL.QUIVER
GRIP_SIDE = (0.15, -0.8, 0.6)                            # bow carried tip-forward at the side
GRIP_LOW = (0.1, -0.35, 0.93)
GRIP_UP = (0.05, 0.0, 1.0)

F_GRAB, F_NOCK, F_RELEASE = 10, 18, 46                   # arrow leaves the quiver, is nocked, is loosed


def add(a, b):
    return tuple(add(x, y) for x, y in zip(a, b)) if isinstance(a, tuple) and isinstance(a[0], tuple) else \
        tuple(x + y for x, y in zip(a, b))


# ==== key poses (directions in the left-arm convention of anim_library, hero frame; cog in m for a 1.85 m hero) ======
def P0(**kw):
    d = dict(cog=(0, 0, -0.015), hips=(0, 0, 4), chest=(0, 0, 3), neck=(0, 0, 0), head=(0, 0, 55),
             bow=lerp(DOWN, BOW_LOW, 0.35), grip=GRIP_SIDE, bcurl=82, str=DOWN, scurl=20)
    d.update(kw)
    return d


STAND = P0()
ANTIC = P0(cog=(-0.03, 0.01, -0.06), hips=(0, 0, 12), chest=(3, 0, -6), head=(5, 0, 60), bow=BOW_LOW, grip=GRIP_LOW,
           str=QUIVER, scurl=45)
NOCKP = P0(cog=(0, 0, -0.045), hips=(0, 0, 8), chest=(2, 0, 4), head=(4, 0, 70), bow=BOW_LOW, grip=GRIP_LOW,
           str=NOCK, scurl=50)
DRAW = P0(cog=(0.015, 0, -0.045), hips=(0, 0, 8), chest=(-3, 0, 6), head=(0, 0, 74), bow=BOW_UP, grip=GRIP_UP,
          str=ANCHOR, scurl=58)
HOLD = dict(DRAW, chest=(-4, 0, 6.5), cog=(0.015, 0, -0.05))
RELEASE = P0(cog=(0.025, 0, -0.045), hips=(0, 0, 9), chest=(-1, 0, 9), head=(0, 0, 74), bow=lerp(BOW_UP, BOW_FOLLOW, 0.35),
             grip=GRIP_UP, str=LOOSE, scurl=0)
FOLLOW = P0(cog=(0.035, 0, -0.04), hips=(0, 0, 9), chest=(0, 0, 8), head=(-2, 0, 72), bow=BOW_FOLLOW, grip=GRIP_UP,
            str=lerp(ANCHOR, LOOSE, 0.8), scurl=15)

BLOCKING = [(1, "stand", STAND), (10, "anticipation", ANTIC), (18, "nock", NOCKP), (32, "full_draw", DRAW),
            (44, "hold", HOLD), (46, "release", RELEASE), (58, "follow_through", FOLLOW)]

# breakdowns: they decide the arcs between the keys
BD_LIFT = P0(cog=(-0.015, 0.005, -0.04), hips=(0, 0, 8), chest=(1.5, 0, -2), head=(2, 0, 58), bow=lerp(BOW_LOW, DOWN, 0.4),
             grip=GRIP_LOW, str=add(lerp(DOWN, QUIVER, 0.45), ((0.35, 0.25, 0.1), (0.3, 0.2, 0.0), (0, 0, 0))), scurl=30)
BD_CARRY = P0(cog=(-0.012, 0.005, -0.055), hips=(0, 0, 10), chest=(2.5, 0, -1), head=(4, 0, 66), bow=BOW_LOW, grip=GRIP_LOW,
              str=add(lerp(QUIVER, NOCK, 0.5), ((0.55, 0.1, 0.0), (0.45, 0.0, 0.1), (0.3, 0, 0.1))), scurl=50)
BD_SET = P0(cog=(0.008, 0, -0.045), hips=(0, 0, 8), chest=(-1, 0, 5), head=(2, 0, 73), bow=lerp(BOW_LOW, BOW_UP, 0.85),
            grip=lerp(GRIP_LOW, GRIP_UP, 0.85), str=SET, scurl=55)
BD_REL = P0(cog=(0.03, 0, -0.043), hips=(0, 0, 9), chest=(-0.5, 0, 9), head=(-1, 0, 74), bow=lerp(BOW_UP, BOW_FOLLOW, 0.6),
            grip=GRIP_UP, str=add(lerp(LOOSE, FOLLOW["str"], 0.3), ((0, 0, 0.12), (0, 0, 0.1), (0, 0, 0.05))), scurl=6)
SETTLE = dict(FOLLOW, bow=lerp(BOW_FOLLOW, BOW_LOW, 0.12), cog=(0.032, 0, -0.035), chest=(0, 0, 7.5), scurl=18)

SPLINE = sorted(BLOCKING + [(5, "bd_lift", BD_LIFT), (14, "bd_carry", BD_CARRY), (25, "bd_set", BD_SET),
                            (49, "bd_release_arc", BD_REL), (70, "settle", SETTLE)])


def polished():
    """polish: weight shift, moving hold, overshoot + settle, finger flick; the chain offsets are applied on the curves"""
    k = {n: dict(p) for f, n, p in SPLINE}
    k["anticipation"].update(cog=(-0.05, 0.012, -0.075), hips=(0, 1.5, 13))           # weight back onto the rear foot, sink
    k["bd_carry"].update(cog=(-0.03, 0.006, -0.065))
    k["nock"].update(cog=(-0.008, 0, -0.05))
    k["bd_set"].update(cog=(0.008, 0, -0.05))
    k["full_draw"].update(cog=(0.02, 0, -0.05), hips=(0, -1, 8))
    hold_mid = dict(k["full_draw"], cog=(0.022, 0, -0.053), chest=(-4.2, 0, 6.6), head=(0, 0, 74.4),
                    str=add(ANCHOR, ((0.0, 0.025, 0), (0.0, 0.02, 0), (0, 0.015, 0))),          # expansion: elbow creeps back
                    bow=add(BOW_UP, ((0, 0, 0.006), (0, 0, 0.008), (0, 0, 0.006))))           # sub-cm drift of the bow arm
    k["hold"].update(cog=(0.024, 0, -0.055), chest=(-4.8, 0, 7.0), head=(0.3, 0, 74.6),
                     str=add(ANCHOR, ((0.0, 0.045, 0.005), (0.0, 0.035, 0), (0, 0.025, 0))),
                     bow=add(BOW_UP, ((0, 0, -0.004), (0, 0, 0.004), (0, 0, 0.01))))
    k["release"].update(cog=(0.04, 0, -0.047), hips=(0, -2, 10), scurl=-12)            # fingers flick past straight
    k["bd_release_arc"].update(cog=(0.05, 0, -0.045), scurl=2)
    k["follow_through"].update(cog=(0.058, 0, -0.04), hips=(0, -2.5, 9))                 # onto the front (left) foot
    over = dict(k["follow_through"], cog=(0.064, 0, -0.042), chest=(0.5, 0, 10), str=lerp(ANCHOR, LOOSE, 0.95),
                bow=lerp(BOW_FOLLOW, BOW_UP, -0.15), scurl=12)                           # overshoot ...
    k["settle"].update(cog=(0.05, 0, -0.036), chest=(0, 0, 8), str=lerp(ANCHOR, LOOSE, 0.78), scurl=20)   # ... and settle
    keys = [(f, n, k[n]) for f, n, _ in SPLINE] + [(38, "moving_hold", hold_mid), (63, "overshoot", over)]
    return sorted(keys)


POLISH = polished()
OFFSETS = {"chest": 1, "neck": 2, "head": 3, "shoulder.R": 1, "forearm_fk.L": 1, "hand_fk.L": 2}
OFFSETS.update({f"{f}.{k}.L": 2 for f in ("f_index", "f_middle", "f_ring", "f_pinky", "thumb") for k in ("01", "02", "03")})


def pose(P, c):
    P.begin()
    stance_feet(P, "archer", 1.0)
    P.trunk(cog=c["cog"], hips=c["hips"], chest=c["chest"], neck=c["neck"], head=c["head"])
    P.legfix()
    up, fo, _ = c["bow"]
    P.arm("L", up, fo, space="root")
    P.grip("L", c["grip"], space="root")
    P.fingers("L", c["bcurl"], thumb=50)
    up, fo, ha = c["str"]
    P.arm("R", up, fo, ha, (0, 1, 0), space="root")
    P.fingers("R", c["scurl"], thumb=30 if c["scurl"] > 10 else c["scurl"] * 2)
    bpy.context.view_layer.update()


def record(P):
    return {b: (tuple(P.pb[b].location), tuple(P.pb[b].rotation_quaternion)) for b in P.touched}


# ==== actions ===============================================================================================================
def new_action(name, rig, fx):
    act = bpy.data.actions.new(name); act.use_fake_user = True
    s_rig = act.slots.new(id_type="OBJECT", name=rig.name)
    s_fx = act.slots.new(id_type="OBJECT", name=fx.name)
    strip = act.layers.new("Layer").strips.new(type="KEYFRAME")
    act.frame_range = (1, N); act.use_frame_range = True
    return act, s_rig, s_fx, strip


def write_fc(cb, path, idx, group, frames, vals, interp):
    fc = cb.fcurves.new(path, index=idx, group_name=group)
    fc.keyframe_points.add(len(frames))
    co = []
    for f, v in zip(frames, vals):
        co += [f, v]
    fc.keyframe_points.foreach_set("co", co)
    for kp in fc.keyframe_points:
        kp.interpolation = interp
        if interp == "BEZIER":
            kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
    fc.update()
    return fc


def body_keys(cb, keys, interp, offsets=None):
    """keys: [(frame, name, record)]; every control touched by any key is keyed on every key"""
    bones = sorted(set().union(*[set(r) for _, _, r in keys]))
    n = 0
    for b in bones:
        off = (offsets or {}).get(b, 0)
        frames = [min(f + off, N) if f > 1 else 1 for f, _, _ in keys]
        frames = [f for f in frames]
        locs = [r.get(b, ((0, 0, 0), None))[0] for _, _, r in keys]
        qs = [r.get(b, (None, (1, 0, 0, 0)))[1] for _, _, r in keys]
        for i in range(1, len(qs)):
            if sum(x * y for x, y in zip(qs[i], qs[i - 1])) < 0:
                qs[i] = tuple(-x for x in qs[i])
        uniq = sorted(set(frames))                                         # offsets may push two keys onto N
        sel = [max(i for i, f in enumerate(frames) if f == u) for u in uniq]
        base = f'pose.bones["{b}"]'
        if any(abs(v) > 1e-6 for l in locs for v in l):
            for i in range(3):
                write_fc(cb, base + ".location", i, b, uniq, [locs[j][i] for j in sel], interp); n += len(uniq)
        for i in range(4):
            write_fc(cb, base + ".rotation_quaternion", i, b, uniq, [qs[j][i] for j in sel], interp); n += len(uniq)
    for sd in "LR":
        for bone, prop, v in ((f"upper_arm_parent.{sd}", "IK_FK", 1.0), (f"thigh_parent.{sd}", "IK_FK", 0.0),
                              (f"thigh_parent.{sd}", "IK_Stretch", 0.0)):
            write_fc(cb, f'pose.bones["{bone}"]["{prop}"]', 0, bone, [1], [v], "CONSTANT")
    return n


def bow_pt(z, s):
    """the bow's centre line in bow space, a smooth arc from tip to tip through the grip"""
    L, br = 0.85 * s, 0.14 * s
    u = z / L
    return Vector((0, -br * (1 - u * u) * (1 + 0.25 * u * u), z))


# ==== the bow rig (mechanical: grip, two-segment limbs, string to a nock bone, arrow, quiver, tassel chain) ===========
def mat(name, col, metal=0.0, rough=0.5, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    return m


def mesh_obj(name, verts, faces, m):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = True
    return o


def tube(name, pts, radii, m, seg=8):
    """a tube through pts (local coords) with a radius per point"""
    vs, fs = [], []
    for i, (p, r) in enumerate(zip(pts, radii)):
        p = Vector(p)
        d = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
        a = d.orthogonal().normalized(); b = d.cross(a)
        for k in range(seg):
            t = 2 * math.pi * k / seg
            vs.append(tuple(p + (a * math.cos(t) + b * math.sin(t)) * r))
    for i in range(len(pts) - 1):
        for k in range(seg):
            a0, a1 = i * seg + k, i * seg + (k + 1) % seg
            fs.append((a0, a1, a1 + seg, a0 + seg))
    return mesh_obj(name, vs, fs, m)


def build_bow_rig(s):
    """designed in bow space: string line on z (x = y = 0), the grip bulges toward -y (the target), tips at z = +-L"""
    L, br = 0.85 * s, 0.14 * s
    arm = bpy.data.armatures.new("KARNA_bow_rig"); fx = bpy.data.objects.new("KARNA_bow_rig", arm)
    bpy.context.scene.collection.objects.link(fx)
    bpy.context.view_layer.objects.active = fx
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.edit_bones

    def bone(n, h, t, parent=None):
        b = eb.new(n); b.head = h; b.tail = t
        if parent:
            b.parent = eb[parent]
        return b

    bowpt = lambda z: bow_pt(z, s)
    bone("bow", (0, 0, 0), (0, 0, 0.1 * s))
    bone("limb_up.1", bowpt(0.12 * s), bowpt(0.48 * s), "bow")
    bone("limb_up.2", bowpt(0.48 * s), bowpt(L), "limb_up.1")
    bone("limb_lo.1", bowpt(-0.12 * s), bowpt(-0.48 * s), "bow")
    bone("limb_lo.2", bowpt(-0.48 * s), bowpt(-L), "limb_lo.1")
    bone("string_up", bowpt(L), (0, 0, 0), "limb_up.2")
    bone("string_lo", bowpt(-L), (0, 0, 0), "limb_lo.2")
    bone("nock", (0, 0, 0), (0, 0.06 * s, 0))
    bone("arrow", (0, 0, 0), (0, 0.1 * s, 0))
    bone("quiver", (0, 0, 0), (0, 0.1 * s, 0))
    for i in range(3):
        bone(f"tassel.{i + 1}", (0, 0, 0), (0, 0.07 * s, 0))
    bpy.ops.object.mode_set(mode="OBJECT")
    for n in ("string_up", "string_lo"):
        c = fx.pose.bones[n].constraints.new("STRETCH_TO")
        c.target = fx; c.subtarget = "nock"; c.volume = "NO_VOLUME"; c.rest_length = arm.bones[n].length
    for pb in fx.pose.bones:
        pb.rotation_mode = "QUATERNION"

    wood = mat("bow_wood", (0.09, 0.035, 0.015), rough=0.45)
    gold = mat("bow_gold", (0.85, 0.6, 0.2), metal=1.0, rough=0.3)
    strm = mat("bow_string", (0.95, 0.92, 0.8), rough=0.6, emit=0.4)
    red = mat("tassel_red", (0.55, 0.04, 0.03), rough=0.7)
    leather = mat("quiver_leather", (0.22, 0.1, 0.04), rough=0.65)
    steel = mat("arrow_steel", (0.75, 0.75, 0.78), metal=0.8, rough=0.3)
    feather = mat("arrow_feather", (0.9, 0.88, 0.82), rough=0.8)
    shaft = mat("arrow_shaft", (0.78, 0.6, 0.32), rough=0.5)

    zs = [L * (-1 + 2 * i / 48) for i in range(49)]
    radii = [0.017 * s * (1 - 0.45 * abs(z / L)) * (1.35 if abs(z) < 0.1 * s else 1.0) for z in zs]
    bowm = tube("KARNA_bow", [tuple(bowpt(z)) for z in zs], radii, wood, seg=10)
    for z in (0.11 * s, -0.11 * s, L * 0.97, -L * 0.97):                 # gold bands at the grip and the tips
        t = tube("bow_band", [tuple(bowpt(z - 0.02 * s)), tuple(bowpt(z + 0.02 * s))], [0.021 * s] * 2, gold, seg=10)
        t.parent = bowm
    # skin the bow: grip rigid, each limb in two segments with a soft blend
    groups = {n: bowm.vertex_groups.new(name=n) for n in ("bow", "limb_up.1", "limb_up.2", "limb_lo.1", "limb_lo.2")}

    def sm(a, b, x):
        u = min(max((x - a) / (b - a), 0), 1); return u * u * (3 - 2 * u)
    bands = [o for o in bpy.data.objects if o.parent == bowm]
    for o in [bowm] + bands:
        if o is not bowm:
            for n in groups:
                o.vertex_groups.new(name=n)
        for v in o.data.vertices:
            z = abs(v.co.z); side = "up" if v.co.z >= 0 else "lo"
            w1 = sm(0.09 * s, 0.16 * s, z); w2 = sm(0.42 * s, 0.54 * s, z)
            ws = {"bow": 1 - w1, f"limb_{side}.1": w1 * (1 - w2), f"limb_{side}.2": w1 * w2}
            for n, w in ws.items():
                if w > 1e-4:
                    o.vertex_groups[n].add([v.index], w, "REPLACE")
    for o in [bowm] + bands:
        o.parent = fx if o is bowm else None
        m = o.modifiers.new("arm", "ARMATURE"); m.object = fx
    for b in bands:
        b.parent = fx
    for n, a in (("string_up", L), ("string_lo", -L)):
        o = tube(f"KARNA_{n}", [tuple(bowpt(a)), (0, 0, 0)], [0.0035 * s] * 2, strm, seg=6)
        o.vertex_groups.new(name=n).add(list(range(len(o.data.vertices))), 1.0, "REPLACE")
        o.parent = fx; m = o.modifiers.new("arm", "ARMATURE"); m.object = fx

    def rigid(o, bn):
        o.parent = fx; o.parent_type = "BONE"; o.parent_bone = bn
        bpy.context.view_layer.update(); o.matrix_world = Matrix.Identity(4)

    def arrow_mesh(name, length, with_head=True):
        parts = [tube(name, [(0, 0, 0), (0, length, 0)], [0.0075 * s] * 2, shaft, seg=6)]
        if with_head:
            parts.append(tube(name + "_head", [(0, length, 0), (0, length + 0.07 * s, 0)], [0.016 * s, 0.001], steel, seg=6))
        for k in range(3):                                                   # fletching
            a = 2 * math.pi * k / 3
            d = Vector((math.cos(a), 0, math.sin(a))) * 0.022 * s
            parts.append(mesh_obj(name + "_fl", [(0, 0.02 * s, 0), (0, 0.15 * s, 0), tuple(d + Vector((0, 0.05 * s, 0))),
                                                 tuple(d * 0.4 + Vector((0, 0.16 * s, 0)))], [(0, 1, 3, 2)], feather))
        return parts
    arrow = arrow_mesh("KARNA_arrow", 0.82 * s)
    for o in arrow:
        rigid(o, "arrow")
    q = [tube("KARNA_quiver", [(0, 0, 0), (0, 0.3 * s, 0), (0, 0.6 * s, 0)], [0.06 * s, 0.055 * s, 0.045 * s], leather, seg=12),
         tube("quiver_rim", [(0, -0.01 * s, 0), (0, 0.03 * s, 0)], [0.066 * s] * 2, gold, seg=12)]
    for k, (dx, dz) in enumerate(((0.02, 0.015), (-0.02, 0.01), (0.0, -0.025), (0.03, -0.01))):
        for o in arrow_mesh(f"quiver_arrow{k}", 0.55 * s, with_head=False):
            o.location = (dx * s, -0.2 * s + k * 0.012 * s, dz * s)
            q.append(o)
    for o in q:
        bpy.context.view_layer.update()
        mw = o.matrix_world.copy()
        o.parent = fx; o.parent_type = "BONE"; o.parent_bone = "quiver"
        bpy.context.view_layer.update(); o.matrix_world = mw
    for i in range(3):
        o = tube(f"KARNA_tassel.{i + 1}", [(0, 0, 0), (0, 0.07 * s, 0)], [0.016 * s * (1 - 0.2 * i), 0.013 * s * (1 - 0.2 * i)],
                 red if i < 2 else gold, seg=8)
        rigid(o, f"tassel.{i + 1}")
    return fx


# ==== the per-frame bake of the bow rig ======================================================================================
def mat_from(y, z_hint, pos):
    y = y.normalized(); x = y.cross(z_hint)
    if x.length < 1e-5:
        x = y.orthogonal()
    x.normalize(); z = x.cross(y)
    M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = pos
    return M


class BowBake:
    def __init__(self, P, fx, s):
        self.P, self.fx, self.s = P, fx, s
        self.L, self.br = 0.85 * s, 0.14 * s
        B = fx.data.bones
        self.R0 = {n: B[n].matrix_local.to_3x3().to_quaternion() for n in B.keys()}
        # bow in the left hand, measured once at the full-draw pose: string line through the drawing fingers
        pose(P, DRAW)
        G = P.grip_point("L"); S = self.string_pt()
        Rh = P.wm("DEF-hand.L").to_3x3().normalized()
        zb = (P.wm("hand_fk.L").to_3x3().normalized() @ P.L["L"]["t_loc"]).normalized()
        t = (G - S); t = (t - zb * t.dot(zb)).normalized()                  # toward the target, across the bow
        yb = -t; xb = yb.cross(zb).normalized()
        W = Matrix((xb, yb, zb)).transposed().to_4x4(); W.translation = G - t * self.br
        self.off = P.wm("DEF-hand.L").inverted() @ W
        self.draw_len_full = (S - W.translation).length
        # quiver on the back, slung from the right shoulder, measured against the chest at the rest pose
        P.begin(); bpy.context.view_layer.update()
        H = s
        top = Vector((-0.17 * H, 0.2 * H, 1.52 * H)); bot = Vector((0.08 * H, 0.22 * H, 0.98 * H))
        self.q_len = (bot - top).length
        Q = mat_from(bot - top, Vector((0, 1, 0)), top)
        self.q_off = P.wm("DEF-spine.003").inverted() @ Q

    def string_pt(self):
        P = self.P
        return (P.wp("f_index.02.R") + P.wp("f_middle.02.R")) / 2

    def set_world(self, n, M):
        """a parentless fx bone to a world matrix whose Y is the bone axis"""
        self.fx.pose.bones[n].matrix = M

    def frame(self, f, sec, st):
        P, s, fx = self.P, self.s, self.fx
        pb = fx.pose.bones
        W = P.wm("DEF-hand.L") @ self.off                                     # the bow frame in the world
        t_rel = (f - F_RELEASE) / FPS
        roll = 0.0
        if sec and f >= F_RELEASE:                                           # the bow rolls forward in the open hand
            roll = (16 * (1 - math.exp(-t_rel / 0.09)) - 9 * AL.ease(t_rel, 0.3, 1.0)
                    + 4 * math.exp(-t_rel / 0.25) * math.sin(2 * math.pi * 2.5 * t_rel))
        if roll:
            g = Vector((0, -self.br, 0))
            W = W @ Matrix.Translation(g) @ Matrix.Rotation(math.radians(roll), 4, "X") @ Matrix.Translation(-g)
        pb["bow"].matrix = W @ fx.data.bones["bow"].matrix_local
        bpy.context.view_layer.update()
        Wi = W.inverted()
        S = self.string_pt()
        if F_NOCK <= f < F_RELEASE:
            nl = Wi @ S
        else:
            nl = Vector((0, 0, 0))
            if sec and f >= F_RELEASE:                                       # string vibration, decaying
                e = math.exp(-t_rel / 0.2)
                nl = Vector((0.012 * s * math.sin(2 * math.pi * 6.5 * t_rel + 0.6) * e,
                             -0.05 * s * math.sin(2 * math.pi * 5.5 * t_rel) * e, 0))
        draw = max(nl.y, 0.0)
        bend = 15.0 * min(draw / max(self.draw_len_full, 1e-3), 1.2)          # limbs bend with the draw length
        if sec and f >= F_RELEASE:
            bend += -7.0 * math.sin(2 * math.pi * 4.0 * t_rel) * math.exp(-t_rel / 0.22)   # limb recoil
        for side, sg in (("up", -1), ("lo", 1)):
            for seg, part in ((1, 0.4), (2, 0.6)):
                n = f"limb_{side}.{seg}"
                Rr = self.R0[n]
                q = Rr.inverted() @ Quaternion((1, 0, 0), math.radians(sg * bend * part)) @ Rr
                pb[n].rotation_quaternion = q
        pb["nock"].matrix = W @ Matrix.Translation(nl) @ fx.data.bones["nock"].matrix_local
        # arrow: in the quiver, carried in the drawing hand, on the string, then in flight
        Qm = P.wm("DEF-spine.003") @ self.q_off
        qtop, qax = Qm.translation, Qm.to_3x3().col[1].normalized()
        Gw = W @ Vector((0, -self.br, 0))
        slot = qtop - qax * 0.2 * s
        if f < F_GRAB:
            A = mat_from(qax, Vector((0, 0, 1)), slot)
        elif f < F_NOCK:
            u = AL.ease(f, F_GRAB, F_NOCK - 1)
            hold = S
            d = (-qax).lerp((Gw - hold).normalized(), u).normalized()
            A = mat_from(d, Vector((0, 0, 1)), hold)
        elif f < F_RELEASE:
            nw = W @ nl
            A = mat_from(Gw - nw, Vector((0, 0, 1)), nw)
            st["last_arrow"] = A.copy()
        else:
            A0 = st["last_arrow"]; d = A0.to_3x3().col[1]
            A = A0.copy(); A.translation = A0.translation + d * 65.0 * (t_rel + 1 / FPS)
        pb["arrow"].matrix = A
        # quiver: rigid on the chest, or a damped spring on its free end (secondary)
        bot_rigid = qtop + qax * self.q_len
        if sec:
            x, v = st.setdefault("qx", bot_rigid.copy()), st.setdefault("qv", Vector())
            k, c = (2 * math.pi * 2.4) ** 2, 2 * 0.22 * 2 * math.pi * 2.4
            h = 1 / (FPS * 4)
            for _ in range(4):
                a = (bot_rigid - x) * k - v * c
                v += a * h; x += v * h
            st["qx"], st["qv"] = x, v
            d = (x - qtop).normalized()
        else:
            d = qax
        pb["quiver"].matrix = mat_from(d, Qm.to_3x3().col[2], qtop)
        bot = W @ (bow_pt(-0.2 * s, s) + Vector((0, 0.015 * s, 0)))        # tassel tied under the grip
        dn = -W.to_3x3().col[2].normalized()
        seg = 0.07 * s
        if sec:                                                              # verlet chain under the quiver
            ps = st.setdefault("tp", [bot + Vector((0, 0, -seg * i)) for i in range(4)])
            pp = st.setdefault("tq", [p.copy() for p in ps])
            g = Vector((0, 0, -9.81)) / (FPS * 4) ** 2
            for _ in range(4):
                ps[0] = bot.copy()
                for i in range(1, 4):
                    cur = ps[i].copy()
                    ps[i] = ps[i] + (ps[i] - pp[i]) * 0.96 + g
                    pp[i] = cur
                for _ in range(3):
                    ps[0] = bot.copy()
                    for i in range(3):
                        dv = ps[i + 1] - ps[i]; l = dv.length
                        corr = dv * ((l - seg) / max(l, 1e-6))
                        if i == 0:
                            ps[1] -= corr
                        else:
                            ps[i] += corr * 0.5; ps[i + 1] -= corr * 0.5
            chain = ps
        else:
            chain = [bot + dn * seg * i for i in range(4)]
        for i in range(3):
            pb[f"tassel.{i + 1}"].matrix = mat_from(chain[i + 1] - chain[i], Vector((0, 0, 1)), chain[i])
        bpy.context.view_layer.update()
        return {n: (tuple(pb[n].location), tuple(pb[n].rotation_quaternion)) for n in
                ("bow", "limb_up.1", "limb_up.2", "limb_lo.1", "limb_lo.2", "nock", "arrow", "quiver",
                 "tassel.1", "tassel.2", "tassel.3")}


def measure(P, f, m):
    """foot slide (planted ball speed), drawing-hand path, bow-hand path"""
    for sd in "LR":
        ball = P.wp(f"DEF-toe.{sd}")
        if sd in m["prev"]:
            m["slide"] = max(m["slide"], (ball.xy - m["prev"][sd].xy).length * FPS)
        m["prev"][sd] = ball.copy()
    m["hand"].append(tuple(P.wp("DEF-hand.R", tail=True)))
    m["bowhand"].append(tuple(P.wp("DEF-hand.L", tail=True)))


def arc_stats(path, f0, f1):
    """between frames f0..f1: frames whose path turns more than 45 deg (corners, i.e. broken arcs; a stepped pass has
    none because it does not move between keys), the mean turn per frame (deg) and the largest speed jump (m/s)"""
    pts = [Vector(p) for p in path[f0 - 1:f1]]
    turns, dv = [], 0.0
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        v1, v2 = b - a, c - b
        if v1.length > 2e-3 and v2.length > 2e-3:
            turns.append(math.degrees(v1.angle(v2)))
        dv = max(dv, abs(v2.length - v1.length) * FPS)
    return (sum(t > 45 for t in turns), round(sum(turns) / max(len(turns), 1), 1), round(dv, 3))


# ==== render ================================================================================================================
def scene_setup(P, size):
    sc = common.studio_scene(target_height=P.H, size=size, samples=12)
    sc.render.resolution_x, sc.render.resolution_y = 320, 426
    sc.render.threads_mode = "FIXED"; sc.render.threads = 1
    sc.render.fps = FPS
    sc.cycles.use_denoising = False          # OIDN costs ~2.5 s/frame on one core: sequences get ffmpeg hqdn3d instead
    sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 1; sc.cycles.glossy_bounces = 1
    sc.cycles.transmission_bounces = 0; sc.cycles.transparent_max_bounces = 2
    sc.render.use_persistent_data = True
    for o in bpy.data.objects:
        if o.name.startswith(("WGT-", "metarig")):
            o.hide_render = True; o.hide_viewport = True
        for m in getattr(o, "modifiers", []):
            if m.type == "SUBSURF":
                m.show_render = False; m.show_viewport = False
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
    g = bpy.context.object; g.name = "ground"
    g.data.materials.append(mat("ground", (0.36, 0.31, 0.26), rough=0.9))
    cam_d = bpy.data.cameras.new("cam"); cam_d.lens = 50
    cam = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
    tgt = Vector((0.27 * P.s, 0, 1.2 * P.s))
    cam.location = tgt + Vector((0.3, -1, 0.1)).normalized() * 3.85 * P.s
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    return sc, cam


def render(sc, path):
    sc.render.filepath = str(path)
    try:
        bpy.ops.render.render(write_still=True)
    except RuntimeError:
        sc.cycles.use_denoising = False
        bpy.ops.render.render(write_still=True)


def trail_objs(path, color, name, every=1):
    """a motion trail: a thin tube along the path and a dot on every frame (spacing shows the timing)"""
    m = mat(name, color, rough=0.5, emit=2.5)
    objs = [tube(name, path, [0.004] * len(path), m, seg=6)]
    for i, p in enumerate(path):
        if i % every == 0:
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.011, location=p, segments=8, ring_count=5)
            o = bpy.context.object; o.data.materials.append(m); objs.append(o)
    return objs


# ==== main ==================================================================================================================
def main():
    a = common.argv()
    rig_path = max(RIG_DIR.glob("karna_hero_v*.blend"), key=lambda p: int(p.stem.rsplit("_v", 1)[1]))
    out = pathlib.Path("/mnt/project-files/body-anim/process/KARNA_passes")
    if "--rig" in a:
        rig_path = pathlib.Path(a[a.index("--rig") + 1])
    if "--out" in a:
        out = pathlib.Path(a[a.index("--out") + 1])
    out.mkdir(parents=True, exist_ok=True)
    tmp = pathlib.Path("/tmp/a09_passes"); tmp.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    bpy.ops.wm.open_mainfile(filepath=str(rig_path))
    sc = bpy.context.scene
    sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, N
    rig = bpy.data.objects["KARNA_rig"]
    meshes = [o for o in bpy.data.objects if o.type == "MESH" and o.find_armature() == rig]
    saved = [m for o in meshes for m in o.modifiers if m.show_viewport]
    for m in saved:
        m.show_viewport = False                                            # bake with the rig alone evaluated
    if rig.animation_data:
        rig.animation_data.action = None
    P = Poser(rig, None)
    print(f"rig {rig.name} H {P.H:.3f} s {P.s:.3f}", flush=True)
    fx = build_bow_rig(P.s)
    bake = BowBake(P, fx, P.s)
    report = dict(asset=ASSET, source=str(rig_path), fps=FPS, frames=[1, N],
                  key_frames={n: f for f, n, _ in BLOCKING}, breakdowns={n: f for f, n, _ in SPLINE if n.startswith(("bd_", "settle"))},
                  polish_extra={n: f for f, n, _ in POLISH if n in ("moving_hold", "overshoot")},
                  polish_offsets_frames=OFFSETS, passes={})

    passes = [("pass_blocking", BLOCKING, "CONSTANT", None, False),
              ("pass_spline", SPLINE, "BEZIER", None, False),
              ("pass_polish", POLISH, "BEZIER", OFFSETS, False),
              ("pass_secondary", POLISH, "BEZIER", OFFSETS, True)]
    rig.animation_data_create(); fx.animation_data_create()
    acts, paths = {}, {}
    for name, keys, interp, offs, sec in passes:
        tp = time.time()
        recs = []
        rig.animation_data.action = None                                   # pose with no action evaluating over it
        bpy.context.view_layer.update()
        for f, kn, c in keys:
            pose(P, c); recs.append((f, kn, record(P)))
        act, s_rig, s_fx, strip = new_action(name, rig, fx)
        nk = body_keys(strip.channelbag(s_rig, ensure=True), recs, interp, offs)
        rig.animation_data.action = act; rig.animation_data.action_slot = s_rig
        fx.animation_data.action = None
        for pb in fx.pose.bones:
            pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
        m = dict(slide=0.0, prev={}, hand=[], bowhand=[])
        fxrec, st = {}, {}
        anchor = []
        for f in range(1, N + 1):
            sc.frame_set(f)
            measure(P, f, m)
            if 32 <= f <= 44:
                anchor.append(P.wp("DEF-hand.R", tail=True).copy())
            for b, v in bake.frame(f, sec, st).items():
                fxrec.setdefault(b, []).append(v)
        cb = strip.channelbag(s_fx, ensure=True)
        frames = list(range(1, N + 1))
        for b, vals in fxrec.items():
            qs = [v[1] for v in vals]
            for i in range(1, len(qs)):
                if sum(x * y for x, y in zip(qs[i], qs[i - 1])) < 0:
                    qs[i] = tuple(-x for x in qs[i])
            fi = "CONSTANT" if interp == "CONSTANT" else "LINEAR"
            for i in range(3):
                write_fc(cb, f'pose.bones["{b}"].location', i, b, frames, [v[0][i] for v in vals], fi)
            for i in range(4):
                write_fc(cb, f'pose.bones["{b}"].rotation_quaternion', i, b, frames, [q[i] for q in qs], fi)
        fx.animation_data.action = act; fx.animation_data.action_slot = s_fx
        acts[name] = (act, s_rig, s_fx)
        paths[name] = m
        drift = max((p - anchor[0]).length for p in anchor) if anchor else 0
        report["passes"][name] = dict(interpolation=interp, body_keys=len(keys), body_key_points=nk,
                                      chain_offsets=bool(offs), secondary=sec, fx_keys_per_bone=N,
                                      foot_slide_max_mps=round(m["slide"], 4),
                                      draw_hand_arc_nock_to_anchor=dict(zip(("corners_over_45deg", "mean_turn_deg", "max_speed_jump_mps"), arc_stats(m["hand"], F_NOCK, 32))),
                                      draw_hand_arc_release_to_end=dict(zip(("corners_over_45deg", "mean_turn_deg", "max_speed_jump_mps"), arc_stats(m["hand"], F_RELEASE + 1, N))),
                                      bow_hand_arc_stand_to_draw=dict(zip(("corners_over_45deg", "mean_turn_deg", "max_speed_jump_mps"), arc_stats(m["bowhand"], 1, 32))),
                                      anchor_hand_drift_m_during_hold=round(drift, 4),
                                      bake_seconds=round(time.time() - tp, 1))
        print(name, report["passes"][name], flush=True)
    report["draw_length_m"] = round(bake.draw_len_full, 3)
    for m in saved:
        m.show_viewport = True

    # NLA: keep every pass on its own muted track so the .blend shows all four; the active action is the secondary pass
    for name, (act, s_rig, s_fx) in acts.items():
        for ob, sl in ((rig, s_rig), (fx, s_fx)):
            tr = ob.animation_data.nla_tracks.new(); tr.name = name; tr.mute = True
            stp = tr.strips.new(name, 1, act); stp.action_slot = sl
    act, s_rig, s_fx = acts["pass_secondary"]
    rig.animation_data.action = act; rig.animation_data.action_slot = s_rig
    fx.animation_data.action = act; fx.animation_data.action_slot = s_fx
    report["build_seconds"] = round(time.time() - t0, 1)

    test = "--test" in a
    if "--no-render" not in a:
        rsc, cam = scene_setup(P, 320)
        label = bpy.data.objects.new("lbl", None)
        tr = time.time()
        if test:
            cells = []
            for f in (10, 18, 40, 50):
                c0 = time.process_time()
                rsc.frame_set(f); p = tmp / f"test_{f:02d}.png"; render(rsc, p); cells.append(str(p))
                print("test frame", f, "cpu", round(time.process_time() - c0, 1), flush=True)
            common.contact_sheet(cells, out / "KARNA_passes_test_sheet.jpg", cols=4)
            print("test render s", round(time.time() - tr, 1))
            common.save(out / "KARNA_passes_test.blend") if False else None
            return
        # four passes, on twos
        for name, (act, s_rig, s_fx) in acts.items():
            rig.animation_data.action = act; rig.animation_data.action_slot = s_rig
            fx.animation_data.action = act; fx.animation_data.action_slot = s_fx
            d = tmp / name; d.mkdir(exist_ok=True)
            last = None
            for i, f in enumerate(range(1, N + 1, 2)):
                sig = None
                if name == "pass_blocking" and not (F_RELEASE <= f <= F_RELEASE + 4):
                    sig = max(k for k, _, _ in BLOCKING if k <= f)              # stepped: the pose only changes on keys
                if sig is not None and last is not None and sig == last[0]:
                    subprocess.run(["/usr/bin/cp", str(last[1]), str(d / f"{i:04d}.png")]); continue
                rsc.frame_set(f); render(rsc, d / f"{i:04d}.png")
                last = (sig, d / f"{i:04d}.png")
            print(name, "rendered", round(time.time() - tr, 1), flush=True)
        labels = ["1 BLOCKING  stepped keys", "2 SPLINE  bezier + breakdowns", "3 POLISH  overlap, holds, weight",
                  "4 SECONDARY  string, limbs, quiver"]
        ins, flt = [], []
        for k, (name, lab) in enumerate(zip(acts, labels)):
            ins += ["-framerate", "12", "-i", str(tmp / name / "%04d.png")]
            flt.append(f"[{k}:v]hqdn3d=3:2.5:5:4,drawtext=fontfile={FONT}:text='{lab}':x=8:y=8:fontsize=13:fontcolor=white:box=1:boxcolor=black@0.55:boxborderw=4,"
                       f"drawtext=fontfile={FONT}:text='f %{{eif\\:n*2+1\\:d}}':x=w-tw-8:y=h-th-8:fontsize=12:fontcolor=white:box=1:boxcolor=black@0.5:boxborderw=3[c{k}]")
        flt.append("[c0][c1][c2][c3]xstack=inputs=4:layout=0_0|w0_0|0_h0|w0_h0,"
                   f"drawtext=fontfile={FONT}:text='{ASSET}  bow draw + release':x=(w-tw)/2:y=h-th-30:fontsize=14:fontcolor=yellow:box=1:boxcolor=black@0.6:boxborderw=4[v]")
        mp4 = out / f"{ASSET}_grid.mp4"
        subprocess.run(["/usr/bin/ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", ";".join(flt), "-map", "[v]",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", str(mp4)], check=True)
        report["grid_mp4"] = str(mp4)
        # key still: full draw, secondary pass, denoised
        rsc.render.resolution_x, rsc.render.resolution_y = 480, 640
        rsc.cycles.use_denoising = True; rsc.frame_set(40); render(rsc, out / f"{ASSET}_key.png"); rsc.cycles.use_denoising = False
        # arcs: spline vs polish, the drawing hand (gold) and the bow hand (blue), one dot per frame
        rsc.render.resolution_x, rsc.render.resolution_y = 400, 533
        arcs = []
        for name in ("pass_spline", "pass_polish"):
            act, s_rig, s_fx = acts[name]
            rig.animation_data.action = act; rig.animation_data.action_slot = s_rig
            fx.animation_data.action = act; fx.animation_data.action_slot = s_fx
            objs = trail_objs(paths[name]["hand"][:62], (1.0, 0.62, 0.05), "trail_hand") + \
                trail_objs(paths[name]["bowhand"][:62], (0.1, 0.5, 1.0), "trail_bow")
            rsc.cycles.use_denoising = True
            rsc.frame_set(40); p = tmp / f"arc_{name}.png"; render(rsc, p); arcs.append(p)
            rsc.cycles.use_denoising = False
            for o in objs:
                bpy.data.objects.remove(o)
        from PIL import Image, ImageDraw, ImageFont
        ims = [Image.open(p).convert("RGB") for p in arcs]
        W2 = Image.new("RGB", (ims[0].width * 2, ims[0].height + 34), (20, 20, 24))
        dr = ImageDraw.Draw(W2); fnt = ImageFont.truetype(FONT, 15); fs = ImageFont.truetype(FONT, 11)
        for i, (im, lab) in enumerate(zip(ims, ("SPLINE pass", "POLISH pass"))):
            W2.paste(im, (i * im.width, 34))
            st = report["passes"]["pass_spline" if i == 0 else "pass_polish"]
            dr.text((i * im.width + 8, 4), lab, fill=(255, 255, 255), font=fnt)
            dr.text((i * im.width + 8, 20), f"draw hand nock-anchor: {st['draw_hand_arc_nock_to_anchor']['corners_over_45deg']} corners >45 deg, mean turn {st['draw_hand_arc_nock_to_anchor']['mean_turn_deg']} deg",
                    fill=(255, 190, 80), font=fs)
        dr.text((8, W2.height - 18), "gold: drawing hand f1-62, blue: bow hand; one dot per frame (spacing = timing)",
                fill=(220, 220, 220), font=fs)
        W2.save(out / f"{ASSET}_arcs.png")
        report["arcs_png"] = str(out / f"{ASSET}_arcs.png")
        report["render_seconds"] = round(time.time() - tr, 1)
        rsc.render.resolution_x, rsc.render.resolution_y = 320, 426
        act, s_rig, s_fx = acts["pass_secondary"]
        rig.animation_data.action = act; rig.animation_data.action_slot = s_rig
        fx.animation_data.action = act; fx.animation_data.action_slot = s_fx
    sc.frame_set(40)
    blend = out / f"{ASSET}.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend), compress=True)
    report["blend"] = str(blend)
    report["total_seconds"] = round(time.time() - t0, 1)
    (out / f"{ASSET}.json").write_text(json.dumps(report, indent=1))
    print("done", report["total_seconds"], flush=True)


if __name__ == "__main__":
    main()
