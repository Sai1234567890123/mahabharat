"""A06 body-animation demo for KRISHNA (group: characters). Cloud Blender 5.3 as a Python module.

  python3 -I /home/claude/mahabharat/studio/tools/blender/body_anim/char_krishna.py [--out DIR] [--step 2] [--samples 8]
                                                                                   [--no-render] [--src FILE.blend]

One continuous reel on the Rigify hero (highest krishna_hero_vN.blend; older versions are superseded):
  idle_breathe (with a contrapposto layer)  ->  walk (1.5 cycles)  ->  chakra_throw  ->  emote_bless

Process applied (studio pipeline, body only; the face rig is another thread's and is only read, never built):
  1 rig layers   Rigify KRISHNA_rig: IK legs (no stretch, legfix drops the pelvis instead), FK arms (IK_FK = 1) keyed
                 in every frame; one new deform bone DEF-feather (child of the head) skinned to the peacock feather.
  2 passes       blocking (stepped keys on the key poses)  ->  spline (the same keys, Bezier auto-clamped)  ->  polish
                 (dense bake of the library clip functions, joined by eased cross-fades, then overlap offsets of 1-3
                 frames down the arm, neck and finger chains and a 1-2-1 smoothing on FK arm/head curves for Krishna's
                 softer, calmer read). All three are saved as actions; the polish action drives the render.
  3 weight       clips reuse anim_library.py (anticipation, eased strikes, arcs, world-planted walk feet); transitions
                 step the feet (lift arc, one foot after the other) instead of gliding them; the walk starts and stops
                 on the phase where the support foot is under the body, with the root eased in and out. Foot slide is
                 measured per segment with anim_library._measure (ball and toe tip planted -> horizontal speed).
  4 secondary    peacock feather: damped spring (2nd order, baked per frame) driven by the head's motion; chakra disc
                 materialises, spins up on the index finger and flies off on release. The pitambara/dhoti, garland and
                 jewellery are fused into the skinned body/head meshes (no separate bones or objects), so they get no
                 extra secondary layer.
  5 demo         follow camera (smoothed), key/fill/rim area lights, ground plane, 480x640 Cycles on twos, 12 fps mp4
                 with the asset id burned in (ffmpeg drawtext), a key still and the demo .blend.
Outputs go to /mnt/project-files/body-anim/characters/KRISHNA/ (never into the repo).
"""
import glob, json, math, pathlib, re, shutil, subprocess, sys, time

REPO = pathlib.Path("/home/claude/mahabharat")
sys.path.insert(0, str(REPO / "studio/tools/blender/production"))
sys.path.insert(0, str(REPO / "studio/tools/blender"))

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

import anim_library as AL
import common
from anim_lib import ease

FPS = AL.FPS
ASSET = "KRISHNA"


def argv_opts():
    a = common.argv()
    o = dict(out="/mnt/project-files/body-anim/characters/KRISHNA", step="2", samples="8", src=None)
    flags = set()
    i = 0
    while i < len(a):
        k = a[i].lstrip("-")
        if k in o and i + 1 < len(a):
            o[k] = a[i + 1]; i += 2
        else:
            flags.add(k); i += 1
    return o, flags


def latest_source():
    fs = glob.glob(str(REPO / "studio/cast/krishna/model/rig/krishna_hero_v*.blend"))
    return max(fs, key=lambda p: int(re.search(r"_v(\d+)\.blend$", p).group(1)))


