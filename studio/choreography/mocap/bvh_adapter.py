"""BVH mocap (CMU, Mixamo, Bandai-Namco, ...) -> the FreeMoCap MediaPipe 33-landmark array the moves pipeline reads.

    python3 bvh_adapter.py in.bvh --out D:/moves/mace_overhead [--units auto|m|cm|mm|inch] [--fps 24] [--up auto|y|z]
    python3 bvh_adapter.py retarget D:/moves/mace_overhead --hero bhima --height 1.98 --out-blend D:/out/bhima_mace.blend
            [--blend studio/cast/<hero>/model/rig/<hero>_hero_v4.blend] [--export D:/out/exports]

Convert writes, under --out (a FreeMoCap-like session folder):
  output_data/mediapipe_body_3d_xyz.npy   (frames, 33, 3) float, MILLIMETRES, Z up, MediaPipe pose order
  take.json                               {"start_s": 0, ...} so the pipeline does not look for a sync clap
                                          (a two-handed mace grip would look like one) and does not mirror
  adapter_report.json                     which BVH joint fed which landmark, units, up axis, fps, frames
The repo pipeline (studio/tools/moves_automation, not edited here) then reads it like a phone capture:
  freemocap_io.load_body_3d -> to_hero_frame -> retarget_freemocap_10moves.process_take -> bake_action.
Pass --capture-fps equal to --fps (24 by default) when running the pipeline on these files.

Retarget (needs bpy 5.3) runs that same chain on one converted clip with a generic move entry (no archery checks),
onto the stand-in Rigify-named armature scaled to --height, or onto a hero rig with --blend, and saves the .blend
(action BVH_<clip>); --export also writes FBX + GLB for Unreal 5.8 through export_validator.

BVH conventions used: OFFSET is the joint's rest position in its parent; a joint's local rotation is the product of
its rotation channels in the order they are listed (ZXY listed -> Rz @ Rx @ Ry, the convention of CMU, Mixamo and
Blender's importer); position channels give the joint's translation (they replace the OFFSET, as for every common
root). End Sites become leaf joints named <parent>_End. Rest pose = all channels zero.

Pure stdlib + numpy. Face and hand points (the BVH has no face, and often no fingers) are placed from the head and
hand joints' own rotations, by Arjuna v4's proportions (studio/tools/moves_automation/retarget_core._default_rest).
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import re
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[2]
MOVES = REPO / "studio" / "tools" / "moves_automation"
if str(MOVES) not in sys.path:
    sys.path.insert(0, str(MOVES))

import retarget_core as rc                                   # noqa: E402  (read-only use of the repo pipeline)

MP33 = rc.MP33
IDX = rc.IDX


# ============================================================================================================================
# 1. parse
# ============================================================================================================================
class BVH:
    """names[j], parent[j] (-1 root), offset (J, 3), channels[j] (list of 'Xrotation'...), motion (F, C), frame_time"""

    def __init__(self):
        self.names, self.parent, self.offsets, self.channels = [], [], [], []
        self.motion = None
        self.frame_time = 1 / 30
        self.col = []                                         # first motion column of each joint

    @property
    def fps(self):
        f = 1.0 / self.frame_time                           # 'Frame Time: 0.0333333' means 30 fps, not 30.00003
        return float(round(f)) if abs(f - round(f)) < 0.01 else f

    @property
    def offset(self):
        return np.array(self.offsets, float)

    def index(self, name):
        return self.names.index(name)

    def children(self, j):
        return [k for k, p in enumerate(self.parent) if p == j]


def parse_bvh(text):
    tok = text.replace("{", " { ").replace("}", " } ").split()
    b = BVH()
    i, stack, ncol = 0, [], 0
    if tok[0].upper() != "HIERARCHY":
        raise ValueError("not a BVH file (no HIERARCHY)")
    i = 1
    while i < len(tok):
        t = tok[i]
        u = t.upper()
        if u in ("ROOT", "JOINT"):
            b.names.append(tok[i + 1]); b.parent.append(stack[-1] if stack else -1)
            b.offsets.append([0.0, 0.0, 0.0]); b.channels.append([]); b.col.append(ncol)
            i += 2
        elif u == "END":                                     # End Site
            p = stack[-1]
            b.names.append(b.names[p] + "_End"); b.parent.append(p)
            b.offsets.append([0.0, 0.0, 0.0]); b.channels.append([]); b.col.append(ncol)
            i += 2
        elif t == "{":
            stack.append(len(b.names) - 1); i += 1
        elif t == "}":
            stack.pop(); i += 1
        elif u == "OFFSET":
            b.offsets[stack[-1]] = [float(tok[i + 1]), float(tok[i + 2]), float(tok[i + 3])]; i += 4
        elif u == "CHANNELS":
            n = int(tok[i + 1]); ch = tok[i + 2:i + 2 + n]
            j = stack[-1]
            b.channels[j] = ch; b.col[j] = ncol; ncol += n
            i += 2 + n
        elif u == "MOTION":
            i += 1
            break
        else:
            raise ValueError(f"unexpected token {t!r} in HIERARCHY")
    # MOTION
    nfr = None
    while i < len(tok):
        u = tok[i].upper()
        if u.startswith("FRAMES"):
            nfr = int(tok[i + 1]); i += 2
        elif u == "FRAME" and tok[i + 1].upper().startswith("TIME"):
            b.frame_time = float(tok[i + 2]); i += 3
            break
        else:
            i += 1
    vals = np.array(tok[i:], float)
    if ncol == 0:
        raise ValueError("BVH has no channels")
    nfr = nfr if nfr is not None else len(vals) // ncol
    b.motion = vals[:nfr * ncol].reshape(nfr, ncol)
    return b


def load_bvh(path):
    return parse_bvh(pathlib.Path(path).read_text(errors="replace"))


# ============================================================================================================================
# 2. forward kinematics
# ============================================================================================================================
def _axis_rot(axis, deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a)
    R = np.zeros(a.shape + (3, 3)); o, z = np.ones_like(a), np.zeros_like(a)
    if axis == "X":
        R[...] = np.stack([np.stack([o, z, z], -1), np.stack([z, c, -s], -1), np.stack([z, s, c], -1)], -2)
    elif axis == "Y":
        R[...] = np.stack([np.stack([c, z, s], -1), np.stack([z, o, z], -1), np.stack([-s, z, c], -1)], -2)
    else:
        R[...] = np.stack([np.stack([c, -s, z], -1), np.stack([s, c, z], -1), np.stack([z, z, o], -1)], -2)
    return R


def local_transforms(b: BVH, frames=None):
    """(F, J, 3, 3) local rotations and (F, J, 3) local translations"""
    M = b.motion if frames is None else b.motion[frames]
    F, J = len(M), len(b.names)
    R = np.tile(np.eye(3), (F, J, 1, 1))
    T = np.tile(b.offset, (F, 1, 1))
    for j, ch in enumerate(b.channels):
        pos = {}
        for k, c in enumerate(ch):
            v = M[:, b.col[j] + k]
            ax = c[0].upper()
            if c.lower().endswith("rotation"):
                R[:, j] = R[:, j] @ _axis_rot(ax, v)
            elif c.lower().endswith("position"):
                pos["XYZ".index(ax)] = v
        if len(pos) == 3:
            T[:, j] = np.stack([pos[0], pos[1], pos[2]], -1)
        else:
            for a, v in pos.items():
                T[:, j, a] = v
    return R, T


def forward_kinematics(b: BVH, frames=None):
    """world rotations (F, J, 3, 3) and positions (F, J, 3), in the file's units and axes"""
    R, T = local_transforms(b, frames)
    GR = np.empty_like(R); GP = np.empty_like(T)
    for j, p in enumerate(b.parent):                          # parents come before children in a BVH
        if p < 0:
            GR[:, j], GP[:, j] = R[:, j], T[:, j]
        else:
            GR[:, j] = GR[:, p] @ R[:, j]
            GP[:, j] = GP[:, p] + np.einsum("fij,fj->fi", GR[:, p], T[:, j])
    return GR, GP


