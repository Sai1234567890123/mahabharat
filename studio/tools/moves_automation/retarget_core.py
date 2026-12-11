"""Pure-numpy core of the FreeMoCap -> Rigify retarget (no bpy, no scipy needed; scipy is used when installed).

Everything works on landmark arrays shaped (frames, 33, 3) in MediaPipe pose order, already in the hero frame
(metres, +Z up, hero front -Y, his left +X; see freemocap_io.to_hero_frame). The steps, in the order the CLI runs them:

  fill_gaps            NaN runs up to max_gap frames -> linear or cubic (longer runs stay NaN and are reported)
  reject_outliers      Hampel filter on positions (teleporting single frames -> NaN, then refilled)
  smooth               zero-phase Butterworth low-pass (scipy if installed, else the same 2nd-order filter in numpy);
                       savgol and one_euro are there as alternatives
  floor_align          lowest foot point (robust percentile) -> z = 0
  normalize_bone_lengths   re-builds the landmarks along the captured directions with the hero's segment lengths
  detect_contacts / foot_lock   planted feet held still, legs re-solved with two-bone IK
  bone_rotations       world rotations (hero frame) for each Rigify FK bone, from landmark vector pairs (TRIAD),
                       so R_pose(bone) = Q(bone) @ R_rest(bone) in armature space
  mirror               swap left/right and flip X (for a take filmed with the bow in the wrong hand)
  quality metrics      jitter RMS, % gaps filled, bone-length variation, foot slide

Rotations are 3x3 matrices; quaternions are (w, x, y, z) like Blender's.
"""
from __future__ import annotations

import math
import warnings
from dataclasses import dataclass, field

import numpy as np

try:                                                    # optional: the same filter, just faster and better tested
    from scipy.signal import butter as _sp_butter, filtfilt as _sp_filtfilt
    HAVE_SCIPY = True
except Exception:                                       # pragma: no cover - depends on the machine
    HAVE_SCIPY = False

# ---- MediaPipe pose (BlazePose 33) landmark order, as FreeMoCap writes it -------------------------------------------------
MP33 = ["nose", "left_eye_inner", "left_eye", "left_eye_outer", "right_eye_inner", "right_eye", "right_eye_outer",
        "left_ear", "right_ear", "mouth_left", "mouth_right", "left_shoulder", "right_shoulder", "left_elbow",
        "right_elbow", "left_wrist", "right_wrist", "left_pinky", "right_pinky", "left_index", "right_index",
        "left_thumb", "right_thumb", "left_hip", "right_hip", "left_knee", "right_knee", "left_ankle", "right_ankle",
        "left_heel", "right_heel", "left_foot_index", "right_foot_index"]
IDX = {n: i for i, n in enumerate(MP33)}
# MediaPipe's "left" is the subject's own left, which is the hero's left (+X)
MIRROR_PERM = [IDX[n.replace("left_", "TMP_").replace("right_", "left_").replace("TMP_", "right_")] for n in MP33]
FOOT_POINTS = {"L": ["left_ankle", "left_heel", "left_foot_index"], "R": ["right_ankle", "right_heel", "right_foot_index"]}
FACE_POINTS = [n for n in MP33[:11]]

# ---- derived points ---------------------------------------------------------------------------------------------------------
DERIVED = {
    "hip_c": ("left_hip", "right_hip"), "sh_c": ("left_shoulder", "right_shoulder"), "ear_c": ("left_ear", "right_ear"),
    "eye_c": ("left_eye", "right_eye"), "mouth_c": ("mouth_left", "mouth_right"),
    "hand_l": ("left_index", "left_pinky"), "hand_r": ("right_index", "right_pinky"),
}


def point(X, name):
    """(F, 3) trajectory of a landmark or a derived midpoint"""
    if name in IDX:
        return X[:, IDX[name]]
    a, b = DERIVED[name]
    return 0.5 * (X[:, IDX[a]] + X[:, IDX[b]])


# ============================================================================================================================
# 1. gaps, outliers, smoothing
# ============================================================================================================================
def _runs(mask):
    """[(start, stop)) runs of True in a 1-D bool array"""
    d = np.diff(np.concatenate([[0], mask.astype(np.int8), [0]]))
    return list(zip(np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]))


def fill_gaps(X, max_gap=12, method="cubic"):
    """fill NaN runs of up to max_gap frames per landmark (all 3 axes together).

    linear: straight line between the frames either side; cubic: Hermite spline whose end tangents are the
    finite-difference velocities just outside the gap (keeps the motion's speed through a short dropout).
    Runs that touch the start or end are held at the nearest good value when <= max_gap.
    Returns (filled copy, bool mask (F, J) of frames that were filled)."""
    X = np.array(X, dtype=float, copy=True)
    F, J = X.shape[:2]
    filled = np.zeros((F, J), bool)
    for j in range(J):
        bad = ~np.isfinite(X[:, j]).all(1)
        if not bad.any() or bad.all():
            continue
        for s, e in _runs(bad):
            n = e - s
            if n > max_gap:
                continue
            if s == 0 or e == F:                          # edge: hold
                X[s:e, j] = X[e if s == 0 else s - 1, j]
                filled[s:e, j] = True
                continue
            p0, p1 = X[s - 1, j], X[e, j]
            u = (np.arange(1, n + 1) / (n + 1))[:, None]
            if method == "linear" or s < 2 or e + 1 >= F or not (np.isfinite(X[s - 2, j]).all() and np.isfinite(X[e + 1, j]).all()):
                X[s:e, j] = p0 + (p1 - p0) * u
            else:
                L = n + 1                                  # tangents in "per gap" units
                m0 = (X[s - 1, j] - X[s - 2, j]) * L
                m1 = (X[e + 1, j] - X[e, j]) * L
                h00 = 2 * u ** 3 - 3 * u ** 2 + 1; h10 = u ** 3 - 2 * u ** 2 + u
                h01 = -2 * u ** 3 + 3 * u ** 2; h11 = u ** 3 - u ** 2
                X[s:e, j] = h00 * p0 + h10 * m0 + h01 * p1 + h11 * m1
            filled[s:e, j] = True
    return X, filled


