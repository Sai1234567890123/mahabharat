"""CON-0014 Burning Varanavata Parapet Rescue: Bhima braces on a smoky high terrace of the burning lac palace,
the camera sweeping past him and down to soldiers circling with firebrands in the courtyard below; fiery orange
bounce light from the ground flames. 2D anime / cel look (one frame of the orbit)."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Burning Varanavata Parapet Rescue"
CHECKLIST = [
    dict(item="Bhima braced on the high terrace", src="description / animation", tags=["bhima"], min=0.02),
    dict(item="Burning palace terrace and parapet", src="description / assets", tags=["terrace"], min=0.1),
    dict(item="Flames on the palace", src="assets / lighting", tags=["flames"], min=0.01),
    dict(item="Soldiers circling with firebrands in the courtyard below", src="description / assets", tags=["army"], min=0.01),
    dict(item="Smoke rising from the terrace", src="description", tags=["smoke"], min=0.05),
    dict(item="High orbit view past the hero, looking down into the courtyard", src="camera", cam=dict(pitch_max=-5, lens_max=30)),
    dict(item="Fiery orange bounce light from ground flames", src="lighting", visual=True),
    dict(item="Vertiginous, defiant mood; cel-shaded anime look", src="vfx / style", visual=True),
]
TARGET_CELL = None
VISUAL = {6: "partial: fiery orange bounce does light the courtyard and terrace underside, but the courtyard point lights are far too hot: the ground reads blown cream and the flame cones read white, not orange", 7: "partial: gate pass (preview 4); vertiginous look down past braced Bhima (arjuna rig stand-in, dark back-silhouette at the rail) onto a ring of firebrand soldiers reads; overexposed courtyard and cone flames weaken the cel mood (drop the courtyard lights ~4x in the final)"}


def build(k):
    import _agent1 as a1
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.02, 0.015, 0.03), horizon=(0.25, 0.08, 0.04), ground=(0.03, 0.02, 0.02), strength=0.8, stars=0.2)
    k.sun(azimuth=30, elevation=30, color=(0.4, 0.45, 0.9), strength=0.4)
    k.ground(c1=(0.08, 0.05, 0.03), c2=(0.14, 0.09, 0.05), scale=0.4)
    wall = k.mat_noise("lac_wall", (0.2, 0.13, 0.08), (0.34, 0.24, 0.15), scale=3, rough=0.8, bump=0.4)
    Z = 16.0
    B = [k.box("palace_wall", (40, 6, Z + 8), (0, 6, (Z + 8) / 2), wall),
         k.box("terrace_slab", (16, 6, 0.8), (0, 0.5, Z - 0.4), wall),
         k.box("terrace_corbel", (14, 4, 3), (0, 1.5, Z - 2.3), wall),
         k.box("rail", (16, 0.5, 0.3), (0, -2.2, Z + 1.0), wall)]
    for i in range(12):
        B.append(k.box(f"merlon{i}", (0.6, 0.5, 1.0), (-7.4 + i * 1.35, -2.2, Z + 0.5), wall))
    # side wings of the palace around the courtyard
    B.append(k.box("wing_l", (8, 40, Z - 2), (-24, -22, (Z - 2) / 2), wall))
    B.append(k.box("wing_r", (8, 40, Z - 2), (24, -22, (Z - 2) / 2), wall))
    for o in B:
        k.tag(o, "terrace")
    # Bhima (stand-in hero rig, broad build) braced at the rail
    k.hero("arjuna", (0.8, -1.0, Z), face=-10, pose_name="braced", scale=1.08, tag_name="bhima")
    # flames licking up the palace wall and wings
    rnd = random.Random(3)
    fm = k.emission("palace_flame", (1.0, 0.42, 0.08), 26)
    F = []
    for i in range(40):
        if True:     # burning debris ring around the courtyard (rail flames removed: one sat in front of the lens)
            a = math.radians(rnd.uniform(0, 360)); rr = rnd.uniform(14, 17)
            x, y, z = math.cos(a) * rr, -20 + math.sin(a) * rr, 1.2
        else:        # fire catching along the parapet rail
            x, y, z = rnd.uniform(-7.5, 7.5), -2.2, Z + 1.6
        F.append(k.cyl(f"fl{i}", rnd.uniform(0.8, 1.6), rnd.uniform(2.5, 5.0), (x, y, z), fm, seg=8, r2=0.0))
    fl = k.join(F, "palace_flames"); fl.visible_shadow = False
    k.tag(fl, "flames")
    k.tag(a1.embers(k, (0, -10, 10), (20, 14, 8), n=160, seed=6, name="fire_embers", strength=16), "flames")
    # smoke columns off the terrace
    sm = k.mat("smoke_m", (0.16, 0.13, 0.13), 1.0)
    for i in range(10):
        c = k.sphere(f"smoke{i}", 1.0, (rnd.choice((-1, 1)) * rnd.uniform(8, 14), rnd.uniform(-12, -3), rnd.uniform(4, Z + 4)), sm,
                     seg=20, scale=(rnd.uniform(3, 5), 3, rnd.uniform(3, 5)))
        k.displace(c, 2.0, 1.5, seed=i)
        c.visible_shadow = False
        k.tag(c, "smoke")
    # courtyard below: ring of soldiers with firebrands
    sil = k.silhouette_mat("army_sil", (0.03, 0.02, 0.015))
    a1.ring_of_soldiers(k, (0, -20, 0), 11, 0, 360, 22, kind="krk_kaurava_soldier", m=sil, seed=1, tag_name="army", scale=1.45)
    torches = k.emission("brand_flame", (1.0, 0.5, 0.12), 40)
    T = []
    for i in range(22):
        a = math.radians(360 * i / 22)
        T.append(k.sphere(f"brand{i}", 0.6, (math.cos(a) * 11, -20 + math.sin(a) * 11, 3.1), torches, seg=8))
    tb = k.join(T, "brands"); tb.visible_shadow = False
    k.tag(tb, "army")
    for (x, y) in ((0, -20), (-8, -14), (8, -26)):
        k.light("POINT", (x, y, 3), color=(1.0, 0.45, 0.12), energy=2.5e4, size=6)
    k.light("AREA", (0.8, -8, Z - 4), color=(1.0, 0.42, 0.12), energy=7000, size=6, target=(0.8, -1.0, Z + 1.2))  # ground bounce
    k.camera((2.6, 0.9, Z + 4.6), (-0.5, -18.0, 0.0), lens=22, roll=-5)
    k.post(mist=(25, 80, (0.18, 0.1, 0.07), 0.35), bloom=0.9, bloom_threshold=0.8, posterize=9, ink=0.9, vignette=0.35,
           saturation=0.95)
