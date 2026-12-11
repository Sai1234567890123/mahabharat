"""CON-0112 EP01 Arjuna vs Karna: medium two-shot on the chariot in the eye of a wind-whipped Kurukshetra storm.
Krishna at the reins and Arjuna still at the centre, dark slate overcast above, ochre dust clouds billowing past,
battlefield fires throwing warm amber up from below. Cel-shaded ink look."""
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Stillness in the Storm: Krishna's Counsel on the Chariot"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Chariot carrying the two-shot", src="required_assets / original_shot_description", tags=["chariot"], min=0.10),
    dict(item="Arjuna standing still at the centre of the storm", src="story_purpose", tags=["arjuna"], min=0.02),
    dict(item="Krishna at the reins (yellow drape)", src="story_purpose / palette", tags=["krishna"], min=0.006),
    dict(item="Dark stormy overcast sky", src="lighting_plan", tags=["storm_sky"], min=0.15),
    dict(item="Billowing ochre dust clouds whipped by wind", src="vfx_requirements / atmosphere", tags=["dust"], min=0.05),
    dict(item="Battlefield fires giving warm amber glow", src="lighting_plan", tags=["fire"], min=0.004),
    dict(item="Low front-on chariot angle", src="camera_angle", cam=dict(z_max=2.0, pitch_min=0)),
    dict(item="Storm slate vs warm fire-amber, dusty ochre, bronze; cel-shaded", src="lighting_plan palette / art_style", visual=True),
]
VISUAL = {7: "partial: crimson ground, burnished-gold chariot, yellow-draped Krishna at the reins and Arjuna standing still under the canopy read as a medium two-shot in a dust storm; the fire up-light tints the storm ceiling ember-red instead of slate, and Krishna is a kit soldier re-skinned yellow (one rigged hero per scene)"}


def build(k):
    import _agent2 as A
    rnd = random.Random(4)
    k.render_setup(samples=20, style="anime", exposure=0.2)
    k.world_sky(zenith=(0.05, 0.06, 0.08), horizon=(0.22, 0.2, 0.18), ground=(0.08, 0.04, 0.03), strength=1.0)
    k.ground(size=400, c1=(0.22, 0.07, 0.04), c2=(0.38, 0.2, 0.1), scale=0.5, bump=0.5)
    # slate storm ceiling
    sm = k.mat_noise("storm_m", (0.06, 0.065, 0.08), (0.2, 0.2, 0.22), scale=1.2, rough=1.0, bump=0.2)
    k.tag(A.cloud_bank((0, 50, 27), (80, 8, 8), n=34, r=(10, 18), m=sm, seed=2, name="storm", disp=4), "storm_sky")
    # ochre dust clouds rolling across the field behind and beside the chariot
    dm = k.mat_noise("dust_m", (0.45, 0.28, 0.13), (0.7, 0.5, 0.28), scale=1.5, rough=1.0, bump=0.2)
    k.tag(A.cloud_bank((-2, 12, 2.5), (14, 3, 2), n=20, r=(2, 4), m=dm, seed=5, name="dust_far", disp=1.0), "dust")
    k.tag(A.cloud_bank((-5, -1, 0.6), (2.5, 2, 0.5), n=8, r=(0.8, 1.6), m=dm, seed=6, name="dust_near", disp=0.4), "dust")
    # chariot rolling toward +X, horses ahead
    ch = k.kit("krk_arjuna_chariot", (0, 0, 0), 90, 1.0)
    k.tag(ch, "chariot")
    k.tag(k.kit("krk_horse_team", (0, 0, 0), 90, 1.0), "chariot")
    # Arjuna (rigged) still at the rear of the deck; Krishna (kit figure re-skinned yellow/teal) at the reins
    k.hero("arjuna", (-0.75, -0.5, 1.07), face=-30, pose_name="stand", scale=1.15)
    kr = k.kit("krk_pandava_archer", (0.05, -0.2, 1.07), 90, 1.05, m=k.mat("krishna_m", (0.85, 0.6, 0.08), 0.5))
    k.tag(kr, "krishna")
    # battlefield fires and silhouette soldiers fighting in the haze
    for i in range(9):
        x, y = rnd.uniform(-30, 25), rnd.uniform(12, 40)
        for o in A.flame_ribbon(A.jitter([(x, y, 0.2 * j) for j in range(8)], 0.25, seed=i, axis=(1, 0, 0)),
                                rnd.uniform(1.0, 2.0), name=f"fire{i}", up=(0, 1, 0)):
            k.tag(o, "fire")
        k.light("POINT", (x, y - 1, 1.5), color=(1.0, 0.5, 0.15), energy=8000, size=1.5)
    k.soldier_line(-30, 20, 18, 14, kind="krk_kaurava_soldier", m=k.silhouette_mat(), seed=3, face=180, jitter=2.0)
    # wind: dust streaks and embers blown across the frame
    k.tag(A.speed_lines((-2, -2, 3), n=60, spread=(9, 3), length=(2, 6), dirn=(-1, 0, 0.08), color=(1.0, 0.75, 0.45), strength=2.5, seed=1), "wind")
    k.tag(A.embers((0, 2, 3), (14, 6, 3), n=260, color=(1.0, 0.45, 0.1), strength=20, seed=7, streak=0.35, dirn=(-1, 0, 0.2)), "fire")
    # light: cool slate key from above, warm amber up-light from the fires, bronze rim
    k.sun(azimuth=200, elevation=35, color=(0.6, 0.65, 0.75), strength=1.5)
    k.light("AREA", (2, -6, 0.5), color=(1.0, 0.55, 0.2), energy=1500, size=4, target=(0, 0, 2.5))
    k.light("AREA", (-3, 6, 5), color=(1.0, 0.65, 0.3), energy=3000, size=3, target=(0, 0, 2.5))
    k.camera((2.2, -7.5, 1.6), (-0.4, 0.0, 2.3), lens=45)
    k.post(mist=(30, 150, (0.3, 0.27, 0.24), 0.35), bloom=0.5, posterize=10, ink=0.9, saturation=1.1, contrast=12, vignette=0.35)
