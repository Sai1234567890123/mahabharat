"""The 10 teaser battle moves as data, and the acceptance checks a retargeted take must pass. Pure python + numpy.

Source: docs/NEXT_TASKS.md ("sai's task now: film the 10 battle moves") and the teaser shot list
studio/episodes/ep01_arjuna_vs_karna/shots.json (A03..A22). Only the first folder name, move01_salute/, is written in
NEXT_TASKS; the other nine names below follow the same pattern, and find_move_folder() also accepts any folder that
starts with moveNN.

Conventions (anim_lib.py / moves.py): hero front -Y, his left +X, up +Z, metres. The bow is in his LEFT hand, he draws
with his RIGHT, the target is to his left (+X). Phase times are seconds from the start of the move as performed
(after the sync clap is trimmed), at the pace sai is asked to perform; the checks find phases in the take itself,
so a slower or faster take still passes.

plants: [(what, start_s, end_s or None)] where a foot ("foot_L"/"foot_R") or a knee ("knee_R"/"knee_L") is expected
on the floor, as performed at the pace above; the report says how much of each was found (information, not a check,
since every take has its own timing).

A check is a dict:
  metric  dist (a, b) | angle (a, b, c, inner angle at b) | height (a, above the floor) | height_rel (a minus b, Z)
          | speed (a, m/s) | vz (a, vertical velocity m/s) | dir (from a to b, dot with `dir`) | phase_len (seconds)
          | peaks (number of speed peaks of a above `value2` m/s) | duration (take seconds)
Retarget hints: cutoff_hz (smoothing), foot_lock (both | detect | none), root_motion (root | in_place),
  fingers (curl per hand for anim_lib.Hero.fingers; FreeMoCap's body model has no finger joints),
  anchors [(hand side, landmark)]: hand-to-body contacts kept through the change of proportions (retarget_core.anchor_ik)
  points  landmark names from retarget_core.MP33 or the derived hip_c, sh_c, ear_c, eye_c, mouth_c, hand_l, hand_r;
          "left_knee|right_knee" means the lower/nearer of the two (min of the metric over both)
  phase   all | start | end | a named phase of the move (see `phases`)
  agg     median | min | max | mean   op  <= | >= | between (value, value2)
"""
from __future__ import annotations

import math
import pathlib
import re

import numpy as np

import retarget_core as rc

TEASER_SHOT_SECONDS = {"A03": 4, "A04": 4, "A05": 3, "A06": 5, "A07": 4, "A10": 4, "A11": 4, "A13": 4, "A14": 4,
                       "A15": 3, "A16": 5, "A17": 4, "A19": 4, "A20": 3, "A22": 4}   # shots.json "dur"

ARCHER = {"L": "holds the bow (stick) and points it at the target, +X", "R": "draws the string to the face and looses"}

