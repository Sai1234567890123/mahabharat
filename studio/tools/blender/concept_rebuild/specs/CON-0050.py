"""CON-0050 Aged Indian Bronze + Verdigris Shader: neutral look-dev sphere and horned filigree helmet test pairing
hammered bronze scratches with teal-green oxidation in carved grooves. 3D Lookdev."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Aged Indian Bronze + Verdigris Shader"
CHECKLIST = [
    dict(item="Horned carved bronze filigree helmet under look-dev lighting", src="description / assets", tags=["helmet"], min=0.05),
    dict(item="Look-dev shader-ball displaying hammered bronze + verdigris shader", src="description / assets", tags=["shaderball"], min=0.06),
    dict(item="Matte terracotta skin calibration swatch sphere", src="lighting", tags=["terracotta"], min=0.02),
    dict(item="Neutral dark look-dev turntable plinth", src="set", tags=["plinth"], min=0.04, where="bottom"),
    dict(item="50 mm look-dev studio inspection camera", src="camera", cam=dict(lens_min=40, lens_max=60)),
    dict(item="Soft directional overhead studio key revealing verdigris recesses & patina", src="lighting", visual=True),
]
TARGET_CELL = None
VISUAL = {
    5: "pass: a soft warm overhead softbox and cool rim on a dark grey cove show the hammered dimples, and teal verdigris settles in the helmet's filigree grooves and the shader ball's bands; patina on the open dome is light, and the horn cores render pale bone",
}


def build(k):
    import _agent1 as a1
    import _w19_A as w
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.032, 0.036), horizon=(0.05, 0.05, 0.055), ground=(0.02, 0.02, 0.022), strength=0.5)

    # dark neutral look-dev cove and a matte charcoal inspection table
    grey = k.mat_noise("lookdev_grey", (0.045, 0.045, 0.05), (0.07, 0.07, 0.075), scale=2.5, rough=0.85, bump=0.03)
    w.cyclorama(k, grey, y_back=2.6, r=1.6, h=6.0, front=-6.0, z=0.0)
    plinth_m = k.mat("lookdev_plinth", (0.035, 0.035, 0.038), rough=0.9, spec=0.15)
    k.tag(k.box("lookdev_table", (3.4, 1.6, 0.8), (0.0, 0.1, 0.4), plinth_m), "plinth")

    bronze_m = a1.bronze_verdigris("master_aged_bronze", bronze=(0.52, 0.32, 0.13), verd=(0.12, 0.40, 0.33), hammer=30.0,
                                   amount=0.7, ao_dist=0.09, patch_scale=4.0)
    terra_m = k.mat_noise("master_terracotta", (0.40, 0.15, 0.09), (0.52, 0.21, 0.13), scale=40.0, rough=0.82, bump=0.15)
    horn_m = k.mat_noise("helm_horn", (0.10, 0.08, 0.06), (0.30, 0.24, 0.17), scale=24.0, rough=0.5, bump=0.4)
    stand_m = k.mat("stand_iron", (0.025, 0.025, 0.028), rough=0.45, metal=0.7)

    # left: classic look-dev shader ball (sphere cut by grooved filigree bands) on a pedestal
    sb = [k.sphere("sb_outer", 0.27, (-0.7, 0.0, 1.11), bronze_m, seg=48)]
    for i, (rx, ry) in enumerate(((90, 0), (90, 60), (90, -60), (0, 0))):
        sb.append(k.torus(f"sb_band{i}", 0.272, 0.016, (-0.7, 0.0, 1.11), bronze_m, rot=(rx, ry, 0), seg=64, minor=8))
    for i in range(10):     # filigree studs in the grooves
        a = math.radians(i * 36)
        sb.append(k.sphere(f"sb_stud{i}", 0.018, (-0.7 + 0.275 * math.cos(a), -0.0, 1.11 + 0.275 * math.sin(a)), bronze_m, seg=8))
    sb.append(k.cyl("sb_neck", 0.06, 0.06, (-0.7, 0.0, 0.8), stand_m, seg=24))
    sb.append(k.cyl("sb_foot", 0.17, 0.04, (-0.7, 0.0, 0.8), stand_m, seg=32))
    k.tag(k.join(sb, "bronze_shaderball"), "shaderball")

    # centre: horned rakshasa helmet with carved filigree bands (verdigris settles in the grooves) on a bust post
    hx = 0.1
    hp = [k.cyl("helm_post", 0.05, 0.32, (hx, 0.0, 0.8), stand_m, seg=16),
          k.sphere("helm_dome", 0.22, (hx, 0.0, 1.30), bronze_m, seg=40, scale=(0.95, 1.05, 1.1)),
          k.cyl("helm_rim", 0.215, 0.07, (hx, 0.0, 1.10), bronze_m, seg=40, r2=0.205),
          k.cyl("helm_nasal", 0.026, 0.2, (hx, -0.215, 1.02), bronze_m, seg=10, r2=0.012)]
    for j, z in enumerate((1.17, 1.24, 1.33, 1.42)):
        rr = 0.21 * math.sqrt(max(0.0, 1 - ((z - 1.30) / 0.242) ** 2)) * 1.0 + 0.008
        hp.append(k.torus(f"helm_fil{j}", rr, 0.009, (hx, 0.0, z), bronze_m, seg=48, minor=6, scale=(0.95, 1.05, 1.0)))
    hp.append(k.torus("helm_crest", 0.235, 0.02, (hx, 0.0, 1.30), bronze_m, rot=(0, 90, 0), seg=48, minor=8,
                      scale=(1.0, 1.05, 1.1)))
    for i in range(7):      # boss studs across the brow band
        a = math.radians(-90 + (i - 3) * 22)
        hp.append(k.sphere(f"helm_boss{i}", 0.02, (hx + 0.222 * math.cos(a), 0.235 * math.sin(a), 1.14), bronze_m, seg=10))
    for sx in (-1, 1):
        hp.append(a1.curled_horn(k, (hx + sx * 0.17, 0.0, 1.38), (sx * 1.0, -0.1, 0.45), horn_m, r0=0.055, L=0.55,
                                 curl=2.3, name=f"h_horn{sx}"))
    k.tag(k.join(hp, "filigree_helmet"), "helmet")

    # right: matte terracotta skin swatch + chrome / grey calibration balls
    k.tag(k.sphere("terracotta_swatch", 0.17, (0.78, -0.05, 0.97), terra_m, seg=32), "terracotta")
    k.sphere("chrome_ball", 0.07, (1.06, -0.32, 0.87), k.mat("chrome", (0.9, 0.9, 0.9), rough=0.02, metal=1.0), seg=32)
    k.sphere("grey_ball", 0.07, (1.2, -0.16, 0.87), k.mat("grey18", (0.18, 0.18, 0.18), rough=0.6), seg=32)

    # soft directional overhead key (large softbox above, slightly warm), cool rim, low fill
    k.light("AREA", (-0.3, -0.6, 3.4), color=(1.0, 0.93, 0.84), energy=420, size=1.6, target=(0.0, 0.0, 1.1))
    k.light("AREA", (1.9, 1.6, 1.9), color=(0.55, 0.7, 1.0), energy=200, size=1.0, target=(0.0, 0.0, 1.15))
    k.light("AREA", (-2.2, -1.8, 1.3), color=(0.9, 0.85, 0.8), energy=70, size=2.5, target=(0.0, 0.0, 1.1))
    k.light("AREA", (0.3, -2.6, 0.35), color=(0.8, 0.8, 0.82), energy=35, size=2.0, target=(0.1, -0.7, 0.5))
    k.light("SPOT", (0.0, -0.5, 4.0), color=(0.8, 0.82, 0.88), energy=140, size=0.3, target=(0.0, 2.6, 1.3), spot=55, blend=1.0)

    k.camera((0.15, -3.4, 1.45), (0.15, 0.0, 1.25), lens=50)
    k.post(bloom=0.25, vignette=0.3, contrast=8)
