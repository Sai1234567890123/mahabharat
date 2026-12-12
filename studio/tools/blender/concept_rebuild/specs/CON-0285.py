"""CON-0285 Pandava-Krishna ensemble tableau in a desert canyon, 2D anime cel look: eye-level theatrical wide.
Arjuna stands centre on the canyon floor before a blazing golden vanishing point; Pandava archers and spearmen are
staggered in foreground, midground and on rock ledges up both canyon walls, a white tiger with a rider prowls
right, two airborne warriors leap overhead, and golden diagonal energy beams sweep the upper frame. Ochre and
burnt-sienna rock, gold centre, white tiger/silver accents, dark slate-brown foreground silhouettes, dust haze."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Pandava ensemble tableau in the golden canyon"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Central hero (Arjuna) framed on the luminous vanishing point", src="description / camera", tags=["arjuna"],
         min=0.015, where="center"),
    dict(item="Ensemble of 8+ warriors staggered across foreground, midground and elevated ledges", src="description",
         tags=["warriors"], min=0.03),
    dict(item="White tiger mount with rider", src="description / palette", tags=["tiger"], min=0.01),
    dict(item="Aerial figures leaping overhead", src="description", tags=["aerial"], min=0.002),
    dict(item="Dusty ochre canyon rock walls with ledges", src="description / lighting", tags=["canyon"], min=0.15),
    dict(item="Golden diagonal energy beam sweep", src="camera / vfx", tags=["beams"], min=0.006),
    dict(item="Eye-level theatrical stage wide", src="camera", cam=dict(z_max=3.0, pitch_min=-6, pitch_max=8, lens_max=35)),
    dict(item="Warm golden backlight and rim haze separating tiered silhouettes; ochre, sienna, gold, white tiger, slate shadows; anime cel look",
         src="lighting / palette / style", visual=True),
]
VISUAL = {
    7: "partial: golden backlit vanishing point, ochre/sienna canyon, slate-brown silhouettes, posterized anime cel look with clean per-figure separation; the white tiger renders amber-striped under the warm light, its rider barely reads, and the dust motes show as grey squares",
}


def build(k):
    import bpy
    import _agent4 as a4
    rnd = random.Random(285)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.32, 0.12, 0.05), horizon=(1.0, 0.72, 0.32), ground=(0.3, 0.18, 0.08), strength=1.0,
                sun_dir=(0, 1, 0.12), sun_color=(1.0, 0.82, 0.45), sun_glow=2.0, glow_size=0.012)
    k.sun(azimuth=180, elevation=10, color=(1.0, 0.75, 0.4), strength=3.5)     # golden backlight down the canyon
    k.sun(azimuth=20, elevation=35, color=(0.75, 0.6, 0.5), strength=0.6)      # soft front fill so faces read

    k.ground(size=600, c1=(0.42, 0.24, 0.1), c2=(0.55, 0.34, 0.15), scale=0.3)
    rock = a4.palette_mat("canyon_rock", [(0.45, 0.22, 0.09), (0.6, 0.33, 0.14), (0.33, 0.15, 0.07)], scale=0.6,
                          kind="stripes", rough=0.9)
    # canyon walls: stacked displaced masses on both sides receding to the vanishing point
    for side in (-1, 1):
        for i in range(6):
            y = -8 + i * 22
            x = side * (17 + i * 2.2 + rnd.uniform(-1, 1))
            w = a4.rock_mass(k, f"wall{side}_{i}", (x, y, -2), (9 + rnd.uniform(0, 3), 13, 18 + rnd.uniform(-3, 6)), rock,
                             disp=1.6, size=3.0, seed=i + (side > 0) * 10, flat_top=0.65)
            k.tag(w, "canyon")
        # ledges carved on the walls for the elevated tier
        for j, (y, z) in enumerate(((6, 5.0), (18, 8.0))):
            k.tag(k.box(f"ledge{side}_{j}", (6, 4, 0.8), (side * (10.5 + j * 1.5), y, z), rock), "canyon")
    # deep charcoal-brown foreground rocks (vignette framing)
    dark = k.mat("fg_rock", (0.05, 0.03, 0.02), rough=0.9)
    for side in (-1, 1):
        k.tag(a4.rock_mass(k, f"fg{side}", (side * 5.2, -1, -1), (2.4, 2.4, 2.8), dark, disp=0.5, size=1.2, seed=7 + side), "canyon")

    # Arjuna, centre stage
    k.hero("arjuna", (0, 0, 0), face=0, pose_name="bow_full_draw", tag_name="arjuna")
    # ensemble: kit warriors staggered FG / MG / ledges
    # staggered so every warrior sits inside the 26 mm frame from (0, -6): FG pair at the edges, MG, two ledge tiers
    spots = [((-2.4, -2.4, 0), "krk_pandava_archer", 15), ((5.2, 4.0, 0), "krk_pandava_archer_b", -10),
             ((-5.5, 3.0, 0), "krk_kaurava_soldier", 20), ((-2.4, 6.0, 0), "krk_pandava_archer_b", 5),
             ((2.6, 7.5, 0), "krk_kaurava_soldier_b", -5), ((-7.9, 6, 5.4), "krk_pandava_archer", 30),
             ((7.9, 6, 5.4), "krk_pandava_archer_b", -30), ((-10.5, 18, 8.4), "krk_kaurava_soldier", 25),
             ((10.5, 18, 8.4), "krk_kaurava_soldier_b", -25), ((2.2, -2.6, 0), "krk_pandava_archer", -20)]
    src = {}
    for i, (p, kind, f) in enumerate(spots):
        if kind not in src:
            src[kind] = k.kit(kind, p, face=f)
            o = src[kind]
        else:
            o = k.instance(src[kind], p, face=f)
        k.tag(o, "warriors")
    # white tiger with a rider, prowling toward camera-left on the right
    tiger_m = a4.stripe_mat("white_tiger", scale=2.2, width=0.2)
    eye = k.emission("tiger_eye", (0.3, 0.8, 1.0), 4.0)
    tg = a4.quadruped(k, (3.4, 1.5, 0), 1.35, tiger_m, face=200, name="tiger", eye_m=eye)
    k.tag(tg, "tiger")
    skin = k.mat("rider_skin", (0.4, 0.2, 0.1), rough=0.6)
    silver = k.mat("silver", (0.75, 0.76, 0.8), metal=1.0, rough=0.3)
    J = dict(pelvis=(0, 0, 0.0), chest=(0, 0, 0.42), head=(0, 0, 0.72), sL=(-0.21, 0, 0.5), eL=(-0.35, -0.1, 0.25),
             hL=(-0.3, -0.3, 0.2), sR=(0.21, 0, 0.5), eR=(0.4, 0, 0.75), hR=(0.45, 0, 1.05),
             pL=(-0.12, 0, -0.05), kL=(-0.35, -0.25, -0.25), fL=(-0.35, -0.15, -0.6),
             pR=(0.12, 0, -0.05), kR=(0.35, -0.25, -0.25), fR=(0.35, -0.15, -0.6))
    rider = a4.figure(k, J, skin, cloth=k.mat("rider_cloth", (0.5, 0.06, 0.08), rough=0.8), armor=silver, name="rider")
    spear = k.cyl("rider_spear", 0.03, 3.2, (0.45, 0, -0.4), silver, seg=6)
    rider = k.join([rider, spear], "rider")
    rider.location = (3.4, 1.5, 1.75)
    rider.rotation_euler = (0, 0, math.radians(20))
    k.tag(rider, "tiger")
    # aerial figures leaping overhead with gold trails
    gold = k.emission("gold_trail", (1.0, 0.72, 0.25), 2.4)
    for i, (p, f) in enumerate((((-4.5, 12, 8.0), 30), ((5.5, 16, 9.5), -40))):
        Jl = dict(pelvis=(0, 0, 0), chest=(0.1, 0, 0.4), head=(0.15, 0, 0.7), sL=(-0.15, 0, 0.5), eL=(-0.5, 0, 0.7),
                  hL=(-0.7, 0, 0.95), sR=(0.3, 0, 0.45), eR=(0.6, 0, 0.6), hR=(0.85, 0, 0.75),
                  pL=(-0.1, 0, -0.05), kL=(-0.2, -0.2, -0.45), fL=(-0.55, 0, -0.6),
                  pR=(0.1, 0, -0.05), kR=(0.45, -0.1, -0.2), fR=(0.3, 0, -0.65))
        a = a4.figure(k, Jl, skin, cloth=k.mat(f"air_cloth{i}", (0.85, 0.55, 0.12), rough=0.8), name=f"aerial{i}")
        a.location = p
        a.rotation_euler = (0, math.radians(-20 if i else 20), math.radians(f))
        k.tag(a, "aerial")
        tr = k.ribbon(f"aerial_trail{i}", [(p[0] + (6 if i else -6), p[1] + 3, p[2] - 4), (p[0] + (3 if i else -3), p[1] + 1, p[2] - 0.8), p],
                      [0.02, 0.25, 0.4], gold, up=(0, 1, 0))
        tr.visible_shadow = False
        k.tag(tr, "beams")
    # explosive diagonal energy beams sweeping the upper frame
    beam = k.emission("beam", (1.0, 0.8, 0.38), 2.8)
    for i, (p0, p1, w) in enumerate((((-40, 60, 32), (30, 40, 10), 1.6), ((-30, 70, 38), (40, 55, 16), 0.8),
                                     ((-36, 52, 24), (20, 36, 8), 0.5))):
        b = k.ribbon(f"beam{i}", [p0, tuple((Vector(p0) + Vector(p1)) / 2 + Vector((0, 0, 2))), p1], [0.05, w, 0.05], beam,
                     up=(0, 1, 0))
        b.visible_shadow = False
        k.tag(b, "beams")
    # dust haze motes in the golden centre
    k.motes((0, 30, 4), (14, 20, 5), n=220, r=(0.04, 0.12), color=(1.0, 0.8, 0.45), strength=1.2, seed=285)

    k.camera((0, -6, 1.6), (0, 20, 3.4), lens=26)
    k.post(posterize=10, ink=0.8, bloom=0.35, bloom_threshold=1.1, vignette=0.35, saturation=1.1, contrast=8,
           mist=(20, 140, (0.95, 0.65, 0.32), 0.45))