MOVES = [
    dict(
        id="move01", folder="move01_salute", name="bow_salute",
        description="Bow salute: touch the bow to the forehead, then look up and to the left",
        shots=["A03"], heroes=["karna"], expected_s=(2.5, 5.0),
        phases={"touch": dict(kind="argmin", metric=dict(metric="dist", points=["hand_l", "eye_c"]), window_s=0.3),
                "look": dict(kind="last", seconds=0.8)},
        key_times=[(0.0, "bow held low"), (1.0, "bow to forehead, eyes closed"), (2.0, "bow lowers"),
                   (2.6, "head lifts and turns to his left"), (3.5, "holds the look")],
        sides={"L": "bow hand rises to the forehead", "R": "free, open hand at his side or on the bow",
               "head": "bows to the bow, then looks up and to his left"},
        plants=[("foot_L", 0.0, None), ("foot_R", 0.0, None)],
        contacts={"feet": "both planted the whole take"},
        hints=dict(cutoff_hz=6.0, foot_lock="both", root_motion="in_place", fingers={"L": 80, "R": 20},
                   anchors=[("L", "eye_c")]),
        checks=[
            dict(id="bow_to_forehead", metric="dist", points=["hand_l", "eye_c"], phase="touch", agg="min", op="<=",
                 value=0.22, what="bow hand comes within 22 cm of the eyes (the stick touches the forehead)"),
            dict(id="looks_left", metric="dir", points=["ear_c", "nose"], dir=(1, 0, 0), phase="look", agg="median",
                 op=">=", value=0.35, what="at the end the face is turned toward his left (+X)"),
            dict(id="looks_up", metric="height_rel", points=["nose", "ear_c"], phase="look", agg="median", op=">=",
                 value=-0.005, what="chin up: nose level with or above the ears at the end"),
            dict(id="feet_still", metric="speed", points=["left_ankle"], phase="all", agg="max", op="<=", value=0.5,
                 what="no step"),
        ]),
    dict(
        id="move02", folder="move02_full_draw", name="full_draw",
        description="Full draw to the cheek and hold for 2 s, then release",
        shots=["A04", "A07", "A19"], heroes=["arjuna"], expected_s=(4.0, 6.5),
        phases={"hold": dict(kind="still", point="hand_r", speed_max=0.15, min_s=1.2),
                "release": dict(kind="after", phase="hold", seconds=0.5)},
        key_times=[(0.0, "nock, bow low"), (0.4, "raise (set)"), (0.9, "draw starts"), (1.5, "anchor at the cheek"),
                   (3.5, "release"), (3.7, "string hand past the ear, follow-through"), (4.5, "end")],
        sides=ARCHER, plants=[("foot_L", 0.0, None), ("foot_R", 0.0, None)],
        contacts={"feet": "both planted, side-on stance"},
        hints=dict(cutoff_hz=8.0, foot_lock="both", root_motion="in_place", fingers={"L": 80, "R": 55},
                   anchors=[("R", "mouth_right")], note="keep the release snap: cutoff 8 Hz, not 6"),
        checks=[
            dict(id="anchor_at_cheek", metric="dist", points=["hand_r", "mouth_right"], phase="hold", agg="median",
                 op="<=", value=0.12, what="draw hand within 12 cm of the cheek (mouth corner) at the hold"),
            dict(id="hold_2s", metric="phase_len", phase="hold", op=">=", value=1.5, what="hold lasts at least 1.5 s"),
            dict(id="bow_arm_straight", metric="angle", points=["left_shoulder", "left_elbow", "left_wrist"],
                 phase="hold", agg="median", op=">=", value=155, what="bow arm straight (elbow >= 155 deg)"),
            dict(id="bow_on_target", metric="dir", points=["left_shoulder", "left_wrist"], dir=(1, 0, 0), phase="hold",
                 agg="median", op=">=", value=0.85, what="bow arm points at the target, his left (+X)"),
            dict(id="bow_at_shoulder_height", metric="height_rel", points=["left_wrist", "left_shoulder"], phase="hold",
                 agg="median", op="between", value=-0.15, value2=0.15, what="bow hand at shoulder height"),
            dict(id="release_snap", metric="speed", points=["hand_r"], phase="release", agg="max", op=">=", value=1.2,
                 what="string hand flies back at >= 1.2 m/s after the hold"),
        ]),
    dict(
        id="move03", folder="move03_volley", name="fast_volley",
        description="Fast volley: draw, release, reach back, draw, release (three in a row)",
        shots=["A06", "A07"], heroes=["karna", "arjuna"], expected_s=(3.5, 6.5),
        phases={},
        key_times=[(0.0, "draw 1"), (0.7, "release 1"), (0.9, "reach back to the quiver"), (1.4, "draw 2"),
                   (2.0, "release 2"), (2.2, "reach back"), (2.7, "draw 3"), (3.3, "release 3"), (4.0, "end")],
        sides=dict(ARCHER, R="draws, looses, reaches back over the right shoulder for the next arrow, three times"),
        plants=[("foot_L", 0.0, None), ("foot_R", 0.0, None)],
        contacts={"feet": "planted; a small weight shift is fine"},
        hints=dict(cutoff_hz=10.0, foot_lock="both", root_motion="in_place", fingers={"L": 80, "R": 55},
                   anchors=[("R", "mouth_right")]),
        checks=[
            dict(id="three_releases", metric="peaks", points=["hand_r"], phase="all", op=">=", value=3, value2=1.2,
                 what="three string-hand speed peaks over 1.2 m/s (three loosings; reaches add peaks too)"),
            dict(id="anchors", metric="dist", points=["hand_r", "mouth_right"], phase="all", agg="min", op="<=",
                 value=0.15, what="the string hand reaches the face at least once"),
            dict(id="bow_arm_up", metric="angle", points=["left_shoulder", "left_elbow", "left_wrist"], phase="all",
                 agg="median", op=">=", value=140, what="bow arm stays mostly straight"),
        ]),
    dict(
        id="move04", folder="move04_ear_draw", name="ear_draw",
        description="Draw to the ear (long, slow, heavy arrow), then release",
        shots=["A10", "A11"], heroes=["karna"], expected_s=(4.0, 7.0),
        phases={"hold": dict(kind="still", point="hand_r", speed_max=0.15, min_s=0.8),
                "draw": dict(kind="before", phase="hold", seconds=1.5),
                "release": dict(kind="after", phase="hold", seconds=0.5)},
        key_times=[(0.0, "nock"), (0.6, "raise"), (1.0, "slow heavy draw (2 s)"), (3.0, "anchor at the ear"),
                   (4.0, "release"), (4.8, "end")],
        sides=dict(ARCHER, R="draws slowly past the cheek to the ear, elbow high"),
        plants=[("foot_L", 0.0, None), ("foot_R", 0.0, None)],
        contacts={"feet": "both planted, wider stance"},
        hints=dict(cutoff_hz=8.0, foot_lock="both", root_motion="in_place", fingers={"L": 85, "R": 60},
                   anchors=[("R", "right_ear")]),
        checks=[
            dict(id="anchor_at_ear", metric="dist", points=["hand_r", "right_ear"], phase="hold", agg="median",
                 op="<=", value=0.12, what="draw hand within 12 cm of the right ear at the hold"),
            dict(id="slow_draw", metric="speed", points=["hand_r"], phase="draw", agg="median", op="<=", value=0.7,
                 what="the draw is slow (median string-hand speed <= 0.7 m/s)"),
            dict(id="elbow_high", metric="height_rel", points=["right_elbow", "right_shoulder"], phase="hold",
                 agg="median", op=">=", value=-0.10, what="draw elbow at about shoulder height"),
            dict(id="release_snap", metric="speed", points=["hand_r"], phase="release", agg="max", op=">=", value=1.0,
                 what="release is visible"),
        ]),
    dict(
        id="move05", folder="move05_head_hit_kneel", name="head_hit_kneel",
        description="Hit on the head: snap the head back, stagger half a step, drop to one knee",
        shots=["A14"], heroes=["arjuna"], expected_s=(2.0, 4.5),
        phases={"hit": dict(kind="first", seconds=1.0), "down": dict(kind="last", seconds=0.6)},
        key_times=[(0.0, "standing, bow up"), (0.3, "head snaps back"), (0.6, "half step back"),
                   (1.2, "drops to one knee"), (2.0, "kneeling, head down")],
        sides={"L": "keeps the bow", "R": "swings out for balance", "head": "snaps back then drops"},
        plants=[("foot_L", 0.0, None), ("foot_R", 0.0, 0.5), ("knee_R", 1.2, None)],
        contacts={"feet": "one stagger step, then the right knee and left foot on the ground",
                  "knee": "right knee touches the floor at about 1.2 s"},
        hints=dict(cutoff_hz=8.0, foot_lock="detect", root_motion="root", fingers={"L": 80, "R": 30}),
        checks=[
            dict(id="head_snap", metric="speed", points=["nose"], phase="hit", agg="max", op=">=", value=1.0,
                 what="the head moves fast (>= 1 m/s) in the first second"),
            dict(id="knee_down", metric="height", points=["left_knee|right_knee"], phase="down", agg="median",
                 op="<=", value=0.12, what="one knee on the floor at the end"),
            dict(id="hips_low", metric="height", points=["hip_c"], phase="down", agg="median", op="<=", value=0.75,
                 what="hips low (kneeling)"),
        ]),
    dict(
        id="move06", folder="move06_rise_hair_bow", name="rise_hair_bow",
        description="Rise from one knee, push the hair back with one hand, lift the bow again",
        shots=["A15"], heroes=["arjuna"], expected_s=(2.0, 4.0),
        phases={"start": dict(kind="first", seconds=0.4), "push": dict(kind="argmin",
                metric=dict(metric="dist", points=["hand_r", "eye_c"]), window_s=0.2), "end": dict(kind="last", seconds=0.5)},
        key_times=[(0.0, "kneeling"), (0.6, "rises"), (1.4, "right hand pushes the hair back"), (2.2, "bow lifts"),
                   (3.0, "end, standing")],
        sides={"L": "bow comes up to the ready", "R": "pushes the hair back from the brow"},
        plants=[("knee_R", 0.0, 0.6), ("foot_L", 0.0, None), ("foot_R", 1.6, None)],
        contacts={"feet": "left foot planted throughout; right foot comes under him as he rises"},
        hints=dict(cutoff_hz=6.0, foot_lock="detect", root_motion="root", fingers={"L": 80, "R": 10},
                   anchors=[("R", "eye_c")]),
        checks=[
            dict(id="starts_kneeling", metric="height", points=["left_knee|right_knee"], phase="start", agg="median",
                 op="<=", value=0.15, what="starts with a knee on the floor"),
            dict(id="hand_to_hair", metric="dist", points=["hand_r", "eye_c"], phase="push", agg="min", op="<=",
                 value=0.20, what="the free hand passes the brow"),
            dict(id="ends_standing", metric="height", points=["hip_c"], phase="end", agg="median", op=">=", value=0.85,
                 what="standing at the end (hips >= 0.85 m)"),
            dict(id="bow_lifted", metric="height_rel", points=["left_wrist", "left_hip"], phase="end", agg="median",
                 op=">=", value=0.25, what="bow hand lifted above the hip"),
        ]),
    dict(
        id="move07", folder="move07_jump_wheel_heave", name="jump_wheel_heave",
        description='Jump down from a step, grab a low "wheel" and heave it up with the whole body',
        shots=["A16"], heroes=["karna"], expected_s=(3.0, 6.0),
        phases={"start": dict(kind="first", seconds=0.3), "grab": dict(kind="argmin",
                metric=dict(metric="height", points=["hand_r"]), window_s=0.2), "end": dict(kind="last", seconds=0.6)},
        key_times=[(0.0, "on the step"), (0.4, "jumps down"), (0.8, "lands, crouches"), (1.4, "grabs the wheel low"),
                   (2.0, "heaves with legs and back"), (3.5, "wheel up, strain")],
        sides={"L": "both hands on the wheel rim (no bow)", "R": "both hands on the wheel rim"},
        plants=[("foot_L", 0.8, None), ("foot_R", 0.8, None)],
        contacts={"feet": "on the step, flight, landing about 0.8 s, then planted wide"},
        hints=dict(cutoff_hz=8.0, foot_lock="detect", root_motion="root", fingers={"L": 85, "R": 85},
                   note="the floor is the ground he lands on; the step makes the start feet higher"),
        checks=[
            dict(id="starts_on_step", metric="height", points=["left_ankle|right_ankle"], phase="start", agg="median",
                 op=">=", value=0.15, what="feet start above the landing floor (on the step)"),
            dict(id="grab_low", metric="height", points=["hand_r"], phase="grab", agg="min", op="<=", value=0.55,
                 what="hands go low to grab the wheel"),
            dict(id="heave_up", metric="height", points=["hip_c"], phase="end", agg="median", op=">=", value=0.75,
                 what="body rises with the heave"),
        ]),
    dict(
        id="move08", folder="move08_wait_palm", name="wait_palm",
        description='Raise an open palm to say "wait", bow held low in the other hand',
        shots=["A17"], heroes=["karna"], expected_s=(2.0, 4.5),
        phases={"hold": dict(kind="still", point="hand_r", speed_max=0.12, min_s=0.8)},
        key_times=[(0.0, "bow low"), (0.5, "right palm rises toward Arjuna"), (1.2, "palm held"), (3.0, "end")],
        sides={"L": "bow held low, tip down", "R": "open palm raised, fingers up, facing the target"},
        plants=[("foot_L", 0.0, None), ("foot_R", 0.0, None)],
        contacts={"feet": "both planted"},
        hints=dict(cutoff_hz=6.0, foot_lock="both", root_motion="in_place", fingers={"L": 80, "R": 0}),
        checks=[
            dict(id="palm_raised", metric="height_rel", points=["hand_r", "right_shoulder"], phase="hold", agg="median",
                 op=">=", value=-0.15, what="palm at shoulder height or higher"),
            dict(id="palm_forward", metric="dir", points=["right_shoulder", "hand_r"], dir=(0, -1, 0), phase="hold",
                 agg="median", op=">=", value=0.3, what="the arm reaches forward (or toward the target), not to the side"),
            dict(id="bow_low", metric="height_rel", points=["left_wrist", "left_hip"], phase="hold", agg="median",
                 op="<=", value=0.10, what="bow hand stays low"),
            dict(id="held", metric="phase_len", phase="hold", op=">=", value=0.8, what="palm held still >= 0.8 s"),
        ]),
    dict(
        id="move09", folder="move09_charioteer_reins", name="charioteer_reins",
        description="Charioteer: hold reins in both hands, flick them, lean forward; then press one foot down hard",
        shots=["A05", "A13"], heroes=["krishna"], expected_s=(3.0, 6.0),
        phases={"press": dict(kind="last", seconds=1.5)},
        key_times=[(0.0, "reins in both hands, waist height"), (0.5, "flick"), (0.9, "leans forward"),
                   (2.5, "presses the right foot down hard"), (3.5, "end")],
        sides={"L": "rein hand", "R": "rein hand", "feet": "right foot stamps down at the end"},
        plants=[("foot_L", 0.0, None), ("foot_R", 0.0, 2.3), ("foot_R", 2.6, None)],
        contacts={"feet": "planted; the stamp lifts and drives one foot down at about 2.5 s"},
        hints=dict(cutoff_hz=8.0, foot_lock="detect", root_motion="in_place", fingers={"L": 85, "R": 85},
                   note="seated or standing? sai performs standing; the chariot shot can lower the torso"),
        checks=[
            dict(id="hands_together", metric="dist", points=["left_wrist", "right_wrist"], phase="all", agg="median",
                 op="<=", value=0.50, what="both hands forward on the reins (wrists <= 50 cm apart)"),
            dict(id="flick", metric="speed", points=["hand_r"], phase="all", agg="max", op=">=", value=1.0,
                 what="a visible rein flick (>= 1 m/s)"),
            dict(id="lean", metric="dir", points=["hip_c", "sh_c"], dir=(0, -1, 0), phase="all", agg="max", op=">=",
                 value=0.12, what="leans forward at some point"),
            dict(id="stamp", metric="vz", points=["right_ankle|left_ankle"], phase="press", agg="min", op="<=",
                 value=-0.4, what="one foot driven down at >= 0.4 m/s"),
        ]),
    dict(
        id="move10", folder="move10_lower_bow", name="lower_bow",
        description="Lower the bow slowly after a shot and stand still, no celebration",
        shots=["A20", "A22"], heroes=["arjuna", "karna"], expected_s=(3.0, 6.0),
        phases={"start": dict(kind="first", seconds=0.4), "still": dict(kind="still", point="hand_l", speed_max=0.06,
                min_s=1.0), "end": dict(kind="last", seconds=0.8)},
        key_times=[(0.0, "after the shot, bow still up"), (0.5, "bow lowers slowly (2 s)"), (2.5, "stands still"),
                   (4.0, "end")],
        sides={"L": "bow lowers slowly to his side", "R": "string hand drops and hangs", "head": "level, looking ahead"},
        plants=[("foot_L", 0.0, None), ("foot_R", 0.0, None)],
        contacts={"feet": "both planted, no step"},
        hints=dict(cutoff_hz=5.0, foot_lock="both", root_motion="in_place", fingers={"L": 80, "R": 15}),
        checks=[
            dict(id="starts_up", metric="height_rel", points=["left_wrist", "left_shoulder"], phase="start",
                 agg="median", op=">=", value=-0.20, what="bow starts near shoulder height"),
            dict(id="ends_low", metric="height_rel", points=["left_wrist", "left_hip"], phase="end", agg="median",
                 op="<=", value=0.05, what="bow ends low, at the hip or below"),
            dict(id="slow", metric="speed", points=["hand_l"], phase="all", agg="max", op="<=", value=1.2,
                 what="slow, no flourish (bow hand never over 1.2 m/s)"),
            dict(id="stands_still", metric="phase_len", phase="still", op=">=", value=1.0,
                 what="stands still for at least 1 s"),
        ]),
]