def reject_outliers(X, window=7, k=4.0, min_dev=0.06, method="both", fs=60.0, z=6.0):
    """mark bad single-frame detections as NaN (then fill_gaps refills them). Returns (copy with NaNs, bool mask (F, J)).

    hampel:   a frame more than k robust sigmas (and more than min_dev metres) from the rolling median of its
              neighbours. A rolling median follows a fast but smooth movement (a clap, a release), so those pass.
    velocity: a frame whose incoming and outgoing velocities are both over z robust (median/MAD) z-scores of that
              landmark's speed and point opposite ways: a jump out and straight back, which no limb does in 1/60 s.
    both:     velocity first, then hampel (default)."""
    X = np.array(X, dtype=float, copy=True)
    F, J = X.shape[:2]
    bad = np.zeros((F, J), bool)
    if method in ("velocity", "both") and F > 3:
        v = np.diff(X, axis=0) * fs                                    # (F-1, J, 3): v[i] from frame i to i+1
        sp = np.linalg.norm(v, axis=-1)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            med = np.nanmedian(sp, axis=0); mad = np.nanmedian(np.abs(sp - med), axis=0) * 1.4826
        zs = (sp - med) / np.maximum(mad, 0.05)                         # floor: 5 cm/s, so a still landmark is not fragile
        vin, vout = v[:-1], v[1:]                                        # around frames 1..F-2
        opposite = (vin * vout).sum(-1) < -0.5 * np.linalg.norm(vin, axis=-1) * np.linalg.norm(vout, axis=-1)
        spike = (zs[:-1] > z) & (zs[1:] > z) & opposite
        bad[1:-1] |= np.nan_to_num(spike, nan=False).astype(bool)
        X[bad] = np.nan
    if method in ("hampel", "both"):
        h = window // 2
        pad = np.pad(X, ((h, h), (0, 0), (0, 0)), mode="edge")
        win = np.stack([pad[i:i + F] for i in range(window)], 0)          # (W, F, J, 3)
        with warnings.catch_warnings():                                     # windows that are all NaN stay NaN
            warnings.simplefilter("ignore", RuntimeWarning)
            med = np.nanmedian(win, axis=0)
            mad = np.nanmedian(np.linalg.norm(win - med[None], axis=-1), axis=0)
        dev = np.linalg.norm(X - med, axis=-1)                              # (F, J)
        sigma = 1.4826 * mad
        hb = np.isfinite(dev) & (dev > np.maximum(k * sigma, min_dev))
        X[hb] = np.nan
        bad |= hb
    return X, bad


def butter2(cutoff, fs):
    """2nd-order Butterworth low-pass (b, a) by the bilinear transform, the same as scipy.signal.butter(2, ...)"""
    wc = math.tan(math.pi * cutoff / fs)
    k1 = math.sqrt(2) * wc; k2 = wc * wc
    a0 = 1 + k1 + k2
    b = np.array([k2, 2 * k2, k2]) / a0
    a = np.array([1, 2 * (k2 - 1) / a0, (1 - k1 + k2) / a0])
    return b, a


def _lfilter2(b, a, x, x0):
    """direct form II transposed, vectorised over columns; starts in steady state for a signal sitting at x0
    (as scipy's lfilter with lfilter_zi * x0)"""
    y = np.empty_like(x)
    z2 = (b[2] - a[2]) * x0
    z1 = (b[1] - a[1]) * x0 + z2
    for n in range(x.shape[0]):
        xn = x[n]
        yn = b[0] * xn + z1
        z1 = b[1] * xn - a[1] * yn + z2
        z2 = b[2] * xn - a[2] * yn
        y[n] = yn
    return y


def _filtfilt_np(b, a, x):
    """zero-phase forward-backward filter with odd padding (as scipy.signal.filtfilt, padlen 3*max(len(a),len(b)))"""
    padlen = min(3 * 3, x.shape[0] - 1)
    if padlen < 1:
        return x.copy()
    ext = np.concatenate([2 * x[:1] - x[padlen:0:-1], x, 2 * x[-1:] - x[-2:-padlen - 2:-1]], 0)
    y = _lfilter2(b, a, ext, ext[0])
    y = _lfilter2(b, a, y[::-1], y[-1])[::-1]
    return y[padlen:-padlen]


def savgol(X, window=9, order=3):
    """Savitzky-Golay smoothing along frames (numpy least squares; edges use the shrunken symmetric window)"""
    X = np.asarray(X, float)
    h = window // 2
    t = np.arange(-h, h + 1)
    A = np.vander(t, order + 1, increasing=True)
    coef = np.linalg.pinv(A)[0]                          # value at t = 0
    pad = np.pad(X, ((h, h),) + ((0, 0),) * (X.ndim - 1), mode="reflect")
    out = sum(coef[i] * pad[i:i + X.shape[0]] for i in range(window))
    return out


def one_euro(X, fs, min_cutoff=1.0, beta=4.0, d_cutoff=1.0):
    """One-Euro filter (Casiez et al. 2012), causal, vectorised over landmarks"""
    X = np.asarray(X, float)
    def alpha(c):
        r = 2 * math.pi * c / fs
        return r / (r + 1)
    y = np.empty_like(X); y[0] = X[0]; dx = np.zeros_like(X[0])
    ad = alpha(d_cutoff)
    for n in range(1, X.shape[0]):
        dxn = (X[n] - y[n - 1]) * fs
        dx = ad * dxn + (1 - ad) * dx
        c = min_cutoff + beta * np.abs(dx)
        r = 2 * math.pi * c / fs; a = r / (r + 1)
        y[n] = a * X[n] + (1 - a) * y[n - 1]
    return y


