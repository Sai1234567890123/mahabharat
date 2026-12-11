"""CON-0270 Nocturnal Vanaparva monster encounter & mantra-yantra spell-circle FX: silhouetted warrior on a misty canyon
meadow path flanked by bioluminescent pale-blue/white flowers, casting rotating geometric golden & cyan mantra-yantra
spell circles before a colossal looming horned monster in desaturated slate-lavender twilight fog."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Nocturnal Canyon Encounter: Mantra-Yantra Spell Circle vs. Colossal Monster"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Silhouetted hero on the nocturnal path facing the looming threat", src="camera_plan / style", tags=["hero"], min=0.025),
    dict(item="Colossal looming horned monster silhouette with glowing cyan eyes in the fog", src="original_shot_description / style", tags=["monster"], min=0.05),
    dict(item="Rotating geometric mantra-yantra spell circles glowing before the warrior", src="story_purpose / lighting_plan", tags=["yantra"], min=0.012),
    dict(item="Pinpoint bioluminescent nocturnal flower banks lining the path", src="camera_plan / lighting_plan", tags=["flowers"], min=0.004),
    dict(item="Dark basalt canyon walls and misty meadow terrain", src="original_shot_description / lighting_plan", tags=["canyon"], min=0.18),
    dict(item="Wide eerie tracking shot behind the hero", src="camera_plan", cam=dict(lens_max=32)),
    dict(item="Slate-indigo and lavender twilight fog lit by warm amber-gold yantra circles and icy-cyan monster/flower glows", src="lighting_plan / style", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(270)
    k.render_setup(samples=20, style="3d", exposure=0.1)
    k.world_sky(zenith=(0.018, 0.022, 0.055), horizon=(0.14, 0.13, 0.22), ground=(0.02, 0.02, 0.03), strength=0.95,
                stars=1.5, star_color=(0.8, 0.88, 1.0))
    # dark basalt canyon floor & flanking cliff walls
    basalt_m = k.mat_noise("basalt", (0.018, 0.02, 0.03), (0.055, 0.055, 0.075), scale=0.45, rough=0.85, bump=0.7)
    cn = [
        k.plane("canyon_floor", 240, 240, (0, 50, 0), basalt_m),
        k.mountains((-22, 30, 0), width=30, height=22, depth=35, m=basalt_m, seed=27, peaks=7),
        k.mountains((22, 30, 0), width=30, height=22, depth=35, m=basalt_m, seed=70, peaks=7),
        k.mountains((0, 75, 0), width=110, height=26, depth=20, m=basalt_m, seed=99, peaks=6),
    ]
    for o in cn:
        k.tag(o, "canyon")
    # bioluminescent pale-blue/white nocturnal flower banks flanking the path
    pts = []
    for i in range(180):
        side = -1 if i % 2 == 0 else 1
        x = side * rnd.uniform(1.5, 6.2)
        y = rnd.uniform(-1.0, 18.0)
        pts.append((x, y, rnd.uniform(0.05, 0.35)))
    fl_dots = a4.point_glows(k, pts, r=(0.025, 0.06), color=(0.55, 0.88, 1.0), strength=14.0, seed=270, name="noct_flowers")
    grass_m = k.mat("night_meadow", (0.02, 0.03, 0.045), rough=0.85)
    fl_grass = k.grass((0, 7, 0), (6.5, 10.0), n=1200, h=(0.25, 0.65), m=grass_m, seed=270)
    for o in (fl_dots, fl_grass):
        k.tag(o, "flowers")
    # silhouetted warrior facing the monster
    sil = k.silhouette_mat("klein_sil", (0.015, 0.015, 0.022))
    k.hero("arjuna", (-0.65, 2.6, 0.0), 165, "sword_draw", scale=1.0, tag_name="hero", silhouette=sil)
    sw = k.sword((-0.15, 3.1, 1.05), length=1.15, m=k.emission("rune_blade", (0.4, 0.9, 1.0), 4.0), rot=(-55, 15, -20), name="spell_blade")
    k.tag(sw, "hero")
    # glowing geometric mantra-yantra spell circles (ground sigil + vertical floating yantra)
    gold_rune = k.emission("yantra_gold", (1.0, 0.65, 0.14), 12.0)
    cyan_rune = k.emission("yantra_cyan", (0.35, 0.92, 1.0), 9.0)
    yn = [
        k.torus("yn_g_outer", 1.8, 0.035, (-0.3, 3.4, 0.04), gold_rune, seg=96, minor=6),
        k.torus("yn_g_mid", 1.2, 0.028, (-0.3, 3.4, 0.04), cyan_rune, seg=64, minor=6),
        k.torus("yn_v_outer", 1.25, 0.03, (0.3, 4.4, 1.45), gold_rune, rot=(78, 0, -12), seg=96, minor=6),
        k.torus("yn_v_inner", 0.78, 0.022, (0.3, 4.4, 1.45), cyan_rune, rot=(78, 0, -12), seg=64, minor=6),
    ]
    # hexagram / Sri-Yantra intersecting triangles inside the vertical spell circle
    for tri in (0, 60):
        pts_t = []
        for i in range(4):
            a = math.radians(tri + i * 120)
            pts_t.append((0.3 + math.cos(a) * 1.15, 4.38 - math.sin(a) * 0.22, 1.45 + math.sin(a) * 1.15))
        yn.append(k.ribbon(f"yn_tri_{tri}", pts_t, [0.035] * 4, gold_rune, up=(0, 1, 0)))
    for o in yn:
        o.visible_shadow = False
        k.tag(o, "yantra")
    # colossal looming horned monster silhouette in the mist
    mon_m = k.mat_noise("eldritch_skin", (0.015, 0.018, 0.028), (0.045, 0.05, 0.075), scale=0.8, rough=0.75, bump=0.6)
    eye_m = k.emission("monster_cyan_eye", (0.2, 0.95, 1.0), 18.0)
    mon = a4.titan(k, mon_m, eye_m, name="vanaparva_titan")
    mon.scale = (1.75, 1.75, 1.75)
    mon.location = (1.6, 26.0, 2.8)
    mon.rotation_euler = (0, 0, math.radians(-105))
    k.tag(mon, "monster")
    mon_halo = k.halo((1.6, 27.5, 4.6), 4.5, color=(0.2, 0.75, 1.0), strength=2.5, face_to=(-1.5, -2.5, 1.4), rings=1, name="mon_halo")
    mon_halo.visible_shadow = False
    k.tag(mon_halo, "monster")
    k.light("POINT", (0.3, 4.0, 1.3), color=(1.0, 0.68, 0.2), energy=260, size=0.5)
    k.light("AREA", (1.6, 20.0, 10.0), color=(0.35, 0.48, 0.85), energy=4500, size=10.0, target=(1.6, 26.0, 3.0))
    k.camera((-1.5, -2.4, 1.45), (0.5, 22.0, 3.1), lens=26)
    k.post(mist=(8, 48, (0.14, 0.13, 0.22), 0.72), bloom=0.65, bloom_threshold=1.0, vignette=0.4, contrast=10, saturation=1.08)