BY_ID = {m["id"]: m for m in MOVES}
BY_FOLDER = {m["folder"]: m for m in MOVES}


def get(key):
    """a move by id (move02), folder (move02_full_draw), name (full_draw) or number (2)"""
    if isinstance(key, int):
        key = f"move{key:02d}"
    k = str(key).lower()
    for m in MOVES:
        if k in (m["id"], m["folder"], m["name"]):
            return m
    mm = re.match(r"move(\d+)", k)
    if mm and f"move{int(mm.group(1)):02d}" in BY_ID:
        return BY_ID[f"move{int(mm.group(1)):02d}"]
    raise KeyError(key)


def select(spec):
    """'all', 'move02', '2,5', 'move01_salute,move10' -> list of moves"""
    if spec in (None, "", "all"):
        return list(MOVES)
    return [get(int(p) if p.strip().isdigit() else p.strip()) for p in str(spec).split(",") if p.strip()]


def find_move_folder(clips_dir, move):
    """the folder for a move under clips_dir: exact name first, then anything starting moveNN (case-insensitive)"""
    root = pathlib.Path(clips_dir)
    exact = root / move["folder"]
    if exact.is_dir():
        return exact
    for p in sorted(root.iterdir()) if root.is_dir() else []:
        if p.is_dir() and p.name.lower().startswith(move["id"]):
            return p
    return None


