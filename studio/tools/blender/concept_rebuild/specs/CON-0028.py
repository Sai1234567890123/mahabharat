"""CON-0028 Garuda Banking Through Dawn Clouds: 35 mm upward chase behind colossal winged Garuda beating up into a
rose-gold cloud break above the Kurukshetra plain, trailed by a swirl of smaller celestial birds. Warm peach sky
backlight through translucent feather edges. 3D look-dev (Garuda built from primitives: no Garuda rig)."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Garuda Banking Through Dawn Clouds"
CHECKLIST = [
    dict(item="Colossal winged Garuda seen from behind, wings beating up", src="description / assets", tags=["garuda"], min=0.08),
    dict(item="Trailing smaller celestial birds", src="description / assets / animation", tags=["birds"], min=0.004),
    dict(item="Rose-gold cloud break / cloud banks", src="description / assets", tags=["clouds"], min=0.15),
    dict(item="35 mm upward chase", src="camera", cam=dict(lens_min=32, lens_max=38, pitch_min=5)),
    dict(item="Warm peach sky backlight through translucent feather edges", src="lighting", visual=True),
    dict(item="Epic, airy, transcendent sky flight scale", src="vfx / story", visual=True),
]
TARGET_CELL = None
VISUAL = {4: "partial: peach-lilac backlit sky and amber-lit feather edges read, but clouds are soft hazy blobs rather than a defined rose-gold cloud break and the sun is a pale disc", 5: "partial: colossal wingspan over a swirl of small birds gives scale and lift; Garuda is a primitive eagle (no rig), body and crown read crude"}


def build(k):
    from mathutils import Vector
    import _agent1 as A
    k.render_setup(samples=20, style="3d", exposure=-0.3)
    sd = Vector((0.1, 1.0, 0.45)).normalized()
    k.world_sky(zenith=(0.3, 0.2, 0.35), horizon=(1.0, 0.55, 0.38), ground=(0.4, 0.28, 0.22), strength=1.3, sun_dir=sd,
                sun_color=(1.0, 0.8, 0.55), sun_glow=3.0, glow_size=0.006)
    k.sun(azimuth=175, elevation=24, color=(1.0, 0.72, 0.5), strength=3.5)
    k.light("AREA", (0, -40, 0), color=(0.7, 0.55, 0.6), energy=2e4, size=40, target=(0, 30, 20))
    g = A.garuda(k, (0, 30, 18), span=16, pitch=50, bank=-14, flap=0.3)
    k.tag(g, "garuda")
    bm = k.mat("small_birds", (0.06, 0.04, 0.03), 0.8)
    k.tag(A.flock(k, (0, 22, 10), (10, 8, 6), 60, span=(0.5, 1.2), m=bm, seed=3, spiral=1.5, name="flock"), "birds")
    # rose-gold cloud break: banks either side and below with a bright gap ahead
    C = A.cloud_cards(k, (-55, 120, 30), (35, 40, 30), 16, r=(15, 30), c1=(0.75, 0.42, 0.45), c2=(1.0, 0.75, 0.55),
                      strength=1.3, seed=1, squash=0.5, power=2.5)
    C += A.cloud_cards(k, (55, 120, 35), (35, 40, 30), 16, r=(15, 30), c1=(0.75, 0.42, 0.45), c2=(1.0, 0.75, 0.55),
                       strength=1.3, seed=2, squash=0.5, power=2.5, name="clouds_r")
    C += A.cloud_cards(k, (0, 60, -15), (80, 40, 6), 14, r=(15, 30), c1=(0.8, 0.5, 0.45), c2=(1.0, 0.7, 0.55),
                       strength=1.0, seed=5, squash=0.3, power=2.5, name="clouds_low")
    for o in C:
        k.tag(o, "clouds")
    k.ground(c1=(0.35, 0.22, 0.13), c2=(0.5, 0.34, 0.2), scale=0.05, bump=0.0, loc=(0, 0, -60))
    k.camera((2.0, 6.0, 9.0), (0.0, 40.0, 24.0), lens=35)
    k.post(mist=(60, 300, (1.0, 0.75, 0.6), 0.3), bloom=0.7, bloom_threshold=0.9, vignette=0.25, saturation=1.05)
