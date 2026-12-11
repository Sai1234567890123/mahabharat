"""FreeMoCap takes of the 10 teaser battle moves -> baked actions on a Rigify hero -> generated moves-library code.

  blender -b --python retarget_freemocap_10moves.py -- --clips DIR --hero arjuna --moves all --out DIR [--blend FILE]
  python3 retarget_freemocap_10moves.py --clips DIR --hero arjuna --moves all --out DIR        (bpy as a module)
  python3 retarget_freemocap_10moves.py --clips DIR --moves all --out DIR --no-blender       (numpy only: reports)

DIR holds one folder per move (move01_salute/, move02_full_draw/, ... see moves_map.py), each a FreeMoCap session
(output_data/mediapipe_body_3d_xyz.npy or .csv). An optional take.json in a move folder overrides the trim and
handedness: {"start_s": 1.2, "end_s": 6.0, "mirror": false, "notes": "take 2"}.

Per move this writes to --out:
  reports/<folder>.json     quality report (sync, gaps, jitter, bone lengths, foot slide, acceptance checks, bake)
  captured/<folder>.json    per-frame bone rotations (hero frame) + hip offset at the project fps
  moves_captured.py         one function per move, h-and-t style like moves.py, playing captured/<folder>.json
  <hero>_moves_captured.blend   the hero rig with one action per move (MOV_<folder>, e.g. MOV_move02_full_draw)
moves.py itself is never edited: a person copies a passing move into the library by hand.

Without --blend a stand-in armature with the Rigify FK bone names (torso, chest, neck, head, upper_arm_fk.L,
forearm_fk.L, hand_fk.L, thigh_fk.L, shin_fk.L, foot_fk.L, ...) is built from the hero skeleton, so the pipeline and
its tests run without the 75 MB hero files. With --blend (studio/cast/<hero>/model/rig/<hero>_hero_v4.blend) only the
<HERO>_rig object is loaded; its DEF bones give the hero's real segment lengths.
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import numpy as np

import freemocap_io as fio
import moves_map as mm
import retarget_core as rc

PROJECT_FPS = 24          # teaser renders and layout cameras run at 24 fps (shot_a06_volley_v3_look.py)
CAPTURE_FPS = 60          # sai's phones, NEXT_TASKS


# ============================================================================================================================
# numpy pipeline (no bpy)
# ============================================================================================================================
def trim_after_clap(X, fs, settle_speed=0.35, settle_s=0.2, search_s=5.0):
    """(start frame, clap frame) - the take starts once the hands have left the clap and slowed down; (0, None) when no
    clap was found"""
    c, _ = fio.clap_frame(X, fs, search_s=search_s)
    if c is None:
        return 0, None
    v = fio.wrist_speed(X, fs)
    i = int(math.ceil(c)) + int(0.1 * fs)
    need = int(settle_s * fs)
    while i + need < len(X):
        if np.all(v[i:i + need] < settle_speed):
            return i, float(c)
        i += 1
    return int(math.ceil(c)) + int(0.25 * fs), float(c)


def process_take(raw, move, skel: rc.HeroSkeleton, fs=CAPTURE_FPS, out_fps=PROJECT_FPS, take=None, max_gap=12,
                 mirror=None, units="auto", up="auto", cutoff=None, foot_lock=None):
    """clean and retarget one take in numpy. raw: (F, 33, 3) as FreeMoCap wrote it. Returns a dict with the hero-frame
    landmarks at the capture fps ('X'), at the project fps ('X_out'), the bone rotations at the project fps ('Q'),
    the hip offset ('hip_offset') and the report."""
    take = take or {}
    hints = move.get("hints", {})
    rep = {"move": move["id"], "folder": move["folder"], "description": move["description"], "shots": move["shots"],
           "capture_fps": fs, "project_fps": out_fps, "frames_raw": int(len(raw))}
    raw = np.asarray(raw, float)
    rep["nan_fraction_raw"] = round(float(np.isnan(raw).any(-1).mean()), 4)
    X, info = fio.to_hero_frame(raw, units=units, up=up)
    rep["frame"] = info
    # 1. sync clap and trim
    if "start_s" in take:
        s0, clap = int(round(take["start_s"] * fs)), None
    else:
        s0, clap = trim_after_clap(X, fs)
    e0 = int(round(take["end_s"] * fs)) if "end_s" in take else len(X)
    rep["sync"] = {"clap_frame": clap, "clap_s": None if clap is None else round(clap / fs, 3),
                   "trim_start_frame": int(s0), "trim_end_frame": int(e0)}
    X = X[s0:e0]
    # 2. clean: outliers, gaps, long gaps bridged, smoothing
    X, substituted = rc.substitute_missing(X, skel)
    jit_raw = rc.jitter_rms(X)
    X, bad = rc.reject_outliers(X, fs=fs)
    nan_before = ~np.isfinite(X).all(-1)
    X, filled = rc.fill_gaps(X, max_gap=max_gap, method="cubic")
    long_left = ~np.isfinite(X).all(-1)
    long_runs = []
    for j in range(33):
        for s, e in rc._runs(long_left[:, j]):
            long_runs.append({"landmark": rc.MP33[j], "start": int(s), "frames": int(e - s)})
    if long_left.any():
        X, _ = rc.fill_gaps(X, max_gap=10 ** 9, method="linear")
    cut = cutoff or hints.get("cutoff_hz", 6.0)
    X_s = rc.smooth(X, fs, cutoff=cut)
    rep["clean"] = {"outliers_rejected": int(bad.sum()), "gap_frames": int(nan_before.sum()),
                    "gap_pct": round(100 * float(nan_before.mean()), 3), "gaps_filled_pct":
                    round(100 * float(filled.sum() / max(nan_before.sum(), 1)), 2), "long_gaps": long_runs[:20],
                    "long_gap_count": len(long_runs), "substituted_landmarks": substituted, "smoothing": f"butterworth 2nd order {cut} Hz zero-phase"
                    + (" (scipy)" if rc.HAVE_SCIPY else " (numpy)"),
                    "jitter_rms_mm_raw": round(jit_raw, 3), "jitter_rms_mm_clean": round(rc.jitter_rms(X_s), 3)}
    rep["bone_length_cv_pct"] = {k: round(v, 2) for k, v in rc.bone_length_cv(X_s).items()}
    # 3. handedness
    if mirror is None:
        mirror = take.get("mirror")
    if mirror is None and move["id"] in mm.ARCHERY:
        mirror = mm.draw_hand(X_s) == "L"
    if mirror:
        X_s = rc.mirror(X_s)
    rep["mirrored"] = bool(mirror)
    # 4. hero proportions, floor, contacts, foot lock
    X_s, _ = rc.floor_align(X_s)
    Xh, root_scale = rc.normalize_bone_lengths(X_s, skel)
    Xh, shift = rc.floor_align(Xh, floor_z=0.0)
    rep["root_scale"] = round(root_scale, 4)
    Xc = X_s.copy(); Xc[..., 2] += shift                              # performer proportions, same floor
    anchors = {}
    for side, ref in hints.get("anchors", []):
        Xh, w = rc.anchor_ik(Xh, Xc, side, ref)
        anchors[f"{side}:{ref}"] = {"frames_pct": round(100 * float((w > 0.5).mean()), 1)}
    rep["anchors"] = anchors
    lock = foot_lock or hints.get("foot_lock", "detect")
    feet = {}
    for side in "LR":
        con = rc.detect_contacts(Xh, fs, side)
        before = rc.foot_slide(Xh, con, side)
        if lock in ("both", "detect") and con.any():
            Xh = rc.foot_lock(Xh, con, side)
        after = rc.foot_slide(Xh, con, side)
        feet[side] = {"contact_pct": round(100 * float(con.mean()), 1), "contact_runs": len(rc._runs(con)),
                      "slide_max_cm_before": round(100 * before[0], 2), "slide_max_cm_after": round(100 * after[0], 2)}
    rep["feet"] = feet
    rep["plants"] = mm.plant_report(move, Xh, fs)
    # 5. acceptance checks (capture fps, hero proportions)
    checks, phases = mm.evaluate_checks(move, Xh, fs)
    rep["checks"] = checks
    rep["phases"] = phases
    rep["checks_passed"] = sum(c["passed"] for c in checks)
    rep["checks_total"] = len(checks)
    # 6. project fps, rotations
    X_out = rc.resample(Xh, fs, out_fps)
    X_out[..., 2] += skel.floor                                    # feet rest where the rig's feet rest
    Q = rc.bone_rotations(X_out, skel)
    hip = rc.point(X_out, "hip_c") - skel.p("hip_c")
    err = {}
    for b, (pa, _) in rc.BONE_MAP.items():
        a0 = rc._vec(skel.rest[None], pa)[0]; a1 = rc._vec(X_out, pa)
        got = (Q[b] @ rc._unit(a0))
        err[b] = round(float(np.degrees(np.arccos(np.clip((got * rc._unit(a1)).sum(1), -1, 1))).max()), 4)
    rep["retarget_primary_error_deg_max"] = err
    rep["frames_out"] = int(len(X_out))
    rep["duration_s"] = round((len(X_out) - 1) / out_fps, 3)
    rep["status"] = "pass" if rep["checks_passed"] == rep["checks_total"] and not long_runs and not substituted else (
        "warn" if rep["checks_passed"] >= rep["checks_total"] - 1 else "fail")
    return {"X": Xh, "X_out": X_out, "Q": Q, "hip_offset": hip, "report": rep}


def captured_payload(result, move, hero, fps):
    """the JSON the generated moves_captured.py plays: world swing quaternions in the hero frame, per frame"""
    Q = result["Q"]
    return {"move": move["id"], "folder": move["folder"], "hero": hero, "fps": fps,
            "frames": int(result["report"]["frames_out"]),
            "note": "bones: R_pose(bone) = Q @ R_rest(bone) in the hero frame (front -Y, his left +X, Z up); aim: unit segment directions for anim_lib.Hero.aim (no twist)",
            "fingers": move.get("hints", {}).get("fingers", {}),
            "hip_offset": np.round(result["hip_offset"], 5).tolist(),
            "bones": {b: np.round(rc.mat_to_quat(Q[b]), 5).tolist() for b in rc.BONES},
            "aim": {b: np.round(v, 4).tolist() for b, v in rc.aim_directions(result["X_out"]).items()}}


GENERATED_HEAD = '''"""GENERATED by studio/tools/moves_automation/retarget_freemocap_10moves.py - do not edit by hand; re-run it.