def expected_frames(move, fps):
    lo, hi = move["expected_s"]
    return int(round(lo * fps)), int(round(hi * fps))


# ---- evaluating checks -------------------------------------------------------------------------------------------------------
def _series(X, fs, spec):
    """(F,) per-frame value of a metric spec over the landmark array"""
    pts = spec.get("points", [])
    if pts and "|" in pts[0]:                            # either of two points: the lower value per frame
        alts = pts[0].split("|")
        vals = [_series(X, fs, dict(spec, points=[a] + pts[1:])) for a in alts]
        return np.nanmin(np.stack(vals), axis=0)
    m = spec["metric"]
    if m == "dist":
        return np.linalg.norm(rc.point(X, pts[0]) - rc.point(X, pts[1]), axis=1)
    if m == "angle":
        return rc.joint_angle(X, *pts)
    if m == "height":
        return rc.point(X, pts[0])[:, 2]
    if m == "height_rel":
        return rc.point(X, pts[0])[:, 2] - rc.point(X, pts[1])[:, 2]
    if m in ("speed", "peaks"):
        return rc.speed(X, pts[0], fs)
    if m == "vz":
        p = rc.point(X, pts[0])[:, 2]
        v = np.gradient(p) * fs if len(p) > 1 else np.zeros_like(p)
        return v
    if m == "dir":
        d = rc._unit(rc.point(X, pts[1]) - rc.point(X, pts[0]))
        return d @ rc._unit(np.asarray(spec["dir"], float))
    raise ValueError(m)


