"""REF-0178 Vrindavan fresco lookdev in the style of a vibrant acrylic wall mural: straight-on beauty shot of violet-
blue Krishna (Krishna rig) playing the flute beside Radha (primitive figure: no female rig) in magenta and turquoise
drapery with gold jewellery, garlanded cows and a calf around them, wildflowers and lotus in front, luminous golden
forest sunbeams behind. Heavy kuwahara for a brushed-paint look."""
TITLE = "Vrindavan mural: Krishna's flute, Radha, cows and forest sunbeams"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Violet-blue Krishna playing the flute", src="end_beats / art_style", tags=["krishna"], min=0.08),
    dict(item="Radha in magenta / turquoise drapery with gold jewellery", src="start_beats / middle_beats", tags=["radha"], min=0.04),
    dict(item="Garlanded cows and calf", src="middle_beats / end_beats", tags=["cows"], min=0.04),
    dict(item="Lush wildflowers and lotus", src="middle_beats", tags=["flowers"], min=0.03),
    dict(item="Luminous painted golden forest sunbeams", src="lighting / art_style", tags=["sunbeams"], min=0.04),
    dict(item="Straight-on mural beauty framing", src="camera_angle", cam=dict(pitch_max=8, pitch_min=-8)),
    dict(item="Bright diffuse daylight with painted golden sunbeams", src="lighting", visual=True),
    dict(item="Turquoise, magenta, emerald, marigold gold, soft violet-blue, cream; saturated acrylic brushwork", src="palette / style", visual=True),
]
VISUAL = {6: "partial: bright diffuse daylight with painted golden beams through an emerald canopy reads; the beams are flat straight strokes and the sky gap is pale cream", 7: "partial: violet-blue Krishna with flute, magenta/turquoise Radha (primitive, no female rig), marigold-garlanded brown cow and cream calf, emerald foliage and flowers with kuwahara brushwork; cows are crude primitives and Krishna's costume stays red/saffron"}


