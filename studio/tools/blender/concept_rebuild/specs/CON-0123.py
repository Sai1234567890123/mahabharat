"""CON-0123 Bhishma Parva Day 9 ("Krishna breaking his vow with the chariot wheel") keyframe & ratha scale.
Wrathful, divine, dust-choked Kurukshetra climax: Krishna lifting a glowing chakra-charged chariot wheel overhead
beside Arjuna's ornate ratha & white steeds, boiling storm clouds, forked sky lightning, and ochre dust explosion."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Krishna Lifting the Chariot Wheel in Kurukshetra Climax"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Krishna in wrathful blue-skinned heroic stance lifting the wheel overhead", src="original_shot_description / lighting_plan", tags=["krishna"], min=0.025),
    dict(item="Broken chariot wheel glowing with spinning golden chakra ring overhead", src="original_shot_description / vfx_elements", tags=["wheel"], min=0.02),
    dict(item="Ornate Arjuna ratha and white horse team beside Krishna", src="original_shot_description / required_assets", tags=["chariot"], min=0.06),
    dict(item="Boiling ochre dust explosion and golden god-rays", src="style / vfx_elements", tags=["dust"], min=0.04),
    dict(item="Forked silver-white sky lightning amidst dark storm clouds", src="style lighting / vfx_elements", tags=["lightning"], min=0.005),
    dict(item="Low heroic angle looking up at Krishna and the blazing wheel", src="camera_angle", cam=dict(lens_max=36, z_max=1.3, pitch_min=4)),
    dict(item="Miraculous golden divine self-emission vs cold slate storm grey and saffron pitambara", src="lighting / palette", visual=True),
]
VISUAL = {
    6: "pending: ready for L4 render",
}


def build(k):
    from mathutils import Vector
    import _agent2 as A

    k.render_setup(samples=20, style="3d", exposure=0.05)
    k.world_sky(zenith=(0.07, 0.09, 0.14), horizon=(0.78, 0.52, 0.24), ground=(0.14, 0.1, 0.06), strength=1.05,
                sun_dir=(0.15, 1.0, 0.14), sun_color=(1.0, 0.72, 0.28), sun_glow=2.8, glow_size=0.16)
    k.sun(azimuth=168, elevation=12, color=(1.0, 0.74, 0.32), strength=5.0, angle=2.5)

    k.ground(size=350, c1=(0.24, 0.16, 0.09), c2=(0.42, 0.28, 0.14), scale=0.45, rough=0.9, bump=0.45)

    # Krishna lifting the chariot wheel overhead (mace_lift pose)
    h = k.hero("krishna", (-0.65, -0.35, 0.0), face=18, pose_name="mace_lift", scale=1.05, tag_name="krishna")
    hp_r, _ = A.hand_pos(h, "R")
    hp_l, _ = A.hand_pos(h, "L")
    wc = (hp_r + hp_l) * 0.5 + Vector((0.0, -0.05, 0.38))

    # Ornate wooden/brass wheel gripped overhead + spinning golden chakra energy ring
    wood = k.mat("wheel_wood", (0.28, 0.14, 0.06), rough=0.6)
    brass = k.mat("wheel_brass", (0.95, 0.7, 0.18), rough=0.25, metal=0.9)
    chak_em = k.emission("chakra_glow", (1.0, 0.82, 0.22), 18.0)
    wh = k.wheel(tuple(wc), r=0.72, spokes=12, m=wood, rim_m=brass, face=105, name="lifted_wheel")
    wh.rotation_euler[0] = math.radians(28)
    cr1 = k.torus("chakra_ring1", 0.86, 0.032, tuple(wc), chak_em, rot=(78, 0, 15), seg=48, minor=6)
    cr2 = k.torus("chakra_ring2", 1.02, 0.02, tuple(wc), chak_em, rot=(78, 0, 15), seg=48, minor=4)
    cr1.visible_shadow = cr2.visible_shadow = False
    hl = k.halo(tuple(wc + Vector((0, 0.15, 0))), 1.05, color=(1.0, 0.78, 0.24), strength=10, face_to=(-1.2, -4.8, 0.9),
                rings=1, rays=12, name="wheel_halo")
    for o in (wh, cr1, cr2, hl):
        k.tag(o, "wheel")

    # Ornate Arjuna ratha & white steeds beside Krishna
    ch = k.kit("krk_arjuna_chariot", (2.6, 3.0, 0.0), face=35, scale=1.05)
    hs = k.kit("krk_horse_team", (1.3, -0.2, 0.0), face=35, scale=1.0)
    bn = k.kit("krk_ape_banner", (2.7, 3.4, 0.35), face=35, scale=1.0)
    for o in (ch, hs, bn):
        k.tag(o, "chariot")

    # Boiling storm clouds & forked silver-white lightning
    sc = A.solid_clouds((0.0, 18.0, 9.5), (14.0, 3.5, 2.5), n=12, r=(2.4, 4.4), c1=(0.12, 0.14, 0.2), c2=(0.24, 0.26, 0.34),
                        seed=123, emit=0.45, name="storm_clouds")
    bolt_em = k.emission("sky_bolt", (0.92, 0.96, 1.0), 26.0)
    LT = [
        sc,
        k.ribbon("fork1", [(-5.5, 16.0, 11.0), (-4.6, 16.0, 8.2), (-5.2, 16.0, 5.5), (-4.4, 16.0, 2.6)], [0.18, 0.12, 0.08, 0.02], bolt_em, up=(0, 1, 0)),
        k.ribbon("fork2", [(5.8, 18.0, 11.5), (4.9, 18.0, 8.5), (5.4, 18.0, 5.8), (4.7, 18.0, 3.0)], [0.16, 0.1, 0.06, 0.02], bolt_em, up=(0, 1, 0)),
    ]
    for o in LT:
        o.visible_shadow = False
        k.tag(o, "lightning")

    # Dust explosion at Krishna's feet & golden god-rays
    dc = A.solid_clouds((0.0, 0.8, 0.55), (4.5, 2.0, 0.45), n=11, r=(0.9, 1.8), c1=(0.45, 0.3, 0.14), c2=(0.76, 0.52, 0.24),
                        seed=7, emit=0.45, name="dust_burst")
    rays = k.light_rays((0.2, 18.0, 8.5), (-0.4, -1.0, 1.0), n=10, length=26, spread=9.0, width=(0.7, 2.2),
                        color=(1.0, 0.8, 0.35), strength=3.2, seed=3)
    for o in [dc] + rays:
        k.tag(o, "dust")

    k.light("POINT", tuple(wc + Vector((0, -0.35, 0))), color=(1.0, 0.78, 0.25), energy=380, size=0.3)
    k.light("AREA", (-2.2, -3.8, 2.2), color=(0.55, 0.7, 1.0), energy=120, size=2.5, target=(-0.6, -0.3, 1.4))

    k.camera((-1.2, -4.8, 0.9), (0.3, 1.2, 1.85), lens=30)
    k.post(mist=(14, 95, (0.55, 0.4, 0.24), 0.35), bloom=0.75, contrast=10, saturation=1.12, vignette=0.25)
