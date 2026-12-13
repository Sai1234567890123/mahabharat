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
TARGET_CELL = None
VISUAL = {
    5: "partial: warm golden side-key from screen right with a soft cool fill, peach-tan skin, deep emerald blouse, gold crown, haram, green glass bangles and lotus-pink backdrop read; primitive bust with a simple face, the crimson zari saree shows only as a small drape and the skin SSS glow is faint",
}


def build(k):
    import _agent1 as a1
    k.render_setup(samples=20, style="painterly", exposure=-0.35)
    k.world_sky(zenith=(0.58, 0.44, 0.46), horizon=(0.76, 0.56, 0.52), ground=(0.35, 0.24, 0.24), strength=0.6)

    # Soft painterly lotus-pink palace backdrop
    bg_m = k.mat_noise("palace_lotus_bg", (0.48, 0.34, 0.38), (0.78, 0.56, 0.56), scale=2.2, rough=0.85, bump=0.2)
    k.tag(k.plane("portrait_bg", 8, 6, (0, 2.2, 1.5), bg_m, rot=(90, 0, 0)), "backdrop")
    k.tag(k.plane("portrait_floor", 20, 20, (0, 0, 0), bg_m), "backdrop")

    # Sculpted classical queen bust (no female rig in kit; built from sculpted primitives)
    skin_m = a1.sss_feather_mat(k, "queen_peach_sss", color=(0.55, 0.3, 0.18), sss_radius=(1.0, 0.52, 0.35), sss_weight=0.65, rough=0.45)
    silk_m = k.mat_noise("crimson_zari", (0.62, 0.04, 0.05), (0.80, 0.09, 0.07), scale=12.0, rough=0.48, bump=0.25)
    blouse_m = k.mat("emerald_blouse", (0.008, 0.11, 0.045), rough=0.5)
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

    # extra tagged gold haram/choker and maang-tikka over the bust's own, plus simple eyes and a bindi
    k.tag(k.torus("q_haram", 0.125, 0.02, (0, -0.06, 1.28), gold_m, rot=(32, 0, 0), seg=28, minor=8), "jewelry")
    k.tag(k.torus("q_choker", 0.076, 0.016, (0, -0.03, 1.38), gold_m, rot=(18, 0, 0), seg=24, minor=6), "jewelry")
    k.tag(k.sphere("q_tikka", 0.014, (0, -0.118, 1.625), gold_m, seg=10), "jewelry")
    eye_m = k.mat("q_eye", (0.02, 0.015, 0.012), rough=0.3)
    for sx in (-1, 1):
        k.tag(k.sphere(f"q_eye{sx}", 0.011, (sx * 0.034, -0.11, 1.555), eye_m, seg=10, scale=(1.4, 0.6, 0.8)), "queen")
    k.tag(k.sphere("q_bindi", 0.006, (0, -0.122, 1.592), k.mat("q_bindi", (0.7, 0.03, 0.03), 0.4), seg=8), "queen")

    # crimson zari pallu thrown over her right shoulder and falling down the front, gold zari edge along it
    pallu = k.ribbon("q_pallu", [(-0.13, 0.06, 1.40), (-0.19, -0.1, 1.33), (-0.22, -0.17, 1.15), (-0.24, -0.19, 0.92)],
                     [0.12, 0.17, 0.21, 0.24], silk_m, up=(0, -1, 0))
    k.tag(pallu, "queen")
    k.tag(k.ribbon("q_pallu_zari", [(-0.08, 0.03, 1.40), (-0.1, -0.15, 1.33), (-0.12, -0.21, 1.15), (-0.12, -0.23, 0.92)],
                   [0.025, 0.03, 0.03, 0.03], gold_m, up=(0, -1, 0)), "queen")

    # Warm golden side-key + gentle peach fill
    k.light("AREA", (1.35, -0.95, 1.85), color=(1.0, 0.80, 0.45), energy=130, size=1.4, target=(0.0, 0.0, 1.46))
    k.light("AREA", (-1.4, -1.4, 1.6), color=(0.82, 0.78, 0.92), energy=40, size=2.2, target=(0.0, 0.0, 1.46))

    k.camera((0.25, -3.7, 1.6), (0.0, 0.0, 1.62), lens=85, dof_target=(0.0, -0.08, 1.5), fstop=2.8)
    k.post(kuwahara=4, bloom=0.45, bloom_threshold=0.88, vignette=0.25, saturation=1.10)