def find_phases(move, X, fs):
    """{phase name: (start, stop) frames} found in this take (missing phases are left out)"""
    F = len(X)
    out = {"all": (0, F), "start": (0, min(F, int(0.5 * fs))), "end": (max(0, F - int(0.5 * fs)), F)}
    pending = dict(move.get("phases", {}))
    for _ in range(3):                                   # 'after'/'before' phases refer to others
        for name, ph in list(pending.items()):
            k = ph["kind"]
            if k == "first":
                out[name] = (0, min(F, int(ph["seconds"] * fs)))
            elif k == "last":
                out[name] = (max(0, F - int(ph["seconds"] * fs)), F)
            elif k == "still":
                r = rc.longest_still(rc.speed(X, ph["point"], fs, span_s=0.1), fs, ph["speed_max"])
                if r and (r[1] - r[0]) >= 0.25 * fs:
                    out[name] = r
            elif k in ("argmin", "argmax"):
                s = _series(X, fs, ph["metric"])
                if np.isfinite(s).any():
                    i = int(np.nanargmin(s) if k == "argmin" else np.nanargmax(s))
                    w = int(ph.get("window_s", 0.2) * fs)
                    out[name] = (max(0, i - w), min(F, i + w + 1))
            elif k in ("after", "before"):
                if ph["phase"] not in out:
                    continue
                s, e = out[ph["phase"]]
                n = int(ph["seconds"] * fs)
                out[name] = (e, min(F, e + n)) if k == "after" else (max(0, s - n), s)
            pending.pop(name)
    return out


