"""REF-0146 Maya-Sabha illusion / fierce Bhairava manifestation: at night in a mossy Kerala-style stone temple court,
three tall dark-robed deity figures with ornate circular crimson-and-gold halos, glowing red eyes and ember fire at
their chests stand behind a blood-red pool; prismatic emerald, magenta and cyan beams erupt behind them through
neon mist. Imposing low symmetrical angle. Figures are primitives (no rig fits)."""
TITLE = "Bhairava trio: haloed deities over the blood-red pool in neon temple fog"
TARGET_CELL = (8, 9)
CHECKLIST = [
    dict(item="Three imposing deity figures with ornate circular halos", src="end_beats", tags=["deities"], min=0.08, where="center"),
    dict(item="Glowing eyes and chest ember flames", src="vfx_elements", tags=["eyes_fire"], min=0.002),
    dict(item="Prismatic emerald / magenta / cyan god-ray beams behind", src="end_beats / vfx_elements", tags=["beams"], min=0.05),
    dict(item="Blood-red reflecting pool in the foreground", src="middle_beats / mahabharata_application", tags=["pool"], min=0.05, where="lower_third"),
    dict(item="Mossy stone temple architecture", src="art_style / start_beats", tags=["temple"], min=0.1),
    dict(item="Imposing low symmetrical angle", src="camera_angle", cam=dict(z_max=1.2, pitch_min=0)),
    dict(item="High-contrast magenta, crimson and neon emerald volumetric fog with emissive glare", src="lighting", visual=True),
    dict(item="Mossy stone grey, blood crimson, neon emerald, electric magenta/cyan, white core", src="palette", visual=True),
]
VISUAL = {6: "pass: high-contrast magenta / emerald / cyan beams and fog light with a blazing white core behind the trio", 7: "partial: crimson pool with reflections, emerald/magenta/cyan neon, white core and mossy stone read, but the lower fifth of the frame is an unlit black foreground and the beams are far more saturated than the reel's teal haze; vs_target_cell 25.6 (gate fail)"}


