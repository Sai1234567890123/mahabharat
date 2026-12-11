"""Bows: Gandiva, Vijaya, plain bamboo, soldier's composite. Strung, pivot at the grip.

Bow stands upright along Z, limbs in the YZ plane, back of the bow toward -Y (target side),
string on the archer side (+Y). Run: python3 gen_bows.py [out_dir] [--only A,B] [--no-render]
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wlib as W  # noqa: E402
from wlib import ipk, Vector, X  # noqa: E402


def _limb_curve(prof, n=5):
    """prof: upper-limb control points (z, y, width_half, thick_half) from grip (z=0) to tip.
    Returns resampled full-bow points (bottom tip -> top tip) and per-point (rx, ry)."""
    lower = [(-z, y, w, t) for (z, y, w, t) in reversed(prof[1:])]
    full = lower + list(prof)
    ctrl = [(0, y, z) for (z, y, w, t) in full]
    vals = [(w, t) for (z, y, w, t) in full]
    pts, v = W.catmull(ctrl, vals, n)
    return pts, [a[0] for a in v], [a[1] for a in v]


def _belly(pts, ry, i):
    """Point on the belly (+Y side) surface of the limb at sample i."""
    a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
    t = (b - a).normalized()
    nrm = t.cross(X).normalized()
    if nrm.y < 0:
        nrm = -nrm
    return pts[i] + nrm * ry[i]


def _at(pts, vals, z):
    """Interpolate point and values at height z along the (z-monotonic) bow curve."""
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        if (a.z - z) * (b.z - z) <= 0 and a.z != b.z:
            t = (z - a.z) / (b.z - a.z)
            return a.lerp(b, t), [v[i] + (v[i + 1] - v[i]) * t for v in vals]
    i = 0 if z < pts[0].z else len(pts) - 1
    return pts[i], [v[i] for v in vals]


def _sleeve(name, pts, rx, ry, zlo, zhi, pad, material, segs=10, e=1.0):
    zlo, zhi = max(zlo, pts[0].z), min(zhi, pts[-1].z)
    if zhi - zlo < 1e-4:
        return None
    zs = [zlo] + [p.z for p in pts if zlo < p.z < zhi] + [zhi]
    sl, r1, r2 = [], [], []
    for z in zs:
        p, (a, b) = _at(pts, (rx, ry), z)
        sl.append(p)
        r1.append(a + pad)
        r2.append(b + pad)
    # rounded ends: shrink the end rings a little
    r1[0] *= 0.92; r1[-1] *= 0.92; r2[0] *= 0.92; r2[-1] *= 0.92
    return W.sweep(name, sl, r1, r2, material, segs, X, e)


def _bindings(tag, pts, rx, ry, zs, h, pad, material, segs=10):
    out = []
    for k, zc in enumerate(zs):
        for sgn in (1, -1):
            z = zc * sgn
            o = _sleeve(f"{tag}{k}{sgn}", pts, rx, ry, z - h / 2, z + h / 2, pad, material, segs)
            if o:
                out.append(o)
    return out


def _string(pts, ry, r=0.0024, material="bowstring", recurve=True):
    """String: follows the belly from the tip to the contact point (recurve), then straight."""
    n = len(pts)
    belly = [_belly(pts, ry, i) for i in range(n)]
    top = [i for i in range(n) if pts[i].z > 0]
    if recurve:
        ic = max(top, key=lambda i: belly[i].y)
        ymax = belly[ic].y + r
        up = [belly[i] + Vector((0, r, 0)) for i in range(ic, n)]
    else:
        ic = n - 1
        ymax = belly[ic].y
        up = [belly[n - 1]]
    up = [Vector((0, max(p.y, ymax - 0.002) if k == 0 else p.y, p.z)) for k, p in enumerate(up)]
    down = [Vector((0, p.y, -p.z)) for p in up]
    path = list(reversed(down)) + up
    return W.sweep("string", path, r, r, material, 6, X, smooth=True)


def _tip_finial(z_sign, pts, material, style="bud", size=1.0):
    """Ornamental finial at a bow tip, continuing along the tip tangent."""
    i = len(pts) - 1 if z_sign > 0 else 0
    j = i - 1 if z_sign > 0 else 1
    p, q = pts[i], pts[j]
    t = (p - q).normalized()
    s = size
    if style == "bud":    # lotus-bud knob
        prof = [(0.012 * s, 0.0), (0.016 * s, 0.012 * s), (0.013 * s, 0.022 * s), (0.017 * s, 0.032 * s),
                (0.012 * s, 0.048 * s), (0.0, 0.062 * s)]
    else:                 # plain horn nock
        prof = [(0.010 * s, 0.0), (0.012 * s, 0.01 * s), (0.008 * s, 0.022 * s), (0.0, 0.03 * s)]
    ob = W.lathe(f"fin{z_sign}", [(0.0, -0.004)] + prof, material, 12)
    M = W.tr(*p) @ Vector((0, 0, 1)).rotation_difference(t).to_matrix().to_4x4()
    W.xform(ob, M)
    return ob


def _sun_disc(name, r, depth, material, rays=16, ray_len=0.45, loc=(0, 0, 0), face=-1):
    """Sun motif: a rayed disc in the XZ plane facing -Y (face=-1) plus a raised centre boss."""
    pts = []
    for k in range(rays * 2):
        a = math.pi * k / rays
        rr = r * (1 + ray_len) if k % 2 == 0 else r * 0.92
        pts.append((rr * math.cos(a), rr * math.sin(a)))
    plate = ipk.extrude_profile(name, pts, depth, material)
    boss = W.lathe(name + "b", [(0.0, 0.0), (r * 0.75, 0.0), (r * 0.72, depth * 0.9), (r * 0.45, depth * 1.6),
                                (0.0, depth * 1.9)], material, 20)
    W.xform(boss, W.rotm("X", math.pi / 2 if face < 0 else -math.pi / 2) @ W.tr(0, 0, depth / 2))
    ring = ipk.torus(name + "r", r * 0.62, depth * 0.35, (0, 0, 0), "gold_dark", 24, 6)
    W.xform(ring, W.rotm("X", math.pi / 2) @ W.tr(0, 0, 0))
    W.xform(ring, W.tr(0, face * depth * 1.05, 0))
    out = [plate, boss, ring]
    for o in out:
        W.xform(o, W.tr(*loc))
    return out


def bow(v):
    prof = v["prof"]
    pts, rx, ry = _limb_curve(prof, v.get("n", 7))
    seg = v.get("segs", 10)
    limb = W.sweep("limb", pts, rx, ry, v["limb"], seg, X, e=v.get("e", 1.0))
    parts = [limb]
    # grip wrap
    g = v.get("grip", 0.07)
    parts.append(_sleeve("grip", pts, rx, ry, -g, g, 0.004, v.get("grip_mat", "leather"), seg))
    # bindings (gold bands / sinew wraps)
    for (zs, h, pad, m) in v.get("bindings", []):
        parts += _bindings("bind" + m, pts, rx, ry, zs, h, pad, m, seg)
    # tip caps + finials
    tc = v.get("tip_cap")
    if tc:
        H = prof[-1][0]
        parts.append(_sleeve("tipU", pts, rx, ry, H - tc[0], H + 0.01, 0.0025, tc[1], seg))
        parts.append(_sleeve("tipD", pts, rx, ry, -H - 0.01, -H + tc[0], 0.0025, tc[1], seg))
    if v.get("finial"):
        st, m, sz = v["finial"]
        parts += [_tip_finial(1, pts, m, st, sz), _tip_finial(-1, pts, m, st, sz)]
    parts.append(_string(pts, ry, v.get("string_r", 0.0024), v.get("string_mat", "bowstring"),
                         v.get("recurve", True)))
    # sun motifs (Vijaya)
    for (z, r) in v.get("suns", []):
        p, (a, b) = _at(pts, (rx, ry), z)
        parts += _sun_disc(f"sun{z}", r, 0.006, "gold", 16, 0.45, (0, p.y - b - 0.004, z))
    # grip plates: gold ornamental plate on the back of the grip
    if v.get("grip_plate"):
        m, r = v["grip_plate"]
        y = pts[len(pts) // 2].y - ry[len(pts) // 2] - 0.006
        plate = W.lathe("gplate", [(0.0, -0.004), (r, -0.004), (r * 0.9, 0.004), (r * 0.5, 0.008), (0.0, 0.009)],
                        m, 16)
        W.xform(plate, W.rotm("X", math.pi / 2))
        W.xform(plate, W.tr(0, y, 0))
        parts.append(plate)
        for z in (0.115, -0.115):
            p, (a, b) = _at(pts, (rx, ry), z)
            parts.append(W.gem(f"gg{z}", (0, p.y - b - 0.003, z), 0.008, v.get("gem", "ruby"), 10, (1, 0.6, 1)))
    for o in parts:
        if o is not None:
            ipk.smooth(o, 50)
    H = prof[-1][0]
    W.VIEW["views"] = [("side", 4, 90, None, None), ("grip", 10, 60, (0, 0.03, 0), 0.42),
                       ("tip", 10, 60, (0, prof[-2][1], H - 0.08), 0.36)]
    return ipk.finish(v["name"])


# upper-limb profiles: (z, y, width_half, thick_half)
GANDIVA = [(0.0, 0.0, 0.019, 0.026), (0.10, 0.004, 0.020, 0.024), (0.22, 0.020, 0.026, 0.017),
           (0.45, 0.070, 0.028, 0.014), (0.68, 0.135, 0.025, 0.012), (0.86, 0.190, 0.020, 0.011),
           (0.96, 0.206, 0.016, 0.010), (1.01, 0.192, 0.013, 0.009), (1.045, 0.150, 0.011, 0.008)]
VIJAYA = [(0.0, 0.0, 0.020, 0.027), (0.10, 0.004, 0.021, 0.025), (0.22, 0.022, 0.027, 0.017),
          (0.44, 0.072, 0.029, 0.014), (0.66, 0.138, 0.026, 0.012), (0.83, 0.190, 0.021, 0.011),
          (0.93, 0.205, 0.017, 0.010), (0.98, 0.188, 0.014, 0.009), (1.01, 0.145, 0.011, 0.008)]
BAMBOO = [(0.0, 0.0, 0.017, 0.020), (0.12, 0.006, 0.018, 0.016), (0.35, 0.045, 0.017, 0.013),
          (0.58, 0.115, 0.014, 0.011), (0.74, 0.180, 0.011, 0.009), (0.80, 0.208, 0.009, 0.008)]
COMPOSITE = [(0.0, 0.0, 0.017, 0.023), (0.09, 0.004, 0.018, 0.021), (0.20, 0.022, 0.023, 0.015),
             (0.38, 0.070, 0.024, 0.012), (0.56, 0.135, 0.021, 0.011), (0.68, 0.172, 0.017, 0.010),
             (0.74, 0.178, 0.014, 0.009), (0.775, 0.150, 0.011, 0.008), (0.79, 0.110, 0.009, 0.007)]

BOWS = {
    "IPK_Wpn_Bow_Gandiva": (bow, dict(
        name="IPK_Wpn_Bow_Gandiva", prof=GANDIVA, limb="horn", grip_mat="silk_red", grip=0.085,
        bindings=[((0.16, 0.30, 0.52, 0.74), 0.022, 0.0035, "gold"), ((0.23, 0.63), 0.010, 0.003, "gold_dark")],
        tip_cap=(0.09, "gold"), finial=("bud", "gold", 1.2), grip_plate=("gold", 0.028), gem="malachite"),
        "Arjuna's Gandiva: 2.1 m strung recurve, dark horn limbs, gold bindings and lotus-bud tips, "
        "red silk grip, gold grip plate with green stones. Pivot at the grip, string toward +Y."),
    "IPK_Wpn_Bow_Vijaya": (bow, dict(
        name="IPK_Wpn_Bow_Vijaya", prof=VIJAYA, limb="lacquer_blk", grip_mat="gold_dark", grip=0.08,
        bindings=[((0.15, 0.27, 0.56, 0.78), 0.03, 0.004, "gold"), ((0.88,), 0.012, 0.003, "gold")],
        tip_cap=(0.08, "gold"), finial=("bud", "gold", 1.3), suns=[(0.0, 0.045), (0.42, 0.036), (-0.42, 0.036)]),
        "Karna's Vijaya: 2.0 m strung recurve in black enamel and gold, rayed sun discs (geometry) on "
        "the grip and both limbs. Pivot at the grip."),
    "IPK_Wpn_Bow_Bamboo": (bow, dict(
        name="IPK_Wpn_Bow_Bamboo", prof=BAMBOO, limb="bamboo", grip_mat="sinew", grip=0.07, recurve=False,
        bindings=[((0.20, 0.42, 0.62), 0.008, 0.0018, "sal_wood")], finial=("nock", "horn", 0.9),
        string_r=0.0018, string_mat="rope"),
        "Plain bamboo self-bow, 1.6 m, D-shaped, node rings, sinew-wrapped grip, horn nocks. For "
        "foot soldiers, hunters and forest exile scenes. Pivot at the grip."),
    "IPK_Wpn_Bow_Composite": (bow, dict(
        name="IPK_Wpn_Bow_Composite", prof=COMPOSITE, limb="lacquer_red", grip_mat="leather", grip=0.065,
        bindings=[((0.14, 0.33, 0.52), 0.014, 0.003, "brass")], tip_cap=(0.06, "horn"),
        finial=("nock", "horn", 1.0)),
        "Soldier's composite recurve, 1.6 m, red-lacquered horn-and-sinew with brass bands. "
        "Army-line archer bow. Pivot at the grip."),
}

if __name__ == "__main__":
    ipk.run_cli(BOWS, HERE)
