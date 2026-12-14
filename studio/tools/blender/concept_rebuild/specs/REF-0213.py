"""REF-0213 Celestial astra duel (Indrastra lightning vs a cyan-blade defender): the armoured rakshasa-lord hovers
above a circular runic arena in a ruined pillared temple and calls down a colossal violet lightning pillar that
cracks the stone floor into glowing ember-orange fissures; Arjuna (rig) braces in the foreground with an ice-cyan
blade trail. Twilight stone, smoke, debris. High-gloss CG donghua look."""
TITLE = "Violet lightning pillar cracks the runic arena; Arjuna braces with a cyan blade"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Colossal vertical violet lightning pillar", src="middle_beats / end_beats / vfx_elements", tags=["pillar_bolt"], min=0.06),
    dict(item="Circular runic arena decal", src="end_beats / vfx_elements", tags=["runes"], min=0.02),
    dict(item="Glowing ember-orange lava fissures in the floor", src="end_beats / palette", tags=["fissures"], min=0.01),
    dict(item="Hero with crisp ice-cyan blade trail", src="start_beats / palette", tags=["hero"], min=0.03),
    dict(item="Armoured villain hovering above the arena", src="end_beats", tags=["villain"], min=0.01),
    dict(item="Ruined temple colonnade and stone", src="start_beats / palette", tags=["temple"], min=0.08),
    dict(item="Moody twilight stone overpowered by neon violet / cyan bursts and magma glow", src="lighting", visual=True),
    dict(item="Charcoal stone, obsidian armour, electric violet, ice-cyan, ember-orange", src="palette", visual=True),
]
VISUAL = {6: "partial: violet pillar and cyan blade arc dominate, but the stone washes lilac instead of moody twilight and the magma glow is faint", 7: "partial: electric violet and ice-cyan read strongly; stone is lilac not charcoal, ember-orange is thin threads, obsidian villain is mostly cut by the top edge"}


