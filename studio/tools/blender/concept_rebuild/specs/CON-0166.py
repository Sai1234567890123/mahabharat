"""CON-0166 Dwaraka lantern ghat at night: two tiny figures (Krishna, Arjuna) on the lower-right steps, dwarfed by a vast
tapestry wall of glowing jewel-toned paper parasols, floating lotus lanterns on the dark teal water (2D storybook /
cel look, high three-quarter look-down)."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Dwaraka Lantern Ghat: Two Small Figures Beneath the Parasol Tapestry"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Two tiny figures in the lower-right foreground", src="description", tags=["krishna", "arjuna"], min=0.0015,
         where="right"),
    dict(item="Vast tapestry wall of glowing painted paper parasols", src="description / lighting", tags=["parasols"], min=0.2),
    dict(item="Floating lotus lanterns on the water", src="style lighting / camera_angle", tags=["lanterns"], min=0.004),
    dict(item="Dark teal river water with light ripples", src="atmosphere / vfx", tags=["water"], min=0.12),
    dict(item="Drifting golden motes", src="vfx", tags=["motes"], min=0.0005),
    dict(item="High three-quarter look-down framing", src="camera_angle", cam=dict(pitch_max=-12, z_min=5)),
    dict(item="Warm golden backlight through translucent jewel-toned parasols over umber timber", src="lighting / palette", visual=True),
    dict(item="Soft storybook 2D painting with lantern bloom", src="art_style", visual=True),
]
VISUAL = {6: "partial: jewel indigo/violet/crimson/saffron/teal glowing canopies over umber ghat and teal night water; canopies read as round lantern discs more than ribbed parasols, little visible backlight translucency",
          7: "partial: posterize+kuwahara gives a soft storybook paint look and lotus-lantern bloom; the two figures are tiny and under-lit on the right-hand jetty (as the text asks) but hard to read at thumbnail size"}
CAM = (-3.5, -14.0, 8.5)


def build(k):
    import bpy
    import _agent3
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.025, 0.035), horizon=(0.04, 0.07, 0.07), ground=(0.02, 0.04, 0.04), strength=0.6)
    k.sun(azimuth=160, elevation=40, color=(0.4, 0.6, 0.65), strength=0.25)
    water = k.plane("water", 300, 300, (0, 0, 0), k.mat_noise("water_m", (0.01, 0.05, 0.055), (0.03, 0.1, 0.1), scale=2.5,
                                                             rough=0.05, bump=0.2, detail=3))
    k.tag(water, "water")
    timber = k.mat_noise("umber_timber", (0.07, 0.035, 0.02), (0.15, 0.08, 0.04), scale=4, rough=0.7, bump=0.2)
    stone = k.mat_noise("ghat_stone", (0.12, 0.08, 0.06), (0.22, 0.15, 0.1), scale=3, rough=0.85, bump=0.3)
    S = []
    for i in range(4):     # ghat steps rising from the water to the parasol wall
        S.append(k.box(f"step{i}", (30, 6.5 - i * 1.6, 0.4 * (i + 1)), (0, 3.25 + i * 0.8, 0.2 * (i + 1)), stone))
    S.append(k.box("jetty", (3.2, 3.0, 0.3), (5.0, -1.2, 0.15), timber))
    back = k.box("backdrop_frame", (30, 0.4, 12), (0, 7.2, 6), timber)
    for i, x in enumerate(range(-14, 15, 4)):
        S.append(k.box(f"beam{i}", (0.35, 0.35, 12), (x, 6.6, 6), timber))
    for o in S + [back]:
        k.tag(o, "ghat")
    # parasol tapestry: tiers of translucent glowing cones turned to the camera
    rnd = random.Random(4)
    pal = [(0.06, 0.05, 0.5), (0.3, 0.04, 0.45), (0.8, 0.07, 0.03), (1.0, 0.42, 0.04), (0.02, 0.4, 0.38), (1.0, 0.7, 0.35)]
    P = []
    from mathutils import Vector
    mats = [k.emission(f"paper{i}", c, 0.9) for i, c in enumerate(pal)]
    stick = k.mat("stick", (0.1, 0.05, 0.02), 0.6)
    for row in range(8):
        for col in range(19):
            x = -13 + col * 1.45 + (0.9 if row % 2 else 0) + rnd.uniform(-0.3, 0.3)
            z = 2.4 + row * 1.25 + rnd.uniform(-0.25, 0.25)
            y = 6.2 - rnd.uniform(0, 0.6)
            r = rnd.uniform(0.62, 0.9)
            nm = f"parasol{row}_{col}"
            c = k.join([k.cyl(nm + "_canopy", r, 0.42, (0, 0, 0), mats[rnd.randrange(len(pal))], seg=10, r2=0.03),
                        k.torus(nm + "_rim", r, 0.025, (0, 0, 0.01), stick, seg=10, minor=4),
                        k.cyl(nm + "_handle", 0.02, 1.1, (0, 0, -1.0), stick, seg=6)], nm)
            c.location = (x, y, z)
            d = (Vector(CAM) - Vector((x, y, z))).normalized()
            d = (d + Vector((rnd.uniform(-0.45, 0.45), 0, rnd.uniform(0.35, 0.8)))).normalized()
            c.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
            P.append(c)
    for o in P:
        k.tag(o, "parasols")
    k.light("AREA", (0, 5.5, 6), color=(1.0, 0.7, 0.35), energy=3000, size=20, target=(2, -3, 1))    # festival backglow
    # floating lotus lanterns: pink-cream petal cups with a gold flame
    petal = k.emission("lotus_petal", (1.0, 0.5, 0.42), 1.4)
    flame = k.emission("lotus_flame", (1.0, 0.62, 0.2), 40)
    L = []
    for i in range(34):
        x, y = rnd.uniform(-10, 12), rnd.uniform(-13, -2.9)
        L.append(k.cyl(f"lotus{i}", 0.2, 0.12, (x, y, 0.06), petal, seg=8, r2=0.42))
        L.append(k.sphere(f"flame{i}", 0.11, (x, y, 0.22), flame, seg=8))
    for o in L:
        k.tag(o, "lanterns")
    for i in range(5):
        k.light("POINT", (rnd.uniform(-8, 10), rnd.uniform(-10, -2), 0.6), color=(1.0, 0.7, 0.35), energy=80, size=0.3)
    # two tiny figures on the low step, lower right, looking at the lanterns
    kr = k.hero("krishna", (4.5, -1.6, 0.3), face=200, pose_name="stand")
    ar = k.hero("arjuna", (5.5, -1.3, 0.3), face=185, pose_name="stand")
    _agent3.no_hero_subsurf()
    k.light("SPOT", (3.0, -6, 5), color=(1.0, 0.8, 0.5), energy=1800, size=0.5, target=(5.0, -1.4, 1.2), spot=20)
    k.tag(k.motes((0, 0, 3), (13, 8, 3), n=320, r=(0.02, 0.05), color=(1.0, 0.8, 0.4), strength=12, seed=8), "motes")
    k.camera(CAM, (1.8, 0.5, 2.6), lens=30)
    k.post(mist=(25, 80, (0.03, 0.07, 0.07), 0.3), bloom=0.8, bloom_threshold=0.8, posterize=14, kuwahara=4, ink=0.5,
           vignette=0.35, saturation=1.15, contrast=5)
