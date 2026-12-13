"""CON-0100 EP01 "Arjuna vs Karna" (REF-0218): medium-wide side tracking shot of Karna's chariot at full gallop across
the ochre Kurukshetra steppe, suspension beat of the team, hoof dust plumes, crisp late-afternoon sun with long shadows.
The reel is a snow hunt; the concept text (steppe ochre, late afternoon) wins on palette."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Side-Tracking Gallop Release Beat"
TARGET_CELL = (1, 2)
CHECKLIST = [
    dict(item="Galloping war-horse team in side profile (suspension beat)", src="description / assets (war_horse_rig)",
         tags=["horses"], min=0.08),
    dict(item="Karna's chariot with charioteer and archer", src="assets (krk_chariot_rig, gandiva_bow_asset)", tags=["chariot"],
         min=0.05),
    dict(item="Hoof and wheel dust plumes", src="vfx (battlefield_dust_sim)", tags=["dust"], min=0.02),
    dict(item="Ochre steppe ground with long cast shadows", src="lighting / palette", tags=["ground"], min=0.2),
    dict(item="Lateral tracking camera at medium-wide, side-on", src="camera", cam=dict(lens_min=30, lens_max=60, pitch_min=-10,
                                                                                    pitch_max=8)),
    dict(item="Crisp natural late-afternoon sunlight, long shadows", src="lighting", visual=True),
    dict(item="Earthy steppe ochre / sunlit sand / leather brown / pale sky blue", src="palette", visual=True),
]
VISUAL = {}


def build(k):
    import bpy
    import random
    import horse_gaits
    import karna_chariot
    rnd = random.Random(100)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    ch, shalya, team, karna, bow = karna_chariot.build(rigged=True, reins_on=True, coat="dun", with_bow=True)
    for i, n in enumerate(team["rigs"]):
        horse_gaits.pose(bpy.data.objects[n], "gallop", 0.6, phase=0.05 * i)
        k.tag(bpy.data.objects[n], "horses")
    k.tag(ch, "chariot")
    k.tag(shalya.rig, "chariot")
    if karna is not None:
        k.tag(karna.rig, "chariot")
    if bow:
        k.tag(bow.obj, "chariot")

    k.world_sky(zenith=(0.3, 0.5, 0.85), horizon=(0.8, 0.82, 0.82), ground=(0.5, 0.4, 0.25), strength=1.0)
    k.sun(azimuth=125, elevation=16, color=(1.0, 0.82, 0.6), strength=4.5, angle=0.8)
    k.ground(c1=(0.55, 0.4, 0.22), c2=(0.7, 0.55, 0.33), scale=0.4, bump=0.5)
    tuft = k.mat_noise("tuft", (0.45, 0.38, 0.18), (0.6, 0.5, 0.25), scale=2)
    k.grass((8, -4), (5, 9), n=2500, h=(0.15, 0.45), m=tuft, seed=3, name="tufts")
    hm = k.mat("far_hills", (0.55, 0.5, 0.45), rough=1.0)
    hills = [k.cyl(f"hill{i}", rnd.uniform(25, 45), rnd.uniform(6, 14), (-170 + rnd.uniform(-20, 20), -120 + 30 * i, 0), hm, seg=7,
                   r2=2.0, smooth=False) for i in range(9)]
    k.displace(k.join(hills, "hills"), 0.8, 6.0, 2)

    dust = k.dust_kick((0.2, -2.5, 0.5), (1.6, 5.0, 0.5), n=26, color=(0.78, 0.62, 0.42), density=1.0, seed=4)
    for o in dust:
        k.tag(o, "dust")
    dust2 = k.dust_kick((0.0, 3.0, 0.8), (1.5, 2.5, 0.8), n=14, color=(0.8, 0.65, 0.45), density=0.7, seed=5)
    for o in dust2:
        k.tag(o, "dust")

    k.camera((15.5, -3.2, 1.5), (0, -3.2, 1.6), lens=40)
    k.post(mist=(30, 200, (0.85, 0.78, 0.65), 0.3), bloom=0.3, vignette=0.25, contrast=8, saturation=1.05)