def rest_positions(b: BVH):
    P = np.zeros((len(b.names), 3))
    for j, p in enumerate(b.parent):
        P[j] = b.offset[j] + (P[p] if p >= 0 else 0)
    return P


# ============================================================================================================================
# 3. joint names -> roles
# ============================================================================================================================
def norm_name(n):
    n = n.split(":")[-1].split("|")[-1]
    n = re.sub(r"^mixamorig\d*_?", "", n, flags=re.I)
    return re.sub(r"[^a-z0-9]", "", n.lower())


_SIDE = {"L": ("left", "l", "lft"), "R": ("right", "r", "rgt")}
ROLE_NAMES = {
    "upleg": ["upleg", "thigh", "upperleg", "hip", "femur"],
    "leg": ["leg", "shin", "lowerleg", "knee", "calf", "tibia"],
    "foot": ["foot", "ankle"],
    "toe": ["toebase", "toe", "toes", "ball"],
    "clavicle": ["shoulder", "collar", "clavicle"],
    "arm": ["arm", "upperarm", "shldr", "humerus"],
    "forearm": ["forearm", "lowerarm", "elbow"],
    "hand": ["hand", "wrist"],
    "index": ["handindex1", "index1", "indexfinger1", "index"],
    "pinky": ["handpinky1", "pinky1", "little1", "pinky"],
    "thumb": ["handthumb1", "thumb1", "thumb"],
    "middle": ["handmiddle1", "middle1", "fingerbase"],
}
CENTRE_NAMES = {"hips": ["hips", "hip", "pelvis"], "neck": ["neck", "neck1", "neckbase"], "head": ["head"]}
# CMU: LHipJoint is above LeftUpLeg, so 'hip' for a side only counts when nothing better (upleg/thigh) exists


