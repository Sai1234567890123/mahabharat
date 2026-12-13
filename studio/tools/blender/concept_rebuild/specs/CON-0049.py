"""CON-0049 Alambusha / Rakshasa Commander Armor Kit: studio turntable + nocturnal firelight check of oxidized-bronze
cross-chest harness with central medallion, asymmetric pauldron, horned helm, and crimson waist sash. 3D Lookdev."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Alambusha / Rakshasa Commander Armor Kit"
CHECKLIST = [
    dict(item="Rakshasa commander figure in terracotta skin tone", src="description / assets", tags=["commander"], min=0.09, where="center"),
    dict(item="Oxidized-bronze cross-chest harness, pauldron, horned helm & crimson sash", src="description / assets", tags=["armor"], min=0.05, where="center"),
    dict(item="Dark studio turntable plinth grounding the figure", src="camera / set", tags=["plinth"], min=0.015),
    dict(item="Medium-close studio turntable camera", src="camera", cam=dict(lens_min=38, lens_max=60)),
    dict(item="Rough verdigris patina catching nocturnal firelight rim glow", src="lighting", visual=True),
    dict(item="Fearsome earthy physical weight and anti-plastic realism", src="story / vfx", visual=True),
]
TARGET_CELL = (0, 2)
VISUAL = {
    4: "fail: the harness and medallion read smooth olive-gold, not rough verdigris, and the only firelight is a small orange glow by the helm; no rim glow on the body",
    5: "fail: the body reads as pale smooth clay/plastic with a red rubber-ring sash, no earthy weight; the crop also cuts off the helm",
}


def build(k):
    import _agent1 as a1
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.015, 0.016, 0.022), horizon=(0.04, 0.042, 0.05), ground=(0.012, 0.012, 0.016), strength=0.55)

    dark_plinth = k.mat("turntable_dark", (0.04, 0.04, 0.045), rough=0.55, spec=0.4)
    k.tag(k.cyl("turntable_base", 1.1, 0.35, (0, 0, -0.35), dark_plinth, seg=36), "plinth")
    k.tag(k.plane("studio_floor", 30, 30, (0, 0, -0.35), dark_plinth), "plinth")

    # Terracotta-skinned Rakshasa commander
    terra_m = k.mat_noise("rakshasa_terracotta", (0.38, 0.14, 0.09), (0.50, 0.19, 0.12), scale=6.0, rough=0.62, bump=0.25)
    k.hero("karna", (0.0, 0.0, 0.0), face=10, pose_name="sword_draw", scale=1.10, silhouette=terra_m, tag_name="commander")

    # Modular oxidized-bronze + verdigris armor kit + crimson waist sash
    bronze_m = a1.bronze_verdigris_mat(k, "rakshasa_bronze_patina")
    sash_m = k.mat_noise("rakshasa_crimson_sash", (0.42, 0.04, 0.04), (0.62, 0.08, 0.07), scale=8.0, rough=0.78, bump=0.3)
    horn_m = k.mat_noise("boar_horn", (0.28, 0.22, 0.16), (0.45, 0.36, 0.26), scale=12.0, rough=0.48, bump=0.35)
    armor = a1.rakshasa_armor_kit(k, (0.0, 0.0, 0.0), bronze_m, sash_m, horn_m, face=10, scale=1.10, name="alambusha_kit")
    k.tag(armor, "armor")

    # Nocturnal firelight rim + cool studio overhead key
    k.light("AREA", (0.3, -2.5, 2.8), color=(0.90, 0.88, 0.86), energy=320, size=2.2, target=(0.0, 0.0, 1.35))
    k.light("AREA", (1.8, 1.2, 1.8), color=(1.0, 0.45, 0.12), energy=950, size=0.8, target=(0.0, 0.0, 1.4))
    k.light("AREA", (-1.8, 1.4, 2.1), color=(0.35, 0.55, 0.85), energy=550, size=1.0, target=(0.0, 0.0, 1.4))

    k.camera((0.22, -2.95, 1.32), (0.0, 0.0, 1.22), lens=50)
    k.post(bloom=0.45, bloom_threshold=0.9, vignette=0.42, contrast=10)
