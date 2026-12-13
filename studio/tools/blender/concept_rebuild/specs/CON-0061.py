"""CON-0061 Draupadi / Subhadra Silk & Jewelry Palette: 85 mm portrait look-dev of crimson zari saree, deep emerald
blouse, glass green bangles, Maharashtrian pearl nath, and sculpted gold crown under warm golden side-key.
Stylized Painterly / Arcane Hybrid."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Draupadi / Subhadra Silk & Jewelry Palette"
CHECKLIST = [
    dict(item="Royal lady portrait in crimson zari saree & deep emerald blouse", src="description / assets", tags=["queen"], min=0.14, where="center"),
    dict(item="Sculpted gold crown crowning the portrait", src="description / assets", tags=["crown"], min=0.015, where="upper_half"),
    dict(item="Glass green bangles, pearl nath & gold necklaces", src="description / assets", tags=["jewelry"], min=0.008),
    dict(item="Soft lotus-pink painterly palace backdrop", src="style / set", tags=["backdrop"], min=0.15),
    dict(item="85 mm portrait look-dev camera with shallow DOF", src="camera", cam=dict(lens_min=75, lens_max=95, dof=True)),
    dict(item="Warm golden side-key + gentle peach skin subsurface radiance", src="lighting", visual=True),
]
TARGET_CELL = (0, 1)
VISUAL = {
    5: "pending: ready for L4 render",
}


def build(k):
    import _agent1 as a1
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.58, 0.44, 0.46), horizon=(0.76, 0.56, 0.52), ground=(0.35, 0.24, 0.24), strength=0.85)

    # Soft painterly lotus-pink palace backdrop
    bg_m = k.mat_noise("palace_lotus_bg", (0.48, 0.34, 0.38), (0.78, 0.56, 0.56), scale=2.2, rough=0.85, bump=0.2)
    k.tag(k.plane("portrait_bg", 8, 6, (0, 2.2, 1.5), bg_m, rot=(90, 0, 0)), "backdrop")
    k.tag(k.plane("portrait_floor", 20, 20, (0, 0, 0), bg_m), "backdrop")

    # Sculpted classical queen bust (no female rig in kit; built from sculpted primitives)
    skin_m = a1.sss_feather_mat(k, "queen_peach_sss", color=(0.78, 0.54, 0.42), sss_radius=(1.0, 0.52, 0.35), sss_weight=0.65, rough=0.45)
    silk_m = k.mat_noise("crimson_zari", (0.62, 0.04, 0.05), (0.80, 0.09, 0.07), scale=12.0, rough=0.48, bump=0.25)
    blouse_m = k.mat("emerald_blouse", (0.04, 0.32, 0.16), rough=0.52)
    gold_m = k.mat("royal_zari_gold", (0.98, 0.72, 0.20), rough=0.22, metal=0.95)
    pearl_m = k.mat("nath_pearl", (0.98, 0.96, 0.90), rough=0.18, spec=0.85)
    bangle_m = k.mat("glass_bangle", (0.06, 0.58, 0.24), rough=0.14, spec=0.9)
    hair_m = k.mat("queen_hair", (0.03, 0.025, 0.03), rough=0.72)

    devi = a1.royal_devi_portrait(k, (0.0, 0.0, 0.0), silk_m, blouse_m, skin_m, gold_m, pearl_m, bangle_m, hair_m, name="queen_bust")
    k.tag(devi, "queen")
    # Also add separate tagged crown & wrist jewelry accents so checklist tags read independently
    k.tag(a1.kiritamukuta_crown(k, (0.0, -0.01, 1.635), gold_m, k.mat("q_ruby", (0.88, 0.1, 0.12), 0.2), scale=0.97, name="queen_crown"), "crown")
    for b in range(4):
        k.tag(k.torus(f"q_bangle{b}", 0.044, 0.007, (0.275, -0.125, 1.43 + b * 0.016), bangle_m, rot=(12, 0, 0), seg=24, minor=6), "jewelry")
    k.tag(k.torus("q_nath", 0.026, 0.005, (-0.028, -0.108, 1.515), pearl_m, rot=(0, 82, 12), seg=24, minor=6), "jewelry")

    # Warm golden side-key + gentle peach fill
    k.light("AREA", (1.35, -0.95, 1.85), color=(1.0, 0.80, 0.45), energy=260, size=1.4, target=(0.0, 0.0, 1.46))
    k.light("AREA", (-1.4, -1.4, 1.6), color=(0.82, 0.78, 0.92), energy=95, size=2.2, target=(0.0, 0.0, 1.46))

    k.camera((0.14, -1.42, 1.46), (0.0, 0.0, 1.44), lens=85, dof_target=(0.0, -0.04, 1.46), fstop=2.2)
    k.post(kuwahara=4, bloom=0.45, bloom_threshold=0.88, vignette=0.25, saturation=1.10)
