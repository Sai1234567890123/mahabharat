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
    5: 'partial: warm golden side-key from screen right on peach skin against a dusky lotus-pink backdrop; she reads at thumbnail as a crowned royal lady in an emerald blouse with a crimson zari-bordered pallu, green glass bangles, jhumkas, choker and haram; still a primitive figure (no female rig): a doll-like face, the pallu is a flat band with a pale fold at the shoulder, and the skin SSS glow is faint',
}


def build(k):
    import _agent1 as a1
    import _agent3 as a3
    k.render_setup(samples=20, style="painterly", exposure=-0.2)
    k.world_sky(zenith=(0.2, 0.12, 0.14), horizon=(0.3, 0.18, 0.2), ground=(0.12, 0.07, 0.08), strength=0.35)

    # dusky lotus-pink painterly palace backdrop with a deep teal-indigo pool glow low behind her
    bg_m = k.mat_noise("palace_lotus_bg", (0.42, 0.18, 0.27), (0.68, 0.38, 0.46), scale=1.6, rough=0.85, bump=0.2)
    k.tag(k.plane("portrait_bg", 8, 6, (0, 1.6, 1.5), bg_m, rot=(90, 0, 0)), "backdrop")
    k.tag(k.plane("portrait_floor", 20, 20, (0, 0, 0), bg_m), "backdrop")

    # sculpted royal lady from primitives (no female rig in the kit)
    skin_m = a1.sss_feather_mat(k, "queen_peach_sss", color=(0.62, 0.36, 0.24), sss_radius=(1.0, 0.5, 0.32), sss_weight=0.35, rough=0.45)
    silk_m = k.mat_noise("crimson_zari", (0.45, 0.015, 0.03), (0.65, 0.05, 0.05), scale=40.0, rough=0.7, bump=0.3)
    blouse_m = k.mat_noise("emerald_blouse", (0.005, 0.09, 0.04), (0.02, 0.16, 0.07), scale=30.0, rough=0.45, bump=0.2)
    gold_m = k.mat("royal_zari_gold", (0.9, 0.62, 0.18), rough=0.3, metal=1.0)
    pearl_m = k.mat("nath_pearl", (0.95, 0.93, 0.88), rough=0.15, spec=0.9)
    bangle_m = k.mat("glass_bangle", (0.03, 0.5, 0.18), rough=0.08, spec=0.9)
    hair_m = k.mat("queen_hair", (0.02, 0.015, 0.015), rough=0.55)
    ruby_m = k.mat("q_ruby", (0.6, 0.02, 0.04), rough=0.15)
    q = a3.queen_bust(k, (0, 0, 0), 14, skin_m, silk_m, blouse_m, gold_m, pearl_m, bangle_m, hair_m, ruby_m, name="queen")
    for key, tag in (("queen", "queen"), ("crown", "crown"), ("jewelry", "jewelry")):
        for o in q[key]:
            k.tag(o, tag)

    # warm golden side-key from screen right, faint teal-indigo fill from the left, warm hair rim from behind
    k.light("AREA", (1.1, -0.9, 1.75), color=(1.0, 0.75, 0.42), energy=70, size=0.8, target=(0.0, 0.0, 1.45))
    k.light("AREA", (-1.3, -1.2, 1.4), color=(0.35, 0.5, 0.7), energy=10, size=2.0, target=(0.0, 0.0, 1.4))
    rim = k.light("SPOT", (-0.6, 0.9, 2.0), color=(1.0, 0.7, 0.45), energy=40, size=0.2, target=(0.0, 0.0, 1.5), spot=40)
    rim.visible_camera = False

    k.camera((0.45, -2.7, 1.47), (0.02, 0.0, 1.41), lens=85, dof_target=(0.03, -0.08, 1.54), fstop=2.8)
    k.post(kuwahara=6, bloom=0.3, bloom_threshold=0.95, vignette=0.35, saturation=1.1, contrast=8)
