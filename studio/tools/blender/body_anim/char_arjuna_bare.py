"""Body-animation demo reel for ARJUNA_BARE (assignment A05, group characters). Free, cloud Blender 5.3 as a module.

  python3 -I char_arjuna_bare.py [--src BLEND] [--out DIR] [--no-render] [--step 4] [--samples 4]

One reel on the Rigify hero rig ARJUNA_rig, built with the studio process and the existing clip functions of
production/anim_library.py (nothing new is posed by hand except the transitions and the polish layers):

  idle_breathe (1.5 s) -> first step -> walk (2 cycles, IK feet planted in world space) -> step into the fight stance
  -> unarmed_punch_combo (jab, cross, hook) -> wrestle_grapple (level change, shoot, lock, hip lift) -> settle into
  idle_battle_ready (moving hold)

Passes
  1 rig layers   Rigify: IK legs (no stretch), FK arms (IK_FK = 1) with the poser's two-bone reach, torso/hips/chest.
  2 blocking     key poses every 6 frames of the pass-1 bake, stepped (Action  demo_reel_1_blocking)
    spline       the same keys, Bezier auto-clamped (Action  demo_reel_2_spline)
  3 polish       full per-frame bake (Action  demo_reel_3_polish, the one assigned and rendered) on top of pass 1:
                 overlap/drag offsets of 1-3 frames down the chains chest > neck > head and shoulder > upper arm >
                 forearm > hand > fingers; anticipation squash in the spine before each heavy move and a stretch
                 after it; pelvis drop with a damped settle on every heel strike and impact; legs re-solved so
                 they never over-stretch. Transitions step each foot that changes place on a lifted arc, one foot
                 at a time, so no planted foot slides.
  4 secondary    ARJUNA_hair (bone-parented hair curves) gets a damped spring (2.2 Hz, zeta 0.3) driven by the head's
                 acceleration, baked to keys as a small rotation about the crown.
  5 checks       foot slide (anim_library._measure: planted ball speed), floor penetration, leg over-stretch,
                 hand-in-body, measured per segment before and after polish.
  6 demo         camera tracking the pelvis (zero-lag smoothed), key/fill/rim area lights, neutral ground, Cycles
                 CPU threads=1, 480x640 on fours (--step 2 for twos when the box is free), 4 spp + OIDN, frames held
                 to a 24 fps H.264 mp4 with the asset id and segment names burned in (ffmpeg drawtext).

Outputs in /mnt/project-files/body-anim/characters/ARJUNA_BARE/ (never into the repo):
  ARJUNA_BARE_demo.blend, ARJUNA_BARE_demo.mp4, ARJUNA_BARE_key.png, ARJUNA_BARE_report.json
"""
import json, math, os, pathlib, shutil, subprocess, sys, time

PROD = "/home/claude/mahabharat/studio/tools/blender/production"
sys.path.insert(0, PROD)
sys.path.insert(0, "/home/claude/mahabharat/studio/tools/blender")

import bpy
from mathutils import Vector, Matrix, Quaternion

import common
import anim_library as AL

ASSET = "ARJUNA_BARE"
SRC = "/home/claude/mahabharat/studio/cast/arjuna_bare/model/rig/arjuna_bare_hero_v1.blend"
OUT = "/mnt/project-files/body-anim/characters/ARJUNA_BARE"
FPS = 24


def arg(name, default):
    a = sys.argv
    return a[a.index(name) + 1] if name in a else default


