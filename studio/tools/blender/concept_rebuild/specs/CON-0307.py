"""CON-0307 Woodland equestrian skirmish: slight low-angle frontal-three-quarter tracking shot of a warrior aiming
a bow forward over a galloping dark bay horse's head into blown-out golden afternoon canopy backlight kicking up
warm bronze woodland dust."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Woodland Cavalry Skirmish: Backlit Galloping Bow Shot"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Mounted warrior leaning forward aiming bow over the horse's head", src="original_shot_description", tags=["archer"], min=0.04),
    dict(item="Galloping dark bay horse with white blaze in dynamic stride", src="lighting_plan", tags=["mount"], min=0.07),
    dict(item="Drawn bow and arrow aimed forward along the gallop", src="original_shot_description / required_assets", tags=["bow"], min=0.004),
    dict(item="Sunlit olive woodland trees and canopy behind", src="lighting_plan", tags=["trees"], min=0.14),
    dict(item="Backlit golden dust haze kicked up behind hooves", src="lighting_plan", tags=["dust"], min=0.02),
    dict(item="Slight low-angle tracking shot into backlit dust", src="story_purpose / camera_plan", cam=dict(z_max=1.5, pitch_min=5)),
    dict(item="Strong golden afternoon canopy backlight rim-lighting hair, mane, and dusty golden-ochre haze", src="lighting_plan", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    rnd = random.Random(307)
    k.render_setup(samples=20, style="photoreal", exposure=0.15)
    k.world_sky(zenith=(0.24, 0.22, 0.14), horizon=(0.94, 0.74, 0.36), ground=(0.18, 0.13, 0.07), strength=1.35,
                sun_dir=(0.25, 0.9, 0.35), sun_color=(1.0, 0.84, 0.42), sun_glow=2.2, glow_size=0.45)
    k.sun(azimuth=165, elevation=22, color=(1.0, 0.82, 0.38), strength=4.8, angle=4)
    k.ground(size=250, c1=(0.16, 0.11, 0.06), c2=(0.34, 0.24, 0.12), scale=0.4, bump=0.6)
    # sunlit woodland trees flanking the trail
    bark_m = k.mat_noise("wood_bark", (0.12, 0.08, 0.04), (0.22, 0.15, 0.08), scale=1.5, rough=0.88, bump=0.6)
    leaf_m = k.mat_noise("olive_canopy", (0.14, 0.22, 0.06), (0.28, 0.36, 0.12), scale=1.8, rough=0.75)
    trs = []
    for i, (tx, ty) in enumerate([(-6.5, 8.0), (6.8, 9.0), (-9.5, 18.0), (9.0, 19.0), (-4.0, 26.0), (4.5, 28.0)]):
        tr, ca = k.tree((tx, ty, 0), h=13, trunk_r=0.75, canopy_r=6.5, bark=bark_m, leaf=leaf_m, seed=307 + i, roots=8, name=f"sk_t{i}")
        trs += [tr, ca]
    for o in trs:
        k.tag(o, "trees")
    # galloping dark bay horse with white facial blaze
    bay_m = k.mat_noise("dark_bay", (0.12, 0.045, 0.02), (0.24, 0.09, 0.035), scale=4.0, rough=0.35)
    horse = k.kit("krk_horse_white", (0.0, 0.8, 0.32), face=-18, scale=1.18, m=bay_m)
    horse.rotation_euler[0] = math.radians(-14)
    blaze = k.box("horse_blaze", (0.08, 0.06, 0.42), (-0.42, -0.58, 1.82), k.mat("white_blaze", (0.92, 0.9, 0.86)), rot=(32, 0, -18))
    for o in (horse, blaze):
        k.tag(o, "mount")
    # mounted rider leaning forward aiming bow over horse's head
    # face=-90 aims his +X bow arm directly along -Y toward the front
    k.hero("arjuna", (0.05, 1.05, 1.32), -95, "bow_full_draw", scale=1.0, tag_name="archer")
    gold_m = k.mat("hunt_bow_gold", (0.88, 0.64, 0.2), rough=0.25, metal=0.9)
    bw = k.bow((-0.08, -0.15, 2.55), h=1.55, m=gold_m, rot=(8, 0, -95), name="hunt_bow", draw=0.32)
    ar = k.arrow((0.02, 0.45, 2.55), (-0.18, -0.75, 2.55), r=0.014, m=gold_m, head_m=gold_m, name="hunt_arrow")
    for o in (bw, ar):
        k.tag(o, "bow")
    # backlit golden dust haze & light shafts kicked up behind hooves
    dust_m = k.glow_falloff("hoof_dust", (1.0, 0.78, 0.36), 1.4, 1.6)
    dst = k.light_rays((2.5, 18.0, 11.0), (-1.5, 0.0, 0.5), n=8, length=20, spread=20, width=(0.8, 2.4),
                       color=(1.0, 0.82, 0.4), strength=1.5, seed=307)
    for i in range(8):
        d = k.disc(f"gdust{i}", rnd.uniform(1.2, 2.4), (rnd.uniform(-2.2, 2.2), rnd.uniform(1.8, 6.5), rnd.uniform(0.6, 1.8)),
                   dust_m, rot=(90, 0, 0), seg=20)
        d.visible_shadow = False
        dst.append(d)
    for o in dst:
        k.tag(o, "dust")
    k.light("AREA", (-2.0, -3.5, 2.2), color=(1.0, 0.88, 0.68), energy=220, size=2.5, target=(0, 0.9, 2.1))
    k.camera((-1.65, -3.55, 1.15), (0.0, 1.0, 1.85), lens=32, dof_target=(0.0, 0.8, 2.0), fstop=4.0)
    k.post(mist=(8, 48, (0.88, 0.68, 0.34), 0.54), bloom=0.65, bloom_threshold=1.0, vignette=0.25, contrast=8, saturation=1.1)
