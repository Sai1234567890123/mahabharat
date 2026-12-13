"""REF-0338 Ink-projection diorama for a stylised episode (the Lakshagriha escape tunnel under Varanavata): fixed
high-angle isometric ortho view of modular stone floor tiles, low walls and carved pillars, a hand-drawn-style amber
brazier flame lighting a warm pool, a teal glowing chasm cutting the floor, a crimson banner, depth fog; flat
ink-styled materials with a bold ink outline post (projection look on simple proxy geometry)."""
TITLE = "Isometric ink diorama: Lakshagriha tunnel with brazier and teal chasm"
TARGET_CELL = (7, 1)
CHECKLIST = [
    dict(item="Modular stone floor tiles and low walls (simple proxy geometry)", src="middle_beats", tags=["tiles"], min=0.3),
    dict(item="Carved pillars / shelves", src="start_beats", tags=["props"], min=0.04),
    dict(item="Hand-drawn amber brazier flame with warm light pool", src="middle_beats / vfx_elements", tags=["brazier"], min=0.005),
    dict(item="Teal glowing chasm / abyss", src="lighting / palette", tags=["chasm"], min=0.04),
    dict(item="Deep crimson banner", src="palette", tags=["banner"], min=0.005),
    dict(item="Fixed high-angle isometric orthographic view", src="camera_angle", cam=dict(pitch_max=-25)),
    dict(item="Flat ink textures lit by warm amber brazier light, cool teal chasm glow, depth fog", src="lighting", visual=True),
    dict(item="Charcoal ink, muted stone grey, amber torchlight, teal mist, crimson banners, olive moss", src="palette", visual=True),
]
VISUAL = {6: "pending", 7: "pending"}


def build(k):
    import sys, pathlib, random, math
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _s3 as S
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.05, 0.08, 0.08), horizon=(0.08, 0.12, 0.11), ground=(0.04, 0.05, 0.05), strength=0.6)
    rnd = random.Random(4)
    stone = [k.mat_noise(f"tile{i}", (0.28 + i * 0.03, 0.3 + i * 0.03, 0.26), (0.45 + i * 0.03, 0.47, 0.4), scale=3, rough=0.9, bump=0.3)
             for i in range(3)]
    wallm = k.mat_noise("wallm", (0.12, 0.13, 0.12), (0.25, 0.27, 0.24), scale=2, rough=0.9, bump=0.5)
    T = []
    for ix in range(-6, 7):
        for iy in range(-8, 9):
            if -1 <= ix <= 0 and -8 <= iy <= 2:      # chasm cut
                continue
            T.append(k.box(f"t{ix}_{iy}", (0.96, 0.96, 0.3), (ix * 1.0, iy * 1.0, -0.15 + rnd.uniform(-0.02, 0.02)), stone[(ix + iy) % 3]))
    for i in range(-6, 7):
        T.append(k.box(f"wn{i}", (1.0, 0.6, 1.4 if i % 3 else 2.2), (i, 8.8, 0.7), wallm))
    for j in range(-8, 9):
        T.append(k.box(f"ww{j}", (0.6, 1.0, 1.4 if j % 3 else 2.2), (-6.8, j, 0.7), wallm))
    S.tag_all(k, [k.join(T, "tiles")], "tiles")
    # pillars and a shelf
    P = [k.pillar((x, y, 0), h=2.6, r=0.3, m=wallm, bands=3, name=f"pil{i}") for i, (x, y) in enumerate(((-4, 6), (3, 6), (-4, -3), (4, -2)))]
    P.append(k.box("shelf", (1.8, 0.5, 1.6), (2.5, 8.2, 0.8), k.mat("shelfwood", (0.2, 0.12, 0.06), rough=0.8)))
    S.tag_all(k, P, "props")
    # chasm with teal glow
    ch = [k.box("chasm_floor", (2.0, 11, 0.1), (-0.5, -3, -3.0), k.emission("teal", (0.1, 0.9, 0.75), 3.0)),
          S.haze(k, "chasm_mist", (-0.5, -3, -1.0), 3, 11, (20, -20, 25), (0.1, 0.9, 0.7), 1.2, 1.4)]
    S.tag_all(k, ch, "chasm")
    k.light("AREA", (-0.5, -3, -0.5), color=(0.1, 0.9, 0.7), energy=400, size=3, target=(-0.5, -3, 3))
    # brazier with flipbook-style flame (flat emissive petals)
    bz = [k.cyl("bowl", 0.35, 0.25, (2, 1, 0.9), k.mat("iron", (0.05, 0.04, 0.04), rough=0.5), seg=12, r2=0.2),
          k.cyl("stand", 0.06, 0.9, (2, 1, 0), k.mat("iron2", (0.05, 0.04, 0.04)), seg=8)]
    fm = k.emission("flame", (1.0, 0.62, 0.12), 14)
    for i in range(5):
        a = i * 72
        f = k.cyl(f"flame{i}", 0.12, 0.6, (2, 1, 1.12), fm, seg=6, r2=0.0)
        f.rotation_euler = (math.radians(15), 0, math.radians(a))
        bz.append(f)
    bz.append(S.embers(k, (2, 1, 1.8), (0.4, 0.4, 0.5), n=30, color=(1.0, 0.6, 0.15), strength=20, seed=2))
    S.tag_all(k, bz, "brazier")
    k.light("POINT", (2, 1, 1.6), color=(1.0, 0.55, 0.15), energy=500, size=0.3)
    # crimson banner on the back wall
    k.tag(k.ribbon("banner", [(-2.5, 8.45, 2.1), (-2.5, 8.45, 0.9)], [1.2, 1.0], k.mat("crimson", (0.55, 0.02, 0.03), rough=0.8),
                   up=(0, 1, 0)), "banner")
    cam = k.camera((20, -20, 24), (0, 0, 0), lens=50)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 15
    k.post(mist=(25, 18, (0.05, 0.2, 0.18), 0.35), bloom=0.6, posterize=10, ink=1.0, contrast=8, vignette=0.3)
