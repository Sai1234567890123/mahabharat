"""CON-0112 EP01 Arjuna vs Karna: Wind-whipped Kurukshetra two-shot on chariot (Krishna's counsel at center of
storm). Clean cel-shaded mythic animation look: blood-crimson ground, blazing golden-ochre dusty sky under storm
slate clouds, Krishna & Arjuna on the gilded chariot beneath the Hanuman banner amidst swirling dust."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Kurukshetra Storm Two-Shot: Krishna and Arjuna on the Chariot"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Krishna steady at the front of the chariot", src="story_purpose / animation_requirements", tags=["krishna"], min=0.025),
    dict(item="Arjuna beside Krishna in the chariot two-shot", src="original_shot_description", tags=["arjuna_fig"], min=0.015),
    dict(item="Arjuna's chariot and Hanuman banner amidst the storm", src="required_assets / style", tags=["chariot"], min=0.08),
    dict(item="Billowing crimson-amber battlefield dust clouds and wind streaks", src="vfx_requirements / style", tags=["dust"], min=0.04),
    dict(item="Slow dramatic push-in low-heroic chariot angle", src="camera_plan / style", cam=dict(lens_min=28, lens_max=45, z_max=1.6)),
    dict(item="Storm slate upper sky vs blazing golden-ochre horizon and blood-crimson ground", src="lighting_plan / palette", visual=True),
    dict(item="Philosophical stillness at the center of wind-whipped Kurukshetra chaos", src="story_purpose", visual=True),
]
VISUAL = {
    5: "pending: ready for L4 render",
    6: "pending: ready for L4 render",
}


def build(k):
    import _agent2 as A

    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.13, 0.14, 0.2), horizon=(0.92, 0.56, 0.2), ground=(0.24, 0.06, 0.04), strength=1.1,
                sun_dir=(0.18, 1.0, 0.12), sun_color=(1.0, 0.68, 0.25), sun_glow=2.6, glow_size=0.16)
    k.sun(azimuth=170, elevation=10, color=(1.0, 0.68, 0.26), strength=5.0, angle=2.5)

    k.ground(size=350, c1=(0.24, 0.06, 0.04), c2=(0.42, 0.15, 0.07), scale=0.45, bump=0.4)

    # Chariot + Hanuman banner
    ch = k.kit("krk_arjuna_chariot", (0.0, 0.6, 0.0), face=18, scale=1.0)
    bn = k.kit("krk_ape_banner", (0.12, 1.35, 0.35), face=18, scale=1.0)
    for o in (ch, bn):
        k.tag(o, "chariot")

    # Krishna (rigged) standing calm and centered on deck
    k.hero("krishna", (-0.38, 0.2, 0.95), face=25, pose_name="calm_stance", scale=1.0, tag_name="krishna")

    # Arjuna (kit archer) beside Krishna on the chariot
    am = k.mat("arjuna_bronze", (0.28, 0.16, 0.09), rough=0.45, metal=0.2)
    ar = k.kit("krk_pandava_archer", (0.42, 0.85, 0.95), face=-12, scale=1.0, m=am)
    k.tag(ar, "arjuna_fig")

    # Distant Kaurava battlefield silhouettes & banners
    sil = k.silhouette_mat((0.06, 0.02, 0.02))
    k.soldier_line(-24, 24, 26, 20, kind="krk_kaurava_soldier", m=sil, seed=112)
    k.kit("krk_rank_chariot_red", (-9, 24, 0), 160, 1.0, sil)
    k.kit("krk_rank_chariot_red", (10, 28, 0), 195, 1.0, sil)

    # Billowing crimson-amber dust clouds & wind streaks
    dc1 = A.solid_clouds((-4.0, 8.0, 1.4), (5.0, 2.5, 0.8), n=9, r=(1.4, 2.6), c1=(0.55, 0.22, 0.1), c2=(0.82, 0.42, 0.18),
                         seed=1, emit=0.55, name="dustL")
    dc2 = A.solid_clouds((4.5, 9.5, 1.6), (5.0, 2.5, 0.8), n=9, r=(1.4, 2.6), c1=(0.52, 0.2, 0.1), c2=(0.85, 0.45, 0.2),
                         seed=2, emit=0.55, name="dustR")
    wind_m = k.glow_falloff("wind_streak", (0.95, 0.65, 0.28), 3.5, 1.2)
    W = [dc1, dc2]
    for i, z in enumerate((0.6, 1.3, 2.1, 2.8)):
        y = -0.8 + i * 0.9
        w = k.ribbon(f"wind{i}", [(-4.5, y, z), (-1.2, y + 0.2, z + 0.15), (2.4, y - 0.1, z + 0.05), (5.2, y + 0.3, z + 0.25)],
                     [0.02, 0.09, 0.07, 0.0], wind_m, up=(0, 1, 0))
        w.visible_shadow = False
        W.append(w)
    for o in W:
        k.tag(o, "dust")

    # Starburst solar flash behind horizon
    k.halo((0.9, 28.0, 4.8), 2.8, color=(1.0, 0.76, 0.28), strength=10, face_to=(-0.9, -4.4, 1.35), rings=1, rays=10, name="sun_flash")

    k.light("SPOT", (1.2, 5.5, 3.0), color=(1.0, 0.7, 0.28), energy=2200, size=0.5, target=(0.0, 0.5, 1.8), spot=45)
    k.light("AREA", (-1.5, -3.5, 2.2), color=(0.45, 0.55, 0.75), energy=95, size=2.5, target=(0.0, 0.5, 1.7))

    k.camera((-0.9, -4.4, 1.35), (0.0, 0.6, 2.0), lens=35)
    k.post(mist=(12, 85, (0.68, 0.38, 0.2), 0.42), bloom=0.65, posterize=9, ink=0.85, contrast=10, saturation=1.1, vignette=0.25)
