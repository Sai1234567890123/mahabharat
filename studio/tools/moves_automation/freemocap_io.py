"""Read FreeMoCap output and bring it into the hero frame; clap sync and camera offset checks. Pure numpy, no bpy.

What we assume FreeMoCap writes (state of FreeMoCap 1.x; check one real session before trusting it):
  <session>/output_data/mediapipe_body_3d_xyz.npy   float array (frames, 33, 3), MediaPipe pose order, millimetres,
                                                    in the ChArUco board's world frame (NaN where a point was lost)
  <session>/output_data/mediapipe_body_3d_xyz.csv   the same, one row per frame, columns like nose_x, nose_y, nose_z, ...
  newer builds name the tracker in the file: <tracker>_body_3d_xyz.npy (e.g. mediapipe_body_3d_xyz.npy, rtmpose_...);
  the old 0.x layout mediapipe3dData_numFrames_numTrackedPoints_spatialXYZ.npy (body + hands + face) is also read,
  keeping the first 33 points.
  output_data/raw_data/mediapipe_2dData_numCams_numFrames_numTrackedPoints_pixelXY.npy   (cams, frames, points, 2):
                                                    the per-camera 2-D tracks used here for the sync check.
Which way is up depends on how the board lay during calibration (FreeMoCap can also re-orient the data to the
ground). So to_hero_frame() finds up from the body itself unless told, then turns the performer to face -Y.

Hero frame: metres, +Z up, hero front -Y, his left +X (anim_lib / moves.py convention).
"""
from __future__ import annotations

import csv
import math
import pathlib

import numpy as np

from retarget_core import IDX, MP33, point, _unit, _runs

BODY_PATTERNS = ["mediapipe_body_3d_xyz.npy", "*_body_3d_xyz.npy", "mediapipe_body_3d_xyz.csv", "*_body_3d_xyz.csv",
                 "mediapipe3dData_numFrames_numTrackedPoints_spatialXYZ.npy"]
TWO_D_PATTERNS = ["mediapipe_2dData_numCams_numFrames_numTrackedPoints_pixelXY.npy", "*_2dData_*pixelXY.npy"]


def find_body_file(folder):
    """the 3-D body file of a FreeMoCap session folder (searched recursively, output_data/ first), or None"""
    folder = pathlib.Path(folder)
    if folder.is_file():
        return folder
    for pat in BODY_PATTERNS:
        hits = sorted(folder.rglob(pat), key=lambda p: ("output_data" not in p.parts, len(p.parts), str(p)))
        hits = [h for h in hits if "2dData" not in h.name and "reprojection" not in h.name]
        if hits:
            return hits[0]
    return None


def find_2d_file(folder):
    folder = pathlib.Path(folder)
    for pat in TWO_D_PATTERNS:
        hits = sorted(folder.rglob(pat))
        if hits:
            return hits[0]
    return None


def _load_csv(path):
    with open(path, newline="") as f:
        rows = list(csv.reader(f))
    if not rows:
        raise ValueError(f"empty csv: {path}")
    head = [h.strip().lower() for h in rows[0]]
    has_header = any(c.endswith(("_x", "_y", "_z")) for c in head)
    data = rows[1:] if has_header else rows
    arr = np.array([[float(v) if v.strip() not in ("", "nan", "NaN") else np.nan for v in r] for r in data if r], float)
    if has_header:
        cols = []
        for n in MP33:
            for ax in "xyz":
                key = f"{n}_{ax}"
                cands = [i for i, h in enumerate(head) if h == key or h.endswith("_" + key) or h == f"body_{key}"]
                if not cands:
                    raise ValueError(f"column {key} missing in {path}")
                cols.append(cands[0])
        arr = arr[:, cols]
    else:
        arr = arr[:, :99]
    return arr.reshape(len(arr), 33, 3)


