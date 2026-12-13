"""CON-0025 Sunset Yamuna Stone Causeway. Low 35 mm rear follow behind Krishna and a white horse on a narrow
weathered stone causeway that cuts across mirror-still sunset water reflecting violet-gold clouds; palm silhouettes on
the far bank. REF-0009 cell (0,7): child and calf walking away along a stone causeway into a gold-violet sunset
(cartoon characters not reproduced; our heroes walk instead)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Sunset Yamuna Stone Causeway"
TARGET_CELL = (0, 7)
CHECKLIST = [
    dict(item="Walkers seen from behind on the causeway", src="description / camera", tags=["walkers"], min=0.02,
         where="center"),
    dict(item="Narrow weathered stone causeway leading away", src="description / assets", tags=["causeway"], min=0.05),
    dict(item="Mirror-still river water reflecting the sky", src="description / assets", tags=["water"], min=0.2),
    dict(item="Violet-gold sunset clouds", src="description", tags=["clouds"], min=0.04, where="upper_half"),
    dict(item="Low gentle 35 mm dolly behind the walkers", src="camera", cam=dict(lens_min=33, lens_max=37, z_max=1.3)),
    dict(item="Golden-hour sky light mirrored in the water", src="lighting", visual=True),
    dict(item="Warm golden-orange sunset against dark silhouettes", src="style / palette", visual=True),
]
VISUAL = {5: "partial: violet-to-orange sunset mirrored in still water with a low sun glint; the cloud volumes read as soft dark blobs hanging low (and mirrored), not lit violet-gold cloud banks",
          6: "partial: warm golden-orange vs dark silhouettes works; far-bank trees read as flat mushroom shapes, not palms. Cell (0,7) on this landscape sheet stacks 4 frames, so vs_target_cell is rough"}


def build(k):
    import math
    import random
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.0)
    sd = Vector((0.15, 1.0, 0.06)).normalized()
    k.world_sky(zenith=(0.22, 0.16, 0.42), horizon=(0.95, 0.45, 0.2), ground=(0.1, 0.07, 0.1), strength=0.9,
                sun_dir=tuple(sd), sun_color=(1.0, 0.6, 0.25), sun_glow=2.0, glow_size=0.012)
    k.sun(azimuth=171, elevation=4, color=(1.0, 0.55, 0.25), strength=2.5)
    # mirror water
    water = k.plane("river", 600, 600, (0, 100, -0.05), k.mat("mirror_water", (0.02, 0.025, 0.04), rough=0.02, spec=1.0))
    k.tag(water, "water")
    # causeway: uneven weathered slabs on low piers
    rnd = random.Random(3)
    stone = k.mat_noise("causeway_stone", (0.16, 0.12, 0.09), (0.33, 0.26, 0.2), scale=3, rough=0.85, bump=0.8)
    S = []
    y = -6.0
    while y < 90:
        L = rnd.uniform(1.6, 2.4)
        S.append(k.box(f"slab{len(S)}", (1.7 + rnd.uniform(-0.1, 0.1), L - 0.08, 0.3),
                       (rnd.uniform(-0.04, 0.04), y + L / 2, 0.12 + rnd.uniform(-0.03, 0.03)), stone,
                       rot=(rnd.uniform(-1.5, 1.5), rnd.uniform(-1.5, 1.5), rnd.uniform(-1.5, 1.5))))
        S.append(k.box(f"pier{len(S)}", (1.4, 0.5, 0.6), (0, y + 0.3, -0.3), stone))
        y += L
    for o in S:
        k.tag(o, "causeway")
    # walkers heading away from camera
    h1 = k.hero("krishna", (-0.3, 2.0, 0.27), face=180, pose_name="stand", scale=1.0, tag_name="walkers")
    k.tag(k.kit("krk_horse_white", (0.45, 3.0, 0.27), face=178), "walkers")   # white horse walks beside him (one rig: memory)
    # far bank: low dark tree line and palms
    dark = k.mat("bank_dark", (0.02, 0.015, 0.02), rough=0.9)
    B = [k.box("far_bank", (400, 6, 1.0), (0, 150, 0.3), dark)]
    for i in range(12):
        x = rnd.uniform(-80, 80)
        t, c = k.tree((x, 140 + rnd.uniform(-2, 2), 0), h=rnd.uniform(8, 12), trunk_r=0.5, canopy_r=7, bark=dark,
                      leaf=dark, seed=i, canopy_blobs=8, flat=0.4, name=f"palm{i}")
        B += [t, c]
    for o in B:
        k.tag(o, "bank")
    cl = k.cloud_blobs((0, 200, 32), (170, 30, 8), 16, r=(14, 28), color=(0.32, 0.24, 0.4), density=2.0, seed=5,
                       name="sunset_cloud")
    for o in cl:
        k.tag(o, "clouds")
    k.camera((0.2, -4.5, 1.28), (0.0, 30, 1.2), lens=35)
    k.post(mist=(60, 300, (0.9, 0.5, 0.3), 0.12), bloom=0.7, bloom_threshold=0.9, vignette=0.3, contrast=8,
           saturation=1.1)
