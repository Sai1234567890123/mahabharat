"""CON-0347 Shiva's Pashupata / Indrakila forest temple awakening: wide mossy jungle stone temple stairs lit by
warm amber lanterns as a crimson-and-gold armored warrior raises a crescent celestial weapon aloft beneath an
electric blue sky lightning bolt, unleashing a blinding horizontal golden-white shockwave ring."""
import math
import random

TITLE = "Mossy forest shrine awakening: blue sky bolt & golden Pashupata shockwave"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Mossy stepped stone forest temple stairs and sanctuary shrine", src="description / assets", tags=["temple"], min=0.20),
    dict(item="Crimson-and-gold armored figure holding a crescent weapon aloft on the shrine steps", src="description / animation", tags=["awakened"], min=0.02, where="center"),
    dict(item="Expanding horizontal golden-white shockwave ring and blast halo", src="vfx / palette", tags=["shockwave"], min=0.04),
    dict(item="Crackling electric blue lightning bolt descending from the night sky", src="vfx / lighting", tags=["bolt"], min=0.008, where="top"),
    dict(item="Warm amber stone lanterns flanking the mossy temple stairs", src="lighting / palette", tags=["lanterns"], min=0.008),
    dict(item="Mossy forest trees and branches bordering the wide sanctuary view", src="camera / assets", tags=["jungle"], min=0.08),
    dict(item="Cool moonlit emerald-teal night broken by warm amber lanterns, blue sky bolt, and blinding golden blast", src="lighting", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="anime", exposure=-0.1)
    k.world_sky(zenith=(0.01, 0.04, 0.10), horizon=(0.03, 0.13, 0.15), ground=(0.01, 0.03, 0.03), strength=0.7, stars=0.4)

    moss_stone = k.mat_noise("mossy_temple", (0.06, 0.14, 0.10), (0.16, 0.24, 0.18), scale=1.8, rough=0.82, bump=0.5)
    dark_rock = k.mat_noise("shrine_rock", (0.04, 0.07, 0.08), (0.11, 0.15, 0.14), scale=1.5, rough=0.88, bump=0.5)
    bark = k.mat_noise("f_bark", (0.10, 0.08, 0.06), (0.18, 0.14, 0.10), scale=3.5, rough=0.9)
    leaf = k.mat_noise("f_leaf", (0.04, 0.18, 0.09), (0.10, 0.30, 0.14), scale=2.5, rough=0.8)

    k.ground(200, c1=(0.03, 0.09, 0.06), c2=(0.08, 0.16, 0.10), scale=1.2)

    # Mossy stepped stone forest temple stairs & shrine behind
    for i in range(10):
        step = k.box(f"tstep{i}", (8.5 - i * 0.2, 1.1, 0.32), (0.0, 2.0 + i * 0.9, 0.16 + i * 0.28), moss_stone)
        k.tag(step, "temple")
    landing = k.box("shrine_landing", (10.5, 7.0, 2.9), (0.0, 13.5, 1.45), moss_stone)
    shrine = k.spire((0.0, 16.5, 2.8), h=10.5, r=2.6, m=dark_rock, tiers=7, name="forest_shrine")
    k.tag(landing, "temple")
    k.tag(shrine, "temple")
    for sx in (-1, 1):
        p = k.pillar((sx * 3.8, 11.0, 2.8), h=5.5, r=0.42, m=moss_stone, name=f"shrine_p{sx}")
        k.tag(p, "temple")

    # Warm amber stone lanterns flanking the mossy stairs
    amber_em = k.emission("lantern_amber", (1.0, 0.62, 0.14), 10.0)
    for i in range(4):
        y = 2.8 + i * 2.2
        z = 0.3 + i * 0.68
        for sx in (-1, 1):
            x = sx * (3.6 - i * 0.1)
            post = k.box(f"lpost{sx}_{i}", (0.35, 0.35, 0.9), (x, y, z + 0.45), dark_rock)
            core = k.box(f"lcore{sx}_{i}", (0.24, 0.24, 0.30), (x, y, z + 1.05), amber_em)
            cap = k.box(f"lcap{sx}_{i}", (0.50, 0.50, 0.14), (x, y, z + 1.25), dark_rock)
            for o in (post, core, cap):
                k.tag(o, "lanterns")
            if i in (0, 2):
                k.light("POINT", (x, y, z + 1.05), (1.0, 0.58, 0.16), 240, 0.4)

    # Crimson-gold armored awakened figure holding a glowing crescent weapon aloft + golden eyes/horns
    cg_armor = k.mat("crimson_gold_armor", (0.52, 0.08, 0.06), rough=0.35, metal=0.65)
    hero = k.hero("karna", (0.0, 11.2, 2.85), 0, "arms_raised", tag_name="awakened", silhouette=cg_armor)
    A.slim(hero, 1)
    crescent = k.smear((0.0, 11.1, 5.15), 0.72, 200, 340, width=0.16, color=(0.85, 0.96, 1.0), strength=12.0, plane_rot=(90, 0, 0), name="crescent_astra")
    crown_g = k.torus("horn_crown", 0.18, 0.025, (0.0, 11.1, 4.65), k.emission("c_gold", (1.0, 0.78, 0.25), 8.0), rot=(90, 0, 0), seg=24, minor=6)
    k.tag(crescent, "awakened")
    k.tag(crown_g, "awakened")

    # Blue sky lightning bolt striking down onto the raised crescent weapon
    blue_bolt = k.emission("sky_bolt_m", (0.45, 0.85, 1.0), 18.0)
    for bi in range(3):
        b = A.bolt(k, (bi * 0.4 - 0.4, 11.2, 16.0), (0.0, 11.1, 5.2), 10, 0.55, blue_bolt, bi + 2, f"sky_bolt{bi}", w=0.14 if bi == 0 else 0.07)
        k.tag(b, "bolt")
    k.light("POINT", (0.0, 11.0, 8.5), (0.35, 0.75, 1.0), 1800, 1.5)

    # Horizontal golden-white shockwave ring + solar-gold blast halo
    for o in k.shock_rings((0.0, 11.1, 3.3), [3.4, 5.8], color=(1.0, 0.86, 0.35), strength=16.0, thick=0.09):
        k.tag(o, "shockwave")
    k.tag(k.halo((0.0, 11.1, 4.8), 1.6, (1.0, 0.90, 0.45), 14.0, face_to=(0.0, -7.5, 1.4), rings=2, rays=12, name="blast_halo"), "shockwave")
    k.light("POINT", (0.0, 10.5, 4.5), (1.0, 0.82, 0.32), 2500, 1.2)

    # Mossy forest trees & branches bordering the wide view
    for tx, ty, sd in ((-6.8, -1.0, 1), (6.8, -1.0, 2), (-8.5, 7.0, 3), (8.5, 7.0, 4)):
        tr, lf = k.tree((tx, ty, 0.0), h=11.0, trunk_r=0.65, canopy_r=5.2, bark=bark, leaf=leaf, seed=sd, roots=14, name=f"jtree{sd}")
        k.tag(tr, "jungle")
        k.tag(lf, "jungle")

    k.light("AREA", (0.0, -5.0, 10.0), (0.18, 0.48, 0.52), 900, 8.0, target=(0.0, 10.0, 2.5))
    k.camera((0.0, -7.5, 1.4), (0.0, 11.0, 3.8), lens=26)
    k.post(mist=(12, 52, (0.04, 0.14, 0.16), 0.38), bloom=0.70, bloom_threshold=0.9, posterize=10, ink=0.7, contrast=10,
           saturation=1.15, vignette=0.28)
