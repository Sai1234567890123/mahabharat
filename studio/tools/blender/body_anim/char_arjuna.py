"""Body-animation demo for ARJUNA (assignment A04, group `characters`): idle -> walk -> signature bow work, one reel.

Studio process applied on top of the shared clip library (production/anim_library.py):
  rig layers  the hero's Rigify rig as shipped: IK legs (no stretch), FK arms (IK_FK = 1), root carries the walk
  blocking    the library clips' key poses (their K()/ease() key lists) are the blocked poses
  spline      the clips' eased segments are sampled every frame; the reel crossfades clip to clip over short blends
              (quaternion slerp; in a blend each foot steps to its new spot with a lift, left then right, so it never
              slides; the root decelerates from the walk into the archer's stance)
  polish      overlap: chest 1 f, neck 1 f, head 2 f behind the pose all reel long; shoulders/forearms 1 f and hands
              2 f behind in the idle and walk; settle: chest, bow arm and head recoil and settle (damped sine) after
              every release
  secondary   v4 has no dangling bones or child objects (hair, dhoti ends and jewellery are skinned into the body
              mesh), so the secondary motion goes on the bow: a two-segment bowstring follows the string fingers
              while drawn and vibrates (damped oscillation baked to keys) after each release
  checks      foot slide (anim_library._measure on the final reel, plus planted drift in mm), ground, overstretch
  demo        tracked camera, 3 area lights (key, fill, rim), neutral ground, Cycles 8 spp, 480x640, threads=1,
              rendered on twos and played at 12 fps, name + section overlay burned in with ffmpeg drawtext

  python3 -I .../body_anim/char_arjuna.py [--no-render | --render-only] [--step 2] [--test]

Reads the highest arjuna_hero_vN.blend (read only); writes /mnt/project-files/body-anim/characters/ARJUNA/
ARJUNA_demo.blend, ARJUNA_demo.mp4, ARJUNA_key.png, ARJUNA_demo.json.
"""
import json, math, pathlib, re, shutil, subprocess, sys, time

PROD = "/home/claude/mahabharat/studio/tools/blender/production"
sys.path.insert(0, PROD)
sys.path.insert(0, str(pathlib.Path(PROD).parent))

import bpy
from mathutils import Vector, Matrix, Quaternion

import anim_library as AL
import common

FPS = 24
ASSET = "ARJUNA"
RIG_DIR = pathlib.Path("/home/claude/mahabharat/studio/cast/arjuna/model/rig")
OUT = pathlib.Path("/mnt/project-files/body-anim/characters/ARJUNA")
TMP = pathlib.Path("/tmp/a04_arjuna")
CYC = 0.95                       # bow_rapid_fire cycle (s), as in the library
ARROWS = 2                       # arrows shot in the reel's rapid fire (the library clip shoots 3)


def pick_source():
    vs = []
    for p in RIG_DIR.glob("arjuna_hero_v*.blend"):
        m = re.fullmatch(r"arjuna_hero_v(\d+)\.blend", p.name)
        if m:
            vs.append((int(m.group(1)), p))
    vs.sort()
    return vs[-1][1], [str(p) for _, p in vs[:-1]]


# ==== clips (library functions; two thin wrappers) ========================================================================
def walk_with_bow(P, t):
    """library walk; the left hand keeps its grip on the bow"""
    AL.walk(P, t)
    P.fingers("L", 82, thumb=50)


