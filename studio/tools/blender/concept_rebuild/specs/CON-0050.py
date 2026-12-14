"""CON-0050 Aged Indian Bronze + Verdigris Shader: look-dev bench with a hammered-bronze shader ball, a horned
carved-filigree Rakshasa helmet and a matte terracotta skin swatch, verdigris settled in the grooves (AO mask),
under a soft overhead studio key on a dark grey cyclorama. 3D Lookdev."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Aged Indian Bronze + Verdigris Shader"
CHECKLIST = [
    dict(item="Horned carved bronze filigree helmet under look-dev lighting", src="description / assets", tags=["helmet"], min=0.06),
    dict(item="Look-dev shader-ball displaying hammered bronze + verdigris shader", src="description / assets", tags=["shaderball"], min=0.04),
    dict(item="Matte terracotta skin calibration swatch sphere", src="lighting", tags=["terracotta"], min=0.01),
    dict(item="Neutral dark look-dev turntable plinth", src="set", tags=["plinth"], min=0.04, where="bottom"),
    dict(item="50 mm look-dev studio inspection camera", src="camera", cam=dict(lens_min=40, lens_max=60)),
    dict(item="Soft directional overhead studio key revealing verdigris recesses & patina", src="lighting", visual=True),
    dict(item="Aged bronze / teal verdigris / terracotta on dark studio grey palette", src="palette", visual=True),
]
TARGET_CELL = None
VISUAL = {
    5: "pass: soft warm overhead key from above-front with cool rims; hammered dents catch speculars and teal verdigris sits in the grooves under the brow band, horn rings and shader-ball filigree (AO mask)",
    6: "pass: dark hammered bronze with teal patina, terracotta swatch, grey and chrome calibration balls on a dark charcoal table and graded dark grey cyc",
}


def build(k):
    import _agent1 as a1
    import _agent5 as a5
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.02, 0.022, 0.026), horizon=(0.03, 0.032, 0.036), ground=(0.02, 0.02, 0.022), strength=0.5)

    cyc_m = k.mat("lookdev_cyc", (0.045, 0.047, 0.052), rough=0.9, spec=0.2)
    a5.cyc_backdrop(k, "studio_cyc", 14, 8, 6, 1.5, cyc_m, y0=2.6, z0=0.0)
    plinth_m = k.mat("lookdev_plinth", (0.03, 0.03, 0.033), rough=0.85, spec=0.12)
    turn_m = k.mat("turntable_rim", (0.045, 0.045, 0.05), rough=0.55, spec=0.3)
    for o in (k.box("lookdev_table", (3.2, 1.6, 0.86), (0.0, 0.25, 0.43), plinth_m),
              k.cyl("turntable", 0.42, 0.05, (0.05, 0.05, 0.86), turn_m, seg=64)):
        k.tag(o, "plinth")

    bronze = a5.aged_bronze_mat("aged_bronze_verdigris", ao_dist=0.05, verd_amount=0.5, hammer=80.0)
    ball_m = a5.aged_bronze_mat("shaderball_bronze", ao_dist=0.04, verd_amount=0.35, hammer=90.0)
    stand_m = k.mat("stand_iron", (0.03, 0.03, 0.032), rough=0.45, metal=0.8)
    terra_m = k.mat_noise("terracotta_skin", (0.34, 0.12, 0.07), (0.46, 0.18, 0.11), scale=20.0, rough=0.85, bump=0.15)

    # Left: classic look-dev shader ball (inner core, cut shell with raised filigree rings) on an iron stand
    bx, bz = -0.70, 1.2
    sb = [k.sphere("sb_core", 0.20, (bx, 0.1, bz), ball_m, seg=48),
          k.cyl("sb_stand", 0.12, 0.10, (bx, 0.1, 0.86), stand_m, seg=32, r2=0.07)]
    for i, (rx, rz, R) in enumerate(((0, 0, 0.215), (90, 0, 0.212), (30, 40, 0.22), (-30, 40, 0.22))):
        sb.append(k.torus(f"sb_filigree{i}", R, 0.012, (bx, 0.1, bz), ball_m, rot=(rx, 0, rz), seg=64, minor=8))
    # outer shell cap (upper half sphere) slightly larger, with a cut gap showing the core
    cap = k.sphere("sb_cap", 0.235, (bx, 0.1, bz + 0.01), ball_m, seg=48)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(cap.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < 0.06 or v.co.y < -0.12 and v.co.z < 0.15], context="VERTS")
    bm.to_mesh(cap.data); bm.free()
    sol = cap.modifiers.new("thick", "SOLIDIFY"); sol.thickness = 0.015
    sb.append(cap)
    for o in sb[:1] + sb[2:]:
        k.tag(o, "shaderball")
    k.tag(sb[1], "plinth")

    # Centre: horned Rakshasa helmet, raised filigree bands, lotus bosses, cheek guards, finial, curled horns
    hx, hz = 0.08, 1.30
    h = [k.cyl("helm_post", 0.035, 0.22, (hx, 0.05, 0.9), stand_m, seg=16),
         k.sphere("helm_dome", 0.20, (hx, 0.05, hz), bronze, seg=48, scale=(1.0, 1.08, 1.15)),
         k.torus("helm_brow", 0.205, 0.026, (hx, 0.03, hz - 0.08), bronze, rot=(8, 0, 0), seg=64, minor=10, scale=(1.0, 1.08, 1)),
         k.torus("helm_band2", 0.19, 0.012, (hx, 0.04, hz + 0.02), bronze, rot=(8, 0, 0), seg=64, minor=8, scale=(1.0, 1.08, 1)),
         k.torus("helm_band3", 0.15, 0.011, (hx, 0.05, hz + 0.12), bronze, rot=(6, 0, 0), seg=64, minor=8, scale=(1.0, 1.08, 1)),
         k.torus("helm_crest", 0.215, 0.016, (hx, 0.05, hz + 0.01), bronze, rot=(0, 90, 0), seg=64, minor=8, scale=(1, 1.08, 1.12)),
         k.cyl("helm_finial", 0.035, 0.16, (hx, 0.05, hz + 0.2), bronze, seg=16, r2=0.004),
         k.sphere("helm_finial_bud", 0.04, (hx, 0.05, hz + 0.22), bronze, seg=16, scale=(1, 1, 0.8))]
    for i in range(9):
        a = math.radians(-60 + i * 15)
        h.append(k.sphere(f"helm_lotus{i}", 0.022, (hx + 0.215 * math.sin(a), 0.03 - 0.222 * math.cos(a), hz - 0.08), bronze, seg=12))
    for sx in (-1, 1):
        h.append(k.ribbon(f"helm_cheek{sx}", [(hx + sx * 0.19, -0.02, hz - 0.08), (hx + sx * 0.18, -0.08, hz - 0.2),
                                              (hx + sx * 0.13, -0.13, hz - 0.3)], [0.09, 0.08, 0.05], bronze, up=(0, -1, 0)))
        pts = [Vector((hx + sx * x, 0.05 + y, hz + z)) for x, y, z in
               ((0.17, 0.0, 0.0), (0.27, 0.01, 0.03), (0.35, -0.01, 0.10), (0.38, -0.04, 0.20), (0.34, -0.07, 0.27), (0.27, -0.07, 0.29))]
        h.append(a1._tube(k, pts, [0.045, 0.04, 0.034, 0.024, 0.014, 0.005], bronze, Vector((0, 1, 0)), f"helm_horn{sx}", seg=16))
        for j in range(4):
            p = pts[1] + (pts[2] - pts[1]) * (j / 3.0)
            h.append(k.torus(f"horn_ring{sx}{j}", 0.041 - j * 0.003, 0.007, tuple(p), bronze,
                             rot=(0, 90 - sx * 35, 0), seg=24, minor=6))
    h.append(k.ribbon("helm_nasal", [(hx, -0.17, hz - 0.03), (hx, -0.2, hz - 0.17), (hx, -0.19, hz - 0.27)],
                      [0.05, 0.035, 0.02], bronze, up=(0, -1, 0)))
    helm = h[1:]
    for o in helm:
        k.tag(o, "helmet")
    k.tag(h[0], "plinth")

    # Right: matte terracotta skin swatch + small grey/chrome calibration balls
    k.tag(k.sphere("terracotta_swatch", 0.12, (0.70, 0.05, 0.97), terra_m, seg=32), "terracotta")
    k.sphere("grey_ball", 0.06, (0.95, 0.15, 0.92), k.mat("grey18", (0.18, 0.18, 0.18), rough=0.8), seg=24)
    k.sphere("chrome_ball", 0.06, (0.86, -0.1, 0.92), k.mat("chrome", (0.9, 0.9, 0.9), rough=0.03, metal=1.0), seg=24)

    # Soft directional overhead key (warm), cool rim from behind, faint fill
    key = k.light("AREA", (0.3, -0.8, 3.1), color=(1.0, 0.92, 0.80), energy=420, size=1.6, target=(0.0, 0.05, 1.2))
    rim = k.light("AREA", (-1.6, 1.6, 2.0), color=(0.6, 0.75, 1.0), energy=220, size=1.0, target=(0.0, 0.05, 1.2))
    rim2 = k.light("AREA", (1.7, 1.4, 1.7), color=(0.6, 0.75, 1.0), energy=140, size=1.0, target=(0.1, 0.05, 1.2))
    fill = k.light("AREA", (-0.5, -2.8, 1.3), color=(0.85, 0.88, 0.95), energy=25, size=3.0, target=(0.0, 0.05, 1.2))
    for L in (key, rim, rim2, fill):
        L.visible_camera = False
    # soft back pool on the cyc so the backdrop reads as a graded studio grey
    k.light("SPOT", (0.0, 0.6, 3.2), color=(0.85, 0.88, 0.95), energy=260, size=0.5, target=(0.0, 2.6, 1.3), spot=60, blend=1.0)

    k.camera((0.0, -2.75, 1.42), (0.0, 0.05, 1.16), lens=50)
    k.post(bloom=0.15, vignette=0.35, contrast=10)
