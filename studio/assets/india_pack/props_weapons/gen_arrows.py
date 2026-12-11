"""Arrows (crescent, needle, barbed, gold), an arrow sheaf, and quivers with arrows inside.

Arrows stand along +Z with the NOCK AT THE ORIGIN, head up. Quivers stand on Z=0.
Run: python3 gen_arrows.py [out_dir] [--only A,B] [--no-render]
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wlib as W  # noqa: E402
from wlib import ipk, Vector  # noqa: E402

SHAFT_R = 0.0045


def wrap_cyl(ob, r):
    """Bend a part built in the XZ plane (front face toward -Y, y<=0 is outward) onto a
    vertical cylinder of radius r centred on the Z axis, so plaques hug a round body."""
    for vt in ob.data.vertices:
        x, y, z = vt.co
        rad = r - y
        phi = -math.pi / 2 + x / r
        vt.co = (rad * math.cos(phi), rad * math.sin(phi), z)
    return ob


def head(kind, z0, metal):
    """Arrow head parts sitting on top of the shaft end at z0."""
    out = []
    sock = W.lathe("sock", [(SHAFT_R * 1.05, z0 - 0.03), (SHAFT_R * 1.25, z0 - 0.028), (SHAFT_R * 1.2, z0),
                            (SHAFT_R * 0.9, z0 + 0.012), (0.0, z0 + 0.016)], metal, 10)
    out.append(sock)
    if kind == "crescent":     # ardhachandra: half-moon blade, horns forward
        R, zc = 0.048, z0 + 0.062
        pts_o, pts_i = [], []
        n = 18
        for k in range(n + 1):
            t = k / n
            th = math.radians(200 + 140 * t)
            po = Vector((R * math.cos(th), 0, zc + R * math.sin(th)))
            nin = (Vector((0, 0, zc)) - po).normalized()
            w = 0.022 * math.sin(math.pi * t) ** 0.75 + 0.0008
            pts_o.append((po.x, po.z))
            pts_i.append((po.x + nin.x * w, po.z + nin.z * w))
        outline = pts_o + list(reversed(pts_i))
        out.append(W.lens_plate("blade", outline, lambda x, z: 0.0022, metal))
        out.append(W.sweep("neck", [(0, 0, z0 + 0.004), (0, 0, zc - R + 0.012)], [0.0042, 0.003], [0.0042, 0.003],
                           metal, 8))
    elif kind == "needle":     # suchimukha: long square bodkin
        zs = [z0 + 0.010, z0 + 0.03, z0 + 0.075, z0 + 0.10]
        out.append(W.sweep("needle", [(0, 0, z) for z in zs], [0.0052, 0.0047, 0.0022, 0.0], None, metal, 4,
                           e=1.0, smooth=False))
    elif kind == "barbed":     # leaf head with two back-swept barbs
        o = [(0.0, 0.075), (0.007, 0.055), (0.012, 0.032), (0.014, 0.014), (0.019, -0.012), (0.0105, 0.004),
             (0.0048, -0.006)]
        outline = [(x, z0 + 0.012 + z) for x, z in o] + [(-x, z0 + 0.012 + z) for x, z in reversed(o[1:])]
        out.append(W.lens_plate("blade", outline, lambda x, z: 0.0026, metal))
    elif kind == "leaf":       # broad leaf (bhalla-like) head
        o = [(0.0, 0.085), (0.008, 0.066), (0.015, 0.038), (0.016, 0.02), (0.011, 0.006), (0.0046, 0.0)]
        outline = [(x, z0 + 0.008 + z) for x, z in o] + [(-x, z0 + 0.008 + z) for x, z in reversed(o[1:])]
        out.append(W.lens_plate("blade", outline, lambda x, z: 0.0032, metal))
    return out


def arrow_parts(v, tag="", L=None, show_from=0.0):
    """Full arrow along +Z, nock at 0. show_from: skip the shaft below this z (inside a quiver)."""
    L = L or v.get("L", 0.86)
    shaft_m = v.get("shaft", "reed")
    parts = [W.rod("shaft" + tag, 0.012, show_from if show_from > 0 else L - 0.02, SHAFT_R, shaft_m, 8)]
    parts.append(W.lathe("nock" + tag, [(0.0, -0.002), (0.0040, -0.001), (0.0052, 0.008), (0.0050, 0.016),
                                       (SHAFT_R * 0.95, 0.022)], v.get("nock", "horn"), 8))
    for x in (-0.0026, 0.0026):     # nock horns either side of the string slot
        parts.append(ipk.box("nh" + tag + str(x), (0.0018, 0.0062, 0.008), (x, 0, -0.008), v.get("nock", "horn")))
    f0, fl = 0.035, v.get("flen", 0.17)
    parts += W.fletching("fl" + tag, f0, fl, v.get("fh", 0.016), v.get("feather", "feather_wht"), SHAFT_R, 3,
                         math.pi / 2, 0.0012, v.get("fshape", "parabolic"))
    for z in (f0 - 0.008, f0 + fl + 0.004):
        parts.append(W.band("w" + tag + str(z), z, SHAFT_R + 0.0012, 0.012, v.get("wrap", "sinew"), 8))
    if show_from <= 0:
        parts.append(W.band("hw" + tag, L - 0.04, SHAFT_R + 0.0012, 0.022, v.get("wrap", "sinew"), 8))
        parts += head(v.get("head", "crescent"), L, v.get("metal", "iron"))
    for b in v.get("bands", []):
        z, m = b
        parts.append(W.band("gb" + tag + str(z), z, SHAFT_R + 0.0012, 0.008, m, 8))
    return parts


def arrow(v):
    arrow_parts(v)
    W.VIEW["views"] = [("front", 4, 0, None, None), ("head", 12, 30, (0, 0, v.get("L", 0.86) + 0.03), 0.16),
                       ("fletch", 15, 40, (0, 0, 0.11), 0.26)]
    return ipk.finish(v["name"])


def sheaf(v):
    """A bundle of arrows tied with cord, standing on its heads? No: nocks down, heads up."""
    rng = random.Random(v.get("seed", 3))
    kinds = v["kinds"]
    n = v["n"]
    objs = []
    k = 0
    rings = [(0.0, 1)] + [(0.0105, 6), (0.021, 12)]
    for (r, cnt) in rings:
        for i in range(cnt):
            if k >= n:
                break
            a = 2 * math.pi * i / cnt + rng.uniform(-0.15, 0.15)
            x, y = r * math.cos(a), r * math.sin(a)
            av = dict(v["arrow"], head=kinds[k % len(kinds)])
            before = set(o.name for o in ipk.bpy.context.scene.objects)
            arrow_parts(av, tag=f"_{k}_")
            new = [o for o in ipk.bpy.context.scene.objects if o.name not in before]
            tilt = Vector((x, y, 0)) * 1.2
            M = W.tr(x, y, rng.uniform(0.0, 0.012)) @ W.rotm("Z", rng.uniform(0, 6.28))
            M = M @ W.rotm("X", -tilt.y) @ W.rotm("Y", tilt.x)
            for o in new:
                W.xform(o, M)
            objs += new
            k += 1
    for z in (0.30, 0.52):
        ipk.torus(f"cord{z}", 0.031, 0.0035, (0, 0, z), "rope", 28, 6)
    ipk.box("knot", (0.012, 0.012, 0.016), (0.0, -0.033, 0.515), "rope")
    W.VIEW["views"] = [("front", 4, 0, None, None), ("3q", 20, 35, None, None),
                       ("heads", 30, 30, (0, 0, 0.88), 0.22)]
    return ipk.finish(v["name"])


def quiver(v):
    H, r0, r1 = v.get("H", 0.74), v.get("r0", 0.058), v.get("r1", 0.072)
    body_m, band_m = v["body"], v["band"]
    prof = [(0.0, 0.0), (r0 * 0.92, 0.0), (r0, 0.02)]
    for k in range(1, 9):
        t = k / 8
        prof.append((r0 + (r1 - r0) * t, 0.02 + (H - 0.05) * t))
    prof += [(r1 + 0.002, H - 0.02), (r1, H), (r1 - 0.006, H), (r1 - 0.006, H - 0.12), (0.0, H - 0.12)]
    W.lathe("body", prof, body_m, 28)
    # bottom cap and top rim
    W.lathe("cap", [(0.0, -0.004), (r0 * 0.85, -0.004), (r0 + 0.006, 0.012), (r0 + 0.006, 0.05), (r0 - 0.002, 0.06),
                    (0.0, 0.06)], band_m, 28)
    rim = v.get("rim", "plain")
    if rim == "lotus":
        W.lathe_mod("rim", [(r1 - 0.004, H - 0.05), (r1 + 0.007, H - 0.04), (r1 + 0.010, H - 0.012),
                            (r1 + 0.004, H + 0.006), (r1 - 0.004, H + 0.002)], band_m, 48,
                    lambda a, z: 1 + 0.08 * max(0.0, math.cos(12 * a)) ** 2 * (1 if z > H - 0.03 else 0.3))
    else:
        ipk.smooth(ipk.torus("rim", r1 - 0.001, 0.0085, (0, 0, H - 0.004), band_m, 32, 8))
        ipk.smooth(ipk.torus("rim2", r1 + 0.001, 0.006, (0, 0, H - 0.03), band_m, 32, 8))
    for z in v.get("bands", (0.2, 0.45)):
        rr = r0 + (r1 - r0) * (z - 0.02) / (H - 0.05)
        W.band(f"b{z}", z, rr + 0.004, v.get("band_h", 0.024), band_m, 28, bead=0.002)
    # strap on the back (+Y side), standing proud of the body
    sp = []
    for k in range(9):
        t = k / 8
        z = 0.12 + (H - 0.22) * t
        rr = r0 + (r1 - r0) * (z - 0.02) / (H - 0.05) + 0.006 + 0.012 * math.sin(math.pi * t)
        sp.append((0.0, rr, z))
    W.sweep("strap", sp, 0.016, 0.0035, v.get("strap", "leather"), 6, Vector((1, 0, 0)))
    for z in (0.12, H - 0.10):
        rr = r0 + (r1 - r0) * (z - 0.02) / (H - 0.05)
        ipk.box(f"lug{z}", (0.04, 0.014, 0.03), (0, rr + 0.002, z - 0.015), band_m)
    # front ornament
    if v.get("sun"):
        import gen_bows
        z = 0.33
        rr = r0 + (r1 - r0) * (z - 0.02) / (H - 0.05)
        parts = gen_bows._sun_disc("sun", 0.024, 0.005, "gold", 14, 0.42, (0, -0.004, z))
        for o in parts:
            wrap_cyl(o, rr + 0.001)
    if v.get("gems"):
        for k in range(6):
            a = -math.pi / 2 + (k - 2.5) * 0.42
            for z in v.get("bands", (0.2, 0.45)):
                rr = r0 + (r1 - r0) * (z - 0.02) / (H - 0.05) + 0.004 + 0.0045
                W.gem(f"g{k}{z}", (rr * math.cos(a), rr * math.sin(a), z), 0.0055, v["gems"], 8)
    # arrows inside: only the part above the bottom of the rim is modelled
    rng = random.Random(v.get("seed", 7))
    n = v.get("n", 12)
    av = v["arrow"]
    pos = []
    while len(pos) < n:
        x, y = rng.uniform(-1, 1) * (r1 - 0.016), rng.uniform(-1, 1) * (r1 - 0.016)
        if x * x + y * y < (r1 - 0.016) ** 2 and all((x - a) ** 2 + (y - b) ** 2 > 0.011 ** 2 for a, b in pos):
            pos.append((x, y))
    L = av.get("L", 0.86)
    for k, (x, y) in enumerate(pos):
        before = set(o.name for o in ipk.bpy.context.scene.objects)
        arrow_parts(av, tag=f"_{k}_", L=L, show_from=0.30)
        new = [o for o in ipk.bpy.context.scene.objects if o.name not in before]
        # nock up: flip, so the arrow's z=0 (nock) sits above the rim
        top = H + rng.uniform(0.12, 0.2)
        M = W.tr(x, y, top) @ W.rotm("Z", rng.uniform(0, 6.28)) @ W.rotm("X", math.pi) @ \
            W.rotm("Y", (x / r1) * 0.12)
        for o in new:
            W.xform(o, M)
    W.VIEW["views"] = [("front", 6, 0, None, None), ("3q", 25, 40, None, None),
                       ("top", 40, 20, (0, 0, H + 0.08), 0.34)]
    return ipk.finish(v["name"])


A_PLAIN = dict(shaft="reed", feather="feather_gry", metal="iron", head="barbed")
B = {
    "IPK_Wpn_Arrow_Ardhachandra": (arrow, dict(name="IPK_Wpn_Arrow_Ardhachandra", head="crescent", metal="steel",
                                                feather="feather_wht"),
                                   "Ardhachandra (half-moon) arrow, 0.95 m: steel crescent blade with forward "
                                   "horns, reed shaft, white fletching. Nock at origin, head up (+Z)."),
    "IPK_Wpn_Arrow_Needle": (arrow, dict(name="IPK_Wpn_Arrow_Needle", head="needle", metal="steel_dark",
                                         feather="feather_gry"),
                             "Suchimukha (needle) arrow: square bodkin point for armour, grey fletching."),
    "IPK_Wpn_Arrow_Barbed": (arrow, dict(name="IPK_Wpn_Arrow_Barbed", head="barbed", metal="iron",
                                         feather="feather_blk", fshape="shield"),
                             "Barbed (karni) arrow: leaf head with back-swept barbs, dark shield-cut fletching."),
    "IPK_Wpn_Arrow_Gold": (arrow, dict(name="IPK_Wpn_Arrow_Gold", head="leaf", metal="gold", shaft="lacquer_blk",
                                       feather="feather_wht", wrap="gold", nock="gold", fh=0.02, flen=0.2,
                                       bands=[(0.30, "gold"), (0.52, "gold"), (0.70, "gold")]),
                           "Royal / divine arrow: black-lacquer shaft with gold bands, gold leaf head and nock, "
                           "long white heron (kankapatra) fletching. Use for astra close-ups."),
    "IPK_Wpn_Arrow_Sheaf": (sheaf, dict(name="IPK_Wpn_Arrow_Sheaf", n=13, kinds=["barbed", "needle", "crescent",
                                                                                 "leaf"],
                                        arrow=dict(shaft="reed", feather="feather_gry", metal="iron")),
                            "Bundle of 13 mixed arrows tied with cord, nocks down, standing on Z=0. Armoury "
                            "and chariot-deck dressing."),
    "IPK_Wpn_Quiver_LeatherGold": (quiver, dict(name="IPK_Wpn_Quiver_LeatherGold", body="leather", band="gold",
                                                rim="lotus", bands=(0.16, 0.36, 0.56), gems="malachite", n=16,
                                                arrow=dict(feather="feather_wht", shaft="reed")),
                                   "Arjuna's inexhaustible quiver (akshaya tuni): tooled leather, gold lotus rim "
                                   "and bands with green stones, 16 white-fletched arrows. 0.95 m with arrows."),
    "IPK_Wpn_Quiver_Leather": (quiver, dict(name="IPK_Wpn_Quiver_Leather", body="hide", band="rope", strap="rope",
                                            bands=(0.22, 0.48), band_h=0.016, n=10, r1=0.064, H=0.70,
                                            arrow=dict(feather="feather_gry", shaft="reed", nock="teak")),
                               "Plain soldier's rawhide quiver with cord bindings and 10 grey-fletched arrows."),
    "IPK_Wpn_Quiver_EnamelGold": (quiver, dict(name="IPK_Wpn_Quiver_EnamelGold", body="lacquer_blk", band="gold",
                                               rim="lotus", sun=True, bands=(0.12, 0.52), gems="ruby", n=14,
                                               strap="silk_saffron",
                                               arrow=dict(feather="feather_red", shaft="reed", wrap="gold",
                                                          nock="gold")),
                                  "Karna's quiver: black enamel with gold lotus rim and bands, a rayed gold sun "
                                  "plaque, rubies, saffron strap and 14 red-fletched arrows."),
}

if __name__ == "__main__":
    ipk.run_cli(B, HERE)