def load_body_3d(path):
    """(frames, 33, 3) float array in the file's own units and axes"""
    path = pathlib.Path(path)
    if path.is_dir():
        f = find_body_file(path)
        if f is None:
            raise FileNotFoundError(f"no FreeMoCap body file under {path} (looked for {', '.join(BODY_PATTERNS)})")
        path = f
    if path.suffix == ".csv":
        X = _load_csv(path)
    else:
        X = np.load(path).astype(float)
    if X.ndim == 2 and X.shape[1] >= 99:
        X = X[:, :99].reshape(len(X), 33, 3)
    if X.ndim != 3 or X.shape[2] != 3 or X.shape[1] < 33:
        raise ValueError(f"unexpected shape {X.shape} in {path}; want (frames, 33, 3)")
    return X[:, :33].copy()


def detect_units(X):
    """'mm' or 'm' from the median shoulder width (about 0.35 m on an adult)"""
    w = np.nanmedian(np.linalg.norm(X[:, IDX["left_shoulder"]] - X[:, IDX["right_shoulder"]], axis=1))
    return "mm" if w > 5 else "m"


AXES = {"x": (1, 0, 0), "-x": (-1, 0, 0), "y": (0, 1, 0), "-y": (0, -1, 0), "z": (0, 0, 1), "-z": (0, 0, -1)}


def estimate_up(X):
    """the up direction from the body (median of ankles-to-shoulders), as a unit vector in the data's axes"""
    feet = 0.5 * (point(X, "left_ankle") + point(X, "right_ankle"))
    v = point(X, "sh_c") - feet
    v = v[np.isfinite(v).all(1)]
    if not len(v):
        raise ValueError("no frame with shoulders and ankles to find up from")
    return _unit(np.median(_unit(v), axis=0))


def rot_between(a, b):
    """rotation matrix taking unit vector a onto b"""
    a = _unit(np.asarray(a, float)); b = _unit(np.asarray(b, float))
    v = np.cross(a, b); c = float(np.dot(a, b))
    if c < -0.999999:                                    # opposite: turn 180 about any perpendicular axis
        p = np.cross(a, [1, 0, 0]) if abs(a[0]) < 0.9 else np.cross(a, [0, 1, 0])
        p = _unit(p)
        return 2 * np.outer(p, p) - np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)


