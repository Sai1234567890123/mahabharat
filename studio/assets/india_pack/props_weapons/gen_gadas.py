"""Gadas (maces): Bhima's, Duryodhana's, a generic bronze gada, a wooden training mace.

Upright along +Z, PIVOT AT THE GRIP centre, head up. Run: python3 gen_gadas.py [out] [--only A] [--no-render]
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wlib as W  # noqa: E402
from wlib import ipk  # noqa: E402


def gada(v):
    s = v.get("scale", 1.0)
    R = v["R"]                          # head radius
    zs, zh = v["shaft_top"], v["head_h"]  # shaft top (collar start) and head height
    r_sh = v.get("r_shaft", 0.03)
    # pommel
    W.lathe("pommel", [(0.0, -0.20 * s), (0.02, -0.198 * s), (0.04, -0.185 * s), (0.046, -0.165 * s),
                       (0.036, -0.145 * s), (r_sh * 1.15, -0.135 * s), (r_sh * 1.1, -0.12 * s)], v["fit"], 20)
    # grip with wrap ridges
    W.lathe_mod("grip", [(r_sh * 1.12 + 0.0025 * (k % 2), -0.125 * s + k * 0.25 * s / 24) for k in range(25)],
                v["grip"], 16)
    # shaft
    W.rod("shaft", 0.12 * s, zs, r_sh, v["shaft"], 16, r1=r_sh * 1.12)
    for z in v.get("bands", []):
        W.band(f"band{z}", z, r_sh * 1.12 + 0.006, 0.022, v["fit"], 20, bead=0.003)
    if v.get("spiral"):           # gold spiral inlay up the enamel shaft
        pts = []
        n = 120
        for k in range(n + 1):
            t = k / n
            z = 0.15 * s + (zs - 0.2 * s) * t
            a = t * 2 * math.pi * 7
            rr = r_sh * (1 + 0.12 * t) + 0.0012
            pts.append((rr * math.cos(a), rr * math.sin(a), z))
        W.sweep("spiral", pts, 0.0035, 0.0035, v["fit"], 6)
    # collar (lotus) under the head
    z0 = zs
    petals = v.get("petals", 0)
    prof = [(r_sh * 1.12, z0 - 0.01), (r_sh * 1.6, z0 + 0.01), (r_sh * 1.4, z0 + 0.03), (R * 0.45, z0 + 0.075),
            (R * 0.55, z0 + 0.095), (R * 0.3, z0 + 0.11)]
    W.lathe_mod("collar", prof, v["collar"], 48,
                (lambda a, z: 1 + 0.18 * max(0, math.cos(petals * a)) ** 3 * max(0, (z - z0) / 0.1))
                if petals else None)
    # head: ovoid with raised ribs
    hb = z0 + 0.06
    n_rib, amp = v.get("ribs", 8), v.get("rib_amp", 0.10)
    hp = []
    N = 18
    for k in range(N + 1):
        t = k / N
        r = R * math.sin(math.pi * min(t * 0.98 + 0.02, 1.0)) ** 0.75 * (1 + 0.08 * (t - 0.5))
        hp.append((max(r, 0.0), hb + zh * t))
    hp[0] = (R * 0.25, hb)
    hp[-1] = (0.0, hb + zh)

    def rib(a, z):
        t = (z - hb) / zh
        w = math.sin(math.pi * max(0.0, min(1.0, t))) ** 1.5
        return 1 + amp * w * (0.5 + 0.5 * math.cos(n_rib * a)) ** v.get("rib_sharp", 3)
    W.lathe_mod("head", hp, v["head"], 16 * n_rib if n_rib <= 8 else 6 * n_rib, rib)
    if v.get("rib_mat"):          # metal strips riding on the rib crests
        for k in range(n_rib):
            a = 2 * math.pi * k / n_rib
            pts, rads = [], []
            for (r, z) in hp[2:-2]:
                rr = r * rib(a, z) + 0.002
                pts.append((rr * math.cos(a), rr * math.sin(a), z))
                t = (z - hb) / zh
                rads.append(0.004 + 0.011 * math.sin(math.pi * t))
            W.sweep(f"ribm{k}", pts, rads, [r * 0.55 for r in rads], v["rib_mat"], 8,
                    side=W.Vector((-math.sin(a), math.cos(a), 0)))
    # equator band with gems
    if v.get("eq_band"):
        mz = hb + zh * 0.5
        rr = R * 1.02
        ipk.smooth(ipk.torus("eq", rr * (1 + amp * 0.35), 0.012, (0, 0, mz), v["fit"], 48, 8))
        if v.get("gem"):
            for k in range(n_rib):
                a = 2 * math.pi * (k + 0.5) / n_rib
                rg = rr * (1 + amp * 0.35) + 0.008
                W.gem(f"gem{k}", (rg * math.cos(a), rg * math.sin(a), mz), 0.013, v["gem"], 10)
    # top crown and finial
    zt = hb + zh
    W.lathe_mod("crown", [(0.0, zt - 0.04), (R * 0.32, zt - 0.03), (R * 0.36, zt - 0.005), (R * 0.22, zt + 0.02),
                          (R * 0.10, zt + 0.03), (0.0, zt + 0.032)], v["collar"], 32,
                (lambda a, z: 1 + 0.15 * max(0, math.cos(petals * a)) ** 3) if petals else None)
    fin = v.get("finial", "knob")
    if fin == "bud":
        W.lathe("fin", [(0.0, zt + 0.02), (0.02, zt + 0.03), (0.03, zt + 0.055), (0.024, zt + 0.08),
                        (0.01, zt + 0.10), (0.0, zt + 0.115)], v["fit"], 16)
    elif fin == "knob":
        W.lathe("fin", [(0.0, zt + 0.02), (0.018, zt + 0.03), (0.022, zt + 0.045), (0.0, zt + 0.06)], v["fit"], 12)
    W.VIEW["views"] = [("front", 4, 0, None, None), ("3q", 20, 35, None, None),
                       ("head", 22, 30, (0, 0, hb + zh * 0.45), R * 3.2)]
    return ipk.finish(v["name"])


G = {
    "IPK_Wpn_Gada_Bhima": (gada, dict(
        name="IPK_Wpn_Gada_Bhima", R=0.205, shaft_top=1.0, head_h=0.40, r_shaft=0.032, ribs=8, rib_amp=0.11,
        rib_sharp=4, head="iron", shaft="iron", fit="bronze", rib_mat="bronze_dark", collar="bronze", grip="leather",
        bands=(0.16, 0.48, 0.80), finial="knob"),
        "Bhima's gada, 1.65 m: huge plain iron head with eight bronze-toned raised ribs, iron shaft, bronze "
        "collars and bands, leather grip. Pivot at the grip, head +Z."),
    "IPK_Wpn_Gada_Duryodhana": (gada, dict(
        name="IPK_Wpn_Gada_Duryodhana", R=0.17, shaft_top=0.98, head_h=0.34, r_shaft=0.028, ribs=12,
        rib_amp=0.09, rib_sharp=3, head="gold", shaft="lacquer_blk", fit="gold", collar="gold",
        grip="silk_red", bands=(0.15, 0.42, 0.70), petals=12, eq_band=True, gem="ruby", finial="bud",
        spiral=True),
        "Duryodhana's gada, 1.55 m: fluted gold head with a ruby-studded equator band, lotus-petal collar "
        "and crown, lotus-bud finial, black-enamel shaft with a gold spiral inlay, red silk grip."),
    "IPK_Wpn_Gada_Bronze": (gada, dict(
        name="IPK_Wpn_Gada_Bronze", R=0.13, shaft_top=0.88, head_h=0.27, r_shaft=0.026, ribs=8, rib_amp=0.12,
        rib_sharp=3, head="bronze", shaft="teak", fit="brass", collar="brass", grip="leather",
        bands=(0.15, 0.5), finial="knob"),
        "Generic warrior's gada, 1.3 m: ribbed bronze head, teak shaft, brass collars. Army lines and "
        "armoury dressing."),
    "IPK_Wpn_Gada_Training": (gada, dict(
        name="IPK_Wpn_Gada_Training", R=0.15, shaft_top=0.80, head_h=0.33, r_shaft=0.03, ribs=6, rib_amp=0.05,
        rib_sharp=2, head="sal_wood", shaft="sal_wood", fit="iron", collar="sal_wood", grip="rope",
        bands=(0.15,), finial="none"),
        "Wooden training gada (practice mace for the gurukul / akhara), 1.3 m, sal wood with an iron band "
        "and rope grip."),
}

if __name__ == "__main__":
    ipk.run_cli(G, HERE)
