"""CON-0137 Opening credits / Dashavatara or cosmic lineage 2.5D parallax montage technique. Stylized painterly
2.5D multi-plane cosmic tapestry: Krishna in foreground mudra, Kalki on white steed on mid-plane, warm saffron halo,
electric-blue & cosmic violet/magenta nebula clouds, and floating golden stardust motes."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Dashavatara Cosmic Tapestry 2.5D Parallax Montage"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Krishna in devotional mudra on foreground cosmic plane", src="original_shot_description", tags=["krishna"], min=0.04),
    dict(item="Kalki avatar riding white steed on secondary parallax plane", src="original_shot_description / required_assets", tags=["kalki"], min=0.03),
    dict(item="Warm saffron-gold divine halo behind Krishna", src="lighting_plan", tags=["halo"], min=0.025),
    dict(item="Cosmic violet, magenta, and electric-blue nebula clouds", src="lighting_plan / style", tags=["nebula"], min=0.06),
    dict(item="Floating golden stardust motes and cosmic depth particles", src="style vfx_elements", tags=["stars"], min=0.002),
    dict(item="Tilted cosmic 2.5D parallax camera fly-through angle", src="camera_plan / style", cam=dict(lens_max=40, z_max=2.0)),
    dict(item="Ethereal cosmic violet/magenta nebula glow vs warm saffron-gold and electric-blue rim", src="lighting_plan / palette", visual=True),
]
VISUAL = {
    6: 'partial: violet-magenta and electric-blue nebula masses with a saffron-gold halo behind Krishna and a blue-white one behind Kalki read well; the ground is a pale grey floor and there is little blue rim on the figures',
}


def build(k):
    import _agent2 as A

    k.render_setup(samples=20, style="painterly", exposure=0.05)
    k.world_sky(zenith=(0.04, 0.02, 0.14), horizon=(0.32, 0.08, 0.42), ground=(0.02, 0.015, 0.08), strength=1.1,
                sun_dir=(0.2, 1.0, 0.25), sun_color=(1.0, 0.55, 0.22), sun_glow=2.4, glow_size=0.22, stars=0.75)
    k.sun(azimuth=155, elevation=25, color=(0.45, 0.72, 1.0), strength=3.8, angle=4.0)

    k.ground(size=250, c1=(0.02, 0.015, 0.07), c2=(0.06, 0.03, 0.16), scale=0.45, rough=0.7, bump=0.25)

    # Plane 1 (foreground): Krishna in devotional mudra + saffron divine halo
    k.hero("krishna", (-0.85, -0.6, 0.0), face=14, pose_name="mudra", scale=1.0, tag_name="krishna")
    cam = (0.1, -4.8, 1.28)
    hl = k.halo((-0.85, 0.05, 1.48), 0.85, color=(1.0, 0.62, 0.14), strength=10, face_to=cam, rings=2, rays=14, name="saffron_halo")
    k.tag(hl, "halo")

    # Plane 2 (mid-ground parallax layer): White war horse + golden-armored Kalki rider + cyan halo
    white_st = k.mat("kalki_horse", (0.94, 0.94, 0.98), rough=0.35, emit=(0.4, 0.75, 1.0), emit_strength=0.35)
    gold_r = k.mat("kalki_armor", (0.96, 0.7, 0.18), rough=0.25, metal=0.9)
    KL = [
        k.kit("krk_horse_white", (1.65, 3.2, 0.05), face=-32, scale=1.12, m=white_st),
        k.kit("krk_pandava_archer", (1.7, 3.3, 1.15), face=-32, scale=0.92, m=gold_r),
        k.halo((1.7, 3.8, 2.2), 0.95, color=(0.25, 0.82, 1.0), strength=9, face_to=cam, rings=2, rays=10, name="kalki_halo"),
    ]
    for o in KL:
        k.tag(o, "kalki")

    # Cosmic violet, magenta & electric-blue nebula cloud layers
    nb1 = A.solid_clouds((-3.2, 8.0, 3.5), (4.5, 2.5, 2.2), n=9, r=(1.6, 3.2), c1=(0.24, 0.06, 0.42),
                         c2=(0.68, 0.14, 0.56), seed=1, emit=0.65, name="nebula_mag")
    nb2 = A.solid_clouds((3.5, 10.0, 4.0), (5.0, 2.5, 2.2), n=9, r=(1.8, 3.4), c1=(0.08, 0.16, 0.52),
                         c2=(0.18, 0.56, 0.92), seed=2, emit=0.65, name="nebula_blue")
    for o in (nb1, nb2):
        k.tag(o, "nebula")

    # Floating stardust motes
    st = k.motes((0.2, 2.5, 1.8), (4.8, 4.0, 2.4), n=220, r=(0.01, 0.028), color=(1.0, 0.84, 0.4), strength=16, seed=137, name="stardust")
    k.tag(st, "stars")

    k.light("POINT", (-0.8, -0.2, 1.5), color=(1.0, 0.62, 0.15), energy=220, size=0.4)
    k.light("SPOT", (2.5, 1.0, 3.5), color=(0.22, 0.72, 1.0), energy=650, size=0.5, target=(-0.8, -0.5, 1.3), spot=45)

    k.camera(cam, (0.35, 1.8, 1.55), lens=32, roll=5)
    k.post(mist=(12, 80, (0.16, 0.08, 0.32), 0.38), bloom=0.75, kuwahara=4, contrast=10, saturation=1.18, vignette=0.22)
