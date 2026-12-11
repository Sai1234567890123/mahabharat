"""Synthetic MediaPipe-33 takes with known ground truth, for the retarget tests (pure numpy).

A performer 1.74 m tall (shorter than the 1.85 m heroes, other proportions) is posed by targets: hip centre, chest
yaw, head yaw/pitch, hand and ankle targets with elbow/knee pole directions, solved with two-bone IK. The clean
landmarks are the ground truth (joint angles are measured on them); `corrupt()` then adds what a phone capture adds:
jitter, single-frame teleports, NaN dropouts, a sync clap before the move, a FreeMoCap-style frame (mm, Y up, turned)
and, for two cameras, 2-D projections with a time offset.
"""
from __future__ import annotations

import math

import numpy as np

import retarget_core as rc

FS = 60.0
# performer segment lengths (m)
UPPER, FORE, HAND = 0.29, 0.25, 0.085
THIGH, SHIN = 0.43, 0.41
HIP_W, SH_W = 0.085, 0.175
TORSO, NECK = 0.47, 0.17


def _rz(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def _rx(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def _ik(a, target, l1, l2, pole):
    d = target - a
    dist = float(np.clip(np.linalg.norm(d), abs(l1 - l2) + 1e-4, l1 + l2 - 1e-4))
    dn = d / max(np.linalg.norm(d), 1e-9)
    p = pole - dn * np.dot(pole, dn); p /= max(np.linalg.norm(p), 1e-9)
    ca = (l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist)
    b = a + (dn * ca + p * math.sqrt(max(0.0, 1 - ca * ca))) * l1
    c = a + dn * dist
    return b, c


def pose(hip_c, chest_yaw, lean, head_yaw, head_pitch, hand_t, elbow_pole, ankle_t, knee_pole, foot_dir=None):
    """one frame of 33 landmarks. hand_t / elbow_pole / ankle_t / knee_pole: dicts by 'L'/'R' (hand_t = target of the
    hand centre, between the index and pinky knuckles)"""
    P = {}
    hip_c = np.asarray(hip_c, float)
    Rb = _rz(chest_yaw * 0.3)                                     # pelvis turns a little with the chest
    P["left_hip"] = hip_c + Rb @ [HIP_W, 0, 0]; P["right_hip"] = hip_c + Rb @ [-HIP_W, 0, 0]
    Rc = _rz(chest_yaw) @ _rx(-lean)                              # lean forward: top goes to -Y
    sh_c = hip_c + Rc @ [0, 0, TORSO]
    P["left_shoulder"] = sh_c + Rc @ [SH_W, 0, 0]; P["right_shoulder"] = sh_c + Rc @ [-SH_W, 0, 0]
    Rh = Rc @ _rz(head_yaw - chest_yaw) @ _rx(head_pitch)          # head_yaw is absolute about Z; +pitch = chin up
    ear_c = sh_c + Rc @ [0, 0.005, NECK]
    face = {"nose": (0, -0.105, -0.005), "left_eye_inner": (0.017, -0.085, 0.03), "left_eye": (0.031, -0.082, 0.032),
            "left_eye_outer": (0.044, -0.077, 0.03), "left_ear": (0.072, 0.0, 0.0), "mouth_left": (0.023, -0.088, -0.05)}
    for n, v in list(face.items()):
        if n.startswith("left_") or n == "mouth_left":
            face[n.replace("left", "right")] = (-v[0], v[1], v[2])
    for n, v in face.items():
        P[n] = ear_c + Rh @ np.asarray(v, float)
    for S, s in (("L", "left"), ("R", "right")):
        sh = P[f"{s}_shoulder"]
        el, hc = _ik(sh, np.asarray(hand_t[S], float), UPPER, FORE + HAND, np.asarray(elbow_pole[S], float))
        f = (hc - el) / np.linalg.norm(hc - el)
        wr = el + f * FORE
        lat = np.cross(f, np.asarray(elbow_pole[S], float)); lat /= max(np.linalg.norm(lat), 1e-9)
        lat = lat if S == "L" else -lat
        P[f"{s}_elbow"], P[f"{s}_wrist"] = el, wr
        P[f"{s}_index"] = wr + f * HAND + lat * 0.022
        P[f"{s}_pinky"] = wr + f * HAND - lat * 0.022             # hand centre = wrist + f * HAND
        P[f"{s}_thumb"] = wr + f * 0.05 + lat * 0.04
        hp = P[f"{s}_hip"]
        kn, an = _ik(hp, np.asarray(ankle_t[S], float), THIGH, SHIN, np.asarray(knee_pole[S], float))
        P[f"{s}_knee"], P[f"{s}_ankle"] = kn, an
        fd = np.asarray((foot_dir or {}).get(S, Rb @ [0, -1, 0]), float); fd = fd / np.linalg.norm(fd)
        down = np.array([0, 0, -1.0]) - fd * (-fd[2])
        down = down / max(np.linalg.norm(down), 1e-9)
        P[f"{s}_heel"] = an - fd * 0.05 + down * 0.065
        P[f"{s}_foot_index"] = an + fd * 0.165 + down * 0.06
    return np.array([P[n] for n in rc.MP33])


def _ease(t, t0, t1):
    u = np.clip((t - t0) / (t1 - t0), 0, 1)
    return u * u * (3 - 2 * u)


def _lerp(a, b, u):
    return np.asarray(a, float) + (np.asarray(b, float) - np.asarray(a, float)) * u


STAND_ANKLES = {"L": (0.12, 0.02, 0.075), "R": (-0.12, -0.02, 0.075)}
KNEE_POLE = {"L": (0, -1, 0.1), "R": (0, -1, 0.1)}


def bow_draw_take(fs=FS, seconds=5.2):
    """move02-like: bow low, raise to the target (+X), draw to the cheek, hold 2 s, release, follow through"""
    t = np.arange(int(seconds * fs)) / fs
    frames = []
    for tt in t:
        up = _ease(tt, 0.4, 0.9); dr = _ease(tt, 0.9, 1.5); rel = _ease(tt, 3.5, 3.62); fol = _ease(tt, 3.6, 4.2)
        chest = 30 * _ease(tt, 0.0, 0.6)
        hip_c = (0, 0, 0.93)
        Rc = _rz(chest)
        lsh = np.array(hip_c) + Rc @ [SH_W, 0, TORSO]; rsh = np.array(hip_c) + Rc @ [-SH_W, 0, TORSO]
        bow_low = lsh + np.array([0.25, -0.35, -0.38])
        bow_up = lsh + np.array([0.618, 0.0, 0.0])
        hand_l = _lerp(_lerp(bow_low, bow_up, up), bow_up + [0, 0.05, -0.03], fol)
        head_yaw = 80 * _ease(tt, 0.3, 1.0)
        # the cheek target follows the turned head: mouth_right of this frame (computed from the same head pose)
        P0 = pose(hip_c, chest, 0, head_yaw, 0, {"L": hand_l, "R": rsh + [0.1, -0.3, -0.3]},
                  {"L": (0, 0, -1), "R": (-1, 0.5, 0)}, STAND_ANKLES, KNEE_POLE)
        cheek = P0[rc.IDX["mouth_right"]] + np.array([-0.035, 0.01, -0.025])
        nock = rsh + np.array([0.30, -0.30, -0.30])
        setp = lsh + np.array([0.10, -0.05, 0.0])
        loose = rsh + np.array([-0.15, 0.30, 0.05])
        hand_r = _lerp(_lerp(_lerp(nock, setp, up), cheek, dr), loose, rel)
        pole_r = _lerp((-0.2, -0.5, -1), (-1, 0.6, 0.15), dr)
        frames.append(pose(hip_c, chest, 0, head_yaw, 0, {"L": hand_l, "R": hand_r}, {"L": (0, 0, -1), "R": pole_r},
                           STAND_ANKLES, KNEE_POLE))
    return np.array(frames)


def kneel_rise_take(fs=FS, seconds=3.4):
    """move06-like: on the right knee, rises, right hand passes the brow, bow (left hand) lifts, stands"""
    t = np.arange(int(seconds * fs)) / fs
    frames = []
    for tt in t:
        r = _ease(tt, 0.5, 1.9)
        hip_c = _lerp((0, 0.02, 0.50), (0, 0, 0.93), r)
        ank = {"L": _lerp((0.12, -0.42, 0.075), STAND_ANKLES["L"], _ease(tt, 1.2, 1.9)),
               "R": _lerp((-0.11, 0.40, 0.13), STAND_ANKLES["R"], _ease(tt, 0.7, 1.6))
               + np.array([0, 0, 0.2]) * math.sin(math.pi * _ease(tt, 0.7, 1.6))}     # the foot swings through
        poles = {"L": (0, -1, 0.6), "R": _lerp((0, -0.3, -1), (0, -1, 0.1), r)}
        fdir = {"L": (0, -1, 0), "R": tuple(_lerp((0, 0.97, -0.25), (0, -1, 0), _ease(tt, 0.7, 1.6)))}
        sh = np.array(hip_c) + [0, 0, TORSO]
        hair = _ease(tt, 1.0, 1.4) * (1 - _ease(tt, 1.6, 2.0))
        hand_r = _lerp(sh + [-0.25, -0.05, -0.45], sh + [-0.02, -0.08, 0.27], hair)
        lift = _ease(tt, 2.0, 2.8)
        hand_l = _lerp(sh + [0.28, -0.10, -0.45], sh + [0.30, -0.35, 0.0], lift)
        frames.append(pose(hip_c, 0, 10 * (1 - r), 0, -10 * (1 - r), {"L": hand_l, "R": hand_r},
                           {"L": (0.3, 0.2, -1), "R": (-0.3, 0.3, -1)}, ank, poles, fdir))
    return np.array(frames)


def clap_prefix(first, fs=FS, seconds=1.2, clap_at=0.5):
    """frames before the move: hands come together in front of the chest (the sync clap), then go to the first pose"""
    first = np.asarray(first, float)
    if first.ndim == 3:
        first = first[0]
    t = np.arange(int(seconds * fs)) / fs
    hip_c = rc.point(first[None], "hip_c")[0]
    sh = rc.point(first[None], "sh_c")[0]
    meet = sh + np.array([0, -0.30, -0.12])
    out = []
    lh0, rh0 = rc.point(first[None], "hand_l")[0], rc.point(first[None], "hand_r")[0]
    arm_pts = [rc.IDX[f"{s}_{n}"] for s in ("left", "right") for n in ("elbow", "wrist", "index", "pinky", "thumb")]
    for tt in t:
        a = float(np.clip((tt - (clap_at - 0.25)) / 0.25, 0, 1))  # hands close at full speed and stop dead: an impact
        b = _ease(tt, clap_at + 0.05, seconds)                     # then to the move's first pose
        hl = _lerp(_lerp(sh + [0.35, -0.25, -0.1], meet + [0.012, 0, 0], a), lh0, b)
        hr = _lerp(_lerp(sh + [-0.35, -0.25, -0.1], meet - [0.012, 0, 0], a), rh0, b)
        P = pose((hip_c[0], hip_c[1], hip_c[2]), 0, 0, 0, 0, {"L": hl, "R": hr},
                 {"L": (0.3, 0.3, -1), "R": (-0.3, 0.3, -1)}, STAND_ANKLES, KNEE_POLE)
        fr = first.copy()                                          # body and legs stay as in the first frame
        for s_, idx in (("left", arm_pts[:5]), ("right", arm_pts[5:])):
            d = first[rc.IDX[f"{s_}_shoulder"]] - P[rc.IDX[f"{s_}_shoulder"]]
            fr[idx] = P[idx] + d
        out.append(fr)
    return np.array(out), int(round(clap_at * fs))


def to_freemocap_frame(X, yaw_deg=35.0, offset_mm=(812.0, -240.0, 55.0)):
    """hero frame (m, Z up, facing -Y) -> a FreeMoCap-like frame: mm, Y up, performer turned yaw_deg, off-centre"""
    R = _rz(yaw_deg)
    Y = X @ R.T
    Y = Y[..., [0, 2, 1]] * np.array([1, 1, -1])                 # (x, y, z) -> (x, z, -y): Y is up, right-handed
    return Y * 1000.0 + np.asarray(offset_mm)


def corrupt(X, seed=0, noise_mm=8.0, gaps=((40, 7, "left_wrist"), (130, 10, "right_elbow"), (200, 5, "left_knee")),
            spikes=((90, "right_wrist"), (160, "left_ankle"), (250, "nose")), spike_m=0.25):
    """phone-capture damage on a hero-frame take: Gaussian jitter, single-frame spikes, NaN dropouts"""
    rng = np.random.default_rng(seed)
    Y = X + rng.normal(0, noise_mm / 1000.0, X.shape)
    for f, name in spikes:
        if f < len(Y):
            Y[f, rc.IDX[name]] += rng.normal(0, 1, 3) / math.sqrt(3) * spike_m + spike_m * 0.5
    for f, n, name in gaps:
        if f + n <= len(Y):
            Y[f:f + n, rc.IDX[name]] = np.nan
    return Y


def project(X, cam_pos, look_at=(0, 0, 1.0), f_px=1400.0, size=(1920, 1080)):
    """pinhole projection of hero-frame points to pixels for a camera at cam_pos looking at look_at"""
    c = np.asarray(cam_pos, float); fwd = np.asarray(look_at, float) - c; fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, [0, 0, 1.0]); right /= np.linalg.norm(right); up = np.cross(right, fwd)
    rel = X - c
    x, y, z = rel @ right, rel @ up, rel @ fwd
    return np.stack([size[0] / 2 + f_px * x / z, size[1] / 2 - f_px * y / z], -1)


def delay(X, frames):
    """the same motion seen by a camera that started `frames` later (fractional allowed): out[t] = X[t + frames]"""
    F = len(X)
    t = np.arange(F) + frames
    i0 = np.clip(np.floor(t).astype(int), 0, F - 1); i1 = np.clip(i0 + 1, 0, F - 1)
    u = (t - np.floor(t)).reshape((-1,) + (1,) * (X.ndim - 1))
    return X[i0] * (1 - u) + X[i1] * u
