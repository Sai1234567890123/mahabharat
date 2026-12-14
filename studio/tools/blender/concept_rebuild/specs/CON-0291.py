"""CON-0291 Single-shaft twilight ray isolation (Yudhishthira / Krishna amidst Kurukshetra dust, or Ganesha devotee
crowd): low-angle upward tilt from inside a magenta-gulal-drenched crowd looking up at a towering stone idol/hero
against a deep monsoon slate-indigo dusk sky pierced by one pinpoint golden ray hitting only the face and crown."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Twilight Dusk Crowd: Single Pinpoint Golden Ray on Towering Idol"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Towering sculpted monument/idol rising against the monsoon dusk sky", src="original_shot_description / lighting_plan", tags=["monument"], min=0.07, where="upper_half"),
    dict(item="Dense devotee crowd in the lower third looking upward", src="original_shot_description", tags=["crowd"], min=0.10, where="bottom"),
    dict(item="Dense magenta and rose gulal powder clouds in the foreground", src="lighting_plan / style", tags=["gulal"], min=0.02, where="lower_third"),
    dict(item="Single narrow golden light shaft isolating the idol's face and crown", src="story_purpose / lighting_plan", tags=["ray"], min=0.008),
    dict(item="Ground-level low-angle upward tilt from inside the crowd", src="camera_plan", cam=dict(z_max=1.5, pitch_min=10)),
    dict(item="Deep monsoon slate-indigo dusk sky vs. vivid magenta gulal powder and single pinpoint golden brow highlight", src="lighting_plan", visual=True),
]
VISUAL = {5: "partial: deep blue dusk sky against vivid magenta gulal reads, but the golden ray lands as a broad overexposed yellow patch on the idol's head, not a pinpoint brow highlight; the sky is royal blue more than monsoon slate"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(291)
    k.render_setup(samples=20, style="photoreal", exposure=0.1)
    k.world_sky(zenith=(0.035, 0.055, 0.14), horizon=(0.12, 0.16, 0.28), ground=(0.02, 0.025, 0.05), strength=1.15)
    k.sun(azimuth=155, elevation=18, color=(0.3, 0.45, 0.78), strength=1.2, angle=25)
    k.ground(size=200, c1=(0.04, 0.04, 0.06), c2=(0.09, 0.08, 0.11), scale=0.5, bump=0.4)
    # towering sculpted idol/monument on a stepped plinth
    stone_m = k.mat_noise("idol_stone", (0.28, 0.22, 0.16), (0.55, 0.42, 0.26), scale=1.8, rough=0.45, bump=0.4)
    plinth = k.box("idol_plinth", (7.0, 6.0, 2.2), (0, 13.0, 1.1), k.mat("plinth_slate", (0.08, 0.08, 0.1), rough=0.8))
    idol = k.guardian_statue((0.0, 13.0, 2.2), h=13.5, m=stone_m, face=0.0, weapon="gada", name="towering_idol")
    for o in (plinth, idol):
        k.tag(o, "monument")
    # dense crowd in the lower third looking up
    crowd_m = k.mat_noise("devotee_cloth", (0.12, 0.06, 0.12), (0.32, 0.12, 0.24), scale=4.0, rough=0.85)
    cr = []
    for row, y in enumerate((1.5, 3.2, 5.0, 7.2, 9.5)):
        cr += k.soldier_line(-4.8, 4.8, y, 8 + row * 2, "krk_pandava_archer" if row % 2 == 0 else "krk_kaurava_soldier",
                             m=crowd_m, seed=291 + row, face=180, tag_name="crowd")
    # saffron flags scattered in the crowd
    saff_m = k.mat("fest_saffron", (0.95, 0.45, 0.04), rough=0.6)
    for i, (fx, fy) in enumerate([(-3.2, 4.5), (3.4, 5.2), (-2.0, 8.0)]):
        cr.append(a4.drape(k, fx, fx + 0.9, 3.6, 0.7, fy, saff_m, folds=3, depth=0.06, name=f"fest_flag{i}"))
    for o in cr:
        k.tag(o, "crowd")
    # magenta / rose gulal powder clouds in the foreground lower third
    gulal_m = k.glow_falloff("magenta_gulal", (0.95, 0.12, 0.55), 1.8, 1.5)
    gulal_r = k.glow_falloff("rose_gulal", (1.0, 0.32, 0.65), 1.4, 1.6)
    guls = []
    for i in range(10):
        gx = rnd.uniform(-3.8, 3.8)
        gy = rnd.uniform(0.2, 4.5)
        gz = rnd.uniform(0.6, 1.8)
        g = k.disc(f"gulal{i}", rnd.uniform(0.9, 1.8), (gx, gy, gz), gulal_m if i % 2 == 0 else gulal_r, rot=(90, 0, 0), seg=24)
        g.visible_shadow = False
        guls.append(g)
    guls.append(k.motes((0, 2.5, 1.2), (3.5, 2.5, 0.9), n=240, r=(0.01, 0.03), color=(1.0, 0.2, 0.62), strength=5.0, seed=291))
    for o in guls:
        k.tag(o, "gulal")
    # single narrow golden ray isolating ONLY the idol's face and crown
    face_pt = (0.0, 12.2, 13.0)
    ray = k.light_rays((-8.5, 8.0, 22.0), face_pt, n=3, length=15, spread=3.5, width=(0.35, 1.1),
                       color=(1.0, 0.78, 0.32), strength=2.6, seed=9)
    for o in ray:
        k.tag(o, "ray")
    k.light("SPOT", (-7.5, 7.5, 20.5), color=(1.0, 0.76, 0.28), energy=32000, size=0.4, target=face_pt, spot=16, blend=0.4)
    k.light("AREA", (0.0, 1.5, 3.2), color=(0.95, 0.2, 0.58), energy=140, size=4.0, target=(0, 3.5, 1.0))
    k.camera((0.0, -2.5, 1.25), (0.0, 13.0, 7.2), lens=26)
    k.post(mist=(10, 75, (0.08, 0.11, 0.22), 0.5), bloom=0.45, bloom_threshold=1.1, vignette=0.35, contrast=10, saturation=1.18)
