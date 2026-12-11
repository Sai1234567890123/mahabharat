"""CON-0340 Traditional vibrant Indian acrylic Vrindavan palace wall mural inside a sunlit cream gallery room:
soft violet-blue Krishna with ornate gold crown/jewelry and turquoise-magenta drapery surrounded by painted sacred cows,
marigold wildflowers, pink lotus, emerald foliage, and painted golden forest sunbeams."""
import math
import random

TITLE = "Sunlit palace gallery Vrindavan mural: violet-blue Krishna, cows & floral sunbeams"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Vibrant painted Vrindavan wall mural with painted golden forest sunbeams", src="description / lighting", tags=["mural"], min=0.20),
    dict(item="Krishna figure in soft violet-blue skin, ornate gold jewelry, and turquoise/magenta drapery", src="description / palette", tags=["krishna"], min=0.05),
    dict(item="Stylized painted cows, lotus blossoms, and emerald wildflowers", src="description / assets", tags=["cows_flora"], min=0.04),
    dict(item="Sunlit cream-white palace gallery wall frame and stone floor", src="description / camera", tags=["gallery"], min=0.20),
    dict(item="Straight-on gallery mural showcase framing", src="camera", cam=dict(z_min=1.0, z_max=2.4, pitch_min=-8, pitch_max=8)),
    dict(item="Diffuse gallery daylight paired with turquoise, magenta, emerald, marigold gold, and violet-blue palette", src="palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    A.register_poses2(k)

    k.render_setup(samples=20, style="painterly", exposure=0.05)
    k.world_sky(zenith=(0.82, 0.80, 0.74), horizon=(0.92, 0.88, 0.80), ground=(0.50, 0.45, 0.36), strength=0.95)

    cream_wall = k.mat_noise("cream_plaster", (0.88, 0.84, 0.75), (0.95, 0.91, 0.83), scale=8.0, rough=0.85, bump=0.15)
    sand_trim = k.mat_noise("gal_trim", (0.62, 0.46, 0.30), (0.74, 0.58, 0.40), scale=4.0, rough=0.72, bump=0.3)
    floor_m = k.mat_noise("gal_floor", (0.72, 0.64, 0.52), (0.84, 0.76, 0.64), scale=2.0, rough=0.45, bump=0.15)

    # Sunlit palace gallery room: floor, cream surround wall, carved pilasters, cornice
    gal_parts = [
        k.plane("gal_floor", 24.0, 24.0, (0.0, 0.0, 0.0), floor_m),
        k.plane("gal_back", 16.0, 8.0, (0.0, 3.3, 2.8), cream_wall, rot=(90, 0, 0)),
        k.box("gal_side_l", (0.5, 14.0, 6.5), (-5.2, -1.0, 3.25), cream_wall),
        k.box("gal_baseboard", (10.6, 0.35, 0.45), (0.0, 3.1, 0.225), sand_trim),
        k.box("gal_cornice", (10.6, 0.4, 0.4), (0.0, 3.05, 4.1), sand_trim),
        k.pillar((-3.8, 2.9, 0.0), h=3.8, r=0.22, m=sand_trim, name="gal_pil_l"),
        k.pillar((3.8, 2.9, 0.0), h=3.8, r=0.22, m=sand_trim, name="gal_pil_r"),
    ]
    for o in gal_parts:
        k.tag(o, "gallery")

    # Vibrant painted Vrindavan mural panel + painted golden forest sunbeams
    mural_bg = k.plane("mural_canvas", 6.8, 3.4, (0.0, 3.12, 2.1),
                       A.gradient_emit("mural_sky", (0.06, 0.42, 0.26), (0.12, 0.66, 0.68), 1.0, axis="Y", lo=-1.7, hi=1.7, noise=0.8, noise_scale=2.0),
                       rot=(90, 0, 0))
    k.tag(mural_bg, "mural")

    # Painted forest canopy arches & marigold sunbeams on the mural wall
    em_leaf = k.mat("mural_emerald", (0.06, 0.48, 0.22), 0.7)
    turq = k.mat("mural_turq", (0.06, 0.72, 0.76), 0.65)
    mag = k.mat("mural_magenta", (0.84, 0.14, 0.48), 0.65)
    gold_paint = k.emission("mural_sunbeam", (1.0, 0.78, 0.22), 1.8, alpha=0.65)
    for i, (bx, bw) in enumerate(((-2.4, 0.45), (-0.8, 0.6), (0.9, 0.5), (2.2, 0.42))):
        beam = k.plane(f"sunbeam{i}", bw, 3.4, (bx, 3.08, 2.15), gold_paint, rot=(90, 0, -24))
        beam.visible_shadow = False
        k.tag(beam, "mural")
    for cx, cz, cr in ((-2.4, 3.2, 0.9), (-1.4, 3.45, 0.8), (1.5, 3.35, 0.95), (2.5, 3.15, 0.85)):
        f = k.sphere(f"mural_can{cx}", cr, (cx, 3.0, cz), em_leaf, seg=12, scale=(1.2, 0.25, 0.85))
        k.tag(f, "mural")

    # Krishna figure with soft violet-blue skin, gold jewelry, and turquoise/magenta drapery
    violet_skin = k.mat("violet_krishna", (0.38, 0.32, 0.76), rough=0.55)
    gold_jewel = k.mat("kr_gold", (0.95, 0.72, 0.14), rough=0.25, metal=0.85)
    kr = k.hero("krishna", (-0.35, 2.55, 0.35), -14, "counsel", tag_name="krishna", silhouette=violet_skin)
    A.slim(kr, 1)
    k.tag(A.drape(k, "kr_turq_drape", 0.75, 1.0, (-0.35, 2.68, 0.35), -14, turq, folds=5, depth=0.06), "krishna")
    k.tag(A.drape(k, "kr_mag_sash", 0.55, 0.85, (-0.15, 2.52, 0.95), -20, mag, folds=4, depth=0.04), "krishna")
    k.tag(k.torus("kr_necklace", 0.22, 0.03, (-0.35, 2.48, 1.62), gold_jewel, rot=(65, 0, 0), seg=24, minor=8), "krishna")
    k.tag(k.cyl("kr_crown", 0.11, 0.28, (-0.35, 2.52, 1.98), gold_jewel, seg=14, r2=0.04), "krishna")

    # Stylized painted cows, pink lotus blossoms, and marigold wildflowers
    cow_w = k.mat("cow_cream", (0.95, 0.90, 0.82), 0.75)
    marigold = k.mat("marigold", (0.98, 0.65, 0.08), 0.6)
    lotus_p = k.mat("lotus_pink", (0.92, 0.28, 0.56), 0.55)
    for ci, (cx, face) in enumerate(((-1.95, -75), (1.65, 75))):
        cw = [
            k.sphere(f"cow_body{ci}", 0.42, (cx, 2.75, 0.95), cow_w, seg=12, scale=(1.5, 0.55, 0.95)),
            k.sphere(f"cow_head{ci}", 0.22, (cx + (0.65 if face < 0 else -0.65), 2.72, 1.15), cow_w, seg=10, scale=(1.2, 0.6, 0.85)),
            k.torus(f"cow_garland{ci}", 0.22, 0.04, (cx + (0.45 if face < 0 else -0.45), 2.70, 1.02), marigold, rot=(0, 90, 0), seg=18, minor=6),
        ]
        for sx in (-0.35, -0.15, 0.2, 0.38):
            cw.append(k.cyl(f"cow_leg{ci}_{sx}", 0.06, 0.6, (cx + sx, 2.75, 0.35), cow_w, seg=8))
        for o in cw:
            k.tag(o, "cows_flora")

    rnd = random.Random(14)
    for fi in range(18):
        fx = -3.0 + fi * 0.35
        fz = 0.52 + (fi % 3) * 0.16
        fm = lotus_p if fi % 3 == 0 else (marigold if fi % 3 == 1 else mag)
        fl = k.sphere(f"flower{fi}", rnd.uniform(0.10, 0.16), (fx, 2.72, fz), fm, seg=10, scale=(1.2, 0.5, 0.9))
        st = k.cyl(f"stem{fi}", 0.025, 0.25, (fx, 2.75, 0.36), em_leaf, seg=6)
        k.tag(fl, "cows_flora")
        k.tag(st, "cows_flora")

    # Diffuse bright gallery interior lighting
    k.light("AREA", (0.0, -2.5, 4.2), (1.0, 0.96, 0.88), 2200, 6.0, target=(0.0, 3.0, 1.8))
    k.light("AREA", (3.5, -1.5, 2.8), (0.95, 0.98, 1.0), 1200, 4.0, target=(0.0, 3.0, 1.8))

    k.camera((0.6, -4.8, 1.55), (-0.2, 2.8, 1.45), lens=38)
    k.post(kuwahara=4, bloom=0.25, contrast=6, saturation=1.24, vignette=0.12)
