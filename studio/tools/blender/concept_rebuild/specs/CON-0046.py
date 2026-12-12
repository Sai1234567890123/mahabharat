"""CON-0046 Himalayan Fort Roof & Banner Vista: high-angle 24 mm panoramic push behind fluttering crimson war-banners
overlooking a tiered Himalayan stone town and golden autumn valley haze. 2D Anime / Cel-Shaded Sakuga."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Himalayan Fort Roof & Banner Vista"
CHECKLIST = [
    dict(item="Himalayan stone fortress tiled roof in the foreground", src="description / assets", tags=["rooftop"], min=0.14, where="bottom"),
    dict(item="Fluttering crimson war-banners along the fort roof", src="description / assets", tags=["banners"], min=0.015),
    dict(item="Tiered stone town & autumn foliage valley below", src="description / lighting", tags=["town"], min=0.10),
    dict(item="Hazy Himalayan mountain peaks across the horizon", src="assets / vfx", tags=["mountains"], min=0.10, where="upper_half"),
    dict(item="Wide 24 mm panoramic push camera", src="camera", cam=dict(lens_max=28)),
    dict(item="Warm late-afternoon golden sunbeams across autumn valley haze", src="lighting / palette", visual=True),
    dict(item="Serene highland majesty, crisp cel-shaded anime look", src="story / style", visual=True),
]
TARGET_CELL = (1, 5)
VISUAL = {
    5: "pending: ready for L4 render",
    6: "pending: ready for L4 render",
}


def build(k):
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=0.0)
    sun_dir = Vector((0.3, 1.0, 0.22)).normalized()
    k.world_sky(
        zenith=(0.24, 0.34, 0.48),
        horizon=(0.95, 0.68, 0.42),
        ground=(0.25, 0.20, 0.16),
        strength=0.95,
        sun_dir=sun_dir,
        sun_color=(1.0, 0.78, 0.46),
        sun_glow=6.0,
        glow_size=0.14,
    )
    k.sun(azimuth=164, elevation=13, color=(1.0, 0.72, 0.40), strength=4.2)
    k.ground(c1=(0.24, 0.18, 0.12), c2=(0.38, 0.26, 0.16), scale=0.4)

    # Foreground dark curved-slate Himalayan fort rooftop & parapet
    roof_m = k.mat_noise("fort_slate", (0.08, 0.08, 0.10), (0.15, 0.14, 0.16), scale=4.0, rough=0.72, bump=0.5)
    parapet_m = k.mat_noise("fort_stone", (0.22, 0.17, 0.14), (0.34, 0.26, 0.20), scale=3.0, rough=0.85, bump=0.5)
    roof_parts = [
        k.box("fort_mass", (26, 8, 12), (0, 0.5, 6.0), parapet_m),
        k.box("roof_slope", (24, 6.5, 0.6), (0, 0.2, 12.1), roof_m, rot=(-16, 0, 0)),
        k.box("roof_ridge", (24, 0.6, 0.5), (0, 3.0, 12.9), roof_m),
    ]
    for i in range(-10, 11):
        roof_parts.append(k.cyl(f"rtile{i}", 0.12, 6.2, (i * 1.1, -2.5, 11.4), roof_m, seg=8, rot=(-74, 0, 0)))
    for o in roof_parts:
        k.tag(o, "rooftop")

    # Fluttering crimson war-banners along the roof ridge
    pole_m = k.mat("banner_pole", (0.14, 0.10, 0.07), rough=0.6)
    crimson = k.mat("crimson_banner", (0.78, 0.08, 0.08), rough=0.55)
    for i, bx in enumerate((-5.2, -1.8, 2.2, 5.6)):
        k.tag(k.cyl(f"bpole{i}", 0.045, 3.6, (bx, 2.8, 12.8), pole_m, seg=8), "banners")
        pts = [(bx, 2.8, 16.2), (bx - 0.55, 3.4, 16.0), (bx - 1.15, 3.9, 15.85), (bx - 1.75, 4.3, 15.65)]
        b = k.ribbon(f"cbanner{i}", pts, [0.85, 0.78, 0.62, 0.18], crimson, up=(0, 0, 1))
        k.tag(b, "banners")

    # Tiered Himalayan stone town & autumn foliage in golden valley haze
    town_m = k.mat_noise("town_stone", (0.28, 0.22, 0.17), (0.44, 0.34, 0.26), scale=2.5, rough=0.82)
    autumn_m = k.mat("autumn_leaf", (0.76, 0.40, 0.14), rough=0.75)
    town = k.city_blocks((0, 36), (36, 20), n=160, h=(2.2, 6.5), m=town_m, seed=46)
    k.tag(town, "town")
    rnd = random.Random(46)
    for i in range(14):
        tx, ty = rnd.uniform(-28, 28), rnd.uniform(16, 48)
        k.tag(k.sphere(f"aut_tree{i}", rnd.uniform(2.0, 3.8), (tx, ty, rnd.uniform(2.0, 4.5)), autumn_m, seg=10, scale=(1.2, 1.2, 0.7)), "town")

    # Distant Himalayan peaks
    mtn_m = k.mat_noise("himalaya_mtn", (0.22, 0.24, 0.32), (0.58, 0.54, 0.52), scale=1.8, rough=0.92, bump=0.7)
    k.tag(k.mountains((0, 95, 0), 160, 46, depth=26, m=mtn_m, seed=46, peaks=11), "mountains")

    k.camera((0.0, -3.5, 14.0), (0.0, 38.0, 6.8), lens=24)
    k.post(mist=(22, 110, (0.88, 0.65, 0.42), 0.48), bloom=0.6, bloom_threshold=0.88, posterize=10, ink=0.85, vignette=0.3)
