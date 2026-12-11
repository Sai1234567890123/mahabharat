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
  session_report.json / .md     every move's status and acceptance checks in one table
Options added in round 2: --phase-filter, --root-yaw, --foot-ik off|key|ik, --fingers, --deform-only (see README).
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
    W = X[:, [rc.IDX["left_wrist"], rc.IDX["right_wrist"]]]          # phone jitter alone moves a raw wrist ~0.4 m/s:
    W, _ = rc.reject_outliers(W, fs=fs)                              # judge the settling on cleaned, smoothed wrists
    W, _ = rc.fill_gaps(W, max_gap=10 ** 9, method="linear")
    Ws = np.full_like(X, np.nan); Ws[:, [rc.IDX["left_wrist"], rc.IDX["right_wrist"]]] = rc.smooth(W, fs, cutoff=4.0)
    v = fio.wrist_speed(Ws, fs)
    i = int(math.ceil(c)) + int(0.1 * fs)
    need = int(settle_s * fs)
    while i + need < len(X):
        if np.all(v[i:i + need] < settle_speed):
            return i, float(c)
        i += 1
    return int(math.ceil(c)) + int(0.25 * fs), float(c)


def process_take(raw, move, skel: rc.HeroSkeleton, fs=CAPTURE_FPS, out_fps=PROJECT_FPS, take=None, max_gap=12,
                 mirror=None, units="auto", up="auto", cutoff=None, foot_lock=None, phase_filter=True):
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
    # 2. clean: outliers, gaps, long gaps bridged, smoothing. The take is cleaned with up to 0.5 s of the capture
    # around it (the clap side included) so the filters have real data at the cut instead of edge transients.
    pre = min(s0, int(0.5 * fs)); post = min(len(X) - e0, int(0.5 * fs))
    X = X[s0 - pre:e0 + post]
    core = slice(pre, len(X) - post)
    X, substituted = rc.substitute_missing(X, skel)
    jit_raw = rc.jitter_rms(X[core])
    X, bad = rc.reject_outliers(X, fs=fs)
    nan_before = ~np.isfinite(X).all(-1)
    X, filled = rc.fill_gaps(X, max_gap=max_gap, method="cubic")
    long_left = ~np.isfinite(X).all(-1)
    long_runs = []
    for j in range(33):
        for s, e in rc._runs(long_left[core, j]):
            long_runs.append({"landmark": rc.MP33[j], "start": int(s), "frames": int(e - s)})
    if long_left.any():
        X, _ = rc.fill_gaps(X, max_gap=10 ** 9, method="linear")
    cut = cutoff or hints.get("cutoff_hz", 6.0)
    X_s = rc.smooth(X, fs, cutoff=cut)
    # 3. handedness (decided on the take itself, applied to the filled and the smoothed tracks)
    if mirror is None:
        mirror = take.get("mirror")
    if mirror is None and move["id"] in mm.ARCHERY:
        mirror = mm.draw_hand(X_s[core]) == "L"
    if mirror:
        X_s = rc.mirror(X_s); X = rc.mirror(X)
    # per-phase cutoffs: lower in holds, higher around releases and impacts (moves_map.filter_schedule)
    sched = []
    if phase_filter and cutoff is None:
        sched = [(s + pre, e + pre, c, n) for s, e, c, n in mm.filter_schedule(move, X_s[core], fs)]
        if sched:
            X_s, cut_curve = rc.smooth_phased(X, fs, cut, [x[:3] for x in sched])
    X_s = X_s[core]
    smoothing = f"butterworth 2nd order {cut} Hz zero-phase" + (" (scipy)" if rc.HAVE_SCIPY else " (numpy)")
    if sched:
        smoothing += "; per phase: " + ", ".join(f"{n} {c:g} Hz" for _, _, c, n in sched[:12])
    rep["clean"] = {"outliers_rejected": int(bad[core].sum()), "gap_frames": int(nan_before[core].sum()),
                    "gap_pct": round(100 * float(nan_before[core].mean()), 3), "gaps_filled_pct":
                    round(100 * float(filled[core].sum() / max(nan_before[core].sum(), 1)), 2), "long_gaps": long_runs[:20],
                    "long_gap_count": len(long_runs), "substituted_landmarks": substituted, "smoothing": smoothing,
                    "filter_phases": [{"what": n, "frames": [int(s - pre), int(e - pre)], "cutoff_hz": c}
                                      for s, e, c, n in sched],
                    "jitter_rms_mm_raw": round(jit_raw, 3), "jitter_rms_mm_clean": round(rc.jitter_rms(X_s), 3)}
    rep["bone_length_cv_pct"] = {k: round(v, 2) for k, v in rc.bone_length_cv(X_s).items()}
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
    fk = mm.finger_keys(move, X_out, out_fps)
    fingers = mm.finger_track(fk, len(X_out))
    rep["fingers"] = {side: [[int(f), p if isinstance(p, str) else "curl"] for f, p in k] for side, k in fk.items()}
    rep["frames_out"] = int(len(X_out))
    rep["duration_s"] = round((len(X_out) - 1) / out_fps, 3)
    rep["status"] = "pass" if rep["checks_passed"] == rep["checks_total"] and not long_runs and not substituted else (
        "warn" if rep["checks_passed"] >= rep["checks_total"] - 1 else "fail")
    return {"X": Xh, "X_out": X_out, "Q": Q, "hip_offset": hip, "report": rep, "fingers": fingers,
            "finger_keys_summary": rep["fingers"]}


