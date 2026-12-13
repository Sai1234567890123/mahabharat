"""A synthetic BVH with known joint angles: a two-handed overhead mace swing, then a side-step to the performer's left.

CMU-style names (or Mixamo 'mixamorig:' names with mixamo=True), centimetres, Y up, the performer faces +Z, his left
+X, T-pose rest, 30 fps (so the adapter's resampling to 24 fps is exercised), channel order ZXY by default.

    python3 synth_bvh.py out.bvh [--mixamo] [--order ZXY]

Timeline (2.6 s): 0-0.3 s guard (arms forward-down, hands together), 0.3-1.0 s wind-up (arms overhead and back, elbows
bent behind the head, spine leans back), 1.0 s peak, 1.0-1.5 s strike down to the front (spine forward), 1.5-1.8 s
recover, 1.8-2.6 s side-step 40 cm to his left with a 5 cm dip and a 20 degree turn to his left.
"""
from __future__ import annotations

import math
import sys

import numpy as np

FPS = 30
DUR = 2.6
PEAK_S = 1.0

# (name, parent, offset cm); Mixamo names are mapped below
CMU = [
    ("Hips", None, (0, 95, 0)),
    ("LeftUpLeg", "Hips", (9, -3, 0)), ("LeftLeg", "LeftUpLeg", (0, -44, 0)), ("LeftFoot", "LeftLeg", (0, -42, 0)),
    ("LeftToeBase", "LeftFoot", (0, -6, 14)),
    ("RightUpLeg", "Hips", (-9, -3, 0)), ("RightLeg", "RightUpLeg", (0, -44, 0)), ("RightFoot", "RightLeg", (0, -42, 0)),
    ("RightToeBase", "RightFoot", (0, -6, 14)),
    ("Spine", "Hips", (0, 8, 0)), ("Spine1", "Spine", (0, 22, 0)), ("Neck", "Spine1", (0, 22, 0)),
    ("Head", "Neck", (0, 8, 0)),
    ("LeftShoulder", "Spine1", (3, 18, 0)), ("LeftArm", "LeftShoulder", (14, 0, 0)),
    ("LeftForeArm", "LeftArm", (28, 0, 0)), ("LeftHand", "LeftForeArm", (26, 0, 0)),
    ("RightShoulder", "Spine1", (-3, 18, 0)), ("RightArm", "RightShoulder", (-14, 0, 0)),
    ("RightForeArm", "RightArm", (-28, 0, 0)), ("RightHand", "RightForeArm", (-26, 0, 0)),
]
END = {"LeftToeBase": (0, 0, 5), "RightToeBase": (0, 0, 5), "Head": (0, 20, 0), "LeftHand": (10, 0, 0),
       "RightHand": (-10, 0, 0)}


def _smooth(t, a, b):
    x = np.clip((t - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def angles(t):
    """{joint: (rz, rx, ry) degrees} and the root position (cm) at time t (s): the KNOWN joint angles"""
    up = _smooth(t, 0.3, PEAK_S); down = _smooth(t, PEAK_S, 1.5); rec = _smooth(t, 1.5, 1.8)
    step = _smooth(t, 1.8, 2.6)
    # shoulder flexion: guard +30 (forward-down) -> -100 at the peak (overhead, a little back) -> +40 strike -> +30
    phi = 30 + (-100 - 30) * up + (40 + 100) * down + (30 - 40) * rec
    beta = 10 + 40 * up - 45 * down + 5 * rec                    # elbow bend (behind the head at the peak)
    lean = -10 * up + 30 * down - 20 * rec                       # spine: back at the peak, forward on the strike
    a = {
        "LeftArm": (0.0, phi, -105.0), "RightArm": (0.0, phi, 105.0),
        "LeftForeArm": (beta, 0.0, 0.0), "RightForeArm": (-beta, 0.0, 0.0),
        "Spine": (0.0, lean * 0.5, 0.0), "Spine1": (0.0, lean * 0.5, 0.0),
    }
    abd = 15 * math.sin(math.pi * float(step))                  # left leg opens then closes during the step
    a["LeftUpLeg"] = (abd, 0.0, 0.0); a["RightUpLeg"] = (-0.5 * abd, 0.0, 0.0)
    dip = 5 * math.sin(math.pi * float(step))
    root = (40 * float(step), 95 - dip, 0.0)
    a["Hips"] = (0.0, 0.0, 20 * float(step))                     # turn to his left about the up axis
    return a, root


def _R(axis, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return {"X": np.array([[1, 0, 0], [0, c, -s], [0, s, c]]), "Y": np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]),
            "Z": np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])}[axis]