def find_roles(b: BVH):
    """{role: joint index}: hips, neck, head, and per side L/R: upleg, leg, foot, toe, clavicle, arm, forearm, hand,
    index, pinky, thumb, middle (whatever the file has)"""
    nn = [norm_name(n) for n in b.names]
    roles = {}
    for role, cands in CENTRE_NAMES.items():
        for c in cands:
            if c in nn:
                roles[role] = nn.index(c); break
    for S, pre in _SIDE.items():
        for role, cands in ROLE_NAMES.items():
            for c in cands:
                hit = [k for k, n in enumerate(nn) if any(n == p + c for p in pre)]
                if hit:
                    roles[f"{role}.{S}"] = hit[0]; break
    # CMU ASF-style names: LHipJoint (pelvis side), LeftUpLeg; 'hip' must not beat 'upleg'
    for S in "LR":
        k = roles.get(f"upleg.{S}")
        if k is not None and nn[k].endswith("hip"):
            kids = b.children(k)
            if kids and norm_name(b.names[kids[0]]).endswith(("upleg", "thigh", "upperleg")):
                roles[f"upleg.{S}"] = kids[0]
    need = ["hips", "head", "upleg.L", "leg.L", "foot.L", "upleg.R", "leg.R", "foot.R", "arm.L", "forearm.L", "hand.L",
            "arm.R", "forearm.R", "hand.R"]
    missing = [r for r in need if r not in roles]
    if missing:
        raise ValueError(f"BVH joints not recognised for {missing}; joints are {b.names}")
    return roles


def _leaf(b: BVH, j):
    """the deepest joint along the first-child chain from j"""
    while True:
        kids = b.children(j)
        if not kids:
            return j
        j = kids[0]


# ============================================================================================================================
# 4. landmarks
# ============================================================================================================================
UNIT_SCALE = {"m": 1.0, "cm": 0.01, "mm": 0.001, "inch": 0.0254}
AXES = {"x": (1, 0, 0), "-x": (-1, 0, 0), "y": (0, 1, 0), "-y": (0, -1, 0), "z": (0, 0, 1), "-z": (0, 0, -1)}


