"""CON-0141 Scale contrast between colossal Vishwaroopa torso/lotus and tiny kneeling Arjuna in bottom frame.
Traditional Indian devotional painting / CGI edit: towering multi-armed Vishwaroopa torso with Vishnu-blue skin,
saffron pitambara, and golden crown rising from a pink lotus above tiny kneeling Arjuna in the lower-left corner."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Colossal Vishwaroopa Torso on Lotus Over Tiny Arjuna"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Colossal multi-armed Vishwaroopa torso with blue skin and saffron pitambara", src="original_shot_description / style", tags=["vishwaroopa"], min=0.14),
    dict(item="Giant blooming pink lotus pedestal beneath Vishwaroopa", src="original_shot_description / lighting_plan", tags=["lotus"], min=0.05),
    dict(item="Tiny kneeling Arjuna figure in bottom-left corner showing scale contrast", src="original_shot_description / story_purpose", tags=["arjuna"], min=0.015, where="left"),
    dict(item="Radiant celestial white-gold divine halo behind the colossus", src="lighting_plan", tags=["halo"], min=0.03),
    dict(item="Low-angle upward tilt emphasizing infinite divine scale", src="camera_plan", cam=dict(lens_max=32, z_max=1.8, pitch_min=12)),
    dict(item="Luminous pearl-white & saffron gold bloom vs Vishnu blue, lotus pink, and cosmic violet", src="lighting_plan / palette", visual=True),
]
VISUAL = {
    5: "pending: ready for L4 render",
}


def build(k):
    k.render_setup(samples=20, style="painterly", exposure=0.05)
    k.world_sky(zenith=(0.06, 0.04, 0.16), horizon=(0.35, 0.16, 0.36), ground=(0.04, 0.03, 0.08), strength=1.1,
                sun_dir=(0.0, 1.0, 0.35), sun_color=(1.0, 0.85, 0.45), sun_glow=2.4, glow_size=0.22, stars=0.55)
    k.sun(azimuth=160, elevation=32, color=(1.0, 0.88, 0.56), strength=4.2, angle=4.0)

    k.ground(size=250, c1=(0.05, 0.04, 0.09), c2=(0.12, 0.08, 0.18), scale=0.45, rough=0.8, bump=0.3)

    cam = (-0.8, -9.8, 1.25)

    # Radiant white-gold celestial halo behind Vishwaroopa
    hl = k.halo((0.4, 5.8, 6.2), 4.2, color=(1.0, 0.9, 0.55), strength=10, face_to=cam, rings=2, rays=16, name="cosmic_halo")
    k.tag(hl, "halo")

    # Giant pink lotus pedestal at (0.4, 4.5, 0)
    pink = k.mat("lotus_pink", (0.92, 0.32, 0.58), rough=0.42, emit=(0.8, 0.25, 0.5), emit_strength=0.6)
    gold_c = k.mat("lotus_gold", (1.0, 0.78, 0.24), rough=0.3, metal=0.7)
    LT = [k.cyl("lotus_base", 2.2, 0.8, (0.4, 4.5, 0.0), gold_c, seg=28)]
    for i in range(12):
        a = 2 * math.pi * i / 12
        p = k.sphere(f"lpetal{i}", 1.4, (0.4 + math.cos(a) * 2.1, 4.5 + math.sin(a) * 2.1, 0.75), pink, seg=12, scale=(1.1, 0.45, 0.65))
        p.rotation_euler = (math.radians(24), 0, a + math.pi / 2)
        LT.append(p)
    lj = k.join(LT, "lotus")
    k.tag(lj, "lotus")

    # Colossal multi-armed Vishwaroopa torso rising above the lotus
    v_blue = k.mat("vishnu_blue", (0.14, 0.42, 0.78), rough=0.38, spec=0.45)
    saffron = k.mat("pitambara_gold", (0.96, 0.64, 0.12), rough=0.35, emit=(0.8, 0.45, 0.06), emit_strength=0.35)
    gold = k.mat("mukuta_gold", (1.0, 0.76, 0.22), rough=0.22, metal=0.9)
    pearl = k.mat("pearl_garland", (0.98, 0.96, 0.92), rough=0.25)
    VW = [
        k.cyl("v_waist", 1.15, 2.2, (0.4, 4.5, 0.8), saffron, seg=24, r2=0.85),
        k.sphere("v_chest", 1.35, (0.4, 4.4, 3.9), v_blue, seg=24, scale=(1.22, 0.78, 1.1)),
        k.torus("v_garland", 1.22, 0.12, (0.4, 4.0, 3.4), pearl, rot=(35, 0, 0), seg=32, minor=8, scale=(1.0, 1.3, 1.0)),
        k.sphere("v_head", 0.68, (0.4, 4.3, 5.85), v_blue, seg=22, scale=(0.95, 1.0, 1.12)),
        k.cyl("v_crown", 0.58, 1.5, (0.4, 4.3, 6.4), gold, seg=18, r2=0.18),
    ]
    for side in (-1, 1):
        for ang, L in [(20, 2.2), (48, 2.4), (78, 2.3), (108, 2.1)]:
            rad = math.radians(ang)
            bx = 0.4 + side * 1.4
            bz = 4.2
            VW.append(k.cyl(f"v_arm_{side}_{ang}", 0.22, L, (bx, 4.4, bz), v_blue, seg=12, r2=0.15, rot=(0, side * (90 - ang), 0)))
            VW.append(k.sphere(f"v_palm_{side}_{ang}", 0.24, (bx + side * math.cos(rad) * L, 4.4, bz + math.sin(rad) * L), gold, seg=10))
    vj = k.join(VW, "vishwaroopa")
    k.tag(vj, "vishwaroopa")

    # Tiny kneeling Arjuna in bottom-left corner showing dramatic scale contrast
    k.hero("arjuna", (-2.6, -4.2, 0.0), face=135, pose_name="kneel", scale=0.85, tag_name="arjuna")

    k.light("AREA", (-2.0, -3.5, 4.5), color=(1.0, 0.9, 0.65), energy=550, size=3.5, target=(0.4, 4.4, 4.2))
    k.light("POINT", (0.4, 3.2, 6.2), color=(1.0, 0.85, 0.45), energy=650, size=0.8)

    k.camera(cam, (0.1, 4.2, 4.5), lens=26)
    k.post(mist=(16, 95, (0.28, 0.16, 0.34), 0.35), bloom=0.75, kuwahara=4, contrast=10, saturation=1.15, vignette=0.22)
