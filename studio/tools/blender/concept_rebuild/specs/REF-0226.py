"""REF-0226 Kurukshetra sunset mercy beat (reel rebuild, original scene): heroic low-angle 9:16 frame of Arjuna standing on
a golden ratha with spoked wheels and a crimson war banner, bow drawn against a giant low setting sun, a blinding golden
starburst arrow streaking toward a broken Kaurava chariot and felled banner; warm amber rim light, indigo/umber shadows,
drifting embers; cel-shaded (anime posterize + ink)."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Sunset Starburst Arrow over the Golden Ratha"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna drawing his bow, heroic silhouette", src="mahabharata_application / camera_angle", tags=["arjuna"], min=0.03),
    dict(item="Ornate golden ratha with spoked wheels", src="blender_tasks / start_beats", tags=["ratha"], min=0.06),
    dict(item="Crimson war banner", src="blender_tasks / palette", tags=["banner"], min=0.005),
    dict(item="Giant low setting sun", src="camera_angle / lighting", tags=["sun"], min=0.04),
    dict(item="Blinding golden starburst arrow streak", src="middle_beats / vfx_elements", tags=["starburst"], min=0.004),
    dict(item="Shattered enemy chariot and felled banner on the battlefield", src="middle_beats", tags=["wreck"], min=0.01),
    dict(item="Heroic low angle", src="camera_angle", cam=dict(z_max=1.5, pitch_min=0)),
    dict(item="Golden-hour backlight with warm rim outlines and deep indigo/crimson-brown shadows, embers", src="lighting / vfx", visual=True),
    dict(item="Sunset amber, burnished gold, crimson banner, burnt umber shadows; cel-shaded", src="palette / art_style", visual=True),
]
VISUAL = {7: "partial: preview 4 (camera pulled back 3 m) shows the giant low orange sun on the horizon behind the ratha with warm backlight and umber shadows, but the chariot body covers most of the sun and Arjuna is a small dark figure on top (0.016 < 0.03), not a clear rim-lit silhouette against the disc",
          8: "partial: amber, burnished gold wheels, crimson banners and umber shadows with posterized cel look; the flat banner plane reads as a hard red rectangle, sky is dusty pink, no ink outlines. NOT DONE (gate fail): raise Arjuna / lower the chariot in frame so he stands against the sun"}
CAM = (2.4, -3.6, 0.9)   # fix pass: 2 m nearer Arjuna (he read 0.016 from 5.6 m back)


def build(k):
    import _agent3
    rnd = random.Random(2)
    k.render_setup(samples=20, style="anime", exposure=0.1)
    k.world_sky(zenith=(0.12, 0.08, 0.25), horizon=(1.0, 0.45, 0.12), ground=(0.2, 0.1, 0.05), strength=1.1)
    k.sun(azimuth=174, elevation=9, color=(1.0, 0.55, 0.2), strength=5.0, angle=2)
    # giant low sun sitting on the horizon directly behind Arjuna (bottom edge sunk below the plain)
    k.tag(k.sphere("sunset_sun", 18, (-10.5, 90, 21), k.emission("sun_m", (1.0, 0.62, 0.2), 8), seg=48), "sun")
    k.tag(k.sphere("sun_glow", 26, (-10.5, 93, 21), k.glow_falloff("sun_glow_m", (1.0, 0.45, 0.1), 3, 2), seg=48), "sun")
    k.ground(size=400, c1=(0.25, 0.13, 0.06), c2=(0.42, 0.24, 0.1), scale=0.5)
    k.mountains((0, 140, 0), 300, 18, m=k.mat("far_hills", (0.25, 0.1, 0.12), 0.9), seed=3)
    gold = k.mat("gold", (1.0, 0.68, 0.2), 0.3, metal=1.0)
    R = [k.kit("krk_rank_chariot", (0, 2, 0), face=-90, scale=1.3, m=gold)]
    for o in R:
        k.tag(o, "ratha")
    red = k.mat("banner_red", (0.75, 0.04, 0.04), 0.6, emit=(0.9, 0.08, 0.05), emit_strength=1.5)
    k.tag(k.cyl("banner_pole", 0.06, 7.0, (-1.2, 2.6, 3.5), gold, seg=8), "ratha")
    k.tag(k.plane("banner", 2.2, 1.3, (-0.1, 2.4, 6.3), red, rot=(90, 0, -30)), "banner")
    k.hero("arjuna", (1.56, 2.0, 3.12), face=-80, pose_name="bow_full_draw", scale=1.55)
    _agent3.no_hero_subsurf()
    # starburst arrow streak toward the enemy chariot
    burst = k.emission("burst", (1.0, 0.85, 0.4), 30)
    S = [_agent3.streak(k, "arrow_streak", [(0.6, 2.4, 5.0), (-1.6, 8.0, 3.4), (-3.0, 13, 1.4)], [0.03, 0.18, 0.4], burst, CAM),
         k.halo((-3.0, 13, 1.4), 1.8, color=(1.0, 0.85, 0.4), strength=20, face_to=CAM, rays=12, name="starburst")]
    for o in S:
        k.tag(o, "starburst")
    W = [k.kit("krk_chariot_wreck", (-3.7, 14, 0), face=30, scale=2.6)]
    W.append(k.plane("fallen_banner", 1.6, 0.9, (-1.7, 12.5, 0.3), red, rot=(10, 0, 40)))
    W.append(k.cyl("broken_pole", 0.05, 3.5, (-2.3, 13.0, 0.5), gold, seg=8, rot=(0, 75, 20)))
    for o in W:
        k.tag(o, "wreck")
    k.soldier_line(-20, 20, 55, 30, kind="krk_kaurava_soldier", m=k.silhouette_mat("sil", (0.06, 0.02, 0.03)), seed=4, tag_name="army")
    k.motes((0, 15, 3), (10, 12, 4), n=150, r=(0.02, 0.05), color=(1.0, 0.55, 0.15), strength=10, seed=5, name="embers")
    # nearer, slightly longer lens on Arjuna; sun raised 5 m so his legs sit against the disc
    k.camera(CAM, (1.8, 2.4, 2.5), lens=32)
    k.post(mist=(30, 80, (0.9, 0.45, 0.2), 0.4), bloom=0.8, bloom_threshold=0.85, posterize=9, ink=0.8, vignette=0.3,
           saturation=1.15, contrast=8)
