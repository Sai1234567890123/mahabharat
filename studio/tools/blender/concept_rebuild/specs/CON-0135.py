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
    5: "partial: warm golden late sun in a haze over a teal pool, deep emerald grass and dark pine canopy, and a mossy fallen crowned stone head read; the sun haze is grainy and boxy between the trunks instead of clean diagonal shafts, and the banyan's branch reads as a grey pipe top right",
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

    k.render_setup(samples=20, style="3d", exposure=0.35)
    k.world_sky(zenith=(0.26, 0.42, 0.58), horizon=(0.86, 0.74, 0.50), ground=(0.10, 0.14, 0.06), strength=1.1)
    k.sun(azimuth=-150, elevation=36, color=(1.0, 0.76, 0.42), strength=4.5, angle=2.0)   # warm late sun, back-left

    k.ground(size=300, c1=(0.025, 0.07, 0.025), c2=(0.07, 0.14, 0.04), scale=0.45, rough=0.9, bump=0.5)

    # clear teal pool, right of centre
    pool_m = k.mat("glade_pool", (0.02, 0.17, 0.19), rough=0.05)
    pool = k.disc("glade_pool", 5.0, (3.6, 3.2, 0.04), pool_m, seg=64)
    k.tag(pool, "pool")

    # the fallen colossus: grey stone gone green with moss; crowned head on its cheek, an upturned hand, broken columns
    moss_st = k.mat_noise("ruin_moss", (0.10, 0.19, 0.06), (0.40, 0.38, 0.32), scale=1.3, rough=0.9, bump=0.9)
    head = colossal_head(k, (-4.0, 4.6, 2.3), 2.9, moss_st, moss_st)
    k.displace(head, 0.05, 0.6, seed=135)
    ruin = [head]
    # a giant stone shoulder-and-arm fragment half sunk behind the pool (a free-standing hand read as a pipe)
    arm = k.sphere("colossus_shoulder", 2.2, (6.5, 9.5, 0.4), moss_st, seg=32, scale=(1.4, 1.0, 0.8))
    k.displace(arm, 0.25, 0.8, seed=7)
    ruin.append(arm)
    ruin.append(k.pillar((-9.0, 11.0, 0.0), h=5.5, r=0.6, m=moss_st, bands=4, name="ruin_col1"))
    p2 = k.pillar((-7.5, -3.0, 0.6), h=5.0, r=0.6, m=moss_st, bands=3, name="ruin_col2")   # toppled column in the grass
    p2.rotation_euler = (0, math.radians(86), math.radians(12))
    ruin.append(p2)
    ruin.append(k.box("ruin_plinth", (3.0, 2.2, 0.9), (-8.0, 1.5, 0.3), moss_st, rot=(0, 6, 20)))
    for o in ruin:
        k.tag(o, "ruin")

    # deep emerald glade: dark pines ringing the BACK of the clearing (none between camera and ruin), banyan, rocks, ferns
    bark = k.mat_noise("bark_dark", (0.07, 0.05, 0.035), (0.17, 0.12, 0.08), scale=1.2, rough=0.9, bump=0.6)
    pine_m = k.mat_noise("pine_needles", (0.01, 0.05, 0.025), (0.035, 0.12, 0.05), scale=2.0, rough=0.8, bump=0.5)
    leaf = k.mat_noise("emerald_canopy", (0.02, 0.10, 0.03), (0.07, 0.22, 0.06), scale=0.8, rough=0.75, bump=0.3)
    grass_m = k.mat_noise("glade_grass_m", (0.03, 0.10, 0.025), (0.10, 0.22, 0.04), scale=0.6, rough=0.8)
    FR = [k.grass((0, 3), (16, 12), n=7000, h=(0.25, 0.6), m=grass_m, seed=135, name="glade_grass", lean=0.25)]
    rnd = random.Random(135)
    for j, (x, y, h) in enumerate(((-15.0, 6.0, 16), (-13.0, 14.0, 18), (-6.0, 19.0, 19), (1.0, 21.0, 18), (8.0, 19.0, 19),
                                   (14.0, 14.0, 17), (17.0, 6.0, 15), (-17.0, -2.0, 15), (19.0, -3.0, 14), (-3.0, 27.0, 20),
                                   (12.0, 26.0, 20), (-11.0, 23.0, 18))):
        FR += pine(k, (x, y, 0.0), h, pine_m, bark, name=f"pine{j}")
    t, c = k.tree((12.5, 7.0, 0.0), h=9.0, trunk_r=0.8, canopy_r=4.5, bark=bark, leaf=leaf, seed=5, roots=14, name="banyan")
    FR += [t, c]
    for i in range(8):
        ang = rnd.uniform(0, 2 * math.pi)
        FR.append(a1.boulder(k, (3.6 + math.cos(ang) * 5.3, 3.2 + math.sin(ang) * 5.3, 0.0),
                             (rnd.uniform(0.5, 0.9), rnd.uniform(0.5, 0.8), rnd.uniform(0.35, 0.6)), moss_st, seed=i,
                             name=f"moss_rock{i}"))
    fern_m = k.mat("fern_m", (0.04, 0.16, 0.03), rough=0.6)
    for j in range(16):
        FR.append(k.fern_card((rnd.uniform(-10, 10), rnd.uniform(-3, 10), 0.0), size=rnd.uniform(0.8, 1.4), m=fern_m,
                              rot=(0, 0, rnd.uniform(0, 360)), seed=j, name=f"fern{j}"))
    fl_m = k.mat("wildflower_red", (0.75, 0.04, 0.05), rough=0.5, emit=(0.8, 0.05, 0.05), emit_strength=0.3)
    for i in range(40):
        FR.append(k.sphere(f"flower{i}", 0.09, (rnd.uniform(-9, 9), rnd.uniform(-3.5, 9.0), 0.42), fl_m, seg=6))
    for o in FR:
        k.tag(o, "forest")

    # real diagonal golden god-rays: sun scattering in a thin haze volume, striped by the pine trunks and crowns,
    # plus a low mist sheet over the pool
    fog = k.volume_box((36.0, 24.0, 14.0), (0.0, 6.0, 7.0), density=0.006, color=(1.0, 0.85, 0.6), anisotropy=0.55,
                       name="sun_haze")
    hz = A.haze_card("pool_mist", (3.6, 3.2, 0.35), (9.0, 8.0), color=(0.85, 0.9, 0.8), alpha=0.10, rot=(0, 0, 0), strength=0.5)
    for o in (fog, hz):
        k.tag(o, "sunbeams")

    k.camera((-5.0, -17.0, 9.5), (0.5, 4.0, 1.2), lens=30)
    k.post(mist=(20, 90, (0.62, 0.56, 0.36), 0.25), bloom=0.3, bloom_threshold=0.9, contrast=8, saturation=1.05,
           vignette=0.3)
