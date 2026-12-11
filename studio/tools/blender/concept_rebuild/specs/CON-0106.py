"""CON-0106 S1E01 The Scribe: oil-on-linen Himalayan torrent at Badarikashrama. Low monumental view of a blazing white
cascade falling between brooding slate cliffs, lit by a top-down heavenly shaft; churning foam and a radiant mist column;
a lone ascetic Arjuna on a boulder in the torrent for scale; heavy painterly brushwork."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Badarikashrama Torrent: Oil-on-Linen Chiaroscuro"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Radiant white cascading river / waterfall", src="lighting_plan / atmosphere", tags=["torrent"], min=0.08),
    dict(item="Brooding slate Himalayan rock walls and peaks", src="lighting_plan / atmosphere", tags=["mountains"], min=0.25),
    dict(item="Top-down heavenly light shaft and radiant mist column", src="lighting / vfx_elements", tags=["light_shaft"], min=0.02),
    dict(item="Figure in the environment (Arjuna on a boulder)", src="original_shot_description / hero_focus", tags=["arjuna"], min=0.01),
    dict(item="Storm clouds over the peaks", src="atmosphere / vfx_elements", tags=["clouds"], min=0.02),
    dict(item="Low-angle monumental full-canvas perspective", src="camera_angle", cam=dict(z_max=3.0, pitch_min=4)),
    dict(item="Chiaroscuro: deep mountain shadow vs golden-white river light; slate, umber, ivory, ochre-gold", src="lighting_plan palette", visual=True),
    dict(item="Thick oil-on-linen impasto brushwork, timeless sacred grandeur", src="art_style", visual=True),
]
VISUAL = {6: "partial: slate cliffs vs a blazing white cascade under a top shaft reads as chiaroscuro, but the river and foreground boulder are too flat-white and the banks read as tan slabs; little ochre-gold", 7: "partial: kuwahara gives a brushy look on the cliffs, but no real impasto spray or churning foam; cliff walls and peaks stay blocky"}


def build(k):
    import _agent2 as A
    k.render_setup(samples=20, style="painterly", exposure=0.2)
    k.world_sky(zenith=(0.08, 0.1, 0.14), horizon=(0.4, 0.38, 0.34), ground=(0.05, 0.05, 0.05), strength=0.6)
    rock = k.mat_noise("rock_m", (0.04, 0.045, 0.06), (0.16, 0.16, 0.18), scale=1.2, bump=0.8)
    umber = k.mat_noise("umber_m", (0.03, 0.02, 0.012), (0.12, 0.07, 0.04), scale=2.0, bump=0.7)
    # gorge: two sheer cliff walls converging on a high cascade, peaks behind
    M = [A.cliff_wall((-38, 75, 25), (30, 40, 70), rock, seed=1, name="cliffL", strength=9, noise=12),
         A.cliff_wall((38, 75, 25), (30, 40, 70), rock, seed=2, name="cliffR", strength=9, noise=12)]
    M[0].rotation_euler = (0, 0, 0.25); M[1].rotation_euler = (0, 0, -0.25)
    M.append(k.mountains((0, 140, 0), 220, 110, depth=15, m=rock, seed=3, peaks=6))
    for o in M:
        k.tag(o, "mountains")
    # the torrent: a tall falling sheet of foam plus a churning river toward camera
    foam = k.mat_noise("foam_m", (0.75, 0.78, 0.8), (1.0, 1.0, 0.97), scale=6, rough=0.4, bump=1.0)
    fall = k.box("fall", (16, 2, 56), (0, 92, 28), foam)
    k.displace(fall, 1.2, 2.0, 4)
    river = k.box("river", (20, 95, 1.0), (0, 45, -0.3), foam)
    k.displace(river, 0.6, 1.2, 5)
    T = [fall, river]
    for i in range(10):
        T.append(k.sphere(f"spray{i}", 2.5 + i * 0.25, (-6 + i * 1.3, 88 - i * 6, 1.5), foam, seg=14, scale=(1.4, 1, 0.6)))
    for o in T:
        k.tag(o, "torrent")
    bank = k.box("bankL", (30, 70, 3), (-22, 35, -0.5), umber); k.displace(bank, 2.5, 3, 6)
    bank2 = k.box("bankR", (30, 70, 3), (22, 35, -0.5), umber); k.displace(bank2, 2.5, 3, 7)
    # mist column and top-down heavenly shaft
    k.tag(k.sphere("mist", 14, (0, 86, 12), k.glow_falloff("mist_m", (1.0, 0.95, 0.85), 2.0, 2.0), seg=24, scale=(0.7, 0.5, 1.4)), "light_shaft")
    for o in k.light_rays((4, 70, 120), (0, 60, 0), n=7, length=125, spread=4, width=(2, 7), color=(1.0, 0.9, 0.7), strength=1.6, seed=2):
        k.tag(o, "light_shaft")
    k.sun(azimuth=170, elevation=72, color=(1.0, 0.88, 0.65), strength=4.5, angle=3)
    k.light("SPOT", (0, 55, 110), color=(1.0, 0.92, 0.75), energy=1.5e6, size=4, target=(0, 55, 0), spot=22)
    # storm clouds over the peaks
    cm = k.mat_noise("cloud_m", (0.12, 0.13, 0.17), (0.35, 0.36, 0.4), scale=1.5, rough=1.0)
    k.tag(A.cloud_bank((0, 150, 105), (120, 15, 15), n=18, r=(16, 28), m=cm, seed=8, name="stormclouds", disp=5), "clouds")
    # lone ascetic on a boulder mid-torrent, rim-lit by the shaft
    bo = k.sphere("boulder", 1.0, (1.4, 2.0, 0.1), rock, seg=16, scale=(1.3, 1.1, 0.7)); k.displace(bo, 0.25, 0.8, 9)
    k.hero("arjuna", (1.4, 2.0, 0.75), face=200, pose_name="mudra")
    k.light("AREA", (1.4, 7, 6), color=(1.0, 0.85, 0.6), energy=3000, size=2, target=(1.4, 2.0, 1.6))
    k.light("AREA", (-3, -2, 3), color=(0.9, 0.6, 0.35), energy=400, size=3, target=(1.4, 2.0, 1.6))
    k.light("AREA", (0, 20, 60), color=(0.5, 0.6, 0.8), energy=6e4, size=40, target=(0, 70, 20))
    k.camera((-1.0, -6, 1.0), (0, 60, 14), lens=26)
    k.post(mist=(30, 150, (0.55, 0.55, 0.55), 0.35), bloom=0.5, kuwahara=8, saturation=0.9, contrast=14, vignette=0.4,
           grain=0.04)
