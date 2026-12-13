"""REF-0278 Title / end-credit craft piece: a finished string-art Karna on a framed birch-wood panel standing on a
studio easel; brass nails outline the figure, charcoal thread criss-crosses the armoured chest, crimson / rust /
saffron threads sweep the flowing dhoti, and a golden Surya sun-halo ring of radial brass threads crowns his head.
Straight-on easel view in soft warm daylight. All threads are thin 3D ribbons between nail points (our own design)."""
TITLE = "String-art Karna with golden Surya halo on a birch panel easel"
TARGET_CELL = (8, 4)
CHECKLIST = [
    dict(item="Golden sun-halo ring of brass thread around the head", src="end_beats / palette", tags=["halo"], min=0.03),
    dict(item="Charcoal criss-crossed chest armour threads", src="start_beats / middle_beats", tags=["armour"], min=0.015),
    dict(item="Crimson / rust / saffron thread dhoti drapery", src="middle_beats / palette", tags=["dhoti"], min=0.02),
    dict(item="Birch-wood panel with brass nails", src="art_style", tags=["panel"], min=0.25),
    dict(item="Framed piece on a wooden studio easel", src="end_beats / camera_angle", tags=["easel"], min=0.03),
    dict(item="Straight-on studio easel angle", src="camera_angle", cam=dict(pitch_min=-6, pitch_max=6)),
    dict(item="Soft warm natural studio daylight with gentle shadows on birch grain", src="lighting", visual=True),
    dict(item="Birch cream, charcoal black, crimson/vermilion, saffron, brass gold", src="palette", visual=True),
]
VISUAL = {
    6: 'partial: soft even studio light with gentle shadows, but it is neutral-cool grey, not warm, and the birch grain is not visible',
    7: 'pass: cream panel with charcoal, vermilion, saffron and brass-gold thread; the frame is grey rather than birch',
}


def _threads(k, name, pairs, m, y, w=0.0035):
    P = [k.ribbon(f"{name}{i}", [(a[0], y, a[1]), (b[0], y, b[1])], [w, w], m, up=(0, 1, 0)) for i, (a, b) in enumerate(pairs)]
    return k.join(P, name)