def rapid_fire_chained(P, t):
    """library bow_rapid_fire, chained after bow_draw + bow_release: the archer's stance and the raised bow arm are already
    set (the library clip steps into them from rest), the first reach starts from the release, ARROWS arrows"""
    AL._archer(P, 1.0, t, tense=0.6)
    AL._bow_hand(P, AL.BOW_UP, 1.0)
    i = min(int(t / CYC), ARROWS - 1); u = t - i * CYC
    e = AL.ease
    q = e(u, 0.0, 0.25); n = e(u, 0.3, 0.48); d = e(u, 0.5, 0.72); rl = e(u, 0.76, 0.82)
    pose = AL.lerp(AL.lerp(AL.lerp(AL.lerp(AL.LOOSE, AL.QUIVER, q), AL.SET, n), AL.ANCHOR, AL._e(d, "o2")), AL.LOOSE, rl)
    if t > ARROWS * CYC - 0.1:
        pose = AL.lerp(pose, AL.lerp(AL.LOOSE, AL.SET, 0.4), e(t, ARROWS * CYC - 0.05, ARROWS * CYC + 0.2))
    AL._string_hand(P, pose, 60 if rl < 0.5 else AL.lerp(60, 5, rl))
    kick = math.sin(math.pi * e(u, 0.76, 0.95))
    P.rot("chest", (-1.5 * kick, 0, 1.5 * kick))


# label, function, t0 (s), blend-in frames (crossfade from the previous segment, which keeps playing), frames after it
SEGMENTS = [
    ("idle_battle_ready", AL.idle_battle_ready, 0.0, 0, 30),
    ("walk", walk_with_bow, 0.0, 8, 38),
    ("bow_draw", AL.bow_draw, 0.0, 8, 32),
    ("bow_release", AL.bow_release, 0.0, 1, 12),
    ("bow_rapid_fire", rapid_fire_chained, 0.0, 3, int(round((ARROWS * CYC + 0.35) * FPS)) - 3),
]
LOCO = ("idle_battle_ready", "walk")
LEG_BONES = ("foot_ik", "toe_ik", "foot_heel_ik", "foot_spin_ik", "thigh_ik_target", "thigh_parent")


