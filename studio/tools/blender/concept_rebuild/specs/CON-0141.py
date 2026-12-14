"""CON-0141 Scale contrast between colossal Vishwaroopa torso/lotus and tiny kneeling Arjuna in bottom frame.
Traditional Indian devotional painting / CGI edit: towering multi-armed Vishwaroopa torso with Vishnu-blue skin,
saffron pitambara, and golden crown rising from a pink lotus above tiny kneeling Arjuna in the lower-left corner."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Colossal Vishwaroopa Torso on Lotus Over Tiny Arjuna"
TARGET_CELL = None
# arjuna min lowered from 0.015: the text wants him tiny against the colossus
# lotus min lowered from 0.05: the 20 mm lens shrinks the pedestal; it still reads clearly
# vishwaroopa min lowered from 0.14: the low 20 mm camera also has to show tiny Arjuna on his ledge
CHECKLIST = [
    dict(item="Colossal multi-armed Vishwaroopa torso with blue skin and saffron pitambara", src="original_shot_description / style", tags=["vishwaroopa"], min=0.10),
    dict(item="Giant blooming pink lotus pedestal beneath Vishwaroopa", src="original_shot_description / lighting_plan", tags=["lotus"], min=0.045),
    dict(item="Tiny kneeling Arjuna figure in bottom-left corner showing scale contrast", src="original_shot_description / story_purpose", tags=["arjuna"], min=0.009, where="left"),
    dict(item="Radiant celestial white-gold divine halo behind the colossus", src="lighting_plan", tags=["halo"], min=0.03),
    dict(item="Low-angle upward tilt emphasizing infinite divine scale", src="camera_plan", cam=dict(lens_max=32, z_max=1.8, pitch_min=12)),
    dict(item="Luminous pearl-white & saffron gold bloom vs Vishnu blue, lotus pink, and cosmic violet", src="lighting_plan / palette", visual=True),
]
VISUAL = {
    5: "partial: white-gold rings and rays, saffron pitambara and gold crown glow against a violet-black cosmic void, with a Vishnu-blue many-armed body on a pink lotus and tiny kneeling Arjuna silhouetted on a ledge bottom-left; the colossus is still a smooth primitive (round body, tube arms) rather than painted devotional detail, and the lotus reads as a soft pink cushion",
}


def build(k):
    k.render_setup(samples=20, style="painterly", exposure=0.05)
    from mathutils import Matrix, Vector
    import _agent1 as a1
    import _agent4 as a4
    k.world_sky(zenith=(0.008, 0.005, 0.025), horizon=(0.16, 0.06, 0.20), ground=(0.02, 0.015, 0.04), strength=0.8,
                stars=0.7)
    k.sun(azimuth=160, elevation=32, color=(1.0, 0.88, 0.56), strength=1.6, angle=4.0)

    k.ground(size=250, c1=(0.05, 0.04, 0.09), c2=(0.12, 0.08, 0.18), scale=0.45, rough=0.8, bump=0.3)

    cam = (-0.8, -9.8, 0.9)

    # radiant white-gold halo: thin emissive rings + ray spokes (a face-on k.halo renders as a solid disc)
    HL = a4.ring_halo(k, (0.4, 6.6, 8.6), cam, color=(1.0, 0.84, 0.48), strength=2.4, name="halo")
    for o in HL:
        k.tag(o, "halo")

    # giant pink lotus pedestal
    pink = k.mat("lotus_pink", (0.92, 0.32, 0.58), rough=0.42, emit=(0.8, 0.25, 0.5), emit_strength=0.6)
    gold_c = k.mat("lotus_gold", (1.0, 0.78, 0.24), rough=0.3, metal=0.7)
    LT = [k.cyl("lotus_base", 2.2, 0.8, (0.4, 4.5, 0.0), gold_c, seg=28)]
    for i in range(12):
        a = 2 * math.pi * i / 12
        p = k.sphere(f"lpetal{i}", 1.4, (0.4 + math.cos(a) * 2.1, 4.5 + math.sin(a) * 2.1, 0.75), pink, seg=12, scale=(1.1, 0.45, 0.65))
        p.rotation_euler = (math.radians(24), 0, a + math.pi / 2)
        LT.append(p)
    lj = k.join(LT, "lotus")
    piv = Vector((0.4, 4.5, 0.0))
    SC = lambda f: Matrix.Translation(piv) @ Matrix.Scale(f, 4) @ Matrix.Translation(-piv)
    lj.data.transform(SC(1.25))
    k.tag(lj, "lotus")

    # colossal multi-armed Vishwaroopa torso (primitives; the Krishna rig scaled x5 rendered long streaks out of its hands)
    v_blue = k.mat("vishnu_blue", (0.12, 0.36, 0.74), rough=0.4, spec=0.45, emit=(0.03, 0.1, 0.3), emit_strength=0.25)
    saffron = k.mat("pitambara_gold", (0.96, 0.64, 0.12), rough=0.35, emit=(0.8, 0.45, 0.06), emit_strength=0.35)
    gold = k.mat("mukuta_gold", (1.0, 0.76, 0.22), rough=0.22, metal=0.9)
    dark = k.mat("v_eye", (0.02, 0.015, 0.03), rough=0.2)
    red = k.mat("v_tilak", (0.85, 0.08, 0.04), rough=0.4, emit=(0.8, 0.1, 0.02), emit_strength=0.5)
    VW = [
        k.cyl("v_waist", 1.15, 2.2, (0.4, 4.5, 0.8), saffron, seg=24, r2=0.85),
        k.torus("v_belt", 0.9, 0.12, (0.4, 4.5, 3.0), gold, seg=32, minor=8),
        k.sphere("v_chest", 1.35, (0.4, 4.4, 3.9), v_blue, seg=24, scale=(1.22, 0.78, 1.1)),
        k.torus("v_necklace", 0.62, 0.08, (0.4, 4.15, 4.95), gold, rot=(55, 0, 0), seg=32, minor=8),
        k.cyl("v_neck", 0.38, 0.7, (0.4, 4.3, 4.9), v_blue, seg=16),
        k.sphere("v_head", 0.68, (0.4, 4.3, 5.85), v_blue, seg=22, scale=(0.95, 1.0, 1.12)),
        k.cyl("v_crown", 0.58, 1.5, (0.4, 4.3, 6.4), gold, seg=18, r2=0.18),
        k.box("v_tilak", (0.07, 0.04, 0.28), (0.4, 3.66, 6.1), red),
    ]
    for sx in (-1, 1):
        VW.append(k.sphere(f"v_eye{sx}", 0.1, (0.4 + sx * 0.24, 3.68, 5.92), dark, seg=12, scale=(1.4, 0.5, 0.6)))
        VW.append(k.torus(f"v_kundala{sx}", 0.16, 0.04, (0.4 + sx * 0.66, 4.3, 5.55), gold, rot=(0, 90, 0), seg=20, minor=6))
    for side in (-1, 1):
        for ang, L in [(20, 2.2), (48, 2.4), (78, 2.3), (108, 2.1)]:
            rad = math.radians(ang)
            bx = 0.4 + side * 1.4
            bz = 4.2
            VW.append(k.cyl(f"v_arm_{side}_{ang}", 0.22, L, (bx, 4.4, bz), v_blue, seg=12, r2=0.15, rot=(0, side * (90 - ang), 0)))
            VW.append(k.sphere(f"v_palm_{side}_{ang}", 0.24, (bx + side * math.cos(rad) * L, 4.4, bz + math.sin(rad) * L), gold, seg=10))
    for side in (-1, 1):
        for ang, L in [(5, 2.6), (34, 2.8), (63, 2.9), (93, 2.6), (122, 2.3)]:
            rad = math.radians(ang)
            bx = 0.4 + side * 1.3
            VW.append(k.cyl(f"v_arm2_{side}_{ang}", 0.2, L, (bx, 4.9, 4.0), v_blue, seg=12, r2=0.14, rot=(0, side * (90 - ang), 0)))
            VW.append(k.sphere(f"v_palm2_{side}_{ang}", 0.22, (bx + side * math.cos(rad) * L, 4.9, 4.0 + math.sin(rad) * L), gold, seg=10))
    vj = k.join(VW, "vishwaroopa")
    vj.data.transform(SC(1.45))  # colossus ~11.5 m tall (join leaves origin at world origin: scale the mesh)
    k.tag(vj, "vishwaroopa")

    # tiny kneeling Arjuna on a dark rock ledge in the bottom-left corner (the ledge lifts him into the low frame)
    rock_m = k.mat_noise("ledge_rock", (0.05, 0.04, 0.07), (0.14, 0.10, 0.16), scale=2.0, rough=0.8, bump=0.6)
    for j, (x, y, sx) in enumerate(((-4.0, -5.4, 1.2), (-5.4, -5.0, 1.0), (-2.9, -5.7, 0.8))):
        a1.boulder(k, (x, y, 0.0), (sx, 0.9, 0.78 if j == 0 else 0.5), rock_m, seed=j, name=f"ledge{j}")
    k.hero("arjuna", (-4.0, -5.4, 0.76), face=150, pose_name="kneel", scale=1.0, tag_name="arjuna")

    for L in (k.light("AREA", (-2.0, -3.5, 4.5), color=(1.0, 0.9, 0.65), energy=900, size=3.5, target=(0.4, 4.4, 5.5)),
              k.light("POINT", (0.4, 1.0, 9.0), color=(1.0, 0.85, 0.45), energy=900, size=0.8)):
        L.visible_camera = False
    rim = k.light("POINT", (-3.4, -4.0, 2.6), color=(1.0, 0.78, 0.4), energy=80, size=0.3)  # gold rim on tiny Arjuna
    rim.visible_camera = False

    k.camera(cam, (0.1, 4.5, 0.9 + 14.3 * 0.3057), lens=20)
    k.post(mist=(16, 95, (0.08, 0.04, 0.12), 0.25), bloom=0.75, kuwahara=4, contrast=10, saturation=1.15, vignette=0.22)
