"""CON-0322 Effortless-mastery comic beat: Krishna calm at a rustic wooden hut table in a sunlit bamboo clearing,
one hand raised, while ambushing soldiers tumble away from crimson/violet crescent slash smears and a violet shockwave
ring; bright sage-green daylight (2D anime cel look)."""
import math
TITLE = "Krishna's effortless parry at the bamboo-grove hut table"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Krishna calm and centred at the hut table, effortless", src="story / description", tags=["krishna"], min=0.03, where="center"),
    dict(item="Rustic wooden hut and dining table staging", src="description / art style", tags=["hut"], min=0.04),
    dict(item="Instanced bamboo grove all around the clearing", src="required_assets / lighting", tags=["bamboo"], min=0.15),
    dict(item="Ambushers knocked into comedic tumbles", src="description", tags=["ambushers"], min=0.008),
    dict(item="Crescent blade smears in crimson and violet, violet shockwave ring", src="vfx", tags=["slash"], min=0.01),
    dict(item="Eye-level medium table staging", src="camera", cam=dict(z_min=0.8, z_max=2.0, pitch_min=-12, pitch_max=8)),
    dict(item="Bright airy daylight filtered through green bamboo leaves", src="lighting", visual=True),
    dict(item="Palette: sage bamboo green, straw/wood ochre, neon crimson and violet slash accents", src="palette", visual=True),
]
VISUAL = {6: "partial: bright airy daylight, sunlit bamboo culms and pale haze; the leaf canopy reads as dark tufts rather than glowing backlit leaves",
          7: "partial: sage bamboo green, straw/wood ochre hut and table, crimson + violet crescent smears and violet ring; posterize gives the hut wall a mottled pink-ochre"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    A.register_poses(k); A.register_poses2(k)
    k.render_setup(samples=20, style="anime", exposure=-0.4)
    k.world_sky(zenith=(0.45, 0.65, 0.55), horizon=(0.85, 0.92, 0.75), ground=(0.4, 0.45, 0.3), strength=1.0)
    k.sun(azimuth=-150, elevation=55, color=(1.0, 0.95, 0.8), strength=3.0, angle=1.0)
    k.ground(120, c1=(0.36, 0.38, 0.2), c2=(0.5, 0.48, 0.28), scale=0.8)
    bam = k.mat("bamboo_m", (0.42, 0.55, 0.25), 0.5, spec=0.4)
    node = k.mat("bamboo_node", (0.55, 0.6, 0.3), 0.5)
    leaf = k.mat("bamboo_leaf", (0.28, 0.48, 0.18), 0.7)
    gr = A.bamboo_grove(k, (0, 9), (16, 8), n=110, h=(8, 13), m=bam, node_m=node, leaves=leaf, seed=2,
                        avoid=[(0, 1.5, 5.5)], leaf_scale=(0.7, 0.6, 1.3))
    k.tag(gr, "bamboo")
    side = A.bamboo_grove(k, (-6.5, 1.5), (2, 3), n=30, h=(8, 12), m=bam, node_m=node, leaves=leaf, seed=5, name="bamboo_l")
    k.tag(side, "bamboo")
    side2 = A.bamboo_grove(k, (6.5, 2.5), (2, 3), n=30, h=(8, 12), m=bam, node_m=node, leaves=leaf, seed=7, name="bamboo_r")
    k.tag(side2, "bamboo")
    near = A.bamboo_grove(k, (-3.4, 0.8), (0.9, 1.2), n=7, h=(9, 12), r=(0.07, 0.1), m=bam, node_m=node, seed=9, name="bamboo_n")
    k.tag(near, "bamboo")
    # rustic hut behind him: plank walls, thatched roof, posts; the table in front
    wood = k.mat_noise("wood", (0.42, 0.26, 0.12), (0.6, 0.42, 0.22), scale=8, rough=0.8)
    straw = k.mat_noise("straw", (0.66, 0.52, 0.26), (0.85, 0.72, 0.4), scale=12, rough=0.9, bump=0.5)
    hut = [k.box("hut_wall", (3.0, 0.2, 2.4), (2.2, 3.4, 1.2), wood),
           k.box("hut_roof", (3.6, 1.8, 0.25), (2.2, 3.0, 2.6), straw, rot=(-18, 0, 0))]
    for x in (0.8, 3.6):
        hut.append(k.cyl(f"hut_post{x}", 0.1, 2.5, (x, 2.3, 0), wood))
    hut.append(k.box("table", (1.6, 0.9, 0.08), (0.0, 0.2, 0.78), wood))
    for x in (-0.7, 0.7):
        for y in (-0.15, 0.55):
            hut.append(k.box(f"tleg{x}{y}", (0.08, 0.08, 0.78), (x, y, 0.39), wood))
    hut.append(k.box("bench", (1.6, 0.4, 0.06), (0.0, 0.95, 0.45), wood))
    for o in hut:
        k.tag(o, "hut")
    clay = k.mat("clay", (0.55, 0.28, 0.14), 0.7)
    k.tag(k.cyl("soup_bowl", 0.14, 0.09, (0.35, 0.1, 0.82), clay, r2=0.09), "hut")
    # Krishna standing at the table, calm, right hand raised in a parry
    kr = k.hero("krishna", (0.0, 0.85, 0), 0, "counsel")
    A.slim(kr, 1)
    # ambushers tumbling away: kit soldiers tilted, one in mid-air
    tumb = [k.kit("krk_kaurava_soldier", (-2.6, -0.4, 0.4), 120), k.kit("krk_kaurava_soldier_b", (2.4, -0.2, 1.4), -110),
            k.kit("krk_kaurava_soldier", (3.4, 1.8, 0.0), -70)]
    tumb[0].rotation_euler = (math.radians(-35), math.radians(50), math.radians(120))
    tumb[1].rotation_euler = (math.radians(30), math.radians(-120), math.radians(-110))
    tumb[2].rotation_euler = (math.radians(15), math.radians(-25), math.radians(-70))
    for r in tumb:
        k.tag(r, "ambushers")
    # crimson + violet crescent smears around him, violet shockwave ring on the ground
    cam = (0.2, -3.4, 1.35)
    s1 = k.smear((0.0, 0.6, 1.4), 1.1, 200, 330, width=0.12, color=(1.0, 0.1, 0.2), strength=3, plane_rot=(80, 0, 10))
    s2 = k.smear((0.0, 0.5, 1.2), 1.3, 20, 150, width=0.1, color=(0.6, 0.2, 1.0), strength=3, plane_rot=(75, 0, -15))
    for s in (s1, s2):
        k.tag(s, "slash")
    for o in k.shock_rings((0, 0.6, 0.05), [1.5, 2.0], color=(0.65, 0.3, 1.0), strength=4, thick=0.03):
        k.tag(o, "slash")
    k.motes((0, 3, 4), (8, 5, 3), 80, (0.01, 0.025), (1.0, 0.98, 0.8), 5.0, seed=3)
    k.light("AREA", (-2.5, -3.5, 3.0), (1.0, 0.97, 0.88), 300, 3.0, target=(0, 0.8, 1.3))
    k.camera(cam, (0.1, 1.0, 1.25), lens=32)
    k.post(mist=(12, 30, (0.75, 0.85, 0.65), 0.2), bloom=0.5, bloom_threshold=0.9, posterize=10, ink=0.85, contrast=8,
           saturation=1.1, vignette=0.15)
