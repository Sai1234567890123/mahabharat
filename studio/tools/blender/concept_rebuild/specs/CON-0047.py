"""CON-0047 Garuda Worm's-Eye Wingspan Reveal: steep upward 28 mm worm's-eye reveal as giant Garuda spreads
golden-bronze wings skyward through shimmering sparks and bright clouds. 2D Anime / Cel-Shaded Sakuga."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Garuda Worm's-Eye Wingspan Reveal"
CHECKLIST = [
    dict(item="Giant Garuda spreading golden-bronze wings skyward", src="description / assets", tags=["garuda"], min=0.07, where="center"),
    dict(item="Bright white-gold clouds backlit behind Garuda", src="description / lighting", tags=["clouds"], min=0.10),
    dict(item="Shimmering golden sparks rising past the wingspan", src="description / assets", tags=["sparks"], min=0.004),
    dict(item="Fortress roof edge at bottom grounding the worm's-eye angle", src="set", tags=["rooftop"], min=0.02, where="bottom"),
    dict(item="Steep upward worm's-eye 28 mm reveal camera", src="camera", cam=dict(lens_max=34, z_max=1.6, pitch_min=25)),
    dict(item="Heavenly white-gold cloud backlight, mythic awe", src="lighting / story", visual=True),
]
TARGET_CELL = (4, 4)
VISUAL = {
    5: "pending: ready for L4 render",
}


def build(k):
    import _agent1 as a1
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=0.0)
    sun_dir = Vector((0.0, 0.9, 0.45)).normalized()
    k.world_sky(
        zenith=(0.28, 0.42, 0.62),
        horizon=(0.98, 0.88, 0.68),
        ground=(0.24, 0.18, 0.16),
        strength=1.0,
        sun_dir=sun_dir,
        sun_color=(1.0, 0.94, 0.78),
        sun_glow=8.0,
        glow_size=0.22,
    )
    k.sun(azimuth=180, elevation=32, color=(1.0, 0.90, 0.68), strength=5.0)

    # Rooftop parapet silhouette at bottom edge
    roof_m = k.mat_noise("worm_roof", (0.12, 0.09, 0.08), (0.20, 0.16, 0.14), scale=3.0, rough=0.85)
    k.tag(k.box("roof_parapet", (20, 4, 1.2), (0, -1.0, 0.3), roof_m), "rooftop")

    # Giant Garuda spreading golden-bronze & crimson wings overhead
    wing_m = k.mat("garuda_bronze_wing", (0.72, 0.36, 0.14), rough=0.35, metal=0.45)
    body_m = k.mat("garuda_crimson_body", (0.65, 0.14, 0.10), rough=0.45)
    gold_m = k.mat("garuda_crown_gold", (0.98, 0.76, 0.24), rough=0.22, metal=0.92)
    garuda = a1.garuda_figure(k, (0.0, 4.5, 7.6), wing_m, body_m, gold_m=gold_m, face=0.0, flap=28.0, bank=(-18, 0, 0))
    k.tag(garuda, "garuda")

    # Bright white-gold backlit clouds
    cl_m = k.mat("heaven_cloud", (0.98, 0.94, 0.86), rough=0.95, emit=(1.0, 0.92, 0.76), emit_strength=0.45)
    for i, (cx, cy, cz, sx) in enumerate(((-9, 14, 12, 7), (9, 14, 12, 7), (-13, 18, 7, 8), (13, 18, 7, 8), (0, 22, 16, 12))):
        c = k.sphere(f"h_cl{i}", 1.0, (cx, cy, cz), cl_m, seg=14, scale=(sx, 4.0, 3.5))
        k.displace(c, 1.2, 2.5, seed=47 + i)
        c.visible_shadow = False
        k.tag(c, "clouds")

    # Shimmering golden sparks rising through the wingspan
    sp = a1.embers(k, (0.0, 3.5, 6.2), (5.5, 2.5, 3.5), n=110, color=(1.0, 0.85, 0.35), strength=16.0, seed=47,
                   name="garuda_sparks", length=(0.12, 0.45), width=(0.025, 0.055), dir=(0.0, 0.1, 1.0))
    k.tag(sp, "sparks")

    k.light("AREA", (0.0, 8.0, 12.0), color=(1.0, 0.94, 0.78), energy=4500, size=6.0, target=(0.0, 4.5, 7.5))
    k.light("AREA", (0.0, -2.5, 2.0), color=(0.95, 0.80, 0.55), energy=500, size=4.0, target=(0.0, 4.5, 7.5))

    k.camera((0.0, -3.5, 1.15), (0.0, 4.5, 7.2), lens=28)
    k.post(mist=(14, 65, (0.98, 0.90, 0.72), 0.35), bloom=0.9, bloom_threshold=0.84, posterize=10, ink=0.9, vignette=0.25)