def smooth01(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


# ==== Krishna's performance layers on top of the library clips =================================================================
def krishna_idle(P, t):
    """idle_breathe with a contrapposto: weight on the right leg, the left hip drops, the free left foot turns out with
    the heel just off the floor, the shoulders counter-tilt over the standing leg, head soft and turned to camera"""
    w = AL.wave(t, 5.0, 0.1)                                     # a slower, calmer weight drift than the base idle
    P.trunk(cog=(-0.03 + 0.004 * w, 0, -0.006), hips=(0, 5 + 0.8 * w, 4), chest=(-1, -4 - 0.6 * w, -3),
            neck=(0, -1, 2), head=(-2, 3, 7))
    P.foot("L", (0.04, -0.08, 0), yaw=14, pitch=9, pivot="ball")
    AL.idle_breathe(P, t)
    for sd in "LR":                                             # softer, more open hands than the default idle
        P.fingers(sd, 14, spread=0.4, thumb=8)


# ==== evaluation / blending ======================================================================================================
P_global = None


def evaluate(P, fn, t, root_off=None):
    """pose one frame of a clip; returns {bone: (loc, quat)}, face values and world foot positions"""
    P.begin()
    if root_off is not None and any(root_off):
        P.root(root_off)
    fn(P, t)
    P.apply_face()
    bpy.context.view_layer.update()
    pose = {}
    for b in P.touched | {"root"}:
        pb = P.pb[b]
        q = tuple(pb.rotation_quaternion) if pb.rotation_mode == "QUATERNION" else tuple(pb.matrix_basis.to_quaternion())
        pose[b] = (tuple(pb.location), q)
    face = {kb.name: kb.value for kb in P.kb[1:]} if P.kb is not None else {}
    feet = {sd: P.wm(f"foot_ik.{sd}").copy() for sd in "LR"}            # world matrices: feet blend in the world
    return pose, face, feet


IDENT = ((0.0, 0.0, 0.0), (1.0, 0.0, 0.0, 0.0))


def foot_side(b):
    if any(k in b for k in ("foot", "toe", "heel")) and b[-2:] in (".L", ".R"):
        return b[-1]
    return None


def apply_blend(P, A, B, x, first="L", lift_h=0.07):
    """cross-fade pose A -> B at x in [0, 1]: body eased, each foot on its own window (one after the other) and lifted on an
    arc when it has to travel, so a transition is a step and never a glide"""
    (pa, fa, wa), (pb_, fb, wb) = A, B
    w = smooth01(x)
    second = "R" if first == "L" else "L"
    wf = {first: smooth01(x / 0.6), second: smooth01((x - 0.4) / 0.6)}
    P.begin()
    for b in set(pa) | set(pb_):
        la, qa = pa.get(b, IDENT); lb, qb = pb_.get(b, IDENT)
        sd = foot_side(b)
        u = wf[sd] if sd else w
        qa, qb = Quaternion(qa), Quaternion(qb)
        if qa.dot(qb) < 0:
            qb = -qb
        pbn = P.pb[b]
        if pbn.rotation_mode != "QUATERNION":
            pbn.rotation_mode = "QUATERNION"
        pbn.location = Vector(la).lerp(Vector(lb), u)
        pbn.rotation_quaternion = qa.slerp(qb, u)
        P.touched.add(b)
    bpy.context.view_layer.update()
    for sd in "LR":                     # feet blend in world space (the root moves underneath), lifted when they travel
        MA, MB = wa[sd], wb[sd]
        d = (MA.translation.xy - MB.translation.xy).length
        u = wf[sd]
        qa, qb = MA.to_quaternion(), MB.to_quaternion()
        if qa.dot(qb) < 0:
            qb = -qb
        M = qa.slerp(qb, u).to_matrix().to_4x4()
        M.translation = MA.translation.lerp(MB.translation, u)
        if d > 0.02:
            M.translation.z += min(lift_h, 0.03 + 0.4 * d) * math.sin(math.pi * u)
        P._set(P.pb[f"foot_ik.{sd}"], M)
    P.legfix()
    if P.kb is not None:
        for kb in P.kb[1:]:
            kb.value = fa.get(kb.name, 0.0) * (1 - w) + fb.get(kb.name, 0.0) * w
    bpy.context.view_layer.update()


def capture(P):
    pose = {}
    for b in P.touched | {"root"}:
        pb = P.pb[b]
        pose[b] = (tuple(pb.location), tuple(pb.rotation_quaternion) if pb.rotation_mode == "QUATERNION"
                   else tuple(pb.matrix_basis.to_quaternion()))
    face = {kb.name: kb.value for kb in P.kb[1:]} if P.kb is not None else {}
    return pose, face


def timewarp(tc_points):
    """piecewise-linear map reel seconds -> clip seconds from [(reel_s, clip_s), ...]"""
    def f(x):
        if x <= tc_points[0][0]:
            return tc_points[0][1]
        for (r0, c0), (r1, c1) in zip(tc_points, tc_points[1:]):
            if x <= r1:
                return c0 + (c1 - c0) * (x - r0) / (r1 - r0)
        return tc_points[-1][1]
    return f


# ==== polish: overlap offsets and spline smoothing ===============================================================================
DELAY = {"chest": 1, "neck": 1, "head": 2, "shoulder.L": 1, "shoulder.R": 1,
         "upper_arm_fk.L": 1, "upper_arm_fk.R": 1, "forearm_fk.L": 2, "forearm_fk.R": 2, "hand_fk.L": 3, "hand_fk.R": 3}
SMOOTH = {"neck", "head", "upper_arm_fk.L", "upper_arm_fk.R", "forearm_fk.L", "forearm_fk.R", "hand_fk.L", "hand_fk.R"}


def polish(rec, n):
    out = {}
    for b, fr in rec.items():
        d = DELAY.get(b, 3 if b.startswith(("f_", "thumb")) else 0)
        seq = [fr.get(max(f - d, 0), IDENT) for f in range(n)]
        if b in SMOOTH or b.startswith(("f_", "thumb")):
            sm = []
            for f in range(n):
                a, c, e = seq[max(f - 1, 0)], seq[f], seq[min(f + 1, n - 1)]
                loc = tuple((a[0][i] + 2 * c[0][i] + e[0][i]) / 4 for i in range(3))
                qa, qc, qe = Quaternion(a[1]), Quaternion(c[1]), Quaternion(e[1])
                if qa.dot(qc) < 0: qa = -qa
                if qe.dot(qc) < 0: qe = -qe
                q = Quaternion([(qa[i] + 2 * qc[i] + qe[i]) / 4 for i in range(4)]).normalized()
                sm.append((loc, tuple(q)))
            seq = sm
        out[b] = {f: seq[f] for f in range(n)}
    return out


# ==== feather: a new deform bone and spring weights ==============================================================================
def add_feather(rig, head_obj):
    """find the peacock feather on the fused head mesh (cool green/blue texels, crown front on his right), grow it to its
    connected surface nearby, add DEF-feather under the head bone and skin the feather to it with a root-to-tip ramp"""
    me = head_obj.data
    co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    M = np.array(head_obj.matrix_world); co = co @ M[:3, :3].T + M[:3, 3]
    img = next(n.image for n in me.materials[0].node_tree.nodes if n.type == "TEX_IMAGE" and n.image)
    W, H = img.size
    px = np.empty(W * H * 4, dtype=np.float32); img.pixels.foreach_get(px); px = px.reshape(H, W, 4)
    uv = np.zeros(len(me.loops) * 2); me.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
    lv = np.zeros(len(me.loops), dtype=np.int64); me.loops.foreach_get("vertex_index", lv)
    vuv = np.zeros((len(co), 2)); vuv[lv] = uv
    c = px[np.clip((vuv[:, 1] % 1 * H).astype(int), 0, H - 1), np.clip((vuv[:, 0] % 1 * W).astype(int), 0, W - 1), :3]
    cool = (c[:, 1] + c[:, 2]) / 2 - c[:, 0]
    box = (co[:, 0] < -0.015) & (co[:, 0] > -0.11) & (co[:, 2] > 1.595) & (co[:, 2] < 1.75) & (co[:, 1] < -0.05)
    seed = box & (cool > 0.05)
    # grow within the box along mesh edges (feather vertices whose texel is gold at the rim)
    ed = np.zeros(len(me.edges) * 2, dtype=np.int64); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)
    ed = ed[box[ed[:, 0]] & box[ed[:, 1]]]
    sel = seed.copy()
    for _ in range(2):
        nb = np.zeros_like(sel); nb[ed[sel[ed[:, 0]], 1]] = True; nb[ed[sel[ed[:, 1]], 0]] = True
        sel |= nb & box
    idx = np.nonzero(sel)[0]
    if len(idx) < 50:
        return None, dict(feather="not found")
    pts = co[idx]
    # the feather leans out and up from the crown jewel: its quill (root) is the low inner end, the eye (tip) the high
    # outer end, so rank the vertices along that lean and ramp the weight from 0 at the quill to 1 at the eye
    ax = np.array([-0.45, 0.0, 0.89]); ax /= np.linalg.norm(ax)
    pr = pts @ ax
    lo, hi = np.percentile(pr, 3), np.percentile(pr, 97)
    root = pts[pr <= lo].mean(0); tip = pts[pr >= hi].mean(0)
    L = float(np.linalg.norm(tip - root))
    w = np.clip((pr - lo - 0.15 * (hi - lo)) / (0.7 * (hi - lo)), 0, 1) ** 1.2
    # the bone
    bpy.context.view_layer.objects.active = rig
    for o in bpy.context.view_layer.objects:
        o.select_set(o == rig)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = rig.data.edit_bones.new("DEF-feather")
    inv = rig.matrix_world.inverted()
    eb.head = inv @ Vector(root); eb.tail = inv @ Vector(tip); eb.roll = 0
    eb.parent = rig.data.edit_bones["DEF-spine.006"]; eb.use_deform = True; eb.use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")
    # weights: feather group gets w, existing groups are scaled by (1 - w) so every vertex stays normalised
    vg = head_obj.vertex_groups.new(name="DEF-feather")
    for i, wi in zip(idx.tolist(), w.tolist()):
        if wi <= 1e-4:
            continue
        for g in head_obj.data.vertices[i].groups:
            g.weight *= (1 - wi)
        vg.add([i], wi, "REPLACE")
    return dict(root=root, tip=tip, L=L), dict(feather_vertices=int(len(idx)), weighted=int((w > 1e-4).sum()),
                                               feather_length_m=round(L, 3))


