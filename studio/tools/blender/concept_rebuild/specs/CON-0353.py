"""CON-0353 Arjuna's Vishada Yoga despair to luminous clarity: centered rear-view of Arjuna bowed amid a looming
pure-black shadow-crowd with glowing crimson eyes under a forked indigo lightning storm, giving way ahead to a
radiant white-gold aura over serene snowy mountain peaks."""
import math
import random

TITLE = "Vishada Yoga: shadow-crowd doubts & indigo storm opening to luminous aura"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna kneeling/bowed in centered rear-view despair", src="description / camera", tags=["arjuna"], min=0.03),
    dict(item="Looming black shadow-crowd silhouettes with glowing crimson horror eyes", src="required_assets / vfx", tags=["shadow_crowd"], min=0.10),
    dict(item="Snowy mountain horizon rising behind the shadow crowd", src="required_assets / description", tags=["mountains"], min=0.10),
    dict(item="Forked storm lightning in the indigo sky", src="vfx / lighting", tags=["lightning"], min=0.008, where="top"),
    dict(item="Radiant white-gold self-glow halo breaking through the center horizon", src="vfx / lighting", tags=["aura_halo"], min=0.02),
    dict(item="Centered eye-level straight-on rear-view framing", src="camera", cam=dict(z_min=1.0, z_max=2.4, pitch_min=-5, pitch_max=10)),
    dict(item="Crimson horror shadow dread shifting into stormy indigo and radiant icy cyan-white clarity", src="lighting", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.04, 0.14), horizon=(0.14, 0.18, 0.34), ground=(0.03, 0.02, 0.04), strength=0.85)

    k.ground(220, c1=(0.06, 0.05, 0.07), c2=(0.12, 0.10, 0.14), scale=1.4)

    # Snowy mountain horizon backdrop
    snow_m = k.mat_noise("snow_peak", (0.36, 0.44, 0.58), (0.85, 0.90, 0.96), scale=0.8, rough=0.7, bump=0.4)
    mts = k.mountains((0.0, 36.0, -1.0), width=55.0, height=16.0, depth=10.0, m=snow_m, seed=53, peaks=9, name="inner_mts")
    k.tag(mts, "mountains")

    # Arjuna kneeling/bowed centered rear-view
    ar = k.hero("arjuna", (0.0, 0.8, 0.0), 180, "kneel", tag_name="arjuna")
    A.slim(ar, 1)

    # Pure black looming shadow-crowd silhouettes with glowing crimson eyes
    blk_sil = k.silhouette_mat("doubt_shadow", (0.006, 0.005, 0.008))
    eye_red = k.emission("doubt_eyes", (1.0, 0.08, 0.12), 12.0)
    for sx in (-1, 1):
        for i, (dx, dy, sc) in enumerate(((sx * 2.1, 2.2, 1.15), (sx * 3.4, 3.8, 1.30), (sx * 4.8, 5.8, 1.45), (sx * 1.9, 5.2, 1.25))):
            sh = k.kit("krk_kaurava_soldier", (dx, dy, 0.0), -sx * 25, scale=sc, m=blk_sil)
            k.tag(sh, "shadow_crowd")
            for ex in (-0.07, 0.07):
                eye = k.sphere(f"eye{sx}_{i}_{ex}", 0.028 * sc, (dx + ex, dy - 0.16 * sc, 1.56 * sc), eye_red, seg=8)
                eye.visible_shadow = False
                k.tag(eye, "shadow_crowd")

    # Radiant white-gold clarity halo breaking above Arjuna's head/horizon
    halo = k.halo((0.0, 8.0, 3.6), 2.4, (0.95, 0.94, 0.78), 14.0, face_to=(0.0, -5.2, 1.55), rings=2, rays=14, name="clarity_halo")
    k.tag(halo, "aura_halo")

    # Forked storm lightning in the indigo sky
    bolt_m = k.emission("indigo_bolt", (0.68, 0.88, 1.0), 16.0)
    for bi, bx in enumerate((-5.5, 5.8)):
        b = A.bolt(k, (bx, 20.0, 14.0), (bx * 0.6, 18.0, 4.5), 10, 0.85, bolt_m, bi + 9, f"v_bolt{bi}", w=0.14)
        k.tag(b, "lightning")

    k.light("AREA", (0.0, 6.0, 5.0), (0.85, 0.94, 1.0), 1800, 4.0, target=(0.0, 0.8, 1.0))
    k.light("AREA", (-4.0, -2.0, 3.5), (0.90, 0.18, 0.22), 450, 3.0, target=(0.0, 2.0, 1.2))

    k.camera((0.0, -5.2, 1.55), (0.0, 12.0, 2.2), lens=30)
    k.post(mist=(14, 55, (0.14, 0.18, 0.34), 0.35), bloom=0.65, bloom_threshold=0.9, posterize=9, ink=0.9, contrast=10,
           saturation=1.1, vignette=0.3)