def smooth(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def basis(pb):
    q = pb.rotation_quaternion if pb.rotation_mode == "QUATERNION" else pb.matrix_basis.to_quaternion()
    return (tuple(pb.location), tuple(q))


def qslerp(a, b, w):
    qa, qb = Quaternion(a), Quaternion(b)
    if qa.dot(qb) < 0:
        qb = -qb
    return tuple(qa.slerp(qb, w))


# ==== reel composition ====================================================================================================
def compose(P):
    rig = P.rig
    starts, f = [], 0
    for lab, fn, t0, bl, hold in SEGMENTS:
        starts.append(f); f += bl + hold
    N = f
    carry = [Vector()] * len(SEGMENTS)

    def evaluate(i, k):
        lab, fn, t0, bl, hold = SEGMENTS[i]
        P.begin()
        if carry[i].length > 1e-9:
            rig.pose.bones["root"].location = carry[i]; P.touched.add("root")
            bpy.context.view_layer.update()
        fn(P, t0 + k / FPS)
        bpy.context.view_layer.update()
        vals = {b: basis(P.pb[b]) for b in P.touched}
        feet = {sd: (rig.matrix_world @ P.pb[f"foot_ik.{sd}"].matrix).copy() for sd in "LR"}   # world: the root blends too
        return vals, feet

    # the root the hero keeps after the walk: where the walk's root is at the end of the next blend
    for i in range(1, len(SEGMENTS)):
        prev = SEGMENTS[i - 1]
        if prev[0] == "walk":
            k_end = prev[3] + prev[4] + SEGMENTS[i][3]
            P.begin(); prev[1](P, prev[2] + k_end / FPS); bpy.context.view_layer.update()
            c = Vector(P.pb["root"].location)
            for j in range(i, len(SEGMENTS)):
                carry[j] = c.copy()
    rec, labels, lifts = {}, [], []
    for i, (lab, fn, t0, bl, hold) in enumerate(SEGMENTS):
        for k in range(bl + hold):
            fr = starts[i] + k
            vb, fb = evaluate(i, k)
            if i > 0 and k < bl:
                pl, pfn, pt0, pbl, phold = SEGMENTS[i - 1]
                va, fa = evaluate(i - 1, pbl + phold + k)
                u = (k + 1) / (bl + 1)
                w = smooth(u)
                ws = {"L": smooth(u / 0.65), "R": smooth((u - 0.35) / 0.65)}       # left foot steps first
                P.begin()
                ident = ((0.0, 0.0, 0.0), (1.0, 0.0, 0.0, 0.0))
                names = set(va) | set(vb)
                step = {sd: (fa[sd].translation.xy - fb[sd].translation.xy).length > 0.015 for sd in "LR"}
                for b in names:
                    a_ = va.get(b, ident); b_ = vb.get(b, ident)
                    ww = w
                    if b.startswith(LEG_BONES) and b[-2:] in (".L", ".R"):
                        sd = b[-1]                                        # lift first, travel while up, then land
                        ww = smooth((ws[sd] - 0.2) / 0.6) if step[sd] else ws[sd]
                    pb = P.pb[b]; pb.rotation_mode = "QUATERNION"
                    pb.location = AL.lerp(a_[0], b_[0], ww)
                    pb.rotation_quaternion = qslerp(a_[1], b_[1], ww)
                    P.touched.add(b)
                bpy.context.view_layer.update()
                for sd in "LR":                     # feet blend in the world (planted stays planted); a moving one steps
                    A_, B_ = fa[sd], fb[sd]
                    d = (A_.translation.xy - B_.translation.xy).length
                    wx = smooth((ws[sd] - 0.2) / 0.6) if step[sd] else ws[sd]
                    qa, qb = A_.to_quaternion(), B_.to_quaternion()
                    if qa.dot(qb) < 0:
                        qb = -qb
                    M = qa.slerp(qb, wx).to_matrix().to_4x4()
                    M.translation = A_.translation.lerp(B_.translation, wx)
                    if step[sd]:
                        h = max(0.35, min(1.0, d / 0.15)) * 0.08 * P.s * math.sin(math.pi * ws[sd])
                        M.translation.z += h
                        lifts.append(round(h, 3))
                    P._set(P.pb[f"foot_ik.{sd}"], M)
                P.legfix()
                bpy.context.view_layer.update()
                vb = {b: basis(P.pb[b]) for b in P.touched}
            for b, v in vb.items():
                rec.setdefault(b, {})[fr] = v
            labels.append(lab)
    return N, rec, labels, starts, lifts


def release_frames(starts):
    """reel frames (0-based) at which an arrow leaves the string"""
    rel = [starts[3] + 1]                                                   # bow_release snaps on its first frames
    for i in range(ARROWS):
        rel.append(starts[4] + int(round((i * CYC + 0.79) * FPS)))
    return rel


def polish(N, rec, labels, rels):
    """overlapping action (time offsets down the chain) and the settle after each release, as a layer on the reel"""
    ident = ((0.0, 0.0, 0.0), (1.0, 0.0, 0.0, 0.0))
    loco = [1.0 if l in LOCO else 0.0 for l in labels]
    for i in range(N):                                                      # fade the loco-only offsets out over 8 f
        if loco[i] == 0.0 and i > 0:
            back = [j for j in range(max(0, i - 8), i) if labels[j] in LOCO]
            if back:
                loco[i] = max(0.0, 1 - (i - back[-1]) / 8)
    lag = {"chest": (1, None), "neck": (1, None), "head": (2, None),
           "shoulder.L": (1, loco), "shoulder.R": (1, loco), "forearm_fk.L": (1, loco), "forearm_fk.R": (1, loco),
           "hand_fk.L": (2, loco), "hand_fk.R": (2, loco)}
    for b, (d, mask) in lag.items():
        if b not in rec:
            continue
        src = [rec[b].get(f, ident) for f in range(N)]
        for f in range(N):
            m = 1.0 if mask is None else mask[f]
            if m <= 0:
                continue
            g = max(0, f - d)
            rec[b][f] = (AL.lerp(src[f][0], src[g][0], m), qslerp(src[f][1], src[g][1], m))
    # settle: (degrees, local axis, frequency Hz, decay s, delay frames)
    settle = {"chest": (2.2, (1, 0, 0), 3.0, 0.16, 0), "upper_arm_fk.L": (1.8, (1, 0, 0), 3.6, 0.14, 0),
              "head": (1.2, (1, 0, 0), 3.0, 0.16, 1), "hips": (0.8, (0, 0, 1), 2.5, 0.2, 0)}
    for b, (amp, ax, hz, tau, dl) in settle.items():
        for f in range(N):
            a = 0.0
            for r in rels:
                dt = (f - r - dl) / FPS
                if dt > 0:
                    a += amp * math.exp(-dt / tau) * math.sin(2 * math.pi * hz * dt)
            if abs(a) > 1e-4:
                loc, q = rec.setdefault(b, {}).get(f, ident)
                rec[b][f] = (loc, tuple(Quaternion(q) @ Quaternion(ax, math.radians(a))))
    return lag, settle


# ==== bow with a bowstring (secondary) ===================================================================================
def make_bow(P):
    s = P.s
    wood = bpy.data.materials.new("bow_wood"); wood.use_nodes = True
    bs = wood.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.16, 0.07, 0.025, 1); bs.inputs["Roughness"].default_value = 0.5
    gold = bpy.data.materials.new("bow_gold"); gold.use_nodes = True
    bg = gold.node_tree.nodes["Principled BSDF"]
    bg.inputs["Base Color"].default_value = (0.9, 0.7, 0.3, 1); bg.inputs["Metallic"].default_value = 0.9
    bg.inputs["Roughness"].default_value = 0.3
    bpy.ops.curve.primitive_bezier_curve_add(location=(0, 0, 0))
    c = bpy.context.object
    sp = c.data.splines[0]; sp.bezier_points.add(1)
    for bp, p in zip(sp.bezier_points, [(0, -0.17, -0.85), (0, 0, 0), (0, -0.17, 0.85)]):   # belly toward the target
        bp.co = Vector(p) * s; bp.handle_left_type = bp.handle_right_type = "AUTO"
    c.data.bevel_depth = 0.017 * s; c.data.bevel_resolution = 2; c.data.materials.append(wood)
    bpy.ops.object.convert(target="MESH"); bow = bpy.context.object; bow.name = "ARJUNA_bow_demo"
    AL.attach_props(P, {"bow": (bow, "L")})
    tips = (Vector((0, -0.17, 0.85)) * s, Vector((0, -0.17, -0.85)) * s)
    strings = []
    for nm in ("ARJUNA_bowstring_upper", "ARJUNA_bowstring_lower"):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.0045 * s, depth=1.0, vertices=6, location=(0, 0, 0.5))
        o = bpy.context.object; o.name = nm
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)   # origin at the tip end
        o.data.materials.append(gold)
        o.parent = bow; o.matrix_parent_inverse = Matrix.Identity(4); o.rotation_mode = "QUATERNION"
        strings.append(o)
    return bow, strings, tips