def euler_from_matrix(R, order):
    """angles (deg, in 'order', e.g. 'ZXY') with R == R_order[0] @ R_order[1] @ R_order[2]; brute-force numeric
    solve (generator only; keeps the test independent of the adapter's own code)"""
    best = None
    for _ in range(1):
        # analytic for Tait-Bryan orders via a small Gauss-Newton from zero
        x = np.zeros(3)
        for _it in range(60):
            def f(v):
                M = _R(order[0], v[0]) @ _R(order[1], v[1]) @ _R(order[2], v[2])
                return (M - R).ravel()
            r = f(x)
            Jm = np.stack([(f(x + e * 1e-4) - r) / 1e-4 for e in np.eye(3)], 1)
            x = x - np.linalg.lstsq(Jm, r, rcond=None)[0]
            if np.abs(r).max() < 1e-12:
                break
        best = x
    return best


def local_matrix(ang_zxy):
    rz, rx, ry = ang_zxy
    return _R("Z", rz) @ _R("X", rx) @ _R("Y", ry)


def write_bvh(path, mixamo=False, order="ZXY", fps=FPS, dur=DUR):
    pre = "mixamorig:" if mixamo else ""
    kids = {}
    for n, p, o in CMU:
        kids.setdefault(p, []).append(n)
    off = {n: o for n, p, o in CMU}
    lines = ["HIERARCHY"]
    rot_ch = " ".join(f"{c}rotation" for c in order)
    endname = {"Head": "HeadTop_End", "LeftToeBase": "LeftToe_End", "RightToeBase": "RightToe_End"}
    joint_order = []

    def emit(n, depth):
        ind = "  " * depth
        if n == "Hips":
            lines.append(f"ROOT {pre}{n}")
        else:
            lines.append(f"{ind}JOINT {pre}{n}")
        lines.append(ind + "{")
        lines.append(f"{ind}  OFFSET {off[n][0]:.4f} {off[n][1]:.4f} {off[n][2]:.4f}")
        if n == "Hips":
            lines.append(f"{ind}  CHANNELS 6 Xposition Yposition Zposition {rot_ch}")
        else:
            lines.append(f"{ind}  CHANNELS 3 {rot_ch}")
        joint_order.append(n)
        for k in kids.get(n, []):
            emit(k, depth + 1)
        if n in END:
            e = END[n]
            if mixamo and n in endname:                      # Mixamo writes a named end joint, then an End Site
                lines.append(f"{ind}  JOINT {pre}{endname[n]}"); lines.append(ind + "  {")
                lines.append(f"{ind}    OFFSET {e[0]:.4f} {e[1]:.4f} {e[2]:.4f}")
                lines.append(f"{ind}    CHANNELS 3 {rot_ch}")
                joint_order.append(endname[n])
                lines.append(f"{ind}    End Site"); lines.append(ind + "    {")
                lines.append(f"{ind}      OFFSET 0.0000 0.0000 0.0000"); lines.append(ind + "    }")
                lines.append(ind + "  }")
            else:
                lines.append(f"{ind}  End Site"); lines.append(ind + "  {")
                lines.append(f"{ind}    OFFSET {e[0]:.4f} {e[1]:.4f} {e[2]:.4f}"); lines.append(ind + "  }")
        lines.append(ind + "}")

    emit("Hips", 0)
    n = int(round(dur * fps)) + 1
    lines += ["MOTION", f"Frames: {n}", f"Frame Time: {1.0 / fps:.8f}"]
    for f in range(n):
        a, root = angles(f / fps)
        row = list(root)
        for j in joint_order:
            ang = a.get(j, (0.0, 0.0, 0.0))
            if order == "ZXY":
                row += list(ang)
            else:
                row += list(euler_from_matrix(local_matrix(ang), order))
        lines.append(" ".join(f"{v:.6f}" for v in row))
    with open(path, "w") as fh:
        fh.write("\n".join(lines) + "\n")
    return path


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "synthetic_mace_swing.bvh"
    order = sys.argv[sys.argv.index("--order") + 1] if "--order" in sys.argv else "ZXY"
    write_bvh(out, mixamo="--mixamo" in sys.argv, order=order)
    print(out)
