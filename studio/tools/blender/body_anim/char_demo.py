"""Generic character body-animation demo: idle -> walk -> signature clips as one reel, with the studio passes on top.

  python3 -I char_demo.py IN.blend NAME --signature clip1,clip2 [--out DIR] [--idle idle_breathe|idle_battle_ready]
                          [--walk-cycles 2] [--samples 8] [--budget 420] [--no-render]

IN.blend  a rigged hero (studio/cast/<hero>/model/rig/<hero>_hero_vN.blend) with a Rigify armature <NAME>_rig
NAME      asset id (KARNA, ARJUNA ...); outputs are <NAME>_demo.mp4, <NAME>_key.png, <NAME>_demo.blend, <NAME>_demo.json

The pose work is the production clip library (production/anim_library.py): every clip function poses the Poser one
frame at a time (anticipation, eased strikes, arcs, IK feet planted in world space). This script only lays clips out:

 1. rig layers     Rigify rig as shipped: IK legs (no stretch), FK arms (IK_FK = 1) keyed in every action.
 2. passes         blocking (stepped key poses every 6 f + segment boundaries) -> spline (the same keys, Bezier) ->
                   polish (every frame of the library clips, blended, plus the polish layer below). All three are saved
                   as Actions (<name>_reel_blocking / _spline / _polish), and every source clip as <category>_<move>.
 3. reel           clips overlap by a few frames; the trunk and arms cross-fade (quaternion slerp), the IK feet blend in
                   WORLD space one after the other with a lifted step (the free foot first, the loaded foot second, with a
                   weight shift over the loaded foot), so a transition never slides a planted foot. Root motion carries on:
                   a clip after the walk starts where the walk stopped. legfix() keeps the legs from over-stretching.
 4. polish layer   overlap the library does not author in idle/walk/hold: chest and neck 1 f, head 2 f, forearm 1 f and
                   hand 2 f behind; the reel ends on a moving hold (breath, head drift) with a damped settle of the trunk.
 5. secondary      non-DEF dangling bones (hair/sash/tassel/chain names, or deforming non-DEF bones) and objects
                   bone-parented to the rig (jewellery, quiver) get a damped spring driven by their parent's acceleration,
                   baked to keys. With a bow, the string follows the drawing hand and vibrates (damped) after the release,
                   and an arrow is nocked, drawn and flies off.
 6. checks         foot slide (m/s while a ball is planted), toe below rest, leg over-stretch, hand-in-body frames,
                   per segment, from the final baked action (anim_library._measure).
 7. demo           3-point light, neutral ground, a camera that follows the hips smoothly, Cycles 1 thread, rendered on
                   twos (or threes if the time budget needs it) at 480x640, H.264 with the NAME and clip names burned in.
"""
import json, math, pathlib, shutil, subprocess, sys, time

sys.path.insert(0, "/home/claude/mahabharat/studio/tools/blender/production")
sys.path.insert(0, "/home/claude/mahabharat/studio/tools/blender")

import bpy
from mathutils import Vector, Matrix, Quaternion

import common
import anim_library as AL

FPS = AL.FPS
IDT = (Vector((0, 0, 0)), Quaternion((1, 0, 0, 0)))
SOFT = ("idle", "walk", "hold")                       # segments that get the polish overlap layer
DANGLE_WORDS = ("hair", "sash", "tassel", "chain", "cloth", "scarf", "uttariya", "dupatta", "jewel", "earring", "neck_lace",
                "necklace", "quiver", "pendant", "flag", "tail", "strap", "rope", "garland", "mala")