Captured battle moves (FreeMoCap, retargeted). Each function works like the ones in moves.py: call it once per
frame after h.reset() and before h.key_all(frame), with t in seconds from the start of the move.
The data is in captured/<folder>.json next to this file. Hero frame: front -Y, his left +X, up +Z.
"""
import json, math, pathlib
import bpy
from mathutils import Quaternion, Matrix, Vector

DATA = pathlib.Path(__file__).resolve().parent / "captured"
_cache = {}


def _load(folder):
    if folder not in _cache:
        _cache[folder] = json.loads((DATA / f"{folder}.json").read_text())
    return _cache[folder]


def _sample(keys, t, fps):
    f = min(max(t * fps, 0.0), len(keys) - 1.0)
    i = int(math.floor(f)); j = min(i + 1, len(keys) - 1); u = f - i
    return Quaternion(keys[i]).slerp(Quaternion(keys[j]), u)


def play(h, folder, t, bones=None, root=True):
    """pose hero h at time t from a captured move (all FK bones, or only `bones`); returns the move's length in s"""
    d = _load(folder)
    fps = d["fps"]
    for side in "LR":
        for p in (f"upper_arm_parent.{side}", f"thigh_parent.{side}"):
            if p in h.pb and "IK_FK" in h.pb[p].keys():
                h.pb[p]["IK_FK"] = 1.0
    Rm = h.rig.matrix_world.to_3x3()
    if root and "torso" in h.pb:
        f = min(max(t * fps, 0.0), d["frames"] - 1.0); i = int(f); j = min(i + 1, d["frames"] - 1); u = f - i
        off = [a + (b - a) * u for a, b in zip(d["hip_offset"][i], d["hip_offset"][j])]
        h.move("torso", off)
    order = ["torso", "chest", "thigh_fk.L", "thigh_fk.R", "neck", "upper_arm_fk.L", "upper_arm_fk.R", "shin_fk.L",
             "shin_fk.R", "head", "forearm_fk.L", "forearm_fk.R", "foot_fk.L", "foot_fk.R", "hand_fk.L", "hand_fk.R"]
    for name in order:
        if name not in d["bones"] or name not in h.pb or (bones and name not in bones):
            continue
        q = _sample(d["bones"][name], t, fps)
        pb = h.pb[name]
        keep_loc = pb.location.copy()
        pb.rotation_mode = "QUATERNION"; pb.rotation_quaternion = (1, 0, 0, 0)
        bpy.context.view_layer.update()
        h.touched.add(name)
        M0 = h.rig.matrix_world @ pb.matrix
        rest = h.rig.data.bones[name].matrix_local.to_3x3()
        R = Rm @ q.to_matrix() @ rest
        M = R.to_4x4(); M.translation = M0.translation
        h._set(pb, M)
    fg = d.get("fingers", {})
    for side, curl in fg.items():
        h.fingers(side, curl)
    return (d["frames"] - 1) / fps
