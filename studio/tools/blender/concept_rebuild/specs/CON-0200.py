"""CON-0200 Top-down overhead forest floor study: weathered hollow fallen trunk, sword-ferns, leaf litter, and fallen arrows."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Top-Down Forest Floor, Hollow Trunk & Ferns"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Weathered hollow fallen tree trunk across the forest floor", src="description / lighting", tags=["trunk"], min=0.06, where="center"),
    dict(item="Dense emerald sword-ferns surrounding the fallen trunk", src="description / lighting", tags=["ferns"], min=0.08),
    dict(item="Scattered copper-russet autumn leaf litter and twigs", src="description / palette", tags=["litter"], min=0.02),
    dict(item="Fallen Mahabharata arrows resting in the leaf litter", src="story_purpose", tags=["arrows"], min=0.002),
    dict(item="Damp dark-umber forest soil ground plane", src="lighting / palette", tags=["ground"], min=0.25),
    dict(item="90-degree overhead bird's-eye camera", src="camera", cam=dict(pitch_max=-80)),
    dict(item="Soft dappled canopy daylight with warm sunlit pockets and deep undergrowth shadow", src="lighting / style", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import bpy
    rnd = random.Random(200)
    k.render_setup(samples=20, style="photoreal", exposure=-0.1)
    k.world_sky(zenith=(0.12, 0.20, 0.14), horizon=(0.24, 0.30, 0.22), ground=(0.04, 0.03, 0.02), strength=0.65)

    # Damp dark-umber forest floor
    k.ground(size=24, c1=(0.04, 0.028, 0.018), c2=(0.095, 0.065, 0.038), scale=3.2, rough=0.95, bump=0.75)

    # Weathered silver-taupe fallen trunk with moss patch and hollow end
    bark = k.mat_noise("deadwood", (0.14, 0.12, 0.10), (0.28, 0.24, 0.20), scale=6.0, rough=0.9, bump=0.75)
    moss = k.mat_noise("trunk_moss", (0.04, 0.11, 0.03), (0.10, 0.22, 0.06), scale=8.0, rough=0.88, bump=0.45)
    hollow = k.mat("hollow_core", (0.015, 0.01, 0.008), rough=0.95)
    tr = k.cyl("fallen_trunk", 0.32, 3.2, (-1.1, -0.5, 0.22), bark, seg=18, r2=0.25, rot=(88, 0, -58))
    k.displace(tr, 0.06, 0.45, 4)
    stub = k.cyl("trunk_stub", 0.11, 0.75, (0.2, 0.15, 0.28), bark, seg=10, r2=0.05, rot=(55, 25, -20))
    cav = k.cyl("trunk_hollow", 0.18, 0.12, (-1.05, -0.47, 0.22), hollow, seg=14, rot=(88, 0, -58))
    moss_cap = k.sphere("moss_patch", 0.26, (-0.15, 0.05, 0.36), moss, seg=12, scale=(2.2, 0.7, 0.45))
    moss_cap.rotation_euler = (0, 0, math.radians(32))
    for o in (tr, stub, cav, moss_cap):
        k.tag(o, "trunk")

    # Dense radiating emerald/pine sword-ferns
    fern_m1 = k.mat_noise("sword_fern1", (0.04, 0.14, 0.04), (0.12, 0.32, 0.08), scale=5.0, rough=0.55, bump=0.2)
    fern_m2 = k.mat_noise("sword_fern2", (0.02, 0.09, 0.03), (0.08, 0.22, 0.06), scale=5.0, rough=0.65, bump=0.2)
    fern_spots = [
        (-1.1, 0.8, 0.85, 15), (-0.4, 1.0, 0.95, 70), (0.85, 0.75, 1.05, 130),
        (1.3, -0.3, 0.9, 200), (0.95, -0.95, 0.85, 260), (-0.85, -0.95, 0.9, 310),
        (-1.45, -0.15, 0.8, 45), (0.15, -1.05, 0.78, 175),
    ]
    for i, (fx, fy, sz, yaw) in enumerate(fern_spots):
        fc = k.fern_card((fx, fy, 0.06), size=sz, m=fern_m1 if i % 2 == 0 else fern_m2,
                         rot=(12, 0, yaw), seed=i + 1, fronds=9, name=f"fern_{i}")
        k.tag(fc, "ferns")

    # Scattered copper/russet autumn leaf litter & twigs
    leaf_m = k.mat_noise("autumn_leaf", (0.28, 0.11, 0.03), (0.48, 0.20, 0.05), scale=12.0, rough=0.72)
    twig_m = k.mat("twig", (0.16, 0.11, 0.07), rough=0.85)
    for i in range(42):
        lx, ly = rnd.uniform(-1.9, 1.9), rnd.uniform(-1.3, 1.3)
        lf = k.disc(f"leaf_{i}", rnd.uniform(0.045, 0.095), (lx, ly, 0.015), leaf_m,
                    rot=(rnd.uniform(-10, 10), rnd.uniform(-10, 10), rnd.uniform(0, 360)), seg=6)
        lf.scale = (1.6, 0.75, 1.0)
        k.tag(lf, "litter")
    for i in range(10):
        tx, ty = rnd.uniform(-1.6, 1.6), rnd.uniform(-1.1, 1.1)
        k.tag(k.cyl(f"twig_{i}", 0.014, rnd.uniform(0.35, 0.85), (tx, ty, 0.025), twig_m, seg=6,
                    rot=(88, 0, rnd.uniform(0, 180))), "litter")

    # Two fallen Mahabharata arrows resting in the leaf litter
    sh_m = k.mat("arrow_gold", (0.55, 0.38, 0.12), rough=0.35, metal=0.8)
    hd_m = k.mat("arrow_iron", (0.25, 0.27, 0.30), rough=0.28, metal=0.9)
    k.tag(k.arrow((-0.45, -0.55, 0.05), (0.38, -0.25, 0.04), r=0.014, m=sh_m, head_m=hd_m, name="fallen_arrow1"), "arrows")
    k.tag(k.arrow((0.55, 0.35, 0.05), (-0.12, 0.78, 0.06), r=0.014, m=sh_m, head_m=hd_m, name="fallen_arrow2"), "arrows")

    # Dappled canopy sunlight through overhead gobo cards
    gobo_m = k.mat("canopy_blocker", (0.02, 0.04, 0.02), rough=0.9)
    for i, (gx, gy) in enumerate(((-0.8, 0.4), (0.9, -0.2), (-0.2, -0.8), (0.4, 0.9))):
        k.plane(f"canopy_gobo_{i}", 1.4, 1.1, (gx, gy, 4.6), gobo_m, rot=(0, 0, i * 35))
    k.sun(azimuth=-35, elevation=62, color=(1.0, 0.94, 0.80), strength=4.2, angle=4.0)
    k.light("AREA", (0.0, 0.0, 4.2), color=(0.55, 0.72, 0.65), energy=180, size=3.5, target=(0, 0, 0))

    k.camera((0.0, 0.0, 3.6), (0.0, 0.02, 0.0), lens=35)
    k.post(bloom=0.25, bloom_threshold=0.95, contrast=8, saturation=1.08, vignette=0.28)
