"""Bladed and pole weapons: khadga swords, shakti / tomara / kunta spears, trishuls, parashu axes.

All upright along +Z with the PIVOT AT THE GRIP; blades lie in the XZ plane (flat faces toward -Y).
Run: python3 gen_blades.py [out_dir] [--only A,B] [--no-render]
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wlib as W  # noqa: E402
from wlib import ipk, Vector, X, Y  # noqa: E402


def blade(name, prof, material, z0=0.0, e=1.6, segs=8, bend=0.0, n=4):
    """prof: (dz, half_width, half_thick) from the base to the tip; bend: x offset at the tip (curve)."""
    L = prof[-1][0]
    ctrl = [(bend * (dz / L) ** 2, 0, z0 + dz) for dz, w, t in prof]
    vals = [(w, t) for dz, w, t in prof]
    return W.csweep(name, ctrl, vals, material, segs, n, X, e)


def hilt(v, z_guard):
    """Indian period hilt: disc pommel with a knob, bulged grip, cross-guard with bud quillons
    and langets running up the blade. Grip centre at z=0."""
    m, gm = v.get("hilt", "brass"), v.get("grip", "leather")
    pr = v.get("pommel_r", 0.038)
    W.lathe("pommel", [(0.0, -0.125), (0.007, -0.123), (0.009, -0.112), (0.006, -0.104), (pr * 0.5, -0.100),
                       (pr, -0.094), (pr * 0.98, -0.086), (pr * 0.4, -0.079), (0.016, -0.072)], m, 24)
    W.lathe("grip", [(0.0, -0.075), (0.016, -0.075), (0.019, -0.05), (0.023, 0.0), (0.019, 0.045),
                     (0.017, z_guard - 0.012), (0.0, z_guard - 0.012)], gm, 16)
    W.band("gb0", -0.072, 0.019, 0.012, m, 16)
    W.band("gb1", z_guard - 0.012, 0.020, 0.012, m, 16)
    W.band("gmid", 0.0, 0.024, 0.008, m, 16)
    gw = v.get("guard_w", 0.075)
    W.csweep("guard", [(-gw, 0, z_guard + 0.012), (-gw * 0.5, 0, z_guard + 0.004), (0, 0, z_guard),
                       (gw * 0.5, 0, z_guard + 0.004), (gw, 0, z_guard + 0.012)],
             [(0.006, 0.006), (0.009, 0.011), (0.012, 0.014), (0.009, 0.011), (0.006, 0.006)], m, 10, 4, Y)
    for sx in (-1, 1):
        W.lathe(f"bud{sx}", [(0.0, -0.004), (0.009, 0.0), (0.011, 0.008), (0.006, 0.017), (0.0, 0.022)], m, 12,
                loc=(sx * gw, 0, z_guard + 0.012), rot=(0, sx * math.radians(70), 0))
    # langets: tongues up onto the blade faces
    for sy in (-1, 1):
        lg = ipk.extrude_profile(f"lang{sy}", [(-0.012, 0), (0.012, 0), (0.006, 0.05), (0.0, 0.065), (-0.006, 0.05)],
                                 0.003, m)
        W.xform(lg, W.tr(0, sy * (v.get("blade_t", 0.004) + 0.0012), z_guard + 0.006))


def sword(v):
    zg = 0.07
    hilt(v, zg)
    blade("blade", v["prof"], v.get("steel", "steel"), zg + 0.012, v.get("e", 1.7), 10, v.get("bend", 0.0))
    if v.get("ricasso"):
        W.lathe("ric", [(0.0, zg + 0.005), (0.02, zg + 0.008), (0.017, zg + 0.035), (0.0, zg + 0.04)],
                v.get("hilt", "brass"), 12)
    for k, g in enumerate(v.get("gems", [])):
        W.gem(f"gem{k}", (0, -0.0245, 0.0), 0.006, g, 8, (1, 0.6, 1))
        W.gem(f"gemb{k}", (0, 0.0245, 0.0), 0.006, g, 8, (1, 0.6, 1))
    L = v["prof"][-1][0]
    W.VIEW["views"] = [("front", 4, 0, None, None), ("hilt", 12, 35, (0, 0, 0.0), 0.3),
                       ("tip", 10, 20, (v.get("bend", 0), 0, zg + L - 0.08), 0.24)]
    return ipk.finish(v["name"])


def spear(v):
    """Shaft from the butt (z_butt < 0) to the socket; grip centre at z=0."""
    zb, zt = v["z_butt"], v["z_top"]
    rs = v.get("r_shaft", 0.016)
    W.rod("shaft", zb + 0.06, zt, rs, v.get("shaft", "bamboo"), 12, r1=rs * 0.9)
    W.lathe("butt", [(0.0, zb), (rs * 0.5, zb + 0.02), (rs * 1.15, zb + 0.055), (rs * 1.15, zb + 0.07),
                     (rs * 1.0, zb + 0.075)], v.get("butt", "iron"), 12)
    W.lathe_mod("grip", [(rs * 1.08 + 0.0015 * (k % 2), -0.12 + k * 0.24 / 18) for k in range(19)],
                v.get("grip", "leather"), 12)
    m = v.get("metal", "iron")
    rr = rs * 0.9
    W.lathe("socket", [(rr * 1.05, zt - 0.10), (rr * 1.3, zt - 0.095), (rr * 1.25, zt - 0.01), (rr * 1.5, zt),
                       (rr * 1.1, zt + 0.02), (rr * 0.8, zt + 0.03)], m, 14)
    for z in v.get("collars", []):
        W.band(f"col{z}", z, rr * 1.35, 0.016, v.get("fit", "brass"), 14, bead=0.002)
    hz = zt + 0.025
    kind = v["head"]
    if kind == "leaf":
        L, Wd = v.get("hl", 0.30), v.get("hw", 0.035)
        prof = [(0.0, 0.010, 0.007), (0.06, 0.8, 0.0065), (0.13, 1.0, 0.006), (0.22, 0.85, 0.005), (0.30, 0.55, 0.0038),
                (0.36, 0.25, 0.0025), (0.40, 0.0, 0.0)]
        prof = [(dz / 0.40 * L, (w if k == 0 else w * Wd), t) for k, (dz, w, t) in enumerate(prof)]
        blade("head", prof, v.get("blade", "steel"), hz, 1.7, 10)
    elif kind == "flame":   # shakti: wavy flame blade
        L, Wd = v.get("hl", 0.34), v.get("hw", 0.05)
        prof = []
        n = 16
        for k in range(n + 1):
            t = k / n
            base = Wd * (math.sin(math.pi * min(1, t * 1.25)) ** 0.7 if t < 0.8 else (1 - t) / 0.2 * 0.59)
            wave = 1 + 0.14 * math.sin(t * math.pi * 5) * (1 - t)
            prof.append((L * t, max(base * wave, 0.009 * (1 - t)) if k < n else 0.0,
                         0.0075 * (1 - 0.7 * t) if k < n else 0.0))
        blade("head", prof, v.get("blade", "steel"), hz, 1.7, 10, n=2)
        W.sweep("midrib", [(0, 0, hz), (0, 0, hz + L * 0.5), (0, 0, hz + L * 0.85)], [0.004, 0.003, 0.0],
                [0.0085, 0.006, 0.0], m, 8)
    elif kind == "needle":   # tomara: slim tapering head
        L = v.get("hl", 0.18)
        W.sweep("head", [(0, 0, hz), (0, 0, hz + L * 0.25), (0, 0, hz + L)], [0.011, 0.009, 0.0],
                [0.006, 0.006, 0.0], v.get("blade", "iron"), 4, smooth=False)
    if v.get("tassel"):
        tz = zt - 0.11
        W.lathe("tassel", [(rr * 1.4, tz + 0.01), (0.03, tz - 0.03), (0.042, tz - 0.12), (0.03, tz - 0.16),
                           (0.0, tz - 0.165)], v["tassel"], 16)
        W.lathe_mod("tassel_f", [(0.03, tz - 0.06), (0.046, tz - 0.12), (0.034, tz - 0.17), (0.0, tz - 0.18)],
                    v["tassel"], 32, lambda a, z: 1 + 0.18 * abs(math.sin(8 * a)))
    if v.get("bell"):
        bz = zt - 0.13
        W.lathe("bell", [(0.0, bz + 0.03), (0.012, bz + 0.028), (0.02, bz + 0.01), (0.026, bz - 0.01),
                         (0.022, bz - 0.012), (0.0, bz - 0.01)], v.get("fit", "brass"), 14)
    W.VIEW["views"] = [("front", 4, 0, None, None), ("head", 12, 30, (0, 0, zt + v.get("hl", 0.3) * 0.4),
                                                      v.get("hl", 0.3) * 2.0),
                       ("head3q", 30, 65, (0, 0, zt + v.get("hl", 0.3) * 0.3), v.get("hl", 0.3) * 2.4)]
    return ipk.finish(v["name"])


def trishul(v):
    zb, zt = v["z_butt"], v["z_top"]
    rs = v.get("r_shaft", 0.017)
    m, sm = v.get("metal", "iron"), v.get("shaft", "teak")
    W.rod("shaft", zb + 0.05, zt - 0.02, rs, sm, 14)
    W.lathe("butt", [(0.0, zb), (rs * 0.6, zb + 0.015), (rs * 1.2, zb + 0.05), (rs * 1.05, zb + 0.06)], m, 12)
    W.lathe_mod("grip", [(rs * 1.08 + 0.0015 * (k % 2), -0.11 + k * 0.22 / 16) for k in range(17)],
                v.get("grip", "leather"), 12)
    fit = v.get("fit", "brass")
    W.lathe("socket", [(rs, zt - 0.12), (rs * 1.35, zt - 0.11), (rs * 1.3, zt - 0.03), (rs * 1.8, zt - 0.02),
                       (rs * 1.6, zt), (rs * 1.0, zt + 0.01)], fit, 16)
    for z in v.get("collars", []):
        W.band(f"c{z}", z, rs * 1.4, 0.016, fit, 16, bead=0.002)
    # crossbar (crescent) joining the prongs
    sp = v.get("spread", 0.12)
    W.csweep("bar", [(-sp * 0.75, 0, zt + 0.045), (-sp * 0.4, 0, zt + 0.012), (0, 0, zt + 0.006),
                     (sp * 0.4, 0, zt + 0.012), (sp * 0.75, 0, zt + 0.045)],
             [(0.008, 0.012)] * 5, m, 10, 4, Y)
    # central blade
    cl = v.get("center_len", 0.30)
    blade("mid", [(0.0, 0.016, 0.008), (cl * 0.15, 0.024, 0.008), (cl * 0.55, 0.020, 0.007), (cl * 0.85, 0.011, 0.005),
                  (cl, 0.0, 0.0)], m, zt + 0.005, 1.6, 8)
    # side prongs: flame curve outward then up, flat blades
    for sx in (-1, 1):
        ctrl = [(sx * sp * 0.72, 0, zt + 0.04), (sx * sp * 1.0, 0, zt + 0.09), (sx * sp * 1.05, 0, zt + 0.15),
                (sx * sp * 0.92, 0, zt + 0.21), (sx * sp * 0.78, 0, zt + 0.255)]
        vals = [(0.006, 0.014), (0.0062, 0.017), (0.0058, 0.013), (0.0045, 0.007), (0.0, 0.0)]
        W.csweep(f"prong{sx}", ctrl, vals, m, 8, 5, Y, e=1.5)
    if v.get("damaru"):
        dz = zt - 0.20
        W.lathe("damaru", [(0.0, dz - 0.05), (0.034, dz - 0.05), (0.036, dz - 0.045), (0.012, dz), (0.036, dz + 0.045),
                           (0.034, dz + 0.05), (0.0, dz + 0.05)], "teak", 20, loc=(0.0, -0.045, 0),
                rot=(0, 0, 0))
        for zz in (dz - 0.047, dz + 0.047):
            ipk.smooth(ipk.torus(f"dr{zz}", 0.035, 0.003, (0.0, -0.045, zz), "silk_red", 20, 6))
        W.sweep("cord", [(0.0, -0.045, dz), (0.0, -0.025, dz + 0.01), (0.0, -rs, dz + 0.03)], 0.003, 0.003,
                "silk_red", 6)
        ipk.smooth(ipk.torus("tie", rs + 0.003, 0.003, (0, 0, dz + 0.03), "silk_red", 16, 6))
        for k, sx in enumerate((-0.012, 0.012)):  # ribbon ends
            W.sweep(f"rib{k}", [(0, -rs - 0.002, dz + 0.03), (sx, -rs - 0.01, dz - 0.03), (sx * 2, -rs - 0.012, dz - 0.10)],
                    0.008, 0.0015, "silk_saffron", 6, Y)
    W.VIEW["views"] = [("front", 4, 0, None, None), ("head", 10, 25, (0, 0, zt + 0.12), 0.5),
                       ("3q", 22, 40, None, None)]
    return ipk.finish(v["name"])


def axe(v):
    zb, zt = v["z_butt"], v["z_top"]
    rs = v.get("r_shaft", 0.019)
    m, fit = v.get("metal", "iron"), v.get("fit", "brass")
    W.rod("haft", zb + 0.04, zt, rs, v.get("shaft", "teak"), 14, r1=rs * 1.1)
    W.lathe("butt", [(0.0, zb), (rs * 1.1, zb + 0.005), (rs * 1.25, zb + 0.03), (rs * 1.1, zb + 0.045)], fit, 14)
    W.lathe_mod("grip", [(rs * 1.1 + 0.0015 * (k % 2), -0.12 + k * 0.24 / 18) for k in range(19)],
                v.get("grip", "leather"), 12)
    hz = v["head_z"]
    s = v.get("hs", 1.0)
    # eye: collar around the haft
    W.lathe("eye", [(0.0, hz - 0.075 * s), (rs * 1.6, hz - 0.07 * s), (rs * 1.75, hz - 0.05 * s),
                    (rs * 1.75, hz + 0.05 * s), (rs * 1.6, hz + 0.07 * s), (0.0, hz + 0.075 * s)], m, 16)
    for z in (hz - 0.08 * s, hz + 0.08 * s):
        W.band(f"eb{z}", z, rs * 1.6, 0.014, fit, 16, bead=0.002)
    # crescent blade to +X
    top = [(0.028 + 0.232 * t, 0.048 + 0.16 * t ** 2.2) for t in [k / 6 for k in range(7)]]
    edge = [(0.26 + 0.06 * math.sin(math.pi * u), 0.208 - 0.416 * u) for u in [k / 12 for k in range(1, 12)]]
    outline = top + edge + [(x, -z) for x, z in reversed(top)]
    outline = [(x * s, hz + z * s) for x, z in outline]
    W.lens_plate("blade", outline, lambda x, z: 0.011 * s * max(0.12, 1 - (x / (0.32 * s)) ** 1.5),
                 v.get("blade", "steel"))
    # back spike / knob
    if v.get("back") == "spike":
        W.sweep("spike", [(-rs * 1.5, 0, hz), (-0.06 * s, 0, hz + 0.005), (-0.11 * s, 0, hz + 0.012)],
                [0.02 * s, 0.012 * s, 0.0], [0.012 * s, 0.008 * s, 0.0], m, 6, Y)
    else:
        W.lathe("knob", [(0.0, -0.005), (0.02 * s, 0.0), (0.024 * s, 0.03 * s), (0.0, 0.045 * s)], m, 12,
                loc=(-rs * 1.4, 0, hz), rot=(0, -math.pi / 2, 0))
    W.lathe("top", [(0.0, zt), (rs * 1.4, zt), (rs * 1.2, zt + 0.02), (0.0, zt + 0.04)], fit, 12)
    if v.get("orn"):
        for k, (x, z) in enumerate(((0.09, 0.0), (0.06, 0.03), (0.06, -0.03))):
            W.gem(f"o{k}", (x * s, -0.010 * s, hz + z * s), 0.008 * s, v["orn"], 10, (1, 0.5, 1))
            W.gem(f"ob{k}", (x * s, 0.010 * s, hz + z * s), 0.008 * s, v["orn"], 10, (1, 0.5, 1))
    W.VIEW["views"] = [("front", 4, 0, None, None), ("head", 12, 25, (0.1 * s, 0, hz), 0.55 * s),
                       ("3q", 22, 40, None, None)]
    return ipk.finish(v["name"])


KH_BROAD = [(0.0, 0.022, 0.0045), (0.10, 0.023, 0.0042), (0.35, 0.026, 0.0038), (0.58, 0.032, 0.0034),
            (0.66, 0.034, 0.0032), (0.71, 0.030, 0.0028), (0.74, 0.020, 0.0022), (0.755, 0.0, 0.0)]
KH_STRAIGHT = [(0.0, 0.020, 0.0045), (0.15, 0.019, 0.0042), (0.50, 0.017, 0.0036), (0.70, 0.014, 0.003),
               (0.78, 0.008, 0.0022), (0.82, 0.0, 0.0)]
KH_CURVED = [(0.0, 0.019, 0.0048), (0.20, 0.020, 0.0042), (0.50, 0.022, 0.0036), (0.68, 0.021, 0.003),
             (0.76, 0.012, 0.0022), (0.80, 0.0, 0.0)]

B = {
    "IPK_Wpn_Khadga_Broad": (sword, dict(name="IPK_Wpn_Khadga_Broad", prof=KH_BROAD, hilt="brass",
                                         grip="leather", guard_w=0.07, ricasso=True),
                             "Broad khadga, 0.95 m: straight double-edged blade widening to a rounded "
                             "spoon tip, brass disc-pommel hilt with bud quillons. Pivot at the grip."),
    "IPK_Wpn_Khadga_Straight": (sword, dict(name="IPK_Wpn_Khadga_Straight", prof=KH_STRAIGHT, hilt="iron",
                                            grip="hide_dark", guard_w=0.06, steel="steel_dark"),
                                "Soldier's straight pointed khadga, 1.0 m, dark iron hilt."),
    "IPK_Wpn_Khadga_Royal": (sword, dict(name="IPK_Wpn_Khadga_Royal", prof=KH_BROAD, hilt="gold",
                                         grip="silk_red", guard_w=0.08, ricasso=True, gems=["ruby"],
                                         pommel_r=0.042),
                             "Royal khadga: broad spoon-tipped blade with a gold hilt, red silk grip and "
                             "ruby studs. Princes and court scenes."),
    "IPK_Wpn_Khadga_Curved": (sword, dict(name="IPK_Wpn_Khadga_Curved", prof=KH_CURVED, hilt="bronze",
                                          grip="leather", guard_w=0.065, bend=0.07),
                              "Gently curved khadga (nistrimsha), 1.0 m, bronze hilt; a period curve, not a "
                              "later talwar."),
    "IPK_Wpn_Spear_Shakti": (spear, dict(name="IPK_Wpn_Spear_Shakti", z_butt=-0.75, z_top=1.20, head="flame",
                                         hl=0.38, hw=0.05, metal="gold", blade="steel", shaft="lacquer_red",
                                         collars=(0.95, 1.05), fit="gold", tassel="silk_red", r_shaft=0.018),
                             "Shakti spear, 2.3 m: wavy flame-shaped steel head on a gold socket, red tassel, "
                             "red-lacquer shaft. Karna's Vasavi Shakti stand-in. Pivot at the grip."),
    "IPK_Wpn_Spear_Tomara": (spear, dict(name="IPK_Wpn_Spear_Tomara", z_butt=-0.55, z_top=1.05, head="needle",
                                         hl=0.18, metal="iron", blade="iron", shaft="bamboo", bell=True,
                                         collars=(0.92,), r_shaft=0.013),
                             "Tomara javelin, 1.8 m: slim iron head, small brass bell, bamboo shaft."),
    "IPK_Wpn_Spear_Kunta": (spear, dict(name="IPK_Wpn_Spear_Kunta", z_butt=-0.85, z_top=1.55, head="leaf",
                                        hl=0.34, hw=0.032, metal="iron", blade="steel", shaft="teak",
                                        collars=(1.35, 1.45), fit="brass", r_shaft=0.017),
                            "Kunta lance, 2.8 m: long leaf blade on a teak shaft with brass collars and an "
                            "iron butt spike. Infantry and chariot-side lance."),
    "IPK_Wpn_Trishul_Shiva": (trishul, dict(name="IPK_Wpn_Trishul_Shiva", z_butt=-0.5, z_top=1.0, metal="steel",
                                            shaft="teak_dark", fit="gold", collars=(0.78,), damaru=True,
                                            center_len=0.32, spread=0.13),
                              "Trishul, 1.85 m: steel trident with flame-curved side prongs, gold socket, a "
                              "small damaru drum and saffron ribbons tied below the head."),
    "IPK_Wpn_Trishul_Battle": (trishul, dict(name="IPK_Wpn_Trishul_Battle", z_butt=-0.55, z_top=1.0, metal="iron",
                                             shaft="sal_wood", fit="iron", collars=(0.75, 0.85), center_len=0.27,
                                             spread=0.11),
                               "Plain iron battle trishul, 1.8 m, sal-wood shaft."),
    "IPK_Wpn_Parashu_Parashurama": (axe, dict(name="IPK_Wpn_Parashu_Parashurama", z_butt=-0.25, z_top=1.02,
                                              head_z=0.86, hs=1.25, metal="iron", fit="gold", blade="steel",
                                              shaft="teak_dark", back="spike", orn="ruby", r_shaft=0.021),
                                   "Parashurama's parashu, 1.3 m: great crescent steel blade with a back spike, "
                                   "gold collars and ruby bosses, dark teak haft. Pivot at the grip."),
    "IPK_Wpn_Parashu_Soldier": (axe, dict(name="IPK_Wpn_Parashu_Soldier", z_butt=-0.2, z_top=0.78, head_z=0.66,
                                          hs=0.8, metal="iron", fit="iron", blade="steel_dark", shaft="sal_wood",
                                          back="knob"),
                                "Soldier's battle axe, 1.0 m, iron crescent head, sal-wood haft."),
}

if __name__ == "__main__":
    ipk.run_cli(B, HERE)
