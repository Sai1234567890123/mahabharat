"""CON-0175 Naga-loka serpent falls (LOOK): wide multi-plane painterly establishing shot of twin colossal moss-draped
serpent-head stone monoliths pouring narrow turquoise-white waterfalls into a misty pool, dark mossy foreground ledges
with red toadstools and fern silhouettes, warm lime-gold god rays from upper left through the canopy (2D anime/painterly
look approximated with Cycles + posterize/kuwahara). Krishna stands small on a mid-ground rock for scale."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Naga-loka Sanctuary: Twin Serpent Falls"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Twin colossal carved serpent-head monoliths", src="description", tags=["monoliths"], min=0.12),
    dict(item="Narrow turquoise-white waterfalls pouring from the serpent heads", src="description / vfx", tags=["falls"], min=0.02),
    dict(item="Misty turquoise pool and spray at the base", src="vfx / palette", tags=["pool"], min=0.04),
    dict(item="Dark mossy foreground ledges with red mushrooms and fern silhouettes", src="description / camera_angle", tags=["ledges"], min=0.08),
    dict(item="Distant sunlit forest behind", src="vfx_requirements", tags=["forest"], min=0.06),
    dict(item="Krishna small on a mid-ground rock (hero focus, scale)", src="hero_focus", tags=["krishna"], min=0.0008),
    dict(item="Locked wide eye-level / slight low establishing frame", src="camera_angle", cam=dict(z_max=4, lens_max=35)),
    dict(item="Warm pale-gold god rays from upper left onto the cool cascade, luminous mist", src="lighting", visual=True),
    dict(item="Emerald, misty cyan-white, lime-gold, olive-black foreground, crimson toadstool accents; painterly", src="palette / style", visual=True),
]
VISUAL = {7: "partial: (preview 4) warm upper-left key and bright cyan-white spray at the fall bases, luminous pale mist; no visible god-ray shafts, the light reads flat and hazy rather than lime-gold",
          8: "partial: emerald/sage canopy, cyan-white falls and pool, olive-black foreground ledges with crimson toadstools, posterized painterly look; the serpent monoliths read as mossy rounded blobs blending into the trees (no carved naga faces), falls are flat white bars, background mist greys the palette"}
CAM = (0.0, -16.0, 2.4)


def build(k):
    import _agent3
    rnd = random.Random(5)
    k.render_setup(samples=20, style="anime", exposure=0.3)
    k.world_sky(zenith=(0.45, 0.65, 0.6), horizon=(0.85, 0.92, 0.8), ground=(0.15, 0.25, 0.15), strength=1.2)
    k.sun(azimuth=-150, elevation=40, color=(1.0, 0.9, 0.6), strength=4.0, angle=3)
    moss = k.mat_noise("moss_stone", (0.1, 0.13, 0.09), (0.32, 0.36, 0.28), scale=1.5, rough=0.9, bump=0.7)
    M = []
    falls = k.emission("fall_water", (0.6, 0.95, 0.92), 1.3)
    F = []
    for i, (x, f) in enumerate(((-7.0, 10), (7.0, -10))):
        o, mouth = _agent3.naga_monolith(k, (x, 12, -1.0), h=17, m=moss, face=f, seed=i)
        o.scale = (1.12, 1.0, 1.0)   # after preview 3 (0.117 < 0.12): hood/base 12 % wider, not re-rendered
        M.append(o)
        F.append(k.ribbon(f"fall{i}", [mouth, (mouth[0], mouth[1] - 0.6, mouth[2] * 0.55), (mouth[0], mouth[1] - 0.8, -0.5)],
                          [0.35, 0.6, 0.9], falls, up=(0, -1, 0)))
    for o in M:
        k.tag(o, "monoliths")
    for o in F:
        k.tag(o, "falls")
    pool = k.mat_noise("pool", (0.15, 0.55, 0.55), (0.45, 0.8, 0.78), scale=0.6, rough=0.05, bump=0.05)
    k.tag(k.plane("pool", 80, 40, (0, 14, 0), pool), "pool")
    S = [k.motes((-6.8, 8.5, 1.0), (2.5, 1.5, 1.2), n=120, r=(0.08, 0.2), color=(0.85, 1.0, 1.0), strength=0.8, seed=1, name="sprayL"),
         k.motes((6.8, 8.5, 1.0), (2.5, 1.5, 1.2), n=120, r=(0.08, 0.2), color=(0.85, 1.0, 1.0), strength=0.8, seed=2, name="sprayR")]
    for o in S:
        k.tag(o, "pool")
    # distant sunlit forest
    bark = k.mat_noise("bark", (0.08, 0.1, 0.06), (0.2, 0.24, 0.12), scale=3, rough=0.9, bump=0.4)
    leaf = k.mat_noise("leaf", (0.15, 0.35, 0.1), (0.45, 0.62, 0.15), scale=2, rough=0.8, bump=0.3)
    T = []
    for i in range(9):
        x = -28 + i * 7 + rnd.uniform(-2, 2)
        T.extend(k.tree((x, 36 + rnd.uniform(-4, 6), 0), h=rnd.uniform(18, 26), trunk_r=1.0, canopy_r=7, bark=bark,
                        leaf=leaf, seed=i, name=f"tree{i}"))
    T.append(k.box("cliff_back", (90, 4, 14), (0, 46, 5), moss))
    for o in T:
        k.tag(o, "forest")
    # mid-ground rock with Krishna
    rock = _agent3.rocks(k, (0, 3, 0), (0.3, 0.3), 1, r=(1.6, 1.6), m=moss, seed=9, name="midrock")
    for o in rock:
        k.tag(o, "pool")
    k.hero("krishna", (0, 3, 0.9), face=10, pose_name="stand")
    _agent3.no_hero_subsurf()
    # dark foreground ledges, ferns, red toadstools
    dark = k.mat_noise("dark_moss", (0.01, 0.025, 0.015), (0.05, 0.08, 0.04), scale=2, rough=0.9, bump=0.6)
    L = _agent3.rocks(k, (-4.2, -10.5, 0.2), (1.6, 0.8), 5, r=(1.4, 2.6), m=dark, seed=3, name="ledgeL") + \
        _agent3.rocks(k, (4.4, -10.5, 0.2), (1.5, 0.8), 4, r=(1.4, 2.4), m=dark, seed=6, name="ledgeR")
    fern = k.mat("fern_dark", (0.02, 0.05, 0.02), 0.8)
    for i, (x, y, r) in enumerate(((-4.5, -11, 15), (-3, -11.5, -10), (4.6, -11, -15), (3.4, -11.6, 8))):
        L.append(k.fern_card((x, y, 0.4), size=3.0, m=fern, rot=(75, 0, r), seed=i, name=f"fern{i}"))
    red = k.mat("toadstool", (0.75, 0.05, 0.04), 0.5)
    cream = k.mat("stem", (0.85, 0.8, 0.65), 0.7)
    for i, (x, y, z, s) in enumerate(((-2.6, -10.8, 1.2, 1.4), (-3.1, -10.5, 1.3, 1.0), (-2.2, -10.3, 1.0, 0.8),
                                      (2.8, -10.7, 1.3, 1.3), (3.3, -10.4, 1.2, 0.9))):
        L.extend(_agent3.mushroom(k, (x, y, z), s=s, cap=red, stem=cream, name=f"shroom{i}"))
    for o in L:
        k.tag(o, "ledges")
    k.light("AREA", (-20, 0, 25), color=(1.0, 0.9, 0.55), energy=6000, size=8, target=(0, 12, 8))   # warm key from upper left
    k.motes((0, 6, 3), (12, 8, 4), n=60, r=(0.03, 0.06), color=(1.0, 0.95, 0.6), strength=3, seed=7, name="motes")
    k.camera(CAM, (0.0, 18.0, 5.5), lens=26)
    k.post(mist=(20, 45, (0.75, 0.9, 0.85), 0.3), bloom=0.6, bloom_threshold=0.85, posterize=10, kuwahara=5,
           vignette=0.25, saturation=1.1, contrast=6)
