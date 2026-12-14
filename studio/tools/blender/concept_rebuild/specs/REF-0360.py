"""REF-0360 as a Mahabharata frame (9:16): Arjuna in the guise of a wandering yati (the Subhadra episode), in saffron,
stands talking with an old seated sadhu on the weathered sandstone steps of a river ghat. Behind them a tall stained
ghat wall with a chhatri; to the left the river and far bank fade into flat, hazy overcast light under a faded teal
sky. Eye-level to slightly low medium two-shot, 16mm documentary look: soft contrast, grain, warm/teal grade."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "The yati at the ghat: Arjuna in saffron by the stone wall"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Saffron-robed ascetic (Arjuna as yati) standing by the wall", src="middle_beats / mahabharata_application", tags=["yati"], min=0.05),
    dict(item="Old seated sadhu in conversation (two-shot)", src="middle_beats / shot_scale", tags=["sadhu"], min=0.02),
    dict(item="Weathered sandstone ghat wall and steps", src="middle_beats / blender_tasks", tags=["ghat"], min=0.2),
    dict(item="River and far bank in riverside haze", src="vfx_elements / atmosphere", tags=["river"], min=0.01),
    dict(item="Eye-level to slightly low medium framing", src="camera_angle / shot_scale", cam=dict(z_max=1.6, lens_min=35, pitch_min=0)),
    dict(item="Faded teal-cyan sky, saffron ochre, mustard, earthy stone brown", src="palette", visual=True),
    dict(item="Flat overcast daylight with 16mm grain and soft vintage contrast", src="lighting / art_style", visual=True),
]
VISUAL = {5: "partial: faded cyan sky and saffron-mustard robes (Arjuna tinted with a MIX hue shift, reads more mustard-gold than saffron) read, but the ghat wall and steps come out grey-olive instead of earthy sandstone brown",
          6: "partial: flat shadowless overcast light, soft contrast and grain give the 16mm documentary feel, but the scene is sparse: blocky wall, plain niches, and the primitive seated sadhu reads like a pawn"}


def sadhu(k, loc, robe, skin, hair, face=0.0, name="sadhu"):
    """seated old ascetic from primitives: cross-legged robe mound, torso, head, white beard, topknot, staff"""
    import math
    P = [k.sphere(name + "_lap", 0.42, (0, 0, 0.16), robe, seg=16, scale=(1.0, 0.75, 0.38)),
         k.cyl(name + "_torso", 0.2, 0.5, (0, 0.02, 0.22), robe, seg=12, r2=0.16),
         k.sphere(name + "_shoulder", 0.06, (0.17, 0.0, 0.7), skin, seg=8),
         k.cyl(name + "_arm", 0.05, 0.42, (0.2, -0.02, 0.32), skin, seg=8, rot=(-30, 10, 0)),
         k.sphere(name + "_head", 0.115, (0, 0, 0.88), skin, seg=14, scale=(0.9, 1.0, 1.1)),
         k.sphere(name + "_beard", 0.09, (0, -0.07, 0.78), hair, seg=10, scale=(0.9, 0.6, 1.4)),
         k.sphere(name + "_knot", 0.06, (0, 0.03, 1.02), hair, seg=10),
         k.cyl(name + "_staff", 0.018, 1.7, (-0.32, -0.12, 0.0), k.mat("staff_wood", (0.18, 0.1, 0.05), 0.7), seg=6)]
    o = k.join(P, name)
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(face))
    return o


def build(k):
    import random
    import _agent1 as A
    rnd = random.Random(360)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.05, 0.38, 0.5), horizon=(0.35, 0.62, 0.64), ground=(0.2, 0.17, 0.12), strength=0.9)
    k.sun(azimuth=150, elevation=40, color=(1.0, 0.85, 0.68), strength=1.8)   # weak, overcast
    k.light("AREA", (-3, -8, 6), color=(1.0, 0.95, 0.88), energy=500, size=8, target=(0, 1, 1))   # soft sky fill

    stone = A.streaked_stone(k, "ghat_stone", (0.42, 0.27, 0.14), (0.58, 0.4, 0.22), streak=(0.12, 0.09, 0.06),
                             scale=0.5, stretch=0.05, amount=0.55)
    stone_d = k.mat_noise("ghat_step", (0.36, 0.24, 0.13), (0.5, 0.36, 0.2), scale=3, rough=0.9, bump=0.4)
    # landing the two stand on, steps falling to the river on the left
    k.tag(k.box("landing", (8, 7, 0.4), (3.2, 2.0, -0.2), stone_d), "ghat")
    for i in range(7):
        k.tag(k.box(f"step{i}", (0.42, 7, 0.4), (-1.0 - 0.42 * i, 2.0, -0.2 - 0.3 * (i + 1)), stone_d), "ghat")
    # tall ghat wall behind, with plinth bands, niches and a chhatri on top
    k.tag(k.box("wall", (11, 1.5, 7.5), (4.4, 5.0, 3.55), stone), "ghat")
    for j, z in enumerate((0.6, 2.6, 5.4)):
        k.tag(k.box(f"band{j}", (11.2, 1.7, 0.22), (4.4, 4.95, z), stone_d), "ghat")
    for j in range(4):
        k.tag(k.box(f"niche{j}", (0.7, 0.2, 1.1), (0.4 + 1.6 * j, 4.2, 3.8), k.mat("niche_dark", (0.05, 0.035, 0.025), 0.9)),
              "ghat")
    for sx in (0.2, 2.4):
        k.tag(k.pillar((sx, 4.8, 7.3), h=2.0, r=0.14, m=stone_d, bands=2, name=f"chh_p{sx}"), "ghat")
    k.tag(k.box("chh_roof", (2.8, 1.6, 0.25), (1.3, 4.8, 9.4), stone_d), "ghat")
    k.tag(k.sphere("chh_dome", 0.9, (1.3, 4.8, 9.5), stone_d, seg=16, scale=(1, 0.7, 0.8)), "ghat")
    # saffron cloth drying on the wall, bamboo umbrella behind the sadhu
    saffron = k.mat_noise("saffron_cloth", (0.75, 0.32, 0.03), (0.9, 0.45, 0.06), scale=8, rough=0.85)
    k.cyl("umb_pole", 0.03, 2.4, (-1.2, 2.6, 0.0), k.mat("bamboo", (0.45, 0.33, 0.15), 0.7), seg=6)
    k.cyl("umb_top", 1.0, 0.3, (-1.2, 2.6, 2.2), k.mat_noise("umb_straw", (0.5, 0.38, 0.16), (0.62, 0.48, 0.22), scale=20),
          seg=20, r2=0.05)
    # river and far bank
    water = k.mat("river", (0.25, 0.33, 0.32), 0.25)
    k.tag(k.plane("river_pl", 200, 200, (-100, 60, -2.3), water), "river")
    k.tag(k.box("far_bank", (220, 6, 1.2), (-40, 140, -1.8), k.mat("bank", (0.42, 0.4, 0.3), 0.9)), "river")
    for i in range(8):
        k.cyl(f"boat{i}", 0.6, 0.4, (-rnd.uniform(6, 30), rnd.uniform(15, 60), -2.3),
              k.mat("boat_wood", (0.15, 0.09, 0.05), 0.8), seg=8, r2=0.9).scale = (3.0, 0.6, 1)

    # heroes: one rigged hero (Arjuna, tinted saffron) + primitive sadhu
    h = k.hero("arjuna", (0.45, 1.3, 0), face=-35, pose_name="stand", tag_name="yati")
    A.tint_hero(h, (0.9, 0.42, 0.04), fac=0.6, blend="MIX")
    skin = k.mat("sadhu_skin", (0.28, 0.15, 0.08), 0.6)
    hair = k.mat("sadhu_hair", (0.75, 0.73, 0.68), 0.9)
    k.tag(sadhu(k, (-0.75, 1.0, 0.0), saffron, skin, hair, face=40, name="sadhu"), "sadhu")
    k.motes((0, 2, 1.5), (4, 3, 1.5), n=60, r=(0.004, 0.01), color=(1.0, 0.9, 0.7), strength=0.6, seed=3, name="dust")
    k.camera((-0.1, -3.4, 1.1), (-0.1, 4, 1.6), lens=40)
    k.post(mist=(20, 120, (0.55, 0.7, 0.68), 0.4), bloom=0.2, vignette=0.3, saturation=0.85, contrast=-4,
           tint=(1.0, 0.92, 0.72, 0.12), grain=0.06)
