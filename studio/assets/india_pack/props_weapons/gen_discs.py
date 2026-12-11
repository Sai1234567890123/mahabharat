"""Discs: Sudarshana chakra, battle chakra, chakram ring; dhal shields (hide, bronze, royal, cane).

Chakras stand in the XZ plane facing -Y with the PIVOT AT THE CENTRE (spin axis = Y).
Shields face -Y (dome toward the viewer) with the PIVOT AT THE HAND-GRIP behind the boss.
Run: python3 gen_discs.py [out_dir] [--only A,B] [--no-render]
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wlib as W  # noqa: E402
from wlib import ipk, bmesh, Vector  # noqa: E402


def ring_plate(name, inner, outer, t_in, t_out, material):
    """Flat ring in the XY plane between an inner and an outer outline (same point count, CCW),
    half-thickness t_in at the inner edge tapering to t_out at the outer (sharp blade) edge."""
    bm = bmesh.new()
    n = len(inner)
    mid = [((a[0] * 0.45 + b[0] * 0.55), (a[1] * 0.45 + b[1] * 0.55)) for a, b in zip(inner, outer)]
    tm = (t_in + t_out) / 2 + (t_in - t_out) * 0.15
    IF = [bm.verts.new((x, y, t_in)) for x, y in inner]
    IB = [bm.verts.new((x, y, -t_in)) for x, y in inner]
    MF = [bm.verts.new((x, y, tm)) for x, y in mid]
    MB = [bm.verts.new((x, y, -tm)) for x, y in mid]
    OF = [bm.verts.new((x, y, t_out)) for x, y in outer]
    OB = [bm.verts.new((x, y, -t_out)) for x, y in outer]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((IF[i], IF[j], MF[j], MF[i]))
        bm.faces.new((MF[i], MF[j], OF[j], OF[i]))
        bm.faces.new((IB[j], IB[i], MB[i], MB[j]))
        bm.faces.new((MB[j], MB[i], OB[i], OB[j]))
        bm.faces.new((OF[i], OF[j], OB[j], OB[i]))
        bm.faces.new((IF[j], IF[i], IB[i], IB[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = ipk.obj_from_bm(name, bm, material)
    ipk.smooth(ob, 35)
    return ob


def circle(r, n, a0=0.0):
    return [(r * math.cos(a0 + 2 * math.pi * i / n), r * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]


def saw(r_base, r_tip, teeth, per=3):
    pts = []
    step = 2 * math.pi / teeth
    for k in range(teeth):
        a = k * step
        for (f, rr) in ((0.0, r_base), (0.45, (r_base + r_tip) / 2 + (r_tip - r_base) * 0.05), (0.85, r_tip))[:per]:
            pts.append((rr * math.cos(a + f * step), rr * math.sin(a + f * step)))
    return pts


def chakra(v):
    R0, R1, Rt = v["r_in"], v["r_base"], v["r_tip"]
    teeth = v.get("teeth", 36)
    m = v["metal"]
    if teeth:
        outer = saw(R1, Rt, teeth)
        inner = circle(R0, len(outer))
    else:
        inner, outer = circle(R0, 72), circle(R1, 72)
    ring_plate("blade", inner, outer, v.get("t", 0.005), 0.0007, v.get("blade", m))
    # body rings
    for (r, rr, mm) in v.get("rings", []):
        ipk.smooth(ipk.torus(f"ring{r}", r, rr, (0, 0, 0), mm, 72, 8))
    # spokes
    ns = v.get("spokes", 0)
    for k in range(ns):
        a = 2 * math.pi * (k + 0.5) / ns
        d = Vector((math.cos(a), math.sin(a), 0))
        r0, r1 = v["hub_r"] * 0.8, v["spoke_to"]
        pts = [d * (r0 + (r1 - r0) * t) for t in (0, 0.2, 0.35, 0.5, 0.65, 0.8, 1.0)]
        sr = v.get("spoke_r", 0.007)
        W.sweep(f"sp{k}", pts, [sr, sr * 1.4, sr, sr * 1.5, sr, sr * 1.3, sr], None, v.get("spoke_m", m), 8)
    # hub: lotus boss on both faces
    if v.get("hub_r"):
        hr = v["hub_r"]
        petals = v.get("petals", 0)
        for sgn in (1, -1):
            prof = [(0.0, 0.0), (hr, 0.0), (hr * 0.95, 0.006), (hr * 0.75, 0.012), (hr * 0.45, 0.018), (hr * 0.25, 0.022),
                    (0.0, 0.024)]
            hub = W.lathe_mod(f"hub{sgn}", prof, v.get("hub_m", m), 48,
                              (lambda a, z: 1 + 0.12 * abs(math.cos(petals / 2 * a)) ** 2) if petals else None)
            if sgn < 0:
                W.xform(hub, W.rotm("X", math.pi))
        if v.get("gem"):
            for sgn in (1, -1):
                W.gem(f"g{sgn}", (0, 0, sgn * 0.022), hr * 0.28, v["gem"], 12, (1, 1, 0.6))
        if v.get("hub_gems"):
            for k in range(8):
                a = 2 * math.pi * k / 8
                for sgn in (1, -1):
                    W.gem(f"hg{k}{sgn}", (hr * 0.72 * math.cos(a), hr * 0.72 * math.sin(a), sgn * 0.012), 0.005,
                          v["hub_gems"], 8)
    # flame lobes between the rings (Sudarshana)
    if v.get("flames"):
        nf, rf0, rf1, fm = v["flames"]
        for k in range(nf):
            a = 2 * math.pi * k / nf
            c, s = math.cos(a), math.sin(a)
            outline = []
            for (u, w) in ((0.0, -0.012), (0.35, -0.014), (0.7, -0.008), (1.0, 0.0), (0.7, 0.008), (0.35, 0.014),
                           (0.0, 0.012)):
                r = rf0 + (rf1 - rf0) * u
                outline.append((r * c - w * s, r * s + w * c))
            outline.reverse()
            fl = ipk.extrude_profile(f"fl{k}", [(x, y) for x, y in outline], 0.006, fm)
            W.xform(fl, W.rotm("X", math.pi / 2))
    for o in list(ipk.bpy.context.scene.objects):
        if o.type == "MESH":
            W.xform(o, W.rotm("X", math.pi / 2))
    W.VIEW["views"] = [("front", 2, 0, None, None), ("3q", 25, 40, None, None),
                       ("rim", 15, 20, (Rt * 0.55, 0, Rt * 0.55), Rt * 0.8)]
    return ipk.finish(v["name"])


def dome_z(prof, r):
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        if r0 <= r <= r1:
            t = (r - r0) / (r1 - r0)
            return z0 + (z1 - z0) * t, math.atan2(z0 - z1, r1 - r0)
    return prof[-1][1], 0.0


def dhal(v):
    R, h = v["R"], v["h"]
    th = v.get("th", 0.007)
    top = [(0.0, h), (R * 0.2, h * 0.97), (R * 0.4, h * 0.88), (R * 0.6, h * 0.70), (R * 0.8, h * 0.42),
           (R * 0.93, h * 0.18), (R, 0.012)]
    under = [(r * 0.985, z - th) for (r, z) in reversed(top)]
    prof = top + [(R + 0.004, 0.004), (R + 0.002, -0.004)] + under
    if v.get("weave"):            # coiled cane: concentric ridges laid along the dome
        dense = []
        for (r0, z0), (r1, z1) in zip(top, top[1:]):
            for k in range(6):
                t = k / 6
                dense.append((r0 + (r1 - r0) * t, z0 + (z1 - z0) * t))
        dense.append(top[-1])
        dense = [(r, z + (0.0035 if (k % 2 and 0 < k < len(dense) - 1) else 0.0)) for k, (r, z) in enumerate(dense)]
        prof = dense + [(R + 0.004, 0.004), (R + 0.002, -0.004)] + under
        W.lathe("face", prof, v["face"], 72)
    else:
        W.lathe("face", prof, v["face"], 72)
    # concentric rings
    for (rr, mm) in v.get("rings", []):
        z, ang = dome_z(top, rr * R)
        ipk.smooth(ipk.torus(f"ring{rr}", rr * R, 0.004, (0, 0, z + 0.001), mm, 72, 6))
    ipk.smooth(ipk.torus("rim", R + 0.002, v.get("rim_r", 0.007), (0, 0, 0.006), v["rim"], 96, 8))
    # bosses
    nb, rb, bs = v.get("bosses", (4, 0.33, 0.035))
    for k in range(nb):
        a = 2 * math.pi * (k + 0.5) / nb
        z, ang = dome_z(top, rb * R)
        b = W.lathe(f"boss{k}", [(0.0, -0.004), (bs, -0.004), (bs * 0.95, bs * 0.2), (bs * 0.7, bs * 0.45),
                                 (bs * 0.3, bs * 0.6), (bs * 0.12, bs * 0.75), (0.0, bs * 0.78)], v["boss"], 20)
        W.xform(b, W.tr(rb * R * math.cos(a), rb * R * math.sin(a), z) @ W.rotm("Z", a) @ W.rotm("Y", ang))
        if v.get("boss_ring"):
            t = ipk.torus(f"bring{k}", bs * 1.08, 0.003, (0, 0, 0.0), v["boss_ring"], 24, 6)
            W.xform(t, W.tr(rb * R * math.cos(a), rb * R * math.sin(a), z) @ W.rotm("Z", a) @ W.rotm("Y", ang))
    # centre ornament
    c = v.get("centre")
    if c:
        kind, cr, cm = c
        petals = 16 if kind == "lotus" else 24
        amp = 0.18 if kind == "lotus" else 0.35
        W.lathe_mod("centre", [(0.0, h - 0.003), (cr, h - 0.006), (cr * 0.9, h + 0.006), (cr * 0.6, h + 0.014),
                               (cr * 0.3, h + 0.02), (0.0, h + 0.022)], cm, 96,
                    lambda a, z: 1 + amp * max(0.0, math.cos(petals * a / 2)) ** 4)
        if v.get("centre_gem"):
            W.gem("cg", (0, 0, h + 0.022), cr * 0.25, v["centre_gem"], 12, (1, 1, 0.6))
    if v.get("gems"):
        nb2 = nb * 2
        for k in range(nb2):
            a = 2 * math.pi * k / nb2
            z, ang = dome_z(top, 0.82 * R)
            W.gem(f"rg{k}", (0.82 * R * math.cos(a), 0.82 * R * math.sin(a), z + 0.003), 0.007, v["gems"], 8)
    # back: cushion pad and two hand loops
    zb = -th
    pad = ipk.box("pad", (0.14, 0.11, 0.016), (0, 0, h - th - 0.024), v.get("pad", "silk_red"), bevel=0.004)
    for sx in (-1, 1):
        x = sx * 0.045
        pts = [(x, -0.07, h * 0.55 - th), (x, -0.06, h * 0.55 - th - 0.03), (x, 0.0, h * 0.55 - th - 0.045),
               (x, 0.06, h * 0.55 - th - 0.03), (x, 0.07, h * 0.55 - th)]
        W.csweep(f"loop{sx}", pts, [(0.007, 0.007)] * 5, v.get("strap", "leather"), 8, 4)
        for y in (-0.07, 0.07):
            W.gem(f"rivet{sx}{y}", (x, y, h * 0.55 - th - 0.001), 0.009, v["boss"], 8, (1, 1, 0.5))
    # orient: dome faces -Y, pivot at the hand loops
    grip = Vector((0, 0, h * 0.55 - th - 0.045))
    for o in list(ipk.bpy.context.scene.objects):
        if o.type == "MESH":
            W.xform(o, W.rotm("X", math.pi / 2) @ W.tr(0, 0, -grip.z))
    W.VIEW["views"] = [("front", 3, 0, None, None), ("3q", 25, 40, None, None),
                       ("back", 15, 160, None, None)]
    return ipk.finish(v["name"])


D = {
    "IPK_Wpn_Chakra_Sudarshana": (chakra, dict(
        name="IPK_Wpn_Chakra_Sudarshana", r_in=0.168, r_base=0.188, r_tip=0.205, teeth=54, metal="gold",
        blade="gold", t=0.006, rings=[(0.168, 0.0075, "gold"), (0.115, 0.006, "gold_dark"), (0.06, 0.005, "gold")],
        spokes=12, spoke_to=0.165, spoke_r=0.0065, hub_r=0.05, hub_m="gold", petals=16, gem="ruby",
        hub_gems="emerald", flames=(24, 0.12, 0.158, "gold_dark")),
        "Sudarshana chakra, 0.41 m: gold discus with a 54-tooth serrated blade rim, twelve turned spokes, "
        "a ring of flame lobes, lotus hub with a ruby and emerald studs. Pivot at the centre, spin axis Y."),
    "IPK_Wpn_Chakra_Battle": (chakra, dict(
        name="IPK_Wpn_Chakra_Battle", r_in=0.12, r_base=0.135, r_tip=0.152, teeth=24, metal="iron",
        blade="steel_dark", t=0.005, rings=[(0.12, 0.006, "iron")], spokes=8, spoke_to=0.118, spoke_r=0.006,
        hub_r=0.035, hub_m="brass"),
        "Battle chakra, 0.3 m: iron spoked discus with 24 saw teeth and a brass hub. Army throwing weapon."),
    "IPK_Wpn_Chakram_Ring": (chakra, dict(
        name="IPK_Wpn_Chakram_Ring", r_in=0.105, r_base=0.14, r_tip=0.14, teeth=0, metal="steel_dark",
        t=0.004, rings=[(0.108, 0.0045, "brass")], spokes=0, hub_r=0),
        "Chakram: flat steel throwing ring, 0.28 m, sharpened outer edge, brass inner bead."),
    "IPK_Wpn_Dhal_Hide": (dhal, dict(
        name="IPK_Wpn_Dhal_Hide", R=0.25, h=0.075, face="hide_dark", rim="brass", boss="brass",
        bosses=(4, 0.32, 0.032), pad="silk_red"),
        "Dhal of dark buffalo hide, 0.52 m, four brass bosses and a brass rim; hand loops and pad on the back. "
        "Pivot at the grip, face toward -Y."),
    "IPK_Wpn_Dhal_Bronze": (dhal, dict(
        name="IPK_Wpn_Dhal_Bronze", R=0.27, h=0.08, face="bronze", rim="gold", boss="gold", boss_ring="gold_dark",
        bosses=(4, 0.36, 0.034), rings=[(0.55, "gold_dark"), (0.88, "gold_dark")], centre=("sun", 0.06, "gold"),
        pad="silk_saffron"),
        "Bronze dhal, 0.56 m: four gold bosses, a rayed gold sun boss, raised concentric rings, gold rim."),
    "IPK_Wpn_Dhal_Royal": (dhal, dict(
        name="IPK_Wpn_Dhal_Royal", R=0.29, h=0.085, face="lacquer_blk", rim="gold", rim_r=0.009, boss="gold",
        boss_ring="gold", bosses=(4, 0.38, 0.036), rings=[(0.62, "gold"), (0.93, "gold")],
        centre=("lotus", 0.075, "gold"), centre_gem="ruby", gems="ruby", pad="silk_red"),
        "Royal dhal, 0.6 m: black enamel with carved gold rings, rim, lotus centre, four gold bosses and "
        "rubies. Kaurava princes, court armoury."),
    "IPK_Wpn_Dhal_Cane": (dhal, dict(
        name="IPK_Wpn_Dhal_Cane", R=0.24, h=0.06, face="bamboo", rim="rope", boss="iron", weave=True,
        bosses=(4, 0.3, 0.024), rings=[(0.3, "rope"), (0.6, "rope")], pad="cotton", strap="rope"),
        "Woven cane dhal, 0.5 m, rope bindings and small iron bosses. Foot soldiers and forest folk."),
}

if __name__ == "__main__":
    ipk.run_cli(D, HERE)
