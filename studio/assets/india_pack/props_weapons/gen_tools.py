"""Divine and court implements: ankusha (elephant goad), pasha (noose), vajra, Balarama's hala
(plough) and a mudgara (war club).

Hand-held pieces stand upright along +Z with the PIVOT AT THE GRIP (vajra: at its centre);
the pasha lies coiled on the ground (base on Z=0).
Run: python3 gen_tools.py [out_dir] [--only A,B] [--no-render]
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wlib as W  # noqa: E402
from wlib import ipk, Vector, X, Y, Z  # noqa: E402


# ------------------------------------------------------------------ ankusha
def ankusha(v):
    sh, fit, met = v["shaft"], v["fit"], v["metal"]
    r = 0.0145
    W.lathe("pommel", [(0.0, -0.265), (0.012, -0.262), (0.022, -0.250), (0.024, -0.235), (0.016, -0.222),
                       (r * 1.15, -0.215), (r * 1.1, -0.205)], fit, 18)
    W.rod("shaft", -0.21, 0.285, r, sh, 16, r1=r * 1.08)
    W.lathe_mod("grip", [(r * 1.12 + 0.0018 * (k % 2), -0.09 + k * 0.18 / 16) for k in range(17)],
                v.get("grip", "leather"), 14)
    for z in v.get("bands", (-0.20, -0.10, 0.10, 0.20)):
        W.band(f"b{z}", z, r * 1.2 + 0.003, 0.012, fit, 18, bead=0.0018)
    # lotus collar at the head
    W.lathe_mod("collar", [(r * 1.1, 0.27), (0.024, 0.285), (0.030, 0.300), (0.026, 0.312), (0.016, 0.318),
                           (0.011, 0.324)], fit, 32,
                mod=lambda a, z: 1 + 0.10 * max(0.0, math.cos(8 * a)) ** 2 * (z > 0.29))
    if v.get("gems"):
        for k in range(6):
            a = 2 * math.pi * k / 6
            W.gem(f"g{k}", (0.029 * math.cos(a), 0.029 * math.sin(a), 0.300), 0.0042, v["gems"], 8)
    # straight spike
    W.lathe("spike", [(0.0, 0.318), (0.0105, 0.320), (0.0095, 0.36), (0.0075, 0.42), (0.0045, 0.47),
                      (0.0, 0.505)], met, 14)
    # hook: leaves the collar to +X, rises, curls back down to a point
    ctrl = [(0.004, 0, 0.330), (0.030, 0, 0.345), (0.055, 0, 0.372), (0.072, 0, 0.405), (0.074, 0, 0.432),
            (0.062, 0, 0.452), (0.044, 0, 0.452), (0.034, 0, 0.437), (0.033, 0, 0.418)]
    vals = [(0.0095, 0.0085), (0.0090, 0.0080), (0.0082, 0.0072), (0.0074, 0.0065), (0.0066, 0.0058),
            (0.0056, 0.0050), (0.0044, 0.0040), (0.0028, 0.0026), (0.0002, 0.0002)]
    W.csweep("hook", ctrl, vals, met, 10, 6, Y)
    W.VIEW["views"] = [("front", 4, 0, None, None), ("head", 10, 25, (0.03, 0, 0.40), 0.24),
                       ("3q", 22, 40, None, None)]
    return ipk.finish(v["name"])


# ------------------------------------------------------------------ pasha (noose)
def _cord(name, path, r, mats, strands=2, twist=45.0):
    """Two (or three) twisted strands around a centre path; mats cycles per strand."""
    P0 = [Vector(p) for p in path]
    P = [P0[0]]
    step = v_step = 0.006          # resample so the twist stays smooth
    for a, b in zip(P0, P0[1:]):
        d = (b - a).length
        k = max(1, int(round(d / step)))
        P += [a + (b - a) * (i / k) for i in range(1, k + 1)]
    L = 0.0
    lens = [0.0]
    for a, b in zip(P, P[1:]):
        L += (b - a).length
        lens.append(L)
    out = []
    for s in range(strands):
        pts = []
        prev_u = None
        for k, p in enumerate(P):
            a, b = P[max(k - 1, 0)], P[min(k + 1, len(P) - 1)]
            t = (b - a).normalized()
            u = Z - Z.dot(t) * t
            if u.length < 1e-4:
                u = X - X.dot(t) * t
            u.normalize()
            if prev_u is not None and u.dot(prev_u) < 0:
                u = -u
            prev_u = u
            w = t.cross(u)
            ang = lens[k] * twist + 2 * math.pi * s / strands
            pts.append(p + (u * math.cos(ang) + w * math.sin(ang)) * r * 0.48)
        out.append(W.sweep(f"{name}{s}", pts, r * 0.62, r * 0.62, mats[s % len(mats)], 7))
    return out


def pasha(v):
    r = v.get("r", 0.008)
    R = v.get("coil_R", 0.115)
    turns = v.get("turns", 3)
    path = []
    n = int(turns * 40)
    for k in range(n + 1):
        t = k / n
        a = 2 * math.pi * turns * t
        rr = R * (1 - 0.28 * t) + 0.004 * math.sin(5 * a)
        z = r + r * 1.1 * (0.5 + 0.5 * math.sin(a * 0.5 + 1.0)) * (0.3 + 0.7 * t)
        path.append((rr * math.cos(a), rr * math.sin(a) - 0.01 * t, z))
    # lead out to the ring, then the big noose loop back through the ring
    x0 = path[-1][0]
    ring_x = 0.30
    for k in range(1, 9):
        t = k / 8
        path.append((x0 + (ring_x - x0) * t, -0.01 - 0.02 * math.sin(math.pi * t), r + 0.004 * (1 - t)))
    Rl = v.get("loop_R", 0.20)
    cx = ring_x + Rl
    m = 48
    for k in range(1, m + 1):
        a = math.pi + 2 * math.pi * k / m
        path.append((cx + Rl * math.cos(a), Rl * 0.82 * math.sin(a) + 0.012 * math.sin(k / m * math.pi), r))
    # tail through the ring, ending in a tassel
    for k in range(1, 6):
        path.append((ring_x - 0.018 * k, 0.014 + 0.004 * k, r + 0.002))
    _cord("cord", path, r, v["cord"])
    # ring the loop runs through (axis along X, sitting on the ground)
    rr = v.get("ring_r", 0.024)
    ring = ipk.torus("ring", rr, 0.0045, (0, 0, 0), v["ring"], 24, 8)
    W.xform(ring, W.tr(ring_x, 0.0, rr + 0.0045) @ W.rotm("Y", math.pi / 2))
    ipk.smooth(ring)
    # tassel at the tail end
    ex, ey, ez = path[-1]
    W.lathe("tcap", [(0.0, 0.0), (0.009, 0.004), (0.010, 0.014), (0.006, 0.020), (0.0, 0.022)], v["ring"], 12,
            loc=(ex + 0.004, ey, ez), rot=(0, -math.pi / 2, 0))
    for k in range(9):
        a = 2 * math.pi * k / 9
        p0 = Vector((ex - 0.014, ey + 0.005 * math.cos(a), ez + 0.005 * math.sin(a)))
        W.sweep(f"tas{k}", [p0, p0 + Vector((-0.035, 0.010 * math.cos(a), 0.0)),
                            p0 + Vector((-0.07, 0.016 * math.cos(a), -ez + 0.002 + 0.002 * k / 9))],
                [0.0022, 0.0018, 0.0010], None, v["tassel"], 5)
    if v.get("weights"):          # jewelled weights on the loop (divine pasha)
        for k in range(5):
            a = math.pi + 2 * math.pi * (k + 0.5) / 5
            p = (cx + Rl * math.cos(a), Rl * 0.82 * math.sin(a), r * 2.0)
            W.lathe(f"wt{k}", [(0.0, -0.012), (0.011, -0.006), (0.012, 0.0), (0.011, 0.006), (0.0, 0.012)],
                    v["ring"], 12, loc=p)
            W.gem(f"wg{k}", (p[0], p[1], p[2] + 0.012), 0.005, v["weights"], 8)
    W.VIEW["views"] = [("top", 89, 0, None, None), ("3q", 30, 30, None, None),
                       ("ring", 25, 20, (0.30, 0, 0.02), 0.20)]
    return ipk.finish(v["name"])


# ------------------------------------------------------------------ vajra
def vajra(v):
    m = v["metal"]
    n = v.get("prongs", 4)
    H = v.get("H", 0.15)            # half length
    # grip: three beads and a waisted bar
    W.lathe("grip", [(0.0, -0.040), (0.012, -0.040), (0.016, -0.034), (0.012, -0.027), (0.011, -0.012),
                     (0.016, -0.006), (0.017, 0.0), (0.016, 0.006), (0.011, 0.012), (0.012, 0.027),
                     (0.016, 0.034), (0.012, 0.040), (0.0, 0.040)], m, 20)
    for sgn in (1, -1):
        def zz(z):
            return sgn * z
        # lotus bulb (petalled) at each end of the grip
        prof = [(0.012, zz(0.040)), (0.020, zz(0.046)), (0.027, zz(0.054)), (0.028, zz(0.060)),
                (0.024, zz(0.066)), (0.016, zz(0.070))]
        if sgn < 0:
            prof = list(reversed(prof))
        W.lathe_mod(f"lotus{sgn}", prof, m, 40,
                    mod=lambda a, z: 1 + 0.08 * max(0.0, math.cos(8 * a)) ** 2)
        W.band(f"rim{sgn}", zz(0.070), 0.017, 0.006, m, 20, bead=0.0015)
        # central prong
        c = [(0.0, zz(0.068)), (0.008, zz(0.072)), (0.0075, zz(0.10)), (0.006, zz(H - 0.025)),
             (0.0035, zz(H - 0.010)), (0.0, zz(H))]
        if sgn < 0:
            c = list(reversed(c))
        W.lathe(f"cp{sgn}", c, m, 12)
        # curved outer prongs (makara mouths at the base) meeting near the tip
        for k in range(n):
            a = 2 * math.pi * (k + 0.5) / n
            ca, sa = math.cos(a), math.sin(a)
            bulge = v.get("bulge", 0.042)
            pts, rads = [], []
            N = 16
            for i in range(N + 1):
                t = i / N
                rr = 0.017 + (0.006 - 0.017) * t + (bulge - 0.0115) * math.sin(math.pi * t ** 0.85) ** 0.9
                z = 0.070 + (H - 0.004 - 0.070) * t
                pts.append((rr * ca, rr * sa, zz(z)))
                rads.append(0.0062 - 0.0040 * t)
            W.sweep(f"op{sgn}_{k}", pts, rads, None, m, 8, Vector((ca, sa, 0.0)))
            W.gem(f"mk{sgn}_{k}", (0.019 * ca, 0.019 * sa, zz(0.074)), 0.0055, m, 8, (1, 1, 0.8))
            if v.get("gem"):
                W.gem(f"eg{sgn}_{k}", (0.025 * ca, 0.025 * sa, zz(0.056)), 0.0035, v["gem"], 8)
    W.VIEW["views"] = [("front", 4, 0, None, None), ("3q", 25, 35, None, None),
                       ("end", 60, 20, (0, 0, 0.10), 0.14)]
    return ipk.finish(v["name"])


# ------------------------------------------------------------------ hala (Balarama's plough)
def hala(v):
    sh, fit, met = v.get("shaft", "teak"), v.get("fit", "gold"), v.get("metal", "iron")
    r = 0.020
    zb, zt = -0.62, 1.10
    W.lathe("butt", [(0.0, zb), (r * 1.1, zb + 0.004), (r * 1.3, zb + 0.03), (r * 1.1, zb + 0.05)], fit, 14)
    W.rod("shaft", zb + 0.045, zt, r, sh, 14, r1=r * 1.05)
    W.lathe_mod("grip", [(r * 1.1 + 0.002 * (k % 2), -0.12 + k * 0.24 / 18) for k in range(19)],
                v.get("grip", "leather"), 12)
    for z in (-0.55, 0.20, 0.55, 0.92):
        W.band(f"b{z}", z, r * 1.15 + 0.003, 0.018, fit, 16, bead=0.002)
    # head beam: from the shaft top, angled forward and down (the plough's sole)
    p0 = Vector((0.0, 0.0, zt - 0.02))
    p1 = Vector((0.26, 0.0, zt - 0.10))
    p2 = Vector((0.40, 0.0, zt - 0.22))
    W.csweep("beam", [p0 + Vector((-0.04, 0, 0.03)), p0, p1, p2],
             [(0.026, 0.022), (0.028, 0.024), (0.024, 0.020), (0.020, 0.017)], sh, 10, 5, Y)
    W.lathe("cap", [(0.0, zt + 0.01), (0.028, zt + 0.0), (0.03, zt - 0.03), (0.026, zt - 0.05), (0.0, zt - 0.05)],
            fit, 16, loc=(-0.01, 0, 0.0))
    W.band("bb", 0.0, 0.028, 0.03, fit, 16, bead=0.002)
    ipk.bpy.data.objects["bb"].location = (0.21, 0.0, zt - 0.08)
    ipk.bpy.data.objects["bb"].rotation_euler = (0.0, math.radians(68), 0.0)
    # ploughshare: pointed iron blade at the end of the beam, pointing down and forward
    o = [(0.0, 0.0), (0.012, 0.04), (0.028, 0.10), (0.040, 0.17), (0.036, 0.21), (0.018, 0.235), (-0.018, 0.235),
         (-0.036, 0.21), (-0.040, 0.17), (-0.028, 0.10), (-0.012, 0.04)]
    blade = W.lens_plate("share", [(x, z) for x, z in o], lambda x, z: 0.013 * max(0.15, 1 - abs(x) / 0.04), met)
    W.xform(blade, W.tr(*p2) @ W.rotm("Y", math.radians(-38)) @ W.tr(0, 0, -0.215))
    W.band("sb", 0.0, 0.022, 0.026, met, 14, bead=0.002)
    ipk.bpy.data.objects["sb"].location = tuple(p2)
    ipk.bpy.data.objects["sb"].rotation_euler = (0.0, math.radians(-38), 0.0)
    W.VIEW["views"] = [("front", 4, 0, None, None), ("head", 10, 20, (0.22, 0, zt - 0.2), 0.62),
                       ("3q", 22, 40, None, None)]
    return ipk.finish(v["name"])


# ------------------------------------------------------------------ mudgara (war club)
def mudgara(v):
    w, met = v.get("wood", "sal_wood"), v.get("metal", "iron")
    prof = [(0.0, -0.10), (0.022, -0.098), (0.030, -0.088), (0.026, -0.075), (0.019, -0.065), (0.018, 0.10),
            (0.024, 0.25), (0.036, 0.40), (0.052, 0.54), (0.066, 0.66), (0.072, 0.74), (0.067, 0.79),
            (0.056, 0.82), (0.036, 0.838), (0.0, 0.845)]
    W.lathe("club", prof, w, 24)
    W.lathe_mod("grip", [(0.0195 + 0.0016 * (k % 2), -0.06 + k * 0.16 / 14) for k in range(15)],
                v.get("grip", "rope"), 12)
    for z, rr in ((0.30, 0.0285), (0.60, 0.0605), (0.77, 0.0705)):
        W.band(f"ir{z}", z, rr + 0.004, 0.022, met, 24, bead=0.002)
    # iron studs on the head
    for ring, (z, rr, cnt) in enumerate(((0.65, 0.066, 10), (0.70, 0.071, 10), (0.50, 0.049, 8))):
        for k in range(cnt):
            a = 2 * math.pi * (k + 0.5 * ring) / cnt
            W.lathe(f"st{ring}_{k}", [(0.0, 0.0), (0.008, 0.0), (0.006, 0.008), (0.0, 0.014)], met, 8,
                    loc=(rr * math.cos(a), rr * math.sin(a), z), rot=(0, math.pi / 2, a))
    W.VIEW["views"] = [("front", 4, 0, None, None), ("3q", 22, 35, None, None),
                       ("head", 20, 30, (0, 0, 0.66), 0.32)]
    return ipk.finish(v["name"])


B = {
    "IPK_Wpn_Ankusha_Royal": (ankusha, dict(
        name="IPK_Wpn_Ankusha_Royal", shaft="ivory", fit="gold", metal="steel", grip="silk_red", gems="ruby"),
        "Royal elephant goad (ankusha), 0.77 m: ivory shaft with gold bands, lotus collar set with rubies, "
        "steel spike and recurved hook. Pivot at the grip, head +Z, hook toward +X."),
    "IPK_Wpn_Ankusha_Mahout": (ankusha, dict(
        name="IPK_Wpn_Ankusha_Mahout", shaft="teak", fit="iron", metal="iron", grip="rope",
        bands=(-0.20, 0.20)),
        "Working mahout's ankusha, 0.77 m: teak shaft, iron spike, hook and ferrules, rope grip."),
    "IPK_Wpn_Pasha_Rope": (pasha, dict(
        name="IPK_Wpn_Pasha_Rope", cord=["rope", "sinew"], ring="iron", tassel="rope"),
        "Pasha (noose / lasso) lying coiled on the ground: twisted two-strand rope coil, running loop "
        "through an iron ring, tasselled tail. About 0.75 m across."),
    "IPK_Wpn_Pasha_Divine": (pasha, dict(
        name="IPK_Wpn_Pasha_Divine", cord=["gold", "silk_red"], ring="gold", tassel="silk_red", weights="ruby",
        r=0.009),
        "Divine pasha (Varuna's / Yama's noose): gold and red-silk twisted cord, gold ring, five gold "
        "weights with rubies on the loop, red tassel."),
    "IPK_Wpn_Vajra_Indra": (vajra, dict(name="IPK_Wpn_Vajra_Indra", metal="gold", prongs=4, gem="ruby"),
        "Indra's vajra, 0.30 m: gold, double-ended, four curved prongs per end closing on a central "
        "spike, lotus bulbs and makara knobs, ruby points. Pivot at the centre of the grip."),
    "IPK_Wpn_Vajra_Bronze": (vajra, dict(name="IPK_Wpn_Vajra_Bronze", metal="bronze", prongs=8, bulge=0.05,
                                         H=0.17),
        "Ritual / temple vajra in bronze, 0.34 m, eight prongs per end. Shrine and yajna dressing."),
    "IPK_Wpn_Hala_Balarama": (hala, dict(name="IPK_Wpn_Hala_Balarama", shaft="teak", fit="gold", metal="iron"),
        "Balarama's hala (plough weapon), 1.75 m: teak staff with gold bands and a forward-angled beam "
        "ending in an iron ploughshare. Pivot at the grip, head +Z, share toward +X."),
    "IPK_Wpn_Mudgara": (mudgara, dict(name="IPK_Wpn_Mudgara", wood="sal_wood", metal="iron"),
        "Mudgara war club, 0.94 m: swelling sal-wood club with iron rings and studs, rope grip. "
        "Pivot at the grip."),
}

if __name__ == "__main__":
    ipk.run_cli(B, HERE)
