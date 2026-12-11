"""CON-0094 Overgrown ruin establishing shot (post-war). Wide, low eye-level push-in through moss-eaten temple ruins in
cool overcast mist; the one warm note is an amber lantern beside swords laid to rest on a fallen stone altar."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Overgrown Ruins: Swords at Rest by the Lantern"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Ancient overgrown stone ruins (broken pillars, arches, fallen drums)", src="description / art_style", tags=["ruins"], min=0.08),
    dict(item="Forest reclaiming the site: canopy trees, moss ground, grass", src="required_assets / palette", tags=["forest"], min=0.15),
    dict(item="Swords laid to rest on a stone altar (focal point)", src="lighting_plan", tags=["swords"], min=0.002),
    dict(item="Single warm glowing amber lantern beside the swords", src="lighting_plan", tags=["lantern"], min=0.0004),
    dict(item="Misty slate-blue peaks / valley haze behind", src="palette / vfx", tags=["peaks"], min=0.01),
    dict(item="Wide low-to-eye-level push-in", src="camera_plan", cam=dict(z_max=2.0, lens_max=35)),
    dict(item="Cool overcast fill with one warm amber focal; moss green, slate-blue mist, wet obsidian stone", src="lighting_plan / palette",
         visual=True),
    dict(item="Quiet, misty, reverent: nature reclaims what was left behind", src="vfx_requirements / atmosphere", visual=True),
]
VISUAL = {6: "partial: cool grey-green overcast with one amber lantern on the altar reads, but the mist is grey rather than slate-blue and the warm pool on the swords is small; peaks are faint", 7: "partial: quiet misty grove of broken columns and canopy trees; kit pillars read a bit spindly/sci-fi and the arches sit above frame, swords are thin lines at this width"}


def build(k):
    import random
    from mathutils import Vector
    rnd = random.Random(9)
    k.render_setup(samples=20, style="photoreal", exposure=0.2)
    k.world_sky(zenith=(0.32, 0.4, 0.5), horizon=(0.62, 0.68, 0.74), ground=(0.12, 0.15, 0.1), strength=1.0)
    k.sun(azimuth=30, elevation=40, color=(0.85, 0.9, 1.0), strength=1.2, angle=8)
    moss_g = k.mat_noise("moss_ground", (0.07, 0.14, 0.05), (0.15, 0.24, 0.08), scale=0.8, rough=0.95, bump=0.4)
    k.tag(k.plane("ground", 600, 600, (0, 100, 0), moss_g), "forest")
    stone = k.mat_noise("wet_stone", (0.12, 0.13, 0.13), (0.2, 0.25, 0.14), scale=1.2, rough=0.45, bump=0.6)
    # ruined colonnade marching away, pillars broken at random heights, a few arches still standing
    R = []
    for side in (-1, 1):
        for i in range(7):
            y = 2 + i * 5.5
            hgt = rnd.choice((7.0, 7.0, 5.2, 3.6, 2.2)) if i else 7.0
            R.append(k.pillar((side * 5.5, y, 0), h=hgt, r=0.55, m=stone, bands=4, name=f"pil{side}{i}"))
            if hgt == 7.0 and i % 2 == 0:
                R.append(k.arch((side * 5.5, y, 8.6), (side * 5.5, y + 5.5, 8.6), 2.0, 0.8, stone, name=f"arch{side}{i}"))
    R.append(k.arch((-5.5, 2, 8.6), (5.5, 2, 8.6), 3.5, 1.0, stone, name="gate_arch"))
    for i in range(6):   # fallen drums
        R.append(k.cyl(f"drum{i}", 0.55, 1.2, (rnd.uniform(-4, 4), rnd.uniform(6, 30), 0.55), stone, seg=16,
                       rot=(90, 0, rnd.uniform(0, 180))))
    R.append(k.box("back_wall", (14, 1.5, 6), (0, 40, 3), stone))
    ruins = k.join(R, "ruins")
    k.displace(ruins, 0.06, 0.4, 2)
    k.tag(ruins, "ruins")
    # moss blankets on the stone, grass and canopy trees closing in
    moss = k.mat_noise("moss", (0.08, 0.2, 0.05), (0.16, 0.32, 0.08), scale=2.0, rough=0.95, bump=0.5)
    M = [k.sphere(f"moss{i}", rnd.uniform(0.4, 0.9), (rnd.choice((-5.5, 5.5)) + rnd.uniform(-0.6, 0.6), rnd.uniform(2, 36),
                                                       rnd.uniform(0.2, 2.5)), moss, seg=10, scale=(1.2, 1.2, 0.5)) for i in range(0)]
    k.tag(k.grass((0, 6), (14, 18), n=5000, h=(0.12, 0.38), m=k.mat("grass_m", (0.1, 0.2, 0.06), rough=0.9), seed=3), "forest")
    bark = k.mat_noise("bark", (0.08, 0.07, 0.05), (0.14, 0.12, 0.08), scale=3, rough=0.9, bump=0.5)
    leaf = k.mat_noise("leaf", (0.05, 0.13, 0.04), (0.1, 0.22, 0.06), scale=1.0, rough=0.85, bump=0.3)
    for i, (x, y, hh) in enumerate(((-12, 6, 16), (12, 10, 18), (-11, 24, 20), (13, 28, 17), (-3, 46, 22), (6, 50, 19), (-16, -4, 14),
                                    (16, -2, 15))):
        t, c = k.tree((x, y, 0), h=hh, trunk_r=0.9, canopy_r=8, bark=bark, leaf=leaf, seed=i, roots=12, name=f"tree{i}")
        k.tag(t, "forest"); k.tag(c, "forest")
    # slate-blue misty peaks beyond the valley
    k.tag(k.mountains((0, 380), 900, 170, depth=40, m=k.mat("peaks_m", (0.38, 0.44, 0.55), rough=1.0), seed=4), "peaks")
    # fallen stone altar with swords laid to rest, amber lantern beside them
    altar = k.box("altar", (2.2, 1.1, 0.7), (0.6, -4.0, 0.35), stone, rot=(0, 3, 8))
    k.tag(altar, "ruins")
    steel = k.mat("old_steel", (0.35, 0.33, 0.3), rough=0.35, metal=0.9)
    S = []
    for i in range(3):
        S.append(k.sword((-0.2 + i * 0.5, -4.15 + 0.1 * i, 0.73), 1.05, steel, rot=(90 - 4 + i * 3, 0, 80 + i * 12), name=f"sword{i}"))
    for i, x in enumerate((-1.0, -0.55, 2.1)):   # two blades planted in the earth beside the altar
        S.append(k.sword((x, -4.3, 0.0), 1.05, steel, rot=(rnd.uniform(-8, 8), rnd.uniform(-10, 10), 0), name=f"planted{i}"))
    k.tag(k.join(S, "swords"), "swords")
    amber = k.emission("lantern_glow", (1.0, 0.6, 0.2), 25)
    frame = k.mat("lantern_iron", (0.05, 0.04, 0.03), rough=0.6, metal=0.7)
    L = [k.cyl("lantern_body", 0.09, 0.2, (1.45, -4.05, 0.72), amber, seg=12),
         k.cyl("lantern_cap", 0.12, 0.07, (1.45, -4.05, 0.92), frame, seg=12, r2=0.03),
         k.torus("lantern_ring", 0.1, 0.012, (1.45, -4.05, 0.72), frame, seg=16, minor=6)]
    k.tag(k.join(L, "lantern"), "lantern")
    k.light("POINT", (1.45, -4.05, 0.85), color=(1.0, 0.55, 0.2), energy=350, size=0.1)
    k.camera((-0.5, -9.2, 1.3), (0.5, 6, 2.9), lens=28)
    k.post(mist=(10, 140, (0.55, 0.62, 0.72), 0.55), bloom=0.4, saturation=0.95, contrast=6, vignette=0.25)
