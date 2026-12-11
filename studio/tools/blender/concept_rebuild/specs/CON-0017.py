"""CON-0017 Shattered Sky Omen Before War (Kurukshetra): jagged dark sandstone ridges silhouetted under a storm-torn
crimson and violet horizon tear, a lone cloaked sentinel on the crest for scale. Low 24 mm wide establish. 3D lookdev."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Shattered Sky Omen Before War"
CHECKLIST = [
    dict(item="Jagged dark sandstone ridges in foreground silhouette", src="description / assets", tags=["ridges"], min=0.2),
    dict(item="Storm clouds torn open across the sky", src="description / assets", tags=["storm"], min=0.15),
    dict(item="Crimson-violet horizon tear glowing through the storm", src="description / lighting", tags=["tear"], min=0.02),
    dict(item="Lone sentinel on the crest for scale", src="animation", tags=["sentinel"], min=0.001),
    dict(item="Low 24 mm wide establishing camera", src="camera", cam=dict(lens_max=28, z_max=3.0)),
    dict(item="Deep foreground silhouette vs glowing storm sky", src="lighting", visual=True),
    dict(item="Ominous dark-mythic dread, clean polish", src="vfx / story", visual=True),
]
TARGET_CELL = None
VISUAL = {5: "pass: black jagged ridges hard against a glowing crimson/magenta sky with a white-hot violet tear; strong silhouette contrast", 6: "partial: gate pass (preview 4); dread and colour read, but the storm clouds are still smooth lozenge blobs (displacement too weak to show) and the tear is two flat glowing strips; the lone sentinel is too small to see at preview size"}


def build(k):
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.01, 0.05), horizon=(0.5, 0.06, 0.12), ground=(0.02, 0.01, 0.01), strength=1.0,
                sun_dir=Vector((0.0, 1.0, 0.04)).normalized(), sun_color=(1.0, 0.2, 0.3), sun_glow=4.0, glow_size=0.08)
    k.sun(azimuth=180, elevation=4, color=(1.0, 0.25, 0.3), strength=2.0)
    k.ground(c1=(0.02, 0.012, 0.01), c2=(0.05, 0.03, 0.02), scale=0.5)
    rock = k.mat_noise("ridge_rock", (0.03, 0.018, 0.015), (0.09, 0.05, 0.035), scale=1.5, rough=0.9, bump=0.8)
    R = [k.mountains((0, 60, 0), 260, 30, depth=30, m=rock, seed=2, name="ridge_far", peaks=11),
         k.mountains((-30, 25, 0), 120, 14, depth=15, m=rock, seed=5, name="ridge_mid", peaks=8),
         k.mountains((25, 12, 0), 80, 7, depth=10, m=rock, seed=8, name="ridge_near", peaks=6)]
    for o in R:
        k.tag(o, "ridges")
    # horizon tear: glowing crimson/violet band low in the sky between cloud decks
    tear = k.ribbon("horizon_tear", [(-300, 400, 175), (-100, 400, 200), (0, 400, 190), (120, 400, 210), (300, 400, 180)],
                    [14, 40, 52, 34, 10], k.glow_falloff("tear_m", (1.0, 0.22, 0.35), 8, 1.5), up=(0, 1, 0))
    k.tag(tear, "tear")
    tear2 = k.ribbon("violet_tear", [(-250, 395, 235), (0, 395, 250), (250, 395, 240)], [8, 18, 6],
                     k.glow_falloff("tear2_m", (0.55, 0.2, 1.0), 6, 1.5), up=(0, 1, 0))
    k.tag(tear2, "tear")
    # storm decks above and below the tear
    cm = k.mat_noise("storm_m", (0.08, 0.025, 0.06), (0.3, 0.09, 0.18), scale=0.4, rough=1.0, bump=0.3)
    rnd = random.Random(6)
    for i in range(64):
        upper = i < 44
        p = (rnd.uniform(-380, 380), rnd.uniform(300, 380), rnd.uniform(270, 360) if upper else rnd.uniform(110, 150))
        c = k.sphere(f"storm{i}", 1.0, p, cm, seg=40, scale=(rnd.uniform(90, 160), 30, rnd.uniform(26, 44)) if upper else (rnd.uniform(70, 120), 25, rnd.uniform(14, 24)))
        k.displace(c, 10.0, 25.0, seed=i)
        c.visible_shadow = False
        k.tag(c, "storm")
    sil = k.silhouette_mat("sentinel_sil", (0.01, 0.005, 0.005))
    k.tag(k.box("outcrop", (4, 4, 4), (-3.5, 3.5, 2), rock), "ridges")
    peak = k.kit("krk_kaurava_soldier", (-3.5, 3.3, 4.0), face=170, scale=1.0, m=sil)
    k.tag(peak, "sentinel")
    k.camera((0, -12, 1.6), (0, 100, 40), lens=24)
    k.post(mist=(60, 400, (0.25, 0.05, 0.1), 0.25), bloom=0.8, bloom_threshold=0.85, vignette=0.4, contrast=12, saturation=1.1)