def rot_z(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def to_hero_frame(X, units="auto", up="auto", snap_up=True, face_front=True, heading_frames=30, center=True):
    """FreeMoCap array -> hero frame (metres, Z up, performer facing -Y at the start, hips over the origin).

    units: 'mm', 'm' or 'auto'.  up: 'auto' (from the body) or an axis name like 'z', '-y'.
    snap_up: with 'auto', snap to the nearest data axis when within 20 degrees (a board on the floor gives exact axes;
    a body lean would otherwise tilt the whole take).  face_front: turn about Z so the median heading of the first
    heading_frames frames faces -Y (later turns in the take are kept).  center: hips' start XY -> origin.
    Returns (array, info) where info records every step so a report can show it."""
    X = np.asarray(X, float)
    info = {}
    u = detect_units(X) if units == "auto" else units
    scale = 0.001 if u == "mm" else 1.0
    info["units"] = u
    Y = X * scale
    if up == "auto":
        upv = estimate_up(Y)
        if snap_up:
            best = max(AXES, key=lambda k: float(np.dot(AXES[k], upv)))
            if math.degrees(math.acos(min(1.0, float(np.dot(AXES[best], upv))))) < 20:
                upv = np.array(AXES[best], float)
                info["up_axis"] = best
        info["up_vector"] = [round(float(c), 4) for c in upv]
    else:
        upv = np.array(AXES[up], float); info["up_axis"] = up
    R = rot_between(upv, (0, 0, 1))
    Y = Y @ R.T
    if face_front:
        lat = point(Y, "left_hip") - point(Y, "right_hip")
        lat = lat[:heading_frames][np.isfinite(lat[:heading_frames]).all(1)]
        if len(lat):
            front = np.cross(np.median(_unit(lat), axis=0), (0, 0, 1))     # his left x up = his front
            yaw = math.degrees(math.atan2(front[0], -front[1]))            # 0 when front is -Y
            Y = Y @ rot_z(-yaw).T
            R = rot_z(-yaw) @ R
            info["yaw_removed_deg"] = round(yaw, 2)
    if center:
        hc = point(Y, "hip_c")
        ok = np.isfinite(hc).all(1)
        if ok.any():
            c0 = hc[np.argmax(ok)].copy(); c0[2] = 0
            Y = Y - c0
            info["centre_offset_m"] = [round(float(v), 4) for v in -c0]
    info["rotation"] = [[round(float(v), 6) for v in r] for r in R]
    return Y, info


# ---- clap sync ---------------------------------------------------------------------------------------------------------------
def wrist_speed(X, fs):
    """(F,) mean speed of the two wrists (units per second); works for 3-D (F, 33, 3) or 2-D (F, 33, 2) tracks"""
    X = np.asarray(X, float)
    w = X[:, [IDX["left_wrist"], IDX["right_wrist"]]]
    v = np.zeros(len(X))
    if len(X) > 2:
        v[1:-1] = np.nanmean(np.linalg.norm(w[2:] - w[:-2], axis=-1), axis=1) * fs / 2
        v[0], v[-1] = v[1], v[-2]
    return np.nan_to_num(v)


def clap_frame(X, fs, search_s=5.0, max_gap=0.15):
    """frame (float, sub-frame) of the sync clap: the moment the hands meet, right after the fastest closing of the two
    wrists, where they come within max_gap metres (40 % of the shoulder width for millimetre data).
    The moment is where a straight line fitted to the fast closing reaches the distance the hands settle at, which
    is steadier under jitter than the single closest frame. Searches the first search_s seconds.
    Returns (frame, closing speed) or (None, 0) when no clap is found."""
    X = np.asarray(X, float)
    n = min(len(X), int(search_s * fs))
    L, Rw = X[:n, IDX["left_wrist"]], X[:n, IDX["right_wrist"]]
    d = np.linalg.norm(L - Rw, axis=1)
    sw = np.nanmedian(np.linalg.norm(X[:n, IDX["left_shoulder"]] - X[:n, IDX["right_shoulder"]], axis=1))
    thresh = 0.4 * sw if sw > 5 else max_gap
    if not np.isfinite(d).any():
        return None, 0.0
    d = np.where(np.isfinite(d), d, np.nanmax(d))
    closing = np.zeros(n); closing[1:] = -(np.diff(d)) * fs
    cs = np.convolve(np.pad(closing, 1, mode="edge"), [0.25, 0.5, 0.25], mode="valid")
    best, best_score = None, 0.0
    order = np.argsort(-cs)
    tried = 0
    for ip in order:
        if cs[ip] <= 0 or tried > 8:
            break
        tried += 1
        lo = ip
        while lo > 0 and cs[lo - 1] > 0.5 * cs[ip]:
            lo -= 1
        hi = ip
        while hi < n - 1 and cs[hi + 1] > 0.5 * cs[ip]:
            hi += 1
        after = d[hi + 1:hi + 1 + max(3, int(0.07 * fs))]
        if not len(after) or np.median(after) > thresh:
            continue                                     # the hands did not meet: not a clap
        floor = float(np.median(after))
        t = np.arange(lo - 1, hi + 1)
        t = t[(t >= 0) & (t < n)]
        if len(t) >= 2:
            b, a = np.polyfit(t, d[t], 1)
            c = (floor - a) / b if b < 0 else float(hi)
            c = float(np.clip(c, lo - 1, hi + 2))
        else:
            c = float(hi)
        if cs[ip] > best_score:
            best, best_score = c, float(cs[ip])
        break
    return best, best_score


def estimate_offset(sig_a, sig_b, max_lag):
    """frames by which signal b lags a (b[t] ~ a[t - lag]), by normalised cross-correlation with a parabolic
    sub-frame peak. Returns (lag, peak correlation 0..1)."""
    a = np.nan_to_num(np.asarray(sig_a, float)); b = np.nan_to_num(np.asarray(sig_b, float))
    a = (a - a.mean()) / (a.std() + 1e-12); b = (b - b.mean()) / (b.std() + 1e-12)
    lags = np.arange(-max_lag, max_lag + 1)
    cc = np.empty(len(lags))
    for k, L in enumerate(lags):
        if L >= 0:
            x, y = a[:len(a) - L] if L else a, b[L:]
        else:
            x, y = a[-L:], b[:len(b) + L]
        m = min(len(x), len(y))
        cc[k] = float(np.dot(x[:m], y[:m]) / m) if m > 10 else -1
    i = int(np.argmax(cc))
    lag = float(lags[i])
    if 0 < i < len(cc) - 1:
        den = cc[i - 1] - 2 * cc[i] + cc[i + 1]
        if abs(den) > 1e-12:
            lag += float(np.clip(0.5 * (cc[i - 1] - cc[i + 1]) / den, -0.5, 0.5))
    return lag, float(cc[i])


def camera_offsets(tracks, fs, max_lag_s=2.0, search_s=5.0):
    """offset of each camera against camera 0, from per-camera tracks (cams, frames, 33, 2 or 3).
    3-D tracks: the clap frame in each (sharpest). 2-D pixel tracks: the wrists overlap in a side view, so the clap
    cannot be found from their distance; the timing comes from the cross-correlation of each camera's wrist speed
    (normalised per camera), which the clap's spike dominates.
    Returns a list of dicts: camera, offset_frames (this camera's events minus camera 0's; negative = this camera
    started later), offset_s, method, confidence. After a correct sync (FreeMoCap's audio sync, or trimming the clips)
    every offset should be 0 +- 1 frame."""
    tracks = np.asarray(tracks, float)
    out = [{"camera": 0, "offset_frames": 0.0, "offset_s": 0.0, "method": "reference", "confidence": 1.0}]
    is3d = tracks.shape[-1] == 3
    claps = [clap_frame(t, fs, search_s)[0] for t in tracks] if is3d else [None] * len(tracks)
    sig0 = wrist_speed(tracks[0], fs)
    for c in range(1, len(tracks)):
        if claps[0] is not None and claps[c] is not None:
            lag, conf, how = claps[c] - claps[0], 1.0, "clap"
        else:
            # estimate_offset: b[t] ~ a[t - lag], so an event at frame T in camera 0 is at T + lag in this camera
            lag, conf = estimate_offset(sig0, wrist_speed(tracks[c], fs), int(max_lag_s * fs)); how = "xcorr"
        out.append({"camera": c, "offset_frames": round(float(lag), 2), "offset_s": round(float(lag) / fs, 4),
                    "method": how, "confidence": round(float(conf), 3)})
    return out


def ffmpeg_trim_hint(offsets, fs, names=None):
    """shell lines that trim the late-starting clips so every camera starts on the same instant"""
    lines = []
    base = min(o["offset_frames"] for o in offsets)
    for o in offsets:
        cut = (o["offset_frames"] - base) / fs
        if cut > 0.5 / fs:
            n = names[o["camera"]] if names else f"cam{o['camera']}.mp4"
            lines.append(f'ffmpeg -ss {cut:.4f} -i "{n}" -c:v libx264 -crf 16 -c:a copy "synced_{pathlib.Path(n).name}"')
    return lines


def load_2d(path):
    """(cams, frames, points, 2) per-camera pixel tracks from a FreeMoCap session folder or file"""
    p = pathlib.Path(path)
    if p.is_dir():
        f = find_2d_file(p)
        if f is None:
            raise FileNotFoundError(f"no 2-D data under {p}")
        p = f
    a = np.load(p).astype(float)
    if a.ndim != 4:
        raise ValueError(f"unexpected 2-D shape {a.shape}")
    return a[..., :33, :2]