def build(k):
    import sys, pathlib, random, math
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _s3 as S
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.04, 0.05), horizon=(0.03, 0.12, 0.12), ground=(0.02, 0.04, 0.04), strength=1.0)
    k.ground(c1=(0.03, 0.06, 0.05), c2=(0.1, 0.16, 0.12), scale=1.0)
    cam = (0, -9.5, 1.15)
    stone = k.mat_noise("stone", (0.12, 0.14, 0.13), (0.3, 0.33, 0.3), scale=3, rough=0.85, bump=0.6)
    moss = k.mat_noise("moss", (0.03, 0.12, 0.05), (0.1, 0.25, 0.1), scale=4, rough=0.9, bump=0.5)
    T = []
    for sx in (-1, 1):                         # pillared side galleries + sloped tiers (Kerala temple)
        for i in range(4):
            T.append(k.pillar((sx * 4.2, 1 + i * 2.6, 0), h=4.5, r=0.3, m=stone, bands=3, name=f"pil{sx}{i}"))
        T.append(k.box(f"roof{sx}", (3.4, 12, 0.5), (sx * 5.2, 5, 4.8), moss, rot=(0, sx * 18, 0)))
        T.append(k.box(f"plinth{sx}", (3.0, 12, 0.6), (sx * 5.0, 5, 0.3), stone))
    T.append(k.box("backwall", (14, 1, 9), (0, 10, 4.5), stone))
    T.append(k.box("gopura", (8, 1.2, 2.5), (0, 9.8, 8.5), moss))
    for i in range(3):
        T.append(k.box(f"tier{i}", (9 - i * 2, 1.4, 0.5), (0, 9.6, 9.9 + i * 0.9), stone))
    for nm, sz, lc in (("rim_f", (8.6, 0.5, 0.3), (0, -6.2, 0.15)), ("rim_b", (8.6, 0.5, 0.3), (0, 1.2, 0.15)),
                       ("rim_l", (0.5, 7.9, 0.3), (-4.05, -2.5, 0.15)), ("rim_r", (0.5, 7.9, 0.3), (4.05, -2.5, 0.15))):
        T.append(k.box(nm, sz, lc, stone))
    S.tag_all(k, T, "temple")
    pool = k.plane("pool", 7.6, 7.0, (0, -2.5, 0.22), k.mat("blood", (0.35, 0.0, 0.01), rough=0.05, spec=1.0,
                                                          emit=(0.8, 0.02, 0.05), emit_strength=1.5))
    k.tag(pool, "pool")
    # three deities
    robe = k.mat("robe", (0.02, 0.025, 0.03), rough=0.5)
    halo_m = k.mat("halo_red", (0.8, 0.05, 0.05), rough=0.4, metal=0.5, emit=(1.0, 0.1, 0.08), emit_strength=2.0)
    gold = k.mat("halo_gold", (1.0, 0.7, 0.2), rough=0.3, metal=1.0, emit=(1.0, 0.6, 0.1), emit_strength=1.0)
    eye = k.emission("eyes", (1.0, 0.1, 0.05), 40)
    fire = k.emission("chestfire", (1.0, 0.45, 0.1), 25)
    D, E = [], []
    for i, x in enumerate((-1.7, 0.0, 1.7)):
        y = 3.0 + (0.4 if i != 1 else 0)
        hgt = 3.0 if i == 1 else 2.7
        D.append(S.figure(k, (x, y, 0), robe, h=hgt, robe=True, arms="down", name=f"deity{i}", crown=True, hair=True))
        hc = (x, y + 0.35, hgt * 0.93)
        D.append(S.ornate_halo(k, hc, 0.95 * hgt / 2.7, cam, gold, teeth=28, name=f"prabha{i}", inner=halo_m))
        for sx in (-1, 1):
            E.append(k.sphere(f"eye{i}{sx}", 0.035, (x + sx * 0.06 * hgt / 1.75, y - 0.12 * hgt / 1.75, 1.62 * hgt / 1.75), eye, seg=8))
        E.append(S.embers(k, (x, y - 0.3, 1.0 * hgt / 1.75), (0.18, 0.05, 0.25), n=40, color=(1.0, 0.45, 0.1), strength=30,
                          seed=i, name=f"fire{i}", streak=0.2, dirn=(0, 0, 1)))
        E.append(S.haze(k, f"fireglow{i}", (x, y - 0.35, 1.0 * hgt / 1.75), 0.6, 0.8, cam, (1.0, 0.4, 0.1), 1.5, 1.3))
        k.light("POINT", (x, y - 0.6, 1.0 * hgt / 1.75), color=(1.0, 0.45, 0.15), energy=60, size=0.2)
    S.tag_all(k, D, "deities")
    S.tag_all(k, E, "eyes_fire")
    # prismatic beams fanning up behind
    B = []
    for j, (col, ang) in enumerate((((0.1, 1.0, 0.35), 0), ((1.0, 0.1, 0.6), -14), ((0.2, 0.8, 1.0), 14),
                                     ((1.0, 0.15, 0.15), -26), ((0.3, 1.0, 0.6), 26))):
        tgt = (math.sin(math.radians(ang)) * 30, 9.5, 30)
        B += k.light_rays((0, 9.4, 1.5), tgt, n=3, length=30, spread=3, width=(0.4, 1.4), color=col, strength=2.5, seed=j,
                          name=f"beam{j}")
    B.append(S.haze(k, "core", (0, 9.2, 3.0), 5, 7, cam, (1.0, 0.9, 0.95), 3.0, 1.2))
    S.tag_all(k, B, "beams")
    # neon fog cards
    S.tag_all(k, [S.haze(k, "fog_g", (-3, 5, 1.2), 10, 3, cam, (0.1, 0.9, 0.6), 0.8, 1.5),
                  S.haze(k, "fog_m", (3, 6, 1.5), 10, 3, cam, (1.0, 0.1, 0.4), 0.8, 1.5)], "fog")
    k.light("AREA", (-5, 2, 4), color=(0.1, 1.0, 0.5), energy=900, size=4, target=(0, 3, 1.5))
    k.light("AREA", (5, 2, 4), color=(1.0, 0.1, 0.4), energy=900, size=4, target=(0, 3, 1.5))
    k.light("AREA", (0, -6, 3), color=(0.2, 0.8, 1.0), energy=250, size=5, target=(0, 3, 1.5))
    k.camera(cam, (0, 3, 1.9), lens=30)
    k.post(mist=(8, 30, (0.05, 0.35, 0.3), 0.35), bloom=0.9, contrast=12, saturation=1.2, vignette=0.35)
