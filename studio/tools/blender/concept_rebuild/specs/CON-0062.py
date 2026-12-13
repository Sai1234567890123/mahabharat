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
TARGET_CELL = (0, 2)
VISUAL = {
    5: 'partial: brass kalash and gold thali rim show soft specular highlights, but the light is flat pastel pink-white, the divan reads salmon not crimson brocade and the takia is a plain white cylinder, so warm palace intimacy is weak',
}


def build(k):
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.24, 0.16, 0.20), horizon=(0.48, 0.34, 0.32), ground=(0.18, 0.10, 0.10), strength=0.8)

    # Rich crimson-gold brocade divan & backdrop
    divan_m = k.mat_noise("brocade_divan", (0.48, 0.08, 0.10), (0.68, 0.18, 0.16), scale=8.0, rough=0.68, bump=0.35)
    brass_m = k.mat_noise("hammered_brass", (0.78, 0.56, 0.20), (0.94, 0.72, 0.30), scale=16.0, rough=0.24, metal=0.94, bump=0.35)
    pink_m = k.mat("lotus_pink", (0.92, 0.56, 0.62), rough=0.48)
    pearl_m = k.mat("thali_pearl", (0.98, 0.95, 0.88), rough=0.18, spec=0.85)
    gold_m = k.mat("tassel_gold", (0.98, 0.74, 0.22), rough=0.28, metal=0.88)

    k.tag(k.box("palace_divan", (4.0, 3.0, 0.4), (0, 0.2, 0.2), divan_m), "divan")
    k.tag(k.plane("lounge_wall", 8, 5, (0, 2.2, 1.5), k.mat("wall_silk", (0.36, 0.24, 0.28), 0.75), rot=(90, 0, 0)), "divan")

    # Embroidered round bolster cushion (takia) with gold end-caps & tassels
    takia_m = k.mat_noise("takia_silk", (0.72, 0.44, 0.48), (0.85, 0.58, 0.60), scale=10.0, rough=0.62, bump=0.3)
    takia_parts = [
        k.cyl("takia_body", 0.22, 0.95, (-0.42, 0.25, 0.62), takia_m, seg=28, rot=(0, 90, 18)),
        k.torus("takia_bandL", 0.22, 0.022, (-0.42, 0.25, 0.62), gold_m, rot=(0, 90, 18), seg=32, minor=6),
        k.sphere("takia_endR", 0.21, (0.48, 0.54, 0.62), gold_m, seg=18, scale=(0.4, 1.0, 1.0)),
        k.cyl("takia_tassel", 0.045, 0.16, (0.56, 0.54, 0.45), gold_m, seg=12, r2=0.07),
    ]
    k.tag(k.join(takia_parts, "takia_bolster"), "takia")

    # Hammered brass kalash pot with flared neck & coconut-leaf crest
    kal_parts = [
        k.sphere("kalash_belly", 0.18, (0.52, -0.05, 0.56), brass_m, seg=24, scale=(1.0, 1.0, 0.88)),
        k.cyl("kalash_neck", 0.09, 0.10, (0.52, -0.05, 0.70), brass_m, seg=20, r2=0.13),
        k.sphere("kalash_coconut", 0.085, (0.52, -0.05, 0.83), k.mat("coco", (0.28, 0.16, 0.08), 0.75), seg=14),
    ]
    k.tag(k.join(kal_parts, "brass_kalash"), "kalash")

    # Shallow hammered brass pearl thali tray + pearls
    thali_parts = [
        k.cyl("thali_plate", 0.28, 0.035, (-0.12, -0.28, 0.40), brass_m, seg=32, r2=0.31),
        k.torus("thali_rim", 0.30, 0.015, (-0.12, -0.28, 0.435), brass_m, seg=36, minor=6),
    ]
    for i in range(12):
        a = 6.283 * i / 12.0
        rr = 0.08 + (i % 3) * 0.055
        thali_parts.append(k.sphere(f"pearl_{i}", 0.018, (-0.12 + math.cos(a) * rr, -0.28 + math.sin(a) * rr, 0.44), pearl_m, seg=10))
    k.tag(k.join(thali_parts, "pearl_thali"), "thali")

    # Sculpted lotus blossoms beside the thali
    lot_parts = []
    for lx, ly, lz in ((-0.52, -0.35, 0.46), (0.24, -0.42, 0.45)):
        for i in range(8):
            a = 6.283 * i / 8.0
            lot_parts.append(k.sphere(f"lpet_{lx}_{i}", 0.055, (lx + math.cos(a) * 0.07, ly + math.sin(a) * 0.07, lz),
                                      pink_m, seg=10, scale=(1.2, 0.7, 0.55)))
        lot_parts.append(k.sphere(f"lcore_{lx}", 0.04, (lx, ly, lz + 0.03), gold_m, seg=10))
    k.tag(k.join(lot_parts, "lotus_blossoms"), "lotus")

    k.light("AREA", (1.2, -1.2, 1.8), color=(1.0, 0.85, 0.58), energy=280, size=1.4, target=(0.0, -0.1, 0.52))
    k.light("AREA", (-1.4, -1.0, 1.5), color=(0.82, 0.75, 0.90), energy=120, size=2.0, target=(0.0, -0.1, 0.52))

    k.camera((0.18, -1.55, 1.08), (0.0, -0.10, 0.52), lens=50, dof_target=(-0.05, -0.20, 0.48), fstop=2.8)
    k.post(kuwahara=4, bloom=0.45, bloom_threshold=0.88, vignette=0.25, saturation=1.10)
