"""CON-0302 Panoramic wide war-field charge (hero tracking in chaotic battle): mounted central hero charging amidst
dense dusty bronze-crimson infantry and towering war elephants under storm-break golden-amber clouds, distinguished
by a crisp cool cyan-white specular flare radiating from his drawn bowtip."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "War-Field Charge: Cyan-White Bow Glint Amidst War Elephants"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Central charging hero drawing his bow amidst the battle", src="original_shot_description / story_purpose", tags=["hero"], min=0.02, where="center"),
    dict(item="Crisp cool cyan-white specular glint radiating from the raised bowtip", src="story_purpose / lighting_plan", tags=["bow_glint"], min=0.004),
    dict(item="Towering war elephants flanking the chaotic charge", src="original_shot_description", tags=["elephants"], min=0.04),
    dict(item="Dense bronze-crimson infantry and cavalry mass", src="original_shot_description / story_purpose", tags=["army"], min=0.04),
    dict(item="Dusty Kurukshetra battleground under storm-break sunset haze", src="lighting_plan", tags=["ground"], min=0.12),
    dict(item="Sweeping panoramic wide battle camera", src="camera_plan", cam=dict(lens_max=30)),
    dict(item="Storm-break golden-amber clouds and dusty bronze-crimson smoke contrasting with piercing cyan-white bow flare", src="lighting_plan", visual=True),
]
VISUAL = {6: 'partial: dusty golden-amber haze with a bronze-crimson army and a crisp cyan-white star flare, but the sky is a flat amber gradient with no storm-break clouds and the flare is a big disc behind the rider rather than at the bowtip'}


def build(k):
    from mathutils import Vector
    rnd = random.Random(302)
    k.render_setup(samples=20, style="painterly", exposure=0.1)
    k.world_sky(zenith=(0.16, 0.08, 0.06), horizon=(0.88, 0.54, 0.2), ground=(0.16, 0.1, 0.06), strength=1.3,
                sun_dir=(0.25, 0.9, 0.3), sun_color=(1.0, 0.78, 0.34), sun_glow=1.8, glow_size=0.45)
    k.sun(azimuth=160, elevation=18, color=(1.0, 0.76, 0.32), strength=4.2, angle=6)
    k.ground(size=350, c1=(0.14, 0.09, 0.05), c2=(0.3, 0.2, 0.11), scale=0.35, bump=0.6)
    # central mounted/charging hero with raised drawn bow
    horse_m = k.mat("charger_dark", (0.08, 0.06, 0.05), rough=0.45)
    mount = k.kit("krk_horse_white", (0.0, 4.0, 0.0), face=-15, scale=1.15, m=horse_m)
    k.hero("arjuna", (0.05, 4.1, 1.32), -45, "bow_full_draw", scale=1.0, tag_name="hero")
    k.tag(mount, "hero")
    # crisp cool cyan-white specular bowtip glint + drawn bow
    cam = Vector((0.0, -4.5, 1.65))
    tip_pos = Vector((-0.65, 3.45, 3.05))
    cyan_glint = k.emission("bow_cyan_flare", (0.55, 0.96, 1.0), 24.0)
    bw = k.bow((-0.45, 3.6, 2.75), h=1.65, m=k.mat("bow_gold", (0.95, 0.72, 0.2), metal=0.9), rot=(10, 0, -45), name="charge_bow", draw=0.35)
    fl = [
        bw,
        k.sphere("tip_star", 0.12, tuple(tip_pos), cyan_glint, seg=14),
        k.halo(tip_pos, 0.85, color=(0.45, 0.95, 1.0), strength=14.0, face_to=cam, rings=2, rays=8, name="tip_halo"),
    ]
    for o in fl:
        o.visible_shadow = False
        k.tag(o, "bow_glint")
    # towering war elephants in dusty bronze-crimson smoke
    el_m = k.mat_noise("war_ele_bronze", (0.14, 0.09, 0.06), (0.32, 0.2, 0.12), scale=2.0, rough=0.65, metal=0.4)
    els = [
        k.kit("krk_war_elephant", (-5.5, 11.5, 0.0), face=18, scale=1.55, m=el_m),
        k.kit("krk_war_elephant", (6.2, 13.0, 0.0), face=-22, scale=1.65, m=el_m),
        k.kit("krk_war_elephant", (-11.0, 19.0, 0.0), face=12, scale=1.5, m=el_m),
    ]
    for o in els:
        k.tag(o, "elephants")
    # dense bronze-crimson infantry & cavalry ranks
    inf_m = k.mat_noise("inf_crimson_bronze", (0.28, 0.08, 0.05), (0.48, 0.26, 0.12), scale=3.0, rough=0.6, metal=0.65)
    army = []
    army += k.soldier_line(-11, -2.5, 8.5, 9, "krk_kaurava_soldier", m=inf_m, seed=1, face=-10, tag_name="army")
    army += k.soldier_line(2.5, 11, 8.5, 9, "krk_pandava_archer", m=inf_m, seed=2, face=10, tag_name="army")
    army += k.soldier_line(-13, 13, 16.5, 18, "krk_kaurava_soldier", m=inf_m, seed=3, face=0, tag_name="army")
    army.append(k.kit("krk_kaurava_cavalry", (-3.5, 7.2, 0.0), face=-15, scale=1.05, m=inf_m))
    army.append(k.kit("krk_kaurava_cavalry", (3.8, 7.8, 0.0), face=15, scale=1.05, m=inf_m))
    for o in army:
        k.tag(o, "army")
    k.light("POINT", tuple(tip_pos + Vector((0, -0.3, 0))), color=(0.45, 0.94, 1.0), energy=280, size=0.3)
    k.light("AREA", (0.0, 14.0, 8.0), color=(1.0, 0.72, 0.28), energy=9000, size=10.0, target=(0, 5, 2))
    k.camera(tuple(cam), (0.0, 8.0, 2.2), lens=24)
    k.post(kuwahara=4, mist=(10, 60, (0.68, 0.42, 0.2), 0.56), bloom=0.65, bloom_threshold=1.0,
           vignette=0.32, contrast=10, saturation=1.18)