def spring_feather(P, heads, f0=2.0, zeta=0.2, max_deg=14.0):
    """damped spring on the feather tip, driven by the head bone's world motion, baked per frame -> {f: (loc, quat)}"""
    rig = P.rig
    Bf = rig.data.bones["DEF-feather"]; Bh = rig.data.bones["DEF-spine.006"]
    mw = rig.matrix_world
    Rf0 = (mw @ Bf.matrix_local); Rh0 = (mw @ Bh.matrix_local)
    rel = Rh0.inverted() @ Rf0                          # feather rest in head space
    Lb = Bf.length
    k = (2 * math.pi * f0) ** 2; c = 2 * zeta * 2 * math.pi * f0
    out, x, v = {}, None, Vector()
    sub = 6; dt = 1.0 / FPS / sub
    prev_r = None
    angs = []
    for f, Mh in enumerate(heads):
        Mf = Mh @ rel
        base = Mf.translation; r = base + Mf.to_3x3().normalized() @ Vector((0, Lb, 0))
        if x is None:
            x = r.copy(); prev_r = r.copy()
        vr = (r - prev_r) * FPS
        for s in range(sub):
            rs = prev_r.lerp(r, (s + 1) / sub)
            a = (rs - x) * k - (v - vr) * c
            v += a * dt; x += v * dt
        prev_r = r.copy()
        d0 = (r - base).normalized(); d = (x - base).normalized()
        q = d0.rotation_difference(d)
        ang = math.degrees(q.angle)
        if ang > max_deg:
            q = Quaternion(q.axis, math.radians(max_deg))
        angs.append(min(ang, max_deg))
        x = base + d * Lb + (x - base - d * Lb) * 0.0       # keep the tip on the feather length
        Rb = Mf.to_3x3().normalized()
        ql = (Rb.inverted() @ q.to_matrix() @ Rb).to_quaternion()
        out[f] = ((0.0, 0.0, 0.0), tuple(ql))
    return out, dict(feather_f0_hz=f0, feather_damping=zeta, feather_max_deg=round(max(angs), 2),
                     feather_mean_deg=round(sum(angs) / len(angs), 2))


