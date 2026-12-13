"""REF-0366 Kurukshetra slow-motion beat: a broken chariot wheel spins upright through the air over silhouetted
soldiers, low angle into blinding amber sun backlight diffused by thick dust, debris and small ground fires."""
import math
TITLE = "Kurukshetra: broken chariot wheel soaring over silhouetted soldiers in amber dust"
CHECKLIST = [
    dict(item="Upright broken chariot wheel soaring mid-air", src="middle_beats", tags=["wheel"], min=0.04, where="center"),
    dict(item="Silhouetted soldiers clashing below", src="middle_beats / lighting", tags=["soldiers"], min=0.04),
    dict(item="Thick amber dust clouds", src="vfx_elements / atmosphere", tags=["dust"], min=0.1),
    dict(item="Airborne dirt and splinter debris", src="vfx_elements", tags=["debris"], min=0.002),
    dict(item="Small bright orange ground fires", src="palette / vfx_elements", tags=["fires"], min=0.001),
    dict(item="Low angle into the backlight", src="camera_angle", cam=dict(pitch_min=0, z_max=1.6)),
    dict(item="Blinding warm amber sun backlight through dust, stark charcoal silhouettes, scorched sepia/ochre palette", src="lighting / palette", visual=True),
]
TARGET_CELL = (4, 3)
VISUAL = {6: "partial: warm amber dust haze, sepia/ochre grade and charcoal soldier silhouettes read; no blinding sun disc, wheel is front-lit rather than silhouetted and shows no visible break"}


def build(k):
    import random
    from mathutils import Vector
    rnd = random.Random(366)
    k.render_setup(samples=20, style="photoreal", exposure=-0.4)
    k.world_sky(zenith=(0.35, 0.22, 0.12), horizon=(1.0, 0.7, 0.4), ground=(0.2, 0.12, 0.06), strength=1.4,
                sun_dir=(0, 1, 0.25), sun_color=(1.0, 0.8, 0.5), sun_glow=4.0, glow_size=0.3)
    k.sun(azimuth=180, elevation=14, color=(1.0, 0.72, 0.4), strength=5.0)
    k.ground(c1=(0.18, 0.11, 0.06), c2=(0.32, 0.2, 0.11), scale=0.5)
    # the wheel, tumbling upright and slightly turned, mid-air
    bronze = k.mat("wheel_wood", (0.12, 0.07, 0.035), 0.7)
    rim = k.mat("wheel_rim", (0.2, 0.13, 0.06), 0.4, metal=0.6)
    w = k.wheel((0, 0, 0), r=1.7, spokes=12, m=bronze, rim_m=rim)
    w.location = (0.3, 6.5, 3.6)
    w.rotation_euler = (math.radians(8), math.radians(14), math.radians(78))
    k.tag(w, "wheel")
    # silhouetted soldiers (front rows dark) + chariot wreck
    sil = k.silhouette_mat("sil", (0.03, 0.02, 0.015))
    k.soldier_line(-6, 6, 8, 12, kind="krk_kaurava_soldier", m=sil, seed=1, tag_name="soldiers", face=180)
    k.soldier_line(-8, 8, 11, 14, kind="krk_pandava_archer", m=sil, seed=2, tag_name="soldiers")
    k.soldier_line(-14, 14, 18, 18, kind="krk_kaurava_soldier_b", m=sil, seed=3, tag_name="soldiers")
    wr = k.kit("krk_chariot_wreck", (-4.5, 6, 0), face=40, m=sil)
    k.tag(wr, "soldiers")
    # dust: volumetric ochre clouds behind and around + haze
    for i, (c, sp) in enumerate((((0, 16, 2), (16, 4, 2)), ((0, 26, 5), (30, 6, 4)), ((3, 10, 1), (8, 2, 1)))):
        d = k.cloud_blobs(c, sp, 14, r=(2, 5), color=(0.75, 0.5, 0.28), density=0.25, seed=i, name=f"dust{i}")
        for o in (d if isinstance(d, (list, tuple)) else [d]):
            k.tag(o, "dust")
    # debris: splinters and clods flung around the wheel
    dm = k.mat("debris", (0.06, 0.04, 0.02), 0.8)
    D = [k.box(f"deb{i}", (rnd.uniform(0.02, 0.08), rnd.uniform(0.03, 0.35), rnd.uniform(0.02, 0.06)),
               (rnd.uniform(-4, 4), rnd.uniform(6, 12), rnd.uniform(1.5, 7)), dm,
               rot=(rnd.uniform(0, 90), rnd.uniform(0, 90), rnd.uniform(0, 90))) for i in range(90)]
    k.tag(k.join(D, "debris"), "debris")
    # small ground fires
    fm = k.emission("fire", (1.0, 0.45, 0.08), 18)
    F = []
    for i in range(7):
        x, y = rnd.uniform(-10, 10), rnd.uniform(12, 24)
        for j in range(5):
            F.append(k.sphere(f"f{i}_{j}", rnd.uniform(0.15, 0.4), (x + rnd.uniform(-0.4, 0.4), y, rnd.uniform(0.1, 0.6)), fm, seg=8,
                              scale=(1, 1, 1.8)))
    fr = k.join(F, "fires"); fr.visible_shadow = False
    k.tag(fr, "fires")
    k.camera((0.4, -2.0, 0.9), (0.2, 9.0, 3.6), lens=28)
    k.post(mist=(6, 40, (0.85, 0.58, 0.32), 0.45), bloom=0.6, bloom_threshold=1.0, vignette=0.3, contrast=10, saturation=1.05,
           tint=(1.0, 0.82, 0.6, 0.25))
