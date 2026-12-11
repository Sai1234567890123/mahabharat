"""CON-0009 Drona Emerging Through Chariot Dust (Kurukshetra). Reel REF-0003 (painting time-lapse): TARGET_CELL is
the finished painting's centre: a towering dark figure mass against a golden backlit aura in umber smoke. Rebuilt as a
low tilted wide on the commander's chariot bursting out of a golden dust wall, sun behind it, foot soldiers in shadow.
Karna's dressed chariot rig stands in for the commander's (no Drona rig in the kit)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Drona Emerging Through Chariot Dust"
TARGET_CELL = (3, 4)
CHECKLIST = [
    dict(item="Backlit commander on his chariot towering centre-frame", src="description / assets", tags=["commander", "chariot"],
         min=0.05),
    dict(item="Horse team surging out of the dust", src="assets (chariot rig)", tags=["horses"], min=0.03),
    dict(item="Foot soldiers watching in shadow, hands raised", src="description / animation", tags=["soldiers"], min=0.03),
    dict(item="Layered golden-ochre dust cards swirling around the chariot", src="vfx", tags=["dust"], min=0.1),
    dict(item="Strong rear-sun god-rays", src="lighting", tags=["rays"], min=0.01),
    dict(item="Low slightly tilted hero wide", src="camera", cam=dict(z_max=1.0, pitch_min=4, lens_max=28)),
    dict(item="Chiaroscuro: dark silhouettes vs golden-amber aura in umber mist", src="style lighting / palette", visual=True),
    dict(item="Painterly concept-art finish", src="style", visual=True),
]
VISUAL = {}


def build(k):
    import bpy
    import random
    import horse_gaits, karna_chariot
    from mathutils import Vector
    import _agent1 as A
    k.render_setup(samples=20, style="painterly", exposure=-0.2)
    ch, shalya, team, karna, bow = karna_chariot.build(rigged=True, reins_on=True, coat="dun", with_bow=True)
    k.tag(ch, "chariot")
    k.tag(shalya.rig, "chariot")
    for i, n in enumerate(team["rigs"]):
        horse_gaits.pose(bpy.data.objects[n], "gallop", 0.3, phase=0.07 * i)
        k.tag(bpy.data.objects[n], "horses")
    k.tag(karna.rig, "commander")
    if bow:
        k.tag(bow.obj, "commander")
    # sky: umber smoke, sun low behind the chariot slightly right
    sdir = Vector((-0.2, 1.0, 0.3)).normalized()
    k.world_sky(zenith=(0.12, 0.07, 0.035), horizon=(0.75, 0.48, 0.2), ground=(0.2, 0.13, 0.07), strength=0.7,
                sun_dir=sdir, sun_color=(1.0, 0.72, 0.32), sun_glow=10.0, glow_size=0.06)
    k.sun(azimuth=150, elevation=18, color=(1.0, 0.7, 0.35), strength=6.0)
    k.light("AREA", (0, -16, 4), color=(0.5, 0.32, 0.18), energy=900, size=10, target=(0, 0, 2))   # dim umber fill
    k.ground(c1=(0.28, 0.18, 0.09), c2=(0.42, 0.28, 0.14), scale=0.8)
    # golden dust: wall behind + kicks around the wheels and team
    dust = k.dust_kick((0, 8, 2.5), (10, 2, 2.5), n=30, color=(0.85, 0.6, 0.3), density=0.5, seed=2)
    dust += k.dust_kick((0, 3.5, 0.6), (4, 1.5, 0.5), n=14, color=(0.75, 0.52, 0.28), density=0.7, seed=3)
    dust += k.cloud_blobs((0, 16, 4), (22, 3, 4), 40, r=(1.5, 3.5), color=(0.7, 0.45, 0.2), density=0.3, seed=4, name="dustwall")
    for o in dust:
        k.tag(o, "dust")
    rays = k.light_rays((5, 40, 16), (0, -10, 1), n=12, length=55, spread=10, width=(0.6, 3.0), color=(1, 0.72, 0.35),
                        strength=0.6, seed=6, name="rays")
    for o in rays:
        k.tag(o, "rays")
    k.tag(k.motes((0, -4, 2), (8, 6, 3), n=200, r=(0.01, 0.03), color=(1, 0.75, 0.35), strength=8, seed=7), "dust")
    # foot soldiers in shadow, flanking the near ground, faced toward the chariot, arms raised in awe
    sil = k.silhouette_mat("shadow_sil", (0.03, 0.02, 0.014))
    rnd = random.Random(9)
    for i in range(14):
        side = -1 if i % 2 == 0 else 1
        x = side * rnd.uniform(3.6, 8.0)
        y = -6.5 + rnd.uniform(0, 6)
        f = A.raised_hands_figure(k, (x, y, 0), sil, face=180 + rnd.uniform(-25, 25), h=rnd.uniform(1.7, 1.85), seed=i,
                                  name=f"foot{i}")
        k.tag(f, "soldiers")
    k.soldier_line(-9, -5, -5.0, 4, kind="krk_kaurava_soldier", m=sil, seed=2, face=170, tag_name="soldiers")
    k.soldier_line(5, 9, -5.5, 4, kind="krk_kaurava_soldier", m=sil, seed=3, face=190, tag_name="soldiers")
    k.camera((6.0, -9.5, 0.45), (-0.3, -0.5, 2.9), lens=24, roll=-5)
    k.post(mist=(10, 50, (0.62, 0.4, 0.18), 0.45), bloom=0.7, bloom_threshold=0.85, kuwahara=5, vignette=0.4,
           tint=(1.0, 0.75, 0.45, 0.2), contrast=8)