def smooth(X, fs, cutoff=6.0, method="butter"):
    """low-pass the landmark tracks. butter: zero-phase 2nd-order Butterworth at cutoff Hz (6 Hz is the usual
    biomechanics choice for whole-body motion at 60 fps; use 8-10 Hz for the snap of a release). NaNs must be filled
    first (they are left as they are, with the filter run on the finite stretches only)."""
    X = np.asarray(X, float)
    if method == "savgol":
        return savgol(X)
    if method == "one_euro":
        return one_euro(X, fs)
    shp = X.shape
    flat = X.reshape(shp[0], -1)
    out = flat.copy()
    good_cols = np.isfinite(flat).all(0)
    if HAVE_SCIPY:
        b, a = _sp_butter(2, cutoff / (fs / 2))
        if good_cols.any() and shp[0] > 9:
            out[:, good_cols] = _sp_filtfilt(b, a, flat[:, good_cols], axis=0)
    else:
        b, a = butter2(cutoff, fs)
        if good_cols.any() and shp[0] > 9:
            out[:, good_cols] = _filtfilt_np(b, a, flat[:, good_cols])
    for c in np.nonzero(~good_cols)[0]:                 # columns with long gaps: filter each finite run
        col = flat[:, c]
        for s, e in _runs(np.isfinite(col)):
            if e - s > 12:
                bb, aa = butter2(cutoff, fs)
                out[s:e, c] = _filtfilt_np(bb, aa, col[s:e, None])[:, 0]
    return out.reshape(shp)


def smooth_phased(X, fs, base_cutoff, segments=(), ramp_s=0.08):
    """zero-phase Butterworth whose cutoff changes along the take: base_cutoff everywhere, `cutoff` inside each
    segment (start, stop, cutoff) with a smoothstep ramp of ramp_s at both ends (later segments win where they
    overlap). Holds get a low cutoff (less jitter), releases and impacts a high one (the snap survives). Each distinct
    cutoff is run over the whole take once (zero phase, no edge lag) and the frames are blended between the two
    nearest cutoffs, in log frequency. Returns (smoothed copy, per-frame cutoff (F,))."""
    X = np.asarray(X, float)
    F = X.shape[0]
    c = np.full(F, float(base_cutoff))
    r = max(1, int(round(ramp_s * fs)))
    idx = np.arange(F)
    for s, e, cut in segments:
        s, e = int(max(0, s)), int(min(F, e))
        if e <= s:
            continue
        u = np.clip(np.minimum((idx - (s - r)) / r, ((e - 1 + r) - idx) / r), 0, 1)
        w = u * u * (3 - 2 * u)
        c = c + (float(cut) - c) * w
    levels = sorted(set(np.round(c, 4).tolist()) | {float(base_cutoff)})
    if len(levels) > 8:                                  # ramps make many levels: keep the corner ones
        levels = sorted(set([float(base_cutoff)] + [float(cut) for *_, cut in segments]))
    if len(levels) == 1:
        return smooth(X, fs, cutoff=levels[0]), c
    nyq = 0.5 * fs * 0.95
    versions = np.stack([smooth(X, fs, cutoff=min(L, nyq)) for L in levels])
    lg = np.log(np.asarray(levels))
    lc = np.log(np.clip(c, levels[0], levels[-1]))
    j = np.clip(np.searchsorted(lg, lc) - 1, 0, len(levels) - 2)
    u = ((lc - lg[j]) / np.maximum(lg[j + 1] - lg[j], 1e-12)).reshape((-1,) + (1,) * (X.ndim - 1))
    out = versions[j, idx] * (1 - u) + versions[j + 1, idx] * u
    return out, c


def resample(X, src_fps, dst_fps):
    """linear resample along frames (60 fps capture -> 24 fps project). Returns the new array."""
    X = np.asarray(X, float)
    if abs(src_fps - dst_fps) < 1e-9:
        return X.copy()
    F = X.shape[0]
    dur = (F - 1) / src_fps
    n = int(math.floor(dur * dst_fps + 1e-9)) + 1
    t = np.arange(n) / dst_fps * src_fps
    i0 = np.clip(np.floor(t).astype(int), 0, F - 1); i1 = np.clip(i0 + 1, 0, F - 1)
    u = (t - i0).reshape((-1,) + (1,) * (X.ndim - 1))
    return X[i0] * (1 - u) + X[i1] * u


# ============================================================================================================================
# 2. the hero's skeleton and bone-length normalisation
# ============================================================================================================================
def _default_rest():
    """Arjuna v4's rest joints (DEF bones of arjuna_hero_v4.blend, 1.85 m, A-pose, front -Y) as MediaPipe landmarks.
    Face points are placed from the head bone by proportion (the heroes' faces move by shape keys, not bones)."""
    P = {}
    for s, sx in (("left", 1), ("right", -1)):
        P[f"{s}_shoulder"] = (0.195 * sx, 0.0, 1.319)
        P[f"{s}_elbow"] = (0.320 * sx, -0.042, 1.115)
        P[f"{s}_wrist"] = (0.415 * sx, -0.108, 0.961)
        P[f"{s}_index"] = (0.462 * sx, -0.150, 0.885)
        P[f"{s}_pinky"] = (0.470 * sx, -0.098, 0.892)
        P[f"{s}_thumb"] = (0.430 * sx, -0.170, 0.905)
        P[f"{s}_hip"] = (0.093 * sx, 0.0, 0.954)
        P[f"{s}_knee"] = (0.122 * sx, -0.010, 0.506)
        P[f"{s}_ankle"] = (0.146 * sx, 0.044, 0.088)
        P[f"{s}_heel"] = (0.146 * sx, 0.075, 0.015)
        P[f"{s}_foot_index"] = (0.166 * sx, -0.175, 0.019)
        P[f"{s}_ear"] = (0.075 * sx, 0.000, 1.630)
        P[f"{s}_eye"] = (0.032 * sx, -0.085, 1.665)
        P[f"{s}_eye_inner"] = (0.018 * sx, -0.088, 1.665)
        P[f"{s}_eye_outer"] = (0.046 * sx, -0.080, 1.665)
        P[f"mouth_{s}"] = (0.024 * sx, -0.092, 1.575)
    P["nose"] = (0.0, -0.110, 1.620)
    return np.array([P[n] for n in MP33], float)


