"""REF-0054 Kurukshetra trailer climax: Krishna in saffron-gold pitambara hovers above the kneeling armies, a blinding
warm radial aura and volumetric beams erupting behind him from a stormy amber sky; vermilion war flags flutter through
the frame, golden dust motes swirl. Wide heroic low angle. Dusty ochre / bronze / vermilion / saffron-gold."""
import math
TITLE = "Divine gold eruption: Krishna above the kneeling armies"
TARGET_CELL = (7, 4)
CHECKLIST = [
    dict(item="Krishna in saffron-gold silk, centred above the army", src="middle_beats / end_beats", tags=["krishna"], min=0.03, where="center"),
    dict(item="Blinding warm radial aura / halo behind Krishna", src="lighting / vfx_elements", tags=["aura"], min=0.08),
    dict(item="Kneeling / prostrating armies below", src="middle_beats / end_beats", tags=["army"], min=0.04, where="lower_third"),
    dict(item="Vermilion war flags fluttering", src="end_beats / palette", tags=["flags"], min=0.01),
    dict(item="Volumetric light beams and golden dust motes", src="end_beats / vfx_elements", tags=["beams"], min=0.03),
    dict(item="Wide heroic low angle", src="camera_angle", cam=dict(z_max=2.0, pitch_min=3)),
    dict(item="Stormy overcast amber sky into blinding warm radial backlight", src="lighting", visual=True),
    dict(item="Dusty ochre, bronze-brown, vermilion, saffron-gold, white-gold highlights", src="palette", visual=True),
]
VISUAL = {
    6: 'pass: amber sky with dark cloud masses opening into a blinding radial gold backlight behind Krishna',
    7: 'pass: ochre ground, bronze-brown silhouettes, vermilion banners, saffron-gold and white-gold rays',
}


def build(k):
    import sys, pathlib, random
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _s3 as S
    from mathutils import Vector
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.07, 0.03), horizon=(0.55, 0.32, 0.12), ground=(0.2, 0.12, 0.05), strength=1.0)
    k.ground(c1=(0.25, 0.15, 0.07), c2=(0.45, 0.3, 0.15), scale=0.6)
    cam = (0, -10, 1.0)
    # storm clouds (solid dark-bronze blobs) high behind
    cm = k.mat_noise("cloud", (0.12, 0.07, 0.03), (0.35, 0.2, 0.08), scale=0.4, rough=1.0, bump=0.4)
    rnd = random.Random(5)
    for i in range(18):
        k.tag(k.sphere(f"cl{i}", rnd.uniform(4, 8), (rnd.uniform(-30, 30), rnd.uniform(40, 55), rnd.uniform(14, 30)), cm, seg=16,
                       scale=(1.6, 0.6, 0.7)), "clouds")
    kr = k.hero("krishna", (0, 0, 1.6), 0, "levitate", scale=1.8)
    gold = k.mat("pitambara", (1.0, 0.62, 0.08), rough=0.4, emit=(1.0, 0.6, 0.1), emit_strength=0.4)
    k.tag(k.cyl("dhoti_flare", 0.8, 1.8, (0, 0, 1.3), gold, seg=16, r2=0.35), "krishna")
    halo = k.halo((0, 1.5, 4.4), 3.0, (1.0, 0.75, 0.3), 7.0, face_to=cam, rings=2, rays=24)
    k.tag(halo, "aura")
    k.tag(S.haze(k, "aura_core", (0, 3, 3.6), 9, 9, cam, (1.0, 0.62, 0.22), 1.0, 1.6), "aura")
    rays = k.light_rays((0, 2, 3.8), (0, -4, 8), n=12, length=22, spread=35, width=(0.1, 0.6), color=(1.0, 0.8, 0.4),
                        strength=0.5, seed=2)
    S.tag_all(k, rays, "beams")
    k.tag(S.embers(k, (0, -2, 2.5), (5, 4, 2.5), n=250, color=(1.0, 0.75, 0.3), strength=12, seed=3), "beams")
    k.light("POINT", (0, 2.5, 3.6), color=(1.0, 0.75, 0.35), energy=8000, size=2)
    k.light("AREA", (1, -5, 4), color=(1.0, 0.8, 0.55), energy=800, size=3, target=(0, 0, 3))
    # kneeling armies: rows of primitive kneelers with raised hands (silhouettes against the glow)
    sil = k.mat("army", (0.06, 0.035, 0.02), rough=0.9)
    rows = []
    for r_ in range(4):
        y = -6.5 + r_ * 1.8
        rows.append(S.crowd(k, -4 - r_ * 1.5, 4 + r_ * 1.5, y - 0.5, y + 0.5, 7 + r_ * 3, sil, seed=r_, arms="up", h=(1.05, 1.25),
                            name=f"army{r_}"))
    S.tag_all(k, rows, "army")
    # vermilion flags
    red = k.mat("flagred", (0.8, 0.06, 0.02), rough=0.7)
    pole = k.mat("pole", (0.1, 0.06, 0.03), 0.8)
    for i, (x, y) in enumerate(((-2.6, -6), (2.4, -5), (-4.0, -2.5), (4.0, -2), (-3.5, 2), (3.5, 2.5))):
        S.tag_all(k, S.flag(k, (x, y, 0), h=5.5, w=2.0, fh=1.1, m_pole=pole, m_cloth=red, face=rnd.uniform(-30, 30), seed=i,
                            name=f"flag{i}"), "flags")
    k.camera(cam, (0, 0, 3.3), lens=28)
    k.post(mist=(15, 80, (0.75, 0.5, 0.25), 0.35), bloom=0.8, bloom_threshold=1.0, kuwahara=4, contrast=10, saturation=1.15,
           vignette=0.4)
