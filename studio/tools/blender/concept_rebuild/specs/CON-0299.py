"""CON-0299 Abhimanyu Chakravyuh last stand: wide low-angle Kurukshetra silhouette tableau of a central warrior
hoisting a shattered circular chariot wheel directly against a blazing golden-ochre sun halo through thick battle
smoke above fallen soldiers and incoming arrow rain."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Chakravyuh Last Stand: Hoisted Chariot Wheel Halo Silhouette"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Central warrior silhouette hoisting the wheel overhead", src="original_shot_description / story_purpose", tags=["warrior"], min=0.04, where="center"),
    dict(item="Shattered circular chariot wheel held aloft against the blazing sun halo", src="original_shot_description / story_purpose", tags=["wheel"], min=0.02, where="upper_half"),
    dict(item="Fallen soldiers and battlefield wreckage strewn on the ground", src="original_shot_description", tags=["fallen"], min=0.02, where="bottom"),
    dict(item="Incoming diagonal arrow rain streaking across the smoky air", src="original_shot_description", tags=["arrows"], min=0.008),
    dict(item="Dusty Kurukshetra battlefield ground", src="style", tags=["ground"], min=0.10),
    dict(item="Slight low-angle wide heroic frame", src="camera_plan", cam=dict(z_max=1.5, pitch_min=5)),
    dict(item="Blinding golden-ochre sun halo backlight through thick battlefield smoke turning warrior and wheel into iconic silhouette", src="lighting_plan / style", visual=True),
]
VISUAL = {6: "pass: low wide frame, warrior and wheel read as charcoal silhouettes against a bright amber sun halo; smoky bronze haze; wheel is whole (not visibly shattered) and floats slightly above the raised hands"}


def build(k):
    rnd = random.Random(299)
    k.render_setup(samples=20, style="photoreal", exposure=0.05)
    k.world_sky(zenith=(0.14, 0.09, 0.05), horizon=(0.86, 0.58, 0.24), ground=(0.1, 0.07, 0.04), strength=1.0,
                sun_dir=(0.0, 0.85, 0.53), sun_color=(1.0, 0.72, 0.28), sun_glow=1.6, glow_size=0.03)
    k.sun(azimuth=180, elevation=14, color=(1.0, 0.78, 0.3), strength=4.5, angle=8)
    k.ground(size=350, c1=(0.09, 0.065, 0.04), c2=(0.22, 0.16, 0.09), scale=0.35, bump=0.6)
    # central warrior hoisting the chariot wheel overhead
    sil = k.silhouette_mat("abhimanyu_sil", (0.015, 0.013, 0.012))
    k.hero("arjuna", (0.0, 1.5, 0.0), -10, "arms_raised", scale=1.05, tag_name="warrior", silhouette=sil)
    # shattered circular chariot wheel raised overhead against the sun halo (face=90 faces -Y camera)
    wheel_m = k.mat("wheel_bronze_dark", (0.03, 0.024, 0.018), rough=0.5, metal=0.6)
    wh = k.wheel((0.0, 1.45, 2.55), r=0.88, spokes=12, m=wheel_m, rim_m=wheel_m, face=90, name="hoisted_wheel")
    wh.rotation_euler[1] = math.radians(12)
    k.tag(wh, "wheel")
    # glowing sun halo directly behind the hoisted wheel
    sun_h = k.halo((0.0, 16.0, 11.6), 6.0, color=(1.0, 0.74, 0.3), strength=6.0, face_to=(0, -1.6, 0.6), rings=1, rays=10, name="sun_mandala")
    sun_h.visible_shadow = False
    k.tag(sun_h, "sun")  # own tag: the big halo dragged the wheel centroid down
    # fallen soldiers & broken chariot wreck on the ground
    src = k.kit("krk_kaurava_soldier", (1.6, 2.5, 0.16), 0, m=sil)
    src.rotation_euler = (math.radians(-90), 0, math.radians(30))
    fallen = [src, k.kit("krk_chariot_wreck", (-4.8, 7.5, 0), face=35, scale=1.1, m=sil)]
    for i in range(12):
        o = k.instance(src, (rnd.uniform(-6, 6), rnd.uniform(0.8, 10.5), 0.16), face=0)
        o.rotation_euler = (math.radians(rnd.choice((-90, 90))), 0, math.radians(rnd.uniform(0, 360)))
        fallen.append(o)
    for o in fallen:
        k.tag(o, "fallen")
    # incoming diagonal arrow rain streaking across the smoky air
    arr_m = k.mat("rain_arrow", (0.04, 0.03, 0.02), rough=0.5)
    head_m = k.mat("rain_tip", (0.85, 0.62, 0.25), rough=0.25, metal=0.9)
    arrs = []
    for i in range(34):
        ax, ay, az = rnd.uniform(-4.5, 4.5), rnd.uniform(0.5, 8.5), rnd.uniform(0.8, 4.2)
        arrs.append(k.arrow((ax + 0.65, ay + 0.2, az + 0.95), (ax, ay, az), r=0.015, m=arr_m, head_m=head_m, name=f"rain_a{i}"))
    for o in arrs:
        k.tag(o, "arrows")
    k.camera((0.0, -1.6, 0.6), (0.0, 2.0, 1.75), lens=20)
    k.post(mist=(6, 48, (0.58, 0.4, 0.18), 0.6), bloom=0.7, bloom_threshold=1.0, vignette=0.35, contrast=12, saturation=1.08)
