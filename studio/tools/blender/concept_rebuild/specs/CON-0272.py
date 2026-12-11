"""CON-0272 Tomassetti classical Italian oil-on-canvas Mahabharata style: medium heroic portrait of Arjuna drawing
Gandiva from his ornate burnished-gold chariot, framed diagonally by a spoked chariot wheel and bow arc, with a rival
chariot visible in the sunlit midground under a pale cerulean-parchment sky."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Classical Oil Painting: Arjuna Drawing Gandiva from Gilded Chariot"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna in ornate gold armor drawing Gandiva", src="original_shot_description / lighting_plan", tags=["arjuna"], min=0.045),
    dict(item="Ornate gilded chariot and white steeds", src="original_shot_description", tags=["chariot"], min=0.07),
    dict(item="Diagonal spoked golden chariot wheel framing the lower foreground", src="camera_plan", tags=["wheel"], min=0.02),
    dict(item="Curved golden Gandiva bow arc framing the draw", src="camera_plan", tags=["bow"], min=0.004),
    dict(item="Rival chariot visible in the dusty midground", src="original_shot_description", tags=["rival"], min=0.015),
    dict(item="Low-eye-level Renaissance portrait lens", src="camera_plan", cam=dict(lens_min=35, z_max=1.8)),
    dict(item="Luminous daylight chiaroscuro with burnished 24k gold, ivory-white dhoti, warm bronze flesh, and pale cerulean-parchment sky", src="lighting_plan", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    k.render_setup(samples=20, style="painterly", exposure=0.1)
    k.world_sky(zenith=(0.24, 0.42, 0.68), horizon=(0.82, 0.78, 0.68), ground=(0.25, 0.2, 0.14), strength=1.35,
                sun_dir=(0.55, 0.7, 0.45), sun_color=(1.0, 0.9, 0.7), sun_glow=0.8, glow_size=0.35)
    k.sun(azimuth=55, elevation=32, color=(1.0, 0.9, 0.72), strength=4.2, angle=4)
    k.ground(size=350, c1=(0.24, 0.18, 0.12), c2=(0.4, 0.32, 0.21), scale=0.3, bump=0.5)
    # painterly sky clouds in distance
    cm = k.mat("oil_cloud", (0.88, 0.85, 0.78), rough=0.95)
    for i, (cx, cy, cz, cr) in enumerate([(-22, 65, 16, 8), (18, 70, 18, 9), (-5, 75, 22, 10)]):
        cl = k.sphere(f"oil_cl{i}", cr, (cx, cy, cz), cm, seg=16, scale=(1.8, 0.6, 0.5))
        k.displace(cl, strength=1.5, size=2.5, seed=i)
    # Arjuna's ornate burnished-gold chariot angled at 25 deg + white steeds
    gold_m = k.mat_noise("gold_24k", (0.72, 0.48, 0.12), (0.98, 0.76, 0.24), scale=8.0, rough=0.22, metal=0.95, bump=0.2)
    ivory_m = k.mat("ivory_dhoti", (0.9, 0.88, 0.82), rough=0.65)
    ch = k.kit("krk_arjuna_chariot", (0.0, 0.2, 0.0), face=-25, scale=1.0)
    tm = k.kit("krk_horse_team", (-1.45, -2.9, 0.0), face=-25, scale=1.0, m=ivory_m)
    for o in (ch, tm):
        k.tag(o, "chariot")
    # prominent burnished-gold spoked chariot wheel framing the lower right diagonal
    wh = k.wheel((0.95, -0.55, 0.95), r=0.95, spokes=14, m=gold_m, rim_m=gold_m, face=-25, name="gilded_wheel")
    k.tag(wh, "wheel")
    # Arjuna standing tall in the chariot drawing Gandiva diagonally across the frame
    # face=-65 aims his +X bow arm toward front-left (-X, -Y)
    k.hero("arjuna", (-0.1, 0.15, 1.05), -65, "bow_full_draw", scale=1.02, tag_name="arjuna")
    # curved golden Gandiva bow arc + taut string + arrow framing his chest/face
    bw = k.bow((-0.65, -0.45, 2.38), h=1.9, m=gold_m, rot=(8, 0, -65), string_m=ivory_m, name="gandiva_arc", draw=0.45)
    ar = k.arrow((-0.05, 0.05, 2.38), (-0.95, -0.72, 2.38), r=0.015, m=gold_m, head_m=gold_m, name="gandiva_arrow")
    for o in (bw, ar):
        k.tag(o, "bow")
    # rival chariot + red banner visible in the sunlit midground
    rv1 = k.kit("krk_rank_chariot_red", (-7.5, 15.5, 0.0), face=-140, scale=1.0)
    rv2 = k.kit("krk_horse_team", (-5.2, 12.8, 0.0), face=-140, scale=1.0)
    rv3 = k.kit("krk_ape_banner", (-8.5, 16.5, 0.0), face=-140, scale=1.2)
    for o in (rv1, rv2, rv3):
        k.tag(o, "rival")
    k.light("AREA", (2.5, -3.5, 3.2), color=(1.0, 0.88, 0.68), energy=480, size=2.5, target=(-0.1, 0.15, 2.2))
    k.light("AREA", (-3.5, 1.5, 2.5), color=(0.55, 0.72, 0.92), energy=160, size=3.5, target=(-0.1, 0.15, 2.2))
    k.camera((1.55, -3.45, 1.48), (-0.25, 0.5, 2.05), lens=44, dof_target=(-0.1, 0.15, 2.2), fstop=5.6)
    k.post(kuwahara=5, mist=(30, 160, (0.8, 0.76, 0.66), 0.34), vignette=0.24, contrast=10, saturation=1.06)