# ==== actions: blocking / spline / polish ========================================================================================
def keyed_action(P, name, rec, keys_f, interp):
    act = bpy.data.actions.new(name); act.use_fake_user = True
    slot = act.slots.new(id_type="OBJECT", name=P.rig.name)
    cb = act.layers.new("Layer").strips.new(type="KEYFRAME").channelbag(slot, ensure=True)
    for b in sorted(rec):
        base = f'pose.bones["{b}"]'
        for path, n, j in ((".location", 3, 0), (".rotation_quaternion", 4, 1)):
            vals = [rec[b].get(f, IDENT)[j] for f in keys_f]
            if j == 1:
                for i in range(1, len(vals)):
                    if sum(a * c for a, c in zip(vals[i], vals[i - 1])) < 0:
                        vals[i] = tuple(-x for x in vals[i])
            if j == 0 and not any(abs(x) > 1e-6 for v in vals for x in v):
                continue
            for i in range(n):
                fc = cb.fcurves.new(base + path, index=i, group_name=b)
                fc.keyframe_points.add(len(keys_f))
                co = []
                for f, v in zip(keys_f, vals):
                    co += [f + 1, v[i]]
                fc.keyframe_points.foreach_set("co", co)
                for kp in fc.keyframe_points:
                    kp.interpolation = interp
                    if interp == "BEZIER":
                        kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
                fc.update()
    for sd in "LR":
        for bone, prop, v in ((f"upper_arm_parent.{sd}", "IK_FK", 1.0), (f"thigh_parent.{sd}", "IK_FK", 0.0),
                              (f"thigh_parent.{sd}", "IK_Stretch", 0.0)):
            fc = cb.fcurves.new(f'pose.bones["{bone}"]["{prop}"]', index=0, group_name=bone)
            fc.keyframe_points.add(1); fc.keyframe_points[0].co = (1, v)
    act.frame_range = (1, max(keys_f) + 1); act.use_frame_range = True
    return act


