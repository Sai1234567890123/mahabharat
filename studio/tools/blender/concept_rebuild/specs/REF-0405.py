"""REF-0405 (reel, end beats 084-100: the final vertical clip) as a Mahabharata frame: Karna, newly crowned king of
Anga, rises before his gold throne on a terrace of the Hastinapura palace. Dark pillars frame him, cream-and-gold
terraced palaces step up behind under hazy amber clouds, and diagonal golden-hour shafts cut across the hall and
rim him. Faint white glowing eyes. Slight low angle, warm painterly storybook look. Karna is the one rig, 9:16."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Karna rises as king of Anga on the palace terrace"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Golden king rising before his throne, centred", src="end_beats / art_style", tags=["king"], min=0.025,
         where="center"),
    dict(item="Gold throne behind him", src="end_beats", tags=["throne"], min=0.01),
    dict(item="Dark pillars framing the king", src="lighting", tags=["pillars"], min=0.06),
    dict(item="Terraced cream-and-gold ancient palaces behind", src="art_style / middle_beats", tags=["palace"],
         min=0.05),
    dict(item="Diagonal golden god-rays across the hall", src="lighting / vfx_elements", tags=["rays"], min=0.01),
    dict(item="Slight low-angle heroic framing", src="camera_angle", cam=dict(z_max=1.4, pitch_min=0)),
    dict(item="Golden-hour diagonal shafts through haze, strong rim light on the king against dark pillars, "
              "faint white glowing eyes", src="lighting / vfx_elements", visual=True),
    dict(item="Terracotta, burnt sienna, cream marble, antique gold, amber, espresso shadows; painterly storybook",
         src="palette / art_style", visual=True),
]
VISUAL = {
    6: "partial: dark pillar framing, a bright gold rim on the king and one diagonal shaft read, but the shafts are "
       "faint, the sky is a flat dull haze, and the white eyes are lost under the painterly filter",
    7: "partial: terracotta dhoti, antique gold throne/nimbus, espresso pillars and cream dais read warm, but the "
       "terraced palaces are a small sliver and the upper frame is dull mauve-grey instead of sunlit amber",
}


def build(k):
    import bpy
    from mathutils import Vector
    rnd = random.Random(405)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.35, 0.3, 0.28), horizon=(1.0, 0.68, 0.38), ground=(0.2, 0.12, 0.07), strength=0.85,
                sun_dir=(0.45, 1, 0.3), sun_color=(1.0, 0.75, 0.4), sun_glow=1.0, glow_size=0.01)
    k.sun(azimuth=155, elevation=22, color=(1.0, 0.72, 0.4), strength=4.0, angle=3)

    terra = k.mat_noise("terracotta_floor", (0.32, 0.12, 0.05), (0.45, 0.2, 0.09), scale=2.0, rough=0.6, bump=0.2)
    k.box("floor", (40, 60, 0.2), (0, 20, -0.1), terra)
    gold = k.mat("antique_gold", (0.75, 0.5, 0.18), 0.35, metal=1.0)
    cream = k.mat_noise("cream_marble", (0.75, 0.62, 0.46), (0.88, 0.78, 0.62), scale=3, rough=0.5, bump=0.1)
    espresso = k.mat("espresso_stone", (0.06, 0.035, 0.02), 0.7)

    # dais + throne
    k.box("dais", (3.2, 2.4, 0.5), (0, 0.3, 0.25), cream)
    T = [k.box("throne_seat", (1.2, 0.8, 0.5), (0, 0.65, 0.75), gold),
         k.box("throne_back", (1.3, 0.2, 2.2), (0, 1.0, 1.6), gold),
         k.cyl("throne_crest", 0.42, 0.12, (0, 1.0, 2.75), gold, rot=(90, 0, 0)),
         k.box("throne_armL", (0.15, 0.8, 0.45), (-0.65, 0.65, 1.15), gold),
         k.box("throne_armR", (0.15, 0.8, 0.45), (0.65, 0.65, 1.15), gold)]
    for o in T:
        k.tag(o, "throne")
    # dark pillars: a near pair at the frame edges and a back row
    P = []
    for i, (x, y) in enumerate([(-1.3, -0.6), (1.35, -0.6), (-2.6, 2.6), (2.6, 2.6), (-3.6, 5.5), (3.6, 5.5)]):
        P.append(k.cyl(f"pillar{i}", 0.34, 9.0, (x, y, 0), espresso, seg=20))
        P.append(k.box(f"pillar_cap{i}", (0.9, 0.9, 0.3), (x, y, 8.8), espresso))
    for o in P:
        k.tag(o, "pillars")
    k.box("lintel", (9, 1.2, 0.8), (0, 2.6, 9.3), espresso)
    k.box("balustrade", (14, 0.4, 1.0), (0, 8.0, 0.5), cream)

    # terraced palaces stepping up behind (cream blocks with gold crowns)
    Pl = []
    for i in range(26):
        x = rnd.uniform(-35, 35)
        y = rnd.uniform(30, 90)
        w, d, h = rnd.uniform(5, 12), rnd.uniform(5, 10), rnd.uniform(4, 10) + (y - 30) * 0.25
        Pl.append(k.box(f"terrace{i}", (w, d, h), (x, y, h / 2 - 2), cream))
        Pl.append(k.box(f"terrace_rim{i}", (w + 0.6, d + 0.6, 0.6), (x, y, h - 2), gold))
        if i % 3 == 0:
            Pl.append(k.cyl(f"dome{i}", w * 0.3, w * 0.4, (x, y, h - 1.7), gold, r2=0.2))
    for o in Pl:
        k.tag(o, "palace")
    import _agent3 as A3
    A3.cloud_cards(k, (0, 140, 40), (90, 10, 18), 9, r=(12, 26), c1=(0.9, 0.55, 0.3), c2=(1.0, 0.78, 0.5),
                   strength=0.6, seed=5, squash=0.3)

    # Karna (crowned king of Anga), standing up before the throne
    h = k.hero("karna", (0, 0.05, 0.5), face=0, pose_name="stand", tag_name="king")
    bpy.context.view_layer.update()
    hb = h.pb["head"]
    hp = h.rig.matrix_world @ hb.head
    ht = h.rig.matrix_world @ hb.tail
    c = hp.lerp(ht, 0.45)
    eye_m = k.emission("eye_white", (1.0, 0.97, 0.9), 6.0)
    for sx in (-1, 1):
        k.sphere(f"eye{sx}", 0.02, (c.x + sx * 0.034, c.y - 0.1, c.z), eye_m, seg=8)
    # rim light from behind-right and a warm low fill
    k.light("SPOT", (2.5, 4.5, 4.5), color=(1.0, 0.72, 0.38), energy=1500, size=0.5, target=(0, 0.05, 1.6), spot=25)
    k.light("AREA", (-1.5, -9, 2.0), color=(0.95, 0.6, 0.38), energy=700, size=3, target=(0, 0, 1.6))

    # diagonal god-ray shafts: flat translucent glow ribbons slanting down from upper right
    R = []
    for i in range(4):
        y = 1.8 + i * 1.3
        x0 = 4.5 + rnd.uniform(-0.5, 0.5) - i * 0.4
        top = Vector((x0, y, 10.0))
        bot = Vector((x0 - 6.5, y, 0.2))
        w = rnd.uniform(0.2, 0.45)
        R.append(k.ribbon(f"ray{i}", [top, bot], [w, w * 1.6],
                          k.emission(f"ray_m{i}", (1.0, 0.78, 0.45), 1.2, alpha=0.18), up=(0, 1, 0)))
    for o in R:
        k.tag(o, "rays")
    k.motes((0, 1.5, 3), (5, 4, 3), n=120, color=(1.0, 0.8, 0.5), strength=3.0, seed=4)
    k.camera((0.15, -5.0, 0.9), (0, 0.4, 2.4), lens=32)
    k.post(mist=(20, 120, (0.95, 0.65, 0.4), 0.2), bloom=0.3, kuwahara=5, vignette=0.3,
           tint=(1.0, 0.8, 0.6, 0.15), saturation=1.05, contrast=10)
