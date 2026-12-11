"""REF-0373 Karna on the storm cliff (vertical reel, painted storyboard key): a low-angle full-body hero shot of Karna braced
on a cliff edge, blinding divine solar backlight haloing him from behind, slate storm clouds churning with crimson mist,
a painted lightning bolt splitting the sky. High-contrast chiaroscuro, digital-painting / cel finish."""
TITLE = "Karna braced on the storm cliff against the blinding sun"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Karna full-body hero stance on the cliff", src="start_beats / shot_scale / blender_tasks", tags=["karna"], min=0.03),
    dict(item="Cliff edge under his feet", src="middle_beats", tags=["cliff"], min=0.1, where="lower_third"),
    dict(item="Blinding solar backlight halo", src="lighting / vfx", tags=["sun_halo"], min=0.015),
    dict(item="Painted lightning bolt", src="lighting / vfx", tags=["lightning"], min=0.002),
    dict(item="Slate storm clouds with crimson mist", src="palette / vfx", tags=["storm"], min=0.12),
    dict(item="Heroic low angle", src="camera_angle", cam=dict(z_max=1.5, pitch_min=5)),
    dict(item="High-contrast chiaroscuro: slate storm, crimson, burnished solar gold, deep black", src="lighting / palette", visual=True),
    dict(item="Epic, mythic hero-worship tone in a painted / cel finish", src="atmosphere / art_style", visual=True),
]
VISUAL = {6: "partial: blinding solar backlight halo behind Karna, crimson mist glow low, black cliff and deep shadows; the cloud fill light overshot so the storm masses read as puffy lavender-grey cumulus rather than menacing slate",
          7: "partial: heroic low-angle braced stance with ink outlines and cel bands, painted lightning bolt at left; the halo ring reads a little like a wheel and the cliff edge is a flat ledge (Karna is lit but not a clean silhouette)"}


def build(k):
    from mathutils import Vector
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.1, 0.11, 0.14), horizon=(0.35, 0.12, 0.08), ground=(0.02, 0.02, 0.02), strength=1.0)
    k.sun(azimuth=180, elevation=20, color=(1.0, 0.8, 0.45), strength=6.0, angle=1.0)
    rock = k.mat_noise("cliff_rock", (0.06, 0.06, 0.07), (0.16, 0.15, 0.16), scale=1.5, rough=0.9, bump=0.8)
    cl = k.box("cliff_top", (6, 5, 20), (0.3, 1.0, -10), rock, rot=(0, 0, 8))
    k.tag(cl, "cliff")
    for i, (x, y, sz) in enumerate(((-2.2, -1.2, 1.2), (2.4, -1.0, 0.9), (1.2, -1.6, 0.6))):
        k.tag(k.box(f"cliff_rock{i}", (sz * 1.5, sz, sz), (x, y, sz * 0.3), rock, rot=(8 * i, 12, 30 * i)), "cliff")
    ka = k.hero("karna", (0, 0.5, 0), face=-15, pose_name="braced")
    A.slim(ka, 1)
    hd = A.bone_world(ka, "head")
    # blinding sun behind him, slightly above the head
    sc = (0.3, 30, hd.z + 5)
    s = k.sphere("sun_core", 2.2, sc, k.emission("sun_core_m", (1.0, 0.92, 0.7), 20), seg=24)
    k.tag(s, "sun_halo")
    h = k.halo(sc, 6.5, color=(1.0, 0.7, 0.25), strength=8, face_to=(0, -4, 0.5), rings=3, rays=16, name="sun_halo_rays")
    k.tag(h, "sun_halo")
    # storm clouds: slate masses left/right/top with crimson mist underlights
    slate = k.mat("storm_slate", (0.22, 0.24, 0.3), 0.9)
    crim = k.mat("crimson_mist", (0.45, 0.04, 0.04), 0.9)
    C = [A.blobs(k, "storm_l", (-16, 40, 14), (10, 5, 8), 16, (4, 8), slate, seed=1),
         A.blobs(k, "storm_r", (17, 42, 18), (10, 5, 8), 16, (4, 8), slate, seed=2),
         A.blobs(k, "storm_top", (0, 45, 34), (22, 6, 6), 16, (5, 9), slate, seed=3),
         A.blobs(k, "mist_low", (0, 35, 2), (24, 5, 3), 14, (3, 6), crim, seed=4)]
    for o in C:
        k.tag(o, "storm")
    k.light("AREA", (0, 30, -4), (1.0, 0.1, 0.05), 20000, 20, target=(0, 40, 15))
    k.light("AREA", (0, 5, 35), (0.55, 0.62, 0.8), 60000, 30, target=(0, 40, 22))
    bm = k.emission("bolt_m", (0.85, 0.9, 1.0), 25)
    b = A.bolt(k, (-11, 30, 30), (-6.5, 29, 9), 9, 1.2, bm, 5, "lightning", w=0.35)
    k.tag(b, "lightning")
    k.light("SPOT", (-3, -3, 1.5), (0.6, 0.7, 1.0), 300, 0.5, target=tuple(hd), spot=30)     # cold storm rim on his face
    cam = (0.35, -3.3, 0.35)
    k.camera(cam, (0.1, 2, hd.z + 0.6), lens=24)
    k.post(bloom=0.9, bloom_threshold=0.85, posterize=10, ink=0.7, contrast=15, vignette=0.4, saturation=1.1)