def _u(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def rest_frame(b: BVH, roles, up="auto"):
    """(up, left, front) unit vectors of the rest pose in the file's axes"""
    P = rest_positions(b)
    left = P[roles["upleg.L"]] - P[roles["upleg.R"]]
    if np.linalg.norm(left) < 1e-9:
        left = P[roles["arm.L"]] - P[roles["arm.R"]]
    left = _u(left)
    if up == "auto":
        v = P[roles["head"]] - 0.5 * (P[roles["foot.L"]] + P[roles["foot.R"]])
        k = int(np.argmax(np.abs(v)))
        upv = np.zeros(3); upv[k] = np.sign(v[k])
    else:
        upv = np.array(AXES[up], float)
    left = _u(left - upv * (left @ upv))
    front = np.cross(left, upv)
    return upv, left, front


def detect_units(b: BVH, roles, upv):
    """'m', 'cm', 'mm' or 'inch': the one that makes the rest skeleton (ankle to head joint) closest to 1.5 m"""
    P = rest_positions(b)
    h = abs(float((P[roles["head"]] - 0.5 * (P[roles["foot.L"]] + P[roles["foot.R"]])) @ upv))
    best = min(UNIT_SCALE, key=lambda u: abs(math.log(max(h * UNIT_SCALE[u], 1e-9) / 1.5)))
    return best, h


def bvh_to_landmarks(b: BVH, up="auto", units="auto"):
    """(F, 33, 3) landmarks in METRES, hero axes (Z up, rest front -Y, his left +X), at the BVH's own fps; and info"""
    roles = find_roles(b)
    upv, left, front = rest_frame(b, roles, up)
    if units == "auto":
        units, h_raw = detect_units(b, roles, upv)
    s = UNIT_SCALE[units]
    GR, GP = forward_kinematics(b)
    F = len(GP)
    L = np.full((F, 33, 3), np.nan)
    J = lambda r: GP[:, roles[r]]                                        # noqa: E731
    Rw = lambda r: GR[:, roles[r]]                                        # noqa: E731
    rot = lambda r, v: np.einsum("fij,j->fi", Rw(r), v)                   # noqa: E731  rest-space vector, posed
    used = {}

    def put(name, val, src):
        L[:, IDX[name]] = val; used[name] = src

    for S, side in (("L", "left"), ("R", "right")):
        put(f"{side}_shoulder", J(f"arm.{S}"), b.names[roles[f"arm.{S}"]])
        put(f"{side}_elbow", J(f"forearm.{S}"), b.names[roles[f"forearm.{S}"]])
        put(f"{side}_wrist", J(f"hand.{S}"), b.names[roles[f"hand.{S}"]])
        put(f"{side}_hip", J(f"upleg.{S}"), b.names[roles[f"upleg.{S}"]])
        put(f"{side}_knee", J(f"leg.{S}"), b.names[roles[f"leg.{S}"]])
        put(f"{side}_ankle", J(f"foot.{S}"), b.names[roles[f"foot.{S}"]])
        # hand: real finger joints when the file has them, else from the hand's rotation (rest: palm down, thumb front)
        w = J(f"hand.{S}")
        fl = np.linalg.norm(J(f"hand.{S}") - J(f"forearm.{S}"), axis=-1)[:, None]
        rest_P = rest_positions(b)
        d0 = _u(rest_P[roles[f"hand.{S}"]] - rest_P[roles[f"forearm.{S}"]])
        fwd = rot(f"hand.{S}", d0)
        lat = rot(f"hand.{S}", _u(front - d0 * (front @ d0)))
        for fname, role, (a, c) in (("index", "index", (0.45, 0.14)), ("pinky", "pinky", (0.42, -0.13)),
                                    ("thumb", "thumb", (0.25, 0.38))):
            if f"{role}.{S}" in roles:
                put(f"{side}_{fname}", J(f"{role}.{S}"), b.names[roles[f"{role}.{S}"]])
            else:
                put(f"{side}_{fname}", w + fl * (a * fwd + c * lat), f"{b.names[roles[f'hand.{S}']]} (placed)")
        # foot: toe tip = end of the toe chain; heel from the foot's rotation
        a = J(f"foot.{S}")
        toe = roles.get(f"toe.{S}", roles[f"foot.{S}"])
        tip = _leaf(b, toe)
        if tip == roles[f"foot.{S}"]:
            fl_rest = 0.22 / s
            tipv = a + rot(f"foot.{S}", front * fl_rest - upv * 0.06 / s)
            put(f"{side}_foot_index", tipv, f"{b.names[roles[f'foot.{S}']]} (placed)")
        else:
            put(f"{side}_foot_index", GP[:, tip], b.names[tip])
        flen = np.linalg.norm(L[:, IDX[f"{side}_foot_index"]] - a, axis=-1)[:, None]
        put(f"{side}_heel", a + flen * (0.32 * rot(f"foot.{S}", -upv) + 0.14 * rot(f"foot.{S}", -front)),
            f"{b.names[roles[f'foot.{S}']]} (placed)")
    # face from the head joint and its rotation; head height from the head chain's end (or the neck)
    H = J("head")
    tip = _leaf(b, roles["head"])
    rest_P = rest_positions(b)
    if tip != roles["head"]:
        hs = float(np.linalg.norm(rest_P[tip] - rest_P[roles["head"]]))
    elif "neck" in roles:
        hs = 1.6 * float(np.linalg.norm(rest_P[roles["head"]] - rest_P[roles["neck"]]))
    else:
        hs = 0.24 / s
    hs = hs if hs > 1e-9 else 0.24 / s
    face = {"nose": (0, 0.083, 0.46), "left_ear": (0.31, 0.125, 0.0), "left_eye": (0.13, 0.27, 0.35),
            "left_eye_inner": (0.075, 0.27, 0.36), "left_eye_outer": (0.19, 0.27, 0.33), "mouth_left": (0.10, -0.10, 0.38)}
    for n, (x, z, y) in list(face.items()):
        if n.startswith("left_") or n.startswith("mouth_left"):
            face[n.replace("left", "right")] = (-x, z, y)
    for n, (x, z, y) in face.items():
        v = hs * (x * left + z * upv + y * front)
        put(n, H + rot("head", v), f"{b.names[roles['head']]} (placed)")
    # file axes -> hero axes: left -> +X, up -> +Z, front -> -Y
    A = np.stack([left, -front, upv], 0)                    # rows: new axes in file coordinates
    Lh = (L @ A.T) * s
    info = {"units": units, "scale_to_m": s, "up_axis_file": [float(v) for v in upv],
            "front_axis_file": [float(v) for v in front], "fps_in": round(b.fps, 4), "frames_in": int(F),
            "joints": len(b.names), "roles": {r: b.names[j] for r, j in sorted(roles.items())}, "landmark_source": used,
            "rest_height_m": round(float((rest_P[roles["head"]] - rest_P[roles["foot.L"]]) @ upv) * s + 0.0, 3)}
    return Lh, info


def to_freemocap_mm(Lh):
    """hero-axes metres -> the file the pipeline reads: millimetres, Z up (freemocap_io finds up and units itself)"""
    return np.asarray(Lh, float) * 1000.0


def convert(bvh_path, out_dir, units="auto", fps=24.0, up="auto", clip_name=None):
    b = load_bvh(bvh_path)
    Lh, info = bvh_to_landmarks(b, up=up, units=units)
    if fps and abs(fps - b.fps) > 1e-6:
        Lh = rc.resample(Lh, b.fps, fps)
    out = pathlib.Path(out_dir)
    (out / "output_data").mkdir(parents=True, exist_ok=True)
    npy = out / "output_data" / "mediapipe_body_3d_xyz.npy"
    np.save(npy, to_freemocap_mm(Lh).astype(np.float64))
    fps_out = float(fps or b.fps)
    dur = (len(Lh) - 1) / fps_out
    (out / "take.json").write_text(json.dumps({"start_s": 0.0, "end_s": round(dur + 0.5 / fps_out, 4), "mirror": False,
                                               "notes": f"from BVH {pathlib.Path(bvh_path).name}"}, indent=1))
    info.update({"source": pathlib.Path(bvh_path).name, "clip": clip_name or pathlib.Path(bvh_path).stem,
                 "fps_out": fps_out, "frames_out": int(len(Lh)), "duration_s": round(dur, 4), "npy": str(npy),
                 "pipeline_note": f"run the moves pipeline with --capture-fps {fps_out:g}"})
    (out / "adapter_report.json").write_text(json.dumps(info, indent=1))
    return npy, info, Lh


# ============================================================================================================================
# 5. retarget one converted clip with the repo pipeline (numpy, then Blender)
# ============================================================================================================================
def generic_move(name, cutoff_hz=8.0, root_motion="root", duration=None):
    """a moves_map-style entry with no acceptance checks, for clips outside the 10 teaser moves"""
    return {"id": f"bvh_{name}", "folder": name, "description": f"BVH clip {name}", "shots": [],
            "expected_s": (0.0, 1e6 if duration is None else duration + 1), "phases": {}, "plants": [], "checks": [],
            "hints": {"cutoff_hz": cutoff_hz, "root_motion": root_motion, "foot_lock": "detect"}}


def retarget_clip(session_dir, height=1.85, fps=24.0, cutoff_hz=8.0, hero="hero"):
    """numpy side: returns (process_take result, HeroSkeleton). The stand-in skeleton is Arjuna v4 scaled to height."""
    import freemocap_io as fio
    import retarget_freemocap_10moves as R
    session_dir = pathlib.Path(session_dir)
    take = json.loads((session_dir / "take.json").read_text()) if (session_dir / "take.json").exists() else {"start_s": 0}
    skel = rc.HeroSkeleton(hero)
    for _ in range(6):                                       # height adds a fixed crown allowance, so iterate
        skel = skel.scaled(height / skel.height, hero)
    raw = fio.load_body_3d(session_dir)
    mv = generic_move(session_dir.name, cutoff_hz)
    res = R.process_take(raw, mv, skel, fs=fps, out_fps=fps, take=take, mirror=False, phase_filter=False)
    return res, skel, mv


def retarget_to_blend(session_dir, out_blend, height=1.85, fps=24.0, hero="hero", blend=None, export_dir=None,
                      root_motion="root"):
    import bpy
    import retarget_freemocap_10moves as R
    bpy.ops.wm.read_factory_settings(use_empty=True)
    R.setup_scene(fps)
    if blend:
        rig = R.load_hero_rig(blend, hero)
        skel = R.skeleton_from_rig(rig, hero)
        height = skel.height
    res, skel2, mv = retarget_clip(session_dir, height=height, fps=fps, hero=hero)
    if not blend:
        skel = skel2
        rig = R.build_standin_rig(skel, f"{hero.upper()}_rig")
    else:                                                    # re-run on the rig's own skeleton
        import freemocap_io as fio
        take = json.loads((pathlib.Path(session_dir) / "take.json").read_text())
        res = R.process_take(fio.load_body_3d(session_dir), mv, skel, fs=fps, out_fps=fps, take=take, mirror=False,
                             phase_filter=False)
    act = f"BVH_{pathlib.Path(session_dir).name}"
    bake = R.bake_action(rig, res, act, root_motion=root_motion)
    rep = {"report": res["report"], "bake": bake}
    if export_dir:
        import export_validator as ev
        hip = res["hip_offset"]
        travel = float(np.linalg.norm(hip[:, :2].max(0) - hip[:, :2].min(0))) if root_motion == "root" else None
        chk = ev.export_and_validate(rig, bake["action"], pathlib.Path(export_dir), fps=fps, height=skel.height,
                                     root_travel=travel)
        rep["export"] = {"passed": chk["passed"], "fbx": chk["export"]["fbx"], "glb": chk["export"]["glb"]}
    pathlib.Path(out_blend).parent.mkdir(parents=True, exist_ok=True)
    rig.animation_data.action = bpy.data.actions[bake["action"]]
    bpy.ops.wm.save_as_mainfile(filepath=str(pathlib.Path(out_blend).resolve()))
    return rig, res, skel, rep


# ============================================================================================================================
# CLI
# ============================================================================================================================
def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    if argv and argv[0] == "retarget":
        ap = argparse.ArgumentParser(prog="bvh_adapter.py retarget")
        ap.add_argument("session", help="folder written by the convert step")
        ap.add_argument("--hero", default="hero")
        ap.add_argument("--height", type=float, default=1.85, help="stand-in height in metres (Bhima 1.98, Duryodhana 1.86)")
        ap.add_argument("--blend", default=None, help="hero rig .blend (<HERO>_rig object); default: stand-in armature")
        ap.add_argument("--fps", type=float, default=24.0)
        ap.add_argument("--root-motion", default="root", choices=["root", "in_place"])
        ap.add_argument("--out-blend", required=True)
        ap.add_argument("--export", default=None, help="folder for FBX + GLB (Unreal 5.8 settings) and their checks")
        a = ap.parse_args(argv[1:])
        _, res, skel, rep = retarget_to_blend(a.session, a.out_blend, a.height, a.fps, a.hero, a.blend, a.export,
                                              a.root_motion)
        print(json.dumps({"frames": rep["report"]["frames_out"], "bake_fidelity_deg_max": rep["bake"].get(
            "bake_fidelity_deg_max"), "export": rep.get("export"), "blend": a.out_blend}, indent=1))
        return 0
    ap = argparse.ArgumentParser(description="BVH -> FreeMoCap-style mediapipe_body_3d_xyz.npy for the moves pipeline")
    ap.add_argument("bvh")
    ap.add_argument("--out", required=True, help="session folder to write (e.g. D:/moves/mace_overhead)")
    ap.add_argument("--units", default="auto", choices=["auto"] + list(UNIT_SCALE))
    ap.add_argument("--fps", type=float, default=24.0, help="resample to this fps (0 = keep the file's)")
    ap.add_argument("--up", default="auto", choices=["auto"] + list(AXES))
    a = ap.parse_args(argv)
    npy, info, Lh = convert(a.bvh, a.out, a.units, a.fps, a.up)
    print(f"{npy}: {info['frames_out']} frames at {info['fps_out']:g} fps, units {info['units']}, "
          f"rest height {info['rest_height_m']} m (ankle to head joint)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
