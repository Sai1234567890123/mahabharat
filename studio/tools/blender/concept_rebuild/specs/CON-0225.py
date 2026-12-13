"""CON-0225 High-angle terrain diorama overview: sculpted grassy hills, central jagged crag, cloud gobos & valley mist."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Rolling Hills, Monolith Crag & Valley Mist Diorama"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Sculpted rolling grassy hills across wide terrain", src="description / style", tags=["hills"], min=0.35),
    dict(item="Central jagged slate-rock monolith crag rising from valley", src="style (art_style/camera)", tags=["crag"], min=0.05),
    dict(item="Low-lying valley mist layer and dappled cloud-shadow bands", src="description / style", tags=["mist_layer"], min=0.04),
    dict(item="High-angle wide terrain overlook framing", src="description / camera", cam=dict(lens_max=34, z_min=4.0, pitch_max=-8)),
    dict(item="Low-angle directional sunlight dappled by overhead cloud gobos", src="lighting_plan / style", visual=True),
    dict(item="Rich dark emerald shadows, sunlit moss-gold slopes, and stormy slate sky", src="style / palette", visual=True),
]
VISUAL = {4: "partial: crisp warm side sun gives clean terrain shadows and one cloud-shadow band crosses the far hill, but the gobo dapple is sparse and the valley mist shows as flat pale sheets with hard edges, not a noise volume", 5: "partial: moss-gold sunlit slopes and darker emerald shade read, slate crag is cool grey; the sky is a flat pale blue-grey, not stormy slate"}


def build(k):
    import bpy
    rnd = random.Random(225)
    k.render_setup(samples=20, style="3d", exposure=-0.1)
    k.world_sky(zenith=(0.14, 0.22, 0.34), horizon=(0.56, 0.62, 0.68), ground=(0.05, 0.08, 0.04), strength=0.85)

    # Rolling sculpted emerald-olive grassy hills
    grass_m = k.mat_noise("hill_grass", (0.04, 0.10, 0.03), (0.22, 0.28, 0.08), scale=0.09, rough=0.88, bump=0.45)
    k.tag(k.plane("valley_base", 240, 240, (0, 40, 0), grass_m), "hills")
    for hx, hy, r, h, sd in ((-18, 12, 16, 6.5, 1), (18, 16, 18, 7.5, 2), (-24, 34, 22, 9.5, 3), (22, 38, 22, 10.5, 4), (0, 62, 34, 14.0, 5)):
        hl = k.sphere(f"hill_{sd}", r, (hx, hy, -r * 0.45), grass_m, seg=18, scale=(1.4, 1.1, h / r + 0.45))
        k.displace(hl, 0.9, 5.0, sd)
        k.tag(hl, "hills")

    # Central jagged slate-rock monolith crag
    slate_m = k.mat_noise("crag_slate", (0.08, 0.10, 0.12), (0.20, 0.22, 0.25), scale=0.6, rough=0.82, bump=0.65)
    crag_parts = [
        k.cyl("crag_main", 3.6, 12.5, (0.0, 14.0, 0.0), slate_m, seg=7, r2=0.65, rot=(4, -12, 15), smooth=False),
        k.cyl("crag_sub1", 2.4, 8.5, (-2.8, 13.5, 0.0), slate_m, seg=6, r2=0.45, rot=(-6, -18, 45), smooth=False),
        k.cyl("crag_sub2", 2.2, 7.2, (2.6, 15.2, 0.0), slate_m, seg=6, r2=0.35, rot=(8, 16, -30), smooth=False),
    ]
    cr = k.join(crag_parts, "crag")
    k.displace(cr, 0.65, 2.2, 9)
    k.tag(cr, "crag")

    # Low-lying ground mist layer (soft glowing mist planes) + overhead cloud gobos
    mist_m = k.glow_falloff("valley_mist", (0.72, 0.78, 0.85), 0.55, 1.8)
    for i in range(6):
        mp = k.plane(f"mist_sheet_{i}", 45, 18, (rnd.uniform(-8, 8), 8 + i * 7.5, 0.85 + i * 0.25), mist_m)
        mp.visible_shadow = False
        k.tag(mp, "mist_layer")

    gobo_m = k.mat("cloud_gobo", (0.1, 0.1, 0.12), rough=0.9)
    for i, (gx, gy) in enumerate(((-12, 6), (8, 14), (-6, 28), (14, 34), (-22, 20), (24, 4), (2, 44), (-16, 48), (20, 52))):
        k.plane(f"cloud_shadow_{i}", 14, 10, (gx, gy, 24.0), gobo_m, rot=(0, 0, i * 28))

    k.sun(azimuth=-55, elevation=24, color=(1.0, 0.88, 0.58), strength=4.6, angle=3.5)
    k.light("AREA", (0.0, -10.0, 16.0), color=(0.55, 0.68, 0.88), energy=1200, size=14.0, target=(0, 14, 2))

    k.camera((-3.6, -12.0, 8.5), (0.0, 13.0, 3.2), lens=28)
    k.post(mist=(18, 110, (0.52, 0.60, 0.70), 0.52), bloom=0.35, bloom_threshold=0.9, contrast=8, vignette=0.22)
