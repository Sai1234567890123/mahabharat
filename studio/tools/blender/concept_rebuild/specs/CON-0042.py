"""CON-0042 Real-Time EEVEE Mist Look-Dev Template: lightweight look-dev scene preset pairing gnarled tree, grass,
scatter mist layers, and multi-tier emissive torus rings casting dynamic bounce color. 3D Lookdev."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Real-Time EEVEE Mist Look-Dev Template"
CHECKLIST = [
    dict(item="Gnarled look-dev tree catching dynamic bounce light on bark", src="description / assets", tags=["tree"], min=0.12, where="center"),
    dict(item="Grass ground carpet catching emissive ring bounce", src="lighting / assets", tags=["grass"], min=0.06, where="bottom"),
    dict(item="Multi-tier emissive torus rings illuminating the scene", src="description / lighting", tags=["rings"], min=0.025),
    dict(item="Layered volumetric-look scatter mist lit by the rings", src="description / lighting", tags=["mist"], min=0.08),
    dict(item="Clean orbit look-dev camera", src="camera", cam=dict(lens_min=28, lens_max=45)),
    dict(item="Real-time scatter mist lit by colored emissive rings on bark & grass", src="lighting / style", visual=True),
]
TARGET_CELL = (6, 4)
VISUAL = {
    5: "pending: ready for L4 render",
}


def build(k):
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.016, 0.016, 0.048), horizon=(0.08, 0.045, 0.14), ground=(0.015, 0.012, 0.028), strength=0.7)

    bark = k.mat_noise("ld_bark", (0.06, 0.05, 0.07), (0.12, 0.10, 0.13), scale=3.5, rough=0.85, bump=0.6)
    leaf = k.mat("ld_leaf", (0.04, 0.045, 0.075), rough=0.82)
    trunk, canopy = k.tree((0.0, 4.0, 0.0), h=9.5, trunk_r=1.0, canopy_r=7.2, bark=bark, leaf=leaf, seed=42, roots=10, name="ld_shami")
    k.tag(trunk, "tree"); k.tag(canopy, "tree")

    grass_m = k.mat("ld_grass_m", (0.06, 0.07, 0.10), rough=0.6, spec=0.65)
    k.tag(k.grass((0.0, 3.5, 0.0), (11, 9), n=4000, h=(0.35, 0.85), m=grass_m, seed=42), "grass")

    # Multi-tier emissive look-dev torus rings + matching colored bounce lights
    ring_defs = [
        (3.8, 0.06, (0.0, 4.0, 0.45), (0, 0, 0), (0.28, 0.72, 1.0), 16.0),
        (3.2, 0.055, (0.0, 4.0, 3.4), (8, -10, 0), (1.0, 0.32, 0.55), 16.0),
        (2.6, 0.05, (0.0, 4.0, 6.2), (-10, 8, 0), (1.0, 0.72, 0.28), 18.0),
    ]
    for i, (R, r, loc, rot, col, strg) in enumerate(ring_defs):
        t = k.torus(f"ld_ring{i}", R, r, loc, k.emission(f"ld_ring_m{i}", col, strg), rot=rot, seg=72, minor=8)
        t.visible_shadow = False
        k.tag(t, "rings")
        k.light("POINT", (loc[0], loc[1] - 0.8, loc[2] + 0.3), color=col, energy=1500, size=1.4)

    # Lightweight layered scatter mist cards (fast Cycles stand-in for EEVEE volume scatter)
    m_cyan = k.glow_falloff("ld_mist_cyan", (0.25, 0.60, 0.95), 0.9, 1.7)
    m_rose = k.glow_falloff("ld_mist_rose", (0.90, 0.32, 0.58), 0.85, 1.7)
    for i, (mx, my, mz, sx, m) in enumerate((
        (-2.8, 3.5, 1.2, 4.5, m_cyan), (2.8, 4.5, 1.6, 4.8, m_rose), (0.0, 6.5, 2.8, 7.0, m_rose), (0.0, 8.5, 4.5, 8.0, m_cyan)
    )):
        c = k.sphere(f"ld_mist{i}", 1.0, (mx, my, mz), m, seg=14, scale=(sx, 2.2, 1.6))
        c.visible_shadow = False
        k.tag(c, "mist")

    k.camera((4.2, -6.5, 2.2), (0.0, 4.0, 3.6), lens=35)
    k.post(mist=(6, 42, (0.14, 0.10, 0.24), 0.40), bloom=0.95, bloom_threshold=0.82, vignette=0.35, contrast=10, saturation=1.15)