def sm(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


# ==== evaluation ==============================================================================================================
def eval_clip(P, fn, t, clip, hold_props, extra=None):
    P.begin()
    fn(P, t)
    if clip in AL.FLOOR_CLIPS and P.ground_on:
        P.ground()
    for sd, curl, th in hold_props:                     # a hand that carries a prop keeps its fist in every clip
        P.fingers(sd, curl, thumb=th)
    if extra:
        extra(P)
    bpy.context.view_layer.update()
    lq = {b: (P.pb[b].location.copy(), P.pb[b].rotation_quaternion.copy()) for b in P.touched}
    feet = {sd: P.wm(f"foot_ik.{sd}").copy() for sd in "LR"}
    return dict(lq=lq, feet=feet, fx=dict(P.fx), root=P.wp("root").copy())


def place(pose, D, root_local):
    """move a pose evaluated at the origin by the world offset D (root motion carried over from earlier clips)"""
    if D.length < 1e-9:
        return pose
    lq = dict(pose["lq"])
    l, q = lq.get("root", IDT)
    lq["root"] = (l + root_local @ D, q)
    feet = {}
    for sd, M in pose["feet"].items():
        M = M.copy(); M.translation = M.translation + D; feet[sd] = M
    return dict(lq=lq, feet=feet, fx=pose["fx"], root=pose["root"] + D)


def apply_pose(P, lq):
    P.begin()
    for b, (l, q) in lq.items():
        pb = P.pb[b]; pb.rotation_mode = "QUATERNION"; pb.location = l; pb.rotation_quaternion = q
    P.touched = set(lq)
    bpy.context.view_layer.update()


def read_pose(P):
    return {b: (P.pb[b].location.copy(), P.pb[b].rotation_quaternion.copy()) for b in P.touched}


def blend(P, A, B, w, wf, lift, shift):
    lq = {}
    for b in set(A["lq"]) | set(B["lq"]):
        la, qa = A["lq"].get(b, IDT); lb, qb = B["lq"].get(b, IDT)
        if qa.dot(qb) < 0:
            qb = -qb
        lq[b] = (la.lerp(lb, w), qa.slerp(qb, w))
    apply_pose(P, lq)
    if shift.length > 1e-6:
        P.move("torso", shift)
    for sd in "LR":                                     # feet in world space: no slide while one is loaded
        Ma, Mb = A["feet"][sd], B["feet"][sd]
        qa, qb = Ma.to_quaternion(), Mb.to_quaternion()
        if qa.dot(qb) < 0:
            qb = -qb
        M = qa.slerp(qb, wf[sd]).to_matrix().to_4x4()
        M.translation = Ma.translation.lerp(Mb.translation, wf[sd]) + Vector((0, 0, lift[sd]))
        pb = P.pb[f"foot_ik.{sd}"]; pb.rotation_mode = "QUATERNION"; P.touched.add(pb.name)
        P._set(pb, M)
    P.legfix()
    fx = {k: A["fx"].get(k, 0.0) * (1 - w) + B["fx"].get(k, 0.0) * w for k in set(A["fx"]) | set(B["fx"])}
    return dict(lq=read_pose(P), fx=fx)


# ==== actions =================================================================================================================
def sparse_action(P, name, rec, frames, interp):
    act = bpy.data.actions.new(name); act.use_fake_user = True
    slot = act.slots.new(id_type="OBJECT", name=P.rig.name)
    cb = act.layers.new("Layer").strips.new(type="KEYFRAME").channelbag(slot, ensure=True)
    for b in sorted(rec):
        seq = rec[b]
        base = f'pose.bones["{b}"]'
        chans = [(".location", i, lambda f, i=i: seq[f][0][i]) for i in range(3)] + \
                [(".rotation_quaternion", i, lambda f, i=i: seq[f][1][i]) for i in range(4)]
        for path, i, get in chans:
            vals = [get(f) for f in frames]
            if path == ".location" and max(abs(v) for v in vals) < 1e-6:
                continue
            fc = cb.fcurves.new(base + path, index=i, group_name=b)
            fc.keyframe_points.add(len(frames))
            co = []
            for f, v in zip(frames, vals):
                co += [f + 1, v]
            fc.keyframe_points.foreach_set("co", co)
            for kp in fc.keyframe_points:
                kp.interpolation = interp
                if interp == "BEZIER":
                    kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
            fc.update()
    act.frame_range = (1, max(frames) + 1); act.use_frame_range = True
    return act, slot


def key_bone_rot(act, slot, bone, qs):
    cb = act.layers[0].strips[0].channelbag(slot, ensure=True)
    for i in range(4):
        fc = cb.fcurves.find(f'pose.bones["{bone}"].rotation_quaternion', index=i)
        if fc:
            cb.fcurves.remove(fc)
        fc = cb.fcurves.new(f'pose.bones["{bone}"].rotation_quaternion', index=i, group_name=bone)
        fc.keyframe_points.add(len(qs))
        co = []
        for f, q in enumerate(qs):
            co += [f + 1, q[i]]
        fc.keyframe_points.foreach_set("co", co)
        fc.update()


# ==== secondary motion =======================================================================================================
def spring(acc, f0, zeta, limit, dt=1.0 / FPS):
    """damped spring offset x'' = -w^2 x - 2 zeta w x' - a, integrated per frame (semi-implicit Euler, 4 substeps)"""
    w = 2 * math.pi * f0
    x, v, out = Vector(), Vector(), []
    for a in acc:
        for _ in range(4):
            h = dt / 4
            v = v + (-w * w * x - 2 * zeta * w * v - a) * h
            x = x + v * h
        if x.length > limit:
            x = x.normalized() * limit
        out.append(x.copy())
    return out


def accel(ps):
    n = len(ps)
    out = []
    for f in range(n):
        a, b, c = ps[max(f - 1, 0)], ps[f], ps[min(f + 1, n - 1)]
        out.append((a - 2 * b + c) * FPS * FPS)
    return out


def find_dangling(rig, props):
    std = set()
    bones = []
    for b in rig.data.bones:
        n = b.name.lower()
        if b.name.startswith(("DEF-", "ORG-", "MCH-", "VIS_", "WGT")) and not any(w in n for w in DANGLE_WORDS):
            continue
        if any(w in n for w in DANGLE_WORDS) or (b.use_deform and not b.name.startswith("DEF-")):
            if b.parent is not None:
                bones.append(b.name)
    objs = [o for o in bpy.data.objects if o.parent == rig and o.parent_type == "BONE" and not o.name.startswith("FACE_")
            and o not in props and o.type in ("MESH", "CURVE", "EMPTY")]
    return bones, objs


# ==== main ====================================================================================================================
def main():
    a = common.argv()
    opts = {"--signature": "", "--out": None, "--idle": "idle_breathe", "--walk-cycles": "2", "--samples": "8",
            "--budget": "420", "--idle-sec": "1.25", "--hold-sec": "0.75"}
    flags = {"--no-render": False}
    pos, i = [], 0
    while i < len(a):
        if a[i] in opts:
            opts[a[i]] = a[i + 1]; i += 2
        elif a[i] in flags:
            flags[a[i]] = True; i += 1
        else:
            pos.append(a[i]); i += 1
    if len(pos) < 2:
        raise SystemExit(__doc__)
    src, NAME = pos[0], pos[1].upper()
    sig = [c.strip() for c in opts["--signature"].split(",") if c.strip()]
    for c in [opts["--idle"], "walk"] + sig:
        if c not in AL.CLIPS:
            raise SystemExit(f"unknown clip {c}")
    out = pathlib.Path(opts["--out"] or f"/mnt/project-files/body-anim/characters/{NAME}")
    out.mkdir(parents=True, exist_ok=True)
    tmp = pathlib.Path("/tmp/char_demo") / NAME; shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir(parents=True)
    T0 = time.time()
    rep = dict(name=NAME, input=str(src), signature=sig, idle=opts["--idle"])

    common.load(src)
    sc = bpy.context.scene
    sc.render.fps, sc.render.fps_base = FPS, 1
    rig = bpy.data.objects.get(f"{NAME}_rig") or next(o for o in bpy.data.objects if o.type == "ARMATURE" and o.name.endswith("_rig"))
    tag = rig.name[:-4]
    meshes = [o for o in bpy.data.objects if o.type == "MESH" and (o.parent == rig or o.find_armature() == rig)]
    faces = [o for o in meshes if o.data.shape_keys and len(o.data.shape_keys.key_blocks) > 1]
    face_obj = next((o for o in faces if o.name.startswith(tag + "_head")), faces[0] if faces else None)
    saved = []
    for o in meshes:
        for m in o.modifiers:
            if m.show_viewport:
                saved.append(m); m.show_viewport = False
    if rig.animation_data:
        rig.animation_data.action = None
    P = AL.Poser(rig, face_obj)
    if any(c in AL.FLOOR_CLIPS for c in sig):
        P.ground_setup([o for o in meshes if o.name.startswith((tag + "_body", tag + "_head"))])
    s = P.s
    rep.update(rig=rig.name, height=round(P.H, 3), scale=round(s, 3))
    print(f"rig {rig.name} H {P.H:.3f} s {s:.3f}", flush=True)

    # props the signature needs (proxy bow etc.), parented to the hands; those hands keep a fist all reel long
    pnames = sorted({p for c in sig for p in AL.CLIPS[c][5]})
    props = AL.make_props(P, pnames) if pnames else {}
    if props:
        AL.attach_props(P, props)
    hold_props = sorted({(sd, 82, 50) for _, (o, sd) in props.items()})
    dangle_bones, dangle_objs = find_dangling(rig, [o for o, _ in props.values()])
    rep["dangling_bones"] = dangle_bones; rep["dangling_objects"] = [o.name for o in dangle_objs]

    # ---- segments --------------------------------------------------------------------------------------------------------
    R0 = (rig.matrix_world.to_3x3() @ rig.data.bones["root"].matrix_local.to_3x3()).inverted()
    wc = int(opts["--walk-cycles"])
    segs = [dict(kind="idle", clip=opts["--idle"], n=round(float(opts["--idle-sec"]) * FPS), B=0),
            dict(kind="walk", clip="walk", n=wc * round(AL.WALK_T * FPS), B=8)]
    for j, c in enumerate(sig):
        n = AL.frames_of(AL.CLIPS[c][1], AL.CLIPS[c][2])
        segs.append(dict(kind="sig", clip=c, n=n, B=14 if j == 0 else 2))
    last = sig[-1] if sig else "walk"
    segs.append(dict(kind="hold", clip=last, n=round(float(opts["--hold-sec"]) * FPS), B=0))
    st, D = 0, Vector()
    for k, g in enumerate(segs):
        g["start"] = st - g["B"] if k else 0
        st = g["start"] + g["n"]
    total = st

    def hold_extra(t):
        def f(P):                                       # moving hold: breath, head drift; damped settle of the trunk
            settle = math.exp(-t / 0.22) * math.sin(2 * math.pi * t / 0.42)
            P.move("torso", (0, 0, -0.012 * s * settle))
            P.rot("chest", (1.2 * math.sin(2 * math.pi * t / 2.6) + 1.5 * settle, 0, 0))
            P.rot("head", (-0.8 * math.sin(2 * math.pi * t / 2.6 + 0.6), 0, 1.6 * math.sin(math.pi * t / 1.5)))
        return f

    tb = time.time()
    clip_cache = {}
    for k, g in enumerate(segs):
        spec = AL.CLIPS[g["clip"]]
        fn, loop, ncl = spec[4], spec[2], AL.frames_of(spec[1], spec[2])
        g["D"] = D.copy()
        g["poses"] = []
        for j in range(g["n"]):
            if g["kind"] == "hold":
                t, extra = (ncl - 1) / FPS, hold_extra(j / FPS)
            else:
                t, extra = (j / FPS if loop else min(j, ncl - 1) / FPS), None
            pz = eval_clip(P, fn, t, g["clip"], hold_props, extra)
            if g["kind"] != "hold":
                clip_cache.setdefault(g["clip"], {})[j] = pz
            g["poses"].append(place(pz, g["D"], R0))
        D = g["poses"][-1]["root"] - rig.matrix_world @ rig.data.bones["root"].head_local   # root motion so far
        D = Vector((D.x, D.y, 0))
        print(f"  {g['kind']:5s} {g['clip']:20s} frames {g['start']}-{g['start'] + g['n'] - 1} (blend {g['B']})  root -> {tuple(round(x, 3) for x in D)}", flush=True)

    # ---- reel with blended transitions -----------------------------------------------------------------------------------
    rec_f, fx_f, tags = [None] * total, [None] * total, [None] * total
    ank_z = {sd: P.L[sd]["ank"].z for sd in "LR"}
    for k, g in enumerate(segs):
        for j in range(g["n"]):
            f = g["start"] + j
            if k + 1 < len(segs) and f >= segs[k + 1]["start"]:
                continue                                # the next segment owns its blend window
            if k and j < g["B"]:
                A = segs[k - 1]; ja = f - A["start"]
                PA, PB = A["poses"][ja], g["poses"][j]
                if j == 0:                              # plan this transition once
                    A0, B1 = A["poses"][ja], g["poses"][g["B"] - 1]
                    planted = {sd: A0["feet"][sd].translation.z < ank_z[sd] + 0.012 * s for sd in "LR"}
                    lateB = {sd: (g["poses"][g["B"] - 1]["feet"][sd].translation - g["poses"][g["B"] - 2]["feet"][sd].translation).length < 1e-3 for sd in "LR"}
                    dist = {sd: (A0["feet"][sd].translation - B1["feet"][sd].translation).xy.length for sd in "LR"}
                    if planted["L"] != planted["R"]:
                        first = "L" if not planted["L"] else "R"
                    elif lateB["L"] != lateB["R"]:
                        first = "L" if lateB["L"] else "R"
                    else:
                        first = max("LR", key=lambda x: dist[x])
                    second = "R" if first == "L" else "L"
                    hgt = {sd: (min(max(0.3 * dist[sd], 0.02 * s), 0.08 * s) if dist[sd] > 0.03 * s else 0.0) for sd in "LR"}
                    xs = A0["feet"][second].translation.x - (A0["feet"]["L"].translation.x + A0["feet"]["R"].translation.x) / 2
                    plan = dict(first=first, second=second, h=hgt, sx=math.copysign(0.028 * s, xs) if dist[first] > 0.05 * s else 0.0)
                    g["plan"] = dict(first=first, dist={x: round(v, 3) for x, v in dist.items()})
                wl = (j + 1) / (g["B"] + 1)
                wf = {plan["first"]: sm(wl / 0.6), plan["second"]: sm((wl - 0.4) / 0.6)}
                lift = {sd: plan["h"][sd] * math.sin(math.pi * wf[sd]) for sd in "LR"}
                shift = Vector((plan["sx"] * math.sin(math.pi * min(wl / 0.7, 1.0)), 0, 0))
                r = blend(P, PA, PB, sm(wl), wf, lift, shift)
                rec_f[f], fx_f[f] = r["lq"], r["fx"]
                tags[f] = (k - 1, ja, k, j, sm(wl))
            else:
                rec_f[f], fx_f[f] = g["poses"][j]["lq"], g["poses"][j]["fx"]
                tags[f] = (k, j, k, j, 0.0)
    assert all(r is not None for r in rec_f), "reel has gaps"
    bones = sorted(set().union(*[set(r) for r in rec_f]))
    rec = {b: [] for b in bones}
    for f in range(total):
        for b in bones:
            l, q = rec_f[f].get(b, IDT)
            if rec[b] and q.dot(rec[b][-1][1]) < 0:
                q = -q
            rec[b].append((l.copy(), q.copy()))
    rep["bake_seconds"] = round(time.time() - tb, 1)

    # ---- polish layer: overlap the library leaves out of idle / walk / hold -----------------------------------------------
    soft = []
    for f in range(total):
        ka, ja, kb_, jb, w = tags[f]
        ma = 1.0 if segs[ka]["kind"] in SOFT else 0.0; mb = 1.0 if segs[kb_]["kind"] in SOFT else 0.0
        soft.append(ma * (1 - w) + mb * w)
    spline_rec = {b: list(v) for b, v in rec.items()}
    for b, d in (("chest", 1), ("neck", 1), ("head", 2), ("forearm_fk.L", 1), ("forearm_fk.R", 1), ("hand_fk.L", 2), ("hand_fk.R", 2)):
        if b not in rec:
            continue
        src_q = [q for _, q in spline_rec[b]]
        for f in range(total):
            qd = src_q[max(f - d, 0)]; q = src_q[f]
            if qd.dot(q) < 0:
                qd = -qd
            rec[b][f] = (rec[b][f][0], q.slerp(qd, soft[f]))

    # ---- actions: clips, blocking, spline, polish ------------------------------------------------------------------------
    P.begin(); P.apply_face(); bpy.context.view_layer.update()
    for m in saved:
        m.show_viewport = True
    rig.animation_data_create()
    for c, frames in clip_cache.items():
        n = max(frames) + 1
        r = {}
        for j, pz in frames.items():
            for b, (l, q) in pz["lq"].items():
                r.setdefault(b, {})[j] = (tuple(l), tuple(q))
        AL.build_action(P, f"{AL.CLIPS[c][0]}_{c}", n, r, {}, False, None)
    keyf = sorted(set(list(range(0, total, 6)) + [total - 1] + [g["start"] for g in segs] +
                      [g["start"] + g["n"] - 1 for g in segs] + [g["start"] + g["B"] for g in segs]))
    sparse_action(P, f"{NAME.lower()}_reel_blocking", spline_rec, keyf, "CONSTANT")
    sparse_action(P, f"{NAME.lower()}_reel_spline", spline_rec, keyf, "BEZIER")
    # face: blend semantic values -> shape keys
    fxk = {}
    if P.kb is not None:
        for f in range(total):
            P.fx = fx_f[f]; P.apply_face()
            for kbk in P.kb[1:]:
                if kbk.value > 1e-4 or kbk.name in fxk:
                    fxk.setdefault(kbk.name, {})[f] = kbk.value
        P.fx = {}; P.apply_face()
    recd = {b: {f: (tuple(v[0]), tuple(v[1])) for f, v in enumerate(seq)} for b, seq in rec.items()}
    act, slot, kslot, nkeys = AL.build_action(P, f"{NAME.lower()}_reel_polish", total, recd, fxk, False, None)
    rig.animation_data.action = act; rig.animation_data.action_slot = slot
    if kslot is not None:
        key = P.kb[0].id_data; key.animation_data_create()
        key.animation_data.action = act; key.animation_data.action_slot = kslot
    sc.frame_start, sc.frame_end = 1, total
    rep["frames"] = total; rep["seconds"] = round(total / FPS, 2); rep["polish_keys"] = nkeys
    rep["segments"] = [dict(kind=g["kind"], clip=g["clip"], reel=[g["start"] + 1, g["start"] + g["n"]], blend_in=g["B"],
                            root_offset=[round(x, 3) for x in g["D"]], **({"step_plan": g["plan"]} if "plan" in g else {}))
                       for g in segs]

    # ---- check pass on the final action, secondary-motion sampling --------------------------------------------------------
    for o in meshes:
        for m in o.modifiers:
            if m.type == "ARMATURE":
                m.show_viewport = False                 # rig only while sampling
    chk = [dict(slide=0.0, slide_frames=0, ground=0.0, hand_in_body=0, overstretch=0) for _ in segs]
    chk_tr = [dict(slide=0.0, slide_frames=0, ground=0.0, hand_in_body=0, overstretch=0) for _ in segs]
    prev = {}
    bow = props.get("bow", (None,))[0]
    samp = dict(hips=[], grip=[], tips=[], belly=[], bowo=[], dh={b: [] for b in dangle_bones}, dR={b: [] for b in dangle_bones},
                oh={o.name: [] for o in dangle_objs})
    for f in range(total):
        sc.frame_set(f + 1)
        ka, ja, kb_, jb, w = tags[f]
        seg = kb_ if w >= 0.5 else ka
        c = chk[seg] if ka == kb_ else chk_tr[kb_]      # transition windows are measured on their own
        AL._measure(P, c, prev, f)
        samp["hips"].append(P.wp("DEF-spine").copy())
        if bow is not None:
            mw = bow.matrix_world.copy()
            samp["grip"].append(P.grip_point("R").copy())
            samp["tips"].append((mw @ Vector((0, 0, 0.85 * s)), mw @ Vector((0, 0, -0.85 * s))))
            samp["belly"].append(mw @ Vector((0, -0.14 * s, 0))); samp["bowo"].append(mw.translation.copy())
        for b in dangle_bones:
            M = rig.matrix_world @ P.pb[b].matrix
            samp["dh"][b].append(M.translation.copy()); samp["dR"][b].append(M.to_3x3().normalized())
        for o in dangle_objs:
            samp["oh"][o.name].append(o.matrix_world.translation.copy())
    rep["checks"] = []
    rows = []
    for k, g in enumerate(segs):
        if g["B"]:
            rows.append((f"blend {segs[k - 1]['clip'] if segs[k - 1]['kind'] != 'hold' else 'hold'} -> {g['clip']}", chk_tr[k]))
        rows.append((g["clip"] if g["kind"] != "hold" else "hold", chk[k]))
    for name_, c in rows:
        rep["checks"].append(dict(segment=name_, foot_slide_max_mps=round(c["slide"], 3),
                                  foot_slide_max_mm_per_frame=round(c["slide"] / FPS * 1000, 1), slide_frames_over_0p25mps=c["slide_frames"],
                                  toe_below_rest_m=round(c["ground"], 3), leg_overstretch_frames=c["overstretch"],
                                  hand_in_body_frames=c["hand_in_body"]))
        print("  check", rep["checks"][-1], flush=True)

    # secondary: dangling bones -> spring rotations baked into the polish action
    sec = []
    for b in dangle_bones:
        try:
            depth = 0; pbn = rig.data.bones[b].parent
            while pbn is not None and pbn.name in dangle_bones:
                depth += 1; pbn = pbn.parent
            L = rig.data.bones[b].length
            acc = accel(samp["dh"][b])
            off = spring(acc, 1.7 / (1 + 0.35 * depth), 0.22, 0.7 * L)
            qs = []
            for f in range(total):
                Rw = samp["dR"][b][f]; dvec = Rw.col[1]
                wv = (dvec * L + off[f]).normalized()
                qs.append(Vector((0, 1, 0)).rotation_difference(Rw.inverted() @ wv))
            key_bone_rot(act, slot, b, qs)
            sec.append(f"bone {b}: spring f0 {1.7 / (1 + 0.35 * depth):.2f} Hz, peak {max(o.length for o in off):.3f} m")
        except Exception as e:                          # noqa: BLE001
            sec.append(f"bone {b}: failed {e!r}")
    for o in dangle_objs:
        try:
            acc = accel(samp["oh"][o.name])
            off = spring(acc, 1.4, 0.25, 0.06)
            o.rotation_mode = "QUATERNION"
            R = o.matrix_world.to_3x3().normalized()
            for f in range(total):
                qw = Vector((0, 0, -0.1)).rotation_difference(Vector((0, 0, -0.1)) + off[f])
                o.delta_rotation_quaternion = (R.inverted().to_quaternion() @ qw @ R.to_quaternion())
                o.keyframe_insert("delta_rotation_quaternion", frame=f + 1)
            sec.append(f"object {o.name}: pendulum spring 1.4 Hz")
        except Exception as e:                          # noqa: BLE001
            sec.append(f"object {o.name}: failed {e!r}")

    # bow string + arrow (prop secondary): string follows the drawing hand, damped vibration after the release
    if bow is not None:
        k_draw = next((k for k, g in enumerate(segs) if g["clip"] == "bow_draw" and g["kind"] == "sig"), None)
        k_rel = next((k for k, g in enumerate(segs) if g["clip"] == "bow_release" and g["kind"] == "sig"), None)
        anchor_f = segs[k_draw]["start"] + segs[k_draw]["n"] - 1 if k_draw is not None else total // 2
        Mid = [(a + b) / 2 for a, b in samp["tips"]]
        if (samp["belly"][anchor_f] - Mid[anchor_f]).dot(samp["grip"][anchor_f] - Mid[anchor_f]) > 0:
            bow.data.transform(Matrix.Scale(-1, 4, (0, 1, 0))); bow.data.flip_normals() if hasattr(bow.data, "flip_normals") else None
            rep["bow_flipped"] = True                    # limbs bend away from the archer, the string on his side
        smat = bpy.data.materials.new("string"); smat.use_nodes = True
        smat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.85, 0.8, 0.65, 1)
        cu = bpy.data.curves.new("bow_string", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.003 * s
        sp = cu.splines.new("POLY"); sp.points.add(2); cu.materials.append(smat)
        so = bpy.data.objects.new("PREVIEW_bow_string", cu); sc.collection.objects.link(so)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.0055 * s, depth=0.78 * s, location=(0, 0, 0.39 * s), vertices=8)
        ar = bpy.context.object; ar.name = "PREVIEW_arrow"
        bpy.ops.object.transform_apply(location=True)
        ar.data.materials.append(smat)
        ar.rotation_mode = "QUATERNION"
        rel_f, d_rel, n_rel = None, None, None
        for f in range(total):
            ka, ja, kb_, jb, w = tags[f]
            seg = kb_ if w >= 0.5 else ka; j = jb if w >= 0.5 else ja
            g = segs[seg]; t = j / FPS
            att, vib = 0.0, Vector()
            if g["kind"] == "sig" and g["clip"] == "bow_draw":
                att = sm((t - 0.32) / 0.13)
            elif g["kind"] == "sig" and g["clip"] in ("bow_release", "bow_rapid_fire") or (g["kind"] == "hold" and g["clip"] == "bow_release"):
                if rel_f is None:
                    rel_f = f; d_rel = (samp["grip"][f - 1] - Mid[f - 1]).normalized(); n_rel = Mid[f - 1] + (samp["grip"][f - 1] - Mid[f - 1])
            if rel_f is not None and f >= rel_f:
                tr = (f - rel_f) / FPS
                vib = -d_rel * 0.05 * s * math.exp(-tr / 0.13) * math.cos(2 * math.pi * 5.5 * tr)
            N = Mid[f] + (samp["grip"][f] - Mid[f]) * att + vib
            for i_, p in enumerate((samp["tips"][f][0], N, samp["tips"][f][1])):
                sp.points[i_].co = (p.x, p.y, p.z, 1)
                sp.points[i_].keyframe_insert("co", frame=f + 1)
            vis = att > 0.5
            if vis:
                ar.location = N
                ar.rotation_quaternion = (samp["bowo"][f] - N).to_track_quat("Z", "Y")
            elif rel_f is not None and 0 <= f - rel_f < 5:
                tr = (f - rel_f + 1) / FPS
                ar.location = n_rel + (-d_rel) * 45.0 * tr; vis = True
                ar.rotation_quaternion = (-d_rel).to_track_quat("Z", "Y")
            ar.hide_render = not vis; ar.hide_viewport = not vis
            for path in ("location", "rotation_quaternion", "hide_render", "hide_viewport"):
                ar.keyframe_insert(path, frame=f + 1)
        sec.append(f"bow string: follows the right hand from bow_draw t=0.32 s, released frame {rel_f + 1 if rel_f is not None else None}, "
                   f"damped vibration 5.5 Hz, tau 0.13 s, 5% of height; arrow nocked/drawn/flies at 45 m/s")
    rep["secondary"] = sec or ["no dangling bones or bone-parented child objects found on this rig"]
    for o in meshes:
        for m in o.modifiers:
            if m.type == "ARMATURE":
                m.show_viewport = True

    # ---- demo scene: 3 lights, ground, following camera --------------------------------------------------------------------
    samples = int(opts["--samples"])
    common.studio_scene(target_height=P.H, size=480, samples=samples)
    sc.render.resolution_x, sc.render.resolution_y = 480, 640
    sc.render.threads_mode = "FIXED"; sc.render.threads = 1
    sc.render.use_persistent_data = True
    sc.cycles.use_denoising = True
    for o in bpy.data.objects:
        if o.name.startswith("WGT-") or o.type == "ARMATURE":
            o.hide_render = True
        for m in getattr(o, "modifiers", []):
            if m.type == "SUBSURF":
                m.show_render = False
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
    gp = bpy.context.object; gp.name = "DEMO_ground"
    gm = bpy.data.materials.new("ground"); gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.42, 0.37, 0.31, 1)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.85
    gp.data.materials.append(gm)
    cam_d = bpy.data.cameras.new("demo_cam"); cam_d.lens = 50
    cam = bpy.data.objects.new("demo_cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
    hp = samp["hips"]; win = 10
    for f in range(total):
        lo, hi = max(0, f - win), min(total, f + win + 1)
        c = sum((hp[i] for i in range(lo, hi)), Vector()) / (hi - lo)
        tgt = Vector((c.x, c.y, P.H * 0.56))
        cam.location = tgt + Vector((1.7, -3.0, 0.3)).normalized() * 4.1 * s
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("location", frame=f + 1); cam.keyframe_insert("rotation_euler", frame=f + 1)
    mid_y = sum((h.y for h in hp), 0.0) / len(hp)
    for lt in [o for o in bpy.data.objects if o.type == "LIGHT"]:       # the 3 lights sit around the middle of the walk
        lt.location.y += mid_y
    rep["lights"] = sorted(o.name for o in bpy.data.objects if o.type == "LIGHT")

    blend_path = out / f"{NAME}_demo.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path), compress=True)
    rep["blend"] = str(blend_path)
    rep["setup_seconds"] = round(time.time() - T0, 1)
    print("saved", blend_path, flush=True)

    if not flags["--no-render"]:
        k_draw = next((k for k, g in enumerate(segs) if g["kind"] == "sig"), len(segs) - 1)
        key_f = segs[k_draw]["start"] + segs[k_draw]["n"] - 1 if segs[k_draw]["clip"] == "bow_draw" else segs[k_draw]["start"] + segs[k_draw]["n"] // 2
        tr = time.time()
        sc.frame_set(key_f + 1)
        sc.render.filepath = str(out / f"{NAME}_key.png")
        bpy.ops.render.render(write_still=True)
        t_key = time.time() - tr
        budget = float(opts["--budget"])
        step = next((st_ for st_ in (2, 3, 4) if t_key * 0.85 * math.ceil(total / st_) <= budget), 4)
        print(f"key still {t_key:.1f} s -> render on {step}s ({math.ceil(total / step)} frames)", flush=True)
        rep.update(key_png=str(out / f"{NAME}_key.png"), key_frame=key_f + 1, key_render_seconds=round(t_key, 1), render_step=step)
        fr = tmp / "frames"; fr.mkdir(exist_ok=True)
        idx = 0
        labels = []
        for f in range(0, total, step):
            sc.frame_set(f + 1)
            sc.render.filepath = str(fr / f"{idx:04d}.png")
            bpy.ops.render.render(write_still=True)
            ka, ja, kb_, jb, w = tags[f]
            g = segs[kb_ if w >= 0.5 else ka]
            labels.append("hold" if g["kind"] == "hold" else g["clip"])
            idx += 1
            if idx % 10 == 0:
                print(f"  rendered {idx} frames, {time.time() - tr:.0f} s", flush=True)
        rep["render_seconds"] = round(time.time() - tr, 1)
        fps_out = FPS / step
        font = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        dt = [f"drawtext=fontfile={font}:text='{NAME}':x=14:y=14:fontsize=26:fontcolor=white:borderw=2:bordercolor=black@0.7"]
        i0 = 0
        for i_ in range(1, len(labels) + 1):
            if i_ == len(labels) or labels[i_] != labels[i0]:
                dt.append(f"drawtext=fontfile={font}:text='{labels[i0]}':x=14:y=46:fontsize=17:fontcolor=white@0.9:"
                          f"borderw=2:bordercolor=black@0.6:enable='between(n,{i0},{i_ - 1})'")
                i0 = i_
        mp4 = out / f"{NAME}_demo.mp4"
        r = subprocess.run(["/usr/bin/ffmpeg", "-y", "-loglevel", "error", "-framerate", f"{fps_out:g}", "-i", str(fr / "%04d.png"),
                            "-vf", ",".join(dt), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-threads", "1", str(mp4)],
                           capture_output=True, text=True)
        if r.returncode:
            print("ffmpeg:", r.stderr)
        rep["mp4"] = str(mp4); rep["mp4_fps"] = fps_out; rep["mp4_frames"] = idx
    rep["total_seconds"] = round(time.time() - T0, 1)
    (out / f"{NAME}_demo.json").write_text(json.dumps(rep, indent=2, default=str))
    print("report", out / f"{NAME}_demo.json", flush=True)


if __name__ == "__main__":
    main()