def smooth(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


# ==== pose records =========================================================================================================
class Rec:
    """one frame of control values: {bone: (loc, quat)} plus the world matrices of the IK feet"""
    __slots__ = ("bones", "feet", "extra")

    def __init__(self, bones, feet, extra=None):
        self.bones, self.feet, self.extra = bones, feet, extra or {}


def capture(P):
    bpy.context.view_layer.update()
    r = {}
    for b in P.touched | {"root"}:
        pb = P.pb[b]
        if pb.rotation_mode != "QUATERNION":
            q = pb.matrix_basis.to_quaternion(); pb.rotation_mode = "QUATERNION"; pb.rotation_quaternion = q
        r[b] = (Vector(pb.location), Quaternion(pb.rotation_quaternion))
    feet = {sd: P.wm(f"foot_ik.{sd}").copy() for sd in "LR"}
    return Rec(r, feet)


def apply(P, bones):
    P.begin()
    for b, (l, q) in bones.items():
        pb = P.pb[b]
        pb.rotation_mode = "QUATERNION"; pb.location = l; pb.rotation_quaternion = q
        P.touched.add(b)
    bpy.context.view_layer.update()


def qslerp(a, b, w):
    if a.dot(b) < 0:
        b = -b
    if w < 0 or w > 1:                                     # overshoot: extrapolate along the arc
        d = a.rotation_difference(b)
        ax, ang = d.to_axis_angle()
        return Quaternion(ax, ang * w) @ a
    return a.slerp(b, w)


def blend(A, B, w):
    out = {}
    I = (Vector((0, 0, 0)), Quaternion((1, 0, 0, 0)))
    for b in set(A) | set(B):
        la, qa = A.get(b, I); lb, qb = B.get(b, I)
        out[b] = (la.lerp(lb, w), qslerp(qa, qb, w))
    return out


def evaluate(P, fn, t, root_off=None):
    """pass 1: the library clip as authored, then the whole rig shifted on `root` (feet and torso are its children)"""
    P.begin()
    fn(P, t)
    if root_off is not None and root_off.length > 1e-6:
        P.move("root", root_off)
    return capture(P)


def transition(P, A, B, u, body_w=None):
    """blend two frozen poses; each foot that changes place steps on a lifted arc in its own window (one at a time)"""
    w = smooth(u) if body_w is None else body_w
    apply(P, blend(A.bones, B.bones, w))
    change = {}
    for sd in "LR":
        MA, MB = A.feet[sd], B.feet[sd]
        d = (MB.translation - MA.translation).length
        ang = math.degrees(MA.to_quaternion().rotation_difference(MB.to_quaternion()).angle)
        change[sd] = (d, ang)
    first = min("LR", key=lambda sd: change[sd][0] + change[sd][1] * 0.003)
    windows = {first: (0.0, 0.5), ("R" if first == "L" else "L"): (0.38, 0.85)}
    for sd in "LR":
        a, b = windows[sd]
        v = smooth((u - a) / (b - a))
        MA, MB = A.feet[sd], B.feet[sd]
        d, ang = change[sd]
        lift = 0.0
        if d > 0.012 or ang > 6:
            lift = min(0.09, max(0.03, 0.22 * d)) * P.s
        p = MA.translation.lerp(MB.translation, v)
        p.z += lift * math.sin(math.pi * v)
        q = qslerp(MA.to_quaternion(), MB.to_quaternion(), v)
        M = q.to_matrix().to_4x4(); M.translation = p
        P._set(P.pb[f"foot_ik.{sd}"], M); P.touched.add(f"foot_ik.{sd}")
    P.legfix()
    return capture(P)


# ==== the reel =============================================================================================================
def build_pass1(P):
    s = P.s
    segs, recs = [], []

    def add(name, kind, frames):
        segs.append(dict(name=name, kind=kind, start=len(recs), frames=len(frames)))
        recs.extend(frames)

    # idle
    idle_n = 24
    add("idle_breathe", "clip", [evaluate(P, AL.idle_breathe, f / FPS) for f in range(idle_n)])
    idle_end = evaluate(P, AL.idle_breathe, idle_n / FPS)
    # walk, shifted so that his right foot (planted at walk t=0) sits exactly where it stands in the idle
    w0 = evaluate(P, AL.walk, 0.0)
    off_w = idle_end.feet["R"].translation - w0.feet["R"].translation; off_w.z = 0
    w0 = evaluate(P, AL.walk, 0.0, off_w)
    tn = 10
    add("first_step", "transition", [transition(P, idle_end, w0, (i + 1) / (tn + 1)) for i in range(tn)])
    walk_n = int(round(2 * AL.WALK_T * FPS))                  # two full cycles
    add("walk", "clip", [evaluate(P, AL.walk, f / FPS, off_w) for f in range(walk_n)])
    walk_end = evaluate(P, AL.walk, walk_n / FPS, off_w)
    # fight stance: the left foot keeps its last walk footfall, the right foot steps up
    p0 = evaluate(P, AL.unarmed_punch_combo, 0.0)
    off_f = walk_end.feet["L"].translation - p0.feet["L"].translation; off_f.z = 0
    p0 = evaluate(P, AL.unarmed_punch_combo, 0.0, off_f)
    tn = 9
    add("step_to_stance", "transition", [transition(P, walk_end, p0, (i + 1) / (tn + 1)) for i in range(tn)])
    pn = AL.frames_of(1.6, False)
    add("unarmed_punch_combo", "clip", [evaluate(P, AL.unarmed_punch_combo, f / FPS, off_f) for f in range(pn)])
    p_end = evaluate(P, AL.unarmed_punch_combo, pn / FPS, off_f)
    g0 = evaluate(P, AL.wrestle_grapple, 0.0, off_f)
    tn = 6
    add("reset_guard", "transition", [transition(P, p_end, g0, (i + 1) / (tn + 1)) for i in range(tn)])
    gn = AL.frames_of(1.6, False)
    add("wrestle_grapple", "clip", [evaluate(P, AL.wrestle_grapple, f / FPS, off_f) for f in range(gn)])
    g_end = evaluate(P, AL.wrestle_grapple, gn / FPS, off_f)
    # settle into battle-ready: the body overshoots a little and settles (damped), the feet step back into stance
    hold_n = 10; tn = 14
    br0 = evaluate(P, AL.idle_battle_ready, 0.0, off_f)
    fr = []
    for i in range(tn):
        u = (i + 1) / (tn + 1)
        bw = 1 - math.exp(-5.0 * u) * math.cos(1.6 * math.pi * u) if u < 1 else 1.0   # ~6 % overshoot, then settle
        fr.append(transition(P, g_end, br0, u, body_w=bw * smooth(u * 3) + (1 - smooth(u * 3)) * smooth(u)))
    add("settle", "transition", fr)
    add("idle_battle_ready", "clip", [evaluate(P, AL.idle_battle_ready, f / FPS, off_f) for f in range(hold_n)])
    return segs, recs, dict(walk_root_offset=list(off_w), fight_root_offset=list(off_f))


def impacts(segs, s):
    """(frame, pelvis drop m, spine squash deg) for heel strikes, punches and the grapple's level change"""
    st = {g["name"]: g["start"] for g in segs}
    out = []
    T = int(round(AL.WALK_T * FPS))
    out.append((st["walk"], 0.010 * s, 2.5))                           # the first footfall after the start step
    for k in range(1, 4):
        out.append((st["walk"] + k * T // 2, 0.007 * s, 0.0))
    out.append((st["unarmed_punch_combo"], 0.010 * s, 0.0))            # right foot lands in the stance
    for tt, sq in ((0.24, 2.0), (0.56, 4.0), (1.0, 5.0)):            # jab, cross, hook
        out.append((st["unarmed_punch_combo"] + round(tt * FPS), 0.014 * s, sq))
    out.append((st["wrestle_grapple"] + round(0.6 * FPS), 0.02 * s, 6.0))   # level change lands
    out.append((st["wrestle_grapple"] + round(1.5 * FPS), 0.012 * s, 3.0))  # lift tops out, weight comes down
    out.append((st["settle"] + 6, 0.012 * s, 0.0))
    return out


DRAG = {"chest": (1, 0.3), "neck": (1, 0.5), "head": (2, 0.5), "shoulder.L": (1, 0.5), "shoulder.R": (1, 0.5)}
ARM_DRAG = {"upper_arm_fk": (1, 0.35), "forearm_fk": (2, 0.45), "hand_fk": (3, 0.5)}
FINGER_DRAG = (2, 0.5)


def polish(P, segs, recs):
    """pass 3 on top of the pass-1 bake: overlap drag, anticipation squash / stretch, pelvis drop + settle, leg re-solve"""
    s = P.s
    imp = impacts(segs, s)
    grapple = set()
    for g in segs:
        if g["name"] in ("reset_guard", "wrestle_grapple"):
            grapple.update(range(g["start"], g["start"] + g["frames"]))
    out, heads, pelvis, hair = [], [], [], []
    for f, r in enumerate(recs):
        bones = dict(r.bones)
        for b, (l, q) in r.bones.items():
            d, w = 0, 0.0
            if b in DRAG:
                d, w = DRAG[b]
            elif b.split(".")[0] in ARM_DRAG and f not in grapple:
                d, w = ARM_DRAG[b.split(".")[0]]
            elif b.startswith(("f_", "thumb")):
                d, w = FINGER_DRAG
            if d:
                qp = recs[max(f - d, 0)].bones.get(b, (l, q))[1]
                bones[b] = (l, qslerp(q, qp, w))
        apply(P, bones)
        drop, squash = 0.0, 0.0
        for fi, a, sq in imp:
            x = f - fi
            if x > 0:                                                # pelvis drop: fast in, damped settle out
                tau = 2.5
                drop += a * (x / tau) * math.exp(1 - x / tau)
            if sq:
                squash += sq * math.exp(-((x + 4.0) / 2.6) ** 2)    # curl in before the hit (anticipation)
                squash -= 0.5 * sq * math.exp(-((x - 2.0) / 2.0) ** 2)  # extend after it (stretch)
        if drop:
            P.move("torso", (0, 0, -drop))
        if abs(squash) > 1e-3:
            P.turn("chest", "X", squash, keep=True)
            P.turn("neck", "X", -0.6 * squash, keep=True)          # the head keeps its line
        P.legfix()
        c = capture(P)
        out.append(c)
        heads.append(P.wm("DEF-spine.006").copy())
        pelvis.append(P.wp("DEF-spine").copy())
    return out, heads, pelvis


def hair_spring(heads, pivot_rest):
    """damped spring on the hair: hair lags the head's acceleration; returns a world rotation per frame"""
    dt = 1.0 / FPS
    om = 2 * math.pi * 2.2; ze = 0.3
    d = Vector(); v = Vector()
    out = []
    prev = [heads[0] @ pivot_rest] * 2
    for i, H in enumerate(heads):
        p = H @ pivot_rest
        acc = (p - 2 * prev[1] + prev[0]) / (dt * dt) if i >= 2 else Vector()
        prev = [prev[1], p]
        for _ in range(4):                                          # sub-steps
            a = -om * om * d - 2 * ze * om * v - acc
            v += a * (dt / 4); d += v * (dt / 4)
        up = (H.to_3x3() @ Vector((0, 1, 0))).normalized()            # head bone Y points up the head
        L = 0.22                                                      # pivot to the mass of the hair, m
        tip = -up * L + (d - up * up.dot(d))                                # hanging tip displaced by d (across the head axis)
        rot = (-up).rotation_difference(tip.normalized())
        ax, ang = rot.to_axis_angle()
        ang = max(-math.radians(4), min(math.radians(4), ang))
        out.append((p, Quaternion(ax, ang)))
    return out


def measure(P, segs, recs):
    res = {}
    prev = {}
    for g in segs:
        c = dict(slide=0.0, slide_frames=0, ground=0.0, hand_in_body=0, overstretch=0)
        for f in range(g["start"], g["start"] + g["frames"]):
            apply(P, recs[f].bones)
            AL._measure(P, c, prev, f)
        res[g["name"]] = dict(foot_slide_max_mps=round(c["slide"], 3), slide_frames_over_0p25=c["slide_frames"],
                              toe_below_floor_m=round(c["ground"], 4), overstretch_frames=c["overstretch"],
                              hand_in_body_frames=c["hand_in_body"])
    return res


# ==== actions ==============================================================================================================
def keyed_action(P, name, recs, frames, interp):
    act = bpy.data.actions.new(name); act.use_fake_user = True
    slot = act.slots.new(id_type="OBJECT", name=P.rig.name)
    cb = act.layers.new("Layer").strips.new(type="KEYFRAME").channelbag(slot, ensure=True)
    bones = sorted(set().union(*[r.bones.keys() for r in recs]))
    I = (Vector((0, 0, 0)), Quaternion((1, 0, 0, 0)))
    for b in bones:
        base = f'pose.bones["{b}"]'
        locs = [recs[f].bones.get(b, I)[0] for f in frames]
        qs = [recs[f].bones.get(b, I)[1] for f in frames]
        for i in range(1, len(qs)):
            if qs[i].dot(qs[i - 1]) < 0:
                qs[i] = -qs[i]
        chans = [(".rotation_quaternion", i, [q[i] for q in qs]) for i in range(4)]
        if any(l.length > 1e-6 for l in locs):
            chans += [(".location", i, [l[i] for l in locs]) for i in range(3)]
        for path, i, vals in chans:
            fc = cb.fcurves.new(base + path, index=i, group_name=b)
            fc.keyframe_points.add(len(frames))
            co = []
            for f, v in zip(frames, vals):
                co += [f + 1, v]
            fc.keyframe_points.foreach_set("co", co)
            for kp in fc.keyframe_points:
                kp.interpolation = interp
                kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
            fc.update()
    act.frame_range = (1, len(recs)); act.use_frame_range = True
    return act, slot


def baked_action(P, name, recs, lo, hi):
    rec = {}
    for f in range(lo, hi):
        for b, (l, q) in recs[f].bones.items():
            rec.setdefault(b, {})[f - lo] = (tuple(l), tuple(q))
    act, slot, _, nk = AL.build_action(P, name, hi - lo, rec, {}, False, None)
    return act, slot, nk


# ==== demo scene ===========================================================================================================
def demo_scene(P, pelvis, n, samples):
    sc = common.studio_scene(target_height=P.H, size=480, samples=samples)
    sc.render.resolution_x, sc.render.resolution_y = 480, 640
    sc.render.threads_mode = "FIXED"; sc.render.threads = 1
    sc.render.use_persistent_data = True
    sc.cycles.use_denoising = True
    c = sc.cycles                                                         # light paths trimmed for a shared 4-core box
    c.max_bounces = 3; c.diffuse_bounces = 2; c.glossy_bounces = 1; c.transmission_bounces = 2
    c.caustics_reflective = c.caustics_refractive = False
    sc.render.use_simplify = True; c.texture_limit_render = "1024"
    sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = n
    for o in bpy.data.objects:
        for m in getattr(o, "modifiers", []):
            if m.type == "SUBSURF":
                m.show_render = False
        if o.type == "ARMATURE" or o.name.startswith("WGT"):
            o.hide_render = True
    ys = [p.y for p in pelvis]; ymid = (max(ys) + min(ys)) / 2
    for nm in ("key", "fill", "rim"):
        o = bpy.data.objects[nm]
        o.location.y += ymid
        o.rotation_euler = (Vector((0, ymid, P.H * 0.55)) - o.location).to_track_quat("-Z", "Y").to_euler()
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, ymid, 0))
    g = bpy.context.object; g.name = "DEMO_ground"
    gm = bpy.data.materials.new("demo_ground"); gm.use_nodes = True
    b = gm.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.36, 0.33, 0.3, 1); b.inputs["Roughness"].default_value = 0.85
    g.data.materials.append(gm)
    cd = bpy.data.cameras.new("demo_cam"); cd.lens = 50
    cam = bpy.data.objects.new("demo_cam", cd); sc.collection.objects.link(cam); sc.camera = cam
    # zero-lag smoothed pelvis track (forward + backward exponential filter)
    k = 0.12
    xs = [Vector((p.x, p.y, 0)) for p in pelvis]
    f1 = [xs[0]]
    for p in xs[1:]:
        f1.append(f1[-1].lerp(p, k))
    f2 = [f1[-1]] * len(f1)
    for i in range(len(f1) - 2, -1, -1):
        f2[i] = f2[i + 1].lerp(f1[i], k)
    dirv = Vector((1.6, -3.0, 0.42)).normalized()
    for i, c in enumerate(f2):
        tgt = Vector((c.x, c.y, P.H * 0.5))
        cam.location = tgt + dirv * 3.8 * P.s
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("location", frame=i + 1); cam.keyframe_insert("rotation_euler", frame=i + 1)
    return sc