def build(k):
    import sys, pathlib, random, math
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _s3 as S
    from mathutils import Vector
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.5, 0.75, 0.6), horizon=(0.9, 0.9, 0.6), ground=(0.2, 0.35, 0.1), strength=0.7)
    k.ground(c1=(0.08, 0.3, 0.05), c2=(0.25, 0.5, 0.1), scale=1.5)
    cam = (0.1, -2.9, 1.3)
    rnd = random.Random(2)
    # forest backdrop: trunks + canopy blobs in emerald/teal
    leaf = k.mat_noise("leaf", (0.02, 0.25, 0.12), (0.25, 0.6, 0.15), scale=2, rough=0.8, bump=0.4)
    bark = k.mat_noise("bark", (0.15, 0.08, 0.04), (0.35, 0.2, 0.08), scale=4, rough=0.9)
    F = []
    for i in range(7):
        x = -6 + i * 2 + rnd.uniform(-0.5, 0.5)
        F.append(k.cyl(f"tr{i}", 0.25, 8, (x, 6 + rnd.uniform(0, 3), 0), bark, seg=8, r2=0.18))
        for j in range(3):
            F.append(k.sphere(f"can{i}{j}", rnd.uniform(1.4, 2.4), (x + rnd.uniform(-1, 1), 7 + rnd.uniform(0, 3),
                                                                     rnd.uniform(4.5, 7)), leaf, seg=14))
    for i in range(14):
        F.append(k.sphere(f"bush{i}", rnd.uniform(0.6, 1.2), (rnd.uniform(-6, 6), rnd.uniform(3, 6), 0.3), leaf, seg=12))
    S.tag_all(k, F, "forest")
    # golden sunbeams
    B = k.light_rays((1.5, 9, 9), (-0.5, 0, 0), n=9, length=14, spread=16, width=(0.08, 0.3), color=(1.0, 0.85, 0.4),
                     strength=0.6, seed=3)
    S.tag_all(k, B, "sunbeams")
    k.sun(165, 40, color=(1.0, 0.9, 0.7), strength=3.0)
    k.light("AREA", (0, -6, 3), color=(1.0, 0.97, 0.9), energy=350, size=6, target=(0, 0, 1))
    # Krishna seated-ish (stand, slight lean) with flute
    kr = k.hero("krishna", (-0.55, 0.3, 0), -12, "mudra", scale=1.0)
    k.tag(kr.rig, "krishna")
    lh, rh = S.hand_pos(kr, "L"), S.hand_pos(kr, "R")
    fl = k.cyl("flute", 0.018, 0.6, (0, 0, 0), k.mat("flute", (0.6, 0.35, 0.1), rough=0.4), seg=8)
    d = (rh - lh).normalized() if (rh - lh).length > 0.05 else Vector((1, 0, 0))
    fl.location = lh - d * 0.1
    fl.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    k.tag(fl, "krishna")
    # Radha (primitive), magenta skirt, turquoise dupatta, gold
    mag = k.mat("magenta", (0.85, 0.05, 0.4), rough=0.5)
    turq = k.mat("turq", (0.0, 0.65, 0.7), rough=0.5)
    skin = k.mat("skinr", (0.75, 0.48, 0.32), rough=0.5)
    gold = k.mat("goldj", (1.0, 0.72, 0.2), rough=0.25, metal=1.0)
    R = [S.figure(k, (0.75, 0.5, 0), mag, h=1.65, robe=True, arms="fold", name="radha", hair=True)]
    R.append(k.sphere("radha_face", 0.1, (0.75, 0.38, 1.53), skin, seg=12, scale=(1, 0.9, 1.15)))
    R.append(k.ribbon("dupatta", [(0.55, 0.35, 1.45), (0.75, 0.25, 1.2), (0.95, 0.3, 0.7), (1.0, 0.35, 0.2)],
                      [0.14, 0.18, 0.2, 0.22], turq, up=(0, 1, 0)))
    R.append(k.torus("necklace", 0.12, 0.018, (0.75, 0.36, 1.33), gold, seg=24, minor=6, rot=(70, 0, 0)))
    S.tag_all(k, R, "radha")
    # cows and calf with marigold garlands
    cream = k.mat_noise("cowcream", (0.75, 0.65, 0.5), (0.95, 0.88, 0.75), scale=3, rough=0.7)
    brown = k.mat_noise("cowbrown", (0.4, 0.18, 0.06), (0.7, 0.38, 0.15), scale=3, rough=0.7)
    marig = k.mat("marigold", (1.0, 0.55, 0.02), rough=0.6)
    # cows sit inside the 9:16 frame: one side-on behind the pair, one behind Krishna, calf in front
    cows = [((0.15, 2.0, 0), brown, 0, 1.0, "cow0", False), ((-1.2, 3.2, 0), brown, 25, 0.95, "cow1", False),
            ((0.05, -0.3, 0), cream, 190, 0.42, "calf", True)]
    C = []
    for loc, m, f, sc, nm, hd in cows:
        C.append(S.cow(k, loc, m, face=f, s=sc, name=nm, head_down=hd))
        a = math.radians(f)
        lx, lz = 0.95 * sc, (0.95 if hd else 1.25) * sc
        C.append(k.torus(nm + "_garland", 0.2 * sc, 0.045 * sc, (loc[0] + lx * math.cos(a), loc[1] + lx * math.sin(a), lz),
                         marig, seg=24, minor=6, rot=(0, 60, f)))
    S.tag_all(k, C, "cows")
    # wildflowers + lotus front
    cols = [(1.0, 0.1, 0.3), (1.0, 0.5, 0.0), (0.6, 0.2, 1.0), (1.0, 0.9, 0.2), (1.0, 0.3, 0.6)]
    fm = [k.mat(f"fl{i}", c, rough=0.5, emit=c, emit_strength=0.3) for i, c in enumerate(cols)]
    P = []
    for i in range(140):
        P.append(k.sphere(f"fl{i}", rnd.uniform(0.05, 0.11), (rnd.uniform(-3, 3.2), rnd.uniform(-2.8, -0.6), rnd.uniform(0.05, 0.45)),
                          fm[i % 5], seg=6))
    for i in range(30):
        P.append(k.sphere(f"lf{i}", rnd.uniform(0.12, 0.25), (rnd.uniform(-3, 3.2), rnd.uniform(-2.8, -0.6), 0.1), leaf, seg=6,
                          scale=(1, 0.4, 1.6)))
    pink = k.mat("lotus", (1.0, 0.55, 0.7), rough=0.4)
    for i in range(3):
        c = (-1.6 + i * 1.6, -2.4, 0.25)
        for j in range(8):
            a = j * 45
            pe = k.sphere(f"lotus{i}{j}", 0.12, c, pink, seg=8, scale=(0.4, 0.2, 1.0))
            pe.rotation_euler = (math.radians(35), 0, math.radians(a))
            P.append(pe)
    S.tag_all(k, P, "flowers")
    k.camera(cam, (0.1, 0.5, 1.15), lens=35)
    k.post(bloom=0.5, kuwahara=7, contrast=10, saturation=1.35, vignette=0.15)
