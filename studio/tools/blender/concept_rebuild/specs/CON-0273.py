"""CON-0273 Baahubali-style cavalry breakthrough staging: heroic low-angle front-3/4 action frame of an armored
warrior on a rearing jet-black stallion vaulting over a fallen giant tree trunk ahead of a dense spear-wall army,
lit by blazing golden-hour volumetric sunbeams through giant ancient banyan canopy trees."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Cavalry Breakthrough: Rearing Black Stallion Vaulting Over Fallen Trunk"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Mounted armored warrior with spear atop the rearing jet-black stallion", src="original_shot_description / lighting_plan", tags=["warrior", "cavalry"], min=0.025),
    dict(item="Fallen giant sepia tree trunk beneath the leaping horse", src="original_shot_description", tags=["trunk"], min=0.03),
    dict(item="Dense spear-wall army advancing behind in dusty bronze haze", src="original_shot_description", tags=["army"], min=0.03),
    dict(item="Giant ancient banyan canopy trees framing the forest battle", src="lighting_plan", tags=["trees"], min=0.08),
    dict(item="Diagonal golden-hour sunbeams streaming through the canopy", src="lighting_plan", tags=["rays"], min=0.01),
    dict(item="Dynamic low-angle front-three-quarter action framing", src="camera_plan", cam=dict(z_max=1.3, pitch_min=5)),
    dict(item="Warm amber-gold god-rays, dark sepia bark, jet-black stallion silhouette, and dusty battlefield bronze", src="lighting_plan", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(273)
    k.render_setup(samples=20, style="photoreal", exposure=0.1)
    k.world_sky(zenith=(0.24, 0.16, 0.08), horizon=(0.82, 0.56, 0.24), ground=(0.14, 0.09, 0.05), strength=1.3,
                sun_dir=(0.45, 0.85, 0.28), sun_color=(1.0, 0.76, 0.34), sun_glow=1.8, glow_size=0.4)
    k.sun(azimuth=150, elevation=18, color=(1.0, 0.76, 0.32), strength=5.0, angle=3)
    k.ground(size=350, c1=(0.14, 0.09, 0.05), c2=(0.28, 0.19, 0.1), scale=0.35, bump=0.6)
    # giant ancient banyan canopy trees flanking the forest battle glade
    bark_m = k.mat_noise("sepia_bark", (0.08, 0.05, 0.03), (0.18, 0.12, 0.07), scale=1.2, rough=0.9, bump=0.7)
    leaf_m = k.mat_noise("banyan_leaf", (0.06, 0.13, 0.05), (0.14, 0.22, 0.08), scale=1.8, rough=0.75)
    trs = []
    for i, (tx, ty, h, cr) in enumerate([(-10, 12, 16, 9), (11, 14, 17, 9.5), (-14, 26, 19, 11), (14, 28, 18, 10.5)]):
        tr, ca = k.tree((tx, ty, 0), h=h, trunk_r=1.35, canopy_r=cr, bark=bark_m, leaf=leaf_m, seed=273 + i, roots=24, name=f"banyan{i}")
        trs += [tr, ca]
    for o in trs:
        k.tag(o, "trees")
    # fallen giant tree trunk lying diagonally across the foreground path
    trunk = k.cyl("fallen_trunk", 0.62, 11.5, (-5.5, 2.2, 0.58), bark_m, seg=16, r2=0.48, rot=(86, 8, 12))
    k.displace(trunk, strength=0.18, size=0.6, seed=7)
    stub1 = k.cyl("trunk_stub1", 0.22, 1.8, (-1.8, 1.8, 0.7), bark_m, seg=8, r2=0.05, rot=(-35, 30, 0))
    stub2 = k.cyl("trunk_stub2", 0.2, 1.5, (2.2, 1.2, 0.65), bark_m, seg=8, r2=0.05, rot=(25, -40, 0))
    for o in (trunk, stub1, stub2):
        k.tag(o, "trunk")
    # rearing jet-black stallion vaulting over the fallen trunk
    black_m = k.mat("jet_stallion", (0.015, 0.015, 0.018), rough=0.25, spec=0.75)
    horse = k.kit("krk_horse_white", (0.0, 1.25, 1.22), face=-22, scale=1.18, m=black_m)
    horse.rotation_euler[0] = math.radians(-28)
    k.tag(horse, "cavalry")
    # mounted armored warrior leaning forward with spear & fluttering cape
    k.hero("karna", (0.05, 1.45, 2.02), -22, "sword_draw", scale=1.02, tag_name="warrior")
    bronze_m = k.mat("battle_bronze", (0.58, 0.38, 0.14), rough=0.3, metal=0.9)
    spear = k.arrow((0.55, 1.8, 2.55), (-0.75, -0.3, 3.25), r=0.022, m=bark_m, head_m=bronze_m, name="hero_spear")
    cape = a4.drape(k, -0.3, 0.45, 3.35, 1.2, 1.95, k.mat("war_cape", (0.35, 0.04, 0.03), rough=0.7), folds=5, depth=0.06, name="rider_cape")
    for o in (spear, cape):
        k.tag(o, "warrior")
    # dense spear-wall army behind in dusty bronze haze
    army_m = k.mat_noise("army_bronze", (0.14, 0.1, 0.07), (0.32, 0.22, 0.14), scale=3.0, rough=0.55, metal=0.6)
    army = []
    army += k.soldier_line(-9, 9, 11.5, 14, "krk_kaurava_soldier", m=army_m, seed=1, face=0, tag_name="army")
    army += k.soldier_line(-11, 11, 15.0, 16, "krk_pandava_archer", m=army_m, seed=2, face=0, tag_name="army")
    army.append(k.kit("krk_kaurava_cavalry", (-4.2, 9.5, 0), face=-15, scale=1.0, m=army_m))
    army.append(k.kit("krk_kaurava_cavalry", (4.5, 10.0, 0), face=10, scale=1.0, m=army_m))
    for i in range(22):
        sx = -9.5 + i * 0.9 + rnd.uniform(-0.2, 0.2)
        sy = rnd.uniform(10.5, 15.5)
        army.append(k.cyl(f"phalanx_spear{i}", 0.018, 3.4, (sx, sy, 0.6), bronze_m, seg=6, rot=(rnd.uniform(-12, 6), rnd.uniform(-6, 6), 0)))
    for o in army:
        k.tag(o, "army")
    # blazing diagonal golden-hour god-rays & foreground dust haze
    rays = k.light_rays((10.0, 20.0, 15.5), (-3.0, 0.0, 0.5), n=12, length=28, spread=18, width=(0.6, 2.2),
                        color=(1.0, 0.76, 0.34), strength=1.8, seed=273)
    for o in rays:
        k.tag(o, "rays")
    dust_m = k.glow_falloff("fg_dust", (0.85, 0.62, 0.32), 0.75, 1.8)
    for i, (dx, dy, dz) in enumerate([(-1.2, 0.2, 0.5), (0.8, 0.5, 0.6), (0.0, 2.5, 1.0)]):
        d = k.disc(f"dust_puff{i}", 1.8, (dx, dy, dz), dust_m, rot=(90, 0, 0), seg=20)
        d.visible_shadow = False
        k.tag(d, "rays")
    k.light("AREA", (-2.0, -3.5, 2.5), color=(1.0, 0.8, 0.45), energy=360, size=3.0, target=(0.0, 1.3, 2.2))
    k.camera((-2.6, -4.3, 0.85), (0.2, 2.5, 1.95), lens=28, roll=-4, dof_target=(0.0, 1.35, 2.2), fstop=4.0)
    k.post(mist=(10, 55, (0.72, 0.52, 0.28), 0.55), bloom=0.55, bloom_threshold=1.1, vignette=0.3, contrast=10, saturation=1.1)