def main():
    t0 = time.time()
    src = arg("--src", SRC); out = pathlib.Path(arg("--out", OUT)); out.mkdir(parents=True, exist_ok=True)
    step = int(arg("--step", 4)); samples = int(arg("--samples", 4))
    common.load(src)
    sc = bpy.context.scene; sc.render.fps = FPS; sc.render.fps_base = 1
    rig = next(o for o in bpy.data.objects if o.type == "ARMATURE" and o.name.endswith("_rig"))
    meshes = [o for o in bpy.data.objects if o.type == "MESH" and (o.parent == rig or o.find_armature() == rig)]
    saved = [m for o in meshes for m in o.modifiers if m.show_viewport]
    for m in saved:
        m.show_viewport = False
    if rig.animation_data:
        rig.animation_data.action = None
    P = AL.Poser(rig, None)                                              # body only: no face shape keys are driven
    print(f"rig {rig.name} H {P.H:.3f} s {P.s:.3f}", flush=True)

    segs, rec1, offs = build_pass1(P)
    n = len(rec1)
    print(f"pass 1 (clips + transitions): {n} frames  {time.time() - t0:.1f} s", flush=True)
    rec3, heads, pelvis = polish(P, segs, rec1)
    print(f"pass 3 (polish): {time.time() - t0:.1f} s", flush=True)
    chk1 = measure(P, segs, rec1)
    chk3 = measure(P, segs, rec3)
    for g in segs:
        print(f"  {g['name']:22s} f{g['start'] + 1:4d}-{g['start'] + g['frames']:4d}  slide pass1 {chk1[g['name']]['foot_slide_max_mps']:.3f}"
              f"  polish {chk3[g['name']]['foot_slide_max_mps']:.3f} m/s  overstretch {chk3[g['name']]['overstretch_frames']}"
              f"  toe {chk3[g['name']]['toe_below_floor_m']:+.4f}", flush=True)
    travel = (pelvis[-1] - pelvis[0]).xy.length

    # actions: blocking (stepped) -> spline (Bezier) -> polish (per-frame bake), plus per-clip slices of the polish
    P.begin()
    keyf = sorted(set(list(range(0, n, 6)) + [g["start"] for g in segs] + [n - 1]))
    a_blk, _ = keyed_action(P, "demo_reel_1_blocking", rec1, keyf, "CONSTANT")
    a_spl, _ = keyed_action(P, "demo_reel_2_spline", rec1, keyf, "BEZIER")
    a_pol, slot, nk = baked_action(P, "demo_reel_3_polish", rec3, 0, n)
    slices = {"idle_breathe": "locomotion_idle_breathe", "walk": "locomotion_walk",
              "unarmed_punch_combo": "fight_unarmed_punch_combo", "wrestle_grapple": "fight_wrestle_grapple",
              "idle_battle_ready": "locomotion_idle_battle_ready"}
    for g in segs:
        if g["name"] in slices:
            baked_action(P, slices[g["name"]], rec3, g["start"], g["start"] + g["frames"])
    for m in saved:
        m.show_viewport = True
    rig.animation_data_create()
    rig.animation_data.action = a_pol; rig.animation_data.action_slot = slot

    # secondary: hair spring baked to keys on the hair object
    hair = bpy.data.objects.get(f"{rig.name[:-4]}_hair")
    hair_peak = 0.0
    if hair is not None:
        B = rig.data.bones["DEF-spine.006"]
        crown_w = Vector((0, -0.01, 1.70 * P.s))                       # rest crown, world
        pivot_rest = (rig.matrix_world @ B.matrix_local).inverted() @ crown_w
        spring = hair_spring(heads, pivot_rest)
        M0 = hair.matrix_basis.copy()
        hair.rotation_mode = "QUATERNION"
        for f in range(n):
            sc.frame_set(f + 1)
            Mw = hair.matrix_world.copy()
            p, q = spring[f]
            hair_peak = max(hair_peak, math.degrees(q.angle if q.angle <= math.pi else 2 * math.pi - q.angle))
            R = Matrix.Translation(p) @ q.to_matrix().to_4x4() @ Matrix.Translation(-p)
            hair.matrix_basis = M0 @ Mw.inverted() @ R @ Mw
            hair.keyframe_insert("location", frame=f + 1); hair.keyframe_insert("rotation_quaternion", frame=f + 1)
        print(f"hair spring peak {hair_peak:.2f} deg", flush=True)

    sc = demo_scene(P, pelvis, n, samples)
    blend_p = out / f"{ASSET}_demo.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_p), copy=True)
    print(f"saved {blend_p}  {time.time() - t0:.1f} s", flush=True)

    st = {g["name"]: g["start"] for g in segs}
    key_frame = st["unarmed_punch_combo"] + round(0.56 * FPS) + 1           # the cross lands
    report = dict(asset=ASSET, source=src, rig=rig.name, rig_type="Rigify (IK legs no stretch, FK arms + analytic reach)",
                  hero_height_m=round(P.H, 3), frames=n, fps=FPS, seconds=round(n / FPS, 2),
                  segments=[dict(name=g["name"], kind=g["kind"], frames=[g["start"] + 1, g["start"] + g["frames"]]) for g in segs],
                  root_offsets=offs, pelvis_travel_m=round(travel, 3), polish_keys=nk,
                  checks_pass1=chk1, checks_polish=chk3, hair_spring_peak_deg=round(hair_peak, 2),
                  actions=[a.name for a in bpy.data.actions if a.use_fake_user], key_frame=key_frame)
    if "--no-render" not in sys.argv:
        tmp = pathlib.Path("/tmp/a05/frames"); shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir(parents=True)
        tr = time.time()
        frames = list(range(1, n + 1, step))
        for i, f in enumerate(frames):
            sc.frame_set(f)
            sc.render.filepath = str(tmp / f"{i:04d}.png")
            bpy.ops.render.render(write_still=True)
            if i % 10 == 0:
                print(f"  render {i + 1}/{len(frames)}  {time.time() - tr:.0f} s", flush=True)
        rt = time.time() - tr
        sc.frame_set(key_frame); sc.cycles.samples = 12                   # the still gets more samples
        sc.render.filepath = str(out / f"{ASSET}_key.png"); bpy.ops.render.render(write_still=True)
        rt = time.time() - tr
        font = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        dt = [f"drawtext=fontfile={font}:text='{ASSET}':x=14:y=12:fontsize=24:fontcolor=white:box=1:boxcolor=black@0.45:boxborderw=6"]
        for g in segs:
            a, b = g["start"] / FPS, (g["start"] + g["frames"]) / FPS
            dt.append(f"drawtext=fontfile={font}:text='{g['name']}':x=14:y=h-36:fontsize=18:fontcolor=white@0.9:"
                      f"box=1:boxcolor=black@0.4:boxborderw=5:enable='between(t,{a:.3f},{b - 0.001:.3f})'")
        mp4 = out / f"{ASSET}_demo.mp4"
        subprocess.run(["/usr/bin/ffmpeg", "-y", "-loglevel", "error", "-framerate", f"{FPS / step:g}", "-i", str(tmp / "%04d.png"),
                        "-vf", ",".join(dt), "-r", str(FPS), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", str(mp4)], check=True)
        report.update(render_seconds=round(rt, 1), rendered_frames=len(frames), render=f"Cycles CPU threads=1 {samples} spp denoise 480x640 every {step} frame(s) (on {step}s), each held to 24 fps; key still 12 spp",
                      mp4=str(mp4), key_png=str(out / f"{ASSET}_key.png"))
    report.update(blend=str(blend_p), total_seconds=round(time.time() - t0, 1))
    (out / f"{ASSET}_report.json").write_text(json.dumps(report, indent=1))
    print(json.dumps({k: report[k] for k in report if k not in ("checks_pass1", "checks_polish", "segments")}, indent=1))


if __name__ == "__main__":
    main()
