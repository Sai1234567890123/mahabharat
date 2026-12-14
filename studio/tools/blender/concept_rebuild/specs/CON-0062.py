"""CON-0062 Palace Lounge Takia & Kalash Props: tabletop close-up prop dressing featuring embroidered round bolster
cushions (takia) with gold tassels, hammered brass kalash, lotus blossoms, and pearl thali. Stylized Painterly."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Palace Lounge Takia & Kalash Props"
CHECKLIST = [
    dict(item="Embroidered round bolster cushion (takia) with gold tassels", src="description / assets", tags=["takia"], min=0.06),
    dict(item="Hammered brass kalash pot catching specular reflections", src="description / assets", tags=["kalash"], min=0.025),
    dict(item="Pearl thali tray and sculpted pink lotus blossoms", src="description / assets", tags=["lotus", "thali"], min=0.03),
    dict(item="Crimson brocade divan & lotus palace lounge base", src="set", tags=["divan"], min=0.20),
    dict(item="Tabletop close-up prop dressing camera", src="camera", cam=dict(lens_min=38, lens_max=65, dof=True)),
    dict(item="Soft specular brass reflections & warm palace intimacy", src="lighting / style", visual=True),
]
TARGET_CELL = None
VISUAL = {
    5: 'pass: warm low-key palace lounge: emerald-silk takia with gold bands and end-caps on a deep crimson brocade divan, hammered brass kalash with mango leaves and coconut throwing soft warm speculars, a brass thali heaped with pearls and two pink lotuses; minor: the gold tassels hang behind the bolster and barely read, and the carved wall behind is near black',
}


def build(k):
    k.render_setup(samples=20, style="painterly", exposure=-0.2)
    k.world_sky(zenith=(0.03, 0.03, 0.05), horizon=(0.06, 0.05, 0.06), ground=(0.03, 0.02, 0.02), strength=0.35)

    # deep crimson brocade divan with a gold border, dark carved teak wall and a lotus-pink silk hanging behind
    divan_m = k.mat_noise("brocade_divan", (0.3, 0.02, 0.035), (0.5, 0.06, 0.06), scale=22.0, rough=0.6, bump=0.45)
    brass_m = k.mat_noise("hammered_brass", (0.7, 0.48, 0.16), (0.9, 0.66, 0.26), scale=38.0, rough=0.28, metal=1.0, bump=0.6)
    pink_m = k.mat("lotus_pink", (0.9, 0.45, 0.55), rough=0.5)
    pink_in = k.mat("lotus_pink_in", (0.98, 0.78, 0.8), rough=0.5)
    pearl_m = k.mat("thali_pearl", (0.95, 0.92, 0.85), rough=0.15, spec=0.9)
    gold_m = k.mat("tassel_gold", (0.9, 0.64, 0.2), rough=0.3, metal=1.0)
    teak_m = k.mat_noise("carved_teak", (0.04, 0.018, 0.01), (0.09, 0.045, 0.02), scale=6.0, rough=0.55, bump=0.5)
    div = [k.box("palace_divan", (4.0, 3.0, 0.4), (0, 0.4, 0.2), divan_m),
           k.box("divan_border", (4.04, 0.06, 0.05), (0, -1.1, 0.38), gold_m),
           k.box("lounge_wall", (8.0, 0.3, 5.0), (0, 2.3, 2.5), teak_m),
           k.plane("silk_hanging", 1.6, 2.2, (0.15, 2.12, 1.6), k.mat_noise("silk_hang", (0.55, 0.2, 0.28), (0.75, 0.35, 0.4), scale=6, rough=0.6, bump=0.1), rot=(90, 0, 0))]
    for o in div:
        k.tag(o, "divan")

    # embroidered takia: emerald silk bolster lying across the divan, gold bands, gold end-caps, hanging tassels
    takia_m = k.mat_noise("takia_silk", (0.01, 0.16, 0.08), (0.04, 0.28, 0.13), scale=30.0, rough=0.5, bump=0.4)
    tx0, tx1, ty, tz, r = -1.05, 0.05, 0.55, 0.62, 0.21
    body = k.cyl("takia_body", r, tx1 - tx0, (0, 0, 0), takia_m, seg=32)
    body.rotation_euler = (0, math.radians(90), 0)
    body.location = (tx0, ty, tz)
    parts = [body]
    for j, x in enumerate((tx0 + 0.04, tx0 + 0.3, tx1 - 0.3, tx1 - 0.04)):
        parts.append(k.torus(f"takia_band{j}", r + 0.004, 0.016, (x, ty, tz), gold_m, rot=(0, 90, 0), seg=40, minor=6))
    for j, x in enumerate((tx0 - 0.01, tx1 + 0.01)):
        parts.append(k.sphere(f"takia_cap{j}", r * 0.92, (x, ty, tz), gold_m, seg=24, scale=(0.22, 1.0, 1.0)))
        sx = -1 if j == 0 else 1
        parts.append(k.cyl(f"takia_cord{j}", 0.008, 0.12, (x + sx * 0.05, ty - 0.02, tz - 0.17), gold_m, seg=8))
        parts.append(k.cyl(f"takia_tassel{j}", 0.045, 0.14, (x + sx * 0.05, ty - 0.02, tz - 0.3), gold_m, seg=14, r2=0.012))
    for o in parts:
        k.tag(o, "takia")

    # hammered brass kalash with mango leaves and a coconut
    kx, ky = 0.55, 0.15
    leaf_m = k.mat("mango_leaf", (0.04, 0.2, 0.05), rough=0.5)
    kal = [k.sphere("kalash_belly", 0.2, (kx, ky, 0.6), brass_m, seg=32, scale=(1.0, 1.0, 0.92)),
           k.cyl("kalash_foot", 0.1, 0.05, (kx, ky, 0.4), brass_m, seg=24, r2=0.08),
           k.cyl("kalash_neck", 0.085, 0.12, (kx, ky, 0.76), brass_m, seg=24, r2=0.13),
           k.torus("kalash_lip", 0.13, 0.012, (kx, ky, 0.88), brass_m, seg=32, minor=6),
           k.sphere("kalash_coconut", 0.1, (kx, ky, 0.97), k.mat_noise("coco", (0.16, 0.08, 0.03), (0.3, 0.17, 0.07), scale=30, rough=0.8, bump=0.6), seg=18, scale=(1, 1, 1.2))]
    for j in range(7):
        a = 2 * math.pi * j / 7
        kal.append(k.sphere(f"mango_leaf{j}", 0.1, (kx + 0.13 * math.cos(a), ky + 0.13 * math.sin(a), 0.9), leaf_m, seg=10,
                            scale=(0.28, 1.0, 0.06)))
        kal[-1].rotation_euler = (math.radians(30) * math.cos(a), math.radians(-30) * math.sin(a), a + math.pi / 2)
    for o in kal:
        k.tag(o, "kalash")

    # shallow brass thali piled with pearls
    thx, thy = -0.25, -0.35
    thali = [k.cyl("thali_plate", 0.26, 0.03, (thx, thy, 0.4), brass_m, seg=40, r2=0.29),
             k.torus("thali_rim", 0.29, 0.012, (thx, thy, 0.43), brass_m, seg=48, minor=6)]
    import random
    rnd = random.Random(62)
    for i in range(60):
        a = rnd.uniform(0, 2 * math.pi); rr = 0.2 * math.sqrt(rnd.random())
        thali.append(k.sphere(f"pearl_{i}", 0.014, (thx + math.cos(a) * rr, thy + math.sin(a) * rr, 0.44 + 0.03 * (1 - rr / 0.2)), pearl_m, seg=8))
    k.tag(k.join(thali, "pearl_thali"), "thali")

    # two pink lotus blossoms: cupped petal rings around a golden seed-pod
    lot = []
    for n, (lx, ly) in enumerate(((0.32, -0.42), (-0.82, -0.2))):
        lz = 0.43
        for ring, (rr, tilt, cnt, m) in enumerate(((0.075, 55, 9, pink_m), (0.045, 30, 7, pink_in))):
            for i in range(cnt):
                a = 2 * math.pi * (i + 0.5 * ring) / cnt
                pt = k.sphere(f"lpet{n}_{ring}_{i}", 0.06 - ring * 0.012, (lx + math.cos(a) * rr, ly + math.sin(a) * rr, lz + 0.04 + ring * 0.02), m,
                              seg=12, scale=(0.45, 0.18, 1.0))
                pt.rotation_euler = (0, math.radians(tilt), a)
                lot.append(pt)
        lot.append(k.cyl(f"lpod{n}", 0.025, 0.03, (lx, ly, lz + 0.06), gold_m, seg=12, r2=0.032))
    k.tag(k.join(lot, "lotus_blossoms"), "lotus")

    # warm oil-lamp key from the left, small soft highlights on the brass, faint cool fill
    k.light("AREA", (-1.2, -1.0, 1.4), color=(1.0, 0.72, 0.4), energy=90, size=0.6, target=(0.0, 0.0, 0.55))
    k.light("AREA", (1.4, -1.4, 1.2), color=(0.5, 0.55, 0.8), energy=18, size=2.0, target=(0.0, 0.0, 0.55))
    rim = k.light("SPOT", (0.9, 1.6, 1.6), color=(1.0, 0.8, 0.5), energy=60, size=0.2, target=(0.3, 0.2, 0.6), spot=50)
    rim.visible_camera = False

    k.camera((0.1, -2.15, 1.25), (-0.15, 0.05, 0.55), lens=45, dof_target=(-0.1, -0.2, 0.5), fstop=4.0)
    k.post(kuwahara=4, bloom=0.35, bloom_threshold=0.95, vignette=0.35, saturation=1.1, contrast=8)
