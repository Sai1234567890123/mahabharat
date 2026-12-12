"""REF-0155 multi-biome lookdev reel as a Mahabharata frame (9:16): its closing beat, Kurukshetra at dawn after the day's
battle. A golden foggy field of the fallen: wrecked chariots, broken wheels and planted spears hung with small burning
lamps (our stand-in for the reel's glowing grave markers), red embers and petals drifting. A tiny lone warrior walks
between them toward a low dawn sun; extreme wide, eye-level, the monumental scale carried by fog layers."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Kurukshetra at dawn: the field of the fallen in golden fog"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Tiny lone warrior for human scale", src="shot_scale / end_beats", tags=["warrior"], min=0.0015),   # min lowered: tiny figure by design
    dict(item="Battlefield wreckage: wrecked chariots and broken wheels", src="end_beats / mahabharata_application", tags=["wreck"], min=0.03),
    dict(item="Glowing lamp markers on planted spears", src="end_beats", tags=["markers"], min=0.002),
    dict(item="Red embers and petals drifting", src="end_beats / vfx_elements", tags=["embers"], min=0.0008),
    dict(item="Open battlefield ground running into the fog", src="end_beats", tags=["field"], min=0.2),
    dict(item="Extreme wide, eye-level misty composition", src="camera_angle / shot_scale", cam=dict(lens_max=35, z_max=2.5)),
    dict(item="Warm golden dawn fog: layered drifting fog banks lit by a low sun", src="lighting / vfx_elements", visual=True),
    dict(item="Golden dawn amber with burnt-orange and ember red; epic, mysterious awe", src="palette / atmosphere", visual=True),
]
VISUAL = {6: "partial: warm golden haze with a low soft sun behind the warrior and wreck silhouettes fading into it, but the fog is one even veil, not distinct drifting banks", 7: "partial: amber-gold sky and red embers read; burnt orange is weak and the dark brown foreground field is flat and fills the lower 40 percent"}


def build(k):
    import math
    import random
    import _agent1 as A
    rnd = random.Random(155)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    sun_dir = (0.05, 1.0, 0.08)
    k.world_sky(zenith=(0.32, 0.22, 0.12), horizon=(1.0, 0.68, 0.32), ground=(0.4, 0.26, 0.12), strength=1.4,
                sun_dir=sun_dir, sun_color=(1.0, 0.85, 0.55), sun_glow=3.0, glow_size=0.006)
    k.sun(180, 5, color=(1.0, 0.7, 0.38), strength=3.5)
    k.tag(k.ground(size=600, c1=(0.16, 0.1, 0.05), c2=(0.3, 0.2, 0.1), scale=0.4), "field")
    rust = k.mat_noise("wreck_wood", (0.08, 0.05, 0.03), (0.22, 0.13, 0.06), scale=4, rough=0.85)
    W = []
    for i, (x, y, f) in enumerate(((-6, 16, 30), (7, 28, -60), (-11, 45, 110), (4, 70, 200))):
        W.append(k.kit("krk_chariot_wreck", (x, y, 0), f, 1.0))
    for i, (x, y, tilt) in enumerate(((-2.8, 9, 70), (3.2, 12, 20), (9, 20, 75), (-7, 30, 15), (12, 40, 80), (-3, 55, 60))):
        W.append(A.broken_wheel(k, (x, y, 1.0 if tilt < 40 else 0.3), r=1.2, face=rnd.uniform(0, 180), tilt=(0, tilt, 0),
                                keep=rnd.uniform(0.5, 0.8), m=rust, name=f"bwheel{i}", seed=i))
    for o in W:
        k.tag(o, "wreck")
    # planted spears with burning lamps hung near the tip
    shaft = k.mat("spear_shaft", (0.05, 0.035, 0.02), 0.7)
    flame = k.emission("lamp_fire", (1.0, 0.5, 0.15), 14)
    for i in range(30):
        x = rnd.uniform(-12, 12)
        y = rnd.uniform(5, 60) if i > 8 else rnd.uniform(4, 14)
        if abs(x) < 1.2 and y < 30:
            x += 2.5
        lean = (rnd.uniform(-12, 12), rnd.uniform(-12, 12), 0)
        sp = k.cyl(f"spear{i}", 0.03, 2.4, (x, y, 0), shaft, seg=6, rot=lean)
        k.tag(sp, "wreck")
        tip = (x + math.sin(math.radians(lean[1])) * 2.1, y - math.sin(math.radians(lean[0])) * 2.1, 2.05)
        k.tag(k.sphere(f"lamp{i}", 0.14, tip, flame, seg=10, scale=(1, 1, 1.4)), "markers")
        if i < 6:
            k.light("POINT", tip, color=(1.0, 0.5, 0.2), energy=60, size=0.1)
    # fallen soldiers and shields on the near ground
    sil = k.silhouette_mat("fallen_sil", (0.035, 0.022, 0.012))
    for i, (x, y) in enumerate(((-2.2, 4.5), (1.9, 5.5), (-4.5, 7.5), (3.8, 8.5), (-1.0, 10.5), (5.5, 12), (-6, 13), (2.5, 18))):
        f = k.kit("krk_kaurava_soldier" if i % 2 else "krk_pandava_archer", (x, y, 0.25), rnd.uniform(0, 360), 1.0, m=sil)
        f.rotation_euler[0] = math.radians(88)
        k.tag(f, "wreck")
    bronze = k.mat("shield_bronze", (0.45, 0.28, 0.1), 0.35, metal=1.0)
    for i in range(10):
        k.tag(k.cyl(f"shield{i}", rnd.uniform(0.35, 0.5), 0.06, (rnd.uniform(-5, 5), rnd.uniform(3.5, 14), 0.0), bronze,
                    rot=(rnd.uniform(-20, 20), rnd.uniform(-20, 20), 0)), "wreck")
    # layered fog banks
    import _agent5 as F
    for j, (y, w, hgt) in enumerate(((16, 50, 5), (28, 70, 7), (45, 100, 9), (70, 150, 12))):
        k.plane(f"fogbank{j}", w, hgt, (0, y, hgt * 0.32), F.mist_card_mat(f"fog_m{j}", (1.0, 0.75, 0.45), alpha=0.35,
                                                                       strength=1.2, scale=0.05), rot=(90, 0, 0))
    # lone warrior walking in (kit soldier silhouette)
    k.tag(k.kit("krk_pandava_archer", (0.6, 14, 0), 170, 1.0, m=k.silhouette_mat("warrior_sil", (0.03, 0.02, 0.012))), "warrior")
    # distant ranks of fallen banners as dark verticals in the fog
    for i in range(10):
        x = rnd.uniform(-30, 30)
        y = rnd.uniform(90, 140)
        k.tag(k.cyl(f"banner_pole{i}", 0.08, rnd.uniform(4, 8), (x, y, 0), shaft, seg=6, rot=(0, rnd.uniform(-15, 15), 0)), "wreck")
    # red embers and petals
    k.tag(A.embers(k, (0, 14, 1.8), (8, 8, 1.6), n=140, color=(1.0, 0.25, 0.06), strength=10, seed=5, length=(0.06, 0.18),
                   width=(0.02, 0.04), dir=(0.5, 0, 0.6)), "embers")
    petal = k.mat("petal_red", (0.5, 0.02, 0.02), 0.6, emit=(0.8, 0.05, 0.03), emit_strength=0.6)
    P = []
    for i in range(90):
        p = (rnd.uniform(-5, 5), rnd.uniform(4, 16), rnd.uniform(0.2, 3.2))
        P.append(k.disc(f"petal{i}", rnd.uniform(0.03, 0.06), p, petal, rot=(rnd.uniform(0, 180), rnd.uniform(0, 180), 0), seg=6))
    k.tag(k.join(P, "petals"), "embers")
    k.camera((0, -2, 1.5), (0, 30, 0.2), lens=28)
    k.post(mist=(6, 70, (1.0, 0.72, 0.4), 0.85), bloom=0.7, bloom_threshold=1.0, vignette=0.3, saturation=1.1,
           contrast=8, tint=(1.0, 0.82, 0.55, 0.12))
