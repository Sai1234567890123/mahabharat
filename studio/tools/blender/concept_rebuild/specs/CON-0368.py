"""CON-0368 Warm painterly storybook palace terrace (Hastinapura / Indraprastha concept plate): terraced cream-marble
and antique-gold palace colonnade framed by espresso-shadowed columns as a bearded glowing-eyed king rises before
the throne beneath bright golden-hour diagonal god-rays and drifting clouds."""
import math

TITLE = "Storybook Hastinapura terrace: bearded king rising under golden god-rays"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Bearded crowned king rising heroically from the terrace throne", src="description / animation", tags=["king"], min=0.035),
    dict(item="Terraced cream-marble and antique-gold palace platform and throne", src="art style / palette", tags=["palace_terrace"], min=0.22),
    dict(item="Dark espresso-shadowed palace columns framing the terrace", src="lighting / description", tags=["columns"], min=0.12),
    dict(item="Bright golden-hour diagonal volumetric god-rays across the terrace", src="lighting / vfx", tags=["sun_shafts"], min=0.04),
    dict(item="Drifting sunlit parallax cloud layers behind the terrace", src="vfx / animation", tags=["cloud_layers"], min=0.08, where="top"),
    dict(item="Slight low-angle heroic push-in framing", src="camera", cam=dict(z_min=1.0, z_max=2.2, pitch_min=1)),
    dict(item="Warm terracotta, cream marble, antique gold, and sunlit amber god-rays against deep espresso shadows", src="palette", visual=True),
]
VISUAL = {6: "partial: warm terracotta king before a gold throne, amber haze and cream-gold terraces read as a storybook plate; the columns light to ochre rather than deep espresso, the god-ray reads as one pale slab, and the crown is a crude gold cone"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.24, 0.16, 0.12), horizon=(0.94, 0.66, 0.30), ground=(0.14, 0.08, 0.05),
                strength=0.95, sun_dir=(0.35, 0.88, 0.32), sun_color=(1.0, 0.78, 0.36), sun_glow=0.8, glow_size=0.35)
    k.sun(azimuth=135, elevation=24, color=(1.0, 0.80, 0.38), strength=4.5)

    marble = k.mat_noise("cream_marble", (0.76, 0.68, 0.56), (0.90, 0.82, 0.68), scale=1.5, rough=0.45, bump=0.2)
    gold_m = k.mat("antique_gold_p", (0.86, 0.62, 0.18), rough=0.28, metal=0.9)
    espresso = k.mat_noise("espresso_col", (0.06, 0.035, 0.025), (0.14, 0.09, 0.06), scale=2.0, rough=0.75, bump=0.35)

    # Terraced cream-marble & antique-gold palace platform + throne
    terrace = [
        k.box("terrace_base", (18.0, 24.0, 1.2), (0.0, 7.0, -0.6), marble),
        k.box("dais_step1", (7.0, 5.0, 0.35), (0.0, 4.5, 0.175), marble),
        k.box("dais_step2", (4.5, 3.4, 0.35), (0.0, 4.8, 0.525), marble),
        k.box("throne_seat", (1.2, 1.0, 0.65), (0.0, 5.2, 1.02), gold_m),
        k.box("throne_back", (1.4, 0.25, 2.1), (0.0, 5.65, 1.75), gold_m),
        k.spire((-9.5, 22.0, 0.0), h=14.0, r=3.2, m=marble, tiers=7, name="far_dome_l"),
        k.spire((9.5, 24.0, 0.0), h=15.0, r=3.4, m=marble, tiers=7, name="far_dome_r"),
    ]
    for o in terrace:
        k.tag(o, "palace_terrace")

    # Dark espresso-shadowed framing columns
    for i in range(4):
        y = 0.0 + i * 4.2
        for sx in (-1, 1):
            p = k.pillar((sx * 3.2, y, 0.0), h=7.5, r=0.52, m=espresso, name=f"ep_col{sx}_{i}")
            k.tag(p, "columns")

    # Bearded crowned hero king rising before the throne with glowing white eyes
    terracotta = k.mat("terra_king", (0.54, 0.24, 0.14), rough=0.58)
    king = k.hero("karna", (0.0, 4.2, 0.70), 0, "arms_raised", tag_name="king", silhouette=terracotta)
    A.slim(king, 1)
    hw = A.bone_world(king, "head")
    k.tag(k.cyl("king_crown", 0.13, 0.34, (hw.x, hw.y, hw.z + 0.12), gold_m, seg=14, r2=0.05), "king")
    k.tag(k.sphere("king_beard", 0.10, (hw.x, hw.y - 0.10, hw.z - 0.05), espresso, seg=10, scale=(0.9, 0.6, 1.3)), "king")
    eye_w = k.emission("glow_eyes", (1.0, 0.98, 0.90), 10.0)
    for ex in (-0.04, 0.04):
        k.tag(k.sphere(f"k_eye{ex}", 0.018, (hw.x + ex, hw.y - 0.11, hw.z + 0.02), eye_w, seg=6), "king")

    # Drifting sunlit cloud layers behind terrace
    cld_m = k.mat("sb_clouds", (0.90, 0.72, 0.44), rough=0.92)
    k.tag(A.blobs(k, "cld_back", (0.0, 26.0, 12.0), (14.0, 4.0, 3.0), 12, (2.6, 5.2), cld_m, seed=68), "cloud_layers")

    # Diagonal golden-hour god-rays pouring across the terrace
    for r in k.light_rays((8.0, 14.0, 15.0), (-3.0, 6.0, 0.0), n=10, length=24, spread=9, width=(0.3, 0.9),
                          color=(1.0, 0.80, 0.36), strength=0.8, seed=8):
        k.tag(r, "sun_shafts")

    al = k.light("AREA", (6.0, 10.0, 8.0), (1.0, 0.76, 0.34), 4500, 5.0, target=(0.0, 4.2, 1.8))
    al.visible_camera = False  # in view: would render as a black square
    k.camera((0.0, -0.5, 1.3), (0.0, 4.2, 2.2), lens=28)
    k.post(mist=(14, 58, (0.82, 0.56, 0.28), 0.36), kuwahara=4, bloom=0.55, contrast=10, saturation=1.15, vignette=0.22)
