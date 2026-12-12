"""CON-0073 Symmetrical Sabha Fire-Altar Overhead (Hastinapur): high 60-degree symmetrical crane down the Kuru sabha,
bisected by a crimson carpet with the central fire altar; warm torch/lamp pools vs cool indigo shadow aisles; the seated
court in rows either side."""
import math
TITLE = "Symmetrical Sabha Fire-Altar Overhead"
TARGET_CELL = (0, 0)   # the reel's symmetrical red-carpet hall on the auditorium screen
CHECKLIST = [
    dict(item="Crimson carpet bisecting the hall down the centre", src="description", tags=["carpet"], min=0.03, where="center"),
    dict(item="Central fire altar with live flames", src="description / assets", tags=["altar"], min=0.008, where="center"),
    dict(item="Seated court in symmetrical rows either side", src="animation", tags=["court"], min=0.03),
    dict(item="Pillared sabha aisles (Sabha kit)", src="assets", tags=["pillars"], min=0.05),
    dict(item="High ~60 degree overhead central crane", src="camera", cam=dict(pitch_max=-50, z_min=10)),
    dict(item="Warm torch key pools vs deep indigo ambient aisles", src="lighting", visual=True),
    dict(item="Fiery orange / crimson vs icy blue, deep black palette with embers", src="style palette / vfx", visual=True),
]
VISUAL = {5: "partial: warm torch pools down both aisles and a hot altar centre; indigo reads on walls/floor but the torch glare is stronger than the text's deep indigo", 6: "partial: crimson carpet, fire orange and indigo-black read; icy cyan only faint (spot from the far end), no lightning since the text is a still ritual"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _s3 as S
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.004, 0.005, 0.02), horizon=(0.01, 0.012, 0.04), ground=(0.0, 0.0, 0.0), strength=0.5)
    floor = k.mat_noise("floor", (0.03, 0.035, 0.07), (0.06, 0.06, 0.11), scale=2.0, rough=0.35, bump=0.1)
    k.tag(k.plane("floor", 40, 70, (0, 10, 0), floor), "floor")
    carpet = k.mat_noise("carpet", (0.35, 0.015, 0.02), (0.55, 0.05, 0.03), scale=8, rough=0.9, bump=0.05)
    k.tag(k.box("carpet", (3.0, 60, 0.04), (0, 10, 0.02), carpet), "carpet")
    gold = k.mat("gold", (0.9, 0.6, 0.25), rough=0.3, metal=1.0)
    for sx in (-1, 1):
        k.tag(k.box(f"border{sx}", (0.18, 60, 0.05), (sx * 1.55, 10, 0.03), gold), "carpet")
    # pillars + upper walls (indigo stone)
    stone = k.mat_noise("stone", (0.05, 0.06, 0.12), (0.1, 0.1, 0.18), scale=3, rough=0.6)
    P = []
    for j in range(8):
        y = -6 + j * 5
        for sx in (-1, 1):
            P.append(k.pillar((sx * 7.5, y, 0), h=9, r=0.55, m=stone, name=f"pil{sx}{j}"))
    for p in P:
        k.tag(p, "pillars")
    for sx in (-1, 1):
        k.tag(k.box(f"wall{sx}", (0.6, 60, 12), (sx * 12, 10, 6), stone), "pillars")
    k.tag(k.box("backwall", (26, 0.6, 14), (0, 36, 7), stone), "pillars")
    # throne dais at the far end
    k.tag(k.box("dais", (8, 4, 1.2), (0, 31, 0.6), gold), "pillars")
    k.tag(k.box("throne", (1.6, 1.2, 2.4), (0, 31.5, 2.4), k.mat("throne", (0.8, 0.45, 0.12), 0.3, metal=1.0)), "pillars")
    # fire altar (square kund, stepped) with flames at centre
    brick = k.mat("kund", (0.35, 0.17, 0.08), rough=0.8)
    A = [k.box("kund0", (5.0, 5.0, 0.3), (0, 6, 0.15), brick), k.box("kund1", (4.0, 4.0, 0.3), (0, 6, 0.45), brick),
         k.box("kund2", (2.8, 2.8, 0.3), (0, 6, 0.75), gold)]
    fl = k.glow_falloff("flame_m", (1.0, 0.45, 0.08), 30, 1.2)
    core = k.glow_falloff("flame_core", (1.0, 0.85, 0.4), 50, 1.0)
    import random
    rnd = random.Random(3)
    for i in range(9):
        x, y = rnd.uniform(-0.6, 0.6), 6 + rnd.uniform(-0.6, 0.6)
        h = rnd.uniform(1.0, 2.2)
        k.tag(k.sphere(f"fl{i}", 0.35, (x, y, 0.9 + h * 0.5), fl, seg=16, scale=(1, 1, h / 0.7)), "glow")
    k.tag(k.sphere("flcore", 0.4, (0, 6, 1.3), core, seg=16, scale=(1, 1, 1.6)), "glow")
    solid = k.emission("flame_solid", (1.0, 0.55, 0.12), 25)
    for i in range(7):
        a = 2 * math.pi * i / 7
        A.append(k.cyl(f"tongue{i}", 0.3, rnd.uniform(1.4, 2.4), (0.45 * math.cos(a), 6 + 0.45 * math.sin(a), 0.9), solid,
                       seg=8, r2=0.0, rot=(rnd.uniform(-12, 12), rnd.uniform(-12, 12), 0)))
    for a in A:
        k.tag(a, "altar")
    k.tag(S.embers(k, (0, 6, 3.5), (1.5, 1.5, 2.5), n=90, color=(1.0, 0.5, 0.1), strength=30, seed=2), "embers")
    k.light("POINT", (0, 6, 2.2), color=(1.0, 0.5, 0.15), energy=3500, size=1.0)
    # seated court: rows of cushioned courtiers, facing the aisle
    robe_cols = [(0.6, 0.35, 0.1), (0.5, 0.08, 0.06), (0.75, 0.6, 0.35), (0.2, 0.25, 0.45)]
    court = []
    for sx in (-1, 1):
        for row in range(2):
            for j in range(9):
                y = -4 + j * 3.6
                if abs(y - 6) < 2.6:
                    continue
                m = k.mat(f"robe{sx}{row}{j}", robe_cols[(j + row) % 4], 0.7)
                x = sx * (2.8 + row * 1.6)
                court.append(k.box(f"cush{sx}{row}{j}", (1.1, 1.1, 0.3), (x, y, 0.15), k.mat("cush", (0.45, 0.05, 0.05), 0.8)))
                court.append(S.figure(k, (x, y, -0.25), m, face=-90 * sx, h=1.75, robe=True, arms="fold", name=f"c{sx}{row}{j}"))
    for c in court:
        k.tag(c, "court")
    # torches along the aisles: warm pools
    tm = k.glow_falloff("torch_m", (1.0, 0.55, 0.15), 15, 1.0)
    for j in range(8):
        y = -6 + j * 5
        for sx in (-1, 1):
            p = (sx * 6.7, y - 0.8, 4.0)
            k.tag(k.sphere(f"torch{sx}{j}", 0.22, p, tm, seg=12, scale=(1, 1, 1.6)), "torches")
            k.light("POINT", p, color=(1.0, 0.55, 0.2), energy=220, size=0.3)
    # cool indigo/icy fill from high windows
    k.light("AREA", (0, 10, 18), color=(0.3, 0.45, 1.0), energy=4000, size=20, target=(0, 10, 0))
    k.light("SPOT", (0, 40, 14), color=(0.3, 0.75, 1.0), energy=20000, size=1, target=(0, 6, 0), spot=40)
    cam = (0, -5, 22)
    k.camera(cam, (0, 8, 0), lens=24)
    k.post(bloom=0.6, bloom_threshold=1.2, kuwahara=5, contrast=12, saturation=1.15, vignette=0.45)