def build(k):
    import sys, pathlib, random, math
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _s3 as S
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.12, 0.18), horizon=(0.38, 0.32, 0.3), ground=(0.1, 0.08, 0.07), strength=1.0)
    k.ground(c1=(0.08, 0.075, 0.07), c2=(0.25, 0.22, 0.2), scale=0.4, bump=0.6)
    cam = (2.2, -7.0, 4.2)
    rnd = random.Random(6)
    stone = k.mat_noise("stone", (0.18, 0.15, 0.12), (0.45, 0.38, 0.3), scale=2, rough=0.8, bump=0.5)
    T = []
    for sx in (-1, 1):
        for i in range(5):
            T.append(k.pillar((sx * (9 + i * 0.5), 2 + i * 5, 0), h=12, r=0.8, m=stone, bands=4, name=f"col{sx}{i}"))
    T.append(k.box("lintelL", (2, 26, 1.5), (-10, 12, 12.6), stone))
    T.append(k.box("lintelR", (2, 26, 1.5), (11, 12, 12.6), stone))
    for i in range(20):
        T.append(k.box(f"deb{i}", [rnd.uniform(0.2, 0.9)] * 3, (rnd.uniform(-7, 7), rnd.uniform(-3, 10), 0.2), stone,
                       rot=(rnd.uniform(0, 60), rnd.uniform(0, 60), rnd.uniform(0, 90))))
    S.tag_all(k, T, "temple")
    # runic arena circle
    vio = k.emission("vio", (0.6, 0.3, 1.0), 10)
    ctr = Vector((0, 8, 0.03))
    R = [k.torus(f"rune{i}", r, 0.28, tuple(ctr), vio, seg=96, minor=4, scale=(1, 1, 0.1)) for i, r in enumerate((2.0, 3.4, 4.2, 5.2))]
    for i in range(12):
        a = i * math.pi / 6
        p0 = ctr + Vector((math.cos(a) * 2.0, math.sin(a) * 2.0, 0.01))
        p1 = ctr + Vector((math.cos(a + 0.5) * 3.4, math.sin(a + 0.5) * 3.4, 0.01))
        R.append(k.ribbon(f"spoke{i}", [p0, p1], [0.26, 0.26], vio, up=(0, 0, 1)))
    S.tag_all(k, R, "runes")
    # lava fissures radiating from the strike
    lava = k.emission("lava", (1.0, 0.35, 0.05), 12)
    L = []
    for i in range(14):
        a = rnd.uniform(0, 6.28)
        pts, p = [], ctr + Vector((0, 0, 0.02))
        for j in range(7):
            pts.append(tuple(p))
            a += rnd.uniform(-0.5, 0.5)
            p = p + Vector((math.cos(a), math.sin(a), 0)) * rnd.uniform(0.6, 1.3)
        L.append(k.ribbon(f"fis{i}", pts, [0.42 - j * 0.05 for j in range(7)], lava, up=(0, 0, 1)))
    S.tag_all(k, L, "fissures")
    k.light("POINT", tuple(ctr + Vector((0, -2, 0.5))), color=(1.0, 0.4, 0.1), energy=1500, size=2)
    # lightning pillar
    bm = k.emission("bolt", (0.75, 0.55, 1.0), 30)
    B = [S.bolt(k, (rnd.uniform(-0.5, 0.5), 8, 30), (rnd.uniform(-0.6, 0.6), 8, 0), 18, 0.7, bm, seed=i, w=0.25) for i in range(6)]
    B.append(S.haze(k, "pillar_glow", (0, 8, 8), 3.6, 22, cam, (0.6, 0.35, 1.0), 1.4, 1.3))  # 2.5 blew out to a white column
    B.append(S.haze(k, "impact", (0, 8, 0.8), 4.0, 2.0, cam, (0.85, 0.7, 1.0), 1.5, 1.3))  # was a white disc hiding the runes
    S.tag_all(k, B, "pillar_bolt")
    k.light("POINT", (0, 7, 4), color=(0.6, 0.35, 1.0), energy=2500, size=1.5)
    # villain hovering above
    obs = k.mat("obs", (0.03, 0.02, 0.05), rough=0.3, metal=0.5, emit=(0.4, 0.1, 0.8), emit_strength=0.4)
    v, _ = S.brute(k, (1.6, 9, 8.0), h=3.6, m=obs, face=-10, weapon="none", raise_arm=True)
    k.tag(v, "villain")
    # hero, foreground left, cyan blade trail
    h = k.hero("arjuna", (0.1, -3.0, 0), 25, "sword_draw")  # nearer and off the frame edge (was cut at 0.023)
    k.tag(h.rig, "hero")
    hp = S.hand_pos(h, "R")
    sw = k.sword(tuple(hp), length=1.0, m=k.mat("cyanblade", (0.4, 0.9, 1.0), emit=(0.3, 0.9, 1.0), emit_strength=8), rot=(0, 35, 0))
    k.tag(sw, "hero")
    k.tag(k.smear(tuple(hp + Vector((0.2, 0, -0.3))), 1.1, -40, 120, width=0.22, color=(0.45, 0.95, 1.0), strength=8,
                  plane_rot=(80, 0, 20)), "hero")
    k.light("AREA", (-4, -6, 3), color=(0.4, 0.8, 1.0), energy=400, size=3, target=(-1.6, -2.5, 1.2))
    sm = k.mat_noise("smk", (0.15, 0.13, 0.13), (0.4, 0.35, 0.33), scale=0.5, rough=1)
    S.tag_all(k, [k.sphere(f"smoke{i}", rnd.uniform(3, 6), (rnd.uniform(-20, 20), rnd.uniform(25, 40), rnd.uniform(0, 8)), sm, seg=14)
                  for i in range(10)], "smoke")
    k.camera(cam, (0, 5, 1.5), lens=26, roll=-5)  # aim lower: Arjuna's feet were cut by the bottom edge
    k.post(mist=(15, 70, (0.4, 0.34, 0.34), 0.3), bloom=0.9, contrast=14, saturation=1.1, vignette=0.35)
