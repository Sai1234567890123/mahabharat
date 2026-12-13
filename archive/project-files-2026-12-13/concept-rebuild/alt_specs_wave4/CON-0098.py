"""CON-0098 EP01 "Arjuna vs Karna" (REF-0210): medium two-shot of Arjuna and Krishna on the chariot deck in a quiet
moral-dilemma beat, warm golden-hour Kurukshetra key with a soft dusty rim, sepia battlefield haze behind."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Chariot Two-Shot: Arjuna and Krishna"
TARGET_CELL = (1, 2)
CHECKLIST = [
    dict(item="Arjuna on the chariot (two-shot, left)", src="description", tags=["arjuna"], min=0.04),
    dict(item="Krishna beside him (two-shot, right)", src="description", tags=["krishna"], min=0.04),
    dict(item="Ornate chariot rail / deck framing the lower frame", src="assets (krk_chariot_rig)", tags=["chariot"], min=0.08),
    dict(item="Battlefield haze and banners behind", src="vfx", tags=["haze"], min=0.05),
    dict(item="Eye-level / slight low angle push-in", src="camera", cam=dict(pitch_min=-3, pitch_max=12, lens_min=35, lens_max=70)),
    dict(item="Warm golden-hour key with soft dusty rim", src="lighting", visual=True),
    dict(item="Warm amber / saffron / antique gold / dusty sepia palette", src="palette", visual=True),
]
VISUAL = {}


def build(k):
    import random
    rnd = random.Random(98)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.55, 0.5, 0.42), horizon=(1.0, 0.88, 0.68), ground=(0.4, 0.3, 0.2), strength=1.4,
                sun_dir=(-0.3, 1, 0.2), sun_color=(1.0, 0.8, 0.5), sun_glow=2.0, glow_size=0.1)
    k.ground(c1=(0.45, 0.33, 0.2), c2=(0.6, 0.46, 0.3), scale=0.5)
    gold = k.mat("chariot_gold", (0.75, 0.52, 0.22), rough=0.35, metal=0.9)
    ch = k.kit("krk_arjuna_chariot", (0, 0, 0), face=0, m=gold)
    k.tag(ch, "chariot")

    a = k.hero("arjuna", (-0.42, 0.55, 1.07), face=12, pose_name="stand", scale=1.0)
    kr = k.hero("krishna", (0.42, 0.35, 1.07), face=-14, pose_name="stand", scale=1.0)

    # battlefield behind: haze plates, banner poles, far silhouettes
    sil = k.silhouette_mat("far_sil", (0.25, 0.17, 0.1))
    far = []
    for i in range(14):
        x = rnd.uniform(-30, 30)
        far.append(k.cyl(f"pole{i}", 0.05, rnd.uniform(5, 9), (x, rnd.uniform(25, 45), 0), sil, seg=6))
        far.append(k.plane(f"ban{i}", 1.2, 0.8, (x + 0.6, far[-1].location.y, far[-1].dimensions.z - 0.6), sil, rot=(90, 0, 0)))
    k.soldier_line(-30, 30, 40, 18, kind="krk_pandava_archer", m=sil, seed=3, tag_name="haze")
    hz = []
    for j, y in enumerate((14, 24, 36)):
        hz.append(k.plane(f"haze{j}", 120, 30, (0, y, 6), k.glow_falloff(f"haze_m{j}", (1.0, 0.8, 0.55), 0.35 + 0.1 * j, 1.5),
                          rot=(90, 0, 0)))
    for o in hz:
        o.visible_shadow = False
        k.tag(o, "haze")
    k.motes((0, 3, 2.5), (5, 4, 1.5), n=150, r=(0.004, 0.012), color=(1.0, 0.85, 0.55), strength=5, seed=4)

    k.sun(azimuth=200, elevation=12, color=(1.0, 0.72, 0.4), strength=4.0)              # golden-hour backlight
    k.light("AREA", (-3.0, -4.0, 2.8), (1.0, 0.78, 0.5), 260, 3.0, target=(0, 0.5, 2.6))  # warm key
    k.light("AREA", (2.5, 2.5, 3.5), (1.0, 0.85, 0.6), 200, 2.0, target=(0, 0.5, 2.6))    # dusty rim

    k.camera((0.15, -4.6, 2.35), (0.0, 0.5, 2.65), lens=50, dof_target=(0, 0.45, 2.7), fstop=2.8)
    k.post(mist=(10, 60, (0.95, 0.78, 0.55), 0.45), bloom=0.4, vignette=0.3, contrast=8, saturation=1.05,
           tint=(1.0, 0.85, 0.6, 0.12))
