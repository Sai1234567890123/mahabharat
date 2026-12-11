"""CON-0323 Kurukshetra intro-trailer climax frame: low-angle reveal of Krishna in saffron-gold pitambara with a blinding
warm radial halo behind him, the war chariot and its team beside him, vermilion war banners billowing, army silhouettes
across a dusty plain under a stormy amber-bronze sky, golden dust motes (painted semi-real concept-art look)."""
import math
TITLE = "Krishna's low-angle divine reveal over the Kurukshetra lines"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Krishna low-angle reveal, centre frame", src="story / camera", tags=["krishna"], min=0.05, where="center"),
    dict(item="Blinding warm radial halo / aura behind Krishna", src="lighting / vfx", tags=["halo"], min=0.03),
    dict(item="Hero war chariot and horse team beside him", src="description / assets", tags=["chariot"], min=0.03),
    dict(item="Billowing vermilion-crimson war banners", src="description / vfx", tags=["banners"], min=0.01),
    dict(item="Background army silhouettes across the dusty field", src="assets", tags=["army"], min=0.005),
    dict(item="Low camera looking up at the hero", src="camera", cam=dict(z_max=1.2, pitch_min=2)),
    dict(item="Stormy overcast amber sky breaking into warm radial backlight", src="lighting", visual=True),
    dict(item="Palette: dusty ochre, bronze-brown storm, vermilion flags, saffron-gold silk, white-gold glow", src="palette", visual=True),
]
VISUAL = {6: "partial: warm radial halo blazes behind Krishna and rims him; the sky is an amber haze but lacks distinct storm clouds",
          7: "pass: dusty ochre field, vermilion/saffron flags, saffron-gold silk, white-gold halo, bronze-brown army silhouettes; the horse team sits off frame left (only the chariot reads)"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    A.register_poses(k); A.register_poses2(k)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    cam = (0.35, -3.2, 0.5)
    k.world_sky(zenith=(0.07, 0.045, 0.03), horizon=(0.6, 0.36, 0.16), ground=(0.3, 0.2, 0.1), strength=0.6,
                sun_dir=(0, 1, 0.25), sun_color=(1.0, 0.75, 0.4), sun_glow=1.5, glow_size=0.2)
    k.sun(azimuth=170, elevation=18, color=(1.0, 0.72, 0.4), strength=3.0, angle=2.0)
    k.ground(400, c1=(0.36, 0.25, 0.14), c2=(0.5, 0.36, 0.2), scale=0.5)
    # Krishna, the halo, rims
    kr = k.hero("krishna", (0, 0, 0), 0, "counsel")
    A.slim(kr, 1)
    h = k.halo((0, 1.1, 1.8), 1.25, (1.0, 0.78, 0.4), 5.0, face_to=cam, rings=2, rays=16)
    k.tag(h, "halo")
    k.light("AREA", (0, 2.0, 2.5), (1.0, 0.8, 0.5), 900, 2.0, target=(0, 0, 1.4))
    k.light("AREA", (2.5, -3.5, 1.5), (1.0, 0.85, 0.65), 220, 3.0, target=(0, 0, 1.2))
    # chariot + team on his right, in three-quarter
    ch = k.kit("krk_arjuna_chariot", (-3.0, 5.5, 0), -70)
    k.tag(ch, "chariot")
    tm = k.kit("krk_horse_team", (-6.8, 4.1, 0), -70)
    k.tag(tm, "chariot")
    # vermilion banners on poles
    red = A.stripe_mat("flag_m", (0.75, 0.08, 0.02), (0.95, 0.45, 0.05), n=1.5, axis="X", lo=-0.6, hi=0.6)
    pole = k.mat("pole", (0.2, 0.12, 0.06), 0.6)
    for i, (x, y, hh) in enumerate(((3.4, 4.0, 7.0), (-6.0, 9.0, 8.0), (6.5, 14.0, 7.5), (-1.5, 18, 8))):
        k.tag(k.cyl(f"pole{i}", 0.05, hh, (x, y, 0), pole), "banners")
        f = A.drape(k, f"flag{i}", 2.2, 1.3, (x + 1.1, y, hh - 1.4), 15 * (i % 2) - 5, red, folds=3, depth=0.18)
        k.tag(f, "banners")
    # army silhouettes across the plain, both sides
    sil = k.silhouette_mat("army_sil", (0.12, 0.07, 0.04))
    k.soldier_line(-30, 30, 28, 40, "krk_pandava_archer", m=sil, seed=1, tag_name="army")
    k.soldier_line(-35, 35, 40, 50, "krk_kaurava_soldier", m=sil, seed=2, tag_name="army")
    for i, x in enumerate((-18, 12, 24)):
        k.tag(k.kit("krk_war_elephant", (x, 45, 0), 10, m=sil), "army")
    k.motes((0, 3, 2.5), (6, 5, 2.5), 200, (0.01, 0.03), (1.0, 0.8, 0.4), 8.0, seed=4)
    k.camera(cam, (-0.1, 1.0, 1.75), lens=28)
    k.post(mist=(12, 80, (0.55, 0.36, 0.18), 0.5), bloom=0.45, bloom_threshold=1.0, kuwahara=5, contrast=10,
           saturation=1.1, vignette=0.3, tint=(1.0, 0.85, 0.6, 0.12))
