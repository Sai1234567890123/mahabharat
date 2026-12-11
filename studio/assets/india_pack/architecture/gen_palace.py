"""Hastinapur / Kuru palace facade bays: 3 m modules that tile along X into street and courtyard fronts.

Each bay: 3.0 m wide (X), wall 0.6 m thick (y -0.3..0.3, street face toward -Y), two storeys
(ground 0.6-4.5 m, upper 4.5-8.0 m), moulded plinth band, pilasters on the bay edges (half pilasters, so two
bays side by side make a full one), string course, upper window with a jali screen and a small eave,
main eave (chhajja) on brackets, parapet with lotus-bud merlons. Top of the parapet ~9.4 m.

  PalaceBay_Window_*   ground floor closed, with a jali window and a lamp niche
  PalaceBay_Arcade_*   ground floor open: 1.9 x 3.1 m bracketed opening (trabeate, cusped valance)

    python3 gen_palace.py [out_dir] [--only NAME,...] [--no-render]
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import archlib as A  # noqa: E402
import ipk  # noqa: E402
import gen_fort as F  # noqa: E402

BW, T, Z1, Z2 = 3.0, 0.6, 4.5, 8.0


def wall_with_hole(name, x0, x1, z0, z1, hx0, hx1, hz0, hz1, m, y=0.0, t=T):
    """Wall slab x0..x1, z0..z1 (thickness t, centred on y) with a rectangular hole."""
    out = []
    if hx0 > x0:
        out.append(ipk.box(name + "l", (hx0 - x0, t, z1 - z0), ((x0 + hx0) / 2, y, z0), m))
    if x1 > hx1:
        out.append(ipk.box(name + "r", (x1 - hx1, t, z1 - z0), ((hx1 + x1) / 2, y, z0), m))
    if hz0 > z0:
        out.append(ipk.box(name + "b", (hx1 - hx0, t, hz0 - z0), ((hx0 + hx1) / 2, y, z0), m))
    if z1 > hz1:
        out.append(ipk.box(name + "t", (hx1 - hx0, t, z1 - hz1), ((hx0 + hx1) / 2, y, hz1), m))
    return out


def frame(name, hx0, hx1, hz0, hz1, y, m, w=0.08, d=0.06):
    ipk.box(name + "l", (w, d, hz1 - hz0 + w), (hx0 - w / 2, y, hz0 - w / 2), m)
    ipk.box(name + "r", (w, d, hz1 - hz0 + w), (hx1 + w / 2, y, hz0 - w / 2), m)
    ipk.box(name + "t", (hx1 - hx0 + 2 * w, d, w), ((hx0 + hx1) / 2, y, hz1), m)
    ipk.box(name + "b", (hx1 - hx0 + 2 * w, d, w), ((hx0 + hx1) / 2, y, hz0 - w), m)


def bay(v):
    bay_parts(v)
    return ipk.finish(v["name"])


def bay_parts(v):
    S = A.SCHEMES[v.get("scheme", "marble")]
    st, tr, ac = S["stone"], S["trim"], S["accent"]
    arcade = v.get("arcade", False)
    yf = -T / 2
    # plinth band (moulded, both faces flush at the bay ends so bays tile)
    A.moulding_run("plF", BW, [(0.0, 0.0), (0.18, 0.0), (0.18, 0.12), (0.14, 0.16), (0.14, 0.3), (0.2, 0.36),
                                (0.2, 0.48), (0.12, 0.54), (0.0, 0.6)], st, loc=(0, yf, 0))
    # ground storey
    if arcade:
        hx0, hx1, hz0, hz1 = -0.95, 0.95, 0.6, 3.7
        wall_with_hole("g", -BW / 2, BW / 2, 0.0, Z1, hx0, hx1, hz0, hz1, st)
        ipk.box("thr", (hx1 - hx0, T + 0.04, 0.12), (0, 0, 0.48), tr if tr == "gold" else st)
        # bracket capitals at the opening jambs carrying the lintel, and a cusped valance
        for sx in (-1, 1):
            ipk.box(f"jb{sx}", (0.16, T + 0.08, hz1 - hz0 - 0.4), (sx * (hx1 - 0.08), 0, hz0), st)
            prof = [(0, 0), (0.0, 0.4), (0.35, 0.4), (0.35, 0.28), (0.22, 0.26), (0.2, 0.16), (0.1, 0.14), (0.08, 0.04)]
            pts = [(sx * (hx1 - 0.16) - sx * p, z) for p, z in prof]
            if sx > 0:
                pts = list(reversed(pts))
            ipk.extrude_profile(f"brk{sx}", [(x, hz1 - 0.4 + z) for x, z in pts], T + 0.08, st)
        A.garland("cusp", hx0 + 0.4, hx1 - 0.4, hz1 - 0.02, 0.32, yf - 0.03, 0.04, tr, n=16)
        frame("of", hx0, hx1, hz0, hz1, yf - 0.03, tr if tr == "gold" else ac, w=0.06, d=0.05)
    else:
        hx0, hx1, hz0, hz1 = -0.5, 0.5, 1.5, 3.2
        wall_with_hole("g", -BW / 2, BW / 2, 0.0, Z1, hx0, hx1, hz0, hz1, st)
        holes = lambda t: 0.6 * (0.7 + 0.3 * abs(math.cos(2 * t)))   # noqa: E731
        A.pattern_panel("gj", hx1 - hx0, hz1 - hz0, 0.15, holes, 0.06, st, n=16, loc=(0, 0.0, hz0))
        frame("gf", hx0, hx1, hz0, hz1, yf - 0.03, tr if tr == "gold" else ac)
        # sill on brackets and a small eave over the window
        ipk.box("sill", (hx1 - hx0 + 0.5, 0.25, 0.1), (0, yf - 0.1, hz0 - 0.18), st)
        for sx in (-1, 1):
            ipk.box(f"sb{sx}", (0.12, 0.18, 0.22), (sx * 0.4, yf - 0.09, hz0 - 0.4), st, bevel=0.01)
        F.ipk.extrude_profile("we", [(0.0, 0.0), (0.45, -0.18), (0.45, -0.12), (0.0, 0.1)], hx1 - hx0 + 0.6, st,
                              loc=(0, yf, hz1 + 0.14), rot=(0, 0, -math.pi / 2))
        # lamp niche beside the window
        for sx in (-1, 1):
            ipk.box(f"ln{sx}", (0.22, 0.05, 0.32), (sx * 0.95, yf + 0.02, 1.7), ac)
            A.kalash(f"lk{sx}", sx * 0.95, yf - 0.05, 2.05, 0.18, tr)
    # half pilasters at the bay edges (ground and upper)
    for sx in (-1, 1):
        x = sx * (BW / 2 - 0.1)
        for (z0, z1) in ((0.6, Z1 - 0.3), (Z1 + 0.35, Z2 - 0.25)):
            ipk.box(f"pi{sx}{z0}", (0.2, 0.12, z1 - z0), (x, yf - 0.06, z0), st)
            ipk.box(f"pc{sx}{z0}", (0.2, 0.18, 0.1), (x, yf - 0.09, z1 - 0.1), tr if tr == "gold" else st)
            ipk.box(f"pb{sx}{z0}", (0.2, 0.18, 0.12), (x, yf - 0.09, z0), st)
    # string course between storeys
    A.moulding_run("sc", BW, [(0.0, Z1 - 0.3), (0.1, Z1 - 0.28), (0.16, Z1 - 0.18), (0.16, Z1), (0.08, Z1 + 0.05),
                               (0.1, Z1 + 0.25), (0.0, Z1 + 0.35)], st, loc=(0, yf, 0))
    for i in range(12):
        x = -BW / 2 + (i + 0.5) * BW / 12
        ipk.box(f"dt{i}", (0.12, 0.05, 0.1), (x, yf - 0.16 - 0.025, Z1 - 0.15), tr if tr == "gold" else st)
    # upper storey with a jali window and its own small eave and balcony ledge
    ux0, ux1, uz0, uz1 = -0.6, 0.6, Z1 + 0.8, Z2 - 0.7
    wall_with_hole("u", -BW / 2, BW / 2, Z1, Z2, ux0, ux1, uz0, uz1, st)
    holes2 = lambda t: 0.55 + 0.3 * abs(math.cos(4 * t)) ** 2   # noqa: E731
    A.pattern_panel("uj", ux1 - ux0, uz1 - uz0, 0.15, holes2, 0.06, st, n=16, loc=(0, 0.0, uz0))
    frame("uf", ux0, ux1, uz0, uz1, yf - 0.03, tr if tr == "gold" else ac)
    ipk.box("ul", (ux1 - ux0 + 0.6, 0.3, 0.1), (0, yf - 0.12, uz0 - 0.18), st)
    # cusped arch head over the upper window
    A.garland("uc", ux0 + 0.1, ux1 - 0.1, uz1 + 0.28, -0.18, yf - 0.04, 0.035, tr, n=14)
    # main eave (chhajja) on brackets
    for x in (-1.0, 0.0, 1.0):
        for j in range(3):
            dep = 0.2 + 0.18 * j
            ipk.box(f"cb{x}{j}", (0.18, dep, 0.12), (x, yf - dep / 2, Z2 - 0.55 + 0.12 * j), st, bevel=0.01)
    F.ipk.extrude_profile("ch", [(0.0, -0.1), (0.95, -0.42), (1.0, -0.42), (1.0, -0.34), (0.05, 0.12), (0.0, 0.12)],
                          BW, st, loc=(0, yf, Z2 - 0.1), rot=(0, 0, -math.pi / 2))
    # roof slab and parapet
    ipk.box("roof", (BW, T, 0.25), (0, 0, Z2), st)
    F.parapet("pp", -BW / 2, BW / 2, yf, Z2 + 0.25, st, tr, loopholes=False)


def _new(before):
    return [o for o in ipk.bpy.context.scene.objects if o.name not in before]


def corner_tower(v):
    """3 x 3 m projecting corner tower: the bay elevation on the -Y and +X faces (pushed 1.2 m forward of
    the bay line), closed back faces, roof slab and a chhatri on top."""
    import gen_kiosks as K
    S = A.SCHEMES[v.get("scheme", "marble")]
    st, tr = S["stone"], S["trim"]
    from mathutils import Matrix
    for k, rz in enumerate((0.0, math.pi / 2)):
        before = {o.name for o in ipk.bpy.context.scene.objects}
        bay_parts(dict(v, arcade=False))
        # bay 0: front pushed to y = -1.5; bay 1: turned to face +X and nudged 1 cm out so the two
        # meeting faces at the corner are not coplanar
        M = Matrix.Translation((0.01 * k, -0.01 * k, 0)) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Translation((0, -1.2, 0))
        ipk.bpy.context.view_layer.update()
        for o in _new(before):
            o.name = f"c{k}_" + o.name
            if o.parent is None:
                o.matrix_world = M @ o.matrix_world
    # back faces and the core
    ipk.box("core", (2.3, 2.3, Z2), (-0.15, 0.15, 0), st)
    ipk.box("roofc", (2.9, 2.9, 0.25), (-0.05, 0.05, Z2), st)
    # closed back faces, stopping short of the bay walls (y = -0.9, x = +0.9) so no faces are coplanar
    ipk.box("bkx", (0.3, 2.38, Z2 + 0.25), (-1.34, 0.29, 0), st)
    ipk.box("bky", (2.38, 0.3, Z2 + 0.25), (-0.29, 1.34, 0), st)
    before = {o.name for o in ipk.bpy.context.scene.objects}
    K.chhatri_parts({"scheme": v.get("scheme", "marble"), "n": 4, "ap": 1.5})
    sc = 0.62
    for o in _new(before):
        o.location = (o.location.x * sc - 0.1, o.location.y * sc + 0.1, o.location.z * sc + Z2 + 0.25)
        o.scale = (o.scale.x * sc, o.scale.y * sc, o.scale.z * sc)
    return ipk.finish(v["name"])


B = {}
for scheme, tag, nm in (("marble", "Marble", " Hastinapur white marble with carved-gold trim."),
                        ("sandstone", "Sand", " Kuru red-buff sandstone.")):
    B[f"IPK_Arch_PalaceBay_Window_{tag}"] = (
        bay, {"scheme": scheme, "name": f"IPK_Arch_PalaceBay_Window_{tag}"},
        "Two-storey palace facade bay 3.0 m wide, 0.6 m wall, parapet top ~9.4 m: moulded plinth band, half pilasters "
        "on the edges (bays tile along X), ground-floor jali window on a bracketed sill with a small eave and lamp "
        "niches, string course with dentils, upper jali window with a cusped head, bracketed chhajja, lotus-bud "
        "merlon parapet." + nm)
    B[f"IPK_Arch_PalaceBay_Arcade_{tag}"] = (
        bay, {"scheme": scheme, "name": f"IPK_Arch_PalaceBay_Arcade_{tag}", "arcade": True},
        "Palace facade bay with an open ground floor: 1.9 x 3.1 m opening with stepped bracket capitals and a cusped "
        "valance (walk-through), same upper storey, eave and parapet as PalaceBay_Window." + nm)

for scheme, tag, nm in (("marble", "Marble", " Hastinapur white marble with carved-gold trim."),
                        ("sandstone", "Sand", " Kuru red-buff sandstone.")):
    B[f"IPK_Arch_PalaceCorner_Tower_{tag}"] = (
        corner_tower, {"scheme": scheme, "name": f"IPK_Arch_PalaceCorner_Tower_{tag}"},
        "Projecting palace corner tower 3 x 3 m (centre on the meeting point of two bay lines; faces -Y and +X carry the "
        "PalaceBay_Window elevation 1.2 m forward of the bays), roof slab with merlon parapets and a chhatri on top "
        "(~13 m). PalaceBay rows butt into its -X and +Y faces (mirror it for the opposite corner)." + nm)

if __name__ == "__main__":
    ipk.run_cli(B, HERE)
