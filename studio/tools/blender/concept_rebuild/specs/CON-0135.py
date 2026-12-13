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


def build(k):
    import random
    import _agent2 as A

    k.render_setup(samples=20, style="3d", exposure=0.05)
    k.world_sky(zenith=(0.24, 0.48, 0.62), horizon=(0.82, 0.86, 0.72), ground=(0.1, 0.16, 0.08), strength=1.1,
                sun_dir=(-0.35, 0.85, 0.42), sun_color=(1.0, 0.88, 0.56), sun_glow=2.2, glow_size=0.18)
    k.sun(azimuth=-135, elevation=34, color=(1.0, 0.86, 0.52), strength=4.8, angle=3.0)

    k.ground(size=300, c1=(0.08, 0.18, 0.07), c2=(0.2, 0.34, 0.12), scale=0.45, rough=0.9, bump=0.5)

    # Clear teal-blue glade pool
    pool_m = k.mat_noise("glade_pool", (0.04, 0.34, 0.38), (0.12, 0.52, 0.52), scale=0.9, rough=0.06, bump=0.08)
    pool = k.disc("glade_pool", 5.8, (1.2, 2.5, 0.06), pool_m, seg=48)
    k.tag(pool, "pool")

    # Fallen overgrown colossal Yaksha/Asura guardian statue resting amidst moss
    moss_st = k.mat_noise("ruin_moss", (0.2, 0.28, 0.16), (0.36, 0.42, 0.24), scale=0.7, rough=0.88, bump=0.65)
    statue = k.guardian_statue((-1.8, 3.8, 1.4), h=11.0, m=moss_st, face=-30, weapon="gada", name="fallen_colossus")
    statue.rotation_euler = (math.radians(52), math.radians(-24), math.radians(-30))
    ruin_p1 = k.pillar((-4.8, 5.5, 0.0), h=4.5, r=0.55, m=moss_st, bands=4, name="ruin_col1")
    ruin_p2 = k.pillar((4.8, 6.2, 0.0), h=3.8, r=0.55, m=moss_st, bands=3, name="ruin_col2")
    ruin_p2.rotation_euler = (math.radians(22), math.radians(15), 0)
    for o in (statue, ruin_p1, ruin_p2):
        k.tag(o, "ruin")

    # Lush emerald trees, mossy rocks, ferns, grass, and tiny crimson wildflowers
    bark = k.mat_noise("bark_dark", (0.16, 0.12, 0.08), (0.28, 0.2, 0.13), scale=1.2, rough=0.9, bump=0.6)
    leaf = k.mat_noise("emerald_canopy", (0.08, 0.28, 0.1), (0.2, 0.48, 0.15), scale=0.8, rough=0.75, bump=0.3)
    FR = [
        k.grass((0, 2), (14, 10), n=5000, h=(0.35, 0.85), m=leaf, seed=135, name="glade_grass", lean=0.25),
    ]
    for loc, h, cr, sd in [
        ((-8.5, 4.5, 0), 14.0, 6.8, 1), ((8.5, 5.5, 0), 15.0, 7.2, 2),
        ((-6.5, 13.5, 0), 16.0, 7.8, 3), ((6.5, 14.0, 0), 15.5, 7.5, 4),
        ((0.0, 17.5, 0), 17.0, 8.5, 5),
    ]:
        t, c = k.tree(loc, h=h, trunk_r=0.85, canopy_r=cr, bark=bark, leaf=leaf, seed=sd, roots=12, name=f"tr_{sd}")
        FR += [t, c]
    rnd = random.Random(135)
    for i in range(6):
        ang = rnd.uniform(0, 2 * math.pi)
        rr = rnd.uniform(4.8, 7.5)
        b = k.sphere(f"moss_rock{i}", rnd.uniform(0.9, 1.8), (math.cos(ang) * rr, 2.5 + math.sin(ang) * rr, 0.5),
                     moss_st, seg=10, scale=(1.3, 1.0, 0.7))
        k.displace(b, 0.25, 1.4, i + 1)
        FR.append(b)
    fl_m = k.emission("wildflower_red", (0.95, 0.15, 0.18), 1.8)
    for i in range(28):
        FR.append(k.sphere(f"flower{i}", 0.08, (rnd.uniform(-6.5, 6.5), rnd.uniform(-2.5, 6.0), 0.35), fl_m, seg=6))
    for o in FR:
        k.tag(o, "forest")

    # Diagonal golden-hour sunbeams & light water mist
    rays = k.light_rays((-9.0, 11.0, 14.0), (1.5, 1.5, 0.2), n=10, length=24, spread=7.0, width=(0.7, 2.0),
                        color=(1.0, 0.88, 0.52), strength=3.4, seed=135)
    hz = A.haze_card("pool_mist", (1.2, 2.5, 0.75), (9.0, 3.0), color=(0.88, 0.94, 0.88), alpha=0.18, rot=(78, 0, 0), strength=0.8)
    for o in rays + [hz]:
        k.tag(o, "sunbeams")

    k.camera((-7.2, -12.5, 6.4), (0.4, 3.5, 1.4), lens=28)
    k.post(mist=(16, 100, (0.68, 0.76, 0.65), 0.32), bloom=0.45, contrast=9, saturation=1.12, vignette=0.2)
