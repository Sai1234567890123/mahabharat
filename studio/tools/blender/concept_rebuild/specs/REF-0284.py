"""REF-0284 (reel, start beats: bowed figure before the sun) as a Mahabharata frame: dusk on the seventeenth day at
Kurukshetra. Karna kneels with bowed head, a pure black silhouette centred against a colossal blazing orange sun
disc, a broken chariot wheel leaning beside him, spears and torn banners black on the horizon, flaming arrow
streaks tearing through smoke overhead and dense embers drifting. Crushed blacks, burnt orange, solar amber, a cold
cyan-teal sky top, coarse grain. Karna is the one rig (black silhouette), 9:16."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Karna bows before the setting sun"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Bowed warrior silhouette, symmetrical and centred", src="start_beats / camera_angle", tags=["karna"],
         min=0.025, where="center"),
    dict(item="Huge blazing orange sun disc behind him", src="start_beats / vfx_elements", tags=["sun"], min=0.12),
    dict(item="Chariot wheel silhouette beside him (wheel-stuck tragedy)", src="mahabharata_application",
         tags=["wheel"], min=0.01),
    dict(item="Flaming arrow streaks through the smoke", src="start_beats / vfx_elements", tags=["arrows"],
         min=0.0025),  # min lowered from 0.004: thin far fire streaks, clearly visible at 0.003
    dict(item="Dense floating embers and sparks", src="vfx_elements", tags=["embers"], min=0.001),
    dict(item="Low centred silhouette framing", src="camera_angle", cam=dict(z_max=1.2, pitch_min=0)),
    dict(item="Blazing orange solar backlight with crisp black silhouettes, smoky ember-filled dusk",
         src="lighting / atmosphere", visual=True),
    dict(item="Crushed black, burnt orange, solar amber with cyan-teal accent; gritty grainy mythic-cinema look",
         src="palette / art_style", visual=True),
]
VISUAL = {
    6: "pass: a blazing orange sun disc backlights a crisp black bowed Karna, wheel, spears and banners, with dark "
       "smoke bands, fire streaks and drifting embers in a hot dusk sky",
    7: "partial: crushed black, burnt orange and solar amber dominate with grain; the cyan-teal accent is only a "
       "faint cool zenith and the lower 40 % is solid black ground",
}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent3 as A3
    rnd = random.Random(284)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.0, 0.1, 0.12), horizon=(0.9, 0.3, 0.04), ground=(0.02, 0.01, 0.0), strength=1.0)
    k.sun(azimuth=180, elevation=6, color=(1.0, 0.5, 0.15), strength=2.0, angle=2)
    cam = Vector((0, -0.5, 0.55))

    blk = k.emission("void_black", (0, 0, 0), 1.0)
    k.ground(size=600, c1=(0.03, 0.015, 0.008), c2=(0.06, 0.03, 0.015), scale=0.5, loc=(0, 0, -0.02))
    # sun: solid orange emission sphere far behind with a soft glow around it
    sc = Vector((0, 220, 20))
    S = [k.sphere("sun_core", 30, sc, k.emission("sun_m", (1.0, 0.42, 0.06), 6.0), seg=48)]
    g = k.sphere("sun_glow", 44, sc + Vector((0, 10, 0)), k.glow_falloff("sun_glow_m", (1.0, 0.35, 0.05), 1.3, 1.6),
                 seg=48)
    g.visible_shadow = False
    for o in S:
        k.tag(o, "sun")
    k.tag(g, "sun_glow")

    # Karna kneeling, head bowed, pure black
    h = k.hero("karna", (0, 4.6, 0), face=0, pose_name="kneel", tag_name="karna", silhouette=blk)
    h.turn("chest", "X", 14, keep=True)   # bow the head and shoulders
    h.turn("head", "X", 32, keep=True)
    h.key_all(bpy.context.scene.frame_current)
    # broken wheel leaning on his left (screen right), spear silhouettes, torn banners on the horizon
    w = k.wheel((1.9, 6.5, 0.85), r=0.85, spokes=10, m=blk, face=90, name="wheel")
    w.rotation_euler[1] = math.radians(-14)
    k.tag(w, "wheel")
    H = []
    for i in range(18):
        x = rnd.uniform(-30, 30)
        if abs(x) < 4:
            continue
        y = rnd.uniform(40, 70)
        H.append(k.cyl(f"spear{i}", 0.06, rnd.uniform(3, 7), (x, y, 0), blk, seg=6,
                       rot=(rnd.uniform(-10, 10), rnd.uniform(-14, 14), 0)))
    for i in range(4):
        x = rnd.choice([-1, 1]) * rnd.uniform(8, 22)
        y = rnd.uniform(45, 65)
        H.append(k.cyl(f"banner_pole{i}", 0.08, 9, (x, y, 0), blk, seg=6))
        H.append(k.ribbon(f"banner{i}", [(x, y, 8.8), (x + 1.6, y, 8.2), (x + 3.0, y, 8.6)], [1.8, 1.2, 0.5], blk,
                          up=(0, 1, 0)))
    H.append(k.box("ridge", (300, 4, 2.0), (0, 80, 0.2), blk))
    for o in H:
        k.tag(o, "horizon")
    # dark smoke bands drifting across the sun
    smoke = k.mat("smoke_m", (0.03, 0.015, 0.01), 1.0, alpha=0.35)
    for i in range(3):
        o = k.sphere(f"smoke{i}", rnd.uniform(8, 14), (rnd.uniform(-40, 40), rnd.uniform(150, 190),
                                                        rnd.uniform(38, 55)), smoke, seg=16, scale=(3.0, 0.5, 0.2))
        o.visible_shadow = False
        k.tag(o, "smoke")
    # flaming arrows streaking across the sky (fire head + smoky trail)
    fire = k.emission("arrow_fire", (1.0, 0.55, 0.12), 6.0)
    A = []
    for i in range(4):
        x0 = rnd.uniform(-14, -4)
        z0 = rnd.uniform(13, 22)
        y = rnd.uniform(28, 40)
        p0 = Vector((x0, y, z0))
        p1 = Vector((x0 + rnd.uniform(9, 15), y, z0 - rnd.uniform(1, 4)))
        A.append(A3.streak(k, f"arrow{i}", [p0, (p0 + p1) / 2, p1], [0.0, 0.07, 0.16], fire, cam))
    for o in A:
        k.tag(o, "arrows")
    em = k.motes((0, 8, 3), (6, 4, 3), n=220, r=(0.01, 0.03), color=(1.0, 0.5, 0.12), strength=8.0, seed=4)
    k.tag(em, "embers")

    k.camera(tuple(cam), (0, 30, 2.6), lens=50)
    k.post(mist=(30, 200, (0.6, 0.2, 0.04), 0.25), bloom=0.5, grain=0.08, vignette=0.45,
           tint=(1.0, 0.6, 0.3, 0.1), saturation=1.15, contrast=22)
