"""REF-0333 Vishvarupa reveal on Kurukshetra (Gita, Episode 11): extreme low wide tableau across the ochre plain; the
sky-filling Vishvarupa (Krishna rig, levitating, scaled colossal) stands in a luminous cyan-rose chest/halo portal
with innumerable bronze-gold arms fanning out radially through parted peach-rose clouds; golden ray shafts and
concentric translucent shock rings; Arjuna's chariot and four-horse team sit as dark silhouettes lower-left."""
TITLE = "Vishvarupa fills the sky above Arjuna's silhouetted chariot"
TARGET_CELL = (2, 3)
CHECKLIST = [
    dict(item="Colossal radial Vishvarupa form centred in the sky", src="start_beats", tags=["vishvarupa"], min=0.08, where="upper_half"),
    dict(item="Innumerable bronze-gold arms fanning outward", src="middle_beats", tags=["arms"], min=0.08),
    dict(item="Cyan-rose energy halo / chest portal with concentric rings", src="end_beats / vfx_elements", tags=["portal"], min=0.05),
    dict(item="Dark chariot + four-horse silhouette lower-left", src="start_beats / mahabharata_application", tags=["chariot"], min=0.03, where="lower_third"),
    dict(item="Parted rose-peach clouds", src="middle_beats / palette", tags=["clouds"], min=0.08),
    dict(item="Extreme low-angle wide tableau looking up", src="camera_angle", cam=dict(z_max=1.5, pitch_min=5)),
    dict(item="Foreground silhouettes against brilliant cyan core and warm peach/rose cloud rims", src="lighting", visual=True),
    dict(item="Charcoal-brown silhouettes, ochre desert, slate-blue sky, rose-peach clouds, icy cyan core, bronze arms", src="palette", visual=True),
]
VISUAL = {6: "pending", 7: "pending"}


def build(k):
    import sys, pathlib, random, math
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _s3 as S
    from mathutils import Vector
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.17, 0.3), horizon=(0.75, 0.55, 0.5), ground=(0.4, 0.28, 0.16), strength=1.0)
    k.ground(c1=(0.35, 0.22, 0.1), c2=(0.6, 0.42, 0.22), scale=0.5)
    cam = (0, -16, 0.9)
    C0 = Vector((0, 60, 34))                     # centre of the form
    # Vishvarupa body: Krishna rig, colossal
    kr = k.hero("krishna", (0, 60, 22), 0, "levitate", scale=9.0)
    k.tag(kr.rig, "vishvarupa")
    # radial arms: tapered bronze cylinders fanning out in several rings, behind the body
    bronze = k.mat("bronze", (0.6, 0.32, 0.18), rough=0.35, metal=0.7)
    goldm = k.mat("armgold", (1.0, 0.7, 0.25), rough=0.3, metal=1.0)
    rnd = random.Random(1)
    A = []
    for ring_i, (L, n) in enumerate(((14, 30), (20, 40), (26, 48))):
        for i in range(n):
            a = math.radians(-10 + 200 * i / (n - 1)) if ring_i else math.radians(360 * i / n)
            d = Vector((math.cos(a), 0, math.sin(a)))
            if ring_i and d.z < -0.2:
                continue
            arm = k.cyl(f"arm{ring_i}_{i}", 0.6, L * rnd.uniform(0.8, 1.0), (0, 0, 0), bronze, seg=8, r2=0.3)
            arm.location = C0 + Vector((0, 3 + ring_i * 1.5, 0)) + d * 3
            arm.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
            A.append(arm)
            A.append(k.sphere(f"hand{ring_i}_{i}", 0.7, tuple(arm.location + d * L * 0.95), goldm, seg=8))
    S.tag_all(k, [k.join(A, "arms")], "arms")
    # cyan-rose portal halo + concentric shock rings
    P = [S.haze(k, "core", C0 + Vector((0, -2, -6)), 22, 22, cam, (0.6, 0.85, 1.0), 4.0, 1.2),
         S.haze(k, "rose", C0 + Vector((0, 1, -4)), 38, 34, cam, (1.0, 0.55, 0.6), 1.5, 1.3),
         k.halo(C0 + Vector((0, -3, -6)), 9, (0.7, 0.9, 1.0), 8, face_to=cam, rings=3, rays=18)]
    for i, r in enumerate((14, 19, 24)):
        t = k.torus(f"shock{i}", r, 0.18, (0, 0, 0), k.emission(f"shock_m{i}", (1.0, 0.9, 0.8), 3.0), seg=96, minor=6)
        t.location = C0 + Vector((0, -1, -6))
        t.rotation_euler = (Vector(cam) - t.location).to_track_quat("Z", "Y").to_euler()
        P.append(t)
    S.tag_all(k, P, "portal")
    k.light("POINT", tuple(C0 + Vector((0, -10, -6))), color=(0.7, 0.9, 1.0), energy=60000, size=5)
    # clouds: banks below and to the sides (solid, rose-lit)
    cm = k.mat_noise("cloud", (0.55, 0.42, 0.45), (1.0, 0.8, 0.72), scale=0.3, rough=1.0, bump=0.3)
    CL = []
    for i in range(22):
        side = rnd.choice((-1, 1))
        CL.append(k.sphere(f"cl{i}", rnd.uniform(5, 9), (side * rnd.uniform(10, 45), rnd.uniform(45, 70), rnd.uniform(8, 18)), cm,
                           seg=16, scale=(1.6, 1, 0.7)))
    for i in range(8):
        CL.append(k.sphere(f"clb{i}", rnd.uniform(5, 8), (-30 + i * 8.5, rnd.uniform(48, 55), rnd.uniform(4, 8)), cm, seg=16,
                           scale=(1.6, 1, 0.6)))
    S.tag_all(k, CL, "clouds")
    k.sun(180, 18, color=(1.0, 0.7, 0.55), strength=3.0)
    # chariot + horses silhouette lower-left, Arjuna kneeling beside
    sil = k.mat("sil", (0.03, 0.02, 0.015), rough=0.9)
    ch = k.kit("krk_arjuna_chariot", (-4.5, -2.0, 0), face=-60, m=sil)
    hs = k.kit("krk_horse_team", (-4.5, -2.0, 0), face=-60, m=sil)
    ar = S.figure(k, (-1.6, -4.0, 0), sil, h=1.8, arms="up", name="arjuna_sil", crown=True)
    S.tag_all(k, [ch, hs, ar], "chariot")
    k.tag(k.box("ridge", (60, 6, 1.0), (0, 40, 0.3), k.mat("ridge", (0.3, 0.18, 0.1), rough=1)), "ground")
    k.camera(cam, (0, 40, 20), lens=24)
    k.post(mist=(30, 120, (0.75, 0.6, 0.6), 0.3), bloom=0.8, kuwahara=4, contrast=10, saturation=1.1, vignette=0.35)
