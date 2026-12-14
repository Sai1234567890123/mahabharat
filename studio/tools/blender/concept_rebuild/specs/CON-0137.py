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


def lotus(k, loc, r, m, n=12, name="lotus"):
    """flat lotus seat: two rings of petals (squashed spheres) around a seed pod"""
    import math as _m
    P = [k.cyl(name + "_pod", r * 0.45, r * 0.18, loc, m, seg=20)]
    for ring, (rr, sc, tilt) in enumerate(((r * 0.7, 1.0, 0.18), (r * 0.5, 0.75, 0.3))):
        for j in range(n):
            a = 2 * _m.pi * (j + 0.5 * ring) / n
            P.append(k.sphere(f"{name}_petal{ring}_{j}", r * 0.32 * sc,
                              (loc[0] + _m.cos(a) * rr, loc[1] + _m.sin(a) * rr, loc[2] + r * tilt * 0.4), m, seg=10,
                              scale=(1.0, 0.45, 0.35)))
            P[-1].rotation_euler = (0, 0, a + _m.pi / 2)
    return P


def build(k):
    import _agent2 as A
    import _agent4 as a4

    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.012, 0.006, 0.05), horizon=(0.12, 0.03, 0.18), ground=(0.01, 0.005, 0.04), strength=1.0,
                stars=1.0)
    k.sun(azimuth=155, elevation=25, color=(0.35, 0.65, 1.0), strength=2.5, angle=4.0)  # electric-blue rim from behind
    cam = (0.1, -4.8, 1.28)

    # plane 1 (foreground): blue-skinned Krishna in mudra on a floating lotus, flame-tipped saffron prabhavali behind him
    lotus_m = k.mat("lotus_m", (0.95, 0.42, 0.5), rough=0.5, emit=(0.9, 0.3, 0.45), emit_strength=0.25)
    for o in lotus(k, (-0.85, -0.6, -0.12), 0.85, lotus_m, name="krishna_lotus"):
        k.tag(o, "krishna")
    h = k.hero("krishna", (-0.85, -0.6, 0.0), face=14, pose_name="mudra", scale=1.0, tag_name="krishna")
    A.tint_hero(h, (0.12, 0.3, 0.85), fac=0.45, blend="COLOR")
    for o in a4.ring_halo(k, (-0.85, 0.0, 1.55), cam, radii=((0.82, 0.05), (0.95, 0.025), (0.62, 0.015)),
                          color=(1.0, 0.6, 0.12), strength=2.4, rays=30, ray_r=1.0, ray_len=(0.32, 0.2), ray_w=0.07,
                          name="saffron_prabha"):
        k.tag(o, "halo")

    # plane 2 (mid): Kalki on the white horse riding a cloud bank, thin cyan aura rings
    white_st = k.mat("kalki_horse", (0.9, 0.92, 0.98), rough=0.4, emit=(0.4, 0.7, 1.0), emit_strength=0.15)
    gold_r = k.mat("kalki_armor", (0.9, 0.62, 0.16), rough=0.3, metal=0.9)
    KL = [k.kit("krk_horse_white", (1.65, 3.2, 0.05), face=-32, scale=1.12, m=white_st),
          k.kit("krk_pandava_archer", (1.7, 3.3, 1.15), face=-32, scale=0.92, m=gold_r)]
    KL += a4.ring_halo(k, (1.7, 3.8, 2.4), cam, radii=((0.9, 0.04), (1.05, 0.02)), color=(0.3, 0.85, 1.0), strength=2.0,
                       rays=0, name="kalki_aura")
    for o in KL:
        k.tag(o, "kalki")

    # plane 3 (far): Buddha seated in meditation on a lotus, gold, with a faint ring
    gold_skin = k.mat("buddha_gold", (0.85, 0.55, 0.18), rough=0.35, metal=0.6)
    robe = k.mat("buddha_robe", (0.85, 0.32, 0.06), rough=0.7)
    k.tag(a4.sage(k, (-2.7, 4.6, 2.3), face=10, seated=True, skin=gold_skin, cloth=robe, beard=False, look_up=0,
                  scale=1.2, name="buddha"), "krishna")
    for o in lotus(k, (-2.7, 4.6, 2.15), 0.8, lotus_m, name="buddha_lotus"):
        k.tag(o, "krishna")
    a4.ring_halo(k, (-2.7, 4.75, 3.75), cam, radii=((0.5, 0.03),), color=(1.0, 0.8, 0.4), strength=1.8, rays=0,
                 name="buddha_ring")

    # nebula masses on every side (and below: no floor, the figures float in the cosmos)
    nb = [A.solid_clouds((-3.2, 8.0, 3.5), (4.5, 2.5, 2.2), n=9, r=(1.6, 3.2), c1=(0.22, 0.05, 0.38),
                         c2=(0.62, 0.12, 0.5), seed=1, emit=0.55, name="nebula_mag"),
          A.solid_clouds((3.5, 10.0, 4.0), (5.0, 2.5, 2.2), n=9, r=(1.8, 3.4), c1=(0.06, 0.12, 0.45),
                         c2=(0.15, 0.48, 0.85), seed=2, emit=0.55, name="nebula_blue"),
          A.solid_clouds((1.5, 5.0, -2.2), (7.0, 3.0, 1.0), n=10, r=(1.6, 3.0), c1=(0.10, 0.04, 0.30),
                         c2=(0.35, 0.10, 0.55), seed=3, emit=0.45, name="nebula_low")]
    for o in nb:
        k.tag(o, "nebula")

    st = k.motes((0.2, 2.5, 1.8), (4.8, 4.0, 2.4), n=200, r=(0.008, 0.022), color=(1.0, 0.84, 0.45), strength=8, seed=137,
                 name="stardust")
    k.tag(st, "stars")

    k.light("POINT", (-0.85, 0.2, 1.6), color=(1.0, 0.6, 0.15), energy=160, size=0.4)   # saffron back glow on Krishna
    k.light("SPOT", (2.5, 1.0, 3.5), color=(0.22, 0.72, 1.0), energy=650, size=0.5, target=(-0.8, -0.5, 1.3), spot=45)
    k.light("AREA", (-1.0, -4.0, 2.0), color=(0.7, 0.55, 0.9), energy=120, size=3.0, target=(-0.8, -0.6, 1.2))

    k.camera(cam, (0.35, 1.8, 1.55), lens=32, roll=5)
    k.post(mist=(12, 80, (0.10, 0.05, 0.22), 0.3), bloom=0.5, bloom_threshold=0.9, kuwahara=4, contrast=10,
           saturation=1.15, vignette=0.25)
