"""CON-0260 Kurukshetra leap through mist & arrow-fields (Bhima / Ghatotkacha / Hanuman staging): ground-hugging
low-angle shot tilting up into blinding silver-gold volumetric mist as a silhouetted warrior vaults skyward over
fallen warriors and planted arrows. No Hanuman rig exists: the Karna rig stands in for the leaping hero."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Kurukshetra Mist Leap: Warrior Vaulting Over Arrow-Fields"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Leaping warrior silhouette vaulting skyward against the mist", src="original_shot_description / story_purpose", tags=["warrior"], min=0.03, where="upper_half"),
    dict(item="Planted arrows across the dust-choked battlefield", src="original_shot_description", tags=["arrows"], min=0.01),
    dict(item="Fallen warriors and wreckage on the ground", src="original_shot_description", tags=["fallen"], min=0.02, where="bottom"),
    dict(item="Dusty Kurukshetra earth ground", src="story_purpose", tags=["ground"], min=0.10),
    dict(item="Silver-gold mist rays, prism flares, and shimmering dust motes", src="lighting_plan", tags=["motes"], min=0.002),
    dict(item="Ground-hugging low-angle shot tilting up into misty sky", src="camera_plan", cam=dict(z_max=0.8, pitch_min=10, lens_max=30)),
    dict(item="Smoky slate-grey and silver-gold backlit fog over deep silhouette charcoal and warm earth dust", src="lighting_plan", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    rnd = random.Random(260)
    k.render_setup(samples=20, style="3d", exposure=0.1)
    k.world_sky(zenith=(0.35, 0.38, 0.44), horizon=(0.76, 0.75, 0.7), ground=(0.12, 0.1, 0.08), strength=1.4,
                sun_dir=(0.05, 0.85, 0.52), sun_color=(1.0, 0.92, 0.78), sun_glow=1.8, glow_size=0.45)
    k.sun(azimuth=175, elevation=38, color=(1.0, 0.92, 0.8), strength=4.2, angle=10)
    k.ground(size=300, c1=(0.09, 0.075, 0.055), c2=(0.24, 0.19, 0.13), scale=0.4, bump=0.6)
    # leaping warrior silhouette high in the frame (Karna rig stands in; Hanuman rig unavailable)
    sil = k.mat("leap_charcoal", (0.025, 0.024, 0.028), rough=0.55, metal=0.35)
    h = k.hero("karna", (0.0, 3.2, 2.35), -15, "arms_raised", scale=1.08, tag_name="warrior", silhouette=sil)
    h.rig.rotation_euler = (math.radians(-30), math.radians(10), math.radians(-15))
    sash_m = k.mat("leap_sash", (0.04, 0.03, 0.025), rough=0.8)
    sash = k.ribbon("leap_sash", [(0.0, 3.3, 2.7), (0.35, 4.1, 2.1), (0.7, 5.0, 1.5)], [0.18, 0.28, 0.06], sash_m, up=(0, 0, 1))
    k.tag(sash, "warrior")
    # fallen warriors and broken chariot wreckage across lower foreground/midground
    char = k.silhouette_mat("fallen_char", (0.02, 0.018, 0.018))
    src = k.kit("krk_kaurava_soldier", (1.6, 4.0, 0.16), 0, m=char)
    src.rotation_euler = (math.radians(-90), 0, math.radians(25))
    fallen = [src]
    for i in range(12):
        x, y = rnd.uniform(-6.5, 6.5), rnd.uniform(1.8, 13.0)
        o = k.instance(src, (x, y, 0.16), face=0)
        o.rotation_euler = (math.radians(rnd.choice((-90, 90))), 0, math.radians(rnd.uniform(0, 360)))
        fallen.append(o)
    fallen.append(k.kit("krk_chariot_wreck", (-4.8, 10.5, 0), face=35, scale=1.1, m=char))
    for o in fallen:
        k.tag(o, "fallen")
    # planted arrows bristling across the battlefield
    shaft_m = k.mat("arrow_dark", (0.03, 0.025, 0.02), rough=0.6)
    head_m = k.mat("arrow_iron", (0.35, 0.34, 0.32), rough=0.3, metal=0.9)
    arrs = []
    for i in range(32):
        x = rnd.uniform(-4.5, 4.5)
        y = rnd.uniform(0.2, 9.5)
        dx, dy = rnd.uniform(-0.35, 0.35), rnd.uniform(-0.35, 0.35)
        L = rnd.uniform(0.85, 1.25)
        arrs.append(k.arrow((x + dx, y + dy, L), (x, y, -0.05), r=0.016, m=shaft_m, head_m=head_m, name=f"arr{i}"))
    for o in arrs:
        k.tag(o, "arrows")
    # backlit silver-gold rays, subtle prism flares, and shimmering dust motes
    rays = k.light_rays((0.5, 14, 15), (0, 2.5, 0.5), n=12, length=22, spread=26, width=(0.7, 2.5),
                        color=(0.95, 0.92, 0.85), strength=1.1, seed=2)
    rays += k.light_rays((1.2, 13, 14), (-0.5, 2.0, 1.0), n=3, length=18, spread=15, width=(0.5, 1.4),
                         color=(0.78, 0.88, 1.0), strength=0.6, seed=9)
    for o in rays:
        k.tag(o, "rays")
    mt = k.motes((0, 3.0, 2.0), (4.5, 4.0, 2.2), n=240, r=(0.008, 0.024), color=(1.0, 0.92, 0.72), strength=6.0, seed=4)
    k.tag(mt, "motes")
    k.light("AREA", (0.0, 8.0, 8.5), color=(1.0, 0.92, 0.78), energy=900, size=6.0, target=(0, 3.0, 2.4))
    k.camera((0.25, -3.4, 0.42), (0.0, 4.0, 2.8), lens=24)
    k.post(mist=(4, 38, (0.72, 0.73, 0.71), 0.76), bloom=0.55, bloom_threshold=1.1, vignette=0.35, contrast=10, saturation=0.85)
