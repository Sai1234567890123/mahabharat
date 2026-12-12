"""REF-0371 Suryaputra Karna solar-origin motif (9:16 vertical reel): dark obsidian-and-amber silhouetted Karna
framed by shadowed sandstone pillars before a blazing spinning golden Surya sun-disc emblem and rising fiery ember
wisps, capturing the reel's fiery solar-origin mood."""
import math
import random

TITLE = "Suryaputra Karna solar-origin silhouette with blazing Surya emblem"
TARGET_CELL = (2, 5)
CHECKLIST = [
    dict(item="Karna standing heroically in dark obsidian-bronze silhouette", src="start_beats / mahabharata_application", tags=["karna"], min=0.05, where="center"),
    dict(item="Blazing golden Surya sun-disc emblem behind Karna", src="start_beats / vfx_elements", tags=["sun_emblem"], min=0.06, where="center"),
    dict(item="Fiery orange-gold ember wisps rising around the silhouette", src="vfx_elements / palette", tags=["embers"], min=0.015),
    dict(item="Dark obsidian temple pillars framing the edges", src="lighting / atmosphere", tags=["pillars"], min=0.14),
    dict(item="Slight low-angle heroic vertical framing", src="camera_angle", cam=dict(z_min=0.9, z_max=1.9, pitch_min=-2, pitch_max=10)),
    dict(item="Fiery orange-gold backlight against deep obsidian shadow", src="lighting / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="anime", exposure=-0.05)
    k.world_sky(zenith=(0.015, 0.008, 0.005), horizon=(0.12, 0.04, 0.01), ground=(0.01, 0.005, 0.005), strength=0.6)
    k.sun(azimuth=180, elevation=18, color=(1.0, 0.56, 0.14), strength=3.8)

    obs_stone = k.mat_noise("surya_obs", (0.025, 0.018, 0.015), (0.06, 0.04, 0.03), scale=2.0, rough=0.72, bump=0.4)
    floor = k.plane("surya_floor", 60.0, 60.0, (0.0, 8.0, 0.0), obs_stone)
    k.tag(floor, "pillars")

    # Shadowed framing pillars on narrow 9:16 sides
    for sx in (-1, 1):
        for y in (2.5, 6.5):
            p = k.pillar((sx * 1.65, y, 0.0), h=6.5, r=0.35, m=obs_stone, name=f"spil{sx}_{y}")
            k.tag(p, "pillars")

    # Blazing golden Surya sun-disc emblem behind Karna
    gold_em = k.emission("surya_gold", (1.0, 0.62, 0.12), 12.0)
    amber_em = k.emission("surya_amber", (1.0, 0.32, 0.04), 8.0)
    emblem = k.join([
        k.disc("sun_core", 1.15, (0.0, 5.2, 2.2), gold_em, rot=(90, 0, 0), seg=48),
        k.torus("sun_ring1", 1.55, 0.06, (0.0, 5.15, 2.2), amber_em, rot=(90, 0, 0), seg=64, minor=8),
        k.torus("sun_ring2", 2.05, 0.045, (0.0, 5.10, 2.2), gold_em, rot=(90, 0, 0), seg=64, minor=8),
    ], "sun_emblem")
    emblem.visible_shadow = False
    k.tag(emblem, "sun_emblem")
    k.tag(k.halo((0.0, 5.0, 2.2), 2.3, (1.0, 0.68, 0.16), 10.0, face_to=(0.0, -4.8, 1.35), rings=1, rays=16, name="s_rays"), "sun_emblem")

    # Karna silhouette + glowing solar chest Kavach mark
    bronze_dark = k.mat("karn_bronze", (0.08, 0.04, 0.02), rough=0.35, metal=0.85)
    ka = k.hero("karna", (0.0, 1.2, 0.0), 0, "arms_raised", tag_name="karna", silhouette=bronze_dark)
    A.slim(ka, 1)
    kavach = k.disc("kavach_mark", 0.14, (0.0, 1.04, 1.38), gold_em, rot=(90, 0, 0), seg=24)
    kavach.visible_shadow = False
    k.tag(kavach, "karna")

    # Rising fiery orange-gold ember wisps
    em_motes = k.motes((0.0, 1.6, 1.8), (1.4, 1.2, 1.8), 110, (0.02, 0.05), (1.0, 0.56, 0.10), 14.0, seed=71, name="surya_embers")
    k.tag(em_motes, "embers")
    rnd = random.Random(71)
    for wi in range(6):
        wx = -0.9 + wi * 0.36
        pts = [(wx, 1.5, 0.2), (wx + rnd.uniform(-0.2, 0.2), 1.5, 1.3), (wx + rnd.uniform(-0.25, 0.25), 1.5, 2.5)]
        w = k.ribbon(f"fwisp{wi}", pts, [0.12, 0.07, 0.01], amber_em, up=(0, 1, 0))
        w.visible_shadow = False
        k.tag(w, "embers")

    k.light("POINT", (0.0, 4.2, 2.2), (1.0, 0.54, 0.10), 2800, 1.5)
    k.camera((0.0, -4.8, 1.35), (0.0, 2.0, 1.55), lens=38)
    k.post(mist=(10, 38, (0.16, 0.06, 0.02), 0.35), bloom=0.70, bloom_threshold=0.9, posterize=9, ink=0.75, contrast=12,
           saturation=1.18, vignette=0.35)