def build(k):
    import sys, pathlib, random, math
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _s3 as S
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.55, 0.5, 0.45), horizon=(0.7, 0.62, 0.52), ground=(0.3, 0.25, 0.2), strength=0.8)
    rnd = random.Random(7)
    # studio: wall + floor
    k.tag(k.plane("wall", 12, 8, (0, 1.2, 2.5), k.mat_noise("wallm", (0.32, 0.28, 0.24), (0.45, 0.4, 0.34), scale=2, rough=0.9),
                  rot=(90, 0, 0)), "studio")
    k.tag(k.plane("floor", 12, 8, (0, -2, 0), k.mat_noise("floorm", (0.25, 0.16, 0.1), (0.4, 0.27, 0.16), scale=1.5, rough=0.6)), "studio")
    # easel
    wood = k.mat_noise("easelwood", (0.3, 0.18, 0.08), (0.5, 0.32, 0.15), scale=6, rough=0.6)
    E = [k.box("leg_l", (0.06, 0.06, 2.6), (-0.55, 0.15, 1.25), wood, rot=(0, -8, 0)),
         k.box("leg_r", (0.06, 0.06, 2.6), (0.55, 0.15, 1.25), wood, rot=(0, 8, 0)),
         k.box("mast", (0.07, 0.06, 2.9), (0, 0.2, 1.45), wood),
         k.box("ledge", (1.3, 0.12, 0.06), (0, -0.05, 0.42), wood)]
    S.tag_all(k, E, "easel")
    # framed birch panel (XZ plane, centre z=1.25)
    W, H, cz = 1.05, 1.45, 1.2
    birch = k.mat_noise("birch", (0.78, 0.66, 0.48), (0.92, 0.82, 0.64), scale=18, rough=0.55, bump=0.05)
    fr = k.mat("frame", (0.06, 0.05, 0.04), rough=0.5)
    pnl = [k.box("panel", (W, 0.03, H), (0, 0, cz), birch)]
    for nm, sz, lc in (("ft", (W + 0.1, 0.05, 0.05), (0, -0.01, cz + H / 2 + 0.025)), ("fb", (W + 0.1, 0.05, 0.05), (0, -0.01, cz - H / 2 - 0.025)),
                       ("fl", (0.05, 0.05, H), (-W / 2 - 0.025, -0.01, cz)), ("fr", (0.05, 0.05, H), (W / 2 + 0.025, -0.01, cz))):
        pnl.append(k.box(nm, sz, lc, fr))
    S.tag_all(k, pnl, "panel")
    y = -0.02
    brass = k.mat("brass", (0.85, 0.6, 0.25), rough=0.3, metal=1.0)
    gold = k.mat("goldthread", (1.0, 0.72, 0.2), rough=0.4, metal=0.6)
    char = k.mat("charthread", (0.04, 0.04, 0.05), rough=0.6)
    reds = [k.mat(f"red{i}", c, rough=0.6) for i, c in enumerate(((0.6, 0.03, 0.02), (0.75, 0.15, 0.03), (0.9, 0.4, 0.05)))]
    skin = k.mat("skinthread", (0.45, 0.3, 0.2), rough=0.6)
    hx, hz = 0.0, cz + 0.42                      # head centre
    # halo: radial brass threads between inner and spiky outer nail rings
    inner = [(hx + math.cos(a) * 0.2, hz + math.sin(a) * 0.2) for a in [i * 2 * math.pi / 40 for i in range(40)]]
    outer = [(hx + math.cos(a) * (0.33 + (0.07 if i % 2 else 0)), hz + math.sin(a) * (0.33 + (0.07 if i % 2 else 0)))
             for i, a in enumerate([i * 2 * math.pi / 40 for i in range(40)])]
    pairs = [(inner[i], outer[(i + rnd.randint(-2, 2)) % 40]) for i in range(40) for _ in range(2)]
    pairs += [(outer[i], outer[(i + 3) % 40]) for i in range(40)]
    k.tag(_threads(k, "halo", pairs, gold, y, 0.006), "halo")
    # head + hair (dark), face (skin)
    face = [(hx + math.cos(a) * 0.07, hz + math.sin(a) * 0.09) for a in [i * 0.4 for i in range(16)]]
    hair = [(hx + rnd.uniform(-0.16, 0.16), hz + rnd.uniform(-0.18, 0.12)) for _ in range(30)]
    k.tag(_threads(k, "face", [(face[i], face[(i + 7) % 16]) for i in range(16)], skin, y, 0.005), "halo")
    k.tag(_threads(k, "hair", [(hair[i], hair[(i + 5) % 30]) for i in range(30)], char, y - 0.002), "armour")
    # chest armour: trapezoid criss-cross in charcoal
    def edge(p, q, n):
        return [(p[0] + (q[0] - p[0]) * t / n, p[1] + (q[1] - p[1]) * t / n) for t in range(n + 1)]
    L = edge((-0.2, hz - 0.14), (-0.14, hz - 0.5), 12)
    R = edge((0.2, hz - 0.14), (0.14, hz - 0.5), 12)
    pairs = [(L[i], R[(i + 4) % 13]) for i in range(13)] + [(R[i], L[(i + 4) % 13]) for i in range(13)] + \
            [(L[i], R[i]) for i in range(13)]
    k.tag(_threads(k, "armour", pairs, char, y, 0.008), "armour")
    k.tag(_threads(k, "lotus", [((0, hz - 0.22), (rnd.uniform(-0.06, 0.06), hz - 0.3 + rnd.uniform(-0.04, 0.04))) for _ in range(14)],
                   gold, y - 0.003, 0.006), "armour")
    # outstretched arms (skin threads)
    for sx in (-1, 1):
        A = edge((sx * 0.2, hz - 0.16), (sx * 0.46, hz - 0.05), 8)
        B = edge((sx * 0.18, hz - 0.26), (sx * 0.46, hz - 0.12), 8)
        k.tag(_threads(k, f"arm{sx}", [(A[i], B[(i + 1) % 9]) for i in range(9)] + [(A[i], B[i]) for i in range(9)], skin, y, 0.006), "armour")
    # dhoti: flaring crimson / rust / saffron strands, swept to the right
    top = edge((-0.15, hz - 0.5), (0.15, hz - 0.5), 16)
    bot = edge((-0.25, cz - 0.62), (0.4, cz - 0.6), 24)
    pairs = []
    for c in range(3):
        pairs.append([(top[rnd.randint(0, 16)], bot[rnd.randint(0, 24)]) for _ in range(30)])
    for c in range(3):
        k.tag(_threads(k, f"dhoti{c}", pairs[c], reds[c], y - 0.001 * c, 0.007), "dhoti")
    # brass nails along the outlines
    nails = [p for p in outer + inner + L + R + top + bot]
    k.tag(k.join([k.sphere(f"nail{i}", 0.005, (p[0], y - 0.004, p[1]), brass, seg=6) for i, p in enumerate(nails)], "nails"), "panel")
    k.light("AREA", (-1.8, -2.4, 2.6), color=(1.0, 0.92, 0.8), energy=260, size=2.0, target=(0, 0, cz))
    k.light("AREA", (2.0, -2.0, 1.5), color=(1.0, 0.85, 0.7), energy=80, size=2.0, target=(0, 0, cz))
    k.camera((0, -3.2, 1.25), (0, 0, 1.25), lens=50)
    k.post(bloom=0.2, contrast=6, saturation=1.05, vignette=0.25)
