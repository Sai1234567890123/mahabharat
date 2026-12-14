"""CON-0135 Overgrown ancient ruin / fallen colossal Asura or Yaksha statue discovery in Vanaparva. Stylized-painterly
3D environment diorama: tilted overgrown stone colossus resting in a sunlit forest glade clearing pool with lush
mossy rocks, ancient banyan/pine trees, tiny crimson wildflowers, and diagonal golden-hour god-rays."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Overgrown Colossal Ruin in Sunlit Forest Glade"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Fallen overgrown colossal stone statue ruin in the glade", src="original_shot_description / story_purpose", tags=["ruin"], min=0.06),
    dict(item="Clear teal-blue forest clearing pool reflecting sunlight", src="style palette / lighting", tags=["pool"], min=0.04),
    dict(item="Lush emerald trees, mossy rocks, ferns, and crimson wildflower pops", src="style / palette", tags=["forest"], min=0.18),
    dict(item="Diagonal golden-hour sunbeams cutting through the canopy", src="style lighting / vfx_elements", tags=["sunbeams"], min=0.02),
    dict(item="Elevated three-quarter diorama angle looking into the clearing", src="camera_plan / style", cam=dict(lens_max=36, z_min=4.0, pitch_max=-8.0)),
    dict(item="Warm golden-hour sunbeams vs deep forest emerald, mossy olive, and teal water", src="lighting / palette", visual=True),
]
VISUAL = {
    5: 'partial: teal pool and green glade read, but the sunbeam renders white not golden and the foliage is bright lime, not deep emerald',
}


def pine(k, loc, h, m_leaf, m_bark, name="pine", tiers=5):
    """dark conifer: trunk + stacked drooping cones"""
    x, y, z = loc
    P = [k.cyl(name + "_trunk", h * 0.025, h * 0.5, (x, y, z), m_bark, seg=8)]
    for t in range(tiers):
        f = t / max(1, tiers - 1)
        r = h * (0.26 - 0.18 * f)
        P.append(k.cyl(f"{name}_tier{t}", r, h * 0.3, (x, y, z + h * (0.22 + 0.55 * f)), m_leaf, seg=12, r2=r * 0.08))
    return P


def colossal_head(k, loc, s, m, crown_m, name="colossus_head"):
    """giant crowned yaksha head lying on its right cheek (face toward -Y, crown toward +X)"""
    import bpy
    P = [k.sphere(name + "_skull", 1.0 * s, (0, 0, 0), m, seg=32, scale=(0.82, 0.9, 1.05)),
         k.box(name + "_nose", (0.28 * s, 0.4 * s, 0.5 * s), (0, -0.86 * s, -0.05 * s), m, rot=(-8, 0, 0)),
         k.box(name + "_brow", (1.2 * s, 0.25 * s, 0.16 * s), (0, -0.78 * s, 0.32 * s), m),
         k.box(name + "_lips", (0.55 * s, 0.2 * s, 0.14 * s), (0, -0.8 * s, -0.48 * s), m),
         k.sphere(name + "_chin", 0.38 * s, (0, -0.55 * s, -0.78 * s), m, seg=16, scale=(1.2, 0.9, 0.8))]
    for sx in (-1, 1):
        P.append(k.box(f"{name}_eyelid{sx}", (0.36 * s, 0.1 * s, 0.07 * s), (sx * 0.34 * s, -0.86 * s, 0.16 * s), m))
        P.append(k.sphere(f"{name}_ear{sx}", 0.25 * s, (sx * 0.85 * s, -0.05 * s, -0.2 * s), m, seg=12, scale=(0.4, 0.8, 1.9)))
    for t in range(4):   # tall tiered crown (karanda mukuta)
        r = s * (0.78 - 0.15 * t)
        P.append(k.cyl(f"{name}_crown{t}", r, 0.42 * s, (0, 0.05 * s, (0.75 + 0.42 * t) * s), crown_m, seg=20, r2=r * 0.85))
    o = k.join(P, name)
    o.rotation_euler = (math.radians(-12), math.radians(-84), math.radians(-25))   # fallen onto its cheek
    o.location = loc
    return o


def build(k):
    import random
    import _agent1 as a1
    import _agent2 as A

    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.20, 0.36, 0.52), horizon=(0.75, 0.68, 0.48), ground=(0.08, 0.12, 0.05), strength=0.8)
    k.sun(azimuth=-140, elevation=24, color=(1.0, 0.74, 0.38), strength=4.0, angle=2.0)   # low golden-hour sun

    k.ground(size=300, c1=(0.03, 0.09, 0.03), c2=(0.09, 0.18, 0.05), scale=0.45, rough=0.9, bump=0.5)

    # clear teal pool: dark glossy water reflecting sky, mossy stones on its rim
    pool_m = k.mat("glade_pool", (0.02, 0.16, 0.17), rough=0.04)
    pool = k.disc("glade_pool", 4.6, (2.2, 2.0, 0.04), pool_m, seg=64)
    k.tag(pool, "pool")

    # the fallen colossus: a giant crowned head on its cheek, an upturned stone hand, broken columns
    moss_st = k.mat_noise("ruin_moss", (0.13, 0.16, 0.11), (0.30, 0.36, 0.22), scale=1.6, rough=0.9, bump=0.9)
    head = colossal_head(k, (-2.6, 4.0, 2.0), 2.6, moss_st, moss_st)
    k.displace(head, 0.05, 0.6, seed=135)
    ruin = [head]
    ruin.append(a1.colossal_hand(k, (-6.0, -0.5, 0.6), 2.6, moss_st, name="colossus_hand", curl=0.35, face=40, tilt=-5))
    ruin.append(k.pillar((-5.5, 8.5, 0.0), h=5.0, r=0.55, m=moss_st, bands=4, name="ruin_col1"))
    p2 = k.pillar((5.8, 7.2, 0.0), h=4.0, r=0.55, m=moss_st, bands=3, name="ruin_col2")
    p2.rotation_euler = (math.radians(24), math.radians(12), 0)
    ruin.append(p2)
    for o in ruin:
        k.tag(o, "ruin")

    # deep emerald glade: dark pines ringing the clearing, a banyan, grass, mossy rocks, ferns, crimson wildflowers
    bark = k.mat_noise("bark_dark", (0.08, 0.06, 0.04), (0.18, 0.13, 0.09), scale=1.2, rough=0.9, bump=0.6)
    pine_m = k.mat_noise("pine_needles", (0.01, 0.06, 0.03), (0.04, 0.15, 0.06), scale=2.0, rough=0.8, bump=0.5)
    leaf = k.mat_noise("emerald_canopy", (0.03, 0.14, 0.04), (0.10, 0.30, 0.08), scale=0.8, rough=0.75, bump=0.3)
    grass_m = k.mat_noise("glade_grass_m", (0.06, 0.18, 0.04), (0.18, 0.34, 0.07), scale=0.6, rough=0.8)
    FR = [k.grass((0, 2), (14, 10), n=5000, h=(0.3, 0.7), m=grass_m, seed=135, name="glade_grass", lean=0.25)]
    rnd = random.Random(135)
    for j, (x, y, h) in enumerate(((-10.0, 6.0, 15), (-8.5, 12.0, 17), (-3.0, 15.0, 18), (3.0, 16.0, 17), (8.5, 12.5, 16),
                                   (10.5, 5.5, 14), (-12.0, 0.0, 14), (12.0, -1.0, 13), (6.0, 20.0, 18), (-7.0, 19.0, 18))):
        FR += pine(k, (x, y, 0.0), h, pine_m, bark, name=f"pine{j}")
    t, c = k.tree((9.0, 1.0, 0.0), h=10.0, trunk_r=0.8, canopy_r=5.0, bark=bark, leaf=leaf, seed=5, roots=14, name="banyan")
    FR += [t, c]
    for i in range(7):
        ang = rnd.uniform(0, 2 * math.pi)
        FR.append(a1.boulder(k, (2.2 + math.cos(ang) * 4.9, 2.0 + math.sin(ang) * 4.9, 0.0),
                             (rnd.uniform(0.5, 0.9), rnd.uniform(0.5, 0.8), rnd.uniform(0.35, 0.6)), moss_st, seed=i,
                             name=f"moss_rock{i}"))
    fern_m = k.mat("fern_m", (0.05, 0.22, 0.04), rough=0.6)
    for j in range(12):
        FR.append(k.fern_card((rnd.uniform(-8, 8), rnd.uniform(-4, 9), 0.0), size=rnd.uniform(0.8, 1.4), m=fern_m,
                              rot=(0, 0, rnd.uniform(0, 360)), seed=j, name=f"fern{j}"))
    fl_m = k.emission("wildflower_red", (0.9, 0.08, 0.1), 1.2)
    for i in range(45):
        FR.append(k.sphere(f"flower{i}", 0.1, (rnd.uniform(-7, 7), rnd.uniform(-3.5, 7.0), 0.45), fl_m, seg=6))
    for o in FR:
        k.tag(o, "forest")

    # diagonal golden god-rays through the pines + a thin mist sheet over the pool
    import _agent1 as _a1
    rays = _a1.open_rays(k, (-14.0, 14.0, 16.0), (2.0, 2.0, 0.0), n=7, length=26, spread=6.0, width=(0.4, 1.1),
                         color=(1.0, 0.72, 0.32), strength=0.45, seed=135, name="sunbeams")
    hz = A.haze_card("pool_mist", (2.2, 2.0, 0.5), (8.0, 6.0), color=(0.85, 0.9, 0.8), alpha=0.12, rot=(0, 0, 0), strength=0.6)
    for o in rays + [hz]:
        k.tag(o, "sunbeams")

    k.camera((-7.2, -12.5, 6.4), (0.4, 3.5, 1.4), lens=28)
    k.post(mist=(18, 90, (0.55, 0.52, 0.38), 0.3), bloom=0.35, bloom_threshold=0.9, contrast=10, saturation=1.05,
           vignette=0.3)