'''


def write_generated(out_dir, payloads):
    """moves_captured.py with one function per move (named after the folder), playing captured/<folder>.json"""
    out_dir = pathlib.Path(out_dir)
    (out_dir / "captured").mkdir(parents=True, exist_ok=True)
    lines = [GENERATED_HEAD]
    for p in payloads:
        (out_dir / "captured" / f"{p['folder']}.json").write_text(json.dumps(p, separators=(",", ":")))
        fn = p["folder"]
        mv = mm.get(p["move"])
        dur = (p["frames"] - 1) / p["fps"]
        lines.append(f'''

def {fn}(h, t):
    """{mv["description"]} ({", ".join(mv["shots"])}; captured, {dur:.2f} s at {p["fps"]} fps, hero {p["hero"]})"""
    return play(h, "{fn}", t)
''')
    path = out_dir / "moves_captured.py"
    path.write_text("".join(lines))
    return path


# ============================================================================================================================
# Blender layer (bpy imported lazily)
# ============================================================================================================================
def _bpy():
    import bpy                                                       # noqa: F401
    return bpy


def build_standin_rig(skel: rc.HeroSkeleton, name="STANDIN_rig", with_mesh=True):
    """an armature with the Rigify FK control names, placed on the hero skeleton, every bone deforming, plus a small
    box per bone skinned to it (so FBX/GLB exports carry a skin). Front -Y like the heroes."""
    bpy = _bpy()
    from mathutils import Vector
    arm = bpy.data.armatures.new(name)
    rig = bpy.data.objects.new(name, arm)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    for o in bpy.context.view_layer.objects:
        o.select_set(o is rig)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.edit_bones
    P = lambda n: Vector(skel.p(n))
    hc, sc, ec = P("hip_c"), P("sh_c"), P("ear_c")

    def add(n, h, t, parent=None, connect=False):
        b = eb.new(n); b.head = h; b.tail = t
        if parent:
            b.parent = eb[parent]; b.use_connect = connect
        return b
    add("root", Vector((0, 0, 0)), Vector((0, 0.5, 0)))
    torso_h = hc + Vector((0, 0, 0.065))
    add("torso", torso_h, torso_h + Vector((0, 0.2, 0)), "root")
    add("hips", hc + Vector((0, 0, 0.2)), hc + Vector((0, 0.09, 0.2)), "torso")
    chest_h = hc + (sc - hc) * 0.45
    add("chest", chest_h, chest_h + Vector((0, 0.12, 0)), "torso")
    neck_h = Vector((0, 0, sc.z + 0.015)); head_b = Vector((0, ec.y - 0.01, ec.z - 0.12))
    add("neck", neck_h, head_b, "chest")
    add("head", head_b, head_b + Vector((0, 0, 0.35)), "neck", True)
    for S, s in (("L", "left"), ("R", "right")):
        sh, el, wr = P(f"{s}_shoulder"), P(f"{s}_elbow"), P(f"{s}_wrist")
        hcn = P(f"hand_{S.lower()}")
        add(f"shoulder.{S}", Vector((0.03 * (1 if S == "L" else -1), 0, sh.z + 0.04)), sh, "chest")
        add(f"upper_arm_fk.{S}", sh, el, f"shoulder.{S}", True)
        add(f"forearm_fk.{S}", el, wr, f"upper_arm_fk.{S}", True)
        add(f"hand_fk.{S}", wr, hcn, f"forearm_fk.{S}", True)
        add(f"f_middle.01.{S}", hcn, hcn + (hcn - wr).normalized() * 0.04, f"hand_fk.{S}", True)
        hp, kn, an, toe = P(f"{s}_hip"), P(f"{s}_knee"), P(f"{s}_ankle"), P(f"{s}_foot_index")
        fb = an + (toe - an) * 0.55
        add(f"thigh_fk.{S}", hp, kn, "hips")
        add(f"shin_fk.{S}", kn, an, f"thigh_fk.{S}", True)
        add(f"foot_fk.{S}", an, fb, f"shin_fk.{S}", True)
        add(f"toe_fk.{S}", fb, toe, f"foot_fk.{S}", True)
        add(f"foot_ik.{S}", an, an + Vector((0, 0.15, 0)), "root")
    bpy.ops.object.mode_set(mode="OBJECT")
    for b in arm.bones:
        b.use_deform = True
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
    if with_mesh:
        verts, faces, groups = [], [], []
        for b in arm.bones:
            if b.name in ("root",) or b.name.startswith("foot_ik"):
                continue
            h, t = b.head_local, b.tail_local
            y = (t - h); L = y.length
            if L < 1e-6:
                continue
            y = y / L
            x = y.orthogonal().normalized(); z = y.cross(x)
            r = 0.025
            base = len(verts)
            for a in (0, L):
                for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    verts.append(h + y * a + x * r * sx + z * r * sz)
            faces += [(base + i, base + j, base + 4 + j, base + 4 + i) for i, j in ((0, 1), (1, 2), (2, 3), (3, 0))]
            faces += [(base + 3, base + 2, base + 1, base), (base + 4, base + 5, base + 6, base + 7)]
            groups.append((b.name, range(base, base + 8)))
        me = bpy.data.meshes.new(name.replace("_rig", "_body"))
        me.from_pydata([tuple(v) for v in verts], [], faces)
        body = bpy.data.objects.new(name.replace("_rig", "_body"), me)
        bpy.context.scene.collection.objects.link(body)
        for gname, idx in groups:
            vg = body.vertex_groups.new(name=gname); vg.add(list(idx), 1.0, "REPLACE")
        body.modifiers.new("Armature", "ARMATURE").object = rig
        body.parent = rig
    bpy.context.view_layer.update()
    return rig


def load_hero_rig(blend, hero):
    """only the <HERO>_rig object from a hero .blend (no meshes: fast updates while baking)"""
    bpy = _bpy()
    tag = hero.upper()
    path = str(pathlib.Path(blend).resolve())
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith(tag + "_rig")]
    rig = next(o for o in dst.objects if o is not None and o.type == "ARMATURE")
    bpy.context.scene.collection.objects.link(rig)
    rig.location = (0, 0, 0); rig.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()
    return rig


def skeleton_from_rig(rig, hero):
    """hero rest landmarks from a Rigify rig's DEF bones (falls back to the default where a bone is missing)"""
    B = rig.data.bones
    def h(n):
        return tuple(B[n].head_local) if n in B else None
    def t(n):
        return tuple(B[n].tail_local) if n in B else None
    j = {}
    for S, s in (("L", "left"), ("R", "right")):
        for key, val in ((f"{s}_shoulder", h(f"DEF-upper_arm.{S}")), (f"{s}_elbow", h(f"DEF-forearm.{S}")),
                         (f"{s}_wrist", h(f"DEF-hand.{S}")), (f"{s}_index", h(f"DEF-f_index.01.{S}")),
                         (f"{s}_pinky", h(f"DEF-f_pinky.01.{S}")), (f"{s}_thumb", t(f"DEF-thumb.02.{S}")),
                         (f"{s}_hip", h(f"DEF-thigh.{S}")), (f"{s}_knee", h(f"DEF-shin.{S}")),
                         (f"{s}_ankle", h(f"DEF-foot.{S}")), (f"{s}_foot_index", t(f"DEF-toe.{S}"))):
            if val is not None:
                j[key] = val
        if f"{s}_ankle" in j:
            a = j[f"{s}_ankle"]; j[f"{s}_heel"] = (a[0], a[1] + 0.03, 0.015)
    sk = rc.HeroSkeleton.from_joints(hero, j)
    if "DEF-spine.006" in B:
        sk.crown_z = float(B["DEF-spine.006"].tail_local[2])
    if "DEF-spine.006" in B:                                         # face points ride on the head bone
        base_def = np.array([0.0, -0.01, 1.504]) * (sk.rest[rc.IDX["left_shoulder"], 2] / 1.319)
        off = np.array(B["DEF-spine.006"].head_local) - base_def
        for n in rc.FACE_POINTS:
            sk.rest[rc.IDX[n]] = sk.rest[rc.IDX[n]] + off * np.array([1, 1, 1])
    return sk


def bake_action(rig, result, action_name, root_motion="in_place", start_frame=1, verify=True):
    """key the FK bones of rig from result['Q'] (and torso/root location) into a new action; returns stats"""
    bpy = _bpy()
    from mathutils import Matrix
    Q, hip = result["Q"], result["hip_offset"]
    F = len(hip)
    pb = rig.pose.bones
    for side in "LR":
        for p in (f"upper_arm_parent.{side}", f"thigh_parent.{side}"):
            if p in pb and "IK_FK" in pb[p].keys():
                pb[p]["IK_FK"] = 1.0
    if action_name in bpy.data.actions:
        bpy.data.actions.remove(bpy.data.actions[action_name])
    act = bpy.data.actions.new(action_name)
    act.use_fake_user = True
    rig.animation_data_create()
    rig.animation_data.action = act
    levels = [[b for b in lvl if b in pb] for lvl in rc.BONE_LEVELS]
    bones = [b for lvl in levels for b in lvl]
    rest = {b: np.array(rig.data.bones[b].matrix_local.to_3x3()) for b in bones}
    torso_rest = np.array(rig.data.bones["torso"].head_local) if "torso" in pb else None
    use_root = root_motion == "root" and "root" in pb
    for b in bones + (["root"] if use_root else []):
        pb[b].rotation_mode = "QUATERNION"
    worst = 0.0
    t0 = time.time()
    for side in "LR":
        for p in (f"upper_arm_parent.{side}", f"thigh_parent.{side}"):
            if p in pb and "IK_FK" in pb[p].keys():
                pb[p].keyframe_insert('["IK_FK"]', frame=start_frame)
    for f in range(F):
        for b in bones:
            pb[b].rotation_quaternion = (1, 0, 0, 0); pb[b].location = (0, 0, 0)
        if use_root:
            pb["root"].location = (float(hip[f, 0]), float(hip[f, 1]), 0.0)
        for lvl in levels:
            bpy.context.view_layer.update()
            for b in lvl:
                M0 = pb[b].matrix.copy()
                R = Q[b][f] @ rest[b]
                M = Matrix([list(r) + [0.0] for r in R] + [[0.0, 0.0, 0.0, 1.0]])
                if b == "torso":
                    M.translation = tuple(torso_rest + hip[f])
                else:
                    M.translation = M0.translation
                pb[b].matrix = M
        bpy.context.view_layer.update()
        if verify:
            for b in bones:
                got = np.array(pb[b].matrix.to_3x3())
                want = Q[b][f] @ rest[b]
                ang = float(rc.rot_angle(got.T @ want))
                worst = max(worst, ang)
        fr = start_frame + f
        for b in bones:
            pb[b].keyframe_insert("rotation_quaternion", frame=fr)
        if "torso" in pb:
            pb["torso"].keyframe_insert("location", frame=fr)
        if use_root:
            pb["root"].keyframe_insert("location", frame=fr)
    return {"action": act.name, "frame_start": start_frame, "frame_end": start_frame + F - 1, "bones_keyed": bones,
            "bake_fidelity_deg_max": round(worst, 4), "bake_seconds": round(time.time() - t0, 2)}


def action_fcurves(act):
    """all F-curves of an action (Blender 4.4+ layered actions and older flat ones)"""
    try:
        from bpy_extras import anim_utils
        out = []
        for slot in act.slots:
            cb = anim_utils.action_get_channelbag_for_slot(act, slot)
            if cb is not None:
                out += list(cb.fcurves)
        if out:
            return out
    except Exception:
        pass
    return list(getattr(act, "fcurves", []))


def setup_scene(fps):
    bpy = _bpy()
    sc = bpy.context.scene
    sc.render.fps = int(fps); sc.render.fps_base = 1.0
    return sc


# ============================================================================================================================
# CLI
# ============================================================================================================================
def parse(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--clips", required=True, help="folder with move01_salute/, move02_full_draw/, ...")
    ap.add_argument("--hero", default="arjuna")
    ap.add_argument("--blend", default=None, help="hero rig .blend (default: a stand-in rig with Rigify FK names)")
    ap.add_argument("--moves", default="all", help="all, or ids/folders/numbers: 2,5 or move02_full_draw")
    ap.add_argument("--out", required=True)
    ap.add_argument("--fps", type=float, default=PROJECT_FPS, help="project fps of the baked actions (24)")
    ap.add_argument("--capture-fps", type=float, default=CAPTURE_FPS)
    ap.add_argument("--max-gap", type=int, default=12, help="longest NaN run (frames) filled by spline")
    ap.add_argument("--units", default="auto", choices=["auto", "mm", "m"])
    ap.add_argument("--up", default="auto", help="auto or an axis of the FreeMoCap data: z, y, -y, ...")
    ap.add_argument("--mirror", default="auto", choices=["auto", "yes", "no"],
                    help="swap left/right (auto: archery takes drawn with the left hand are mirrored)")
    ap.add_argument("--root-motion", default="hint", choices=["hint", "root", "in_place"],
                    help="horizontal travel on the root bone (UE root motion) or on the torso only")
    ap.add_argument("--no-blender", action="store_true", help="numpy only: reports and captured JSON, no .blend")
    ap.add_argument("--export", action="store_true",
                    help="also write exports/<action>.fbx and .glb for UE 5.8 and check them (export_validator.py)")
    ap.add_argument("--save-blend", action="store_true", default=True)
    return ap.parse_args(argv)


def main(argv=None):
    if argv is None:
        argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    a = parse(argv)
    out = pathlib.Path(a.out); (out / "reports").mkdir(parents=True, exist_ok=True)
    moves = mm.select(a.moves)
    rig = None
    skel = rc.HeroSkeleton(a.hero)
    if not a.no_blender:
        bpy = _bpy()
        bpy.ops.wm.read_factory_settings(use_empty=True)
        setup_scene(a.fps)
        if a.blend:
            rig = load_hero_rig(a.blend, a.hero)
            skel = skeleton_from_rig(rig, a.hero)
        else:
            rig = build_standin_rig(skel, f"{a.hero.upper()}_rig")
    summary, payloads = [], []
    for mv in moves:
        folder = mm.find_move_folder(a.clips, mv)
        if folder is None:
            summary.append({"move": mv["folder"], "status": "missing", "note": f"no {mv['folder']}/ under {a.clips}"})
            continue
        f = fio.find_body_file(folder)
        if f is None:
            summary.append({"move": mv["folder"], "status": "missing", "note": f"no FreeMoCap body file in {folder}"})
            continue
        take = json.loads((folder / "take.json").read_text()) if (folder / "take.json").exists() else {}
        mirror = {"auto": None, "yes": True, "no": False}[a.mirror]
        res = process_take(fio.load_body_3d(f), mv, skel, fs=a.capture_fps, out_fps=a.fps, take=take,
                           max_gap=a.max_gap, mirror=mirror, units=a.units, up=a.up)
        rep = res["report"]; rep["source"] = str(f); rep["hero"] = a.hero
        if rig is not None:
            rm = mv["hints"].get("root_motion", "in_place") if a.root_motion == "hint" else a.root_motion
            rep["bake"] = bake_action(rig, res, f"MOV_{mv['folder']}", root_motion=rm)
            rep["bake"]["root_motion"] = rm
            if a.export:
                import export_validator as ev
                hip = res["hip_offset"]
                travel = float(np.linalg.norm(hip[:, :2].max(0) - hip[:, :2].min(0))) if rm == "root" else None
                chk = ev.export_and_validate(rig, rep["bake"]["action"], out / "exports", fps=a.fps,
                                             height=skel.height, root_travel=travel)
                rep["export"] = {"passed": chk["passed"], "fbx": chk["export"]["fbx"], "glb": chk["export"]["glb"],
                                 "failed": [c["id"] for part in ("fbx", "glb") for c in chk[part]["checks"] if not c["passed"]]}
                if not chk["passed"] and rep["status"] == "pass":
                    rep["status"] = "warn"
        payloads.append(captured_payload(res, mv, a.hero, a.fps))
        (out / "reports" / f"{mv['folder']}.json").write_text(json.dumps(rep, indent=1))
        summary.append({"move": mv["folder"], "status": rep["status"], "checks": f"{rep['checks_passed']}/{rep['checks_total']}",
                        "jitter_mm": [rep["clean"]["jitter_rms_mm_raw"], rep["clean"]["jitter_rms_mm_clean"]],
                        "gap_pct": rep["clean"]["gap_pct"], "seconds": rep["duration_s"]})
        print(f"{mv['folder']}: {rep['status']} checks {rep['checks_passed']}/{rep['checks_total']}", flush=True)
    if payloads:
        write_generated(out, payloads)
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    if rig is not None and payloads and a.save_blend:
        bpy = _bpy()
        if rig.animation_data:
            rig.animation_data.action = None
        bpy.ops.wm.save_as_mainfile(filepath=str((out / f"{a.hero}_moves_captured.blend").resolve()), copy=True)
    return summary


if __name__ == "__main__":
    main()