# landmark tree for bone-length normalisation: child <- parent (derived centres are rebuilt first)
SEGMENTS = [("left_hip", "hip_c"), ("right_hip", "hip_c"),
            ("left_shoulder", "sh_c"), ("right_shoulder", "sh_c")]
LIMBS = []
for _s in ("left", "right"):
    LIMBS += [(f"{_s}_elbow", f"{_s}_shoulder"), (f"{_s}_wrist", f"{_s}_elbow"), (f"{_s}_index", f"{_s}_wrist"),
              (f"{_s}_pinky", f"{_s}_wrist"), (f"{_s}_thumb", f"{_s}_wrist"), (f"{_s}_knee", f"{_s}_hip"),
              (f"{_s}_ankle", f"{_s}_knee"), (f"{_s}_heel", f"{_s}_ankle"), (f"{_s}_foot_index", f"{_s}_ankle")]
REPORT_SEGMENTS = [("left_shoulder", "left_elbow"), ("left_elbow", "left_wrist"), ("right_shoulder", "right_elbow"),
                   ("right_elbow", "right_wrist"), ("left_hip", "left_knee"), ("left_knee", "left_ankle"),
                   ("right_hip", "right_knee"), ("right_knee", "right_ankle"), ("left_shoulder", "right_shoulder"),
                   ("left_hip", "right_hip")]


@dataclass
class HeroSkeleton:
    """the hero's rest landmarks (33, 3) in the rig's armature space (metres, Z up, front -Y)"""
    name: str = "arjuna"
    rest: np.ndarray = field(default_factory=_default_rest)
    crown_z: float | None = None                     # top of the head (from the rig's head bone), when known

    def p(self, name):
        return point(self.rest[None], name)[0]

    def length(self, a, b):
        return float(np.linalg.norm(self.p(a) - self.p(b)))

    @property
    def height(self):
        if self.crown_z is not None:
            return float(self.crown_z - min(self.rest[:, 2].min(), 0.0))
        return float(self.rest[:, 2].max() - min(self.rest[:, 2].min(), 0.0)) + 0.17  # crown ~17 cm above the eyes

    @property
    def floor(self):
        return float(min(self.p(n)[2] for s in "LR" for n in FOOT_POINTS[s]))

    def scaled(self, factor, name=None):
        return HeroSkeleton(name or self.name, self.rest * factor)

    @classmethod
    def from_joints(cls, name, joints):
        """joints: {mediapipe_name: (x, y, z)} for any subset; the rest come from the default, scaled by height"""
        base = _default_rest()
        if "left_shoulder" in joints and "left_ankle" in joints:
            k = (joints["left_shoulder"][2] - joints["left_ankle"][2]) / (base[IDX["left_shoulder"], 2] - base[IDX["left_ankle"], 2])
            base = base * k
        for n, v in joints.items():
            base[IDX[n]] = v
        return cls(name, base)


def _unit(v):
    n = np.linalg.norm(v, axis=-1, keepdims=True)
    return v / np.where(n < 1e-12, 1.0, n)


def normalize_bone_lengths(X, skel: HeroSkeleton, root_scale=None):
    """rebuild the landmarks from the hip centre outwards: every segment keeps its captured direction and gets the
    hero's length. The hip-centre trajectory is scaled by root_scale (default: hero leg length / captured leg length),
    so a shorter performer's crouch becomes the hero's crouch. Returns (new landmarks, root_scale)."""
    X = np.asarray(X, float)
    Y = np.empty_like(X)
    hc = point(X, "hip_c"); sc = point(X, "sh_c"); ec = point(X, "ear_c")
    if root_scale is None:
        leg_cap = np.nanmedian(np.linalg.norm(point(X, "left_hip") - point(X, "left_knee"), axis=1)
                               + np.linalg.norm(point(X, "left_knee") - point(X, "left_ankle"), axis=1))
        leg_hero = skel.length("left_hip", "left_knee") + skel.length("left_knee", "left_ankle")
        root_scale = float(leg_hero / leg_cap) if np.isfinite(leg_cap) and leg_cap > 0 else 1.0
    hc0 = np.nanmedian(hc, axis=0) if np.isfinite(hc).any() else np.zeros(3)
    hc_new = hc0 * np.array([1, 1, 0]) + (hc - hc0 * np.array([1, 1, 0])) * root_scale
    sc_new = hc_new + _unit(sc - hc) * skel.length("hip_c", "sh_c")
    pos = {"hip_c": hc_new, "sh_c": sc_new}
    for c, p in SEGMENTS:
        pos[c] = pos[p] + _unit(point(X, c) - point(X, p)) * skel.length(c, p)
    for c, p in LIMBS:
        pos[c] = pos[p] + _unit(point(X, c) - point(X, p)) * skel.length(c, p)
    ec_new = sc_new + _unit(ec - sc) * skel.length("sh_c", "ear_c")
    # face: rigid-ish, scaled about the ear centre by the hero/capture ear-width ratio
    ew_cap = np.linalg.norm(point(X, "left_ear") - point(X, "right_ear"), axis=1, keepdims=True)
    k = skel.length("left_ear", "right_ear") / np.where(ew_cap < 1e-6, 1.0, ew_cap)
    for n in FACE_POINTS:
        pos[n] = ec_new + (point(X, n) - ec) * k
    for n in MP33:
        Y[:, IDX[n]] = pos[n]
    return Y, root_scale


