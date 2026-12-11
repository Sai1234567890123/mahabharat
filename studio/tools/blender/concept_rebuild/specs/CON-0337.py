"""CON-0337 Maya Sabha optical-illusion Kerala temple corridor / Ashwatthama's nocturnal Shiva temple invocation:
symmetrical mirrored corridor of vermilion-and-mossy sandstone pillars over a green reflective pond leading to a
deep black starry sanctum ablaze with crimson firelight and concentric cosmic arch rings."""
import math
import random

TITLE = "Optical-symmetry crimson Kerala temple corridor and cosmic sanctum"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Symmetrical mirrored vermilion-and-mossy sandstone temple corridor", src="description / assets", tags=["temple"], min=0.25),
    dict(item="Glowing crimson sanctum alcove with concentric cosmic arch rings", src="description / vfx", tags=["sanctum"], min=0.04, where="center"),
    dict(item="Ceremonial hero figure centered on the crimson temple steps", src="description / animation", tags=["ritual_hero"], min=0.02, where="center"),
    dict(item="Reflective mossy green temple pond in the foreground", src="description / palette", tags=["pond"], min=0.06, where="bottom"),
    dict(item="Tropical mossy jungle foliage framing the outer corridor", src="description / palette", tags=["jungle"], min=0.04),
    dict(item="Eye-level symmetrical central axis framing", src="camera", cam=dict(lens_max=32, z_min=1.2, z_max=2.4, pitch_min=-6, pitch_max=8)),
    dict(item="Deep starry sanctum black broken by fiery crimson-amber bounce and mossy jungle green", src="lighting", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="photoreal", exposure=-0.1)
    k.world_sky(zenith=(0.012, 0.018, 0.03), horizon=(0.03, 0.07, 0.06), ground=(0.01, 0.015, 0.015),
                strength=0.65, stars=0.85)

    sand = k.mat_noise("kerala_sand", (0.36, 0.25, 0.16), (0.55, 0.40, 0.24), scale=2.5, rough=0.72, bump=0.5)
    verm = k.mat_noise("vermilion", (0.48, 0.05, 0.04), (0.68, 0.10, 0.06), scale=3.5, rough=0.65, bump=0.3)
    moss = k.mat_noise("temple_moss", (0.08, 0.22, 0.08), (0.18, 0.34, 0.12), scale=3.0, rough=0.85, bump=0.4)
    gold = k.mat("sanctum_gold", (0.85, 0.62, 0.18), rough=0.28, metal=0.9)

    # Reflective mossy green foreground pond + rising crimson steps
    pond_m = k.mat("pond_green", (0.03, 0.16, 0.09), rough=0.05, metal=0.0, spec=0.9)
    pond = k.plane("pond", 26.0, 14.0, (0.0, -1.0, 0.0), pond_m)
    k.tag(pond, "pond")

    # Central causeway & stepped temple approach
    causeway = k.box("causeway", (3.6, 26.0, 0.35), (0.0, 11.0, 0.175), verm)
    k.tag(causeway, "temple")
    for s in range(6):
        step = k.box(f"step{s}", (6.0 + s * 0.4, 1.4, 0.25), (0.0, 12.0 + s * 1.4, 0.35 + s * 0.22), verm)
        k.tag(step, "temple")

    # Symmetrical mirrored Kerala temple colonnade & tiered roof eaves
    for i in range(6):
        y = 1.0 + i * 3.8
        for sx in (-1, 1):
            p = k.pillar((sx * 4.2, y, 0.2), h=5.5, r=0.42, m=sand, name=f"tp{sx}_{i}")
            band = k.box(f"tband{sx}_{i}", (1.3, 1.3, 0.5), (sx * 4.2, y, 2.8), verm)
            k.tag(p, "temple")
            k.tag(band, "temple")
            if i > 0:
                a = k.arch((sx * 4.2, y - 3.8, 6.2), (sx * 4.2, y, 6.2), 1.4, 0.55, verm, name=f"ta{sx}_{i}", pointed=0.8)
                k.tag(a, "temple")
        cross = k.arch((-4.2, y, 6.2), (4.2, y, 6.2), 2.2, 0.55, sand, name=f"tx{i}", pointed=1.0)
        eave_l = k.box(f"eave_l{i}", (2.2, 3.6, 0.25), (-5.0, y, 6.4), moss, rot=(0, -22, 0))
        eave_r = k.box(f"eave_r{i}", (2.2, 3.6, 0.25), (5.0, y, 6.4), moss, rot=(0, 22, 0))
        for o in (cross, eave_l, eave_r):
            k.tag(o, "temple")

    # Deep starry sanctum alcove & glowing concentric cosmic arch rings
    sanctum_bg = k.plane("sanctum_bg", 9.0, 9.0, (0.0, 23.5, 4.2), k.emission("s_black", (0.01, 0.005, 0.01), 0.2), rot=(90, 0, 0))
    k.tag(sanctum_bg, "sanctum")
    ring_em = k.emission("cosmic_ring", (1.0, 0.22, 0.08), 10.0)
    gold_em = k.emission("cosmic_gold", (1.0, 0.65, 0.18), 12.0)
    for ri, rad in enumerate((1.6, 2.3, 3.0, 3.7)):
        rg = k.torus(f"cosmic_r{ri}", rad, 0.055, (0.0, 21.5 - ri * 0.4, 3.8), ring_em if ri % 2 == 0 else gold_em,
                     rot=(90, 0, 0), seg=72, minor=8)
        rg.visible_shadow = False
        k.tag(rg, "sanctum")
    k.tag(k.halo((0.0, 22.0, 3.6), 1.8, (1.0, 0.25, 0.08), 14.0, face_to=(0.0, -6.5, 1.7), rings=2, rays=12, name="sanctum_halo"), "sanctum")
    k.tag(k.spire((0.0, 21.5, 1.4), h=4.5, r=1.1, m=gold, tiers=5, name="sanctum_idol"), "sanctum")

    # Ritual performer / Ashwatthama centered on the crimson steps
    hero = k.hero("arjuna", (0.0, 10.5, 0.35), 180, "arms_raised", tag_name="ritual_hero",
                  silhouette=k.mat("ritual_robe", (0.58, 0.06, 0.04), 0.65))
    A.slim(hero, 1)

    # Tropical jungle framing on outer flanks
    bark = k.mat_noise("j_bark", (0.14, 0.10, 0.07), (0.24, 0.18, 0.12), scale=3.0, rough=0.9)
    for sx, sd in ((-1, 5), (1, 6)):
        tr, lf = k.tree((sx * 7.2, 2.0, 0.0), h=9.5, trunk_r=0.45, canopy_r=4.2, bark=bark, leaf=moss, seed=sd, roots=10, name=f"jtree{sd}")
        k.tag(tr, "jungle")
        k.tag(lf, "jungle")
        fc = k.fern_card((sx * 3.8, -2.5, 0.0), size=2.2, m=moss, rot=(90, 0, -sx * 25), seed=sd, name=f"jfern{sd}")
        k.tag(fc, "jungle")

    # Fiery crimson/amber sanctum lights + cool moonlit fill
    k.light("AREA", (0.0, 20.0, 4.5), (1.0, 0.22, 0.08), 4500, 4.0, target=(0.0, 6.0, 1.5))
    k.light("POINT", (0.0, 12.5, 2.2), (1.0, 0.55, 0.15), 400, 0.8)
    k.light("AREA", (0.0, -4.0, 7.0), (0.35, 0.55, 0.65), 600, 6.0, target=(0.0, 4.0, 1.0))

    k.camera((0.0, -6.5, 1.7), (0.0, 22.0, 2.4), lens=26)
    k.post(mist=(10, 42, (0.09, 0.02, 0.02), 0.38), bloom=0.65, contrast=10, saturation=1.18, vignette=0.35)
