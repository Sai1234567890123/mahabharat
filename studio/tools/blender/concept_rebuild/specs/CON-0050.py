"""CON-0050 Aged Indian Bronze + Verdigris Shader: neutral look-dev sphere and horned filigree helmet test pairing
hammered bronze scratches with teal-green oxidation in carved grooves. 3D Lookdev."""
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
TARGET_CELL = (8, 8)
VISUAL = {5: 'partial: soft overhead key on a neutral dark backdrop reads as look-dev, but the verdigris is blotchy pale teal over creamy gold instead of patina settled in recesses; the bronze reads too light'}


def build(k):
    import _agent1 as a1
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.06, 0.065, 0.075), horizon=(0.14, 0.14, 0.15), ground=(0.04, 0.04, 0.045), strength=0.7)

    plinth_m = k.mat("lookdev_plinth", (0.08, 0.08, 0.085), rough=0.55, spec=0.4)
    k.tag(k.box("lookdev_table", (3.6, 2.2, 0.8), (0.0, 0.0, 0.4), plinth_m), "plinth")
    k.tag(k.plane("studio_cyc", 24, 24, (0, 2, 0), plinth_m), "plinth")

    bronze_m = a1.bronze_verdigris_mat(k, "master_aged_bronze")
    terra_m = k.mat_noise("master_terracotta", (0.46, 0.18, 0.12), (0.56, 0.23, 0.15), scale=8.0, rough=0.68, bump=0.25)
    horn_m = k.mat_noise("helm_horn", (0.25, 0.20, 0.15), (0.42, 0.34, 0.25), scale=10.0, rough=0.5, bump=0.35)

    # Left: Look-dev shader-ball with carved bronze filigree bands & core
    sb_parts = [
        k.sphere("sb_outer", 0.34, (-0.58, 0.0, 1.14), bronze_m, seg=32),
        k.torus("sb_band1", 0.35, 0.035, (-0.58, 0.0, 1.14), bronze_m, rot=(25, 18, 0), seg=48, minor=10),
        k.torus("sb_band2", 0.35, 0.028, (-0.58, 0.0, 1.14), bronze_m, rot=(-35, -22, 0), seg=48, minor=10),
        k.cyl("sb_stand", 0.22, 0.08, (-0.58, 0.0, 0.80), plinth_m, seg=24),
    ]
    k.tag(k.join(sb_parts, "bronze_shaderball"), "shaderball")

    # Center: Horned Rakshasa bronze filigree helmet on bust stand
    h_parts = [
        k.cyl("helm_post", 0.08, 0.35, (0.22, 0.0, 0.80), plinth_m, seg=16),
        k.sphere("helm_dome", 0.24, (0.22, 0.0, 1.24), bronze_m, seg=24, scale=(0.95, 1.08, 1.12)),
        k.torus("helm_brow", 0.23, 0.032, (0.22, -0.02, 1.16), bronze_m, rot=(12, 0, 0), seg=32, minor=8),
        k.torus("helm_crest", 0.24, 0.024, (0.22, 0.0, 1.25), bronze_m, rot=(0, 90, 0), seg=32, minor=8),
    ]
    for sx in (-1, 1):
        h_parts.append(k.ribbon(f"h_horn{sx}", [(0.22 + sx * 0.18, 0.0, 1.26), (0.22 + sx * 0.38, 0.04, 1.40),
                                              (0.22 + sx * 0.42, -0.08, 1.60)], [0.085, 0.055, 0.012], horn_m, up=(0, 1, 0)))
    k.tag(k.join(h_parts, "filigree_helmet"), "helmet")

    # Right: Matte terracotta skin reference swatch sphere
    k.tag(k.sphere("terracotta_swatch", 0.22, (0.95, 0.15, 1.02), terra_m, seg=24), "terracotta")

    # Soft directional overhead studio key + subtle fill
    k.light("AREA", (0.2, -1.2, 3.2), color=(1.0, 0.96, 0.90), energy=450, size=1.8, target=(0.15, 0.0, 1.15))
    k.light("AREA", (-1.8, -1.5, 1.8), color=(0.75, 0.85, 0.98), energy=140, size=2.4, target=(0.15, 0.0, 1.15))
    k.light("AREA", (1.6, 1.4, 2.0), color=(0.95, 0.82, 0.65), energy=220, size=1.5, target=(0.15, 0.0, 1.15))

    k.camera((0.15, -2.35, 1.28), (0.15, 0.0, 1.10), lens=50)
    k.post(bloom=0.3, vignette=0.3, contrast=8)
