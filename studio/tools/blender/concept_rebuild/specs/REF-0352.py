"""REF-0352 rebuilt as an original Kurukshetra Vyuha standoff (9:16, painterly anime): a locked, slightly low wide
frame looking into a luminous central vanishing point of golden dust. Dark charcoal-brown foreground blockers frame
the edges, Arjuna stands rim-lit in the midground with his bow, two army lines (Pandava right, Kaurava left) face
each other across sunlit terracotta dust under a burnt-sienna sky, crimson and violet banners, and a golden
diagonal astra slash cuts the sky. Clean FG/MG/BG separation, no overlapping limb tangents."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Kurukshetra Vyuha standoff into the golden central dust"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Midground hero (Arjuna) reading cleanly against the bright centre", src="mahabharata_application / middle_beats",
         tags=["arjuna"], min=0.02),
    dict(item="Two sunlit army groups facing off across the field", src="description / end_beats", tags=["armies"], min=0.03),
    dict(item="Dark foreground blocker silhouettes vignetting the edges", src="end_beats / lighting", tags=["blockers"], min=0.06),
    dict(item="Golden diagonal energy slash beam", src="start_beats / vfx_elements", tags=["beam"], min=0.01),
    dict(item="Glowing central horizon dust haze", src="end_beats / vfx_elements", tags=["haze"], min=0.03),
    dict(item="Slight low-to-eye-level wide staging", src="camera_angle / shot_scale", cam=dict(z_max=2.0, pitch_min=-3, lens_max=40)),
    dict(item="Strong golden central backlight with crisp rim separation", src="lighting", visual=True),
    dict(item="Terracotta/ochre dust, burnt sienna sky, gold centre, charcoal-brown silhouettes, crimson/violet accents",
         src="palette / art_style", visual=True),
]
VISUAL = {6: "pass: low golden sun glow dead centre on the horizon backlights both army lines and Arjuna, who reads with a warm rim against the bright dust; foreground blockers go to deep silhouette",
          7: "partial: terracotta dust, burnt-sienna-to-gold sky, charcoal-brown blockers and crimson/violet banners all read; the floor is a little too saturated orange and the central haze shows as a soft dome rather than drifting dust; Arjuna's bow is lost against his body"}


def build(k):
    rnd = random.Random(352)
    k.render_setup(samples=16, style="anime", exposure=0.3)
    cam = (0.0, -16.0, 1.5)
    k.world_sky(zenith=(0.28, 0.08, 0.04), horizon=(1.0, 0.7, 0.3), ground=(0.4, 0.2, 0.1), strength=1.3,
                sun_dir=(0, 1, 0.06), sun_color=(1.0, 0.8, 0.4), sun_glow=2.5, glow_size=0.012)
    k.sun(azimuth=180, elevation=8, color=(1.0, 0.72, 0.38), strength=4.0, angle=3)
    k.ground(size=600, c1=(0.26, 0.13, 0.07), c2=(0.42, 0.24, 0.12), scale=0.3, bump=0.3)
    # glowing central dust haze on the horizon (see-through glows, own tag)
    hz = []
    for i, (x, z, r) in enumerate(((0, 4, 14), (-14, 2, 10), (14, 2, 10), (0, 1, 22))):
        hz.append(k.sphere(f"haze{i}", r, (x, 80 + i * 6, z), k.glow_falloff(f"haze_m{i}", (1.0, 0.72, 0.32), 0.9, 2.2),
                           seg=24, scale=(1.6, 0.6, 0.3)))
    for o in hz:
        o.visible_shadow = False
        k.tag(o, "haze")
    # two army lines facing each other across the centre, rim-lit by the backlight
    ar = []
    ar += k.soldier_line(-9, -1.6, 14, 8, kind="krk_kaurava_soldier", seed=1, face=-60, tag_name="armies")
    ar += k.soldier_line(-11, -2.5, 19, 8, kind="krk_kaurava_soldier_b", seed=2, face=-60, tag_name="armies")
    ar += k.soldier_line(1.6, 9, 14, 8, kind="krk_pandava_archer", seed=3, face=60, tag_name="armies")
    ar += k.soldier_line(2.5, 11, 19, 8, kind="krk_pandava_archer_b", seed=4, face=60, tag_name="armies")
    for x, f in ((-6, -70), (6, 70)):
        c = k.kit("krk_rank_chariot" if x > 0 else "krk_rank_chariot_red", (x, 26, 0), face=f)
        k.tag(c, "armies")
    # crimson and violet banners on tall poles in both lines
    pole = k.mat("pole", (0.08, 0.05, 0.03), 0.8)
    for i, (x, y, c) in enumerate(((-5, 16, (0.6, 0.03, 0.04)), (-2.6, 21, (0.3, 0.05, 0.4)), (2.6, 21, (0.65, 0.04, 0.05)),
                                   (5, 16, (0.32, 0.06, 0.45)))):
        k.tag(k.cyl(f"bpole{i}", 0.06, 6.5, (x, y, 0), pole, seg=8), "armies")
        k.tag(k.box(f"banner{i}", (1.4, 0.04, 1.0), (x + 0.7 * (1 if x > 0 else -1), y, 5.8), k.mat(f"ban{i}", c, 0.8)), "armies")
    # midground hero: Arjuna with his bow, standing clear of every other shape (no tangents)
    a = k.hero("arjuna", (0.35, -8.5, 0), face=-15, pose_name="stand", tag_name="arjuna")
    bw = k.bow((1.0, -8.6, 0.25), h=1.75, m=k.mat("bow_m", (0.25, 0.12, 0.05), 0.5), rot=(0, -90, 0), name="arjuna_bow")
    k.tag(bw, "arjuna")
    # dark foreground blockers at both edges (charcoal-brown silhouettes, close to camera)
    sil = k.silhouette_mat("fg_sil", (0.03, 0.018, 0.012))
    bl = [k.kit("krk_kaurava_soldier", (-1.25, -12.2, 0), face=30, scale=1.1, m=sil),
          k.kit("krk_pandava_archer", (1.35, -12.0, 0), face=-30, scale=1.1, m=sil),
          k.kit("krk_kaurava_cavalry", (-2.6, -9.0, 0), face=20, m=sil)]
    rock = k.mat("fg_rock", (0.03, 0.018, 0.012), 1.0)
    for i, (x, y, s) in enumerate(((-1.4, -13.2, 0.9), (1.5, -13.4, 0.8))):
        o = k.sphere(f"fg_rock{i}", 1.0, (x, y, 0), rock, seg=20, scale=(s * 1.4, s, s * 0.8))
        bl.append(o)
    bl.append(k.cyl("fg_spear", 0.04, 6.0, (1.0, -12.4, 0), rock, seg=6, rot=(0, -14, 0)))
    for o in bl:
        k.tag(o, "blockers")
    # golden diagonal astra slash cutting the sky, upper left to lower right
    beam = []
    beam.append(k.ribbon("beam_core", [(-9, 30, 19), (-1, 30, 13), (9, 30, 6)], [0.25, 0.45, 0.1],
                         k.emission("beam_core_m", (1.0, 0.92, 0.6), 2.6), up=(0, 1, 0)))
    beam.append(k.ribbon("beam_glow", [(-9, 30.5, 19), (-1, 30.5, 13), (9, 30.5, 6)], [0.9, 1.6, 0.4],
                         k.glow_falloff("beam_glow_m", (1.0, 0.7, 0.2), 1.4, 1.2), up=(0, 1, 0)))
    for o in beam:
        o.visible_shadow = False
        k.tag(o, "beam")
    # warm front fill so the hero's face side is not pitch black
    k.light("AREA", (-4, -12, 5), color=(1.0, 0.55, 0.3), energy=600, size=6, target=(0.3, -8.5, 1.2))
    k.camera(cam, (0, 40, 4.2), lens=32)
    k.post(mist=(15, 80, (1.0, 0.68, 0.35), 0.4), posterize=10, ink=0.8, bloom=0.5, bloom_threshold=1.2, kuwahara=3,
           vignette=0.35, saturation=1.15, contrast=10)
