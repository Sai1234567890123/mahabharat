"""REF-0201 Pandava forest-sanctuary environment benchmark: from inside a dark mossy cave mouth we look out over a
sunlit valley of overgrown sandstone ruins (cylindrical towers, a domed shrine), waterfalls spilling off the cliffs,
rising valley mist and slate-blue misty peaks under a clear daylight sky. Hanging roots fringe the cave lip.
Photoreal UE5-style environment (no characters: the reel has none)."""
TITLE = "Cave-framed valley of overgrown ruins and waterfalls"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Dark mossy cave mouth framing the vista", src="start_beats / camera_angle", tags=["cave"], min=0.25),
    dict(item="Cylindrical ruined towers and a domed shrine (sandstone)", src="start_beats / end_beats", tags=["ruins"], min=0.06),
    dict(item="Waterfalls with soft spray", src="art_style / vfx_elements", tags=["waterfalls"], min=0.01),
    dict(item="Misty slate-blue peaks and clear sky", src="palette", tags=["peaks"], min=0.08),
    dict(item="Rising valley mist", src="vfx_elements", tags=["mist"], min=0.03),
    dict(item="Eye-level cave-framed vista", src="camera_angle", cam=dict(z_max=3.0, pitch_max=10, pitch_min=-10)),
    dict(item="Crisp daylight, misty valley haze, warm golden bounce on mossy stone", src="lighting", visual=True),
    dict(item="Warm sandstone ochre, deep moss green, misty slate-blue peaks, daylight sky blue", src="palette", visual=True),
]
VISUAL = {
    6: 'partial: crisp daylight and blue sky through the cave mouth, but no misty valley haze or warm golden bounce; ruins are blocky primitives and waterfalls read as flat white slabs',
    7: 'partial: ochre sandstone towers, slate-blue peaks and sky blue present; moss green only as thin bands, a flat white wall dominates the mid-ground',
}


def build(k):
    import sys, pathlib, random, math
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _s3 as S
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.2, 0.4, 0.75), horizon=(0.7, 0.8, 0.9), ground=(0.2, 0.18, 0.12), strength=1.2)
    k.ground(c1=(0.15, 0.17, 0.06), c2=(0.38, 0.33, 0.18), scale=0.3)
    cam = (0, -6, 1.7)
    k.sun(150, 35, color=(1.0, 0.88, 0.7), strength=2.6)
    rnd = random.Random(5)
    # cave mouth: dark mossy rock masses around the frame edges + hanging roots
    cave = k.mat_noise("cave", (0.02, 0.025, 0.012), (0.1, 0.1, 0.04), scale=3, rough=0.95, bump=0.8)
    C = []
    for sx in (-1, 1):                     # walls: inner edges at x = +-1.35 (3 m from the lens), wider mouth
        C.append(k.box(f"wall{sx}", (3.0, 2.5, 9), (sx * 2.85, -3, 2.0), cave, rot=(0, sx * 4, 0)))
        for j in range(3):
            C.append(k.sphere(f"lump{sx}{j}", rnd.uniform(0.45, 0.7), (sx * 1.45, -3.4, 0.6 + j * 1.3), cave, seg=14,
                              scale=(0.7, 0.6, 1.0)))
    C.append(k.box("floorlip", (6, 3, 1.4), (0, -3.5, 0.0), cave))
    C.append(k.box("roof", (8, 3, 3.0), (0, -3.2, 5.4), cave, rot=(6, 0, 0)))
    for sx in (-1, 1):
        C.append(k.sphere(f"corner{sx}", 0.8, (sx * 1.4, -3.3, 3.85), cave, seg=14, scale=(1.1, 0.6, 0.7)))
    root = k.mat("roots", (0.05, 0.04, 0.02), rough=0.9)
    for i in range(10):
        x = rnd.uniform(-1.2, 1.2)
        L = rnd.uniform(0.3, 1.0)
        C.append(k.ribbon(f"root{i}", [(x, -3.4, 3.95), (x + rnd.uniform(-0.08, 0.08), -3.4, 3.95 - L)], [0.035, 0.008], root,
                          up=(0, 1, 0)))
    S.tag_all(k, C, "cave")
    # valley ruins: cylindrical towers + domed shrine (sandstone, mossy)
    sand = k.mat_noise("sand", (0.4, 0.28, 0.15), (0.7, 0.55, 0.35), scale=2, rough=0.85, bump=0.5)
    moss = k.mat_noise("moss", (0.05, 0.12, 0.03), (0.18, 0.3, 0.08), scale=3, rough=0.9)
    R = []
    for i, (x, y, r, hgt) in enumerate(((-6, 40, 2.2, 18), (7, 48, 2.6, 24), (-14, 60, 3, 14), (2, 70, 2.0, 20))):
        R.append(k.cyl(f"tower{i}", r, hgt, (x, y, 0), sand, seg=16))
        R.append(k.cyl(f"tcap{i}", r * 1.15, 1.2, (x, y, hgt), moss, seg=16, r2=r * 0.4))
        for j in range(3):
            R.append(k.torus(f"tband{i}{j}", r * 1.02, 0.15, (x, y, hgt * (0.3 + j * 0.25)), moss, seg=24, minor=6))
    R.append(k.cyl("shrine", 4, 8, (0, 30, 0), sand, seg=20))
    R.append(k.sphere("dome", 4.2, (0, 30, 8), sand, seg=24, scale=(1, 1, 0.85)))
    R.append(k.box("plateau", (40, 30, 6), (0, 45, -1), moss))
    S.tag_all(k, R, "ruins")
    # cliffs with waterfalls + far peaks
    rock = k.mat_noise("cliff", (0.14, 0.15, 0.1), (0.3, 0.3, 0.22), scale=0.6, rough=0.9, bump=0.6)
    P = [k.mountains((0, 105, 0), 200, 75, depth=15, m=k.mat("peaks", (0.22, 0.3, 0.42), rough=0.9), seed=3, peaks=7),
         k.box("cliffL", (20, 20, 35), (-24, 70, 10), rock, rot=(0, 0, 12)),
         k.box("cliffR", (20, 20, 30), (26, 75, 10), rock, rot=(0, 0, -10))]
    S.tag_all(k, P, "peaks")
    wm = k.emission("water", (0.85, 0.92, 0.95), 2.5)
    W = []
    for i, (x, y, top) in enumerate(((-15.5, 57.5, 25), (17.5, 63.5, 24), (23.0, 63.0, 22))):
        W.append(k.ribbon(f"fall{i}", [(x, y, top), (x, y, top * 0.5), (x, y, 0)], [2.4, 3.0, 3.6], wm, up=(0, 1, 0)))
        W.append(S.haze(k, f"spray{i}", (x, y - 1, 2), 8, 4, cam, (0.9, 0.95, 1.0), 1.2, 1.5))
    S.tag_all(k, W, "waterfalls")
    M = [S.haze(k, f"mist{i}", (rnd.uniform(-10, 10), 35 + i * 12, 4 + i), 50, 8, cam, (0.85, 0.9, 0.95), 0.7, 1.4) for i in range(3)]
    S.tag_all(k, M, "mist")
    k.light("AREA", (0, -1, 3), color=(1.0, 0.75, 0.45), energy=25, size=3, target=(0, -3, 2))
    k.camera(cam, (0, 40, 7), lens=26)
    k.post(mist=(30, 180, (0.72, 0.8, 0.88), 0.3), bloom=0.4, contrast=10, saturation=1.05, vignette=0.3)