def captured_payload(result, move, hero, fps):
    """the JSON the generated moves_captured.py plays: world swing quaternions in the hero frame, per frame"""
    Q = result["Q"]
    return {"move": move["id"], "folder": move["folder"], "hero": hero, "fps": fps,
            "frames": int(result["report"]["frames_out"]),
            "note": "bones: R_pose(bone) = Q @ R_rest(bone) in the hero frame (front -Y, his left +X, Z up); aim: unit segment directions for anim_lib.Hero.aim (no twist)",
            "fingers": move.get("hints", {}).get("fingers", {}),
            "hip_offset": np.round(result["hip_offset"], 5).tolist(),
            "finger_deg": {b: np.round(v, 1).tolist() for b, v in result.get("fingers", {}).items()},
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
    fd = d.get("finger_deg")
    if fd:                                                   # keyed grip / draw / release poses (degrees about X)
        f = min(max(t * fps, 0.0), d["frames"] - 1.0); i = int(f); j = min(i + 1, d["frames"] - 1); u = f - i
        for name, v in fd.items():
            if name in h.pb and (not bones or name in bones):
                pb = h.pb[name]; pb.rotation_mode = "QUATERNION"
                pb.rotation_quaternion = Quaternion((1, 0, 0), math.radians(v[i] + (v[j] - v[i]) * u))
                h.touched.add(name)
        bpy.context.view_layer.update()
    else:
        for side, curl in d.get("fingers", {}).items():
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
        hn = (hcn - wr).normalized()
        lat = (P(f"{s}_index") - P(f"{s}_pinky")); lat = lat - hn * lat.dot(hn); lat.normalize()
        for i, fn in enumerate(("f_index", "f_middle", "f_ring", "f_pinky")):   # Rigify finger names, 3 joints each
            h0 = hcn + lat * (0.027 - 0.018 * i)
            for k, ln in zip(("01", "02", "03"), (0.045, 0.028, 0.022)):
                t0 = h0 + hn * ln
                add(f"{fn}.{k}.{S}", h0, t0, f"hand_fk.{S}" if k == "01" else f"{fn}.{int(k) - 1:02d}.{S}", k != "01")
                h0 = t0
        h0 = wr + hn * 0.025 + lat * 0.025; td = (hn + lat).normalized()
        for k, ln in zip(("01", "02", "03"), (0.04, 0.032, 0.026)):
            add(f"thumb.{k}.{S}", h0, h0 + td * ln, f"hand_fk.{S}" if k == "01" else f"thumb.{int(k) - 1:02d}.{S}", k != "01")
            h0 = h0 + td * ln
        hp, kn, an, toe = P(f"{s}_hip"), P(f"{s}_knee"), P(f"{s}_ankle"), P(f"{s}_foot_index")
        fb = an + (toe - an) * 0.55
        add(f"thigh_fk.{S}", hp, kn, "hips")
        add(f"shin_fk.{S}", kn, an, f"thigh_fk.{S}", True)
        add(f"foot_fk.{S}", an, fb, f"shin_fk.{S}", True)
        add(f"toe_fk.{S}", fb, toe, f"foot_fk.{S}", True)
        add(f"foot_ik.{S}", an, an + Vector((0, 0.15, 0)), "root")
    bpy.ops.object.mode_set(mode="OBJECT")
    for b in arm.bones:
        b.use_deform = not b.name.startswith("foot_ik")             # IK controls, like Rigify's, are not skin bones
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
            r = 0.008 if b.name.startswith(("f_", "thumb")) else 0.025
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


def _m4(R, t=(0.0, 0.0, 0.0)):
    from mathutils import Matrix
    M = Matrix([list(map(float, r)) + [0.0] for r in R] + [[0.0, 0.0, 0.0, 1.0]])
    M.translation = tuple(map(float, t))
    return M


def bake_action(rig, result, action_name, root_motion="in_place", start_frame=1, verify=True, root_yaw=False,
                foot_ik="off", fingers=None):
    """key the FK bones of rig from result['Q'] (and torso/root location) into a new action; returns stats.
    root_yaw (with root motion): the hips' heading goes on the root bone's rotation too, the torso keeps the rest
       (bones are set in armature space, so every FK bone's world rotation is unchanged).
    foot_ik: off | key | ik. key: after the FK pose of each frame, the Rigify leg IK controls (foot_ik.L/R, and the
       pole thigh_ik_target.L/R where the rig has one) are keyed onto the FK foot, held still through each planted
       run (contacts from the take), so switching the leg to IK gives the same legs with locked feet. ik: the same,
       and the legs are switched to IK (IK_FK 0, pole_vector 1).
    fingers: {bone: (F,) degrees} from moves_map.finger_track(), keyed as a rotation about each finger bone's X."""
    bpy = _bpy()
    from mathutils import Quaternion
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
    yaw = rc.root_yaw(result["X_out"]) if (use_root and root_yaw) else np.zeros(F)
    root_rest = rig.data.bones["root"].matrix_local.copy() if "root" in pb else None
    for b in bones + (["root"] if use_root else []):
        pb[b].rotation_mode = "QUATERNION"
    fbones = [n for n in (fingers or {}) if n in pb]
    for n in fbones:
        pb[n].rotation_mode = "QUATERNION"
    worst = 0.0
    t0 = time.time()
    for side in "LR":
        for p in (f"upper_arm_parent.{side}", f"thigh_parent.{side}"):
            if p in pb and "IK_FK" in pb[p].keys():
                pb[p].keyframe_insert('["IK_FK"]', frame=start_frame)
    ik_sides = [S for S in "LR" if foot_ik != "off" and f"foot_ik.{S}" in pb and f"foot_fk.{S}" in pb]
    ik_targets = {S: [] for S in ik_sides}
    pole_pos = {S: [] for S in ik_sides}
    for f in range(F):
        for b in bones:
            pb[b].rotation_quaternion = (1, 0, 0, 0); pb[b].location = (0, 0, 0)
        if use_root:
            Rz = rc.quat_to_mat(np.array([math.cos(math.radians(yaw[f]) / 2), 0, 0, math.sin(math.radians(yaw[f]) / 2)]))
            pb["root"].matrix = _m4(Rz, (float(hip[f, 0]), float(hip[f, 1]), 0.0)) @ root_rest
        for lvl in levels:
            bpy.context.view_layer.update()
            for b in lvl:
                M0 = pb[b].matrix.copy()
                R = Q[b][f] @ rest[b]
                M = _m4(R)
                if b == "torso":
                    M.translation = tuple(torso_rest + hip[f])
                else:
                    M.translation = M0.translation
                pb[b].matrix = M
        for n in fbones:
            pb[n].rotation_quaternion = Quaternion((1, 0, 0), math.radians(float(fingers[n][f])))
        bpy.context.view_layer.update()
        if verify:
            for b in bones:
                got = np.array(pb[b].matrix.to_3x3())
                want = Q[b][f] @ rest[b]
                ang = float(rc.rot_angle(got.T @ want))
                worst = max(worst, ang)
        for S in ik_sides:                                           # where the IK controls must be for this FK pose
            fk = pb[f"foot_fk.{S}"]
            ik_targets[S].append(fk.matrix @ rig.data.bones[f"foot_fk.{S}"].matrix_local.inverted()
                                 @ rig.data.bones[f"foot_ik.{S}"].matrix_local)
            th, sh = pb.get(f"thigh_fk.{S}"), pb.get(f"shin_fk.{S}")
            if th is not None and sh is not None:
                knee = sh.head; mid = (th.head + fk.head) * 0.5
                d = knee - mid
                pole_pos[S].append(knee + (d.normalized() if d.length > 1e-6 else d) * 0.45)
        fr = start_frame + f
        for b in bones:
            pb[b].keyframe_insert("rotation_quaternion", frame=fr)
        for n in fbones:
            pb[n].keyframe_insert("rotation_quaternion", frame=fr)
        if "torso" in pb:
            pb["torso"].keyframe_insert("location", frame=fr)
        if use_root:
            pb["root"].keyframe_insert("location", frame=fr)
            if root_yaw:
                pb["root"].keyframe_insert("rotation_quaternion", frame=fr)
    out = {"action": act.name, "frame_start": start_frame, "frame_end": start_frame + F - 1, "bones_keyed": bones,
           "bake_fidelity_deg_max": round(worst, 4), "bake_seconds": round(time.time() - t0, 2)}
    if use_root and root_yaw:
        out["root_yaw_deg_range"] = [round(float(yaw.min()), 2), round(float(yaw.max()), 2)]
    if fbones:
        out["fingers"] = {"bones": len(fbones), "keys": result.get("finger_keys_summary")}
    if ik_sides:
        out["foot_ik"] = _key_foot_ik(rig, result, ik_targets, pole_pos, start_frame, foot_ik)
    return out


def _key_foot_ik(rig, result, targets, poles, start_frame, mode):
    """key the leg IK controls onto the FK feet, held through planted runs; returns stats"""
    bpy = _bpy()
    pb = rig.pose.bones
    sc = bpy.context.scene
    fps = result["report"]["project_fps"]
    X = result["X_out"]
    floor = float(np.nanpercentile(rc.foot_heights(X), 2.0))
    stats = {"mode": mode}
    held = {}
    for S, T in targets.items():
        con = rc.detect_contacts(X, fps, S, floor_z=floor, min_frames=max(2, int(0.1 * fps)))
        T = [m.copy() for m in T]
        for s, e in rc._runs(con):
            anchor = T[s + min(1, e - s - 1)].copy()                   # where the foot settled
            for i in range(s, e):
                T[i] = anchor.copy()
        held[S] = (con, T)
        stats[S] = {"planted_pct": round(100 * float(con.mean()), 1), "planted_runs": len(rc._runs(con))}
    for S in targets:
        pb[f"foot_ik.{S}"].rotation_mode = "QUATERNION"
        par = pb.get(f"thigh_parent.{S}")
        if par is not None and mode == "ik":
            if "IK_FK" in par.keys():
                par["IK_FK"] = 0.0; par.keyframe_insert('["IK_FK"]', frame=start_frame)
            if "pole_vector" in par.keys():
                par["pole_vector"] = type(par["pole_vector"])(1); par.keyframe_insert('["pole_vector"]', frame=start_frame)
    for f in range(len(X)):
        fr = start_frame + f
        sc.frame_set(fr)                                               # the root (and its motion) of this frame
        for S, (con, T) in held.items():
            ik = pb[f"foot_ik.{S}"]
            ik.matrix = T[f]
            pole = pb.get(f"thigh_ik_target.{S}")
            if pole is not None and poles[S]:
                M = pole.matrix.copy(); M.translation = poles[S][f]; pole.matrix = M
            bpy.context.view_layer.update()
            ik.keyframe_insert("location", frame=fr); ik.keyframe_insert("rotation_quaternion", frame=fr)
            if pole is not None and poles[S]:
                pole.keyframe_insert("location", frame=fr)
    return stats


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


def _fmt(v):
    if v is None:
        return "-"
    if isinstance(v, float):
        return f"{v:.3g}" if abs(v) < 100 else f"{v:.0f}"
    return str(v)


def session_report(summary, reports, hero=None, rig_name=None, blend=None):
    """one dict for the whole session: per move the status, every acceptance check with its value, and the numbers a
    person looks at first (length, jitter, gaps, foot slide, bake fidelity, export, camera sync)"""
    by = {r["folder"]: r for r in reports}
    moves = []
    for s in summary:
        r = by.get(s["move"])
        if r is None:
            moves.append({"folder": s["move"], "status": s["status"], "note": s.get("note")})
            continue
        feet = r.get("feet", {})
        cams = r.get("cameras", {}).get("offsets") or []
        moves.append({
            "folder": r["folder"], "move": r["move"], "status": r["status"],
            "checks_passed": r["checks_passed"], "checks_total": r["checks_total"],
            "checks": [{k: c.get(k) for k in ("id", "value", "op", "target", "passed")} for c in r["checks"]],
            "duration_s": r["duration_s"], "frames_out": r["frames_out"], "mirrored": r["mirrored"],
            "clap_s": r["sync"]["clap_s"], "gap_pct": r["clean"]["gap_pct"],
            "outliers": r["clean"]["outliers_rejected"], "jitter_mm": [r["clean"]["jitter_rms_mm_raw"],
                                                                     r["clean"]["jitter_rms_mm_clean"]],
            "filter_phases": len(r["clean"].get("filter_phases", [])),
            "foot_slide_cm_after": max([v.get("slide_max_cm_after", 0.0) for v in feet.values()] or [0.0]),
            "bake_fidelity_deg": r.get("bake", {}).get("bake_fidelity_deg_max"),
            "root_motion": r.get("bake", {}).get("root_motion"),
            "root_yaw_deg": r.get("bake", {}).get("root_yaw_deg_range"),
            "foot_ik": r.get("bake", {}).get("foot_ik"),
            "fingers": r.get("bake", {}).get("fingers"),
            "export_passed": r.get("export", {}).get("passed"),
            "camera_offsets_frames": [o["offset_frames"] for o in cams[1:]]})
    counts = {k: sum(m["status"] == k for m in moves) for k in ("pass", "warn", "fail", "missing")}
    return {"hero": hero, "rig": rig_name, "blend": blend, "moves": moves, "counts": counts,
            "all_checks_passed": sum(m.get("checks_passed", 0) for m in moves),
            "all_checks_total": sum(m.get("checks_total", 0) for m in moves)}


def session_markdown(sr):
    c = sr["counts"]
    L = [f"# Session report: {sr['hero'] or ''} ({sr['rig'] or 'no rig'})", "",
         f"{c['pass']} pass, {c['warn']} warn, {c['fail']} fail, {c['missing']} missing; "
         f"acceptance checks {sr['all_checks_passed']}/{sr['all_checks_total']}.", "",
         "| Move | Status | Checks | Seconds | Jitter mm (raw > clean) | Gaps % | Foot slide cm | Bake deg | Export | Cam offset (frames) |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for m in sr["moves"]:
        if "checks" not in m:
            L.append(f"| {m['folder']} | {m['status']} | - | - | - | - | - | - | - | - |")
            continue
        exp = {True: "ok", False: "FAIL", None: "-"}[m["export_passed"]]
        L.append(f"| {m['folder']} | {m['status']} | {m['checks_passed']}/{m['checks_total']} | {_fmt(m['duration_s'])} | "
                 f"{_fmt(m['jitter_mm'][0])} > {_fmt(m['jitter_mm'][1])} | {_fmt(m['gap_pct'])} | "
                 f"{_fmt(m['foot_slide_cm_after'])} | {_fmt(m['bake_fidelity_deg'])} | {exp} | "
                 f"{', '.join(_fmt(o) for o in m['camera_offsets_frames']) or '-'} |")
    L += ["", "## Acceptance checks", "", "| Move | Check | Value | Want | |", "|---|---|---|---|---|"]
    for m in sr["moves"]:
        for ch in m.get("checks", []):
            t = ch["target"]
            want = f"{t[0]} to {t[1]}" if isinstance(t, list) else f"{ch['op']} {t}"
            L.append(f"| {m['folder']} | {ch['id']} | {_fmt(ch['value'])} | {want} | {'ok' if ch['passed'] else 'FAIL'} |")
    return "\n".join(L) + "\n"


def write_session_report(out, summary, reports, **kw):
    """session_report.json and session_report.md in the output folder"""
    sr = session_report(summary, reports, **kw)
    out = pathlib.Path(out)
    (out / "session_report.json").write_text(json.dumps(sr, indent=1))
    (out / "session_report.md").write_text(session_markdown(sr))
    return sr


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
    ap.add_argument("--root-yaw", default="auto", choices=["auto", "yes", "no"],
                    help="with root motion, also put the hips' heading on the root bone (auto: yes when root motion is on)")
    ap.add_argument("--foot-ik", default="off", choices=["off", "key", "ik"],
                    help="key the leg IK controls onto the FK feet, held on planted frames (key), and switch legs to IK (ik)")
    ap.add_argument("--fingers", default="on", choices=["on", "off"],
                    help="key bow-grip / draw / release / palm finger poses from the move's phases")
    ap.add_argument("--phase-filter", default="on", choices=["on", "off"],
                    help="per-phase smoothing from moves_map (lower cutoff in holds, higher at releases/impacts)")
    ap.add_argument("--no-blender", action="store_true", help="numpy only: reports and captured JSON, no .blend")
    ap.add_argument("--export", action="store_true",
                    help="also write exports/<action>.fbx and .glb for UE 5.8 and check them (export_validator.py)")
    ap.add_argument("--deform-only", action="store_true",
                    help="with --export: export a copy with only the DEF- bones (and the root) re-parented to each other, "
                         "baked from the rig (clean UE skeleton, no MCH-/ORG- helpers)")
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
    summary, payloads, reports = [], [], []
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
                           max_gap=a.max_gap, mirror=mirror, units=a.units, up=a.up,
                           phase_filter=a.phase_filter == "on")
        rep = res["report"]; rep["source"] = str(f); rep["hero"] = a.hero
        f2 = fio.find_2d_file(folder)
        if f2 is not None:                                           # per-phone 2-D tracks: are the phones in sync?
            try:
                offs = fio.camera_offsets(fio.load_2d(f2), a.capture_fps)
                rep["cameras"] = {"file": str(f2), "offsets": offs,
                                  "ffmpeg_trim": fio.ffmpeg_trim_hint(offs, a.capture_fps)}
            except Exception as e:                                   # a damaged 2-D file never stops the batch
                rep["cameras"] = {"file": str(f2), "error": str(e)}
        if rig is not None:
            rm = mv["hints"].get("root_motion", "in_place") if a.root_motion == "hint" else a.root_motion
            ry = (rm == "root") if a.root_yaw == "auto" else a.root_yaw == "yes"
            rep["bake"] = bake_action(rig, res, f"MOV_{mv['folder']}", root_motion=rm, root_yaw=ry, foot_ik=a.foot_ik,
                                      fingers=res["fingers"] if a.fingers == "on" else None)
            rep["bake"]["root_motion"] = rm
            if a.export:
                import export_validator as ev
                hip = res["hip_offset"]
                travel = float(np.linalg.norm(hip[:, :2].max(0) - hip[:, :2].min(0))) if rm == "root" else None
                chk = ev.export_and_validate(rig, rep["bake"]["action"], out / "exports", fps=a.fps,
                                             height=skel.height, root_travel=travel, deform_only=a.deform_only)
                rep["export"] = {"passed": chk["passed"], "fbx": chk["export"]["fbx"], "glb": chk["export"]["glb"],
                                 "failed": [c["id"] for part in ("fbx", "glb") for c in chk[part]["checks"] if not c["passed"]],
                                 "bones": len(chk["export"]["bones"]), "deform_only": chk.get("deform_only")}
                if not chk["passed"] and rep["status"] == "pass":
                    rep["status"] = "warn"
        payloads.append(captured_payload(res, mv, a.hero, a.fps))
        (out / "reports" / f"{mv['folder']}.json").write_text(json.dumps(rep, indent=1))
        reports.append(rep)
        summary.append({"move": mv["folder"], "status": rep["status"], "checks": f"{rep['checks_passed']}/{rep['checks_total']}",
                        "jitter_mm": [rep["clean"]["jitter_rms_mm_raw"], rep["clean"]["jitter_rms_mm_clean"]],
                        "gap_pct": rep["clean"]["gap_pct"], "seconds": rep["duration_s"]})
        print(f"{mv['folder']}: {rep['status']} checks {rep['checks_passed']}/{rep['checks_total']}", flush=True)
    if payloads:
        write_generated(out, payloads)
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    write_session_report(out, summary, reports, hero=a.hero, rig_name=rig.name if rig is not None else None,
                         blend=a.blend)
    if rig is not None and payloads and a.save_blend:
        bpy = _bpy()
        if rig.animation_data:
            rig.animation_data.action = None
        bpy.ops.wm.save_as_mainfile(filepath=str((out / f"{a.hero}_moves_captured.blend").resolve()), copy=True)
    return summary


if __name__ == "__main__":
    main()
