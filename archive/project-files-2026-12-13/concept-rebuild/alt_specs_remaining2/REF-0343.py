"""REF-0343 Forest wrestling duel (Bhima vs Jarasandha): in a deep twilight forest under a colossal tree with
buttress roots, Bhima (Arjuna rig stand-in, saffron dhoti) lands a decisive palm thrust on the burnished-gold
armoured Jarasandha (primitive brute), launching him in a cyan radial shockwave with crackling sparks; cool teal
moon shafts cut the canopy, bronze rim on skin, ground dust kicks up. Realistic-stylised mythic action CGI."""
TITLE = "Bhima's palm strike blasts gold-armoured Jarasandha in a teal forest"
TARGET_CELL = (1, 3)
CHECKLIST = [
    dict(item="Bhima delivering the palm thrust", src="end_beats / mahabharata_application", tags=["bhima"], min=0.03),
    dict(item="Gold-armoured opponent launched backward", src="start_beats / end_beats", tags=["jarasandha"], min=0.04),
    dict(item="Cyan radial shockwave and armour sparks", src="vfx_elements", tags=["shockwave"], min=0.02),
    dict(item="Giant tree trunk and roots", src="middle_beats / camera_angle", tags=["tree"], min=0.08),
    dict(item="Teal moonlit shafts through the canopy", src="lighting", tags=["shafts"], min=0.03),
    dict(item="Ground impact dust", src="vfx_elements", tags=["dust"], min=0.01),
    dict(item="Cool teal twilight shafts vs warm bronze rim, electric cyan sparks", src="lighting", visual=True),
    dict(item="Charcoal forest greens, teal/slate, bronze skin, saffron dhoti, burnished gold, cyan energy", src="palette", visual=True),
]
VISUAL = {6: "pending", 7: "pending"}


def build(k):
    import sys, pathlib, random, math
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _s3 as S
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.02, 0.06, 0.08), horizon=(0.06, 0.16, 0.18), ground=(0.02, 0.03, 0.03), strength=1.0)
    k.ground(c1=(0.03, 0.04, 0.03), c2=(0.1, 0.12, 0.08), scale=1.0, bump=0.6)
    cam = (-1.5, -8.5, 1.3)
    rnd = random.Random(7)
    bark = k.mat_noise("bark", (0.03, 0.035, 0.03), (0.12, 0.13, 0.1), scale=3, rough=0.9, bump=0.9)
    leaf = k.mat_noise("leaf", (0.01, 0.04, 0.03), (0.04, 0.12, 0.08), scale=2, rough=0.9)
    tr, cn = k.tree((1.5, 8, 0), h=18, trunk_r=2.2, canopy_r=10, bark=bark, leaf=leaf, seed=3, roots=30, name="bigtree")
    T = [tr, cn]
    for i, (x, y) in enumerate(((-9, 10), (10, 14), (-5, 20), (6, 24), (-12, 22))):
        T += list(k.tree((x, y, 0), h=16, trunk_r=0.9, canopy_r=6, bark=bark, leaf=leaf, seed=10 + i, name=f"tree{i}"))
    S.tag_all(k, T, "tree")
    # Bhima palm thrust (braced pose, one arm forward)
    h = k.hero("arjuna", (-1.0, 0.2, 0), -60, "braced", scale=1.08)
    k.tag(h.rig, "bhima")
    hp = S.hand_pos(h, "R")
    # Jarasandha launched: tilted gold brute, off the ground
    gold = k.mat_noise("gold", (0.55, 0.35, 0.08), (1.0, 0.75, 0.3), scale=8, rough=0.3, metal=1.0, bump=0.3)
    skin = k.mat("jskin", (0.25, 0.12, 0.07), rough=0.5)
    j, _ = S.brute(k, (1.4, 1.2, 0.5), h=2.3, m=gold, dark=skin, face=100, horns=False, weapon="none", raise_arm=False)
    j.rotation_euler = (0, math.radians(-25), math.radians(100))
    k.tag(j, "jarasandha")
    # shockwave at the contact point
    c = Vector((0.55, 0.9, 1.5))
    cyan = (0.35, 0.95, 1.0)
    SW = [S.haze(k, "blast", c, 2.2, 2.2, cam, cyan, 4.0, 1.2)]
    for i, r in enumerate((0.5, 0.9, 1.4)):
        t = k.torus(f"ring{i}", r, 0.025, (0, 0, 0), k.emission(f"ring_m{i}", cyan, 10), seg=64, minor=5)
        t.location = c
        t.rotation_euler = (0, math.radians(90), math.radians(10))
        SW.append(t)
    SW.append(S.embers(k, tuple(c), (0.9, 0.4, 0.9), n=90, color=cyan, strength=40, seed=4, name="sparks", streak=0.25, dirn=(1, 0.2, 0.3)))
    SW.append(S.bolt(k, tuple(c), (2.4, 1.3, 2.6), 8, 0.2, k.emission("arc", cyan, 30), seed=2, w=0.04))
    S.tag_all(k, SW, "shockwave")
    k.light("POINT", tuple(c + Vector((0, -0.6, 0))), color=cyan, energy=400, size=0.3)
    # dust + shafts
    dm = k.mat_noise("dustm", (0.12, 0.14, 0.13), (0.3, 0.32, 0.3), scale=1, rough=1)
    S.tag_all(k, [k.sphere(f"dust{i}", rnd.uniform(0.3, 0.6), (rnd.uniform(-1.5, 2.5), rnd.uniform(0, 1.5), 0.15), dm, seg=10,
                           scale=(1.5, 1, 0.5)) for i in range(10)], "dust")
    R = k.light_rays((-4, 14, 22), (0, 1, 0), n=8, length=26, spread=10, width=(0.3, 1.0), color=(0.4, 0.8, 0.85), strength=0.7, seed=1)
    S.tag_all(k, R, "shafts")
    k.sun(150, 50, color=(0.5, 0.75, 0.8), strength=1.2)
    k.light("AREA", (3, 3, 3), color=(1.0, 0.6, 0.3), energy=500, size=2, target=(-1, 0.2, 1.3))
    k.light("AREA", (-4, -5, 3), color=(0.3, 0.55, 0.6), energy=250, size=4, target=(0, 0.5, 1.3))
    k.camera(cam, (0.2, 1, 1.9), lens=30)
    k.post(mist=(10, 40, (0.06, 0.18, 0.2), 0.5), bloom=0.8, contrast=12, saturation=1.05, vignette=0.4)