# ==== main =======================================================================================================================
def main():
    global P_global
    opts, flags = argv_opts()
    out = pathlib.Path(opts["out"]); out.mkdir(parents=True, exist_ok=True)
    src = opts["src"] or latest_source()
    t0 = time.time()
    common.load(src)
    sc = bpy.context.scene
    sc.render.fps = FPS; sc.render.fps_base = 1
    rig = bpy.data.objects[f"{ASSET}_rig"]
    meshes = [o for o in bpy.data.objects if o.type == "MESH" and (o.parent == rig or o.find_armature() == rig)]
    head = bpy.data.objects[f"{ASSET}_head"]
    if rig.animation_data:
        rig.animation_data.action = None
    feather, finfo = add_feather(rig, head)
    print("feather", finfo, flush=True)
    saved = []
    for o in meshes:
        for m in o.modifiers:
            if m.show_viewport:
                saved.append(m); m.show_viewport = False
    P = AL.Poser(rig, head); P_global = P
    s = P.s
    T = AL.WALK_T; step = AL.WALK_STEP
    v = 2 * step * s / T                                         # walk root speed (m/s)

    # ---- the reel plan (seconds). The walk starts at phase 0.3 (left foot planted under the body, right foot mid-swing)
    # and stops at phase 1.8 (right foot under the body, left mid-swing); idle stands where the walk begins.
    tw0, tw1 = 0.3 * T, 1.8 * T
    idle_root = (0, -v * tw0, 0)
    D_IDLE, D_B1, D_B2, D_B3, D_BLESS = 1.25, 0.5, 0.6, 0.55, 2.6
    dec_adv = D_B2 / 2                                           # walk time still advancing while it decelerates
    stop_root = (0, -v * (tw1 + dec_adv), 0)
    chakra_warp = [(0.0, 0.0), (0.62, 0.5), (0.98, 0.86), (1.73, 1.4)]    # slower wind-up and settle, full-speed whip
    D_CHAKRA = chakra_warp[-1][0]
    bless_speed = 0.85
    seg = []
    tcur = 0.0
    def add(name, dur, kind, **kw):
        nonlocal tcur
        seg.append(dict(name=name, t0=tcur, t1=tcur + dur, kind=kind, **kw)); tcur += dur
    add("idle_breathe", D_IDLE, "clip", fn=krishna_idle, tc=lambda x: x, root=idle_root)
    add("idle>walk", D_B1, "blend", A=(krishna_idle, lambda x: D_IDLE + x, idle_root),
        B=(AL.walk, lambda x: tw0 + x, None), first="R")
    add("walk", (tw1 - tw0) - D_B1, "clip", fn=AL.walk, tc=lambda x: tw0 + D_B1 + x, root=None)
    add("walk>chakra_throw", D_B2, "blend", A=(AL.walk, lambda x: tw1 + D_B2 * ((x / D_B2) - 0.5 * (x / D_B2) ** 2), None),
        B=(AL.chakra_throw, lambda x: 0.0, stop_root), first="L")
    cw = timewarp(chakra_warp)
    add("chakra_throw", D_CHAKRA, "clip", fn=AL.chakra_throw, tc=cw, root=stop_root)
    add("chakra>emote_bless", D_B3, "blend", A=(AL.chakra_throw, lambda x: 1.4, stop_root),
        B=(AL.emote_bless, lambda x: 0.0, stop_root), first="L")
    add("emote_bless", D_BLESS, "clip", fn=AL.emote_bless, tc=lambda x: x * bless_speed, root=stop_root)
    n = int(round(tcur * FPS)) + 1
    print(f"rig {rig.name} H {P.H:.3f} s {s:.3f} walk {v:.3f} m/s  reel {tcur:.2f} s = {n} frames", flush=True)

    # ---- bake (spline source) ----------------------------------------------------------------------------------------------
    rec, fx = {}, {}
    seg_of = []
    tb = time.time()
    for f in range(n):
        t = f / FPS
        sg = next((g for g in seg if g["t0"] <= t < g["t1"]), seg[-1])
        x = t - sg["t0"]
        if sg["kind"] == "clip":
            evaluate(P, sg["fn"], sg["tc"](x), sg["root"])
        else:
            fa, ta, ra = sg["A"]; fb, tbb, rb = sg["B"]
            A = evaluate(P, fa, ta(x), ra); B = evaluate(P, fb, tbb(x), rb)
            apply_blend(P, A, B, x / (sg["t1"] - sg["t0"]), sg["first"])
        pose, face = capture(P)
        for b, val in pose.items():
            rec.setdefault(b, {})[f] = val
        for k2, val in face.items():
            if val > 1e-4 or k2 in fx:
                fx.setdefault(k2, {})[f] = val
        seg_of.append(sg["name"])
    print(f"baked {n} frames in {time.time() - tb:.1f} s", flush=True)

    # ---- polish: overlap + smoothing, then measure contacts and drive the feather spring --------------------------------------
    pol = polish(rec, n)
    checks = {}
    heads, hips_xy = [], []
    prev = {}
    for f in range(n):
        P.begin()
        for b, fr in pol.items():
            pb = P.pb[b]
            if pb.rotation_mode != "QUATERNION":
                pb.rotation_mode = "QUATERNION"
            pb.location, pb.rotation_quaternion = fr[f]
        bpy.context.view_layer.update()
        c = checks.setdefault(seg_of[f], dict(slide=0.0, slide_frames=0, ground=0.0, hand_in_body=0, overstretch=0))
        AL._measure(P, c, prev, f)
        heads.append(P.wm("DEF-spine.006").copy())
        hp = P.wp("DEF-spine"); hips_xy.append((hp.x, hp.y))
    finfo_spring = {}
    if feather:
        pol["DEF-feather"], finfo_spring = spring_feather(P, heads)
    root_end = P.wp("root")
    print("checks", json.dumps({k: {kk: (round(vv, 3) if isinstance(vv, float) else vv) for kk, vv in c.items()}
                                for k, c in checks.items()}), flush=True)

    # ---- actions: blocking (stepped), spline (Bezier on the same keys), polish (dense bake) ---------------------------------
    key_t = [0.0]
    for g in seg:
        key_t += [g["t0"], g["t1"]]
    for i in range(1, 4):                                         # walk contacts and passing poses
        key_t.append(seg[1]["t0"] + i * T / 4)
    for c_t in (0.5, 0.68, 0.86):                                 # chakra key poses (anim_library keys) in reel time
        r = next(r0 + (r1 - r0) * (c_t - c0) / (c1 - c0) for (r0, c0), (r1, c1) in zip(chakra_warp, chakra_warp[1:]) if c0 <= c_t <= c1)
        key_t.append(seg[4]["t0"] + r)
    for b_t in (0.2, 1.1, 1.5, 2.1):
        key_t.append(seg[6]["t0"] + b_t / bless_speed)
    key_f = sorted({min(int(round(t * FPS)), n - 1) for t in key_t})
    # ---- chakra prop: materialise, spin on the finger, fly on release ---------------------------------------------------------
    props = AL.make_props(P, ["chakra"]); AL.attach_props(P, props)
    disc = props["chakra"][0]
    em = disc.data.materials[0]
    bsdf = em.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (1.0, 0.72, 0.25, 1)
        try:
            bsdf.inputs["Emission Color"].default_value = (1.0, 0.6, 0.15, 1); bsdf.inputs["Emission Strength"].default_value = 2.0
        except KeyError:
            pass
    blk = keyed_action(P, "reel_krishna_blocking", rec, key_f, "CONSTANT")
    spl = keyed_action(P, "reel_krishna_spline", rec, key_f, "BEZIER")
    act, slot, kslot, nkeys = AL.build_action(P, "reel_krishna_polish", n, pol, fx, False, None)
    rig.animation_data_create()
    rig.animation_data.action = act; rig.animation_data.action_slot = slot
    key = P.kb[0].id_data if P.kb is not None else None
    if key is not None and kslot is not None:
        key.animation_data_create(); key.animation_data.action = act; key.animation_data.action_slot = kslot
    sc.frame_start, sc.frame_end = 1, n
    for m in saved:
        m.show_viewport = True
    for o in meshes:
        for m in o.modifiers:
            if m.type == "SUBSURF":
                m.show_render = False; m.show_viewport = False

    basis0 = disc.matrix_basis.copy()
    c0 = seg[3]["t0"]; cs = seg[4]["t0"]
    rel_r = next(r0 + (r1 - r0) * (0.7 - c0_) / (c1 - c0_) for (r0, c0_), (r1, c1) in zip(chakra_warp, chakra_warp[1:]) if c0_ <= 0.7 <= c1)
    f_rel = int(math.ceil((cs + rel_r) * FPS)) + 2                 # + the polish delay on the hand chain
    disc.rotation_mode = "QUATERNION"
    ang = 0.0
    fly = disc.copy(); fly.animation_data_clear(); sc.collection.objects.link(fly)
    fly.parent = None; fly.parent_type = "OBJECT"; fly.rotation_mode = "QUATERNION"; fly.name = "PREVIEW_chakra_flight"
    Mrel = None
    for f in range(n):
        t = f / FPS
        appear = smooth01((t - c0) / 0.5)
        omega = 2 * math.pi * (1.5 + 5.0 * smooth01((t - c0) / 1.2))
        ang += omega / FPS
        S = max(appear, 1e-3)
        disc.matrix_basis = basis0 @ Matrix.Rotation(ang, 4, "Z") @ Matrix.Diagonal((S, S, S, 1))
        disc.keyframe_insert("location", frame=f + 1); disc.keyframe_insert("rotation_quaternion", frame=f + 1)
        disc.keyframe_insert("scale", frame=f + 1)
        disc.hide_render = not (c0 <= t and f < f_rel)
        disc.keyframe_insert("hide_render", frame=f + 1)
        if f == f_rel:
            sc.frame_set(f + 1)
            Mrel = disc.matrix_world.copy()
        if Mrel is not None and f >= f_rel:
            dt = (f - f_rel) / FPS
            d = Vector((0.45, -1.0, 0.18)).normalized()
            Mw = Matrix.Translation(Mrel.translation + d * 9.0 * dt) @ Mrel.to_3x3().to_4x4() @ Matrix.Rotation(omega * dt * 1.5, 4, "Z")
            fly.matrix_world = Mw
        else:
            fly.matrix_world = disc.matrix_world.copy() if Mrel is None else fly.matrix_world
        fly.keyframe_insert("location", frame=f + 1); fly.keyframe_insert("rotation_quaternion", frame=f + 1)
        fly.keyframe_insert("scale", frame=f + 1)
        fly.hide_render = not (f >= f_rel and (f - f_rel) / FPS < 0.7)
        fly.keyframe_insert("hide_render", frame=f + 1)

    # ---- scene: lights, ground, follow camera ------------------------------------------------------------------------------
    common.studio_scene(target_height=P.H, size=480, samples=int(opts["samples"]))
    sc.render.resolution_x, sc.render.resolution_y = 480, 640
    sc.render.threads_mode = "FIXED"; sc.render.threads = 1
    sc.render.use_persistent_data = True
    sc.cycles.use_denoising = True
    mid_y = (idle_root[1] + stop_root[1]) / 2
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.name in ("key", "fill", "rim"):
            o.location.y += mid_y
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, mid_y, 0))
    g = bpy.context.object; g.name = "DEMO_ground"
    gm = bpy.data.materials.new("demo_ground"); gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.36, 0.33, 0.3, 1)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.85
    g.data.materials.append(gm)
    cam_d = bpy.data.cameras.new("DEMO_cam"); cam_d.lens = 50
    cam = bpy.data.objects.new("DEMO_cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
    hx = np.array(hips_xy)
    kern = np.hanning(25); kern /= kern.sum()
    pad = np.pad(hx, ((12, 12), (0, 0)), mode="edge")
    sm = np.stack([np.convolve(pad[:, i], kern, mode="valid") for i in range(2)], 1)
    for f in range(n):
        tgt = Vector((sm[f, 0], sm[f, 1], P.H * 0.52))
        cam.location = tgt + Vector((1.5, -3.0, 0.3)).normalized() * 4.0 * s
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("location", frame=f + 1); cam.keyframe_insert("rotation_euler", frame=f + 1)
    sc.frame_set(1)
    blend = out / f"{ASSET}_demo.blend"
    if blend.exists():
        blend.unlink()
    bpy.ops.wm.save_as_mainfile(filepath=str(blend), compress=True)
    print("saved", blend, flush=True)

    report = dict(asset=ASSET, source=src, rig=rig.name, rig_type="Rigify (IK legs no-stretch, FK arms IK_FK=1) + DEF-feather spring bone",
                  hero_height_m=round(P.H, 3), walk_speed_mps=round(v, 3), frames=n, seconds=round((n - 1) / FPS, 2),
                  segments=[dict(name=g["name"], frames=[int(round(g["t0"] * FPS)) + 1, int(round(g["t1"] * FPS))]) for g in seg],
                  actions=[blk.name, spl.name, act.name], blocking_keys=len(key_f), polish_keys=nkeys,
                  chakra_release_frame=f_rel + 1, root_travel_m=round(-stop_root[1] + idle_root[1], 3),
                  checks={k: dict(foot_slide_max_mps=round(c["slide"], 3), slide_frames_over_0p25=c["slide_frames"],
                                  toe_below_rest_m=round(c["ground"], 3), hand_in_body_frames=c["hand_in_body"],
                                  leg_overstretch_frames=c["overstretch"]) for k, c in checks.items()},
                  feather=dict(finfo, **finfo_spring), blend=str(blend), bake_seconds=round(time.time() - t0, 1))

    report["segments_s"] = [dict(name=g["name"], t0=round(g["t0"], 4), t1=round(g["t1"], 4)) for g in seg]
    (out / f"{ASSET}_demo.json").write_text(json.dumps(report, indent=2))
    if "no-render" not in flags:
        render(sc, report, out, int(opts["step"]), int(opts["samples"]))
    report["total_seconds"] = round(time.time() - t0, 1)
    (out / f"{ASSET}_demo.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))


def cheap_cycles(sc, samples):
    """the shared 4-core box: one thread, few samples, short light paths, denoised"""
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
    sc.render.threads_mode = "FIXED"; sc.render.threads = 1
    sc.render.use_persistent_data = True
    sc.cycles.samples = samples; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
    sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 1; sc.cycles.glossy_bounces = 1
    sc.cycles.transmission_bounces = 1; sc.cycles.transparent_max_bounces = 2; sc.cycles.volume_bounces = 0
    sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 480, 640, 100


def render(sc, report, out, step_, samples):
    """render on twos (key still first), then the 12 fps mp4 with the asset id and the segment names burned in"""
    cheap_cycles(sc, samples)
    tmp = pathlib.Path("/tmp/a06_krishna_frames"); shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir(parents=True)
    n = report["frames"]
    frames = list(range(1, n + 1, step_))
    kf = report["chakra_release_frame"]
    ki = min(range(len(frames)), key=lambda i: abs(frames[i] - kf))
    order = [ki] + [i for i in range(len(frames)) if i != ki]
    tr = time.time()
    for j, i in enumerate(order):
        sc.frame_set(frames[i])
        sc.render.filepath = str(tmp / f"{i:04d}.png")
        try:
            bpy.ops.render.render(write_still=True)
        except RuntimeError as e:                                    # OIDN unavailable -> no denoise
            print("render error, retry without denoise", e); sc.cycles.use_denoising = False
            bpy.ops.render.render(write_still=True)
        if j == 0:
            shutil.copy(tmp / f"{i:04d}.png", out / f"{ASSET}_key.png")
        if j in (0, 1, 5):
            print(f"{j + 1} frames {time.time() - tr:.1f} s", flush=True)
    report["render_seconds"] = round(time.time() - tr, 1); report["rendered_frames"] = len(frames)
    report["render_settings"] = f"Cycles CPU 1 thread, {samples} spp adaptive + OIDN, bounces 3, 480x640, every {step_} frames"
    font = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    dt = [f"drawtext=fontfile={font}:text='KRISHNA':x=16:y=14:fontsize=26:fontcolor=white:borderw=2:bordercolor=black@0.6"]
    for g in report["segments_s"]:
        label = g["name"].replace(">", " to ")
        dt.append(f"drawtext=fontfile={font}:text='{label}':x=16:y=h-34:fontsize=17:fontcolor=white@0.9:borderw=2:"
                  f"bordercolor=black@0.6:enable='between(t,{g['t0']:.3f},{g['t1']:.3f})'")
    mp4 = out / f"{ASSET}_demo.mp4"
    subprocess.run(["/usr/bin/ffmpeg", "-y", "-loglevel", "error", "-framerate", f"{FPS / step_:g}", "-i", str(tmp / "%04d.png"),
                    "-vf", ",".join(dt), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", str(mp4)], check=True)
    report["mp4"] = str(mp4); report["key_png"] = str(out / f"{ASSET}_key.png"); report["key_frame"] = frames[ki]


def render_only():
    """--render-only: reopen the saved KRISHNA_demo.blend and its json and render (no re-bake)"""
    opts, flags = argv_opts()
    out = pathlib.Path(opts["out"])
    report = json.loads((out / f"{ASSET}_demo.json").read_text())
    common.load(out / f"{ASSET}_demo.blend")
    render(bpy.context.scene, report, out, int(opts["step"]), int(opts["samples"]))
    (out / f"{ASSET}_demo.json").write_text(json.dumps(report, indent=2))
    print(json.dumps({k: report[k] for k in ("mp4", "key_png", "render_seconds", "rendered_frames")}, indent=2))

if __name__ == "__main__":
    if "--render-only" in sys.argv:
        render_only()
    else:
        main()
