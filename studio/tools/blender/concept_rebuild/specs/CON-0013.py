"""CON-0013 360 Citadel Gopuram Orbit Reveal (Dwaraka): the orbiting crane passes a giant Surya-chakra stone lattice
window and finds the hero on the carved sandstone balustrade, arms lifted overhead, above an army of torches far
below; warm torch up-light against a cool indigo sky. 2D anime / cel look (one frame of the orbit)."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "360 Citadel Gopuram Orbit Reveal"
CHECKLIST = [
    dict(item="Hero on the balustrade in a powerful overhead lift", src="description / animation", tags=["hero"], min=0.02),
    dict(item="Carved sandstone balcony and balustrade", src="description / assets", tags=["balcony"], min=0.08),
    dict(item="Giant Surya-chakra stone lattice window", src="description / assets", tags=["chakra"], min=0.05),
    dict(item="Army of torches far below", src="description / assets", tags=["army"], min=0.01, where="lower_third"),
    dict(item="Citadel gopuram towers in the distance", src="title / district", tags=["gopuram"], min=0.01),
    dict(item="High crane view on the orbit, looking past the hero and down", src="camera", cam=dict(pitch_max=-5, lens_max=30)),
    dict(item="Warm under-torch up-light vs cool indigo sky", src="lighting", visual=True),
    dict(item="Grandiose, vertiginous, triumphant mood; cel-shaded anime look", src="vfx / style", visual=True),
]
TARGET_CELL = None
VISUAL = {6: "partial: warm torch up-light on sandstone, chakra and hero reads strongly; sky is purple/violet with flat posterized bands rather than a clean cool indigo, warm side over-dominates", 7: "partial: giant chakra lattice + hero at rail + torch army below reads grand and high; hero lift pose reads weakly (arms not clearly overhead), torch army is a glowing carpet, cel look ok"}


def build(k):
    import _agent1 as a1
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.02, 0.025, 0.09), horizon=(0.18, 0.16, 0.32), ground=(0.03, 0.02, 0.03), strength=0.9, stars=0.5,
                sun_dir=Vector((0.4, -1.0, 0.12)).normalized(), sun_color=(0.8, 0.7, 1.0), sun_glow=0.4, glow_size=0.04)
    k.sun(azimuth=20, elevation=25, color=(0.45, 0.5, 1.0), strength=1.0)
    k.ground(c1=(0.06, 0.045, 0.035), c2=(0.11, 0.08, 0.06), scale=0.4)
    sand = k.mat_noise("sandstone", (0.45, 0.27, 0.14), (0.65, 0.42, 0.24), scale=3, rough=0.8, bump=0.4)
    Z = 30.0
    # citadel wall + balcony slab + balustrade (outer edge along y = -2)
    B = [k.box("citadel_wall", (40, 6, Z + 12), (0, 6, (Z + 12) / 2), sand),
         k.box("balcony_slab", (16, 6, 0.8), (0, 0.5, Z - 0.4), sand),
         k.box("balcony_corbel", (14, 4, 3), (0, 1.5, Z - 2.3), sand),
         k.box("rail", (16, 0.5, 0.25), (0, -2.2, Z + 1.05), sand),
         k.box("plinth_rail", (16, 0.6, 0.3), (0, -2.2, Z + 0.15), sand)]
    for i in range(23):
        B.append(k.cyl(f"baluster{i}", 0.13, 0.75, (-7.7 + i * 0.7, -2.2, Z + 0.3), sand, seg=10, r2=0.09))
    for o in B:
        k.tag(o, "balcony")
    # giant Surya-chakra lattice window in the wall beside the hero (stone wheel with 24 spokes)
    wheel = k.wheel((7.0, -8.0, Z + 3.0), r=5.0, spokes=24, m=sand, rim_m=sand, face=90, name="surya_chakra")
    k.tag(wheel, "chakra")
    pier = k.box("chakra_pier", (3.0, 3.0, Z - 2.0), (7.0, -8.0, (Z - 2.0) / 2), sand)
    k.tag(pier, "balcony")
    k.light("POINT", (7.0, -6.5, Z + 3.0), color=(1.0, 0.55, 0.2), energy=3000, size=2)
    # hero: overhead lift at the rail
    k.hero("arjuna", (0.6, -1.2, Z), face=-10, pose_name="arms_raised", tag_name="hero")
    # torches on the balustrade posts (warm up-light)
    pole_m = k.mat("pole_m", (0.12, 0.07, 0.03), 0.8)
    flame_m = k.emission("flame_m", (1.0, 0.55, 0.15), 22)
    for i, x in enumerate((-3.0, 3.6)):
        pole, flame = a1.mashal(k, (x, -2.2, Z + 2.4), pole_m, flame_m, h=1.3, name=f"rail_torch{i}", energy=500)
        k.tag(pole, "balcony"); k.tag(flame, "balcony")
    k.light("AREA", (0.6, -4.5, Z - 1.0), color=(1.0, 0.5, 0.18), energy=1500, size=2, target=(0.6, -1.2, Z + 1.5))
    # army of torches far below: dense ember pinpoints + soldier silhouettes
    rnd = random.Random(2)
    flames = k.emission("army_flame", (1.0, 0.5, 0.12), 40)
    A = []
    for i in range(650):
        x, y = rnd.uniform(-40, 40), rnd.uniform(-90, -22)
        A.append(k.sphere(f"army_t{i}", 0.6, (x, y, 2.2), flames, seg=6))
    army = k.join(A, "army_torches")
    army.visible_shadow = False
    k.tag(army, "army")
    sil = k.silhouette_mat("army_sil", (0.03, 0.02, 0.015))
    for row, y in enumerate((-28, -36, -46, -58)):
        k.soldier_line(-30, 30, y, 14, kind="krk_pandava_archer", m=sil, seed=row, face=0, jitter=1.5, scale=1.2, tag_name="army")
    for j, (x, y) in enumerate(((-15, -40), (12, -50), (0, -70), (-25, -65), (25, -35))):
        k.light("POINT", (x, y, 5), color=(1.0, 0.5, 0.15), energy=2.5e4, size=8)
    k.tag(a1.embers(k, (0, -50, 6), (35, 25, 4), n=160, seed=4, name="crowd_embers", strength=14), "army")
    # distant gopurams of the citadel
    G = [k.spire((-38, -60, 0), h=48, r=7, m=sand, name="gopuram_l"), k.spire((40, -75, 0), h=42, r=6, m=sand, name="gopuram_r")]
    for o in G:
        k.tag(o, "gopuram")
    k.camera((2.5, 2.4, Z + 3.2), (0.0, -24.0, Z - 8.0), lens=20, roll=-6, shift=(0, 0.07))
    k.post(mist=(30, 110, (0.12, 0.1, 0.25), 0.45), bloom=0.9, bloom_threshold=0.8, posterize=9, ink=0.9, vignette=0.35,
           saturation=1.15)