def string_engaged(labels, starts, f):
    lab = labels[f]
    t = (f - starts[[s[0] for s in SEGMENTS].index(lab)]) / FPS
    if lab == "bow_draw":
        return t >= 0.40
    if lab == "bow_release":
        return t < 1 / FPS
    if lab == "bow_rapid_fire":
        i = min(int(t / CYC), ARROWS - 1); u = t - i * CYC
        return 0.46 <= u < 0.79
    return False


def key_string(strings, tips, N0, f, nock):
    for o, T in zip(strings, tips):
        v = nock - T
        o.location = T
        o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(v.normalized())
        o.scale = (1, 1, v.length)
        for p in ("location", "rotation_quaternion", "scale"):
            o.keyframe_insert(p, frame=f)


# ==== main ===============================================================================================================
def main():
    args = sys.argv[1:]
    t_start = time.time()
    src, superseded = pick_source()
    OUT.mkdir(parents=True, exist_ok=True); TMP.mkdir(parents=True, exist_ok=True)
    common.load(src)
    sc = bpy.context.scene
    sc.render.fps = FPS; sc.render.fps_base = 1
    rig = bpy.data.objects[f"{ASSET}_rig"]
    meshes = [o for o in bpy.data.objects if o.type == "MESH" and (o.parent == rig or o.find_armature() == rig)]
    head = bpy.data.objects.get(f"{ASSET}_head")
    saved = []
    for o in meshes:
        for m in o.modifiers:
            if m.show_viewport:
                saved.append(m); m.show_viewport = False
    if rig.animation_data:
        rig.animation_data.action = None
    P = AL.Poser(rig, head)
    P.kb = None                                    # body only: face shape keys belong to the face thread
    print(f"source {src}  height {P.H:.3f}  scale {P.s:.3f}", flush=True)
    bow, strings, tips = make_bow(P)
    tips_rest_mid = (tips[0] + tips[1]) / 2

    # 1) the library clips themselves, one Action each (category_move), with the library's own checks
    lib = {}
    tb = time.time()
    for c in ("idle_battle_ready", "walk", "bow_draw", "bow_release", "bow_rapid_fire"):
        spec = AL.CLIPS[c]
        n, r, fx, chk = AL.bake_clip(P, c, spec)
        act, slot, _, nk = AL.build_action(P, f"{spec[0]}_{c}", n, r, {}, spec[2], spec[3])
        lib[c] = dict(action=act.name, frames=n, keys=nk, foot_slide_max_mps=round(chk["slide"], 3),
                      slide_frames=chk["slide_frames"], overstretch=chk["overstretch"], hand_in_body=chk["hand_in_body"])
        print(f"  clip {act.name:32s} {n:3d} f  slide {chk['slide']:.3f} m/s", flush=True)
    t_lib = time.time() - tb

    # 2) the reel: crossfaded segments, then the polish layer
    tb = time.time()
    N, rec, labels, starts, lifts = compose(P)
    rels = release_frames(starts)
    lag, settle = polish(N, rec, labels, rels)
    reel, slot, _, nk = AL.build_action(P, "demo_arjuna_reel", N, rec, {}, False, None)
    rig.animation_data_create()
    rig.animation_data.action = reel
    rig.animation_data.action_slot = slot
    sc.frame_start, sc.frame_end = 1, N
    t_reel = time.time() - tb
    print(f"reel {N} f ({N / FPS:.2f} s), {nk} keys, built in {t_reel:.1f} s; releases at {[r + 1 for r in rels]}", flush=True)

    # 3) play the reel back: measure feet, record the camera path and the string's nock point
    P.begin()
    rig.animation_data.action = reel; rig.animation_data.action_slot = slot
    chk = dict(slide=0.0, slide_frames=0, ground=0.0, hand_in_body=0, overstretch=0)
    prev, drift, sec_slide = {}, {"L": 0.0, "R": 0.0}, {}
    spine, nocks, slide_at = [], [], []
    last_nock, rel_from, released_at = None, None, None
    engaged_since = None
    dg = bpy.context.evaluated_depsgraph_get()
    for f in range(N):
        sc.frame_set(f + 1)
        before = dict(prev)
        s0 = chk["slide"]; n0 = chk["slide_frames"]
        AL._measure(P, chk, prev, f)
        if chk["slide_frames"] > n0:
            slide_at.append(f + 1)
        for sd in "LR":
            if sd in before:
                b0, b1 = before[sd], prev[sd]
                if b1.z < P.L[sd]["ball_z"] + 0.006 * P.s and b0.z < P.L[sd]["ball_z"] + 0.006 * P.s:
                    drift[sd] += (b1.xy - b0.xy).length
        sec_slide[labels[f]] = max(sec_slide.get(labels[f], 0.0), chk["slide"] if chk["slide"] > s0 else 0.0)
        spine.append(P.wp("DEF-spine").copy())
        Mb = bow.evaluated_get(dg).matrix_world
        hand = Mb.inverted() @ ((P.wp("f_middle.02.R") + P.wp("f_index.02.R")) / 2)
        if string_engaged(labels, starts, f):
            engaged_since = f if engaged_since is None else engaged_since
            e = min(1.0, (f - engaged_since + 1) / 3)
            nock = tips_rest_mid.lerp(hand, e)
            last_nock = nock; released_at = None
        else:
            if engaged_since is not None:
                released_at, rel_from = f, last_nock
            engaged_since = None
            nock = tips_rest_mid.copy()
            if released_at is not None:
                dt = (f - released_at + 1) / FPS
                nock = tips_rest_mid - (rel_from - tips_rest_mid) * 0.3 * math.exp(-dt / 0.12) * math.cos(2 * math.pi * 7 * dt)
        nocks.append(nock)
        key_string(strings, tips, tips_rest_mid, f + 1, nock)
    report_feet = dict(foot_slide_max_mps=round(chk["slide"], 3), slide_frames_over_0_25mps=chk["slide_frames"],
                       planted_drift_mm={k: round(v * 1000, 1) for k, v in drift.items()}, frames_over_0_25mps=slide_at,
                       slide_max_by_section_mps={k: round(v, 3) for k, v in sec_slide.items()},
                       toe_below_rest_m=round(chk["ground"], 3), leg_overstretch_frames=chk["overstretch"],
                       hand_in_body_frames=chk["hand_in_body"])
    print("feet", report_feet, flush=True)
    for m in saved:
        m.show_viewport = True

    # 4) stage: 3 lights, ground, tracked camera
    common.studio_scene(target_height=P.H, size=480, samples=8)
    sc.render.resolution_x, sc.render.resolution_y = 480, 640
    sc.render.threads_mode = "FIXED"; sc.render.threads = 1
    sc.render.use_persistent_data = True
    sc.cycles.samples = 8; sc.cycles.use_denoising = True
    for o in meshes:
        for m in o.modifiers:
            if m.type == "SUBSURF":
                m.show_render = False
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
    g = bpy.context.object; g.name = "DEMO_ground"
    gm = bpy.data.materials.new("demo_ground"); gm.use_nodes = True
    gb = gm.node_tree.nodes["Principled BSDF"]
    gb.inputs["Base Color"].default_value = (0.36, 0.33, 0.3, 1); gb.inputs["Roughness"].default_value = 0.85
    g.data.materials.append(gm)
    cd = bpy.data.cameras.new("demo_cam"); cd.lens = 45
    cam = bpy.data.objects.new("demo_cam", cd); sc.collection.objects.link(cam); sc.camera = cam
    off = Vector((2.2, -3.0, 0.5)).normalized() * 4.4 * P.s
    for f in range(N):
        win = spine[max(0, f - 12): f + 13]
        c = sum(win, Vector()) / len(win)
        tgt = Vector((c.x, c.y, 0.56 * P.H))
        cam.location = tgt + off
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("location", frame=f + 1); cam.keyframe_insert("rotation_euler", frame=f + 1)
    sc.frame_set(1)
    # lights follow the hero (key, fill, rim from common.studio_scene): parent them to a mover on the camera's track
    mover = bpy.data.objects.new("demo_light_rig", None); sc.collection.objects.link(mover)
    for o in bpy.data.objects:
        if o.type == "LIGHT":
            o.parent = mover
    for f in range(N):
        win = spine[max(0, f - 12): f + 13]
        c = sum(win, Vector()) / len(win)
        mover.location = (c.x, c.y, 0); mover.keyframe_insert("location", frame=f + 1)

    blend = OUT / f"{ASSET}_demo.blend"
    if blend.exists():
        blend.unlink()
    bpy.ops.wm.save_as_mainfile(filepath=str(blend), compress=True)
    print("saved", blend, flush=True)

    rep = dict(asset=ASSET, source=str(src), superseded=superseded, rig=rig.name, rig_type="Rigify (IK legs, FK arms)",
               hero_height_m=round(P.H, 3), fps=FPS, reel_frames=N, reel_seconds=round(N / FPS, 2),
               segments=[dict(label=s[0], start=starts[i] + 1, blend_in=s[3], frames=s[3] + s[4]) for i, s in enumerate(SEGMENTS)],
               release_frames=[r + 1 for r in rels], library_actions=lib, reel_action=reel.name, reel_keys=nk,
               polish=dict(overlap_frames={k: v[0] for k, v in lag.items()}, settle_deg={k: v[0] for k, v in settle.items()}),
               secondary="bowstring (2 segments) follows the string fingers while drawn, damped 7 Hz vibration after release",
               blend_step_max_lift_m=max(lifts) if lifts else 0.0, feet=report_feet, blend=str(blend),
               bake_seconds=dict(library=round(t_lib, 1), reel=round(t_reel, 1)))

    rep["total_seconds"] = round(time.time() - t_start, 1)
    (OUT / f"{ASSET}_demo.json").write_text(json.dumps(rep, indent=2))
    print(json.dumps(rep, indent=2), flush=True)