SUBSTITUTE_PARENT = {}
for _s in ("left", "right"):
    SUBSTITUTE_PARENT.update({f"{_s}_heel": f"{_s}_ankle", f"{_s}_foot_index": f"{_s}_ankle", f"{_s}_index": f"{_s}_wrist",
                              f"{_s}_pinky": f"{_s}_wrist", f"{_s}_thumb": f"{_s}_wrist", f"{_s}_ear": "nose",
                              f"{_s}_eye": "nose", f"{_s}_eye_inner": "nose", f"{_s}_eye_outer": "nose",
                              f"{_s}_ankle": f"{_s}_knee"})
SUBSTITUTE_PARENT.update({"mouth_left": "nose", "mouth_right": "nose", "nose": "left_ear"})


def substitute_missing(X, skel: HeroSkeleton, min_valid=0.2):
    """landmarks found in under min_valid of the frames (a tracker that drops the heels, hands behind the body for a
    whole take) are rebuilt from a parent landmark with the hero's rest offset (scaled to the capture). They then
    move rigidly with the parent: the report lists them so nobody trusts them for detail. Returns (copy, names)."""
    X = np.array(X, float, copy=True)
    ok = np.isfinite(X).all(-1).mean(0)
    done = []
    k = 1.0
    try:
        cap = np.nanmedian(np.linalg.norm(point(X, "left_shoulder") - point(X, "right_shoulder"), axis=1))
        k = float(cap / skel.length("left_shoulder", "right_shoulder")) if np.isfinite(cap) and cap > 0 else 1.0
    except Exception:
        pass
    for n, par in SUBSTITUTE_PARENT.items():
        j, pj = IDX[n], IDX[par]
        if ok[j] < min_valid and ok[pj] >= min_valid:
            X[:, j] = X[:, pj] + (skel.rest[j] - skel.rest[pj]) * k
            done.append(n)
    return X, done


# ============================================================================================================================
# 3. floor, contacts, foot lock
# ============================================================================================================================
def foot_heights(X):
    """(F,) lowest foot landmark height per frame"""
    pts = [IDX[n] for s in "LR" for n in FOOT_POINTS[s]]
    return np.nanmin(X[:, pts, 2], axis=1)


def floor_align(X, percentile=2.0, floor_z=0.0):
    """shift Z so the lowest foot point (2nd percentile over the take, robust to a stray frame) sits at floor_z.
    Returns (shifted copy, the shift applied)."""
    X = np.asarray(X, float)
    lo = float(np.nanpercentile(foot_heights(X), percentile))
    out = X.copy(); out[..., 2] += floor_z - lo
    return out, floor_z - lo


def detect_contacts(X, fs, side, v_max=0.25, h_max=0.06, min_frames=None, floor_z=0.0):
    """(F,) bool: the foot is planted when its lowest point is within h_max of the floor and the foot centre moves
    slower than v_max m/s. Runs shorter than min_frames (default 0.1 s) are dropped."""
    pts = [IDX[n] for n in FOOT_POINTS[side]]
    c = np.nanmean(X[:, pts], axis=1)
    v = _speed(c, fs, 0.1)
    h = np.nanmin(X[:, pts, 2], axis=1) - floor_z
    m = (v < v_max) & (h < h_max)
    min_frames = int(round(0.1 * fs)) if min_frames is None else min_frames
    for s, e in _runs(m):
        if e - s < min_frames:
            m[s:e] = False
    return m


def foot_slide(X, contact, side):
    """horizontal drift of the foot centre during planted runs: (max drift in any run, mean per-frame slide) in metres"""
    pts = [IDX[n] for n in FOOT_POINTS[side]]
    c = np.nanmean(X[:, pts], axis=1)[:, :2]
    worst, steps = 0.0, []
    for s, e in _runs(contact):
        seg = c[s:e]
        worst = max(worst, float(np.max(np.linalg.norm(seg - seg[0], axis=1))))
        steps += list(np.linalg.norm(np.diff(seg, axis=0), axis=1))
    return worst, float(np.mean(steps)) if steps else 0.0


def two_bone_ik(a, b, c, target, pole_dir=None):
    """move the middle joint so the chain a-b-c keeps its lengths and its end reaches target (clamped to reach).
    a, b, c, target: (N, 3). The bend stays in the plane of the original chain (or pole_dir). Returns (b', c')."""
    l1 = np.linalg.norm(b - a, axis=1); l2 = np.linalg.norm(c - b, axis=1)
    d = target - a
    dist = np.clip(np.linalg.norm(d, axis=1), np.abs(l1 - l2) + 1e-6, l1 + l2 - 1e-6)
    dn = _unit(d)
    pole = (b - a) if pole_dir is None else pole_dir
    pole = _unit(pole - dn * (pole * dn).sum(1, keepdims=True))
    cos_a = (l1 ** 2 + dist ** 2 - l2 ** 2) / (2 * l1 * dist)
    sin_a = np.sqrt(np.clip(1 - cos_a ** 2, 0, 1))
    b2 = a + (dn * cos_a[:, None] + pole * sin_a[:, None]) * l1[:, None]
    c2 = a + dn * dist[:, None]
    return b2, c2