def _peaks(v, thresh, fs, min_gap_s=0.25):
    above = v > thresh
    n, last = 0, -10 ** 9
    for s, e in rc._runs(above):
        if s - last >= min_gap_s * fs:
            n += 1
        last = e
    return n


def evaluate_checks(move, X, fs):
    """run the move's acceptance checks on hero-frame landmarks (after retarget). Returns a list of result dicts
    (id, what, value, pass) and the phases used."""
    phases = find_phases(move, X, fs)
    results = []
    for c in move["checks"]:
        r = dict(id=c["id"], what=c["what"], op=c["op"], target=c["value"] if c["op"] != "between" else [c["value"], c["value2"]])
        ph = c.get("phase", "all")
        if c["metric"] == "duration":
            val = len(X) / fs
        elif ph not in phases:
            r.update(value=None, passed=False, note=f"phase '{ph}' not found in this take")
            results.append(r); continue
        else:
            s, e = phases[ph]
            if c["metric"] == "phase_len":
                val = (e - s) / fs
            elif c["metric"] == "peaks":
                val = _peaks(_series(X, fs, c)[s:e], c["value2"], fs)
            else:
                seg = _series(X, fs, c)[s:e]
                seg = seg[np.isfinite(seg)]
                if not len(seg):
                    r.update(value=None, passed=False, note="no data"); results.append(r); continue
                val = float({"median": np.median, "min": np.min, "max": np.max, "mean": np.mean}[c.get("agg", "median")](seg))
        if c["op"] == "<=":
            ok = val <= c["value"]
        elif c["op"] == ">=":
            ok = val >= c["value"]
        else:
            ok = c["value"] <= val <= c["value2"]
        r.update(value=round(float(val), 4), passed=bool(ok), phase=ph,
                 frames=list(phases.get(ph, (0, len(X)))) if ph != "all" else [0, len(X)])
        results.append(r)
    dur = len(X) / fs
    lo, hi = move["expected_s"]
    results.append(dict(id="duration", what=f"take length within {lo}-{hi} s (after trimming)", op="between",
                        target=[lo, hi], value=round(dur, 3), passed=bool(lo <= dur <= hi)))
    return results, {k: [int(v[0]), int(v[1])] for k, v in phases.items()}


