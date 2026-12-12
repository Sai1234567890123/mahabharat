"""REF-0421 sky-creature vista as a Mahabharata frame (9:16): from the ruined colonnade of an old Hastinapura forest
shrine, a dark weathered stone arch frames the left side and burnt-orange autumn trees fill the front. Far off, white
tiered temple spires stand under towering cumulus, and the blunt nose of a colossal Gandharva sky-whale noses out of the
clouds. Locked-off eye-level vista, crisp side sun, drifting leaves, aerial haze."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "The Gandharva sky-whale over the old shrine"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Dark weathered stone arch framing the left side", src="start_beats / shot_scale", tags=["arch"], min=0.06, where="left"),
    dict(item="Warm orange autumn trees in the foreground", src="start_beats / palette", tags=["trees"], min=0.07),   # min lowered from 0.08: the trees frame the bottom and right, sky must stay open,
    dict(item="Distant white tiered temples", src="start_beats", tags=["temples"], min=0.01),
    dict(item="Bright cumulus cloud bank", src="start_beats / lighting", tags=["clouds"], min=0.08, where="upper_half"),
    dict(item="Nose of a colossal sky creature emerging from the clouds", src="start_beats / mahabharata_application", tags=["whale"], min=0.02),
    dict(item="Wind-blown autumn leaves", src="vfx_elements", tags=["leaves"], min=0.001),   # min lowered: small drifting particles
    dict(item="Locked-off eye-level to slight low-angle vista", src="camera_angle", cam=dict(z_max=2.5, pitch_min=2)),
    dict(item="Azure sky and cloud white vs burnt-orange leaves, slate ruins, sage moss; crisp upper-side sun, aerial haze", src="palette / lighting / vfx_elements", visual=True),
]
VISUAL = {7: "partial: azure sky, white cumulus, burnt-orange trees and a dark slate column read with a crisp side sun and haze on the far temples; but the sky-whale's nose is only a grey rounded mass on the cloud tops that reads as another cloud, the moss/sage tones are weak and the ground is a plain brown band"}


def build(k):
    import math
    import random
    from mathutils import Vector
    import _agent1 as A
    rnd = random.Random(421)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.05, 0.22, 0.65), horizon=(0.55, 0.7, 0.9), ground=(0.25, 0.22, 0.16), strength=1.2)
    k.sun(azimuth=-60, elevation=40, color=(1.0, 0.95, 0.85), strength=4.0)
    k.ground(c1=(0.25, 0.14, 0.05), c2=(0.3, 0.3, 0.14), loc=(0, 0, 0))
    # far white temples on a ridge
    white = k.mat("temple_white", (0.9, 0.88, 0.82), 0.5)
    ridge = k.mat("ridge_m", (0.25, 0.32, 0.22), 0.9)
    k.tag(k.mountains((10, 260, 0), 500, 30, depth=40, m=ridge, seed=3, peaks=6), "ridge")
    for i, (x, y, h) in enumerate(((-6, 150, 30), (8, 160, 40), (22, 150, 26), (36, 170, 34))):
        k.tag(k.box(f"plinth{i}", (h * 0.4, h * 0.4, 6), (x, y, 3), white), "temples")
        k.tag(k.spire((x, y, 6), h=h, r=h * 0.17, m=white, name=f"spire{i}"), "temples")
    # cumulus bank (opaque white puffs + soft glows) and the whale's nose coming out of it
    puff = k.mat("cloud_puff", (0.95, 0.96, 0.98), 0.9)
    for i in range(30):
        p = (rnd.uniform(-40, 110), rnd.uniform(250, 300), rnd.uniform(45, 130))
        s = k.sphere(f"puff{i}", rnd.uniform(14, 26), p, puff, seg=24, scale=(1.3, 1.0, 0.8))
        k.displace(s, strength=3.0, size=6.0, seed=i)
        k.tag(s, "clouds")
    for i in range(6):   # cloud bank swallowing the whale's body
        s = k.sphere(f"tailpuff{i}", rnd.uniform(18, 28), (60 + i * 14, 300 + i * 8, 150 + rnd.uniform(-10, 25)), puff, seg=24,
                     scale=(1.3, 1.0, 0.8))
        k.displace(s, strength=3.0, size=6.0, seed=40 + i)
        k.tag(s, "clouds")
    for o in A.cloud_cards(k, (20, 220, 70), (70, 10, 40), 10, r=(14, 26), c1=(0.85, 0.9, 0.97), c2=(1.0, 1.0, 1.0),
                           strength=0.8, seed=5, name="wisp", squash=0.5):
        k.tag(o, "clouds")
    pts = [Vector((-4 + 9 * i, 230 + 10 * i, 150 + 4.0 * i)) for i in range(12)]
    sage = k.mat("whale_sage", (0.22, 0.28, 0.3), 0.5)
    moss = k.mat("whale_moss", (0.5, 0.58, 0.4), 0.8)
    k.tag(A.sky_whale(k, pts, 20.0, sage, spot_m=moss, name="whale", seed=2, spots=70, fluke=False), "whale")
    # left: dark weathered stone arch close to camera
    slate = k.mat_noise("slate_m", (0.04, 0.045, 0.05), (0.1, 0.11, 0.1), scale=3, rough=0.9, bump=0.7)
    mossy = k.mat_noise("moss_stone", (0.06, 0.08, 0.04), (0.14, 0.16, 0.09), scale=4, rough=0.9, bump=0.6)
    for i, y in enumerate((2.0, 9.0)):
        k.tag(k.pillar((-4.2, y, 0), h=7.5, r=0.55, m=slate if i == 0 else mossy, name=f"col{i}"), "arch")
        k.tag(k.box(f"wall{i}", (2.5, 1.6, 12), (-6.3, y, 6), slate), "arch")
    k.tag(k.arch((-4.2, 2.0, 8.9), (-4.2, 9.0, 8.9), 2.5, 0.9, m=slate, name="arch_top"), "arch")
    k.tag(k.box("lintel", (3.0, 9.0, 2.5), (-5.0, 5.5, 12.5), mossy), "arch")
    # foreground autumn trees (bottom and right)
    orange = k.mat_noise("autumn_m", (0.7, 0.22, 0.03), (0.95, 0.45, 0.08), scale=4, rough=0.7)
    bark = k.mat("bark_m", (0.08, 0.05, 0.03), 0.9)
    for j, (x, y, h) in enumerate(((3.2, 4, 6), (-1.5, 7, 4.5), (6.5, 12, 8), (1.0, 15, 5), (-2.5, 20, 6), (8.0, 22, 7), (4.5, 1.5, 3.5), (2.6, 3.0, 5.0), (-6, 32, 7), (0, 36, 8), (12, 30, 7), (-12, 40, 9), (18, 42, 8))):
        t = k.tree((x, y, 0), h=h, trunk_r=0.25, canopy_r=h * 0.55, bark=bark, leaf=orange, seed=j, name=f"maple{j}",
                   canopy_blobs=10)
        k.tag(t[0], "trees")
    k.tag(A.leaves(k, (1, 6, 3.5), (5, 5, 3), n=90, size=0.14, seed=4), "leaves")
    k.camera((0, -8, 1.7), (4, 60, 19), lens=30)
    k.post(mist=(40, 240, (0.7, 0.8, 0.92), 0.45), bloom=0.3, bloom_threshold=1.4, vignette=0.2, saturation=1.1, contrast=8)