def foot_lock(X, contact, side, blend=3):
    """hold the planted foot where it first landed in each contact run (blending in/out over `blend` frames) and
    re-solve hip-knee-ankle with two-bone IK so the leg keeps its lengths. Returns a corrected copy."""
    X = np.array(X, float, copy=True)
    s_ = "left" if side == "L" else "right"
    hip, knee, ank = IDX[f"{s_}_hip"], IDX[f"{s_}_knee"], IDX[f"{s_}_ankle"]
    foot = [IDX[n] for n in FOOT_POINTS[side]]
    off = np.zeros((X.shape[0], 3))
    for s, e in _runs(contact):
        anchor = X[s:e, foot].mean(1)[:3].mean(0)          # where the foot settled (first frames of the run)
        cur = X[s:e, foot].mean(1)
        d = anchor - cur; d[:, 2] = 0.0                      # only horizontal slide is removed; height is the floor's
        off[s:e] = d
        for k in range(1, blend + 1):                        # ease the correction in and out
            w = 1 - k / (blend + 1)
            if s - k >= 0 and not contact[s - k]:
                off[s - k] = d[0] * w
            if e - 1 + k < len(off) and not contact[e - 1 + k]:
                off[e - 1 + k] = d[-1] * w
    moved = np.linalg.norm(off, axis=1) > 1e-9
    if not moved.any():
        return X
    tgt = X[:, ank] + off
    b2, c2 = two_bone_ik(X[moved, hip], X[moved, knee], X[moved, ank], tgt[moved])
    delta = c2 - X[moved, ank]
    X[np.ix_(moved, foot)] += delta[:, None, :]
    X[moved, knee] = b2
    return X


def anchor_ik(Xh, Xc, side, ref, near=0.12, far=0.25):
    """keep a hand-to-body contact through the change of proportions. Where the captured hand (Xc, performer
    proportions) is within `near` metres of landmark `ref` (weight 1, fading to 0 at `far`), the hero's arm (Xh) is
    re-solved with two-bone IK so his hand sits at the same offset from his own `ref` (the draw hand at the cheek,
    the bow at the forehead, the palm in the hair). Returns (corrected copy, per-frame weight)."""
    Xh = np.array(Xh, float, copy=True)
    s = "left" if side == "L" else "right"
    hand = f"hand_{side.lower()}"
    d = np.linalg.norm(point(Xc, hand) - point(Xc, ref), axis=1)
    w = np.clip((far - d) / max(far - near, 1e-6), 0, 1)
    w = w * w * (3 - 2 * w)
    if not (w > 1e-4).any():
        return Xh, w
    want_hand = point(Xh, ref) + (point(Xc, hand) - point(Xc, ref))
    cur_hand = point(Xh, hand)
    tgt_hand = cur_hand + (want_hand - cur_hand) * w[:, None]
    sh, el, wr = IDX[f"{s}_shoulder"], IDX[f"{s}_elbow"], IDX[f"{s}_wrist"]
    wrist_to_hand = cur_hand - Xh[:, wr]
    m = w > 1e-4
    el2, wr2 = two_bone_ik(Xh[m, sh], Xh[m, el], Xh[m, wr], (tgt_hand - wrist_to_hand)[m])
    dw = wr2 - Xh[m, wr]
    for n in ("wrist", "index", "pinky", "thumb"):
        Xh[m, IDX[f"{s}_{n}"]] += dw
    Xh[m, el] = el2
    return Xh, w


# ============================================================================================================================
# 4. rotations for the Rigify FK bones
# ============================================================================================================================
def _bend_normal(X, a, b, c):
    """normal of the a-b-c limb plane, (F, 3); NaN where the limb is nearly straight (< 12 degrees of bend)"""
    u = point(X, b) - point(X, a); v = point(X, c) - point(X, b)
    n = np.cross(u, v)
    s = np.linalg.norm(n, axis=1) / np.maximum(np.linalg.norm(u, axis=1) * np.linalg.norm(v, axis=1), 1e-12)
    n = _unit(n)
    n[s < math.sin(math.radians(12))] = np.nan
    return n


def _foot_normal(X, s):
    """lateral axis of the heel-toe-ankle triangle"""
    h, t, a = point(X, f"{s}_heel"), point(X, f"{s}_foot_index"), point(X, f"{s}_ankle")
    return _unit(np.cross(t - h, a - h))


# bone -> (primary vector, secondary vector); a vector is ("seg", from, to) or ("bend", a, b, c) or ("foot", side)
BONE_MAP = {
    "torso": (("seg", "right_hip", "left_hip"), ("seg", "hip_c", "sh_c")),
    "chest": (("seg", "right_shoulder", "left_shoulder"), ("seg", "hip_c", "sh_c")),
    "neck": (("seg", "sh_c", "ear_c"), ("seg", "right_shoulder", "left_shoulder")),
    "head": (("seg", "right_ear", "left_ear"), ("seg", "ear_c", "nose")),
}
for _S, _s in (("L", "left"), ("R", "right")):
    BONE_MAP.update({
        f"upper_arm_fk.{_S}": (("seg", f"{_s}_shoulder", f"{_s}_elbow"), ("bend", f"{_s}_shoulder", f"{_s}_elbow", f"{_s}_wrist")),
        f"forearm_fk.{_S}": (("seg", f"{_s}_elbow", f"{_s}_wrist"), ("bend", f"{_s}_shoulder", f"{_s}_elbow", f"{_s}_wrist")),
        f"hand_fk.{_S}": (("seg", f"{_s}_wrist", f"hand_{_S.lower()}"), ("seg", f"{_s}_pinky", f"{_s}_index")),
        f"thigh_fk.{_S}": (("seg", f"{_s}_hip", f"{_s}_knee"), ("bend", f"{_s}_hip", f"{_s}_knee", f"{_s}_ankle")),
        f"shin_fk.{_S}": (("seg", f"{_s}_knee", f"{_s}_ankle"), ("bend", f"{_s}_hip", f"{_s}_knee", f"{_s}_ankle")),
        f"foot_fk.{_S}": (("seg", f"{_s}_ankle", f"{_s}_foot_index"), ("foot", _s)),
    })
