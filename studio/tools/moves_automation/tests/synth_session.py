"""A synthetic FreeMoCap *session* of all 10 teaser moves, for the end-to-end test (pure numpy).

Each move is posed with synth_mocap.pose() (two-bone IK on a 1.74 m performer) so it does what moves_map.py asks of
it (draw hand at the cheek for 2 s, a knee on the floor, a jump down from a 30 cm step and a heave, ...). Every take
gets a sync clap before the move, phone damage (jitter, spikes, NaN dropouts; seed per move) and FreeMoCap's frame
(millimetres, Y up, turned and off-centre), and is written in FreeMoCap 1.x's layout:

  <root>/move01_salute/recording_10_00_00_gmt+5_30/output_data/mediapipe_body_3d_xyz.npy      (some moves: .csv)
  <root>/move01_salute/recording_10_00_00_gmt+5_30/output_data/raw_data/
        mediapipe_2dData_numCams_numFrames_numTrackedPoints_pixelXY.npy   two phones, 90 degrees apart, NOT yet in sync
  <root>/session_truth.json      per move: true camera offsets (frames), true clap frame, seeds, take seconds

The two 2-D tracks are what the phones saw before sync: camera 1 started `offset` frames later, so
freemocap_io.camera_offsets() should find each offset (the 3-D file is the synced one, as FreeMoCap writes it).

  python3 tests/synth_session.py /tmp/moves_session        writes a session there (no Blender needed)
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
for _p in (HERE.parent, HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import numpy as np                                    # noqa: E402

import moves_map as mm                                # noqa: E402
import retarget_core as rc                            # noqa: E402
import synth_mocap as sm                              # noqa: E402
from synth_mocap import (FS, STAND_ANKLES, KNEE_POLE, _ease, _lerp, pose)  # noqa: E402

HIP = (0.0, 0.0, 0.93)
ARM_POLE = {"L": (0.3, 0.2, -1), "R": (-0.3, 0.2, -1)}


def _t(seconds, fs):
    return np.arange(int(round(seconds * fs))) / fs


def _shoulders(hip_c, chest):
    return _sh(hip_c, chest)


def _rest_hands(lsh, rsh):
    return lsh + np.array([0.12, -0.05, -0.60]), rsh + np.array([-0.12, -0.05, -0.60])


def _probe(hip_c, chest, head_yaw=0.0, head_pitch=0.0, lean=0.0):
    """the landmarks of a pose with the arms out of the way (to read shoulders, ears, mouth). NB pose(): +lean tips the
    top BACK (+Y), -lean forward; -head_pitch lifts the chin."""
    return pose(hip_c, chest, lean, head_yaw, head_pitch, {"L": (0.4, -0.3, 1.0), "R": (-0.4, -0.3, 1.0)}, ARM_POLE,
                STAND_ANKLES, KNEE_POLE)


def _sh(hip_c, chest=0.0, lean=0.0):
    P = _probe(hip_c, chest, lean=lean)
    return P[rc.IDX["left_shoulder"]], P[rc.IDX["right_shoulder"]]


# ---- the ten moves ---------------------------------------------------------------------------------------------------------
def salute_take(fs=FS, seconds=3.6):
    """move01: bow hand (L) rises to the forehead, lowers, then the head looks up and to his left (+X)"""
    out = []
    for tt in _t(seconds, fs):
        lsh, rsh = _shoulders(HIP, 0)
        lo, ro = _rest_hands(lsh, rsh)
        P0 = _probe(HIP, 0)
        brow = 0.5 * (P0[rc.IDX["left_eye"]] + P0[rc.IDX["right_eye"]]) + np.array([0.0, -0.09, 0.03])
        up = _ease(tt, 0.4, 1.0) * (1 - _ease(tt, 1.6, 2.2))
        hand_l = _lerp(lo, brow, up)
        look = _ease(tt, 2.4, 2.9)
        out.append(pose(HIP, 0, 0, 65 * look, -18 * look, {"L": hand_l, "R": ro}, {"L": (1, 0.2, -0.6), "R": ARM_POLE["R"]},
                        STAND_ANKLES, KNEE_POLE))
    return np.array(out)


def _archer_base(tt, chest=30.0, head_yaw=80.0):
    """bow arm on the target (+X) from 0.3 s, chest and head turned like synth_mocap.bow_draw_take"""
    ch = chest * _ease(tt, 0.0, 0.5)
    lsh, rsh = _shoulders(HIP, ch)
    bow_low = lsh + np.array([0.25, -0.35, -0.38])
    bow_up = lsh + np.array([0.618, 0.0, 0.0])
    hand_l = _lerp(bow_low, bow_up, _ease(tt, 0.2, 0.6))
    hy = head_yaw * _ease(tt, 0.2, 0.8)
    P0 = pose(HIP, ch, 0, hy, 0, {"L": hand_l, "R": rsh + [0.1, -0.3, -0.3]}, {"L": (0, 0, -1), "R": (-1, 0.5, 0)},
              STAND_ANKLES, KNEE_POLE)
    return ch, lsh, rsh, hand_l, hy, P0


def volley_take(fs=FS, seconds=4.6):
    """move03: three draw - release - reach-back cycles, 1.3 s each"""
    out = []
    for tt in _t(seconds, fs):
        ch, lsh, rsh, hand_l, hy, P0 = _archer_base(tt)
        cheek = P0[rc.IDX["mouth_right"]] + np.array([-0.035, 0.01, -0.025])
        setp = lsh + np.array([0.10, -0.05, 0.0])
        loose = rsh + np.array([-0.15, 0.30, 0.05])
        quiver = rsh + np.array([-0.05, 0.18, 0.22])
        c = (tt - 0.5) % 1.3 if tt >= 0.5 else -1.0
        if c < 0:
            hand_r = _lerp(rsh + [0.30, -0.30, -0.30], setp, _ease(tt, 0.1, 0.5))
            dr = 0.0
        else:
            dr = _ease(c, 0.0, 0.4)
            h = _lerp(_lerp(setp, cheek, dr), loose, _ease(c, 0.55, 0.65))
            h = _lerp(h, quiver, _ease(c, 0.70, 0.95))
            hand_r = _lerp(h, setp, _ease(c, 1.0, 1.3))
        pole_r = _lerp((-0.2, -0.5, -1), (-1, 0.6, 0.15), dr)
        out.append(pose(HIP, ch, 0, hy, 0, {"L": hand_l, "R": hand_r}, {"L": (0, 0, -1), "R": pole_r}, STAND_ANKLES,
                        KNEE_POLE))
    return np.array(out)


def ear_draw_take(fs=FS, seconds=5.4):
    """move04: slow heavy draw (2 s) to the right ear, elbow high, hold 1 s, release"""
    out = []
    for tt in _t(seconds, fs):
        ch, lsh, rsh, hand_l, hy, P0 = _archer_base(tt)
        ear = P0[rc.IDX["right_ear"]] + np.array([-0.03, 0.03, -0.01])
        setp = lsh + np.array([0.10, -0.05, 0.0])
        nock = rsh + np.array([0.30, -0.30, -0.30])
        loose = rsh + np.array([-0.20, 0.30, 0.10])
        dr = _ease(tt, 1.0, 3.0)
        hand_r = _lerp(_lerp(_lerp(nock, setp, _ease(tt, 0.4, 0.9)), ear, dr), loose, _ease(tt, 4.0, 4.12))
        pole_r = _lerp((-0.2, -0.5, -1), (-1, 0.5, 0.35), dr)
        out.append(pose(HIP, ch, 0, hy, 0, {"L": hand_l, "R": hand_r}, {"L": (0, 0, -1), "R": pole_r}, STAND_ANKLES,
                        KNEE_POLE))
    return np.array(out)


KNEEL_HIP = (0.0, 0.02, 0.50)
KNEEL_ANK = {"L": (0.12, -0.42, 0.075), "R": (-0.11, 0.40, 0.13)}


def head_hit_kneel_take(fs=FS, seconds=3.0):
    """move05: the head snaps back, half a step back with the right foot, drops onto the right knee, head down"""
    out = []
    for tt in _t(seconds, fs):
        snap = _ease(tt, 0.25, 0.37) * (1 - _ease(tt, 0.6, 1.2))
        step = _ease(tt, 0.45, 0.75)
        down = _ease(tt, 1.0, 1.8)
        hip = np.array(_lerp(_lerp(HIP, (0, 0.06, 0.92), step), KNEEL_HIP, down))
        r_ank = _lerp(_lerp(STAND_ANKLES["R"], (-0.12, 0.20, 0.075), step)
                      + np.array([0, 0, 0.08]) * math.sin(math.pi * step), KNEEL_ANK["R"], _ease(tt, 1.0, 1.6)) \
            + np.array([0, 0, 0.18]) * math.sin(math.pi * _ease(tt, 1.0, 1.6))            # the foot swings back, toes clear

        l_ank = _lerp(STAND_ANKLES["L"], KNEEL_ANK["L"], _ease(tt, 1.0, 1.6))
        lean = 18 * snap - 12 * down
        lsh, rsh = _sh(hip, 0, lean)
        hand_l = lsh + np.array([0.30, -0.25, -0.20])                       # keeps the bow
        hand_r = _lerp(rsh + [-0.12, -0.05, -0.55], rsh + [-0.45, 0.0, -0.15], _ease(tt, 0.35, 0.7))
        poles = {"L": (0, -1, 0.6), "R": _lerp((0, -1, 0.1), (0, -0.3, -1), down)}
        fdir = {"L": (0, -1, 0), "R": tuple(_lerp((0, -1, 0), (0, 0.97, -0.25), _ease(tt, 1.0, 1.6)))}
        out.append(pose(hip, 0, lean, 0, -35 * snap + 20 * down, {"L": hand_l, "R": hand_r}, ARM_POLE,
                        {"L": l_ank, "R": r_ank}, poles, fdir))
    return np.array(out)


STEP = 0.30


def jump_wheel_take(fs=FS, seconds=4.2):
    """move07: on a 30 cm step, jumps down and forward, lands at 0.8 s, crouches, grabs low, heaves up"""
    out = []
    for tt in _t(seconds, fs):
        j = _ease(tt, 0.4, 0.8)
        arc = 0.18 * math.sin(math.pi * j)
        crouch = _ease(tt, 0.8, 1.3) * (1 - _ease(tt, 1.9, 3.3))
        y0, y1 = 0.40, 0.0
        hip = np.array([0.0, y0 + (y1 - y0) * j, HIP[2] + STEP * (1 - j) + arc - 0.32 * crouch])
        ank = {s: np.array(STAND_ANKLES[s]) * [1.4, 1, 1] + [0, y0 + (y1 - y0) * j, STEP * (1 - j) + arc * 0.6]
               for s in "LR"}
        lean = -35 * crouch
        lsh, rsh = _sh(hip, 0, lean)
        grab = _ease(tt, 1.0, 1.4)
        heave = _ease(tt, 1.9, 3.3)
        wheel = np.array([0.0, -0.45, 0.30 + 0.75 * heave])
        lo, ro = _rest_hands(lsh, rsh)
        hand_l = _lerp(lo, wheel + [0.20, 0, 0], grab); hand_r = _lerp(ro, wheel + [-0.20, 0, 0], grab)
        out.append(pose(hip, 0, lean, 0, 10 * crouch, {"L": hand_l, "R": hand_r}, ARM_POLE, ank,
                        {"L": (0.2, -1, 0.1), "R": (-0.2, -1, 0.1)}))
    return np.array(out)


def wait_palm_take(fs=FS, seconds=3.2):
    """move08: the right palm rises forward to shoulder height and holds; the bow hand stays low"""
    out = []
    for tt in _t(seconds, fs):
        lsh, rsh = _shoulders(HIP, 0)
        lo, ro = _rest_hands(lsh, rsh)
        hand_r = _lerp(ro, rsh + [0.05, -0.50, 0.08], _ease(tt, 0.4, 1.1))
        out.append(pose(HIP, 0, 0, 0, 0, {"L": lo, "R": hand_r}, {"L": ARM_POLE["L"], "R": (-0.6, 0.2, -1)},
                        STAND_ANKLES, KNEE_POLE))
    return np.array(out)


def reins_take(fs=FS, seconds=3.8):
    """move09: reins in both hands at waist height, a flick at 0.5 s, lean forward, right foot stamps at 2.5 s"""
    out = []
    for tt in _t(seconds, fs):
        lean = -20 * _ease(tt, 0.8, 1.3)
        hip = np.array(HIP)
        lsh, rsh = _sh(hip, 0, lean)
        flick = math.sin(math.pi * _ease(tt, 0.45, 0.65))
        base = 0.5 * (lsh + rsh) + np.array([0, -0.35, -0.38]) + np.array([0, -0.12, 0.14]) * flick
        lift = _ease(tt, 2.0, 2.35) * (1 - _ease(tt, 2.45, 2.55))
        r_ank = np.array(STAND_ANKLES["R"]) + [0, 0, 0.16 * lift]
        out.append(pose(hip, 0, lean, 0, 0, {"L": base + [0.14, 0, 0], "R": base - [0.14, 0, 0]}, ARM_POLE,
                        {"L": STAND_ANKLES["L"], "R": r_ank}, KNEE_POLE))
    return np.array(out)


def lower_bow_take(fs=FS, seconds=4.6):
    """move10: bow up on the target after the shot, lowered slowly over 2 s, then stands still"""
    out = []
    for tt in _t(seconds, fs):
        lw = _ease(tt, 0.5, 2.5)
        ch = 30 * _ease(tt, 0.0, 0.3) * (1 - lw)                # square to the camera at frame 0 (the sync clap)
        lsh, rsh = _shoulders(HIP, ch)
        lo, ro = _rest_hands(lsh, rsh)
        hand_l = _lerp(lsh + np.array([0.618, 0.0, 0.0]), lo, lw)
        hand_r = _lerp(rsh + [0.05, 0.10, -0.35], ro, _ease(tt, 0.3, 1.5))
        out.append(pose(HIP, ch, 0, 80 * (1 - lw), 0, {"L": hand_l, "R": hand_r},
                        {"L": _lerp((0, 0, -1), ARM_POLE["L"], lw), "R": ARM_POLE["R"]}, STAND_ANKLES, KNEE_POLE))
    return np.array(out)


TAKES = {"move01": salute_take, "move02": sm.bow_draw_take, "move03": volley_take, "move04": ear_draw_take,
         "move05": head_hit_kneel_take, "move06": sm.kneel_rise_take, "move07": jump_wheel_take,
         "move08": wait_palm_take, "move09": reins_take, "move10": lower_bow_take}
CSV_MOVES = {"move06", "move09"}                     # FreeMoCap also writes .csv; some folders only have that
CAM_OFFSETS = {"move01": 7.4, "move02": -12.0, "move03": 3.0, "move04": 25.5, "move05": -4.0, "move06": 15.0,
               "move07": -20.5, "move08": 9.0, "move09": -2.5, "move10": 31.0}


def take_with_damage(move_id, seed=0, fs=FS):
    """(clean hero-frame take incl. the clap prefix, damaged FreeMoCap-frame take, clap frame)"""
    X = TAKES[move_id](fs=fs) if move_id in TAKES else None
    pre, clap = sm.clap_prefix(X, fs=fs)
    clean = np.concatenate([pre, X])
    F = len(clean)
    gaps = ((int(0.2 * F), 7, "left_wrist"), (int(0.45 * F), 10, "right_elbow"), (int(0.7 * F), 5, "left_knee"))
    spikes = ((int(0.3 * F), "right_wrist"), (int(0.55 * F), "left_ankle"), (int(0.8 * F), "nose"))
    dmg = sm.corrupt(clean, seed=seed, gaps=gaps, spikes=spikes)
    yaw = 20.0 + 7.0 * seed
    return clean, sm.to_freemocap_frame(dmg, yaw_deg=yaw), clap


def write_session(root, moves="all", seed0=0, fs=FS):
    """write the session (see the module doc). Returns the truth dict (also in <root>/session_truth.json)."""
    root = pathlib.Path(root); root.mkdir(parents=True, exist_ok=True)
    truth = {"fps": fs, "moves": {}}
    cams = [(2.6, -2.2, 1.3), (-2.8, -2.4, 1.2)]      # two phones about 90 degrees apart, front-left and front-right
    for i, mv in enumerate(mm.select(moves)):
        seed = seed0 + i
        clean, raw, clap = take_with_damage(mv["id"], seed=seed, fs=fs)
        rec = root / mv["folder"] / "recording_10_00_00_gmt+5_30"
        od = rec / "output_data"; (od / "raw_data").mkdir(parents=True, exist_ok=True)
        (rec / "synchronized_videos").mkdir(exist_ok=True)
        if mv["id"] in CSV_MOVES:
            head = ",".join(f"{n}_{a}" for n in rc.MP33 for a in "xyz")
            od.joinpath("mediapipe_body_3d_xyz.csv").write_text(
                head + "\n" + "\n".join(",".join("" if not np.isfinite(v) else f"{v:.3f}" for v in f.ravel()) for f in raw))
        else:
            np.save(od / "mediapipe_body_3d_xyz.npy", raw.astype(np.float32))
        off = CAM_OFFSETS.get(mv["id"], 0.0)
        p0 = sm.project(clean, cams[0]); p1 = sm.project(sm.delay(clean, -off), cams[1])
        rng = np.random.default_rng(100 + seed)
        two_d = np.stack([p0, p1]) + rng.normal(0, 1.5, (2,) + p0.shape)
        np.save(od / "raw_data" / "mediapipe_2dData_numCams_numFrames_numTrackedPoints_pixelXY.npy", two_d.astype(np.float32))
        truth["moves"][mv["folder"]] = {"seed": seed, "frames": int(len(raw)), "clap_frame": int(clap),
                                        "take_s": round((len(clean) - clap) / fs, 3), "camera_offset_frames": off,
                                        "format": "csv" if mv["id"] in CSV_MOVES else "npy"}
    (root / "session_truth.json").write_text(json.dumps(truth, indent=1))
    return truth


if __name__ == "__main__":
    dst = sys.argv[1] if len(sys.argv) > 1 else "/tmp/moves_session"
    t = write_session(dst)
    print(f"wrote {len(t['moves'])} moves to {dst}")
