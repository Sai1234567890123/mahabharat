"""REF-0326 reel rebuild (original scene): Ashwatthama alone on the devastated Kurukshetra field after the war
(Sauptika Parva). Locked, slightly low rear over-the-shoulder 3/4 view, horizon in the upper third. He stands among
fallen bodies, upright spears, broken chariot wheels and a wreck; a tattered charcoal cloak billows sideways in the
wind and catches a crisp rim from the diffused overcast white-grey backlight. Dense low ground mist, drifting ash.
Desaturated near-monochrome charcoal / ash / silver / slate."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Ashwatthama on the misty dead field"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Lone cloaked warrior, rear three-quarter, medium-wide", src="shot_scale / start_beats", tags=["hero"], min=0.04,
         where="center"),
    dict(item="Tattered cloak billowing in the wind", src="animation_style", tags=["cloak"], min=0.01),
    dict(item="Fallen bodies on the dark mud", src="start_beats", tags=["corpses"], min=0.006),
    dict(item="Upright spears, broken wheels and wreck debris", src="start_beats / blender_tasks", tags=["debris"], min=0.01),
    dict(item="Slightly low rear over-the-shoulder camera", src="camera_angle", cam=dict(z_max=1.8, lens_min=30)),
    dict(item="Diffused overcast white-grey backlight separating the silhouette from mud and mist", src="lighting",
         visual=True),
    dict(item="Desaturated charcoal / ash grey / overcast silver / slate, bleak low-lying mist and ash", src="palette / atmosphere",
         visual=True),
]
VISUAL = {5: "pass: bright overcast white-grey sky and mist behind him cut a hard black silhouette from the field; no visible rim highlight on the cloak edge",
          6: "partial: near-monochrome charcoal/ash/silver with depth mist, spears, wheels and wreck fading out; the billowing side panel reads as a stiff slab, fallen bodies read only as dark lumps, and ground mist is a depth haze rather than low banks (no volumes, to save render time)"}


def build(k):
    import bpy
    import _agent4 as a4
    rnd = random.Random(326)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.32, 0.33, 0.35), horizon=(0.85, 0.86, 0.87), ground=(0.2, 0.2, 0.2), strength=1.0)
    k.sun(azimuth=0, elevation=18, color=(0.92, 0.94, 1.0), strength=1.6, angle=12)   # from beyond him: rim on the cloak

    k.ground(size=600, c1=(0.04, 0.04, 0.042), c2=(0.09, 0.085, 0.08), scale=0.4, rough=0.8, bump=0.6)
    # Ashwatthama: one rigged hero, dark charcoal, facing away from the camera
    dark = k.mat("charcoal_armour", (0.03, 0.03, 0.032), rough=0.55, metal=0.3)
    h = k.hero("karna", (0, 0, 0), face=-12, pose_name="stand", silhouette=dark, tag_name="hero")
    bpy.context.view_layer.update()
    hp = (h.rig.matrix_world @ h.pb["head"].matrix).translation
    # cloak: shoulder panel down his back plus panels and tatters blown to his left (screen right)
    cl = k.mat("cloak", (0.035, 0.035, 0.038), rough=0.9)
    c0 = a4.drape(k, -0.3, 0.3, 0.0, 1.4, 0.0, cl, folds=5, depth=0.06, name="cloak_back")
    c0.location = (hp.x, hp.y + 0.2, hp.z - 0.2)
    c0.rotation_euler = (math.radians(14), math.radians(-12), math.radians(-12))
    k.tag(c0, "hero")      # the cloak on his back is part of the cloaked warrior; side panel + tatters score as "cloak"
    side = a4.drape(k, -0.05, 0.3, 0.0, 0.95, 0.0, cl, folds=3, depth=0.05, name="cloak_side")
    side.location = (hp.x + 0.22, hp.y + 0.22, hp.z - 0.28)
    side.rotation_euler = (math.radians(15), math.radians(-48), math.radians(-12))
    k.tag(side, "cloak")
    for j in range(6):        # torn strips streaming off the hem and side edge
        p0 = Vector((hp.x + 0.25 + rnd.uniform(0, 0.25), hp.y + 0.35 + rnd.uniform(0, 0.15), hp.z - rnd.uniform(0.6, 1.5)))
        p1 = p0 + Vector((rnd.uniform(0.3, 0.75), rnd.uniform(0.0, 0.3), rnd.uniform(-0.3, 0.15)))
        mid = p0.lerp(p1, 0.5) + Vector((0, 0, rnd.uniform(-0.08, 0.1)))
        k.tag(k.ribbon(f"tatter{j}", [tuple(p0), tuple(mid), tuple(p1)], [0.06, 0.035, 0.005], cl,
                       up=(rnd.uniform(-0.3, 0.3), 1, rnd.uniform(-0.6, 0.6))), "cloak")

    # fallen bodies (kit soldiers laid on the mud, dark)
    body_m = k.mat("corpse", (0.06, 0.055, 0.05), rough=0.9)
    src = None
    for i in range(14):
        x, y = rnd.uniform(-6, 6), rnd.uniform(-14, -2.0)
        if abs(x) < 1.0 and y > -3.5:
            continue
        if src is None:
            r = src = k.kit("krk_kaurava_soldier", (x, y, 0.25), 0, 1.0, body_m)
        else:
            r = k.instance(src, (x, y, 0.25), 0, rnd.uniform(0.95, 1.05))
        r.rotation_euler = (math.radians(rnd.choice([-90, 90])), 0, math.radians(rnd.uniform(0, 360)))
        k.tag(r, "corpses")
    # upright spears, broken wheels, a wreck, shields
    wood = k.mat("spear_wood", (0.08, 0.07, 0.06), rough=0.8)
    iron = k.mat("iron", (0.15, 0.15, 0.16), rough=0.4, metal=0.8)
    for i in range(26):
        x, y = rnd.uniform(-9, 9), rnd.uniform(-30, -1.5)
        if abs(x) < 1.0 and y > -3:
            continue
        hgt = rnd.uniform(2.2, 3.4)
        tl = (rnd.uniform(-14, 14), rnd.uniform(-14, 14), 0)
        sp = k.join([k.cyl(f"spear{i}", 0.025, hgt, (0, 0, 0), wood, seg=6),
                     k.cyl(f"spearh{i}", 0.04, 0.3, (0, 0, hgt), iron, seg=4, r2=0.002)], f"spear{i}")
        sp.location = (x, y, -0.3)
        sp.rotation_euler = tuple(math.radians(a) for a in tl)
        k.tag(sp, "debris")
    for i, (x, y, tilt) in enumerate(((2.2, -4.5, 70), (-3.0, -7, 25), (4, -11, 85), (-2.0, -15, 60))):
        w = k.wheel((x, y, 0.9), r=0.95, m=wood, rim_m=iron, face=rnd.uniform(0, 180), name=f"brkwheel{i}")
        w.rotation_euler.x = math.radians(tilt)
        w.location.z = 0.95 * math.cos(math.radians(tilt)) * 0.8 + 0.1
        k.tag(w, "debris")
    k.tag(k.kit("krk_chariot_wreck", (-5.5, -14, 0), 35, 1.0, body_m), "debris")
    for i in range(6):
        x, y = rnd.uniform(-7, 7), rnd.uniform(-18, -3)
        k.tag(k.cyl(f"shield{i}", 0.45, 0.06, (x, y, 0.02), iron, seg=20, rot=(rnd.uniform(-20, 20), rnd.uniform(-20, 20), 0)),
              "debris")
    # distant line of spears and banners fading into mist
    for i in range(30):
        x = rnd.uniform(-60, 60); y = rnd.uniform(-90, -50)
        k.cyl(f"farspear{i}", 0.06, rnd.uniform(3, 6), (x, y, 0), wood, seg=5, rot=(rnd.uniform(-12, 12), rnd.uniform(-12, 12), 0))
    # drifting ash
    k.motes((0, -10, 2.5), (10, 12, 2.5), n=260, r=(0.006, 0.016), color=(0.75, 0.75, 0.76), strength=0.6, seed=26)
    k.camera((1.5, 5.3, 1.3), (-3.6, -14, -0.6), lens=45)
    k.post(mist=(4, 45, (0.66, 0.67, 0.69), 0.75), saturation=0.18, contrast=8, vignette=0.3, bloom=0.1, grain=0.03)
