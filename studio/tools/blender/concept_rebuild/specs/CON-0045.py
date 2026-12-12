"""CON-0045 City-Over-Mist Establish Push: high-altitude overcast push sweeping over sprawling stepwells, temple spires,
and morning river haze. 3D Lookdev."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "City-Over-Mist Establish Push"
CHECKLIST = [
    dict(item="Sprawling sandstone city blocks across the valley", src="description / assets", tags=["city"], min=0.14),
    dict(item="Monumental recessed stepwell inside the city fabric", src="description", tags=["stepwell"], min=0.015),
    dict(item="Temple spires rising above the misty city blocks", src="description", tags=["spires"], min=0.025),
    dict(item="Winding morning river cutting through the city", src="description", tags=["river"], min=0.02),
    dict(item="Aerial warrior soaring over the mist-layered city", src="animation", tags=["flyer"], min=0.01, where="center"),
    dict(item="Exponential-style morning mist depth tiers", src="lighting / assets", tags=["haze"], min=0.06),
    dict(item="Smooth high-altitude forward drone push camera", src="camera", cam=dict(lens_max=34, z_min=14.0, pitch_max=-8)),
]
TARGET_CELL = (9, 5)
VISUAL = {}


def aerial_glide(h):
    """High-altitude horizontal forward flight gripping golden Gada."""
    import moves
    h.turn("torso", "X", 74)
    h.turn("head", "X", -58)
    moves.arm(h, "R", (0.25, -0.35, -0.85), (0.15, -0.55, -0.75), (0.1, -0.6, -0.7))
    moves.arm(h, "L", (0.45, -0.25, -0.75), (0.35, -0.45, -0.65), (0.3, -0.5, -0.6))
    h.fingers("R", 80); h.fingers("L", 25)


def build(k):
    k.POSES["aerial_glide"] = aerial_glide
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.24, 0.30, 0.38), horizon=(0.72, 0.72, 0.68), ground=(0.20, 0.22, 0.24), strength=0.95)
    k.sun(azimuth=150, elevation=24, color=(0.95, 0.90, 0.80), strength=2.8)
    k.ground(c1=(0.18, 0.16, 0.14), c2=(0.28, 0.24, 0.20), scale=0.4)

    # Winding morning river cutting through the city
    river_m = k.mat("morning_river", (0.14, 0.22, 0.26), rough=0.08, spec=0.9)
    riv = k.ribbon("city_river", [(14, 0, 0.15), (8, 22, 0.15), (12, 46, 0.15), (4, 72, 0.15), (-4, 95, 0.15)],
                   [7, 8, 9, 10, 11], river_m, up=(0, 0, 1))
    k.tag(riv, "river")

    # Sprawling sandstone city blocks avoiding stepwell and river corridor
    sand = k.mat_noise("city_sand", (0.34, 0.26, 0.18), (0.50, 0.38, 0.26), scale=2.5, rough=0.82, bump=0.45)
    city = k.city_blocks((0, 44), (42, 34), n=220, h=(2.8, 8.5), m=sand, seed=45,
                         avoid=[(-10, 26, 11), (10, 26, 9), (8, 44, 10), (0, 56, 11)])
    k.tag(city, "city")

    # Monumental stepwell & temple spires
    sw = k.stepwell((-10.0, 26.0, 0.2), size=14.0, depth=6.0, steps=8, m=sand, name="city_stepwell")
    k.tag(sw, "stepwell")
    for i, (sx, sy, sh, sr) in enumerate(((-14, 42, 18, 3.2), (0, 52, 22, 3.8), (18, 38, 16, 3.0), (-24, 58, 19, 3.4), (20, 62, 20, 3.5))):
        k.tag(k.spire((sx, sy, 0.0), h=sh, r=sr, m=sand, name=f"city_spire{i}"), "spires")

    # Aerial hero sweeping over the city
    k.hero("karna", (0.0, 3.5, 16.0), face=180, pose_name="aerial_glide", tag_name="flyer")
    gold_m = k.mat("flyer_gada_gold", (0.96, 0.72, 0.24), rough=0.22, metal=0.92)
    k.tag(k.cyl("fly_gada", 0.032, 1.0, (-0.35, 3.45, 15.75), gold_m, seg=10, rot=(82, 0, 0)), "flyer")

    # Morning river haze depth tiers
    haze_m = k.glow_falloff("morning_haze", (0.76, 0.78, 0.80), 0.75, 1.8)
    for i, (hx, hy, hz, sx) in enumerate(((-12, 28, 3.5, 22), (14, 42, 4.5, 24), (0, 62, 6.0, 36))):
        c = k.sphere(f"city_haze{i}", 1.0, (hx, hy, hz), haze_m, seg=14, scale=(sx, 8.0, 3.5))
        c.visible_shadow = False
        k.tag(c, "haze")

    k.camera((0.0, -5.5, 18.8), (0.0, 40.0, 6.2), lens=28)
    k.post(mist=(18, 120, (0.72, 0.74, 0.76), 0.60), bloom=0.5, bloom_threshold=0.9, vignette=0.25)
