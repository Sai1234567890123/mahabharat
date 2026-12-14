"""CON-0073 Symmetrical Sabha Fire-Altar Overhead (Hastinapur): high 60-degree symmetrical crane down the Kuru sabha,
bisected by a crimson carpet with the central fire altar; warm torch/lamp pools vs cool indigo shadow aisles; the seated
court in rows either side."""
import math
TITLE = "Symmetrical Sabha Fire-Altar Overhead"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Crimson carpet bisecting the hall down the centre", src="description", tags=["carpet"], min=0.03, where="center"),
    dict(item="Central fire altar with live flames", src="description / assets", tags=["altar"], min=0.008, where="center"),
    dict(item="Seated court in symmetrical rows either side", src="animation", tags=["court"], min=0.03),
    dict(item="Pillared sabha aisles (Sabha kit)", src="assets", tags=["pillars"], min=0.05),
    dict(item="High ~60 degree overhead central crane", src="camera", cam=dict(pitch_max=-50, z_min=10)),
    dict(item="Warm torch key pools vs deep indigo ambient aisles", src="lighting", visual=True),
    dict(item="Fiery orange / crimson vs icy blue, deep black palette with embers", src="style palette / vfx", visual=True),
]
VISUAL = {5: "pass: warm pools from the altar fire and aisle torches against cool indigo floor, walls and pillars, deep black behind the pillars; no blown glow balls", 6: "partial: crimson carpet, fire orange, indigo and black read with embers over the altar; the flame is a pale-orange cluster rather than licking tongues, icy cyan is faint, and the seated courtiers (baked copies of one seated rig) are small at this height"}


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
    brick = k.mat("kund", (0.2, 0.08, 0.04), rough=0.8)
    A = [k.box("kund0", (5.0, 5.0, 0.3), (0, 6, 0.15), brick), k.box("kund1", (4.0, 4.0, 0.3), (0, 6, 0.45), brick),
         k.box("kund2", (2.8, 2.8, 0.3), (0, 6, 0.75), k.mat("kund_dark", (0.12, 0.05, 0.03), rough=0.9))]
    import random
    rnd = random.Random(3)
    # flames: layered emissive tongues (orange outside, yellow core) at low strength so the fire keeps its shape
    outer = k.emission("flame_outer", (1.0, 0.26, 0.03), 5.0)
    inner = k.emission("flame_inner", (1.0, 0.7, 0.25), 5.0)
    for i in range(11):
        a = 2 * math.pi * i / 11
        rr = 0.55 if i % 2 else 0.35
        A.append(k.cyl(f"tongue{i}", rnd.uniform(0.3, 0.45), rnd.uniform(1.8, 3.0), (rr * math.cos(a), 6 + rr * math.sin(a), 0.9),
                       outer, seg=8, r2=0.0, rot=(rnd.uniform(-18, 18), rnd.uniform(-18, 18), 0)))
    for i in range(4):
        a = 2 * math.pi * i / 4 + 0.4
        A.append(k.cyl(f"core{i}", 0.16, rnd.uniform(0.9, 1.4), (0.15 * math.cos(a), 6 + 0.15 * math.sin(a), 0.9), inner,
                       seg=8, r2=0.0, rot=(rnd.uniform(-8, 8), rnd.uniform(-8, 8), 0)))
    for a in A:
        k.tag(a, "altar")
    k.tag(S.embers(k, (0, 6, 3.5), (1.5, 1.5, 2.5), n=90, color=(1.0, 0.5, 0.1), strength=30, seed=2), "embers")
    k.light("POINT", (0, 6, 3.6), color=(1.0, 0.45, 0.12), energy=1600, size=1.0).visible_camera = False
    # seated court: rows of cushioned courtiers, facing the aisle
    import _agent2
    king = k.hero("karna", (0, 30.2, 1.2), face=0, pose_name="seated", tag_name="court")
    meshes = _agent2.bake_hero(king)
    court = []
    for sx in (-1, 1):
        for row in range(2):
            for j in range(9):
                y = -4 + j * 3.6
                if abs(y - 6) < 2.6:
                    continue
                x = sx * (2.8 + row * 1.6)
                court.append(k.box(f"cush{sx}{row}{j}", (1.1, 1.1, 0.3), (x, y, 0.15), k.mat("cush", (0.45, 0.05, 0.05), 0.8)))
                # seated courtier: baked copy of the one seated rig, pushed back on the cushion (seated pose leans +Y local)
                off = -0.45 * sx
                court.append(_agent2.place_baked(meshes, (x + off, y, 0.3), face=-90 * sx, name=f"c{sx}{row}{j}"))
    for c in court:
        k.tag(c, "court")
    # torches along the aisles: warm pools
    tm = k.emission("torch_m", (1.0, 0.5, 0.12), 4.0)
    for j in range(8):
        y = -6 + j * 5
        for sx in (-1, 1):
            p = (sx * 6.7, y - 0.8, 4.0)
            k.tag(k.cyl(f"torch{sx}{j}", 0.12, 0.45, p, tm, seg=8, r2=0.0), "torches")
            k.light("POINT", (p[0] - 0.4 * sx, p[1], p[2] + 0.6), color=(1.0, 0.55, 0.2), energy=450, size=0.3).visible_camera = False
    # cool indigo/icy fill from high windows
    k.light("AREA", (0, 10, 18), color=(0.3, 0.42, 1.0), energy=9000, size=20, target=(0, 10, 0))
    k.light("SPOT", (0, 40, 14), color=(0.3, 0.75, 1.0), energy=20000, size=1, target=(0, 6, 0), spot=40)
    cam = (0, -2.5, 13.5)
    k.camera(cam, (0, 8, 0), lens=24)
    k.post(bloom=0.6, bloom_threshold=1.2, kuwahara=5, contrast=12, saturation=1.15, vignette=0.45)
