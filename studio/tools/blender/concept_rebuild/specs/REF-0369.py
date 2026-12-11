"""REF-0369 Sudarshana hero shot (vertical reel, mythic painterly look): an upward low-angle full-figure painting of
Krishna on the dusty Kurukshetra field, right hand raised with the blazing Sudarshana Chakra spinning above it, a giant
golden solar halo and fire-orange sky behind him, dust and embers, slow push-in feel; painterly chiaroscuro."""
import math
TITLE = "Krishna raises the spinning Sudarshana Chakra against the solar halo"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Krishna full-figure hero pose, chakra hand raised", src="end_beats / blender_tasks", tags=["krishna"], min=0.05, where="center"),
    dict(item="Spinning Sudarshana Chakra energy above his hand", src="vfx_elements", tags=["chakra"], min=0.01),
    dict(item="Giant solar halo / blazing backlight behind him", src="vfx_elements / lighting", tags=["halo"], min=0.04),
    dict(item="Dusty battlefield ground and far armies under him", src="shot_scale / atmosphere", tags=["field"], min=0.08),
    dict(item="Towering upward low-angle hero shot", src="camera_angle", cam=dict(z_max=1.2, pitch_min=8)),
    dict(item="High-drama chiaroscuro: blazing golden backlight, figure in rim-lit shadow", src="lighting", visual=True),
    dict(item="Palette: fiery orange-gold, scorched bronze, dusty sepia, blinding solar white, cyan accent", src="palette", visual=True),
    dict(item="Painterly concept-art brushwork", src="art_style", visual=True),
]
VISUAL = {5: "partial: blazing golden backlight and solar halo behind him, but the frame is washed-out sepia overall and Krishna is front-lit rather than a deep rim-lit shadow",
          6: "partial: orange-gold, bronze, dusty sepia, solar white and a cyan-white chakra core read; crimson accents are weak",
          7: "partial: kuwahara softens it toward a painting, but it reads more as soft 3D than expressive brushwork"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    def chakra_raise(h):
        from moves import arm, DOWN
        arm(h, "R", (0.35, -0.2, 0.9), (0.2, -0.2, 0.96), (0.1, -0.2, 0.97))
        arm(h, "L", (0.6, -0.3, -0.75), (0.5, -0.5, -0.7), (0.4, -0.6, -0.7))
        h.fingers("R", 85, point=True)
        h.turn("head", "X", -10)
    k.POSES["chakra_raise"] = chakra_raise

    k.render_setup(samples=20, style="painterly", exposure=-1.4)
    k.world_sky(zenith=(0.35, 0.12, 0.04), horizon=(1.0, 0.55, 0.15), ground=(0.3, 0.16, 0.06), strength=1.3,
                sun_dir=(0, 1, 0.35), sun_color=(1.0, 0.85, 0.5), sun_glow=5.0, glow_size=0.3)
    k.sun(azimuth=180, elevation=25, color=(1.0, 0.7, 0.35), strength=3.0, angle=3.0)
    k.ground(400, c1=(0.3, 0.2, 0.1), c2=(0.45, 0.32, 0.17), scale=0.5)
    gnd = k.plane("field_near", 30, 30, (0, 8, 0.02), k.mat_noise("dust_field", (0.28, 0.18, 0.09), (0.5, 0.35, 0.18), scale=1.5, rough=0.95, bump=0.6))
    k.tag(gnd, "field")
    rock = k.mat_noise("rock", (0.12, 0.08, 0.05), (0.3, 0.2, 0.12), scale=3, rough=0.9, bump=0.7)
    for i, (x, y, r) in enumerate(((-2.2, 2.5, 0.8), (2.4, 3.2, 1.0), (-1.0, -0.6, 0.5), (1.5, -0.3, 0.45))):
        k.tag(k.sphere(f"rock{i}", r, (x, y, 0), rock, seg=8, scale=(1.4, 1.0, 0.6), smooth=False), "field")
    sil = k.silhouette_mat("army_sil", (0.12, 0.05, 0.02))
    k.soldier_line(-30, 30, 45, 40, kind="krk_kaurava_soldier", m=sil, seed=3, tag_name="field")
    k.tag(k.kit("krk_rank_chariot", (-9, 30, 0), 150, m=sil), "field")
    k.tag(k.mountains((0, 300, -4), 900, 40, m=k.mat("ridge", (0.45, 0.2, 0.07), 0.9), seed=2), "field")
    # Krishna
    kr = k.hero("krishna", (0, 1.2, 0), 10, "chakra_raise")
    A.slim(kr, 1)
    hp = A.hand(kr, "R")
    cam = (0.25, -1.5, 0.5)
    # Sudarshana: spinning toothed ring of light hovering above his finger
    c = (hp.x, hp.y, hp.z + 0.45)
    cm = k.emission("chakra_m", (1.0, 0.85, 0.45), 18)
    ch = [k.torus("chakra_ring", 0.36, 0.035, c, cm, rot=(90, 0, 0), seg=48, minor=6)]
    for i in range(16):
        a = 2 * math.pi * i / 16
        ch.append(k.cyl(f"tooth{i}", 0.03, 0.16, (c[0] + math.cos(a) * 0.37, c[1], c[2] + math.sin(a) * 0.37), cm, seg=4, r2=0.0,
                        rot=(0, 90 - math.degrees(a), 0), smooth=False))
    chakra = k.join(ch, "sudarshana")
    k.tag(chakra, "chakra")
    k.tag(k.halo(c, 0.3, (0.5, 0.95, 1.0), 14, face_to=cam, rings=2, rays=16, name="chakra_glow"), "chakra")
    k.light("POINT", c, (1.0, 0.8, 0.4), 120, 0.2)
    # giant solar halo behind him
    sun = k.sphere("solar_halo", 14, (2, 70, 22), k.emission("solar_m", (1.0, 0.9, 0.65), 6.0), seg=32)
    k.tag(sun, "halo")
    k.tag(k.halo((2, 69, 22), 18, (1.0, 0.7, 0.3), 4, face_to=cam, rings=2, rays=24, name="solar_rays"), "halo")
    # rim lights from behind, faint bronze fill
    k.light("AREA", (1.5, 4.0, 3.0), (1.0, 0.7, 0.35), 900, 2.0, target=(0, 1.2, 1.4))
    k.light("AREA", (-1.5, 4.0, 2.0), (1.0, 0.6, 0.3), 500, 2.0, target=(0, 1.2, 1.4))
    k.light("AREA", (1.5, -3.0, 1.0), (0.8, 0.5, 0.3), 20, 2.0, target=(0, 1.2, 1.2))
    k.motes((0, 3, 2), (5, 4, 2.5), 100, (0.01, 0.03), (1.0, 0.7, 0.3), 8.0, seed=4, name="embers")
    k.camera(cam, (0.0, 3.0, 2.1), lens=22)
    k.post(mist=(30, 300, (0.9, 0.5, 0.2), 0.4), bloom=0.7, bloom_threshold=0.9, kuwahara=5, contrast=10, saturation=1.15, vignette=0.3)
