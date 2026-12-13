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
CHECKLIST = [
    dict(item="Colossal multi-armed Vishwaroopa torso with blue skin and saffron pitambara", src="original_shot_description / style", tags=["vishwaroopa"], min=0.14),
    dict(item="Giant blooming pink lotus pedestal beneath Vishwaroopa", src="original_shot_description / lighting_plan", tags=["lotus"], min=0.05),
    dict(item="Tiny kneeling Arjuna figure in bottom-left corner showing scale contrast", src="original_shot_description / story_purpose", tags=["arjuna"], min=0.009, where="left"),
    dict(item="Radiant celestial white-gold divine halo behind the colossus", src="lighting_plan", tags=["halo"], min=0.03),
    dict(item="Low-angle upward tilt emphasizing infinite divine scale", src="camera_plan", cam=dict(lens_max=32, z_max=1.8, pitch_min=12)),
    dict(item="Luminous pearl-white & saffron gold bloom vs Vishnu blue, lotus pink, and cosmic violet", src="lighting_plan / palette", visual=True),
]
VISUAL = {
    5: "partial: gold rings and saffron pitambara glow against a violet-black cosmic void with Vishnu-blue body and pink lotus as asked; the colossus is a smooth primitive build rather than painted devotional detail, and tiny Arjuna is a dark, half-cropped silhouette in the bottom-left corner",
}


def build(k):
    k.render_setup(samples=20, style="painterly", exposure=0.05)
    from mathutils import Matrix, Vector
    k.world_sky(zenith=(0.008, 0.005, 0.025), horizon=(0.09, 0.035, 0.11), ground=(0.02, 0.015, 0.04), strength=0.8,
                stars=0.7)
    k.sun(azimuth=160, elevation=32, color=(1.0, 0.88, 0.56), strength=1.6, angle=4.0)

    k.ground(size=250, c1=(0.05, 0.04, 0.09), c2=(0.12, 0.08, 0.18), scale=0.45, rough=0.8, bump=0.3)

    cam = (-0.8, -9.8, 0.9)

    # Radiant white-gold celestial halo behind Vishwaroopa
    # thin emissive rings + ray spokes (a face-on k.halo renders as a solid disc)
    hc = Vector((0.4, 6.6, 8.6))
    q = (Vector(cam) - hc).to_track_quat("Z", "Y")
    hm = k.emission("halo_gold", (1.0, 0.82, 0.42), 2.4)
    HL = []
    for i, (R, w) in enumerate([(4.6, 0.09), (5.3, 0.05), (6.1, 0.12), (3.9, 0.04)]):
        t = k.torus(f"halo_ring{i}", R, w, (0, 0, 0), hm, seg=96, minor=6)
        t.rotation_euler = q.to_euler(); t.location = hc
        HL.append(t)
    for i in range(24):
        a = 2 * math.pi * i / 24
        L = 2.4 if i % 2 else 3.6
        d = q @ Vector((math.cos(a), math.sin(a), 0))
        r0 = hc + d * 6.3
        b = k.box(f"halo_ray{i}", (0.07, 0.07, L), tuple(r0 + d * L / 2), hm)
        b.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        HL.append(b)
    for o in HL:
        k.tag(o, "halo")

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
    piv = Vector((0.4, 4.5, 0.0))
    SC = lambda f: Matrix.Translation(piv) @ Matrix.Scale(f, 4) @ Matrix.Translation(-piv)
    lj.data.transform(SC(1.25))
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
    # second, rear fan of arms (Vishwaroopa's many arms)
    for side in (-1, 1):
        for ang, L in [(5, 2.6), (34, 2.8), (63, 2.9), (93, 2.6), (122, 2.3)]:
            rad = math.radians(ang)
            bx = 0.4 + side * 1.3
            VW.append(k.cyl(f"v_arm2_{side}_{ang}", 0.2, L, (bx, 4.9, 4.0), v_blue, seg=12, r2=0.14, rot=(0, side * (90 - ang), 0)))
            VW.append(k.sphere(f"v_palm2_{side}_{ang}", 0.22, (bx + side * math.cos(rad) * L, 4.9, 4.0 + math.sin(rad) * L), gold, seg=10))
    vj = k.join(VW, "vishwaroopa")
    vj.data.transform(SC(1.45))  # colossus ~11.5 m tall (join leaves origin at world origin: scale the mesh)
    k.tag(vj, "vishwaroopa")

    # Tiny kneeling Arjuna in bottom-left corner showing dramatic scale contrast
    k.hero("arjuna", (-3.0, -4.9, 0.0), face=150, pose_name="kneel", scale=1.0, tag_name="arjuna")

    for L in (k.light("AREA", (-2.0, -3.5, 4.5), color=(1.0, 0.9, 0.65), energy=900, size=3.5, target=(0.4, 4.4, 5.5)),
              k.light("POINT", (0.4, 1.0, 9.0), color=(1.0, 0.85, 0.45), energy=900, size=0.8)):
        L.visible_camera = False
    rim = k.light("POINT", (-2.6, -3.4, 1.6), color=(1.0, 0.78, 0.4), energy=60, size=0.3)  # gold rim on tiny Arjuna
    rim.visible_camera = False

    k.camera(cam, (0.1, 4.5, 6.0), lens=24)
    k.post(mist=(16, 95, (0.08, 0.04, 0.12), 0.25), bloom=0.75, kuwahara=4, contrast=10, saturation=1.15, vignette=0.22)
