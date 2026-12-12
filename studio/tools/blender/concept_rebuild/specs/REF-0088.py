"""REF-0088 Supernatural night duel lookdev (Karna vs Ghatotkacha): on a vivid magenta-crimson valley with jagged
violet rock fins and rose-pink battle mist, the rakshasa Ghatotkacha (primitive brute, obsidian with gold trim)
unleashes sweeping black-and-gold shadow-astra tendrils across the ground toward Karna; a violet swirling portal
hangs in the sky. Stylized PBR comic-action look with heavy anime posterize + ink."""
TITLE = "Ghatotkacha's black-gold tendrils sweep the magenta valley toward Karna"
TARGET_CELL = (1, 6)
CHECKLIST = [
    dict(item="Rakshasa villain (Ghatotkacha) summoning the tendrils", src="start_beats / mahabharata_application", tags=["ghatotkacha"], min=0.04),
    dict(item="Hero (Karna) dodging", src="middle_beats / mahabharata_application", tags=["karna"], min=0.01),
    dict(item="Viscous black-and-gold energy tendrils sweeping the valley", src="middle_beats / vfx_elements", tags=["tendrils"], min=0.04),
    dict(item="Swirling violet portal rings", src="start_beats / vfx_elements", tags=["portal"], min=0.02),
    dict(item="Vibrant magenta alien terrain with jagged rock fins", src="art_style / palette", tags=["terrain"], min=0.15),
    dict(item="Heroic low angle", src="camera_angle", cam=dict(z_max=1.5, pitch_min=0)),
    dict(item="Rich crimson/magenta bounce with cool cyan highlights", src="lighting", visual=True),
    dict(item="Magenta/crimson, obsidian black, electric gold-yellow rim, violet portal", src="palette", visual=True),
]
VISUAL = {6: "partial: strong crimson/magenta bounce and a cyan fill on Karna, but the gold tendril cores dominate and the cyan highlights are weak", 7: "partial: magenta/crimson valley, obsidian Ghatotkacha with gold bands, violet portal read; the black tendrils render edge-on so they read gold, not black-and-gold. vs_target_cell is rough: 16:9 sheet sliced into 9:16 cells"}


def build(k):
    import sys, pathlib, random, math
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _s3 as S
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.35, 0.08, 0.22), horizon=(0.85, 0.35, 0.45), ground=(0.4, 0.05, 0.1), strength=1.0)
    gm = k.mat_noise("valley", (0.35, 0.02, 0.08), (0.7, 0.08, 0.2), scale=0.8, rough=0.9, bump=0.4)
    g = k.ground(c1=(0.35, 0.02, 0.08), c2=(0.7, 0.08, 0.2), scale=0.8)
    k.tag(g, "terrain")
    cam = (0.5, -9, 1.0)
    rm = k.mat_noise("fins", (0.25, 0.04, 0.18), (0.55, 0.15, 0.35), scale=1.5, rough=0.7, bump=0.5)
    rnd = random.Random(8)
    F = []
    for i in range(26):                      # jagged leaning rock fins on the ridges
        x = rnd.uniform(-30, 30)
        y = rnd.uniform(14, 45)
        F.append(k.cyl(f"fin{i}", rnd.uniform(0.8, 2.0), rnd.uniform(4, 12), (x, y, -0.5), rm, seg=5, r2=0.0,
                       rot=(rnd.uniform(-10, 10), rnd.choice((-1, 1)) * rnd.uniform(20, 40), 0)))
    for i in range(10):
        F.append(k.sphere(f"mound{i}", rnd.uniform(4, 9), (rnd.uniform(-35, 35), rnd.uniform(25, 50), -2), gm, seg=16,
                          scale=(1.6, 1, 0.5)))
    S.tag_all(k, F, "terrain")
    # Ghatotkacha (obsidian brute, gold trim), right of centre, mid distance
    obs = k.mat("obsidian", (0.02, 0.015, 0.025), rough=0.25, metal=0.4)
    gold = k.mat("goldtrim", (1.0, 0.75, 0.15), rough=0.3, metal=1.0, emit=(1.0, 0.7, 0.1), emit_strength=1.0)
    gh, gw = S.brute(k, (2.6, 4.5, 0), h=5.0, m=obs, dark=obs, face=-20, weapon="none")
    k.tag(gh, "ghatotkacha")
    for i, z in enumerate((2.0, 2.6, 3.1)):
        k.tag(k.torus(f"gtrim{i}", (0.84 + i * 0.1) * 1.25, 0.07, (2.6, 4.5, z * 1.25), gold, seg=32, minor=6), "ghatotkacha")
    # Karna, left foreground, lunging aside
    ka = k.hero("karna", (-1.6, -2.5, 0), 40, "sword_draw")
    k.tag(ka.rig, "karna")
    # tendrils: black ribbons with thin gold cores sweeping along the ground toward Karna, and up into the air
    blk = k.mat("tendril_blk", (0.004, 0.003, 0.005), rough=0.6, spec=0.2)
    gem = k.emission("tendril_gold", (1.0, 0.8, 0.15), 6)
    T = []
    src = Vector((2.2, 4.0, 2.6))
    for i in range(9):
        end = Vector((rnd.uniform(-5, 1), rnd.uniform(-5, 0), rnd.uniform(0.1, 3.5)))
        amp, w, lift = rnd.uniform(0.6, 1.4), rnd.uniform(0.25, 0.45), rnd.uniform(0.5, 2.0)
        T.append(S.tendril(k, src, end, blk, n=28, amp=amp, w=w, waves=1.5, seed=i, name=f"tdb{i}", lift=lift))
        T.append(S.tendril(k, src + Vector((0, -0.08, 0.02)), end + Vector((0, -0.08, 0.02)), gem, n=28, amp=amp, w=w * 0.07,
                           waves=1.5, seed=i, name=f"tdg{i}", lift=lift))
    S.tag_all(k, T, "tendrils")
    # violet portal swirl in the sky
    pc = Vector((-4, 40, 16))
    P = [k.halo(pc, 6.0, (0.6, 0.3, 1.0), 6.0, face_to=cam, rings=3, name="portal_halo")]
    pm = k.emission("portal_m", (0.75, 0.45, 1.0), 6)
    for i in range(5):
        a0 = i * 72
        P.append(k.smear((0, 0, 0), 2.0 + i * 0.9, a0, a0 + 220, width=0.5, color=(0.7, 0.4, 1.0), strength=5,
                         name=f"swirl{i}"))
        P[-1].location = pc
        P[-1].rotation_euler = (Vector(cam) - pc).to_track_quat("Z", "Y").to_euler()
    S.tag_all(k, P, "portal")
    # rose battle mist + lights
    k.tag(S.haze(k, "rose_mist", (0, 12, 1.5), 40, 5, cam, (1.0, 0.45, 0.6), 0.7, 1.4), "mist")
    k.sun(160, 25, color=(1.0, 0.5, 0.6), strength=3.0)
    k.light("AREA", (-6, -6, 4), color=(0.4, 0.9, 1.0), energy=700, size=4, target=(-1.6, -2.5, 1.2))
    k.light("POINT", (2.2, 3.0, 2.6), color=(1.0, 0.75, 0.2), energy=300, size=0.5)
    k.camera(cam, (0.3, 4, 2.6), lens=28, roll=-6)
    k.post(mist=(12, 60, (0.8, 0.3, 0.45), 0.4), bloom=0.7, posterize=10, ink=0.8, contrast=12, saturation=1.2, vignette=0.3)