def seg_starts():
    starts, f = [], 0
    for lab, fn, t0, bl, hold in SEGMENTS:
        starts.append(f); f += bl + hold
    return starts, f


def render_demo(step=2, test=False):
    """render the saved demo blend on twos (step 2) at 480x640, one thread, and encode the mp4 with the overlay"""
    starts, N = seg_starts()
    jp = OUT / f"{ASSET}_demo.json"
    rep = json.loads(jp.read_text())
    bpy.ops.wm.open_mainfile(filepath=str(OUT / f"{ASSET}_demo.blend"))
    sc = bpy.context.scene
    sc.render.threads_mode = "FIXED"; sc.render.threads = 1
    sc.render.use_persistent_data = True
    fdir = TMP / "frames"
    if fdir.exists():
        shutil.rmtree(fdir)
    fdir.mkdir(parents=True)
    frames = list(range(1, N + 1, step))
    if test:
        frames = [starts[2] + 30]
    tr = time.time()
    for i, f in enumerate(frames):
        sc.frame_set(f)
        sc.render.filepath = str(fdir / f"{i:04d}.png")
        bpy.ops.render.render(write_still=True)
        print(f"  frame {f} done, {time.time() - tr:.0f} s", flush=True)
    rep["render_seconds"] = round(time.time() - tr, 1)
    rep["rendered_frames"] = len(frames); rep["render_step"] = step; rep["playback_fps"] = FPS / step
    if not test:
        key_f = starts[2] + 36                                              # bow_draw at full anchor (0-based)
        ki = min(range(len(frames)), key=lambda j: abs(frames[j] - (key_f + 1)))
        shutil.copy(fdir / f"{ki:04d}.png", OUT / f"{ASSET}_key.png")
        rep["key_png"] = str(OUT / f"{ASSET}_key.png"); rep["key_frame"] = frames[ki]
        font = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        vf = [f"drawtext=fontfile={font}:text='{ASSET}':x=16:y=14:fontsize=30:fontcolor=white:borderw=2:bordercolor=black@0.6"]
        for i, (lab, *_r) in enumerate(SEGMENTS):
            t0 = starts[i] / FPS; t1 = (starts[i + 1] if i + 1 < len(SEGMENTS) else N) / FPS
            vf.append(f"drawtext=fontfile={font}:text='{lab}':x=16:y=h-40:fontsize=20:fontcolor=white@0.9:"
                      f"borderw=2:bordercolor=black@0.6:enable='between(t,{t0:.3f},{t1:.3f})'")
        mp4 = OUT / f"{ASSET}_demo.mp4"
        subprocess.run(["/usr/bin/ffmpeg", "-y", "-loglevel", "error", "-framerate", f"{FPS / step:g}",
                        "-i", str(fdir / "%04d.png"), "-vf", ",".join(vf), "-c:v", "libx264", "-pix_fmt", "yuv420p",
                        "-crf", "20", str(mp4)], check=True)
        rep["mp4"] = str(mp4)
    jp.write_text(json.dumps(rep, indent=2))
    print(json.dumps({k: rep.get(k) for k in ("render_seconds", "rendered_frames", "mp4", "key_png")}), flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--render-only" not in a:
        main()
    if "--no-render" not in a:
        step = int(a[a.index("--step") + 1]) if "--step" in a else 2
        render_demo(step, "--test" in a)