def plant_report(move, X, fs, floor_z=0.0):
    """for each expected plant, the share of its interval where the foot or knee was found on the floor"""
    out = []
    F = len(X)
    for what, s0, s1 in move.get("plants", []):
        part, side = what.split("_")
        if part == "foot":
            on = rc.detect_contacts(X, fs, side, floor_z=floor_z)
        else:
            k = rc.point(X, f"{'left' if side == 'L' else 'right'}_knee")
            on = (k[:, 2] - floor_z < 0.10) & (rc._speed(k, fs, 0.1) < 0.3)
        a = min(F, int(round(s0 * fs))); b = F if s1 is None else min(F, int(round(s1 * fs)))
        found = float(on[a:b].mean()) if b > a else float("nan")
        runs = [[round(float(x) / fs, 2), round(float(y) / fs, 2)] for x, y in rc._runs(on)]
        out.append({"what": what, "expected_s": [s0, s1], "found_pct": round(100 * found, 1) if b > a else None,
                    "detected_runs_s": runs[:8]})
    return out


def draw_hand(X):
    """which hand drew in an archery take: 'R' when the right hand came closer to the face than the left. For a
    left-handed take (performer drew with the left), mirror it (retarget_core.mirror) so the hero draws right."""
    dr = np.nanmin(np.linalg.norm(rc.point(X, "hand_r") - rc.point(X, "mouth_c"), axis=1))
    dl = np.nanmin(np.linalg.norm(rc.point(X, "hand_l") - rc.point(X, "mouth_c"), axis=1))
    return "R" if dr <= dl else "L"


ARCHERY = {"move02", "move03", "move04"}