# evaluation order (a bone after its FK parent) and the level each one is set at in Blender
BONE_LEVELS = [["torso"], ["chest", "thigh_fk.L", "thigh_fk.R"],
               ["neck", "upper_arm_fk.L", "upper_arm_fk.R", "shin_fk.L", "shin_fk.R"],
               ["head", "forearm_fk.L", "forearm_fk.R", "foot_fk.L", "foot_fk.R"], ["hand_fk.L", "hand_fk.R"]]
BONES = [b for lvl in BONE_LEVELS for b in lvl]
# the parent whose rotation a bone inherits in the FK chain (for local angles in reports)
FK_PARENT = {"chest": "torso", "neck": "chest", "head": "neck", "thigh_fk.L": "torso", "thigh_fk.R": "torso",
             "upper_arm_fk.L": "chest", "upper_arm_fk.R": "chest", "forearm_fk.L": "upper_arm_fk.L",
             "forearm_fk.R": "upper_arm_fk.R", "hand_fk.L": "forearm_fk.L", "hand_fk.R": "forearm_fk.R",
             "shin_fk.L": "thigh_fk.L", "shin_fk.R": "thigh_fk.R", "foot_fk.L": "shin_fk.L", "foot_fk.R": "shin_fk.R"}


def _vec(X, spec):
    if spec[0] == "seg":
        return point(X, spec[2]) - point(X, spec[1])
    if spec[0] == "bend":
        return _bend_normal(X, *spec[1:])
    if spec[0] == "foot":
        return _foot_normal(X, spec[1])
    raise ValueError(spec)


def _hold_fill(V):
    """fill NaN rows by linear interpolation between valid rows, holding at the ends (unlimited gap)"""
    V = V.copy()
    ok = np.isfinite(V).all(1)
    if ok.all() or not ok.any():
        return V, ok.any()
    idx = np.arange(len(V))
    for k in range(V.shape[1]):
        V[~ok, k] = np.interp(idx[~ok], idx[ok], V[ok, k])
    return V, True


def triad(a0, b0, a1, b1):
    """rotation Q (..., 3, 3) taking direction a0 onto a1 exactly, and the plane (a0, b0) onto (a1, b1)"""
    def frame(a, b):
        e1 = _unit(a); e2 = _unit(np.cross(a, b)); e3 = np.cross(e1, e2)
        return np.stack([e1, e2, e3], -1)
    return frame(a1, b1) @ np.swapaxes(frame(a0, b0), -1, -2)


def swing(a0, a1):
    """shortest-arc rotation taking a0 onto a1 (Rodrigues), (..., 3, 3)"""
    a0 = _unit(np.broadcast_to(a0, np.shape(a1))); a1 = _unit(a1)
    v = np.cross(a0, a1); c = (a0 * a1).sum(-1)
    K = np.zeros(v.shape[:-1] + (3, 3))
    K[..., 0, 1], K[..., 0, 2], K[..., 1, 2] = -v[..., 2], v[..., 1], -v[..., 0]
    K[..., 1, 0], K[..., 2, 0], K[..., 2, 1] = v[..., 2], -v[..., 1], v[..., 0]
    f = 1 / np.maximum(1 + c, 1e-9)
    R = np.eye(3) + K + K @ K * f[..., None, None]
    return R


def bone_rotations(X, skel: HeroSkeleton, bones=None):
    """world rotations (F, 3, 3) per bone, hero frame: Q maps the hero's rest landmark vectors onto the captured ones.
    Apply as R_pose = Q @ R_rest in armature space (anim_lib.Hero frame = armature space of the hero rig).
    Limb twist comes from the elbow/knee bend plane; while a limb is straight the last good bend plane is carried."""
    R0 = skel.rest[None]
    out = {}
    for b in bones or BONES:
        pa, sa = BONE_MAP[b]
        a0, b0 = _vec(R0, pa)[0], _vec(R0, sa)[0]
        a1, b1 = _vec(X, pa), _vec(X, sa)
        if not np.isfinite(b0).all():                    # rest limb too straight to define its plane: use the swing
            out[b] = swing(a0, a1)
            continue
        b1, ok = _hold_fill(b1)
        if not ok:
            out[b] = swing(a0, a1)
            continue
        out[b] = triad(a0, b0, a1, b1)
    return out


AIM_SEGMENTS = {b: spec[0][1:] for b, spec in BONE_MAP.items() if spec[0][0] == "seg"}


def aim_directions(X):
    """per bone, the unit direction (F, 3) of its landmark segment in the hero frame: what anim_lib.Hero.aim() takes
    (moves.py style). Rig-independent, but without twist; the generated moves use the full rotations instead."""
    out = {}
    for b in ("upper_arm_fk.L", "forearm_fk.L", "hand_fk.L", "upper_arm_fk.R", "forearm_fk.R", "hand_fk.R",
              "thigh_fk.L", "shin_fk.L", "foot_fk.L", "thigh_fk.R", "shin_fk.R", "foot_fk.R"):
        a, c = AIM_SEGMENTS[b]
        out[b] = _unit(point(X, c) - point(X, a))
    out["neck"] = _unit(point(X, "ear_c") - point(X, "sh_c"))
    return out


