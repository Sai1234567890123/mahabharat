"""CON-0386 Monumental dark-fantasy flooded Angkor/Indraprastha temple hall: towering weathered stone colonnades
and tiered prang spires reflected in a dark flooded hall floor, anchored by a colossal ruined guardian statue and
tiny lone silhouette pierced by diagonal teal-amber overhead god-rays."""
import math

TITLE = "Flooded dark-fantasy temple hall: towering ruins, statue & overhead god-rays"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Monumental weathered stone pillars, arches, and tiered prang spires", src="required_assets / description", tags=["temple_ruins"], min=0.28),
    dict(item="Colossal weathered stone guardian statue inside the hall", src="required_assets / shot scale", tags=["statue_ruin"], min=0.04),
    dict(item="Dark flooded mirror hall floor reflecting light shafts", src="description / vfx", tags=["flooded_floor"], min=0.16, where="bottom"),
    dict(item="Tiny lone hero silhouette standing in the flooded nave for scale", src="shot scale / description", tags=["silhouette"], min=0.006),
    dict(item="Piercing diagonal overhead god-ray shafts cutting through dense fog", src="lighting / vfx", tags=["god_rays"], min=0.03, where="top"),
    dict(item="Grand low-angle upward wide temple hall vista", src="camera", cam=dict(lens_max=28, z_max=2.4, pitch_min=4)),
    dict(item="Brooding slate-teal volumetric fog pierced by crisp overhead light shafts and specular water bounce", src="lighting", visual=True),
]
VISUAL = {6: "partial: slate-teal palette and a bright overhead shaft cluster read, but the shafts are a short pale bundle at the top rather than long diagonal beams through fog, no volumetric fog shows and the water bounce is a small patch"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="photoreal", exposure=-0.05)
    k.world_sky(zenith=(0.02, 0.06, 0.08), horizon=(0.07, 0.16, 0.18), ground=(0.015, 0.03, 0.035), strength=0.7)
    k.sun(azimuth=145, elevation=34, color=(0.75, 0.92, 0.95), strength=3.6)

    moss_stone = k.mat_noise("angkor_moss", (0.08, 0.12, 0.10), (0.20, 0.26, 0.20), scale=1.2, rough=0.78, bump=0.55)
    dark_stone = k.mat_noise("angkor_dark", (0.04, 0.05, 0.06), (0.12, 0.14, 0.15), scale=1.5, rough=0.72, bump=0.5)

    # Dark shallow flooded mirror floor + broken stepping slabs
    water = k.plane("flooded_floor", 140.0, 140.0, (0.0, 22.0, 0.0), k.mat("flood_mirror", (0.015, 0.04, 0.045), rough=0.04, spec=0.95))
    k.tag(water, "flooded_floor")
    for sy in (-4.0, 3.0, 9.0):
        slab = k.box(f"slab_{sy}", (3.4, 2.2, 0.14), (0.0, sy, 0.04), dark_stone)
        k.tag(slab, "flooded_floor")

    # Monumental flooded pillared hall & tiered Angkor/Indian prang spires
    for i in range(6):
        y = -1.0 + i * 6.5
        for sx in (-1, 1):
            p = k.pillar((sx * 7.2, y, 0.0), h=13.5, r=0.72, m=moss_stone, name=f"ang_p{sx}_{i}")
            k.tag(p, "temple_ruins")
            if i > 0:
                a = k.arch((sx * 7.2, y - 6.5, 14.5), (sx * 7.2, y, 14.5), 2.5, 0.85, dark_stone, name=f"ang_a{sx}_{i}", pointed=0.8)
                k.tag(a, "temple_ruins")
        if i % 2 == 1:
            cross = k.arch((-7.2, y, 14.5), (7.2, y, 14.5), 4.2, 0.9, dark_stone, name=f"ang_x{i}", pointed=1.0)
            k.tag(cross, "temple_ruins")

    prang_l = k.spire((-11.5, 34.0, 0.0), h=22.0, r=4.2, m=moss_stone, tiers=9, name="prang_l")
    prang_r = k.spire((11.5, 36.0, 0.0), h=20.0, r=3.8, m=moss_stone, tiers=8, name="prang_r")
    k.tag(prang_l, "temple_ruins")
    k.tag(prang_r, "temple_ruins")

    # Colossal guardian statue inside the far nave
    statue = k.guardian_statue((0.0, 23.0, 0.0), h=20.0, m=moss_stone, face=0.0, weapon="gada", name="statue_ruin")
    k.tag(statue, "statue_ruin")

    # Tiny lone silhouette on foreground slab
    hero = k.hero("arjuna", (0.0, -4.0, 0.11), 180, "stand", tag_name="silhouette",
                  silhouette=k.silhouette_mat("ruin_sil", (0.015, 0.02, 0.025)))
    A.slim(hero, 1)

    # Piercing overhead volumetric-style god-rays
    for r in k.light_rays((-9.0, 16.0, 28.0), (-1.0, 18.0, 4.0), n=9, length=20, spread=9, width=(0.35, 1.2),
                          color=(0.72, 0.94, 0.98), strength=1.4, seed=86):
        k.tag(r, "god_rays")

    k.light("SPOT", (-6.0, 14.0, 24.0), (0.72, 0.94, 0.98), 32000, 3.0, target=(0.0, 14.0, 0.0), spot=50.0)
    k.light("AREA", (0.0, 26.0, 10.0), (0.28, 0.65, 0.72), 4200, 8.0, target=(0.0, 4.0, 1.0))

    k.camera((0.0, -11.5, 1.5), (0.0, 22.0, 7.2), lens=22)
    k.post(mist=(14, 65, (0.06, 0.16, 0.18), 0.48), bloom=0.55, contrast=10, saturation=1.08, vignette=0.28)
