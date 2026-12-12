"""CON-0355 Pandava Vanavasam forest sanctuary (cinematic travel look): over-the-shoulder contemplation behind a
hero on a mossy boulder bank amid sunlit grass, looking across an emerald forest pool toward a towering
multi-tiered white-foam waterfall kissed by golden-hour rim light and optical flare."""
import math
import random

TITLE = "Vanavasam sanctuary: OTS hero contemplating mossy jungle waterfall at golden hour"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Hero seen from behind contemplating the waterfall", src="description / camera", tags=["hero"], min=0.03),
    dict(item="Mossy boulder bank and emerald sanctuary pool in foreground", src="description / palette", tags=["moss_bank"], min=0.14, where="bottom"),
    dict(item="Towering white-foam canyon waterfall cascading down emerald cliffs", src="description / vfx", tags=["waterfall"], min=0.08),
    dict(item="Deep emerald jungle trees, ferns, and sunlit grass blades", src="palette / required_assets", tags=["foliage"], min=0.15),
    dict(item="Golden-hour sunset rim flare above the waterfall crest", src="lighting / vfx", tags=["sun_flare"], min=0.01, where="top"),
    dict(item="Over-the-shoulder medium-wide upward canyon framing", src="camera", cam=dict(z_min=1.0, z_max=2.4, pitch_min=3)),
    dict(item="Diffused emerald jungle shade warmed by golden-hour rim light, halation flare, and white foam", src="lighting", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.24, 0.36, 0.42), horizon=(0.95, 0.72, 0.46), ground=(0.06, 0.14, 0.08),
                strength=0.95, sun_dir=(0.1, 0.94, 0.32), sun_color=(1.0, 0.78, 0.38), sun_glow=0.85, glow_size=0.3)
    k.sun(azimuth=170, elevation=20, color=(1.0, 0.78, 0.42), strength=4.5)

    moss_rock = k.mat_noise("mossy_cliff", (0.06, 0.16, 0.08), (0.18, 0.30, 0.14), scale=1.2, rough=0.85, bump=0.55)
    bark = k.mat_noise("van_bark", (0.14, 0.09, 0.06), (0.24, 0.17, 0.10), scale=3.0, rough=0.9)
    leaf = k.mat_noise("van_leaf", (0.04, 0.22, 0.08), (0.14, 0.42, 0.14), scale=2.2, rough=0.72)

    # Mossy foreground bank & emerald pool
    pool = k.plane("emerald_pool", 44.0, 44.0, (0.0, 12.0, 0.0), k.mat("em_pool", (0.03, 0.18, 0.14), rough=0.06, spec=0.9))
    bank = k.box("moss_bank", (11.0, 6.5, 1.2), (-0.8, -1.5, 0.35), moss_rock, rot=(0, -3, 8))
    k.tag(pool, "moss_bank")
    k.tag(bank, "moss_bank")
    for bi, (bx, by, br) in enumerate(((-2.6, 0.2, 0.85), (1.8, -0.3, 0.95), (-3.8, 2.2, 1.1), (3.4, 1.8, 1.0))):
        k.tag(k.sphere(f"boulder{bi}", br, (bx, by, 0.45), moss_rock, seg=12, scale=(1.3, 1.0, 0.7)), "moss_bank")

    # Towering mossy canyon cliffs & multi-tiered white-foam waterfall
    cliff_c = k.mountains((0.0, 23.0, -1.0), width=42.0, height=20.0, depth=7.0, m=moss_rock, seed=55, peaks=7, name="wf_cliff")
    k.tag(cliff_c, "foliage")

    wf_m = k.emission("wf_foam_m", (0.90, 0.96, 0.98), 2.4)
    wf1 = k.plane("wf_upper", 4.2, 9.5, (0.4, 18.2, 10.5), wf_m, rot=(84, 0, 0))
    wf2 = k.plane("wf_lower", 5.2, 7.2, (0.4, 17.5, 3.6), wf_m, rot=(80, 0, 0))
    mist_foam = A.blobs(k, "wf_spray", (0.4, 16.5, 0.7), (3.5, 1.6, 0.7), 12, (0.7, 1.4), k.mat("wf_mist_w", (0.94, 0.97, 0.98), 0.7), seed=8)
    for o in (wf1, wf2, mist_foam):
        k.tag(o, "waterfall")

    # Lush emerald jungle trees, ferns, and sunlit grass blades
    for tx, ty, sd in ((-6.5, 5.0, 1), (6.8, 6.0, 2), (-8.0, 13.0, 3), (8.2, 14.0, 4)):
        tr, lf = k.tree((tx, ty, 0.0), h=12.0, trunk_r=0.55, canopy_r=5.2, bark=bark, leaf=leaf, seed=sd, roots=10, name=f"vtree{sd}")
        k.tag(tr, "foliage")
        k.tag(lf, "foliage")
    gr = k.grass((-0.8, -1.2, 0.92), (3.2, 1.6), n=2200, h=(0.3, 0.75), m=leaf, seed=5)
    k.tag(gr, "foliage")

    # Hero seen from behind contemplating the waterfall
    hero = k.hero("arjuna", (-0.8, -1.5, 0.95), 168, "stand", tag_name="hero",
                  silhouette=k.mat("brown_tunic", (0.28, 0.16, 0.10), 0.75))
    A.slim(hero, 1)

    # Golden-hour optical sun flare above the cliff crest
    flare = k.halo((1.2, 22.0, 15.2), 3.4, (1.0, 0.78, 0.36), 12.0, face_to=(-1.2, -5.0, 1.65), rings=1, rays=10, name="sunset_flare")
    k.tag(flare, "sun_flare")
    k.light("AREA", (1.2, 19.0, 14.0), (1.0, 0.75, 0.38), 6500, 8.0, target=(-0.8, -1.5, 1.8))

    k.camera((-1.2, -5.0, 1.65), (0.4, 18.0, 5.0), lens=30)
    k.post(mist=(14, 58, (0.76, 0.62, 0.48), 0.32), bloom=0.55, bloom_threshold=0.9, contrast=8, saturation=1.12, vignette=0.2)