def root_yaw(X, smooth_frames=5):
    """(F,) heading of the hips about Z in degrees, unwrapped: 0 when the hip line (right hip -> left hip) points along
    +X, as at the start of a take in the hero frame (facing -Y). A short moving average keeps hip wobble off the root."""
    v = point(X, "left_hip") - point(X, "right_hip")
    a = np.unwrap(np.arctan2(v[:, 1], v[:, 0]))
    if smooth_frames > 1 and len(a) > smooth_frames:
        k = np.ones(smooth_frames) / smooth_frames
        a = np.convolve(np.pad(a, smooth_frames // 2, mode="edge"), k, mode="valid")[:len(v)]
    return np.degrees(a)


def local_rotations(Q):
    """FK-local rotations (parent^-1 @ child, world rotations relative to rest), for reports and joint angles"""
    return {b: (np.swapaxes(Q[FK_PARENT[b]], -1, -2) @ Q[b]) if b in FK_PARENT and FK_PARENT[b] in Q else Q[b]
            for b in Q}


def rot_angle(R):
    """rotation angle in degrees of (..., 3, 3)"""
    c = (np.trace(R, axis1=-2, axis2=-1) - 1) / 2
    return np.degrees(np.arccos(np.clip(c, -1, 1)))


def mat_to_quat(R):
    """(..., 3, 3) -> (..., 4) w, x, y, z with w >= 0 on the first frame and hemisphere continuity along axis 0"""
    R = np.asarray(R, float)
    m = R.reshape(-1, 3, 3)
    q = np.empty((len(m), 4))
    for i, M in enumerate(m):
        t = np.trace(M)
        if t > 0:
            s = math.sqrt(t + 1) * 2
            q[i] = (0.25 * s, (M[2, 1] - M[1, 2]) / s, (M[0, 2] - M[2, 0]) / s, (M[1, 0] - M[0, 1]) / s)
        elif M[0, 0] > M[1, 1] and M[0, 0] > M[2, 2]:
            s = math.sqrt(1 + M[0, 0] - M[1, 1] - M[2, 2]) * 2
            q[i] = ((M[2, 1] - M[1, 2]) / s, 0.25 * s, (M[0, 1] + M[1, 0]) / s, (M[0, 2] + M[2, 0]) / s)
        elif M[1, 1] > M[2, 2]:
            s = math.sqrt(1 + M[1, 1] - M[0, 0] - M[2, 2]) * 2
            q[i] = ((M[0, 2] - M[2, 0]) / s, (M[0, 1] + M[1, 0]) / s, 0.25 * s, (M[1, 2] + M[2, 1]) / s)
        else:
            s = math.sqrt(1 + M[2, 2] - M[0, 0] - M[1, 1]) * 2
            q[i] = ((M[1, 0] - M[0, 1]) / s, (M[0, 2] + M[2, 0]) / s, (M[1, 2] + M[2, 1]) / s, 0.25 * s)
    q = q.reshape(R.shape[:-2] + (4,))
    if q.ndim == 2:
        if q[0, 0] < 0:
            q[0] = -q[0]
        for i in range(1, len(q)):
            if np.dot(q[i], q[i - 1]) < 0:
                q[i] = -q[i]
    return q


def quat_to_mat(q):
    q = _unit(np.asarray(q, float))
    w, x, y, z = q[..., 0], q[..., 1], q[..., 2], q[..., 3]
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1),
                     np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1),
                     np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)


def heading(X, frames=None):
    """facing yaw in degrees about +Z (0 = facing -Y, the hero front), from the hips' left-right line"""
    lat = point(X, "left_hip") - point(X, "right_hip")
    if frames is not None:
        lat = lat[frames]
    fwd = np.cross(lat, [0, 0, 1.0])                     # his left x up = his front
    return np.degrees(np.arctan2(fwd[..., 0], -fwd[..., 1]))


def joint_angle(X, a, b, c):
    """inner angle at b in degrees (180 = straight)"""
    u = point(X, a) - point(X, b); v = point(X, c) - point(X, b)
    cos = (u * v).sum(1) / np.maximum(np.linalg.norm(u, axis=1) * np.linalg.norm(v, axis=1), 1e-12)
    return np.degrees(np.arccos(np.clip(cos, -1, 1)))


# ============================================================================================================================
# 5. mirroring and quality
# ============================================================================================================================
def mirror(X):
    """swap left/right landmarks and flip X (a left-handed take becomes a right-handed one)"""
    X = np.asarray(X, float)
    Y = X[:, MIRROR_PERM].copy()
    Y[..., 0] *= -1
    return Y


def jitter_rms(X):
    """RMS of the frame-to-frame second difference, in millimetres (high-frequency noise; motion adds little at 60 fps)"""
    d2 = np.diff(np.asarray(X, float), n=2, axis=0)
    n = np.linalg.norm(d2, axis=-1)
    return float(np.sqrt(np.nanmean(n ** 2)) * 1000)


def bone_length_cv(X, segments=REPORT_SEGMENTS):
    """per segment coefficient of variation (std/mean, %) of the captured length; rigid bones should be < 5 %"""
    out = {}
    for a, b in segments:
        L = np.linalg.norm(point(X, a) - point(X, b), axis=1)
        L = L[np.isfinite(L)]
        out[f"{a}-{b}"] = float(100 * L.std() / L.mean()) if len(L) > 2 and L.mean() > 0 else float("nan")
    return out


def longest_still(speed, fs, thresh):
    """(start, stop) frames of the longest run where speed < thresh, or None"""
    runs = _runs(np.asarray(speed) < thresh)
    if not runs:
        return None
    s, e = max(runs, key=lambda r: r[1] - r[0])
    return int(s), int(e)


def speed(X, name, fs, span_s=0.0):
    """(F,) speed in m/s of a landmark: central difference over +-span_s seconds (at least one frame); a wider span
    is far less sensitive to jitter (use 0.1 s to find holds and planted feet)"""
    return _speed(point(X, name), fs, span_s)


def _speed(p, fs, span_s=0.0):
    k = max(1, int(round(span_s * fs)))
    F = len(p)
    v = np.zeros(F)
    if F > 2:
        i = np.arange(F)
        a = np.clip(i - k, 0, F - 1); b = np.clip(i + k, 0, F - 1)
        v = np.linalg.norm(p[b] - p[a], axis=-1) * fs / np.maximum(b - a, 1)
    return v
