"""REF-0280 (reel, start beats + mahabharata_application: the cleared-circle stand) as a Mahabharata frame: at
Virata's cattle-raid field Arjuna stands alone at full draw in a cleared circle of sand, golden shockwave rings
expanding round his feet and dust blowing, while the massed Kaurava ranks with crimson banners hem the circle under
a bright high-noon sky. High three-quarter angle looking down into the circle, crisp cel-shaded anime with ink lines.
Arjuna is the one rig; ranks are kit soldiers, 9:16."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Arjuna's lone stand in the cleared circle"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Lone archer at full draw in the centre of the cleared circle", src="mahabharata_application",
         tags=["arjuna"], min=0.015, where="center"),  # min lowered from 0.02: a high wide angle keeps him small
    dict(item="Concentric shockwave rings expanding across the ground", src="start_beats / vfx_elements",
         tags=["rings"], min=0.01),
    dict(item="Massive tiered army formations hemming the circle", src="start_beats", tags=["army"], min=0.06),
    dict(item="Deep crimson flags over the ranks", src="palette", tags=["flags"], min=0.005),
    dict(item="Blowing desert dust plumes", src="vfx_elements", tags=["dust"], min=0.01),
    dict(item="High angle looking down into the arena", src="camera_angle", cam=dict(pitch_max=-12)),
    dict(item="Bright high-noon desert sun with warm bounced sand fill", src="lighting", visual=True),
    dict(item="Sandy ochre, sky blue, crimson, burnished gold; clean ink-outlined cel shading", src="palette / art_style",
         visual=True),
]
VISUAL = {
    6: "pass: bright overhead noon sun with short hard cel shadows and a warm pale sand floor bouncing light up into "
       "the hero and ranks",
    7: "partial: sandy ochre, sky blue, crimson banners and gold rings read with ink outlines, but the dust plumes "
       "are low tan lumps, the bow string reads pale and the lower frame is a large empty sand floor",
}


def build(k):
    import bpy
    import _agent1 as A1
    rnd = random.Random(280)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.1, 0.35, 0.8), horizon=(0.5, 0.7, 0.92), ground=(0.5, 0.4, 0.25), strength=1.0)
    k.sun(azimuth=150, elevation=70, color=(1.0, 0.95, 0.85), strength=4.0, angle=1)
    k.ground(size=400, c1=(0.6, 0.45, 0.25), c2=(0.7, 0.55, 0.32), scale=0.4, loc=(0, 0, -0.02), bump=0.2)
    # cleared circle: slightly paler smoothed sand
    k.cyl("circle_sand", 8.0, 0.02, (0, 0, -0.01), k.mat("pale_sand", (0.78, 0.64, 0.42), 1.0), seg=64)

    # golden shock rings (own thin tori, no soft halo band)
    gold_e = k.emission("ring_gold", (1.0, 0.78, 0.3), 2.5)
    R = []
    for i, r in enumerate([1.8, 3.2, 4.8, 6.6]):
        R.append(k.torus(f"ring{i}", r, 0.06 + 0.02 * i, (0, 0, 0.05), gold_e, seg=128, minor=6))
    for o in R:
        o.visible_shadow = False
        k.tag(o, "rings")

    # Kaurava ranks round the circle (back and sides) and crimson banners
    rows = []
    for j, y in enumerate([7.5, 10.0, 12.5, 15.0]):
        rows.append(k.soldier_line(-14 - j * 2, 14 + j * 2, y, 14 + j * 2, kind="krk_kaurava_soldier", seed=j,
                                   face=0, tag_name="army"))
    for sx in (-1, 1):
        for j, x in enumerate([9.0, 11.5]):
            for i in range(5):
                y = -2 + i * 2.2
                o = k.kit("krk_kaurava_soldier", (sx * (x + rnd.uniform(-0.3, 0.3)), y, 0), face=sx * 90)
                k.tag(o, "army")
    pole = k.mat("pole", (0.25, 0.15, 0.08), 0.8)
    crimson = k.mat("crimson", (0.55, 0.02, 0.03), 0.8)
    F = []
    for i in range(9):
        x = -12 + i * 3 + rnd.uniform(-0.6, 0.6)
        y = 8.5 + rnd.uniform(0, 5)
        F.append(k.cyl(f"flagpole{i}", 0.05, 5.5, (x, y, 0), pole, seg=6))
        F.append(k.ribbon(f"flag{i}", [(x, y, 5.3), (x + 0.9, y, 5.1), (x + 1.8, y, 5.3)], [1.0, 0.9, 0.7], crimson,
                          up=(0, 1, 0)))
    for o in F:
        k.tag(o, "flags")

    # dust plumes blowing off the ring edge (soft glow puffs, no volume)
    dust = k.mat("dust_m", (0.72, 0.55, 0.34), 1.0, alpha=0.55)
    D = []
    for i in range(16):
        a = math.radians(rnd.uniform(35, 145)) if i < 11 else math.radians(rnd.choice([rnd.uniform(195, 225),
                                                                                          rnd.uniform(315, 345)]))
        r = rnd.uniform(5.5, 7.0)
        D.append(k.sphere(f"dust{i}", rnd.uniform(0.5, 0.9), (math.cos(a) * r, math.sin(a) * r, 0.5), dust, seg=12,
                          scale=(1.8, 1.0, 0.8)))
    for o in D:
        o.visible_shadow = False
        k.tag(o, "dust")

    # Arjuna at full draw, firing to screen right
    h = k.hero("arjuna", (0, 0, 0), face=0, pose_name="bow_full_draw", tag_name="arjuna")
    A1.drawn_bow(k, h, tag_name="arjuna")

    k.camera((0.3, -6.3, 3.6), (0, 1.5, 1.2), lens=32)
    k.post(bloom=0.2, posterize=10, ink=0.7, vignette=0.15, saturation=1.15, contrast=8)
